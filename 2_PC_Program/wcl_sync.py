#!/usr/bin/env python3
"""
Warband Calendar - Warcraft Logs score sync

Reads the upcoming raid invitees that the add-on saved in SavedVariables,
fetches each character's log score from Warcraft Logs (V2 API) and writes WarbandCalendarData.lua.
Scores are taken for the difficulty of each event (mythic/heroic/normal).

Usage
  pip install -r requirements.txt
  python wcl_sync.py setup            # first time: interactive setup (finds paths, asks for keys)
  python wcl_sync.py auto             # auto mode: syncs whenever you log out / reload in game
  python wcl_sync.py install-startup  # (Windows) run auto mode in the background at sign-in
  python wcl_sync.py sync [--dry-run] # one manual sync / preview what would be looked up
  python wcl_sync.py zones            # raid (zone) list (usually found automatically)

Settings: wcl_config.json (copy wcl_config.example.json and edit it)
The keys can also come from the environment variables WCL_CLIENT_ID / WCL_CLIENT_SECRET.
"""
import argparse
import getpass
import glob
import json
import os
import re
import sys
import time
import unicodedata
from collections import Counter
from datetime import date

import requests

from i18n import T

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CONFIG = os.path.join(HERE, "wcl_config.json")
CACHE_FILE = os.path.join(HERE, "wcl_cache.json")

# calendar difficulty ID (raids) → Warcraft Logs difficulty
WCL_BY_CAL_DIFF = {16: 5, 15: 4, 14: 3}
DIFF_KEYWORDS = [(5, ("신화", "mythic")), (4, ("영웅", "heroic")), (3, ("일반", "normal"))]
DIFF_NAMES = {5: T("Mythic"), 4: T("Heroic"), 3: T("Normal")}

TANK_SPECS = {"blood", "protection", "guardian", "brewmaster", "vengeance",
              "혈기", "보호", "수호", "양조", "복수"}
HEAL_SPECS = {"restoration", "holy", "discipline", "mistweaver", "preservation",
              "회복", "신성", "수양", "운무", "보존"}
NO_RESPONSE_STATUS = {2, 4}  # declined / out are not looked up


# ----------------------------------------------------------------------------
# Settings / SavedVariables
# ----------------------------------------------------------------------------
def load_config(path):
    cfg = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            cfg = json.load(fh)
    cfg["client_id"] = os.environ.get("WCL_CLIENT_ID") or cfg.get("client_id", "")
    cfg["client_secret"] = os.environ.get("WCL_CLIENT_SECRET") or cfg.get("client_secret", "")
    cfg.setdefault("region", "kr")
    cfg.setdefault("zone_id", 0)
    cfg.setdefault("zones", {})
    cfg.setdefault("cache_hours", 12)
    cfg.setdefault("realm_aliases", {})
    cfg.setdefault("locale_domain", "ko")
    return cfg


def lua_to_py(value):
    import lupa
    if lupa.lua_type(value) != "table":
        return value
    items = list(value.items())
    keys = [k for k, _ in items]
    if keys and all(isinstance(k, (int, float)) for k in keys):
        ints = sorted(int(k) for k in keys)
        if ints == list(range(1, len(ints) + 1)):
            return [lua_to_py(value[i]) for i in ints]
    return {k: lua_to_py(v) for k, v in items}


def read_savedvars(path_pattern):
    from lupa import LuaRuntime
    files = glob.glob(os.path.expandvars(os.path.expanduser(path_pattern)))
    if not files:
        raise SystemExit(T("SavedVariables file not found: {0}", path_pattern))
    path = max(files, key=os.path.getmtime)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(text)
    db = lua_to_py(lua.globals().WarbandCalendarDB)
    if not isinstance(db, dict):
        raise SystemExit(T("Couldn't read WarbandCalendarDB. Make sure you logged in and out of the game once."))
    for k in ("chars", "info", "roster", "logOv"):
        if not isinstance(db.get(k), dict):
            db[k] = {}
    return db, path


# ----------------------------------------------------------------------------
# Warcraft Logs V2 client
# ----------------------------------------------------------------------------
class WCL:
    def __init__(self, domain, client_id, client_secret):
        self.base = f"https://{domain}.warcraftlogs.com"
        self.cid, self.secret = client_id, client_secret
        self._token = None
        self.session = requests.Session()

    def token(self):
        if not self._token:
            r = self.session.post(f"{self.base}/oauth/token",
                                  data={"grant_type": "client_credentials"},
                                  auth=(self.cid, self.secret), timeout=30)
            if r.status_code != 200:
                raise SystemExit(T("Authentication failed ({0}). Check the client ID / secret.", r.status_code))
            self._token = r.json()["access_token"]
        return self._token

    def query(self, q, variables=None, retries=3):
        for attempt in range(retries):
            r = self.session.post(f"{self.base}/api/v2/client",
                                  json={"query": q, "variables": variables or {}},
                                  headers={"Authorization": f"Bearer {self.token()}"}, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                wait = 5 * (attempt + 1)
                print(T("  Server busy ({0}). Retrying in {1}s...", r.status_code, wait))
                time.sleep(wait)
                continue
            body = r.json()
            if "errors" in body and not body.get("data"):
                raise RuntimeError(json.dumps(body["errors"], ensure_ascii=False)[:500])
            return body
        raise RuntimeError(T("Warcraft Logs kept failing to respond."))


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    return re.sub(r"[\W_]+", "", s, flags=re.UNICODE).lower()


def find_region_id(client, region):
    """Find the WCL region ID from a code such as 'kr'"""
    body = client.query("query { worldData { regions { id compactName slug } } }")
    for r in body["data"]["worldData"]["regions"]:
        if region.lower() in (str(r.get("compactName", "")).lower(), str(r.get("slug", "")).lower()):
            return r["id"]
    return None


def build_server_map(clients, region):
    """realm name (Korean/English, spaces removed) → WCL serverSlug"""
    q = """query($id:Int!,$page:Int!){ worldData{ region(id:$id){
      servers(limit:100, page:$page){ data{ name slug } has_more_pages } } } }"""
    mapping = {}
    for client in clients:
        try:
            rid = find_region_id(client, region)
            if rid is None:
                print(T("  Region '{0}' not found ({1}).", region, client.base))
                continue
            page = 1
            while True:
                body = client.query(q, {"id": rid, "page": page})
                srv = body["data"]["worldData"]["region"]["servers"]
                for sv in srv["data"]:
                    mapping[norm(sv["name"])] = sv["slug"]
                    mapping[norm(sv["slug"])] = sv["slug"]
                if not srv.get("has_more_pages"):
                    break
                page += 1
        except Exception as exc:  # if one domain fails, try the other
            print(T("  Couldn't load the realm list ({0}): {1}", client.base, exc))
    return mapping


# ----------------------------------------------------------------------------
# Building the lookup list
# ----------------------------------------------------------------------------
def wcl_difficulty(info, title_hint=""):
    if info:
        d = WCL_BY_CAL_DIFF.get(info.get("diffId"))
        if d:
            return d
        text = (info.get("label") or "").lower()
    else:
        text = ""
    for d, keys in DIFF_KEYWORDS:
        if any(k in text for k in keys):
            return d
    text = (title_hint or "").lower()
    for d, keys in DIFF_KEYWORDS:
        if any(k in text for k in keys):
            return d
    return None


def raid_base(label):
    """'Raid Name (Mythic)' → 'Raid Name'"""
    return re.sub(r"\s*\([^)]*\)", "", label or "").strip()


def collect_jobs(db, cfg, today=None):
    """{(zone, wcl difficulty): {'Name-Realm': class}}, warnings, {zone: raid name}

    Events with a manual 'log basis' set in the add-on (db['logOv']) follow it.
    That exists for when the raid leader's title and raid location disagree.
    """
    today = today or date.today().isoformat()
    jobs, warnings, zone_names = {}, [], {}
    for key, roster in db["roster"].items():
        if key[:10] < today:
            continue  # skip past events
        info = db["info"].get(key) or {}
        ov = (db.get("logOv") or {}).get(key) or {}
        if not ov and info.get("etype") != 0:
            continue  # raid events only (a manual basis is always followed)
        title = key.split("|", 2)[2] if key.count("|") >= 2 else ""
        basis = {"diffId": ov.get("diffId"), "label": ov.get("label")} if ov else info
        diff = wcl_difficulty(basis, "" if ov else title)
        if not diff:
            warnings.append(T("Skipped, unknown difficulty: {0}", key))
            continue
        label = (basis.get("label") or "")
        raid = raid_base(label)
        zone = next((z for name, z in cfg["zones"].items() if name in label), None) or cfg.get("zone_id")
        if not zone:
            if not raid:
                warnings.append(T("Skipped, unknown raid name: {0}", key))
                continue
            zone = "auto:" + raid
        zkey = zone if isinstance(zone, str) else int(zone)
        if raid:
            zone_names.setdefault(zkey, raid)
        bucket = jobs.setdefault((zkey, diff), {})
        for p in roster.get("list", []):
            if p.get("s") in NO_RESPONSE_STATUS or not p.get("n"):
                continue
            bucket[p["n"]] = p.get("c")
    return jobs, warnings, zone_names


def split_name(full):
    name, _, realm = full.partition("-")
    return name, realm


def role_from_specs(specs):
    if not specs:
        return None
    spec = Counter(s.lower() for s in specs).most_common(1)[0][0]
    if spec in TANK_SPECS:
        return "T"
    if spec in HEAL_SPECS:
        return "H"
    return "D"


def resolve_zones(clients, jobs, zone_names=None):
    """Turn zone names such as 'auto:Raid Name' into WCL zone IDs. (updated jobs, names not found)

    When zone_names is given, its keys are converted the same way.
    """
    zone_names = zone_names if zone_names is not None else {}
    names = {z[5:] for (z, _) in jobs if isinstance(z, str)}
    if not names:
        return jobs, []
    zones = []  # (normalized name, id)
    for client in clients:
        try:
            body = client.query("query { worldData { zones { id name } } }")
            zones += [(norm(z["name"]), z["id"]) for z in body["data"]["worldData"]["zones"]]
        except Exception as exc:
            print(T("  Couldn't load the zone list ({0}): {1}", client.base, exc))
    found, missing = {}, []
    for name in sorted(names):
        n = norm(name)
        exact = [i for zn, i in zones if zn == n]
        loose = [i for zn, i in zones if n and (n in zn or zn in n)]
        ids = exact or loose
        if ids:
            found[name] = max(ids)  # with duplicate names take the newest (highest ID) zone
            print(T("  Zone picked automatically: {0} → {1}", name, found[name]))
        else:
            missing.append(name)
    out = {}
    for (z, diff), chars in jobs.items():
        if isinstance(z, str):
            z2 = found.get(z[5:])
            if z2 is None:
                continue
            if z in zone_names:
                zone_names[z2] = zone_names.pop(z)
            z = z2
        out.setdefault((z, diff), {}).update(chars)
    for z in [k for k in zone_names if isinstance(k, str)]:
        zone_names.pop(z, None)
    return out, missing


def parse_zone_rankings(zr):
    if isinstance(zr, str):
        zr = json.loads(zr)
    if not isinstance(zr, dict):
        return None
    best = zr.get("bestPerformanceAverage")
    if best is None:
        return None
    median = zr.get("medianPerformanceAverage")
    specs = [r.get("spec") for r in zr.get("rankings", []) if isinstance(r, dict) and r.get("spec")]
    return {"b": float(best), "m": float(median if median is not None else best),
            "role": role_from_specs(specs)}


# ----------------------------------------------------------------------------
# Sync
# ----------------------------------------------------------------------------
def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_data_lua(path, scores, region, zone_names=None):
    """Write scores per raid (zone).

    So events for different raids don't overwrite each other, each player gets
    z = { [zoneID] = { [difficulty] = { b, m } } }.
    """
    zone_names = zone_names or {}
    # the raid with the most players = main raid (shown when an event's raid has no scores)
    counts = {}
    for d in scores.values():
        for z in d.get("zones", {}):
            counts[z] = counts.get(z, 0) + 1
    main = max(counts, key=lambda z: (counts[z], z)) if counts else None

    lines = [T("-- Generated by the PC program (wcl_sync.py). Do not edit."),
             "WarbandCalendarScores = {",
             f"  generated = {int(time.time())},",
             f"  region = {lua_str(region)},"]
    if zone_names:
        zs = ", ".join(f"[{int(z)}] = {lua_str(n)}" for z, n in sorted(zone_names.items()))
        lines.append(f"  zones = {{ {zs} }},")
    if main is not None:
        lines.append(f"  main = {int(main)},")
    lines.append("  scores = {")
    for full in sorted(scores):
        d = scores[full]
        parts = []
        if d.get("role"):
            parts.append(f'r = "{d["role"]}"')
        zparts = []
        for z in sorted(d.get("zones", {})):
            inner = []
            for diff in (5, 4, 3):
                e = d["zones"][z].get(diff)
                if e:
                    inner.append(f"[{diff}] = {{ b = {e['b']:.1f}, m = {e['m']:.1f} }}")
            if inner:
                zparts.append(f"[{int(z)}] = {{ {', '.join(inner)} }}")
        if zparts:
            parts.append("z = { " + ", ".join(zparts) + " }")
        if parts:
            lines.append(f"    [{lua_str(full)}] = {{ {', '.join(parts)} }},")
    lines += ["  },", "}", ""]
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    os.replace(tmp, path)


def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def build_query(batch, zone, diff, region, metric=None):
    extra = f", metric: {metric}" if metric else ""
    parts = []
    for i, (_, name, slug) in enumerate(batch):
        parts.append(f"c{i}: character(name: {json.dumps(name, ensure_ascii=False)}, "
                     f"serverSlug: {json.dumps(slug)}, serverRegion: {json.dumps(region)}) "
                     f"{{ zoneRankings(zoneID: {zone}, difficulty: {diff}{extra}) }}")
    return ("query {\n characterData {\n  " + "\n  ".join(parts) + "\n }\n"
            " rateLimitData { limitPerHour pointsSpentThisHour pointsResetIn }\n}")


def sync(cfg, db, client_factory=WCL, dry_run=False, force=False, out_path=None, batch_size=10, sleep=0.5):
    region = cfg["region"]
    jobs, warnings, zone_names = collect_jobs(db, cfg)
    for w in warnings:
        print("! " + w)
    total = sum(len(v) for v in jobs.values())
    if not jobs:
        print(T("No raid events/invitees to look up. Open the calendar in game to sync events, then run again."))
        return None
    for (zone, diff), chars in jobs.items():
        zname = zone[5:] + T(" (the zone ID is looked up automatically when run)") if isinstance(zone, str) else zone
        print(T("- zone {0} / {1}: {2} players", zname, DIFF_NAMES[diff], len(chars)))
    if dry_run:
        print(T("(dry-run) {0} lookups in total. The API was not called.", total))
        return None

    main = client_factory("www", cfg["client_id"], cfg["client_secret"])
    clients = [client_factory(cfg["locale_domain"], cfg["client_id"], cfg["client_secret"]), main]
    jobs, missing_zones = resolve_zones(clients, jobs, zone_names)
    for name in missing_zones:
        print(T("! No zone found for raid '{0}'. Set zone_id or zones in wcl_config.json.", name))
    if not jobs:
        return None
    servers = build_server_map(clients, region)
    if not servers:
        print(T("! Stopped: no realm list could be loaded. (The existing score file was left as is.)"))
        return None
    aliases = {norm(k): v for k, v in cfg["realm_aliases"].items()}

    cache = {} if force else load_cache()
    now, ttl = time.time(), cfg["cache_hours"] * 3600
    scores, unresolved, notfound = {}, set(), set()

    for (zone, diff), chars in jobs.items():
        todo = []
        for full in sorted(chars):
            ck = f"{full}|{zone}|{diff}|v2"
            hit = cache.get(ck)
            if hit and now - hit.get("t", 0) < ttl:
                result = hit.get("v")
            else:
                name, realm = split_name(full)
                slug = aliases.get(norm(realm)) or servers.get(norm(realm))
                if not slug:
                    unresolved.add(full)
                    continue
                todo.append((full, name, slug))
                continue
            if result:
                scores.setdefault(full, {"role": None, "zones": {}})
                scores[full]["zones"].setdefault(zone, {})[diff] = result
                scores[full]["role"] = scores[full]["role"] or result.get("role")
        for i in range(0, len(todo), batch_size):
            batch = todo[i:i + batch_size]
            body = main.query(build_query(batch, zone, diff, region))
            if body.get("errors"):
                print(T("  ! Warning during lookup: ") + json.dumps(body["errors"], ensure_ascii=False)[:300])
            data = (body.get("data") or {}).get("characterData") or {}
            results = {}
            for j, (full, _, _) in enumerate(batch):
                node = data.get(f"c{j}")
                result = None
                if node and node.get("zoneRankings") is not None:
                    result = parse_zone_rankings(node["zoneRankings"])
                elif not node:
                    notfound.add(full)
                results[full] = result

            # healers (characters seen with a healing spec in the first pass) are looked up again by HPS score
            healers = [b for b in batch if (results.get(b[0]) or {}).get("role") == "H"]
            if healers:
                hmetric = cfg.get("healer_metric", "hps")
                hbody = main.query(build_query(healers, zone, diff, region, metric=hmetric))
                if hbody.get("errors"):
                    print(T("  ! Warning during healer lookup: ") + json.dumps(hbody["errors"], ensure_ascii=False)[:300])
                hdata = (hbody.get("data") or {}).get("characterData") or {}
                for j, (full, _, _) in enumerate(healers):
                    node = hdata.get(f"c{j}")
                    hres = None
                    if node and node.get("zoneRankings") is not None:
                        hres = parse_zone_rankings(node["zoneRankings"])
                    if hres:
                        hres["role"] = "H"
                        results[full] = hres
                    else:
                        results[full] = None  # without a healing log, don't show the DPS score instead
                body = hbody if hbody.get("data") else body

            for full, result in results.items():
                cache[f"{full}|{zone}|{diff}|v2"] = {"t": now, "v": result}
                if result:
                    scores.setdefault(full, {"role": None, "zones": {}})
                    scores[full]["zones"].setdefault(zone, {})[diff] = result
                    scores[full]["role"] = scores[full]["role"] or result.get("role")
            rl = ((body.get("data") or {}).get("rateLimitData")) or {}
            if rl:
                print(T("  API points used {0}/{1} (reset in {2}s)", rl.get('pointsSpentThisHour'), rl.get('limitPerHour'), rl.get('pointsResetIn')))
            time.sleep(sleep)

    with open(CACHE_FILE, "w", encoding="utf-8") as fh:
        json.dump(cache, fh, ensure_ascii=False)

    out = out_path or os.path.join(os.path.expanduser(cfg.get("addon_dir", ".")), "WarbandCalendarData.lua")
    if not scores and os.path.exists(out):
        print(T("! No scores were received, so the existing score file was left as is."))
    else:
        write_data_lua(out, scores, region, zone_names)
        print(T("Done: saved scores for {0} players to {1}. /reload in game to see them.", len(scores), out))
    if unresolved:
        print(T('! Characters whose realm couldn\'t be matched to a WCL realm (add {"Realm Name": "wcl-slug"} to realm_aliases in wcl_config.json): ') + ", ".join(sorted(unresolved)))
    if notfound:
        print(T("! Characters not found on WCL: ") + ", ".join(sorted(notfound)))
    return scores


def list_zones(cfg, client_factory=WCL):
    client = client_factory(cfg["locale_domain"], cfg["client_id"], cfg["client_secret"])
    body = client.query("query { worldData { zones { id name expansion { name } "
                        "difficulties { id name } } } }")
    for z in body["data"]["worldData"]["zones"]:
        diffs = ", ".join(f"{d['id']}:{d['name']}" for d in (z.get("difficulties") or []))
        exp = (z.get("expansion") or {}).get("name", "")
        print(T("{0:>4}  {1}  [{2}]  difficulty {3}", z['id'], z['name'], exp, diffs))


# ----------------------------------------------------------------------------
# Automation: setup wizard / auto watch / startup registration
# ----------------------------------------------------------------------------
LOG_FILE = os.path.join(HERE, "wcl_sync.log")


class Tee:
    """Write output to the screen and a log file (works without a console, e.g. pythonw)"""
    def __init__(self, path, stream=None):
        self.file = open(path, "a", encoding="utf-8")
        self.stream = stream

    def write(self, text):
        self.file.write(text)
        self.file.flush()
        if self.stream:
            self.stream.write(text)

    def flush(self):
        self.file.flush()
        if self.stream:
            self.stream.flush()


def detect_wow_dirs():
    bases = ["C:/Program Files (x86)/World of Warcraft", "C:/Program Files/World of Warcraft",
             "D:/World of Warcraft", "E:/World of Warcraft", "C:/Games/World of Warcraft",
             "D:/Games/World of Warcraft", "/Applications/World of Warcraft"]
    return [os.path.join(b, "_retail_") for b in bases if os.path.isdir(os.path.join(b, "_retail_"))]


def setup(cfg_path):
    """First run: enter client ID/secret, find the WoW folder → save wcl_config.json"""
    old = {}
    if os.path.exists(cfg_path):
        with open(cfg_path, encoding="utf-8") as fh:
            old = json.load(fh)
    print(T("== Warband Calendar setup =="))
    cid = input(f"Warcraft Logs Client ID [{old.get('client_id', '')}]: ").strip() or old.get("client_id", "")
    secret = getpass.getpass(T("Client Secret (hidden while typing; paste it and press Enter): ")).strip() \
        or old.get("client_secret", "")
    cands = detect_wow_dirs()
    if cands:
        wow = cands[0]
        print(T("Found the WoW folder: {0}", wow))
    else:
        wow = input(T("WoW folder (down to _retail_, e.g. D:/Games/World of Warcraft/_retail_): ")).strip().strip('"')
    wow = wow.replace("\\", "/").rstrip("/")
    cfg = {
        "client_id": cid, "client_secret": secret,
        "region": old.get("region", "kr"), "zone_id": old.get("zone_id", 0), "zones": old.get("zones", {}),
        "locale_domain": old.get("locale_domain", "ko"), "cache_hours": old.get("cache_hours", 12),
        "realm_aliases": old.get("realm_aliases", {}),
        "savedvariables": f"{wow}/WTF/Account/*/SavedVariables/WarbandCalendar.lua",
        "addon_dir": f"{wow}/Interface/AddOns/WarbandCalendar",
    }
    with open(cfg_path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, ensure_ascii=False, indent=2)
    print(T("Settings saved: {0}", cfg_path))
    try:
        WCL("www", cid, secret).token()
        print(T("Authentication OK: the client ID / secret are correct."))
    except SystemExit as exc:
        print(f"! {exc}")
    except Exception as exc:
        print(T("! Couldn't verify authentication (check your internet connection): {0}", exc))
    return cfg


def newest_savedvars(pattern):
    files = glob.glob(os.path.expandvars(os.path.expanduser(pattern)))
    return max(files, key=os.path.getmtime) if files else None


def auto(cfg, interval=60, once=False, client_factory=WCL):
    """Sync whenever the SavedVariables file changes (log out / reload in game)"""
    print(T("Auto mode started: checking every {0}s. (Ctrl+C to stop)", interval))
    last = None
    while True:
        path = newest_savedvars(cfg["savedvariables"])
        if path:
            st = os.stat(path)
            sig = (path, st.st_mtime, st.st_size)
            if sig != last and time.time() - st.st_mtime > 3:  # wait a moment while the game is still writing
                print(time.strftime("[%m/%d %H:%M:%S]"), T("Change detected → syncing"))
                try:
                    db, _ = read_savedvars(cfg["savedvariables"])
                    sync(cfg, db, client_factory=client_factory)
                except SystemExit as exc:
                    print(f"! {exc}")
                except Exception as exc:
                    print(T("! Error: {0}", exc))
                last = sig
        else:
            print(T("No SavedVariables file yet. Enable the add-on in game and log in/out once."))
        if once:
            return
        time.sleep(interval)


def startup_dir():
    return os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs", "Startup")


def install_startup(target_dir=None):
    """(Windows) register auto mode to run in the background at sign-in"""
    if target_dir is None:
        if os.name != "nt":
            print(T("Only supported on Windows."))
            return None
        target_dir = startup_dir()
    pyw = sys.executable
    if pyw.lower().endswith("python.exe"):
        cand = pyw[:-len("python.exe")] + "pythonw.exe"
        pyw = cand if os.path.exists(cand) else pyw
    script = os.path.abspath(__file__)
    vbs = ('Set sh = CreateObject("WScript.Shell")\r\n'
           f'sh.CurrentDirectory = "{HERE}"\r\n'
           f'sh.Run """{pyw}"" ""{script}"" auto --log", 0, False\r\n')
    os.makedirs(target_dir, exist_ok=True)
    path = os.path.join(target_dir, "WarbandCalendarSync.vbs")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(vbs)
    print(T("Registered: {0}\nFrom your next login it syncs automatically in the background. (log: {1})", path, LOG_FILE))
    return path


def uninstall_startup(target_dir=None):
    if target_dir is None:
        if os.name != "nt":
            print(T("Only supported on Windows."))
            return
        target_dir = startup_dir()
    path = os.path.join(target_dir, "WarbandCalendarSync.vbs")
    if os.path.exists(path):
        os.remove(path)
        print(T("Auto start removed. (End pythonw.exe in Task Manager if it is still running.)"))
    else:
        print(T("Not registered."))


def main(argv=None):
    ap = argparse.ArgumentParser(description=T("Warband Calendar log score sync"))
    ap.add_argument("command", choices=["sync", "zones", "setup", "auto", "install-startup", "uninstall-startup"])
    ap.add_argument("--interval", type=int, default=60, help=T("check interval in auto mode (seconds)"))
    ap.add_argument("--once", action="store_true", help=T("run auto mode once"))
    ap.add_argument("--log", action="store_true", help=T("also write output to wcl_sync.log"))
    ap.add_argument("--config", default=DEFAULT_CONFIG)
    ap.add_argument("--dry-run", action="store_true", help=T("only print what would be looked up, without calling the API"))
    ap.add_argument("--force", action="store_true", help=T("ignore the cache and look up again"))
    args = ap.parse_args(argv)

    if args.log:
        sys.stdout = sys.stderr = Tee(LOG_FILE, sys.stdout)
    if args.command == "setup":
        setup(args.config)
        return
    if args.command == "install-startup":
        install_startup()
        return
    if args.command == "uninstall-startup":
        uninstall_startup()
        return

    cfg = load_config(args.config)
    needs_api = args.command in ("zones", "auto") or not args.dry_run
    if needs_api and (not cfg["client_id"] or not cfg["client_secret"] or "여기에" in cfg["client_secret"]):
        raise SystemExit(T("client_id / client_secret is empty. Check wcl_config.json or the environment variables."))

    if args.command == "zones":
        list_zones(cfg)
        return
    if args.command == "auto":
        auto(cfg, interval=args.interval, once=args.once)
        return
    db, path = read_savedvars(cfg["savedvariables"])
    print(T("SavedVariables: {0}", path))
    sync(cfg, db, dry_run=args.dry_run, force=args.force)


if __name__ == "__main__":
    main()
