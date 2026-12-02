#!/usr/bin/env python3
"""
Warband Calendar - 모바일 보기 서버

게임(애드온)이 저장한 일정·참가자·로그 점수를 휴대폰 브라우저/홈 화면 앱에서 볼 수 있게 해 줘요.
  python calendar_server.py              # 서버 시작 (휴대폰에서 출력된 주소로 접속)
  python calendar_server.py --export x.json   # 한 번만 JSON 파일로 내보내기

- 실행하면 PC 브라우저에 QR 코드 화면이 열려요. 휴대폰 카메라로 QR을 찍으면 바로 접속돼요. (코드를 붙여넣을 필요 없음)
- 로컬 네트워크(같은 Wi-Fi/사설망)에서는 접속 코드 없이 열려요. 외부 접속 터널(--tunnel)은 주소에 코드가 들어가요.
- 접속 코드는 주소 경로(/t/<코드>/)에 들어 있어서, 홈 화면 앱으로 바꿔도 사라지지 않아요.
- 읽기 전용이에요. 수락/거절 같은 응답은 게임에서만 할 수 있어요.
- 데이터는 게임이 로그아웃/리로드할 때 파일로 저장되는 시점 기준이에요.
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

HERE = os.path.dirname(os.path.abspath(__file__))
MOBILE_DIR = os.path.join(HERE, "mobile")

DIFF_BY_ID = {16: "mythic", 23: "mythic", 8: "mythic", 15: "heroic", 2: "heroic", 14: "normal", 1: "normal"}
WCL_DIFF = {"mythic": 5, "heroic": 4, "normal": 3}
TARGET = {"mythic": 20, "heroic": 30, "normal": 30}  # 목표 인원 (애드온과 같은 값)
KEYWORDS = [("mythic", ("신화", "mythic")), ("heroic", ("영웅", "heroic")), ("normal", ("일반", "normal"))]
DIFF_KO = {"mythic": "신화", "heroic": "영웅", "normal": "일반"}


def raid_base(label):
    """'맹독심연 (신화)' → '맹독심연'"""
    return re.sub(r"\s*\([^)]*\)", "", label or "").strip()


def zone_for(label, zones):
    """장소 이름에 맞는 WCL 존 ID (애드온과 같은 규칙)"""
    base = raid_base(label).lower()
    if not base:
        return None
    for zid, name in (zones or {}).items():
        n = (name or "").lower()
        if n and (n == base or n in base or base in n):
            return zid
    return None


def score_entry(sc, wd, zone_id, main_zone):
    """한 사람의 점수 한 칸 → (점수, 쓰인 존ID, 다른 레이드로 대신했는지)"""
    if not sc or not wd:
        return None, None, False
    z = sc.get("z")
    if not isinstance(z, dict):
        return (sc.get(wd) or None), None, False      # 레이드 구분이 없던 예전 형식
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
    """난이도 ID → 장소 표기 '(신화)' → 일정 제목 순으로 판별 (애드온과 같은 규칙)"""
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
    """lupa가 숫자 키를 float/int 로 줄 수 있어 정수로 통일"""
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
        if isinstance(sc.get("z"), dict):   # 레이드(존)별 새 형식
            sc["z"] = {int(z): _num_keys(byd) for z, byd in _num_keys(sc["z"]).items()}
        scores[name] = sc
    zones = {int(z): n for z, n in _num_keys(data.get("zones") or {}).items()}
    return scores, data.get("generated", 0), zones, data.get("main")


def build_calendar(db, scores, scores_generated=0, zones=None, main_zone=None):
    """모든 캐릭터의 저장된 일정을 합쳐 폰용 JSON 구조로 만듦.
    같은 날·같은 시간·같은 제목이라도 일정 ID가 다르면 다른 일정으로 따로 둠 (예전 저장분은 ID 없이 합침)."""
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
        # 공대장이 제목과 레이드 입구를 다르게 올린 일정은 애드온에서 지정한 기준을 따름
        diff = diff_of(ov, "") if ov else diff_of(info, ev["title"])
        basis_label = ov.get("label") or info.get("label")
        zone_id = zone_for(basis_label, zones)
        # 장소와 제목이 서로 다른 난이도를 가리키면 알려 줌
        warn = None
        if not ov:
            a = diff_of(info, "")
            b2_ = diff_of(None, ev["title"])
            if a and b2_ and a != b2_:
                warn = f"난이도가 달라요 · 장소 {DIFF_KO.get(a, a)} / 제목 {DIFF_KO.get(b2_, b2_)}"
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
    # 제목·시간이 같은 일정이 여럿이면 화면에 #번호를 붙여 구분
    for groups in by_base.values():
        if len(groups) > 1:
            for i, g in enumerate(sorted(groups, key=lambda x: x["id"] or 0), 1):
                g["title"] = f"{g['title']} #{i}"
    out.sort(key=lambda e: (e["date"], e["hour"], e["minute"], e["title"]))
    return {"generated": int(time.time()), "scoresGenerated": scores_generated, "chars": chars, "events": out}


# ---------------------------------------------------------------------------
# 홈 화면 아이콘 (PNG를 직접 그려서 만듦: 별도 패키지 없이)
# ---------------------------------------------------------------------------
_icon_cache = {}


def png_icon(size):
    if size in _icon_cache:
        return _icon_cache[size]

    def pixel(x, y):
        u, v = (x + 0.5) / size, (y + 0.5) / size
        if 0.17 <= u <= 0.83 and 0.22 <= v <= 0.84:          # 달력 한 장
            if v <= 0.40:
                return (222, 56, 56, 255)                     # 빨간 띠
            gx, gy = (u - 0.17) / 0.66, (v - 0.40) / 0.44
            col, row = int(gx * 4), int(gy * 3)
            fx, fy = gx * 4 - col, gy * 3 - row
            if 0.2 < fx < 0.75 and 0.2 < fy < 0.7 and (col, row) != (3, 2):
                return (60, 64, 90, 255)                      # 칸 표시
            return (245, 245, 250, 255)
        if 0.30 <= u <= 0.36 and 0.15 <= v <= 0.27 or 0.64 <= u <= 0.70 and 0.15 <= v <= 0.27:
            return (245, 245, 250, 255)                       # 고리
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
    """base: '/' 또는 '/t/<코드>/' — 홈 화면 앱이 열릴 때도 같은 경로(코드 포함)로 열리게 함"""
    return {
        "name": "Warband Calendar", "short_name": "WB 달력", "start_url": base, "scope": base, "display": "standalone",
        "background_color": "#0d0e14", "theme_color": "#0d0e14", "lang": "ko",
        "icons": [{"src": base + "icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": base + "icon-512.png", "sizes": "512x512", "type": "image/png"}],
    }


PROXY_HEADERS = ("X-Forwarded-For", "Forwarded", "CF-Connecting-IP", "Cf-Ray", "X-Real-IP", "True-Client-IP", "Via")
TAILSCALE_NET = ipaddress.ip_network("100.64.0.0/10")


# ---------------------------------------------------------------------------
# 서버
# ---------------------------------------------------------------------------
class State:
    def __init__(self, cfg, token):
        self.cfg, self.token = cfg, token
        self.public_url = None                              # 외부 접속용 터널 주소
        self.require_token = bool(cfg.get("mobile_require_token"))
        self.sig, self.payload, self.error = None, b"{}", None
        self.app = None                                     # companion.py 의 제어판 (있을 때만)

    def calendar_json(self):
        sv = w.newest_savedvars(self.cfg["savedvariables"])
        addon_dir = os.path.expanduser(self.cfg.get("addon_dir", "."))
        data_path = os.path.join(addon_dir, "WarbandCalendarData.lua")
        sig = (sv, os.path.getmtime(sv) if sv else None,
               os.path.getmtime(data_path) if os.path.exists(data_path) else None)
        if sig != self.sig:
            try:
                if not sv:
                    raise RuntimeError("저장소 파일을 찾지 못했어요. 게임에서 애드온을 켜고 한 번 접속/로그아웃하세요.")
                db, _ = w.read_savedvars(self.cfg["savedvariables"])
                scores, gen, zones, main_zone = read_scores(addon_dir)
                self.payload = json.dumps(build_calendar(db, scores, gen, zones, main_zone),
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
        def log_message(self, fmt, *args):  # 조용히
            pass

        def _send(self, code, body, ctype="text/plain; charset=utf-8", cache="no-store"):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", cache)
            self.end_headers()
            self.wfile.write(body)

        def _client_ok_without_token(self):
            """같은 PC/같은 Wi-Fi(사설망)/Tailscale 에서 온 요청이고, 중간 프록시(터널)를 거치지 않았으면 코드 없이 허용"""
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
            if path == "/app" or path.startswith("/app/"):    # 제어판은 이 PC에서만
                if not state.app or not self._is_local_pc():
                    return self._send(403, "제어판은 이 PC에서만 열 수 있어요.".encode())
                return state.app.handle(self, "GET", path, qs, b"")
            path_token = None
            m = re.match(r"^/t/([^/]+)(/.*)?$", path)
            if m:                                     # /t/<코드>/... : 코드가 경로에 들어 있는 주소
                path_token, rest = m.group(1), m.group(2)
                if rest is None:                      # 끝의 / 가 없으면 붙여서 다시 열기 (상대 경로가 맞도록)
                    self.send_response(301)
                    self.send_header("Location", f"/t/{path_token}/")
                    self.end_headers()
                    return
                path = rest
            base = f"/t/{path_token}/" if path_token else "/"

            if path == "/connect":                    # 접속 안내(QR) 화면: 이 PC에서만
                if not self._is_local_pc():
                    return self._send(403, "이 화면은 서버를 실행한 PC에서만 볼 수 있어요.".encode())
                return self._send(200, connect_page(state, self.server.server_address[1]).encode("utf-8"),
                                  "text/html; charset=utf-8")
            if path == "/api/calendar.json":
                if not self._authorized(qs, path_token):
                    return self._send(401, json.dumps({"error": "접속 권한이 없어요. PC에 나온 QR 코드로 다시 열어 주세요"},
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
    if os.path.exists(cfg_path):  # 다음 실행에도 같은 코드를 쓰도록 저장
        with open(cfg_path, encoding="utf-8") as fh:
            raw = json.load(fh)
        raw["mobile_token"] = token
        with open(cfg_path, "w", encoding="utf-8") as fh:
            json.dump(raw, fh, ensure_ascii=False, indent=2)
    return token


# ---------------------------------------------------------------------------
# QR 코드 / 접속 안내 화면 (qrcode 패키지가 없으면 주소만 보여줌)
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
        print("  (QR 코드를 보려면: pip install qrcode)")
        return
    qr = qrcode.QRCode(border=1)
    qr.add_data(text)
    qr.make()
    try:
        qr.print_ascii(invert=True)
    except Exception:
        pass


def access_urls(state, port):
    """(이름, 주소, 설명) 목록"""
    urls = [("로컬 네트워크 (같은 Wi-Fi)", f"http://{lan_ip()}:{port}/", "코드 없이 열려요")]
    if state.public_url and state.token:
        urls.insert(0, ("외부 네트워크", f"{state.public_url}/t/{state.token}/", "어디서든 열려요 · 주소에 코드가 들어 있어요"))
    return urls


def connect_page(state, port):
    cards = []
    for name, url, note in access_urls(state, port):
        svg = qr_svg(url)
        qr = svg if svg else '<p class="noqr">QR을 보려면 PC에서 <code>pip install qrcode</code> 후 다시 실행하세요.</p>'
        cards.append(f'<section><h2>{name}</h2><div class="qr">{qr}</div><p class="note">{note}</p>'
                     f'<input readonly value="{url}" onclick="this.select()"></section>')
    if not state.public_url:
        cards.append('<section><h2>외부 네트워크에서 보려면</h2><p class="note">프로그램의 '
                     '<b>모바일 연동 → 외부 네트워크</b>를 켜면 어디서든 열리는 주소와 QR이 여기에 나타나요.</p></section>')
    return f"""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Warband Calendar - 휴대폰으로 열기</title>
<style>body{{font-family:system-ui,'Malgun Gothic',sans-serif;background:#0d0e14;color:#eee;margin:0;padding:24px}}
h1{{font-size:20px;margin:0 0 4px}} .sub{{color:#9aa;margin:0 0 18px}} main{{display:flex;flex-wrap:wrap;gap:18px}}
section{{background:#171a24;border:1px solid #2a2f40;border-radius:12px;padding:16px;width:280px}}
h2{{font-size:15px;margin:0 0 10px;color:#ffd100}} .qr svg{{width:100%;height:auto;background:#fff;border-radius:8px}}
.note{{color:#aab;font-size:13px;margin:10px 0 8px}} input{{width:100%;box-sizing:border-box;background:#0d0e14;color:#cde;border:1px solid #2a2f40;border-radius:6px;padding:6px;font-size:12px}}
code{{background:#0d0e14;padding:1px 5px;border-radius:4px}}</style>
<h1>휴대폰으로 열기</h1><p class="sub">휴대폰 카메라로 QR 코드를 찍으면 바로 열려요. 열린 뒤 브라우저 메뉴의 <b>홈 화면에 추가</b>를 누르면 앱처럼 쓸 수 있어요.</p>
<main>{''.join(cards)}</main></html>"""


# ---------------------------------------------------------------------------
# 집 밖에서도 보기: Cloudflare 임시 터널(cloudflared)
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
    """Windows 에서 검은 명령 창이 뜨지 않게 하는 옵션 (다른 OS 는 빈 값)"""
    if os.name != "nt" or not hasattr(subprocess, "STARTUPINFO"):
        return {}
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0  # SW_HIDE
    return {"creationflags": 0x08000000, "startupinfo": si}  # CREATE_NO_WINDOW


def start_tunnel(port, state, log=print):
    """cloudflared 를 창 없이 뒤에서 실행. 주소·오류는 log 로 알려 줌 (프로그램의 진행 기록)"""
    exe = find_cloudflared()
    if not exe:
        log("! cloudflared 를 찾지 못했어요. 한 번만 설치해 주세요:")
        log("    Windows:  winget install --id Cloudflare.cloudflared")
        log("    그 전까지는 로컬 네트워크(같은 Wi-Fi)에서만 열려요.")
        return None
    proc = subprocess.Popen([exe, "tunnel", "--url", f"http://localhost:{port}", "--no-autoupdate"],
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", **hidden_popen_kwargs())
    log("외부 접속 주소를 만드는 중이에요… (창 없이 뒤에서 실행돼요)")

    def reader():
        for line in proc.stdout:
            m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
            if m and not state.public_url:
                state.public_url = m.group(0)
                log(f"외부 접속 주소가 만들어졌어요: {state.public_url}/t/{state.token}/")
            elif " ERR " in line or "error" in line.lower() and "failed" in line.lower():
                log("  터널: " + line.strip()[:160])
        code = proc.wait()
        if state.public_url or code:
            log(f"외부 접속 터널이 끝났어요 (코드 {code}).")
        state.public_url = None
    threading.Thread(target=reader, daemon=True).start()
    return proc


def main(argv=None):
    ap = argparse.ArgumentParser(description="Warband Calendar 모바일 보기 서버")
    ap.add_argument("--config", default=w.DEFAULT_CONFIG)
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--no-token", action="store_true", help="접속 코드를 아예 쓰지 않기 (로컬 네트워크에서만 쓰세요, --tunnel 과는 함께 못 써요)")
    ap.add_argument("--require-token", action="store_true", help="로컬 네트워크에서도 접속 코드를 요구하기")
    ap.add_argument("--tunnel", action="store_true", help="외부에서 열리는 임시 주소 만들기 (cloudflared 필요)")
    ap.add_argument("--no-browser", action="store_true", help="QR 안내 화면을 자동으로 열지 않기")
    ap.add_argument("--export", metavar="FILE", help="JSON 파일로 한 번 내보내고 종료")
    args = ap.parse_args(argv)

    cfg = w.load_config(args.config)
    if args.export:
        db, _ = w.read_savedvars(cfg["savedvariables"])
        scores, gen, zones, main_zone = read_scores(cfg.get("addon_dir"))
        with open(args.export, "w", encoding="utf-8") as fh:
            json.dump(build_calendar(db, scores, gen, zones, main_zone), fh, ensure_ascii=False)
        print(f"내보냈어요: {args.export}")
        return
    if args.no_token and args.tunnel:
        raise SystemExit("--no-token 과 --tunnel 은 함께 쓸 수 없어요. (외부에 공개되면 누구나 볼 수 있어요)")

    token = None if args.no_token else ensure_token(cfg, args.config)
    port = args.port or int(cfg.get("mobile_port", 8765))
    state = State(cfg, token)
    if args.require_token:
        state.require_token = True
    server = ThreadingHTTPServer(("0.0.0.0", port), make_handler(state))
    print("== Warband Calendar 모바일 보기 ==")
    print(f"PC 에서 QR 안내:  http://localhost:{port}/connect")
    for name, url, note in access_urls(state, port):
        print(f"{name}:  {url}   ({note})")
    print_qr(access_urls(state, port)[-1][1])
    print("휴대폰 카메라로 QR을 찍어 열고, 브라우저 메뉴의 '홈 화면에 추가'를 누르면 앱처럼 쓸 수 있어요.")
    print("(처음에 Windows 방화벽 허용 창이 뜨면 '개인 네트워크'를 허용하세요. 종료: Ctrl+C)")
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
        print("종료")
    finally:
        if tunnel:
            tunnel.terminate()


if __name__ == "__main__":
    main()
