#!/usr/bin/env python3
"""
Warband Calendar - mobile view server

Shows the events, invitees and log scores saved by the add-on in a phone browser / home-screen app.
  python calendar_server.py              # start the server (open the printed address on your phone)
  python calendar_server.py --export x.json   # export once to a JSON file

- On start a QR page opens in the PC browser. Scan it with the phone camera to connect (nothing to paste).
- On the local network (same Wi-Fi / private network) no access code is needed. The external tunnel (--tunnel) puts a code in the address.
- The code lives in the path (/t/<code>/), so it survives being added to the home screen.
- Read-only. Responses such as accept/decline only happen in game.
- The data is as of the last time the game wrote its file (log out / reload).
"""
import argparse
import io
import ipaddress
import json
import os
import re
import secrets
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
import webbrowser
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import wcl_sync as w
from i18n import T

HERE = os.path.dirname(os.path.abspath(__file__))
MOBILE_DIR = os.path.join(HERE, "mobile")

DIFF_BY_ID = {16: "mythic", 23: "mythic", 8: "mythic", 15: "heroic", 2: "heroic", 14: "normal", 1: "normal"}
WCL_DIFF = {"mythic": 5, "heroic": 4, "normal": 3}
TARGET = {"mythic": 20, "heroic": 30, "normal": 30}  # target size (same as the add-on)
KEYWORDS = [("mythic", ("신화", "mythic")), ("heroic", ("영웅", "heroic")), ("normal", ("일반", "normal"))]
DIFF_KO = {"mythic": T("Mythic"), "heroic": T("Heroic"), "normal": T("Normal")}


def raid_base(label):
    """'Raid Name (Mythic)' → 'Raid Name'"""
    return re.sub(r"\s*\([^)]*\)", "", label or "").strip()


def zone_for(label, zones):
    """WCL zone ID for a location name (same rules as the add-on)"""
    base = raid_base(label).lower()
    if not base:
        return None
    for zid, name in (zones or {}).items():
        n = (name or "").lower()
        if n and (n == base or n in base or base in n):
            return zid
    return None


def score_entry(sc, wd, zone_id, main_zone):
    """one score for a player → (score, zone ID used, whether another raid stood in)"""
    if not sc or not wd:
        return None, None, False
    z = sc.get("z")
    if not isinstance(z, dict):
        return (sc.get(wd) or None), None, False      # old format without per-raid scores
    if zone_id is not None and (z.get(zone_id) or {}).get(wd):
        return z[zone_id][wd], zone_id, False
    if main_zone is not None and (z.get(main_zone) or {}).get(wd):
        return z[main_zone][wd], main_zone, True
    best_id, best = None, None
    for zid, byd in z.items():
        e = byd.get(wd)
        if e and (best is None or (e.get("b") or 0) > (best.get("b") or 0)):
            best_id, best = zid, e
    return best, best_id, best is not None


def diff_of(info, title):
    """difficulty ID → '(Mythic)' in the location → event title (same rules as the add-on)"""
    if info:
        d = DIFF_BY_ID.get(info.get("diffId"))
        if d:
            return d
        label = (info.get("label") or "").lower()
        for name, keys in KEYWORDS:
            if any(k in label for k in keys):
                return name
    text = (title or "").lower()
    for name, keys in KEYWORDS:
        if any(k in text for k in keys):
            return name
    return None


def _num_keys(table):
    """lupa may return numeric keys as float/int, so normalize to int"""
    out = {}
    for k, v in (table or {}).items():
        out[int(k) if isinstance(k, (int, float)) and not isinstance(k, bool) else k] = v
    return out


def read_scores(addon_dir):
    path = os.path.join(os.path.expanduser(addon_dir or "."), "WarbandCalendarData.lua")
    if not os.path.exists(path):
        return {}, 0, {}, None
    from lupa import LuaRuntime
    lua = LuaRuntime(unpack_returned_tuples=True)
    with open(path, encoding="utf-8") as fh:
        lua.execute(fh.read())
    data = w.lua_to_py(lua.globals().WarbandCalendarScores) or {}
    scores = {}
    for name, sc in (data.get("scores") or {}).items():
        sc = _num_keys(sc)
        if isinstance(sc.get("z"), dict):   # new per-raid (zone) format
            sc["z"] = {int(z): _num_keys(byd) for z, byd in _num_keys(sc["z"]).items()}
        scores[name] = sc
    zones = {int(z): n for z, n in _num_keys(data.get("zones") or {}).items()}
    return scores, data.get("generated", 0), zones, data.get("main")


def build_calendar(db, scores, scores_generated=0, zones=None, main_zone=None, region="kr"):
    """Merge every character's saved events into the JSON structure for the phone.
    Events with the same day, time and title stay separate when their event IDs differ (old data without IDs is merged)."""
    chars, out, by_base = [], [], {}
    info_db, roster_db, memo_db = db.get("info") or {}, db.get("roster") or {}, db.get("memos") or {}
    ov_db = db.get("logOv") or {}
    zones = zones or {}
    for ck, char in (db.get("chars") or {}).items():
        chars.append({"key": ck, "name": char.get("name") or ck, "class": char.get("class"), "updated": char.get("updated")})
        for dk, evs in (char.get("events") or {}).items():
            if isinstance(evs, dict):
                evs = list(evs.values())
            for e in evs or []:
                title = e.get("title") or ""
                hour, minute = int(e.get("hour", 0)), int(e.get("minute", 0))
                base = f"{dk}|{hour:02d}:{minute:02d}|{title}"
                eid = int(e["id"]) if e.get("id") is not None else None
                groups = by_base.setdefault(base, [])
                g = None
                if eid is not None:
                    g = next((x for x in groups if x["id"] == eid), None) or next((x for x in groups if x["id"] is None), None)
                    if g is not None and g["id"] is None:
                        g["id"], g["key"] = eid, f"{base}|#{eid}"
                else:
                    g = groups[0] if len(groups) == 1 else next((x for x in groups if x["id"] is None), None)
                if g is None:
                    g = {"key": base + (f"|#{eid}" if eid is not None else ""), "base": base, "id": eid, "date": dk,
                         "hour": hour, "minute": minute, "title": title, "mine": [], "locked": False}
                    groups.append(g)
                    out.append(g)
                g["mine"].append({"name": char.get("name") or ck, "class": char.get("class"), "status": e.get("status"), "char": ck})
                if e.get("locked"):
                    g["locked"] = True
    times = {}
    for ev in out:
        times[(ev["date"], ev["hour"], ev["minute"])] = times.get((ev["date"], ev["hour"], ev["minute"]), 0) + 1
    for ev in out:
        key, base = ev["key"], ev["base"]
        info = info_db.get(key) or info_db.get(base) or {}
        ov = ov_db.get(key) or ov_db.get(base) or {}
        # events whose title and raid location disagree follow the basis chosen in the add-on
        diff = diff_of(ov, "") if ov else diff_of(info, ev["title"])
        basis_label = ov.get("label") or info.get("label")
        zone_id = zone_for(basis_label, zones)
        # report when location and title point to different difficulties
        warn = None
        if not ov:
            a = diff_of(info, "")
            b2_ = diff_of(None, ev["title"])
            if a and b2_ and a != b2_:
                warn = T("Difficulty mismatch · location {0} / title {1}", DIFF_KO.get(a, a), DIFF_KO.get(b2_, b2_))
        ev.update(diff=diff, label=info.get("label"), etype=info.get("etype"), desc=info.get("desc"),
                  creator=info.get("creator"), memo=memo_db.get(key) or memo_db.get(base), target=TARGET.get(diff),
                  logBasis=raid_base(basis_label) or None, logManual=bool(ov) or None, diffWarn=warn,
                  overlap=times[(ev["date"], ev["hour"], ev["minute"])] if times[(ev["date"], ev["hour"], ev["minute"])] > 1 else None)
        if info.get("locked"):
            ev["locked"] = True
        roster = None
        r = roster_db.get(key) or roster_db.get(base)
        if r:
            wd = WCL_DIFF.get(diff)
            roster = []
            for p in r.get("list") or []:
                sc = scores.get(p.get("n")) or {}
                entry, used, other = score_entry(sc, wd, zone_id, main_zone)
                entry = _num_keys(entry) if entry else {}
                roster.append({"n": p.get("n"), "c": p.get("c"), "s": p.get("s"), "m": p.get("m"),
                               "role": sc.get("r"), "score": entry.get("b"),
                               "scoreFrom": (zones.get(used) if other else None)})
            ev["rosterSavedAt"] = r.get("updated")
        ev["roster"] = roster
        ev["mine"].sort(key=lambda c: c["name"] or "")
    # number events that share title and time with #n
    for groups in by_base.values():
        if len(groups) > 1:
            for i, g in enumerate(sorted(groups, key=lambda x: x["id"] or 0), 1):
                g["title"] = f"{g['title']} #{i}"
    out.sort(key=lambda e: (e["date"], e["hour"], e["minute"], e["title"]))
    import i18n
    import season
    return {"generated": int(time.time()), "scoresGenerated": scores_generated, "chars": chars, "events": out,
            "lang": i18n.LANG,                              # the mobile page follows the program language
            # the game calendar's own entries (ribbons), the add-on's display settings and the current raid week
            "dayItems": season.day_items(db, region), "display": season.addon_display(db),
            "realmUtc": db.get("realmUtc"),             # the realm's UTC offset (s): event times are realm time
            "season": season.season_info(region)}


# ---------------------------------------------------------------------------
# Home-screen icon (PNG drawn by hand, no extra packages)
# ---------------------------------------------------------------------------
_icon_cache = {}


def png_icon(size):
    if size in _icon_cache:
        return _icon_cache[size]

    def pixel(x, y):
        u, v = (x + 0.5) / size, (y + 0.5) / size
        if 0.17 <= u <= 0.83 and 0.22 <= v <= 0.84:          # calendar sheet
            if v <= 0.40:
                return (222, 56, 56, 255)                     # red band
            gx, gy = (u - 0.17) / 0.66, (v - 0.40) / 0.44
            col, row = int(gx * 4), int(gy * 3)
            fx, fy = gx * 4 - col, gy * 3 - row
            if 0.2 < fx < 0.75 and 0.2 < fy < 0.7 and (col, row) != (3, 2):
                return (60, 64, 90, 255)                      # grid
            return (245, 245, 250, 255)
        if 0.30 <= u <= 0.36 and 0.15 <= v <= 0.27 or 0.64 <= u <= 0.70 and 0.15 <= v <= 0.27:
            return (245, 245, 250, 255)                       # rings
        return (20, 22, 36, 255)

    raw = bytearray()
    for y in range(size):
        raw.append(0)
        for x in range(size):
            raw += bytes(pixel(x, y))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    _icon_cache[size] = png
    return png


def manifest_for(base):
    """base: '/' or '/t/<code>/' — so the home-screen app opens the same path (code included)"""
    return {
        "name": "Warband Calendar", "short_name": T("WB Calendar"), "start_url": base, "scope": base, "display": "standalone",
        "background_color": "#0d0e14", "theme_color": "#0d0e14", "lang": "ko",
        "icons": [{"src": base + "icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": base + "icon-512.png", "sizes": "512x512", "type": "image/png"}],
    }


PROXY_HEADERS = ("X-Forwarded-For", "Forwarded", "CF-Connecting-IP", "Cf-Ray", "X-Real-IP", "True-Client-IP", "Via")
TAILSCALE_NET = ipaddress.ip_network("100.64.0.0/10")


# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------
class State:
    def __init__(self, cfg, token):
        self.cfg, self.token = cfg, token
        self.public_url = None                              # tunnel address for external access
        self.require_token = bool(cfg.get("mobile_require_token"))
        self.sig, self.payload, self.error = None, b"{}", None
        self.app = None                                     # control panel from companion.py (when present)

    def calendar_json(self):
        sv = w.newest_savedvars(self.cfg["savedvariables"])
        addon_dir = os.path.expanduser(self.cfg.get("addon_dir", "."))
        data_path = os.path.join(addon_dir, "WarbandCalendarData.lua")
        sig = (sv, os.path.getmtime(sv) if sv else None,
               os.path.getmtime(data_path) if os.path.exists(data_path) else None)
        if sig != self.sig:
            try:
                if not sv:
                    raise RuntimeError(T("No SavedVariables file found. Enable the add-on in game and log in/out once."))
                db, _ = w.read_savedvars(self.cfg["savedvariables"])
                scores, gen, zones, main_zone = read_scores(addon_dir)
                self.payload = json.dumps(build_calendar(db, scores, gen, zones, main_zone, self.cfg.get("region") or "kr"),
                                          ensure_ascii=False).encode("utf-8")
                self.error = None
            except (Exception, SystemExit) as exc:
                self.error = str(exc) or exc.__class__.__name__
            self.sig = sig
        if self.error:
            raise RuntimeError(self.error)
        return self.payload


def make_handler(state):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):  # stay quiet
            pass

        def _send(self, code, body, ctype="text/plain; charset=utf-8", cache="no-store"):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", cache)
            self.end_headers()
            self.wfile.write(body)

        def _client_ok_without_token(self):
            """requests from this PC / the same Wi-Fi (private network) / Tailscale that didn't pass a proxy (tunnel) need no code"""
            if any(h in self.headers for h in PROXY_HEADERS):
                return False
            try:
                addr = ipaddress.ip_address(self.client_address[0].split("%")[0])
            except ValueError:
                return False
            return addr.is_loopback or addr.is_private or addr.is_link_local or addr in TAILSCALE_NET

        def _authorized(self, qs, path_token=None):
            if not state.token:
                return True
            given = path_token or (qs.get("t") or [""])[0] or self.headers.get("X-Token", "")
            if given and secrets.compare_digest(given, state.token):
                return True
            return (not state.require_token) and self._client_ok_without_token()

        def _is_local_pc(self):
            if any(h in self.headers for h in PROXY_HEADERS):
                return False
            try:
                return ipaddress.ip_address(self.client_address[0].split("%")[0]).is_loopback
            except ValueError:
                return False

        def do_POST(self):
            url = urlparse(self.path)
            if not url.path.startswith("/app/api/") or not state.app or not self._is_local_pc():
                return self._send(403, "forbidden".encode())
            try:
                n = min(int(self.headers.get("Content-Length") or 0), 1 << 20)
            except ValueError:
                n = 0
            body = self.rfile.read(n) if n else b""
            return state.app.handle(self, "POST", url.path, parse_qs(url.query), body)

        def do_GET(self):
            url = urlparse(self.path)
            qs = parse_qs(url.query)
            path = url.path
            if path == "/app" or path.startswith("/app/"):    # control panel: this PC only
                if not state.app or not self._is_local_pc():
                    return self._send(403, T("The control panel only opens on this PC.").encode())
                return state.app.handle(self, "GET", path, qs, b"")
            path_token = None
            m = re.match(r"^/t/([^/]+)(/.*)?$", path)
            if m:                                     # /t/<code>/... : address with the code in the path
                path_token, rest = m.group(1), m.group(2)
                if rest is None:                      # redirect to add the trailing / (so relative paths work)
                    self.send_response(301)
                    self.send_header("Location", f"/t/{path_token}/")
                    self.end_headers()
                    return
                path = rest
            base = f"/t/{path_token}/" if path_token else "/"

            if path == "/connect":                    # QR page: this PC only
                if not self._is_local_pc():
                    return self._send(403, T("This page is only available on the PC running the server.").encode())
                return self._send(200, connect_page(state, self.server.server_address[1]).encode("utf-8"),
                                  "text/html; charset=utf-8")
            if path == "/api/calendar.json":
                if not self._authorized(qs, path_token):
                    return self._send(401, json.dumps({"error": T("No access. Open it again with the QR code shown on the PC")},
                                                      ensure_ascii=False).encode(), "application/json; charset=utf-8")
                try:
                    return self._send(200, state.calendar_json(), "application/json; charset=utf-8")
                except Exception as exc:
                    return self._send(503, json.dumps({"error": str(exc)}, ensure_ascii=False).encode(),
                                      "application/json; charset=utf-8")
            if path == "/manifest.webmanifest":
                return self._send(200, json.dumps(manifest_for(base), ensure_ascii=False).encode(), "application/manifest+json")
            if path in ("/icon-192.png", "/icon-512.png", "/apple-touch-icon.png"):
                size = {"/icon-192.png": 192, "/icon-512.png": 512, "/apple-touch-icon.png": 180}[path]
                return self._send(200, png_icon(size), "image/png", "public, max-age=86400")
            if path in ("/", "/index.html"):
                with open(os.path.join(MOBILE_DIR, "index.html"), "rb") as fh:
                    return self._send(200, fh.read(), "text/html; charset=utf-8")
            self._send(404, b"not found")

    return Handler


def lan_ip():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("10.255.255.255", 1))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except OSError:
        return "127.0.0.1"


def ensure_token(cfg, cfg_path):
    token = cfg.get("mobile_token")
    if token:
        return token
    token = secrets.token_urlsafe(9)
    if os.path.exists(cfg_path):  # save so the next start uses the same code
        with open(cfg_path, encoding="utf-8") as fh:
            raw = json.load(fh)
        raw["mobile_token"] = token
        with open(cfg_path, "w", encoding="utf-8") as fh:
            json.dump(raw, fh, ensure_ascii=False, indent=2)
    return token


# ---------------------------------------------------------------------------
# QR code / connect page (addresses only without the qrcode package)
# ---------------------------------------------------------------------------
def qr_svg(text):
    try:
        import qrcode
        import qrcode.image.svg
    except ImportError:
        return None
    img = qrcode.make(text, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2)
    buf = io.BytesIO()
    img.save(buf)
    svg = buf.getvalue().decode("utf-8")
    return svg[svg.index("<svg"):]


def print_qr(text):
    try:
        import qrcode
    except ImportError:
        print(T("  (for QR codes: pip install qrcode)"))
        return
    qr = qrcode.QRCode(border=1)
    qr.add_data(text)
    qr.make()
    try:
        qr.print_ascii(invert=True)
    except Exception:
        pass


def access_urls(state, port):
    """list of (name, address, description)"""
    urls = [(T("Local network (same Wi-Fi)"), f"http://{lan_ip()}:{port}/", T("opens without a code"))]
    if state.public_url and state.token:
        urls.insert(0, (T("External network"), f"{state.public_url}/t/{state.token}/", T("opens anywhere · the address contains a code")))
    return urls


def connect_page(state, port):
    cards = []
    for name, url, note in access_urls(state, port):
        svg = qr_svg(url)
        qr = svg if svg else T('<p class="noqr">For QR codes, run <code>pip install qrcode</code> on the PC and start again.</p>')
        cards.append(f'<section><h2>{name}</h2><div class="qr">{qr}</div><p class="note">{note}</p>'
                     f'<input readonly value="{url}" onclick="this.select()"></section>')
    if not state.public_url:
        cards.append(T('<section><h2>From an external network</h2><p class="note">Turn on <b>Mobile → External network</b> in the program and an address and QR code that work anywhere appear here.</p></section>'))
    return T('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>Warband Calendar - Open on your phone</title>\n<style>body{{font-family:system-ui,\'Malgun Gothic\',sans-serif;background:#0d0e14;color:#eee;margin:0;padding:24px}}\nh1{{font-size:20px;margin:0 0 4px}} .sub{{color:#9aa;margin:0 0 18px}} main{{display:flex;flex-wrap:wrap;gap:18px}}\nsection{{background:#171a24;border:1px solid #2a2f40;border-radius:12px;padding:16px;width:280px}}\nh2{{font-size:15px;margin:0 0 10px;color:#ffd100}} .qr svg{{width:100%;height:auto;background:#fff;border-radius:8px}}\n.note{{color:#aab;font-size:13px;margin:10px 0 8px}} input{{width:100%;box-sizing:border-box;background:#0d0e14;color:#cde;border:1px solid #2a2f40;border-radius:6px;padding:6px;font-size:12px}}\ncode{{background:#0d0e14;padding:1px 5px;border-radius:4px}}</style>\n<h1>Open on your phone</h1><p class="sub">Scan a QR code with your phone camera to open it. Then use <b>Add to Home Screen</b> in the browser menu to use it like an app.</p>\n<main>{0}</main></html>', ''.join(cards))


# ---------------------------------------------------------------------------
# External access: temporary Cloudflare tunnel (cloudflared)
# ---------------------------------------------------------------------------
def find_cloudflared():
    found = shutil.which("cloudflared")
    if found:
        return found
    for cand in (r"C:\Program Files (x86)\cloudflared\cloudflared.exe", r"C:\Program Files\cloudflared\cloudflared.exe",
                 r"C:\Program Files\Cloudflare\Cloudflared\cloudflared.exe", os.path.expanduser("~/cloudflared.exe")):
        if os.path.exists(cand):
            return cand
    return None


def hidden_popen_kwargs():
    """options that keep Windows from showing a black console window (empty on other systems)"""
    if os.name != "nt" or not hasattr(subprocess, "STARTUPINFO"):
        return {}
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0  # SW_HIDE
    return {"creationflags": 0x08000000, "startupinfo": si}  # CREATE_NO_WINDOW


def start_tunnel(port, state, log=print):
    """run cloudflared in the background without a window; the address and errors go to log (the program's activity log)"""
    exe = find_cloudflared()
    if not exe:
        log(T("! cloudflared not found. Install it once:"))
        log("    Windows:  winget install --id Cloudflare.cloudflared")
        log(T("    Until then it only opens on the local network (same Wi-Fi)."))
        return None
    proc = subprocess.Popen([exe, "tunnel", "--url", f"http://localhost:{port}", "--no-autoupdate"],
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", **hidden_popen_kwargs())
    log(T("Creating the external address… (runs in the background, no window)"))

    def reader():
        for line in proc.stdout:
            m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
            if m and not state.public_url:
                state.public_url = m.group(0)
                log(T("External address ready: {0}/t/{1}/", state.public_url, state.token))
            elif " ERR " in line or "error" in line.lower() and "failed" in line.lower():
                log(T("  tunnel: ") + line.strip()[:160])
        code = proc.wait()
        if state.public_url or code:
            log(T("The external tunnel stopped (code {0}).", code))
        state.public_url = None
    threading.Thread(target=reader, daemon=True).start()
    return proc


def main(argv=None):
    ap = argparse.ArgumentParser(description=T("Warband Calendar mobile view server"))
    ap.add_argument("--config", default=w.DEFAULT_CONFIG)
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--no-token", action="store_true", help=T("never require an access code (local network only; can't be combined with --tunnel)"))
    ap.add_argument("--require-token", action="store_true", help=T("require the access code on the local network too"))
    ap.add_argument("--tunnel", action="store_true", help=T("create a temporary external address (needs cloudflared)"))
    ap.add_argument("--no-browser", action="store_true", help=T("don't open the QR page automatically"))
    ap.add_argument("--export", metavar="FILE", help=T("export once to a JSON file and exit"))
    args = ap.parse_args(argv)

    cfg = w.load_config(args.config)
    if args.export:
        db, _ = w.read_savedvars(cfg["savedvariables"])
        scores, gen, zones, main_zone = read_scores(cfg.get("addon_dir"))
        with open(args.export, "w", encoding="utf-8") as fh:
            json.dump(build_calendar(db, scores, gen, zones, main_zone), fh, ensure_ascii=False)
        print(T("Exported: {0}", args.export))
        return
    if args.no_token and args.tunnel:
        raise SystemExit(T("--no-token and --tunnel can't be combined. (Anyone could see it once it is public.)"))

    token = None if args.no_token else ensure_token(cfg, args.config)
    port = args.port or int(cfg.get("mobile_port", 8765))
    state = State(cfg, token)
    if args.require_token:
        state.require_token = True
    server = ThreadingHTTPServer(("0.0.0.0", port), make_handler(state))
    print(T("== Warband Calendar mobile view =="))
    print(T("QR page on this PC:  http://localhost:{0}/connect", port))
    for name, url, note in access_urls(state, port):
        print(f"{name}:  {url}   ({note})")
    print_qr(access_urls(state, port)[-1][1])
    print(T("Scan the QR code with your phone camera, then use 'Add to Home Screen' in the browser menu to use it like an app."))
    print(T("(If Windows Firewall asks, allow 'Private networks'. Ctrl+C to stop.)"))
    tunnel = start_tunnel(port, state) if args.tunnel else None
    if tunnel:
        def _show_qr():
            for _ in range(60):
                if state.public_url:
                    print_qr(f"{state.public_url}/t/{state.token}/")
                    return
                time.sleep(1)
        threading.Thread(target=_show_qr, daemon=True).start()
    if not args.no_browser:
        try:
            webbrowser.open(f"http://localhost:{port}/connect")
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(T("Quit"))
    finally:
        if tunnel:
            tunnel.terminate()


if __name__ == "__main__":
    main()
