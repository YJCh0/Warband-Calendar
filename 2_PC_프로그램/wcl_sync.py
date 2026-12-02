#!/usr/bin/env python3
"""
Warband Calendar - Warcraft Logs 점수 동기화 스크립트

애드온이 SavedVariables에 저장해 둔 '앞으로의 공격대 일정 참가자'를 읽어서
Warcraft Logs(V2 API)에서 캐릭터별 로그 점수를 받아 WarbandCalendarData.lua 로 내보냅니다.
달력 일정의 난이도(신화/영웅/일반)에 맞는 난이도의 점수를 가져옵니다.

사용법
  pip install -r requirements.txt
  python wcl_sync.py setup            # 처음 한 번: 대화형 설정 (경로 자동 탐지, 키 입력)
  python wcl_sync.py auto             # 자동 모드: 게임에서 로그아웃/리로드할 때마다 알아서 동기화
  python wcl_sync.py install-startup  # (Windows) 컴퓨터를 켤 때 자동 모드를 백그라운드로 실행
  python wcl_sync.py sync [--dry-run] # 수동 1회 동기화 / 대상만 미리 확인
  python wcl_sync.py zones            # 공격대(존) 목록 (보통은 자동으로 찾아서 필요 없음)

설정: wcl_config.json (wcl_config.example.json 을 복사해서 수정)
비밀키는 파일 대신 환경변수 WCL_CLIENT_ID / WCL_CLIENT_SECRET 로 줄 수도 있습니다.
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

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CONFIG = os.path.join(HERE, "wcl_config.json")
CACHE_FILE = os.path.join(HERE, "wcl_cache.json")

# 달력 일정의 난이도 ID(공격대) → Warcraft Logs difficulty
WCL_BY_CAL_DIFF = {16: 5, 15: 4, 14: 3}
DIFF_KEYWORDS = [(5, ("신화", "mythic")), (4, ("영웅", "heroic")), (3, ("일반", "normal"))]
DIFF_NAMES = {5: "신화", 4: "영웅", 3: "일반"}

TANK_SPECS = {"blood", "protection", "guardian", "brewmaster", "vengeance",
              "혈기", "보호", "수호", "양조", "복수"}
HEAL_SPECS = {"restoration", "holy", "discipline", "mistweaver", "preservation",
              "회복", "신성", "수양", "운무", "보존"}
NO_RESPONSE_STATUS = {2, 4}  # 거절, 불참은 조회 대상에서 제외


# ----------------------------------------------------------------------------
# 설정 / 저장소 읽기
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
        raise SystemExit(f"SavedVariables 파일을 찾을 수 없어요: {path_pattern}")
    path = max(files, key=os.path.getmtime)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(text)
    db = lua_to_py(lua.globals().WarbandCalendarDB)
    if not isinstance(db, dict):
        raise SystemExit("WarbandCalendarDB 를 읽지 못했어요. 게임에서 한 번 접속/로그아웃 했는지 확인하세요.")
    for k in ("chars", "info", "roster", "logOv"):
        if not isinstance(db.get(k), dict):
            db[k] = {}
    return db, path


# ----------------------------------------------------------------------------
# Warcraft Logs V2 클라이언트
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
                raise SystemExit(f"인증 실패({r.status_code}). 클라이언트 ID/비밀키를 확인하세요.")
            self._token = r.json()["access_token"]
        return self._token

    def query(self, q, variables=None, retries=3):
        for attempt in range(retries):
            r = self.session.post(f"{self.base}/api/v2/client",
                                  json={"query": q, "variables": variables or {}},
                                  headers={"Authorization": f"Bearer {self.token()}"}, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                wait = 5 * (attempt + 1)
                print(f"  서버가 바빠요({r.status_code}). {wait}초 후 재시도...")
                time.sleep(wait)
                continue
            body = r.json()
            if "errors" in body and not body.get("data"):
                raise RuntimeError(json.dumps(body["errors"], ensure_ascii=False)[:500])
            return body
        raise RuntimeError("Warcraft Logs 응답이 계속 실패했어요.")


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    return re.sub(r"[\W_]+", "", s, flags=re.UNICODE).lower()


def find_region_id(client, region):
    """'kr' 같은 지역 코드로 WCL 지역 ID를 찾음"""
    body = client.query("query { worldData { regions { id compactName slug } } }")
    for r in body["data"]["worldData"]["regions"]:
        if region.lower() in (str(r.get("compactName", "")).lower(), str(r.get("slug", "")).lower()):
            return r["id"]
    return None


def build_server_map(clients, region):
    """서버 이름(한글/영문, 공백 제거) → WCL serverSlug"""
    q = """query($id:Int!,$page:Int!){ worldData{ region(id:$id){
      servers(limit:100, page:$page){ data{ name slug } has_more_pages } } } }"""
    mapping = {}
    for client in clients:
        try:
            rid = find_region_id(client, region)
            if rid is None:
                print(f"  지역 '{region}' 을(를) 찾지 못했어요({client.base}).")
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
        except Exception as exc:  # 한쪽 도메인이 실패해도 다른 쪽으로 시도
            print(f"  서버 목록을 불러오지 못했어요({client.base}): {exc}")
    return mapping


# ----------------------------------------------------------------------------
# 조회 대상 만들기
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
    """'맹독심연 (신화)' → '맹독심연'"""
    return re.sub(r"\s*\([^)]*\)", "", label or "").strip()


def collect_jobs(db, cfg, today=None):
    """{(zone, wcl난이도): {'Name-Realm': 직업}}, 경고 목록, {zone: 레이드 이름}

    애드온에서 '로그 기준' 을 수동으로 지정한 일정(db['logOv'])은 그 지정을 따릅니다.
    공대장이 일정 제목과 레이드 입구를 다르게 적었을 때 쓰려고 만든 값입니다.
    """
    today = today or date.today().isoformat()
    jobs, warnings, zone_names = {}, [], {}
    for key, roster in db["roster"].items():
        if key[:10] < today:
            continue  # 지난 일정은 건너뜀
        info = db["info"].get(key) or {}
        ov = (db.get("logOv") or {}).get(key) or {}
        if not ov and info.get("etype") != 0:
            continue  # 공격대 일정만 (수동 지정이 있으면 그대로 따름)
        title = key.split("|", 2)[2] if key.count("|") >= 2 else ""
        basis = {"diffId": ov.get("diffId"), "label": ov.get("label")} if ov else info
        diff = wcl_difficulty(basis, "" if ov else title)
        if not diff:
            warnings.append(f"난이도를 알 수 없어 건너뜀: {key}")
            continue
        label = (basis.get("label") or "")
        raid = raid_base(label)
        zone = next((z for name, z in cfg["zones"].items() if name in label), None) or cfg.get("zone_id")
        if not zone:
            if not raid:
                warnings.append(f"공격대 이름을 알 수 없어 건너뜀: {key}")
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
    """'auto:맹독심연' 같은 존 이름을 WCL 존 ID로 바꿈. (바뀐 jobs, 못 찾은 이름 목록)

    zone_names 를 주면 그 안의 키도 같은 규칙으로 존 ID 로 바꿔 줍니다.
    """
    zone_names = zone_names if zone_names is not None else {}
    names = {z[5:] for (z, _) in jobs if isinstance(z, str)}
    if not names:
        return jobs, []
    zones = []  # (정규화한 이름, id)
    for client in clients:
        try:
            body = client.query("query { worldData { zones { id name } } }")
            zones += [(norm(z["name"]), z["id"]) for z in body["data"]["worldData"]["zones"]]
        except Exception as exc:
            print(f"  존 목록을 불러오지 못했어요({client.base}): {exc}")
    found, missing = {}, []
    for name in sorted(names):
        n = norm(name)
        exact = [i for zn, i in zones if zn == n]
        loose = [i for zn, i in zones if n and (n in zn or zn in n)]
        ids = exact or loose
        if ids:
            found[name] = max(ids)  # 같은 이름이 여럿이면 가장 최신(번호가 큰) 존
            print(f"  존 자동 선택: {name} → {found[name]}")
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
# 동기화
# ----------------------------------------------------------------------------
def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_data_lua(path, scores, region, zone_names=None):
    """레이드(존)별로 점수를 저장합니다.

    공대장이 여러 레이드 일정을 섞어 올려도 서로 덮어쓰지 않게, 사람마다
    z = { [존ID] = { [난이도] = { b, m } } } 꼴로 적습니다.
    """
    zone_names = zone_names or {}
    # 가장 많은 사람을 받아 온 레이드 = 기본 레이드 (일정의 레이드 점수가 없을 때 대신 보여 줌)
    counts = {}
    for d in scores.values():
        for z in d.get("zones", {}):
            counts[z] = counts.get(z, 0) + 1
    main = max(counts, key=lambda z: (counts[z], z)) if counts else None

    lines = ["-- 자동 생성 파일 (tools/wcl_sync.py). 직접 수정하지 마세요.",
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
        print("조회할 공격대 일정/참가자가 없어요. 게임에서 달력을 열어 일정을 동기화한 뒤 다시 실행하세요.")
        return None
    for (zone, diff), chars in jobs.items():
        zname = zone[5:] + " (실행 시 자동으로 존 번호를 찾아요)" if isinstance(zone, str) else zone
        print(f"- 존 {zname} / {DIFF_NAMES[diff]}: {len(chars)}명")
    if dry_run:
        print(f"(dry-run) 총 {total}건. API는 호출하지 않았어요.")
        return None

    main = client_factory("www", cfg["client_id"], cfg["client_secret"])
    clients = [client_factory(cfg["locale_domain"], cfg["client_id"], cfg["client_secret"]), main]
    jobs, missing_zones = resolve_zones(clients, jobs, zone_names)
    for name in missing_zones:
        print(f"! 공격대 '{name}'에 맞는 존을 찾지 못했어요. wcl_config.json 의 zone_id 또는 zones 를 직접 지정하세요.")
    if not jobs:
        return None
    servers = build_server_map(clients, region)
    if not servers:
        print("! 서버 목록을 하나도 불러오지 못해서 중단했어요. (기존 점수 파일은 그대로 두었어요)")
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
                print("  ! 조회 중 경고: " + json.dumps(body["errors"], ensure_ascii=False)[:300])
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

            # 힐러(1차 조회에서 힐 특성으로 확인된 캐릭터)는 '힐 로그(HPS)' 기준 점수로 다시 조회
            healers = [b for b in batch if (results.get(b[0]) or {}).get("role") == "H"]
            if healers:
                hmetric = cfg.get("healer_metric", "hps")
                hbody = main.query(build_query(healers, zone, diff, region, metric=hmetric))
                if hbody.get("errors"):
                    print("  ! 힐 로그 조회 중 경고: " + json.dumps(hbody["errors"], ensure_ascii=False)[:300])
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
                        results[full] = None  # 힐 로그가 없으면 딜 점수를 대신 보여주지 않음
                body = hbody if hbody.get("data") else body

            for full, result in results.items():
                cache[f"{full}|{zone}|{diff}|v2"] = {"t": now, "v": result}
                if result:
                    scores.setdefault(full, {"role": None, "zones": {}})
                    scores[full]["zones"].setdefault(zone, {})[diff] = result
                    scores[full]["role"] = scores[full]["role"] or result.get("role")
            rl = ((body.get("data") or {}).get("rateLimitData")) or {}
            if rl:
                print(f"  사용 포인트 {rl.get('pointsSpentThisHour')}/{rl.get('limitPerHour')} "
                      f"(초기화까지 {rl.get('pointsResetIn')}초)")
            time.sleep(sleep)

    with open(CACHE_FILE, "w", encoding="utf-8") as fh:
        json.dump(cache, fh, ensure_ascii=False)

    out = out_path or os.path.join(os.path.expanduser(cfg.get("addon_dir", ".")), "WarbandCalendarData.lua")
    if not scores and os.path.exists(out):
        print("! 받아온 점수가 하나도 없어서 기존 점수 파일은 그대로 두었어요.")
    else:
        write_data_lua(out, scores, region, zone_names)
        print(f"완료: {len(scores)}명의 점수를 {out} 에 저장했어요. 게임에서 /reload 하면 반영돼요.")
    if unresolved:
        print("! 서버 이름을 WCL 서버로 바꾸지 못한 캐릭터 (wcl_config.json 의 realm_aliases 에 "
              '{"서버이름": "wcl-slug"} 로 추가하세요): ' + ", ".join(sorted(unresolved)))
    if notfound:
        print("! WCL에서 찾지 못한 캐릭터: " + ", ".join(sorted(notfound)))
    return scores


def list_zones(cfg, client_factory=WCL):
    client = client_factory(cfg["locale_domain"], cfg["client_id"], cfg["client_secret"])
    body = client.query("query { worldData { zones { id name expansion { name } "
                        "difficulties { id name } } } }")
    for z in body["data"]["worldData"]["zones"]:
        diffs = ", ".join(f"{d['id']}:{d['name']}" for d in (z.get("difficulties") or []))
        exp = (z.get("expansion") or {}).get("name", "")
        print(f"{z['id']:>4}  {z['name']}  [{exp}]  난이도 {diffs}")


# ----------------------------------------------------------------------------
# 반복 작업 자동화: 설정 마법사 / 자동 감시 / 시작 프로그램 등록
# ----------------------------------------------------------------------------
LOG_FILE = os.path.join(HERE, "wcl_sync.log")


class Tee:
    """출력을 화면과 로그 파일에 동시에 기록 (pythonw 처럼 화면이 없어도 동작)"""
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
    """처음 한 번: 클라이언트 ID/비밀키 입력, 와우 경로 자동 탐지 → wcl_config.json 저장"""
    old = {}
    if os.path.exists(cfg_path):
        with open(cfg_path, encoding="utf-8") as fh:
            old = json.load(fh)
    print("== Warband Calendar 설정 ==")
    cid = input(f"Warcraft Logs Client ID [{old.get('client_id', '')}]: ").strip() or old.get("client_id", "")
    secret = getpass.getpass("Client Secret (입력해도 화면에 보이지 않아요, 그대로 붙여넣고 Enter): ").strip() \
        or old.get("client_secret", "")
    cands = detect_wow_dirs()
    if cands:
        wow = cands[0]
        print(f"와우 설치 폴더를 찾았어요: {wow}")
    else:
        wow = input("와우 설치 폴더(_retail_ 까지, 예: D:/Games/World of Warcraft/_retail_): ").strip().strip('"')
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
    print(f"설정을 저장했어요: {cfg_path}")
    try:
        WCL("www", cid, secret).token()
        print("인증 확인 완료: 클라이언트 ID/비밀키가 맞아요.")
    except SystemExit as exc:
        print(f"! {exc}")
    except Exception as exc:
        print(f"! 인증을 확인하지 못했어요(인터넷 연결 확인): {exc}")
    return cfg


def newest_savedvars(pattern):
    files = glob.glob(os.path.expandvars(os.path.expanduser(pattern)))
    return max(files, key=os.path.getmtime) if files else None


def auto(cfg, interval=60, once=False, client_factory=WCL):
    """저장소 파일이 바뀔 때마다(게임에서 로그아웃/리로드) 자동으로 동기화"""
    print(f"자동 모드 시작: {interval}초마다 확인해요. (종료: Ctrl+C)")
    last = None
    while True:
        path = newest_savedvars(cfg["savedvariables"])
        if path:
            st = os.stat(path)
            sig = (path, st.st_mtime, st.st_size)
            if sig != last and time.time() - st.st_mtime > 3:  # 게임이 쓰는 중이면 잠깐 기다림
                print(time.strftime("[%m/%d %H:%M:%S]"), "변경 감지 → 동기화")
                try:
                    db, _ = read_savedvars(cfg["savedvariables"])
                    sync(cfg, db, client_factory=client_factory)
                except SystemExit as exc:
                    print(f"! {exc}")
                except Exception as exc:
                    print(f"! 오류: {exc}")
                last = sig
        else:
            print("저장소 파일이 아직 없어요. 게임에서 애드온을 켜고 한 번 접속/로그아웃하세요.")
        if once:
            return
        time.sleep(interval)


def startup_dir():
    return os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs", "Startup")


def install_startup(target_dir=None):
    """(Windows) 로그인할 때 자동 모드를 창 없이 백그라운드로 실행하도록 등록"""
    if target_dir is None:
        if os.name != "nt":
            print("Windows에서만 지원해요.")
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
    print(f"등록했어요: {path}\n다음 로그인부터 백그라운드에서 자동 동기화해요. (기록: {LOG_FILE})")
    return path


def uninstall_startup(target_dir=None):
    if target_dir is None:
        if os.name != "nt":
            print("Windows에서만 지원해요.")
            return
        target_dir = startup_dir()
    path = os.path.join(target_dir, "WarbandCalendarSync.vbs")
    if os.path.exists(path):
        os.remove(path)
        print("자동 시작을 해제했어요. (이미 실행 중인 프로그램은 작업 관리자에서 pythonw.exe 를 종료하세요)")
    else:
        print("등록되어 있지 않아요.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Warband Calendar 로그 점수 동기화")
    ap.add_argument("command", choices=["sync", "zones", "setup", "auto", "install-startup", "uninstall-startup"])
    ap.add_argument("--interval", type=int, default=60, help="auto 모드에서 확인 간격(초)")
    ap.add_argument("--once", action="store_true", help="auto 모드를 한 번만 실행")
    ap.add_argument("--log", action="store_true", help="출력을 wcl_sync.log 에도 기록")
    ap.add_argument("--config", default=DEFAULT_CONFIG)
    ap.add_argument("--dry-run", action="store_true", help="API를 호출하지 않고 대상만 출력")
    ap.add_argument("--force", action="store_true", help="캐시를 무시하고 다시 조회")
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
        raise SystemExit("client_id / client_secret 이 비어 있어요. wcl_config.json 또는 환경변수를 확인하세요.")

    if args.command == "zones":
        list_zones(cfg)
        return
    if args.command == "auto":
        auto(cfg, interval=args.interval, once=args.once)
        return
    db, path = read_savedvars(cfg["savedvariables"])
    print(f"저장소: {path}")
    sync(cfg, db, dry_run=args.dry_run, force=args.force)


if __name__ == "__main__":
    main()
