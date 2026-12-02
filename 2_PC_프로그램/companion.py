#!/usr/bin/env python3
"""
Warband Calendar Companion (PC 프로그램)

하나의 프로그램으로 다음을 모두 처리해요. 실행하면 브라우저에 제어판(http://localhost:8765/app)이 열려요.
  - 와우 폴더 자동 찾기 + 애드온 설치/업데이트
  - Warcraft Logs 로그 점수 동기화 (게임에서 로그아웃/리로드하면 자동으로)
  - 모바일 연동 (QR 코드, 외부 접속 터널)
  - 컴퓨터를 켤 때 자동 실행
설정은 %APPDATA%\\WarbandCalendar\\config.json 에 저장돼요. (비밀키는 이 PC 밖으로 나가지 않아요)
"""
import argparse
import contextlib
import io
import json
import os
import secrets
import shutil
import socket
import string
import sys
import subprocess
import threading
import time
import urllib.request
import webbrowser
from collections import deque
from http.server import ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import calendar_server as cs
import wcl_sync as w
import updater as up

APP_NAME = "WarbandCalendar"
VERSION = "1.2"                                    # GitHub 릴리스 태그(v1.2)와 같은 번호 (자동 빌드가 태그로 바꿔 넣음)
HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLE = getattr(sys, "_MEIPASS", HERE)           # PyInstaller 로 묶었을 때 파일이 풀리는 위치
FROZEN = bool(getattr(sys, "frozen", False))

DEFAULTS = {"client_id": "", "client_secret": "", "region": "kr", "wow_dir": "", "auto_sync": True,
            "cache_hours": 12, "port": 8765, "mobile_token": "", "realm_aliases": {}, "zones": {},
            "zone_id": 0, "locale_domain": "ko", "mobile_require_token": False,
            "drive_export": False, "drive_dir": "", "drive_pdf": True, "gas_url": "", "gas_ver": 0,
            "update_check": True, "skip_version": ""}

REPORT_NAME = "레이드 응답 현황.pdf"


# ---------------------------------------------------------------------------
# 구글 드라이브 (PC용 Google Drive 가 만든 폴더에 PDF 를 쓰면 자동으로 올라감)
# ---------------------------------------------------------------------------
def write_atomic(path, data):
    """다 쓴 뒤 바꿔 끼움 (드라이브가 반쯤 쓴 파일을 올리지 않게)"""
    tmp = path + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    os.replace(tmp, path)


def viewer_html():
    """폰 화면(mobile/index.html)을 앱스 스크립트용으로 (PC 서버 전용 링크는 뺌)"""
    with open(os.path.join(BUNDLE, "mobile", "index.html"), encoding="utf-8") as fh:
        html = fh.read()
    html = html.replace('<link rel="manifest" href="manifest.webmanifest">\n', "")
    html = html.replace('<link rel="apple-touch-icon" href="apple-touch-icon.png">\n', "")
    return html


def gas_version(code=None):
    """Code.gs 맨 위의 SCRIPT_VERSION 번호 (모바일 웹 페이지 코드가 바뀌었는지 비교용)"""
    import re
    try:
        m = re.search(r"SCRIPT_VERSION\s*=\s*(\d+)", code if code is not None else gas_code())
        return int(m.group(1)) if m else 0
    except Exception:
        return 0


def gas_code():
    with open(os.path.join(BUNDLE, "apps_script", "Code.gs"), encoding="utf-8") as fh:
        return fh.read()


def find_drive_dirs():
    """PC용 Google Drive 의 '내 드라이브' 폴더 후보"""
    out, home = [], os.path.expanduser("~")
    names = ("My Drive", "내 드라이브")
    if os.name == "nt":
        for letter in "GHIJKLMNOPQRSTUVWXYZDEF":
            for n in names:
                out.append(f"{letter}:\\{n}")
    for base in (os.path.join(home, "Google Drive"), home):
        for n in names:
            out.append(os.path.join(base, n))
    out.append(os.path.join(home, "Google Drive"))
    cloud = os.path.join(home, "Library", "CloudStorage")             # macOS
    if os.path.isdir(cloud):
        for d in sorted(os.listdir(cloud)):
            if d.startswith("GoogleDrive"):
                for n in names:
                    out.append(os.path.join(cloud, d, n))
    seen, found = set(), []
    for pth in out:
        key = os.path.normcase(pth)
        if key not in seen and os.path.isdir(pth):
            seen.add(key)
            found.append(pth)
    return found


def appdir():
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, APP_NAME)
    os.makedirs(path, exist_ok=True)
    return path


# ---------------------------------------------------------------------------
# 비밀키 보호: Windows 에서는 DPAPI 로 암호화해서 저장 (이 PC/이 Windows 계정에서만 복호화 가능)
# ---------------------------------------------------------------------------
def _dpapi(data, protect):
    import ctypes
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]

    buf = ctypes.create_string_buffer(data, len(data))
    blob_in = Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    blob_out = Blob()
    fn = ctypes.windll.crypt32.CryptProtectData if protect else ctypes.windll.crypt32.CryptUnprotectData
    if not fn(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
        raise OSError("DPAPI 실패")
    out = ctypes.string_at(blob_out.pbData, blob_out.cbData)
    ctypes.windll.kernel32.LocalFree(blob_out.pbData)
    return out


def protect_secret(text):
    """암호화된 문자열(dpapi:...)을 돌려줌. 지원하지 않는 환경이면 None"""
    if os.name != "nt" or not text:
        return None
    try:
        import base64
        return "dpapi:" + base64.b64encode(_dpapi(text.encode("utf-8"), True)).decode("ascii")
    except Exception:
        return None


def unprotect_secret(token):
    import base64
    return _dpapi(base64.b64decode(token[len("dpapi:"):]), False).decode("utf-8")


# ---------------------------------------------------------------------------
# 설정
# ---------------------------------------------------------------------------
class Config:
    def __init__(self, path):
        self.path = path
        self.data = dict(DEFAULTS)
        self.secret_error = False
        if os.path.exists(path):
            try:
                with open(path, encoding="utf-8") as fh:
                    self.data.update(json.load(fh))
            except (OSError, ValueError):
                pass
        enc = self.data.pop("client_secret_enc", "")
        if enc.startswith("dpapi:"):
            try:
                self.data["client_secret"] = unprotect_secret(enc)
            except Exception:
                self.data["client_secret"] = ""   # 다른 PC/다른 Windows 계정으로 옮긴 경우
                self.secret_error = True
        if not self.data.get("mobile_token"):
            self.data["mobile_token"] = secrets.token_urlsafe(9)
            self.save()

    def save(self):
        out = dict(self.data)
        secret = out.pop("client_secret", "")
        if secret:
            enc = protect_secret(secret)
            if enc:
                out["client_secret_enc"] = enc    # 암호화해서 저장 (파일을 봐도 비밀키가 보이지 않아요)
            else:
                out["client_secret"] = secret     # 암호화를 못 쓰는 환경: 그대로 저장
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)
        try:
            os.chmod(self.path, 0o600)
        except OSError:
            pass

    def engine(self):
        """wcl_sync / calendar_server 가 쓰는 형태의 설정"""
        e = dict(self.data)
        wow = (self.data.get("wow_dir") or "").replace("\\", "/").rstrip("/")
        e["savedvariables"] = f"{wow}/WTF/Account/*/SavedVariables/WarbandCalendar.lua" if wow else ""
        e["addon_dir"] = f"{wow}/Interface/AddOns/WarbandCalendar" if wow else ""
        return e


# ---------------------------------------------------------------------------
# 와우 폴더 찾기 / 애드온 설치
# ---------------------------------------------------------------------------
def normalize_wow_dir(path):
    """사용자가 넣은 경로를 '_retail_' 폴더로 정리. 올바르지 않으면 ''"""
    if not path:
        return ""
    p = os.path.normpath(os.path.expanduser(path.strip().strip('"')))
    for cand in (p, os.path.join(p, "_retail_")):
        if os.path.isdir(os.path.join(cand, "Interface")) and os.path.basename(cand).lower() in ("_retail_", "_ptr_", "_xptr_"):
            return cand.replace("\\", "/")
    parent = os.path.dirname(p)
    if os.path.isdir(os.path.join(p, "Interface", "AddOns")):
        return p.replace("\\", "/")
    if os.path.basename(p).lower() in ("interface", "wtf") and os.path.isdir(os.path.join(parent, "Interface")):
        return parent.replace("\\", "/")
    grand = os.path.dirname(parent)
    if os.path.basename(p).lower() == "addons" and os.path.basename(parent).lower() == "interface" and os.path.isdir(os.path.join(grand, "Interface")):
        return grand.replace("\\", "/")
    return ""


def detect_wow():
    roots = []
    if os.name == "nt":
        try:
            import winreg
            for hive, key in ((winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Blizzard Entertainment\World of Warcraft"),
                              (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Blizzard Entertainment\World of Warcraft")):
                try:
                    with winreg.OpenKey(hive, key) as k:
                        roots.append(winreg.QueryValueEx(k, "InstallPath")[0])
                except OSError:
                    pass
        except ImportError:
            pass
        for d in string.ascii_uppercase:
            if os.path.exists(f"{d}:\\"):
                for sub in ("Program Files (x86)\\World of Warcraft", "Program Files\\World of Warcraft",
                            "World of Warcraft", "Games\\World of Warcraft", "Blizzard\\World of Warcraft"):
                    roots.append(f"{d}:\\{sub}")
    else:
        roots += ["/Applications/World of Warcraft", os.path.expanduser("~/Games/World of Warcraft")]
    found = []
    for r in roots:
        n = normalize_wow_dir(r)
        if n and n not in found:
            found.append(n)
    return found


ADDON_DIR_NAME = "1_게임에_넣을_애드온"                    # 압축 파일 안의 '게임에 넣을 애드온' 폴더


def addon_source():
    parent = os.path.normpath(os.path.join(HERE, ".."))
    cands = [os.path.join(BUNDLE, "addon", "WarbandCalendar"), os.path.join(HERE, "addon", "WarbandCalendar"),
             os.path.join(parent, ADDON_DIR_NAME, "WarbandCalendar")]
    try:                                                   # 폴더 이름을 바꿨어도 옆 폴더에서 찾기
        cands += [os.path.join(parent, d, "WarbandCalendar") for d in sorted(os.listdir(parent))]
    except OSError:
        pass
    cands.append(parent)                                   # 예전 구성(애드온 폴더 안에 tools)
    for cand in cands:
        if os.path.exists(os.path.join(cand, "WarbandCalendar.toc")):
            return cand
    return None


def toc_version(folder):
    try:
        with open(os.path.join(folder, "WarbandCalendar.toc"), encoding="utf-8") as fh:
            for line in fh:
                if line.lower().startswith("## version:"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return None


def file_fingerprint(path):
    try:
        with open(path, "rb") as fh:
            data = fh.read()
        return len(data), hash(data)
    except OSError:
        return None


def install_addon(wow_dir):
    src = addon_source()
    if not src:
        raise RuntimeError("프로그램에 애드온 파일이 들어 있지 않아요.")
    dst = os.path.join(wow_dir, "Interface", "AddOns", "WarbandCalendar")
    os.makedirs(dst, exist_ok=True)
    for name in ("WarbandCalendar.toc", "WarbandCalendar.lua"):
        target = os.path.join(dst, name)
        if os.path.exists(target) and file_fingerprint(target) != file_fingerprint(os.path.join(src, name)):
            shutil.copy2(target, target + ".bak")           # 이전 파일은 .bak 으로 남겨 둠
        shutil.copy2(os.path.join(src, name), target)
    data_target = os.path.join(dst, "WarbandCalendarData.lua")
    if not os.path.exists(data_target):                      # 이미 받아 둔 로그 점수는 지우지 않음
        shutil.copy2(os.path.join(src, "WarbandCalendarData.lua"), data_target)
    return dst


# ---------------------------------------------------------------------------
# 외부 접속(cloudflared) 관리: 창 없이 실행되므로 프로그램이 직접 끄고 정리함
# ---------------------------------------------------------------------------
def _pid_file():
    return os.path.join(appdir(), "tunnel.pid")


def remember_tunnel_pid(pid):
    try:
        if pid:
            with open(_pid_file(), "w") as fh:
                fh.write(str(pid))
        elif os.path.exists(_pid_file()):
            os.remove(_pid_file())
    except OSError:
        pass


def stop_tunnel(proc):
    """터널 끄기 (안 꺼지면 강제로)"""
    try:
        proc.terminate()
        proc.wait(timeout=5)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def kill_stale_tunnel(log=None):
    """지난번에 프로그램이 비정상 종료돼 남아 있는 cloudflared 를 정리 (창이 없어서 사용자가 끌 수 없음)"""
    try:
        with open(_pid_file()) as fh:
            pid = int(fh.read().strip() or 0)
    except (OSError, ValueError):
        return
    remember_tunnel_pid(None)
    if not pid or os.name != "nt":
        return
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], capture_output=True, text=True,
                             timeout=10, **cs.hidden_popen_kwargs()).stdout.lower()
        if "cloudflared" in out:
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, timeout=10, **cs.hidden_popen_kwargs())
            if log:
                log("지난번에 남아 있던 터널 프로그램을 정리했어요.")
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 시작 프로그램 등록 (Windows)
# ---------------------------------------------------------------------------
def startup_dir():
    return os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs", "Startup")


def autostart_path():
    return os.path.join(startup_dir(), "WarbandCalendarCompanion.vbs") if os.name == "nt" else None


def set_autostart(enable, target_dir=None):
    path = os.path.join(target_dir, "WarbandCalendarCompanion.vbs") if target_dir else autostart_path()
    if not path:
        raise RuntimeError("시작 프로그램 등록은 Windows 에서만 지원해요.")
    if not enable:
        if os.path.exists(path):
            os.remove(path)
        return False
    if FROZEN:
        cmd = f'"""{sys.executable}"" --minimized"'
    else:
        py = sys.executable
        if py.lower().endswith("python.exe") and os.path.exists(py[:-10] + "pythonw.exe"):
            py = py[:-10] + "pythonw.exe"
        cmd = f'"""{py}"" ""{os.path.join(HERE, "companion.py")}"" --minimized"'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write('Set sh = CreateObject("WScript.Shell")\r\n'
                 f'sh.CurrentDirectory = "{HERE}"\r\n'
                 f'sh.Run {cmd}, 0, False\r\n')
    return True


# ---------------------------------------------------------------------------
# 제어판 로직
# ---------------------------------------------------------------------------
class LogWriter(io.TextIOBase):
    def __init__(self, sink):
        self.sink, self.buf = sink, ""

    def write(self, text):
        self.buf += text
        while "\n" in self.buf:
            line, self.buf = self.buf.split("\n", 1)
            if line.strip():
                self.sink(line.rstrip())
        return len(text)

    def flush(self):
        pass


class App:
    def __init__(self, cfg, state, server_port, client_factory=None):
        self.cfg, self.state, self.port = cfg, state, server_port
        self._score_cache = (None, 0, 0, 0)
        self.factory = client_factory or w.WCL
        self.lines, self.seq = deque(maxlen=600), 0
        self.lock = threading.Lock()
        self.sync_lock = threading.Lock()
        self.syncing = False
        self.last = {"time": None, "ok": None, "msg": "", "count": 0}
        self.export_last = {"time": None, "ok": None, "msg": "", "path": None}
        self.export_lock = threading.Lock()
        self.tunnel = None
        self.stop = threading.Event()
        self.shutdown_cb = None
        self.detected = []
        self._reported = set()
        self.update = {"checked": None, "latest": None, "available": False, "error": None}
        self.update_job = {"state": "idle", "got": 0, "total": 0, "error": None}
        self._update_logged = None
        threading.Thread(target=self.detect_async, daemon=True).start()
        w.CACHE_FILE = os.path.join(os.path.dirname(cfg.path), "wcl_cache.json")
        self.refresh_engine()

    # --- 공통
    def log(self, msg):
        with self.lock:
            self.seq += 1
            self.lines.append((self.seq, time.strftime("%H:%M:%S"), msg))

    def refresh_engine(self):
        self.state.cfg.clear()
        self.state.cfg.update(self.cfg.engine())
        self.state.sig = None
        self.state.require_token = bool(self.cfg.data.get("mobile_require_token"))
        self.state.token = self.cfg.data.get("mobile_token") or None

    def creds_ok(self):
        d = self.cfg.data
        return bool(d["client_id"] and d["client_secret"])

    # --- 상태
    def detect_async(self):
        """와우 설치 폴더 찾기 (드라이브를 훑으므로 백그라운드에서 한 번만)"""
        try:
            self.detected = detect_wow()
        except Exception:
            self.detected = []

    def scores_info(self, addon_dir):
        """(점수 개수, 생성 시각) - 파일이 바뀔 때만 다시 읽음"""
        path = os.path.join(addon_dir, "WarbandCalendarData.lua") if addon_dir else None
        if not path or not os.path.exists(path):
            return 0, 0
        mtime = os.path.getmtime(path)
        if self._score_cache[0] == path and self._score_cache[1] == mtime:
            return self._score_cache[2], self._score_cache[3] if len(self._score_cache) > 3 else 0
        try:
            scores, gen = cs.read_scores(addon_dir)[:2]
            self._score_cache = (path, mtime, len(scores), gen)
            return len(scores), gen
        except Exception:
            return 0, 0

    def _safe(self, label, fn, default):
        """한 항목의 오류가 화면 전체를 멈추지 않게: 오류는 기록(진행 기록 + app.log)하고 기본값을 돌려줌"""
        try:
            return fn()
        except Exception as exc:
            if label not in self._reported:
                self._reported.add(label)
                self.log(f"! 상태 확인 오류({label}): {exc.__class__.__name__}: {exc}")
                log_crash()
            return default

    def status(self):
        try:
            self.check_tunnel()
        except Exception:
            pass
        d = self.cfg.data
        wow = d.get("wow_dir") or ""
        eng = self.cfg.engine()
        S = self._safe
        src = S("애드온 파일", addon_source, None)
        installed_dir = os.path.join(wow, "Interface", "AddOns", "WarbandCalendar") if wow else None
        installed = S("설치 확인", lambda: bool(installed_dir and os.path.exists(os.path.join(installed_dir, "WarbandCalendar.toc"))), False)
        needs_update = S("업데이트 확인", lambda: bool(installed and src and file_fingerprint(os.path.join(installed_dir, "WarbandCalendar.lua"))
                                                    != file_fingerprint(os.path.join(src, "WarbandCalendar.lua"))), False)
        sv = S("저장 파일", lambda: w.newest_savedvars(eng["savedvariables"]) if eng["savedvariables"] else None, None)
        sc_count, sc_gen = S("점수 파일", lambda: self.scores_info(eng["addon_dir"]), (0, 0))
        urls = S("접속 주소", lambda: [{"name": n, "url": u, "note": note} for n, u, note in cs.access_urls(self.state, self.port)], [])
        return {
            "version": VERSION, "platform": os.name, "frozen": FROZEN, "now": time.time(),
            "config": {"client_id": d["client_id"], "has_secret": bool(d["client_secret"]), "region": d["region"],
                       "auto_sync": d["auto_sync"], "wow_dir": wow},
            "wow": {"valid": bool(wow and os.path.isdir(os.path.join(wow, "Interface"))), "detected": list(self.detected) if not wow else []},
            "addon": {"installed": installed, "version": S("설치된 버전", lambda: toc_version(installed_dir) if installed else None, None),
                      "bundled": S("애드온 버전", lambda: toc_version(src) if src else None, None),
                      "has_source": bool(src), "needs_update": needs_update},
            "save": {"found": bool(sv), "mtime": S("저장 파일 시각", lambda: os.path.getmtime(sv) if sv else None, None)},
            "scores": {"count": sc_count, "generated": sc_gen},
            "sync": {"running": self.syncing, "last": self.last, "creds": self.creds_ok()},
            "server": {"port": self.port, "urls": urls, "token_required": bool(self.state.require_token)},
            "tunnel": {"on": bool(self.tunnel), "url": self.state.public_url, "installed": S("cloudflared", lambda: bool(cs.find_cloudflared()), False)},
            "autostart": S("자동 실행", lambda: bool(autostart_path() and os.path.exists(autostart_path())), False),
            "drive": {"on": bool(d.get("drive_export")), "dir": d.get("drive_dir") or "", "pdf": d.get("drive_pdf", True),
                      "gas_url": d.get("gas_url") or "",
                      "target": S("드라이브 폴더", self.drive_target, ""), "last": self.export_last},
            "update": dict(self.update, on=bool(d.get("update_check", True)), skip=d.get("skip_version") or "",
                           job=dict(self.update_job), can_self=bool(FROZEN and os.name == "nt")),
            "gas": {"need": int(d.get("gas_ver") or 0), "bundled": gas_version()},
            "config_path": self.cfg.path,
        }

    def diagnostics(self):
        """문제가 생겼을 때 보여줄 환경 정보 (비밀키는 넣지 않음)"""
        import platform
        info = [f"Warband Calendar Companion {VERSION}", f"Python {sys.version.split()[0]} / {platform.platform()}", f"frozen={FROZEN}"]
        for mod in ("tkinter", "requests", "lupa", "qrcode", "reportlab"):
            try:
                __import__(mod)
                info.append(f"{mod}: OK")
            except Exception as exc:
                info.append(f"{mod}: 없음 ({exc.__class__.__name__})")
        info.append(f"설정 파일: {self.cfg.path}")
        info.append(f"와우 폴더: {self.cfg.data.get('wow_dir') or '(없음)'}")
        info.append(f"애드온 원본: {addon_source() or '(없음)'}")
        try:
            with open(os.path.join(os.path.dirname(self.cfg.path), "app.log"), encoding="utf-8") as fh:
                tail = fh.read()[-1500:]
            info.append("--- app.log (끝부분) ---\n" + tail)
        except OSError:
            info.append("app.log 없음")
        return "\n".join(info)

    # --- 동작
    def sync_now(self, reason="수동"):
        if not self.sync_lock.acquire(blocking=False):
            return False
        self.syncing = True
        try:
            self.log(f"동기화 시작 ({reason})")
            eng = self.cfg.engine()
            if not eng["savedvariables"]:
                raise RuntimeError("먼저 와우 폴더를 지정해 주세요.")
            if not self.creds_ok():
                raise RuntimeError("Warcraft Logs 클라이언트 ID/비밀키를 먼저 저장해 주세요.")
            writer = LogWriter(self.log)
            with contextlib.redirect_stdout(writer):
                db, _ = w.read_savedvars(eng["savedvariables"])
                scores = w.sync(eng, db, client_factory=self.factory)
            self.last = {"time": time.time(), "ok": True, "count": len(scores) if scores else 0,
                         "msg": f"{len(scores)}명의 점수를 저장했어요." if scores else "조회할 공격대 일정이 없거나 새 점수가 없어요."}
        except (Exception, SystemExit) as exc:
            msg = str(exc) or exc.__class__.__name__
            self.last = {"time": time.time(), "ok": False, "count": 0, "msg": msg}
            self.log("! " + msg)
        finally:
            self.syncing = False
            self.sync_lock.release()
            self.state.sig = None
        if self.cfg.data.get("drive_export"):
            self.export_report("점수 갱신")
        return True

    # ---- 구글 드라이브로 응답 현황 PDF 내보내기 ----
    def drive_target(self):
        d = self.cfg.data.get("drive_dir") or ""
        if not d:
            found = find_drive_dirs()
            d = found[0] if found else ""
        return d

    def export_report(self, reason="수동"):
        """응답 현황 PDF 를 구글 드라이브 폴더에 씀 (PC용 Google Drive 가 올려 줌)"""
        if not self.export_lock.acquire(blocking=False):
            return {"ok": False, "msg": "이미 만드는 중이에요."}
        try:
            base = self.drive_target()
            if not base or not os.path.isdir(base):
                raise RuntimeError("Google Drive 폴더를 찾지 못했어요. PC용 Google Drive 를 설치하고 로그인하거나, 폴더를 직접 골라 주세요.")
            self.state.sig = None                                  # 최신 저장 파일로 다시 읽음
            payload = self.state.calendar_json()
            cal = json.loads(payload.decode("utf-8"))
            folder = os.path.join(base, "WarbandCalendar")
            os.makedirs(folder, exist_ok=True)
            # 1) 모바일 웹 페이지(앱스 스크립트)가 읽는 데이터와 화면
            write_atomic(os.path.join(folder, "calendar.json"), payload)
            write_atomic(os.path.join(folder, "viewer.html"), viewer_html())
            done = ["모바일 웹 페이지 데이터"]
            path = os.path.join(folder, "calendar.json")
            # 2) 오프라인용 PDF (설정에서 끌 수 있음)
            n = sum(1 for _ in cal.get("events", []))
            if self.cfg.data.get("drive_pdf", True):
                import report_pdf
                path = os.path.join(folder, REPORT_NAME)
                n = report_pdf.build_report(cal, path)
                done.append("PDF")
            self.export_last = {"time": time.time(), "ok": True, "path": folder, "msg": " · ".join(done) + f" 저장 (일정 {n}개)"}
            self.log(f"Google Drive에 저장했어요 ({reason}): {folder}")
            return {"ok": True, "msg": f"저장했어요 ({', '.join(done)}) · {folder}"}
        except Exception as exc:
            msg = str(exc) or exc.__class__.__name__
            self.export_last = {"time": time.time(), "ok": False, "path": None, "msg": msg}
            self.log("! 응답 현황 PDF: " + msg)
            return {"ok": False, "msg": msg}
        finally:
            self.export_lock.release()

    def set_drive(self, on=None, folder=None):
        if folder is not None:
            self.cfg.data["drive_dir"] = folder
        if on is not None:
            self.cfg.data["drive_export"] = bool(on)
        self.cfg.save()
        if self.cfg.data["drive_export"]:
            threading.Thread(target=self.export_report, args=("켜기",), daemon=True).start()
        return {"ok": True}

    # --- 새 버전 확인 / 자동 업데이트
    def check_update(self, manual=False):
        info = up.check(VERSION)
        self.update = info
        if info.get("available") and self._update_logged != info["latest"]:
            self._update_logged = info["latest"]
            self.log(f"새 버전이 나왔어요: {VERSION} → {info['latest']}")
        elif manual:
            self.log(info["error"] or f"지금이 최신 버전이에요 ({VERSION}).")
        return info

    def update_loop(self):
        if self.stop.wait(5):
            return
        while True:
            if self.cfg.data.get("update_check", True):
                self.check_update()
            if self.stop.wait(6 * 3600):                      # 6시간마다
                return

    def set_update_check(self, on):
        self.cfg.data["update_check"] = bool(on); self.cfg.save()

    def skip_update(self, version):
        self.cfg.data["skip_version"] = version or ""; self.cfg.save()

    def apply_update(self):
        """새 exe 를 받아 바꾸고 다시 켬. 성공하면 이 프로그램을 끔"""
        job = self.update_job
        if job["state"] == "busy":
            return False
        job.update(state="busy", got=0, total=self.update.get("exe_size") or 0, error=None)

        def prog(got, total):
            job["got"], job["total"] = got, total or job["total"]
        try:
            self.log(f"새 버전({self.update.get('latest')}) 내려받는 중…")
            up.install_and_restart(self.update, prog)
            job["state"] = "done"
            self.log("업데이트를 마쳤어요. 새 버전으로 다시 켜요.")
            if self.shutdown_cb:
                self.shutdown_cb()
            return True
        except Exception as exc:
            job.update(state="error", error=str(exc))
            self.log(f"! 업데이트 실패: {exc}")
            log_crash()
            return False

    def auto_loop(self):
        last = None
        while not self.stop.wait(15):
            try:
                want_sync = self.cfg.data["auto_sync"] and self.creds_ok()
                want_pdf = self.cfg.data.get("drive_export")
                if not (want_sync or want_pdf):
                    continue
                path = w.newest_savedvars(self.cfg.engine()["savedvariables"] or "")
                if not path:
                    continue
                st = os.stat(path)
                sig = (path, st.st_mtime, st.st_size)
                if sig != last and time.time() - st.st_mtime > 3:   # 게임이 쓰는 중이면 잠깐 기다림
                    first = last is None
                    last = sig
                    if want_sync:
                        self.sync_now("저장 파일이 바뀜")          # 끝나면 PDF 도 다시 만듦
                    elif want_pdf and not (first and self.export_last["time"]):
                        self.export_report("저장 파일이 바뀜")
            except Exception as exc:
                self.log("! 자동 동기화 오류: " + str(exc))

    def test_credentials(self):
        d = self.cfg.data
        if not self.creds_ok():
            return {"ok": False, "msg": "클라이언트 ID와 비밀키를 입력해 주세요."}
        try:
            self.factory("www", d["client_id"], d["client_secret"]).token()
            return {"ok": True, "msg": "연결됐어요. 키가 올바른 것 같아요."}
        except SystemExit as exc:
            return {"ok": False, "msg": str(exc)}
        except Exception as exc:
            return {"ok": False, "msg": f"확인하지 못했어요(인터넷 연결을 확인하세요): {exc}"}

    def set_tunnel(self, on):
        if on and not self.tunnel:
            kill_stale_tunnel(self.log)
            self.tunnel = cs.start_tunnel(self.port, self.state, log=self.log)
            if not self.tunnel:
                return {"ok": False, "msg": "cloudflared 가 설치돼 있지 않아요. 설치 후 다시 켜 주세요."}
            remember_tunnel_pid(self.tunnel.pid)
        elif not on and self.tunnel:
            stop_tunnel(self.tunnel)
            self.tunnel, self.state.public_url = None, None
            remember_tunnel_pid(None)
        return {"ok": True}

    def check_tunnel(self):
        """터널 프로그램이 스스로 꺼졌으면 스위치도 끔"""
        if self.tunnel and self.tunnel.poll() is not None:
            self.tunnel, self.state.public_url = None, None
            remember_tunnel_pid(None)
            self.log("! 외부 접속가 끊어졌어요. 다시 켜 주세요.")

    # --- HTTP
    def _json(self, h, obj, code=200):
        h._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def handle(self, h, method, path, qs, body):
        host = (h.headers.get("Host") or "").split(":")[0].lower()
        if host not in ("localhost", "127.0.0.1", "[::1]"):            # DNS rebinding 방지
            return h._send(403, b"forbidden")
        if method == "POST" and h.headers.get("X-WB-App") != "1":      # 다른 웹사이트가 몰래 호출하지 못하게
            return h._send(403, b"forbidden")
        if method == "GET" and path in ("/app", "/app/"):
            with open(os.path.join(BUNDLE, "app", "index.html"), "rb") as fh:
                return h._send(200, fh.read(), "text/html; charset=utf-8")
        if not path.startswith("/app/api/"):
            return h._send(404, b"not found")
        name = path[len("/app/api/"):]
        data = {}
        if method == "POST" and body:
            try:
                data = json.loads(body.decode("utf-8"))
            except ValueError:
                return self._json(h, {"ok": False, "msg": "잘못된 요청이에요."}, 400)
        try:
            return self.route(h, method, name, qs, data)
        except Exception as exc:
            self.log("! " + str(exc))
            return self._json(h, {"ok": False, "msg": str(exc)}, 500)

    def route(self, h, method, name, qs, data):
        d = self.cfg.data
        if method == "GET":
            if name == "status":
                return self._json(h, self.status())
            if name == "ping":
                return self._json(h, {"ok": True, "app": APP_NAME})
            if name == "log":
                since = int((qs.get("since") or ["0"])[0])
                with self.lock:
                    items = [{"i": i, "t": t, "m": m} for i, t, m in self.lines if i > since]
                return self._json(h, {"lines": items, "seq": self.seq})
            if name == "qr":
                svg = cs.qr_svg((qs.get("u") or [""])[0])
                if not svg:
                    return h._send(404, b"qrcode package missing")
                return h._send(200, svg.encode("utf-8"), "image/svg+xml")
            return h._send(404, b"not found")
        if name == "config":
            for k in ("client_id", "region", "auto_sync"):
                if k in data:
                    d[k] = data[k]
            if data.get("client_secret"):
                d["client_secret"] = data["client_secret"].strip()
            if "client_id" in data:
                d["client_id"] = str(data["client_id"]).strip()
            self.cfg.save(); self.refresh_engine()
            return self._json(h, {"ok": True})
        if name == "wow-dir":
            n = normalize_wow_dir(data.get("path", ""))
            if not n:
                return self._json(h, {"ok": False, "msg": "그 폴더에서 와우(_retail_) 를 찾지 못했어요. 예: D:/Games/World of Warcraft"})
            d["wow_dir"] = n; self.cfg.save(); self.refresh_engine()
            self.log(f"와우 폴더: {n}")
            return self._json(h, {"ok": True})
        if name == "install-addon":
            if not d["wow_dir"]:
                return self._json(h, {"ok": False, "msg": "먼저 와우 폴더를 지정해 주세요."})
            dst = install_addon(d["wow_dir"])
            self.log(f"애드온을 설치했어요: {dst}")
            self.state.sig = None
            return self._json(h, {"ok": True, "msg": "설치했어요. 게임에서 /reload 하거나 다시 접속하세요."})
        if name == "test-credentials":
            return self._json(h, self.test_credentials())
        if name == "sync":
            started = False
            if not self.syncing:
                threading.Thread(target=self.sync_now, daemon=True).start()
                started = True
            return self._json(h, {"ok": True, "started": started})
        if name == "tunnel":
            return self._json(h, self.set_tunnel(bool(data.get("on"))))
        if name == "autostart":
            try:
                on = set_autostart(bool(data.get("on")))
            except RuntimeError as exc:
                return self._json(h, {"ok": False, "msg": str(exc)})
            return self._json(h, {"ok": True, "on": on})
        if name == "quit":
            self.log("프로그램을 종료해요")
            if self.shutdown_cb:
                threading.Thread(target=self.shutdown_cb, daemon=True).start()
            return self._json(h, {"ok": True})
        return self._json(h, {"ok": False, "msg": "알 수 없는 요청이에요."}, 404)


# ---------------------------------------------------------------------------
# 실행
# ---------------------------------------------------------------------------
def already_running(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/app/api/ping", timeout=1.5) as r:
            return json.loads(r.read()).get("app") == APP_NAME
    except Exception:
        return False


def log_crash():
    """프로그램이 멈추는 오류가 나면 app.log 에 남겨서 원인을 찾을 수 있게 함"""
    import traceback
    try:
        with open(os.path.join(appdir(), "app.log"), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("[%Y-%m-%d %H:%M:%S]\n") + traceback.format_exc() + "\n")
    except OSError:
        pass


def main(argv=None):
    ap = argparse.ArgumentParser(description="Warband Calendar Companion")
    ap.add_argument("--minimized", action="store_true", help="작게 줄여서 시작 (자동 실행용)")
    ap.add_argument("--no-gui", action="store_true", help="창 없이 실행 (제어판은 브라우저로)")
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--config-dir", default=None, help="설정 폴더 (기본: %APPDATA%/WarbandCalendar)")
    ap.add_argument("--after-update", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.after_update:
        threading.Thread(target=up.cleanup_old, daemon=True).start()

    folder = args.config_dir or appdir()
    os.makedirs(folder, exist_ok=True)
    cfg = Config(os.path.join(folder, "config.json"))
    port = args.port or int(cfg.data.get("port", 8765))
    gui = None
    if not args.no_gui:
        try:
            import gui
        except Exception:
            gui = None                                   # tkinter 가 없으면 브라우저 제어판으로
    if args.after_update:                                   # 예전 버전이 완전히 꺼질 때까지 잠깐 기다림
        for _ in range(50):
            if not already_running(port):
                break
            time.sleep(0.5)
    else:
        threading.Thread(target=up.cleanup_old, daemon=True).start()
    if already_running(port):
        msg = "Warband Calendar 가 이미 실행 중이에요. 작업 표시줄이나 알림 영역을 확인해 주세요."
        print(msg)
        if gui and not args.minimized:                   # 자동 실행(--minimized) 때는 조용히 끝냄
            try:
                import tkinter
                from tkinter import messagebox
                r = tkinter.Tk(); r.withdraw()
                messagebox.showinfo("Warband Calendar", msg)
                r.destroy()
            except Exception:
                pass
        elif not args.minimized:
            webbrowser.open(f"http://localhost:{port}/app")
        return
    if not cfg.data["wow_dir"]:                              # 처음 실행: 와우 폴더 자동 탐지
        found = detect_wow()
        if found:
            cfg.data["wow_dir"] = found[0]; cfg.save()
    state = cs.State(cfg.engine(), cfg.data["mobile_token"])
    app = App(cfg, state, port)
    state.app = app
    server = ThreadingHTTPServer(("0.0.0.0", port), cs.make_handler(state))
    app.shutdown_cb = lambda: (app.stop.set(), server.shutdown())
    threading.Thread(target=app.auto_loop, daemon=True).start()
    threading.Thread(target=app.update_loop, daemon=True).start()
    if args.after_update:
        app.log(f"새 버전({VERSION})으로 업데이트했어요.")

    def stop_all():
        app.stop.set()
        if app.tunnel:
            stop_tunnel(app.tunnel)
            remember_tunnel_pid(None)
        threading.Thread(target=server.shutdown, daemon=True).start()

    if gui:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        print(f"== Warband Calendar Companion {VERSION} ==")
        gui.run(app, cfg, stop_all, minimized=args.minimized)
        return
    print(f"== Warband Calendar Companion {VERSION} ==")
    print(f"제어판: http://localhost:{port}/app")
    print("이 창을 닫으면 프로그램이 종료돼요. (제어판의 '종료' 버튼도 같아요)")
    if not args.minimized:
        threading.Timer(0.8, lambda: webbrowser.open(f"http://localhost:{port}/app")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if app.tunnel:
            stop_tunnel(app.tunnel)
            remember_tunnel_pid(None)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log_crash()
        try:
            import tkinter
            from tkinter import messagebox
            r = tkinter.Tk(); r.withdraw()
            messagebox.showerror("Warband Calendar", "프로그램에 오류가 생겼어요.\n자세한 내용은 다음 파일에 기록했어요:\n" + os.path.join(appdir(), "app.log"))
        except Exception:
            pass
        raise
