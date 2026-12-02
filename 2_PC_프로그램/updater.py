"""새 버전 확인 / 자동 업데이트 (GitHub 릴리스)

GitHub 저장소의 '최신 릴리스'를 읽어서 지금 버전보다 새 번호가 있으면 알려 줍니다.
exe 로 실행 중이면 새 exe 를 받아 스스로 바꾸고 다시 켜요.
(실행 중인 exe 는 덮어쓸 수 없지만 이름은 바꿀 수 있어서: 지금 exe → .old, 새 exe → 원래 이름)
"""
import os
import re
import subprocess
import sys
import time

import requests

REPO = "YJCh0/Warband-Calendar"
API = os.environ.get("WBC_UPDATE_API") or f"https://api.github.com/repos/{REPO}/releases/latest"
PAGE = f"https://github.com/{REPO}/releases/latest"
EXE_ASSET = "WarbandCalendar.exe"
ZIP_ASSET = "WarbandCalendar-Companion.zip"


def parse_version(text):
    """'v1.2.3' → (1, 2, 3). 숫자가 없으면 ()"""
    return tuple(int(n) for n in re.findall(r"\d+", str(text or ""))[:4])


def is_newer(latest, current):
    a, b = parse_version(latest), parse_version(current)
    n = max(len(a), len(b))
    return bool(a) and a + (0,) * (n - len(a)) > b + (0,) * (n - len(b))


def check(current, timeout=8):
    """최신 릴리스 정보. 실패하면 error 를 채워서 돌려줌 (예외를 던지지 않음)"""
    info = {"checked": time.time(), "current": current, "latest": None, "available": False,
            "notes": "", "page": PAGE, "exe_url": None, "exe_size": 0, "zip_url": None, "error": None}
    try:
        r = requests.get(API, timeout=timeout, headers={"Accept": "application/vnd.github+json",
                                                         "User-Agent": "WarbandCalendar-Companion"})
        if r.status_code == 404:
            info["error"] = "아직 올라온 릴리스가 없어요."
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
        # 릴리스를 막 만들었으면 exe 가 자동 빌드되는 몇 분 동안은 파일이 없음 → 다 올라온 뒤에 알림
        info["available"] = bool(newer and (info["exe_url"] or info["zip_url"]))
        info["building"] = bool(newer and not info["available"])
    except Exception as exc:                                # 인터넷이 없거나 GitHub 이 응답하지 않음
        info["error"] = f"업데이트를 확인하지 못했어요 ({exc.__class__.__name__})"
    return info


def current_exe():
    return os.path.abspath(sys.executable) if getattr(sys, "frozen", False) else None


def cleanup_old():
    """업데이트 뒤 남은 예전 exe(.old) 지우기 - 다음 실행 때"""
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
    """dest + '.part' 로 받은 뒤 끝까지 받았을 때만 dest 로 바꿈"""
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
        raise IOError(f"내려받기가 중간에 끊겼어요 ({got}/{total} 바이트)")
    with open(part, "rb") as fh:                            # exe 가 맞는지 간단히 확인 (MZ 머리)
        if fh.read(2) != b"MZ":
            os.remove(part)
            raise IOError("받은 파일이 프로그램(exe)이 아니에요")
    os.replace(part, dest)
    return dest


def install_and_restart(info, progress=None, launch=True):
    """새 exe 를 받아서 지금 exe 와 바꾸고 새 exe 를 실행. 성공하면 True (호출한 쪽이 곧바로 종료해야 함)"""
    exe = current_exe()
    if not exe:
        raise RuntimeError("exe 로 실행할 때만 자동으로 바꿀 수 있어요. 다운로드 페이지에서 받아 주세요.")
    if not info.get("exe_url"):
        raise RuntimeError("이번 릴리스에 exe 파일이 아직 없어요. 잠시 뒤 다시 확인해 주세요.")
    new = exe + ".new"
    download(info["exe_url"], new, progress)
    old = exe + ".old"
    if os.path.exists(old):
        try:
            os.remove(old)
        except OSError:
            old = exe + f".{int(time.time())}.old"
    os.replace(exe, old)                                    # 실행 중인 파일도 이름은 바꿀 수 있음
    try:
        os.replace(new, exe)
    except OSError:
        os.replace(old, exe)                                # 실패하면 되돌리기
        raise
    if launch:
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        subprocess.Popen([exe, "--after-update"], cwd=os.path.dirname(exe), creationflags=flags, close_fds=True)
    return True
