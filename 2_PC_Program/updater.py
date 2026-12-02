"""Update check / self-update (GitHub releases)

Reads the repository's latest release and reports when its number is newer than ours.
When running as an exe, downloads the new exe, swaps itself and restarts.
(A running exe can't be overwritten but can be renamed: current exe → .old, new exe → original name)
"""
import os
import re
import subprocess
import sys
import time

import requests

from i18n import T

REPO = "YJCh0/Warband-Calendar"
API = os.environ.get("WBC_UPDATE_API") or f"https://api.github.com/repos/{REPO}/releases/latest"
PAGE = f"https://github.com/{REPO}/releases/latest"
EXE_ASSET = "WarbandCalendar.exe"
ZIP_ASSET = "WarbandCalendar-Companion.zip"


def parse_version(text):
    """'v1.2.3' → (1, 2, 3). () when there are no digits"""
    return tuple(int(n) for n in re.findall(r"\d+", str(text or ""))[:4])


def is_newer(latest, current):
    a, b = parse_version(latest), parse_version(current)
    n = max(len(a), len(b))
    return bool(a) and a + (0,) * (n - len(a)) > b + (0,) * (n - len(b))


def check(current, timeout=8):
    """Latest release info. On failure 'error' is filled in (never raises)"""
    info = {"checked": time.time(), "current": current, "latest": None, "available": False,
            "notes": "", "page": PAGE, "exe_url": None, "exe_size": 0, "zip_url": None, "error": None}
    try:
        r = requests.get(API, timeout=timeout, headers={"Accept": "application/vnd.github+json",
                                                         "User-Agent": "WarbandCalendar-Companion"})
        if r.status_code == 404:
            info["error"] = T("No release has been published yet.")
            return info
        r.raise_for_status()
        rel = r.json()
        tag = rel.get("tag_name") or rel.get("name") or ""
        info["latest"] = tag.lstrip("vV")
        info["notes"] = (rel.get("body") or "").strip()
        info["page"] = rel.get("html_url") or PAGE
        for a in rel.get("assets") or []:
            if a.get("name") == EXE_ASSET:
                info["exe_url"], info["exe_size"] = a.get("browser_download_url"), int(a.get("size") or 0)
            elif a.get("name") == ZIP_ASSET:
                info["zip_url"] = a.get("browser_download_url")
        newer = is_newer(info["latest"], current)
        # a fresh release has no files for the few minutes the exe builds → only announce once it is uploaded
        info["available"] = bool(newer and (info["exe_url"] or info["zip_url"]))
        info["building"] = bool(newer and not info["available"])
    except Exception as exc:                                # no internet, or GitHub didn't answer
        info["error"] = T("Couldn't check for updates ({0})", exc.__class__.__name__)
    return info


def current_exe():
    return os.path.abspath(sys.executable) if getattr(sys, "frozen", False) else None


def cleanup_old():
    """Remove the old exe (.old) left by an update - on the next start"""
    exe = current_exe()
    if not exe:
        return
    old = exe + ".old"
    for _ in range(5):
        try:
            if os.path.exists(old):
                os.remove(old)
            return
        except OSError:
            time.sleep(1)


def download(url, dest, progress=None, timeout=30):
    """Download to dest + '.part' and only rename to dest once complete"""
    part = dest + ".part"
    with requests.get(url, stream=True, timeout=timeout, headers={"User-Agent": "WarbandCalendar-Companion"}) as r:
        r.raise_for_status()
        total = int(r.headers.get("Content-Length") or 0)
        got = 0
        with open(part, "wb") as fh:
            for chunk in r.iter_content(256 * 1024):
                if not chunk:
                    continue
                fh.write(chunk)
                got += len(chunk)
                if progress:
                    progress(got, total)
    if total and got != total:
        os.remove(part)
        raise IOError(T("The download was cut off ({0}/{1} bytes)", got, total))
    with open(part, "rb") as fh:                            # quick check that it is an exe (MZ header)
        if fh.read(2) != b"MZ":
            os.remove(part)
            raise IOError(T("The downloaded file is not a program (exe)"))
    os.replace(part, dest)
    return dest


def install_and_restart(info, progress=None, launch=True):
    """Download the new exe, swap it with the current one and start it. True on success (the caller must exit right away)"""
    exe = current_exe()
    if not exe:
        raise RuntimeError(T("Automatic replacement only works when running the exe. Please download it from the release page."))
    if not info.get("exe_url"):
        raise RuntimeError(T("This release has no exe yet. Please check again in a few minutes."))
    new = exe + ".new"
    download(info["exe_url"], new, progress)
    old = exe + ".old"
    if os.path.exists(old):
        try:
            os.remove(old)
        except OSError:
            old = exe + f".{int(time.time())}.old"
    os.replace(exe, old)                                    # a running file can still be renamed
    try:
        os.replace(new, exe)
    except OSError:
        os.replace(old, exe)                                # roll back on failure
        raise
    if launch:
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        subprocess.Popen([exe, "--after-update"], cwd=os.path.dirname(exe), creationflags=flags, close_fds=True)
    return True
