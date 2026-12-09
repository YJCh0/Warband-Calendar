#!/usr/bin/env python3
"""
Warband Calendar Companion (PC program)

One program for everything (the window is gui.py; --no-gui opens a browser control panel at http://localhost:8765/app):
  - finds the WoW folder, installs/updates the add-on
  - syncs Warcraft Logs scores (automatically when you log out / reload in game)
  - mobile access (Google Drive, QR codes, external tunnel)
  - starts with Windows
Settings live in %APPDATA%/WarbandCalendar/config.json. (The secret never leaves this PC.)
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
import i18n
from i18n import T

APP_NAME = "WarbandCalendar"
VERSION = "2.5"                                    # same number as the GitHub release tag (v1.8); the release build fills it in from the tag
HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLE = getattr(sys, "_MEIPASS", HERE)           # where bundled files are unpacked when built with PyInstaller
FROZEN = bool(getattr(sys, "frozen", False))

DEFAULTS = {"client_id": "", "client_secret": "", "region": "kr", "wow_dir": "", "auto_sync": True,
            "cache_hours": 12, "port": 8765, "mobile_token": "", "realm_aliases": {}, "zones": {},
            "zone_id": 0, "locale_domain": "ko", "mobile_require_token": False,
            "drive_export": False, "drive_dir": "", "drive_pdf": True, "gas_url": "", "gas_ver": 0,
            "update_check": True, "skip_version": "", "lang": "", "display": {}}

REPORT_NAME = T("Raid responses.pdf")


# ---------------------------------------------------------------------------
# Google Drive (files written to the Google Drive for desktop folder are uploaded automatically)
# ---------------------------------------------------------------------------
def write_atomic(path, data):
    """Write fully, then swap in (so Drive never uploads a half-written file)"""
    tmp = path + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    os.replace(tmp, path)


def viewer_html():
    """The mobile page (mobile/index.html) prepared for Apps Script (drops links only the PC server serves)"""
    with open(os.path.join(BUNDLE, "mobile", "index.html"), encoding="utf-8") as fh:
        html = fh.read()
    html = html.replace('<link rel="manifest" href="manifest.webmanifest">\n', "")
    html = html.replace('<link rel="apple-touch-icon" href="apple-touch-icon.png">\n', "")
    return html


def gas_version(code=None):
    """SCRIPT_VERSION at the top of Code.gs (to tell whether the web page script changed)"""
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
    """Candidate 'My Drive' folders of Google Drive for desktop"""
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
# Secret protection: encrypted with DPAPI on Windows (only this PC / Windows account can decrypt it)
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
        raise OSError(T("DPAPI failed"))
    out = ctypes.string_at(blob_out.pbData, blob_out.cbData)
    ctypes.windll.kernel32.LocalFree(blob_out.pbData)
    return out


def protect_secret(text):
    """Return the encrypted string (dpapi:...). None where unsupported"""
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
# Settings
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
                self.data["client_secret"] = ""   # moved to another PC / Windows account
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
                out["client_secret_enc"] = enc    # store encrypted (the secret isn't readable in the file)
            else:
                out["client_secret"] = secret     # no encryption available: store as is
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)
        try:
            os.chmod(self.path, 0o600)
        except OSError:
            pass

    def engine(self):
        """Settings in the shape wcl_sync / calendar_server expect"""
        e = dict(self.data)
        wow = (self.data.get("wow_dir") or "").replace("\\", "/").rstrip("/")
        e["savedvariables"] = f"{wow}/WTF/Account/*/SavedVariables/WarbandCalendar.lua" if wow else ""
        e["addon_dir"] = f"{wow}/Interface/AddOns/WarbandCalendar" if wow else ""
        return e


# ---------------------------------------------------------------------------
# Finding the WoW folder / installing the add-on
# ---------------------------------------------------------------------------
def normalize_wow_dir(path):
    """Normalize a user path to the '_retail_' folder. '' when invalid"""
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


ADDON_DIR_NAME = "1_WoW_AddOn"                    # the 'WoW add-on' folder inside the zip


def addon_source():
    parent = os.path.normpath(os.path.join(HERE, ".."))
    cands = [os.path.join(BUNDLE, "addon", "WarbandCalendar"), os.path.join(HERE, "addon", "WarbandCalendar"),
             os.path.join(parent, ADDON_DIR_NAME, "WarbandCalendar")]
    try:                                                   # look in sibling folders even if it was renamed
        cands += [os.path.join(parent, d, "WarbandCalendar") for d in sorted(os.listdir(parent))]
    except OSError:
        pass
    cands.append(parent)                                   # old layout (tools inside the add-on folder)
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
        raise RuntimeError(T("The add-on files are not included in the program."))
    dst = os.path.join(wow_dir, "Interface", "AddOns", "WarbandCalendar")
    os.makedirs(dst, exist_ok=True)
    for name in ("WarbandCalendar.toc", "WarbandCalendar.lua"):
        target = os.path.join(dst, name)
        if os.path.exists(target) and file_fingerprint(target) != file_fingerprint(os.path.join(src, name)):
            shutil.copy2(target, target + ".bak")           # keep the previous file as .bak
        shutil.copy2(os.path.join(src, name), target)
    data_target = os.path.join(dst, "WarbandCalendarData.lua")
    if not os.path.exists(data_target):                      # never delete downloaded log scores
        shutil.copy2(os.path.join(src, "WarbandCalendarData.lua"), data_target)
    return dst


# ---------------------------------------------------------------------------
# External access (cloudflared): it runs without a window, so the program stops and cleans it up itself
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
    """Stop the tunnel (forcefully if needed)"""
    try:
        proc.terminate()
        proc.wait(timeout=5)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def kill_stale_tunnel(log=None):
    """Clean up a cloudflared left behind by a crash (it has no window the user could close)"""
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
                log(T("Cleaned up a tunnel process left over from last time."))
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Start with Windows
# ---------------------------------------------------------------------------
def startup_dir():
    return os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs", "Startup")


def autostart_path():
    return os.path.join(startup_dir(), "WarbandCalendarCompanion.vbs") if os.name == "nt" else None


def autostart_target():
    """(program to run, its arguments, working folder) for starting with Windows.

    With the one-file exe, HERE is a temporary unpack folder that disappears when the
    program exits, so the exe's own folder is used instead.
    """
    if FROZEN:
        exe = os.path.abspath(sys.executable)
        return exe, [], os.path.dirname(exe)
    py = sys.executable
    if py.lower().endswith("python.exe") and os.path.exists(py[:-10] + "pythonw.exe"):
        py = py[:-10] + "pythonw.exe"
    return py, [os.path.join(HERE, "companion.py")], HERE


def set_autostart(enable, target_dir=None):
    path = os.path.join(target_dir, "WarbandCalendarCompanion.vbs") if target_dir else autostart_path()
    if not path:
        raise RuntimeError(T("Starting with Windows is only supported on Windows."))
    if not enable:
        if os.path.exists(path):
            os.remove(path)
        return False
    prog, args, workdir = autostart_target()
    q = lambda x: '""' + x + '""'
    cmd = '"' + " ".join([q(prog)] + [q(a) for a in args] + ["--minimized"]) + '"'
    vb = lambda x: x.replace('"', '""')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Windows Script Host can't read UTF-8; UTF-16 with a BOM keeps non-English folder names (e.g. 바탕 화면) intact
    with open(path, "w", encoding="utf-16", newline="") as fh:
        # if the program was moved or deleted, end quietly instead of showing a script error
        fh.write("On Error Resume Next\r\n"
                 'Set fso = CreateObject("Scripting.FileSystemObject")\r\n'
                 f'If Not fso.FileExists("{vb(prog)}") Then WScript.Quit\r\n'
                 'Set sh = CreateObject("WScript.Shell")\r\n'
                 f'If fso.FolderExists("{vb(workdir)}") Then sh.CurrentDirectory = "{vb(workdir)}"\r\n'
                 f"sh.Run {cmd}, 0, False\r\n")
    return True


def refresh_autostart():
    """Rewrite an existing start-with-Windows entry so it points at this copy of the program
    (fixes entries left by older versions or a moved folder). Does nothing when it is off."""
    path = autostart_path()
    if not path or not os.path.exists(path):
        return False
    try:
        prog = autostart_target()[0]
        with open(path, "rb") as fh:
            raw = fh.read()
        if not raw.startswith(b"\xff\xfe"):              # older UTF-8 file → rewrite
            set_autostart(True)
            return True
        body = raw.decode("utf-16", errors="replace")
        if prog in body.replace('""', '"') and "On Error Resume Next" in body:
            return False
        set_autostart(True)
        return True
    except OSError:
        return False


# ---------------------------------------------------------------------------
# Control panel logic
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

    # --- common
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

    # --- status
    def detect_async(self):
        """Find WoW installs (scans drives, so once in the background)"""
        try:
            self.detected = detect_wow()
        except Exception:
            self.detected = []

    def scores_info(self, addon_dir):
        """(score count, generated time) - only re-read when the file changes"""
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
        """Keep one failing item from freezing the whole screen: log the error (activity log + app.log) and return a default"""
        try:
            return fn()
        except Exception as exc:
            if label not in self._reported:
                self._reported.add(label)
                self.log(T("! Status check error ({0}): {1}: {2}", label, exc.__class__.__name__, exc))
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
        src = S(T("add-on files"), addon_source, None)
        installed_dir = os.path.join(wow, "Interface", "AddOns", "WarbandCalendar") if wow else None
        installed = S(T("install check"), lambda: bool(installed_dir and os.path.exists(os.path.join(installed_dir, "WarbandCalendar.toc"))), False)
        needs_update = S(T("update check"), lambda: bool(installed and src and file_fingerprint(os.path.join(installed_dir, "WarbandCalendar.lua"))
                                                    != file_fingerprint(os.path.join(src, "WarbandCalendar.lua"))), False)
        sv = S(T("save file"), lambda: w.newest_savedvars(eng["savedvariables"]) if eng["savedvariables"] else None, None)
        sc_count, sc_gen = S(T("score file"), lambda: self.scores_info(eng["addon_dir"]), (0, 0))
        urls = S(T("access addresses"), lambda: [{"name": n, "url": u, "note": note} for n, u, note in cs.access_urls(self.state, self.port)], [])
        return {
            "version": VERSION, "lang": i18n.LANG, "platform": os.name, "frozen": FROZEN, "now": time.time(),
            "config": {"client_id": d["client_id"], "has_secret": bool(d["client_secret"]), "region": d["region"],
                       "auto_sync": d["auto_sync"], "wow_dir": wow},
            "wow": {"valid": bool(wow and os.path.isdir(os.path.join(wow, "Interface"))), "detected": list(self.detected) if not wow else []},
            "addon": {"installed": installed, "version": S(T("installed version"), lambda: toc_version(installed_dir) if installed else None, None),
                      "bundled": S(T("add-on version"), lambda: toc_version(src) if src else None, None),
                      "has_source": bool(src), "needs_update": needs_update},
            "save": {"found": bool(sv), "mtime": S(T("save file time"), lambda: os.path.getmtime(sv) if sv else None, None)},
            "scores": {"count": sc_count, "generated": sc_gen},
            "sync": {"running": self.syncing, "last": self.last, "creds": self.creds_ok()},
            "server": {"port": self.port, "urls": urls, "token_required": bool(self.state.require_token)},
            "tunnel": {"on": bool(self.tunnel), "url": self.state.public_url, "installed": S("cloudflared", lambda: bool(cs.find_cloudflared()), False)},
            "autostart": S(T("start with Windows"), lambda: bool(autostart_path() and os.path.exists(autostart_path())), False),
            "drive": {"on": bool(d.get("drive_export")), "dir": d.get("drive_dir") or "", "pdf": d.get("drive_pdf", True),
                      "gas_url": d.get("gas_url") or "",
                      "target": S(T("Drive folder"), self.drive_target, ""), "last": self.export_last},
            "update": dict(self.update, on=bool(d.get("update_check", True)), skip=d.get("skip_version") or "",
                           job=dict(self.update_job), can_self=bool(FROZEN and os.name == "nt")),
            "gas": {"need": int(d.get("gas_ver") or 0), "bundled": gas_version()},
            "config_path": self.cfg.path,
        }

    def diagnostics(self):
        """Environment info for bug reports (no secrets)"""
        import platform
        info = [f"Warband Calendar Companion {VERSION}", f"Python {sys.version.split()[0]} / {platform.platform()}", f"frozen={FROZEN}"]
        for mod in ("tkinter", "requests", "lupa", "qrcode", "reportlab"):
            try:
                __import__(mod)
                info.append(f"{mod}: OK")
            except Exception as exc:
                info.append(T("{0}: missing ({1})", mod, exc.__class__.__name__))
        info.append(T("Settings file: {0}", self.cfg.path))
        info.append(T("WoW folder: {0}", self.cfg.data.get('wow_dir') or T('(none)')))
        info.append(T("Add-on source: {0}", addon_source() or T('(none)')))
        try:
            with open(os.path.join(os.path.dirname(self.cfg.path), "app.log"), encoding="utf-8") as fh:
                tail = fh.read()[-1500:]
            info.append(T("--- app.log (last lines) ---\n") + tail)
        except OSError:
            info.append(T("no app.log"))
        return "\n".join(info)

    # --- actions
    def sync_now(self, reason=T("manual")):
        if not self.sync_lock.acquire(blocking=False):
            return False
        self.syncing = True
        try:
            self.log(T("Sync started ({0})", reason))
            eng = self.cfg.engine()
            if not eng["savedvariables"]:
                raise RuntimeError(T("Choose the WoW folder first."))
            if not self.creds_ok():
                raise RuntimeError(T("Save the Warcraft Logs client ID / secret first."))
            writer = LogWriter(self.log)
            with contextlib.redirect_stdout(writer):
                db, _ = w.read_savedvars(eng["savedvariables"])
                scores = w.sync(eng, db, client_factory=self.factory)
            self.last = {"time": time.time(), "ok": True, "count": len(scores) if scores else 0,
                         "msg": T("Saved scores for {0} players.", len(scores)) if scores else T("No raid events to look up, or no new scores.")}
        except (Exception, SystemExit) as exc:
            msg = str(exc) or exc.__class__.__name__
            self.last = {"time": time.time(), "ok": False, "count": 0, "msg": msg}
            self.log("! " + msg)
        finally:
            self.syncing = False
            self.sync_lock.release()
            self.state.sig = None
        if self.cfg.data.get("drive_export"):
            self.export_report(T("scores updated"))
        return True

    # ---- export to Google Drive ----
    def drive_target(self):
        d = self.cfg.data.get("drive_dir") or ""
        if not d:
            found = find_drive_dirs()
            d = found[0] if found else ""
        return d

    def export_report(self, reason=T("manual")):
        """Write the mobile page data / response PDF to the Google Drive folder (Google Drive for desktop uploads it)"""
        if not self.export_lock.acquire(blocking=False):
            return {"ok": False, "msg": T("Already in progress.")}
        try:
            base = self.drive_target()
            if not base or not os.path.isdir(base):
                raise RuntimeError(T("Google Drive folder not found. Install and sign in to Google Drive for desktop, or pick the folder yourself."))
            self.state.sig = None                                  # re-read from the newest save file
            payload = self.state.calendar_json()
            cal = json.loads(payload.decode("utf-8"))
            folder = os.path.join(base, "WarbandCalendar")
            os.makedirs(folder, exist_ok=True)
            # 1) data and page read by the mobile web page (Apps Script)
            write_atomic(os.path.join(folder, "calendar.json"), payload)
            write_atomic(os.path.join(folder, "viewer.html"), viewer_html())
            done = [T("mobile web page data")]
            path = os.path.join(folder, "calendar.json")
            # 2) offline PDF (can be turned off)
            n = sum(1 for _ in cal.get("events", []))
            if self.cfg.data.get("drive_pdf", True):
                import report_pdf
                path = os.path.join(folder, REPORT_NAME)
                n = report_pdf.build_report(cal, path)
                done.append("PDF")
            self.export_last = {"time": time.time(), "ok": True, "path": folder, "msg": " · ".join(done) + T(" saved ({0} events)", n)}
            self.log(T("Saved to Google Drive ({0}): {1}", reason, folder))
            return {"ok": True, "msg": T("Saved ({0}) · {1}", ', '.join(done), folder)}
        except Exception as exc:
            msg = str(exc) or exc.__class__.__name__
            self.export_last = {"time": time.time(), "ok": False, "path": None, "msg": msg}
            self.log(T("! Response PDF: ") + msg)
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
            threading.Thread(target=self.export_report, args=(T("turned on"),), daemon=True).start()
        return {"ok": True}

    # --- update check / self-update
    def check_update(self, manual=False):
        info = up.check(VERSION)
        self.update = info
        if info.get("available") and self._update_logged != info["latest"]:
            self._update_logged = info["latest"]
            self.log(T("New version available: {0} → {1}", VERSION, info['latest']))
        elif manual:
            self.log(info["error"] or T("You have the latest version ({0}).", VERSION))
        return info

    def update_loop(self):
        if self.stop.wait(5):
            return
        while True:
            if self.cfg.data.get("update_check", True):
                self.check_update()
            if self.stop.wait(6 * 3600):                      # every 6 hours
                return

    def set_update_check(self, on):
        self.cfg.data["update_check"] = bool(on); self.cfg.save()

    def skip_update(self, version):
        self.cfg.data["skip_version"] = version or ""; self.cfg.save()

    def apply_update(self):
        """Download and swap in the new exe, then restart. On success this program exits"""
        job = self.update_job
        if job["state"] == "busy":
            return False
        job.update(state="busy", got=0, total=self.update.get("exe_size") or 0, error=None)

        def prog(got, total):
            job["got"], job["total"] = got, total or job["total"]
        try:
            self.log(T("Downloading version {0}…", self.update.get('latest')))
            up.install_and_restart(self.update, prog)
            job["state"] = "done"
            self.log(T("Update done. Restarting with the new version."))
            if self.shutdown_cb:
                self.shutdown_cb()
            return True
        except Exception as exc:
            job.update(state="error", error=str(exc))
            self.log(T("! Update failed: {0}", exc))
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
                if sig != last and time.time() - st.st_mtime > 3:   # wait a moment while the game is still writing
                    first = last is None
                    last = sig
                    if want_sync:
                        self.sync_now(T("save file changed"))          # afterwards rebuild the Drive export too
                    elif want_pdf and not (first and self.export_last["time"]):
                        self.export_report(T("save file changed"))
            except Exception as exc:
                self.log(T("! Auto sync error: ") + str(exc))

    def test_credentials(self):
        d = self.cfg.data
        if not self.creds_ok():
            return {"ok": False, "msg": T("Enter the client ID and secret.")}
        try:
            self.factory("www", d["client_id"], d["client_secret"]).token()
            return {"ok": True, "msg": T("Connected. The keys look correct.")}
        except SystemExit as exc:
            return {"ok": False, "msg": str(exc)}
        except Exception as exc:
            return {"ok": False, "msg": T("Couldn't verify (check your internet connection): {0}", exc)}

    def set_tunnel(self, on):
        if on and not self.tunnel:
            kill_stale_tunnel(self.log)
            self.tunnel = cs.start_tunnel(self.port, self.state, log=self.log)
            if not self.tunnel:
                return {"ok": False, "msg": T("cloudflared is not installed. Install it and turn this on again.")}
            remember_tunnel_pid(self.tunnel.pid)
        elif not on and self.tunnel:
            stop_tunnel(self.tunnel)
            self.tunnel, self.state.public_url = None, None
            remember_tunnel_pid(None)
        return {"ok": True}

    def check_tunnel(self):
        """if the tunnel process exited by itself, turn the switch off"""
        if self.tunnel and self.tunnel.poll() is not None:
            self.tunnel, self.state.public_url = None, None
            remember_tunnel_pid(None)
            self.log(T("! External access stopped. Turn it on again."))

    # --- HTTP
    def _json(self, h, obj, code=200):
        h._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def handle(self, h, method, path, qs, body):
        host = (h.headers.get("Host") or "").split(":")[0].lower()
        if host not in ("localhost", "127.0.0.1", "[::1]"):            # DNS rebinding protection
            return h._send(403, b"forbidden")
        if method == "POST" and h.headers.get("X-WB-App") != "1":      # so other websites can't call it behind your back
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
                return self._json(h, {"ok": False, "msg": T("Bad request.")}, 400)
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
                return self._json(h, {"ok": False, "msg": T("No WoW (_retail_) found in that folder. e.g. D:/Games/World of Warcraft")})
            d["wow_dir"] = n; self.cfg.save(); self.refresh_engine()
            self.log(T("WoW folder: {0}", n))
            return self._json(h, {"ok": True})
        if name == "install-addon":
            if not d["wow_dir"]:
                return self._json(h, {"ok": False, "msg": T("Choose the WoW folder first.")})
            dst = install_addon(d["wow_dir"])
            self.log(T("Add-on installed: {0}", dst))
            self.state.sig = None
            return self._json(h, {"ok": True, "msg": T("Installed. /reload in game or log in again.")})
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
            self.log(T("Shutting down"))
            if self.shutdown_cb:
                threading.Thread(target=self.shutdown_cb, daemon=True).start()
            return self._json(h, {"ok": True})
        return self._json(h, {"ok": False, "msg": T("Unknown request.")}, 404)


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------
def restart_command(extra=("--restart",)):
    """Command line that starts this program again (exe or python companion.py), keeping the original options"""
    keep = [a for a in sys.argv[1:] if a not in ("--after-update", "--restart", "--minimized")]
    if FROZEN:
        return [sys.executable] + keep + list(extra)
    return [sys.executable, os.path.abspath(__file__)] + keep + list(extra)


def bind_server(port, handler):
    """Open the local server. If Windows refuses the port (WinError 10013: reserved by Hyper-V/WSL
    after a reboot, or WinError 10048: used by another program), try other ports. Returns (server, port)."""
    tried = []
    for p in [port] + [x for x in list(range(8765, 8776)) + [18765, 28765, 38765] if x != port] + [0]:
        try:
            srv = ThreadingHTTPServer(("0.0.0.0", p), handler)
            return srv, srv.server_address[1], tried
        except OSError as exc:
            tried.append(f"{p}: {exc.__class__.__name__}")
    raise OSError(T("Couldn't open a local port ({0}).", ", ".join(tried)))


def already_running(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/app/api/ping", timeout=1.5) as r:
            return json.loads(r.read()).get("app") == APP_NAME
    except Exception:
        return False


def log_crash():
    """Log crashes to app.log so the cause can be found"""
    import traceback
    try:
        with open(os.path.join(appdir(), "app.log"), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("[%Y-%m-%d %H:%M:%S]\n") + traceback.format_exc() + "\n")
    except OSError:
        pass


def main(argv=None):
    ap = argparse.ArgumentParser(description="Warband Calendar Companion")
    ap.add_argument("--minimized", action="store_true", help=T("start minimized (for start with Windows)"))
    ap.add_argument("--no-gui", action="store_true", help=T("run without a window (control panel in the browser)"))
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--config-dir", default=None, help=T("settings folder (default: %APPDATA%/WarbandCalendar)"))
    ap.add_argument("--after-update", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--restart", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.after_update:
        threading.Thread(target=up.cleanup_old, daemon=True).start()

    folder = args.config_dir or appdir()
    os.makedirs(folder, exist_ok=True)
    cfg = Config(os.path.join(folder, "config.json"))
    i18n.set_lang(os.environ.get("WBC_LANG") or cfg.data.get("lang"))
    port = args.port or int(cfg.data.get("port", 8765))
    gui = None
    if not args.no_gui:
        try:
            import gui
        except Exception:
            gui = None                                   # without tkinter, fall back to the browser control panel
    if args.after_update or args.restart:                   # wait until the old version has fully exited
        for _ in range(50):
            if not already_running(port):
                break
            time.sleep(0.5)
    else:
        threading.Thread(target=up.cleanup_old, daemon=True).start()
    if already_running(port):
        msg = T("Warband Calendar is already running. Check the taskbar or the notification area.")
        print(msg)
        if gui and not args.minimized:                   # exit quietly when started with Windows (--minimized)
            try:
                import tkinter
                from tkinter import messagebox
                r = tkinter.Tk(); r.withdraw()
                messagebox.showinfo(T("Warband Calendar"), msg)
                r.destroy()
            except Exception:
                pass
        elif not args.minimized:
            webbrowser.open(f"http://localhost:{port}/app")
        return
    if not cfg.data["wow_dir"]:                              # first run: find the WoW folder automatically
        found = detect_wow()
        if found:
            cfg.data["wow_dir"] = found[0]; cfg.save()
    state = cs.State(cfg.engine(), cfg.data["mobile_token"])
    server, new_port, tried = bind_server(port, cs.make_handler(state))
    if new_port != port and not args.port:
        cfg.data["port"] = new_port; cfg.save()          # keep the working port so phone links stay the same
    app = App(cfg, state, new_port)
    state.app = app
    if new_port != port:
        app.log(T("Port {0} is blocked by Windows, so port {1} is used instead. Scan the QR code on 'Mobile' again.", port, new_port))
    port = new_port
    app.shutdown_cb = lambda: (app.stop.set(), server.shutdown())
    threading.Thread(target=app.auto_loop, daemon=True).start()
    threading.Thread(target=app.update_loop, daemon=True).start()
    if refresh_autostart():
        app.log(T("Updated the start-with-Windows entry to this program's location."))
    if args.after_update:
        app.log(T("Updated to version {0}.", VERSION))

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
    print(T("Control panel: http://localhost:{0}/app", port))
    print(T("Closing this window quits the program. (Same as 'Quit' in the control panel.)"))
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
            messagebox.showerror(T("Warband Calendar"), T("The program ran into an error.\nDetails were written to:\n") + os.path.join(appdir(), "app.log"))
        except Exception:
            pass
        raise
