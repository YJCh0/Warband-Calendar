"""Build WarbandCalendar.exe (shared by BUILD-EXE.bat and the GitHub release build)

  python build_exe.py                       build the exe → dist/WarbandCalendar.exe
  python build_exe.py --version v1.3        build with a version number (GitHub release tag)
  python build_exe.py --package --out DIR   exe + release zip (WarbandCalendar-Companion.zip) in DIR
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))           # 2_PC_Program
ROOT = os.path.dirname(HERE)                                # unzipped folder (= top of the GitHub repository)
ADDON_FILES = ("WarbandCalendar.toc", "WarbandCalendar.lua", "WarbandCalendarData.lua")
SKIP_DIRS = {"__pycache__", "build", "dist", "addon", "release", ".git", ".github"}


def find_addon():
    """Sibling folder (1_WoW_AddOn/WarbandCalendar) or the old layout (parent folder)"""
    for d in sorted(os.listdir(ROOT)):
        cand = os.path.join(ROOT, d, "WarbandCalendar")
        if os.path.isfile(os.path.join(cand, "WarbandCalendar.toc")):
            return cand
    if os.path.isfile(os.path.join(ROOT, "WarbandCalendar.toc")):
        return ROOT
    sys.exit("Couldn't find the add-on folder (1_WoW_AddOn/WarbandCalendar). Run this from the unzipped folder layout.")


def set_version(ver, addon):
    ver = ver.strip().lstrip("vV")
    if not re.fullmatch(r"\d+(\.\d+){0,3}", ver):
        sys.exit("Invalid version number: {0!r} (e.g. v1.3)".format(ver))
    p = os.path.join(HERE, "companion.py")
    s = open(p, encoding="utf-8").read()
    s, n = re.subn(r'^VERSION = "[^"]*"', f'VERSION = "{ver}"', s, count=1, flags=re.M)
    if not n:
        sys.exit("Couldn't find the VERSION line in companion.py.")
    open(p, "w", encoding="utf-8", newline="").write(s)
    t = os.path.join(addon, "WarbandCalendar.toc")
    s = open(t, encoding="utf-8").read()
    s = re.sub(r"^## Version:.*$", f"## Version: {ver}", s, count=1, flags=re.M)
    open(t, "w", encoding="utf-8", newline="").write(s)
    print("Version set to {0}".format(ver))
    return ver


def build_exe(addon):
    stage = os.path.join(HERE, "addon", "WarbandCalendar")
    shutil.rmtree(os.path.join(HERE, "addon"), ignore_errors=True)
    os.makedirs(stage)
    for f in ADDON_FILES:
        shutil.copy2(os.path.join(addon, f), stage)
    subprocess.check_call([sys.executable, "make_icon.py"], cwd=HERE)
    sep = os.pathsep
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed",
           "--name", "WarbandCalendar", "--icon", "app.ico", "--collect-all", "lupa", "--collect-all", "reportlab"]
    for d in ("app", "mobile", "addon", "apps_script"):
        cmd += ["--add-data", f"{d}{sep}{d}"]
    cmd.append("companion.py")
    try:
        subprocess.check_call(cmd, cwd=HERE)
    finally:
        shutil.rmtree(os.path.join(HERE, "addon"), ignore_errors=True)
    exe = os.path.join(HERE, "dist", "WarbandCalendar.exe" if os.name == "nt" else "WarbandCalendar")
    if not os.path.exists(exe):
        sys.exit("The exe was not created. Check the errors above.")
    return exe


def package(addon, out):
    """Release zip (two folders: WoW add-on / PC program)"""
    top = "WarbandCalendar-Companion/"
    path = os.path.join(out, "WarbandCalendar-Companion.zip")
    addon_parent = os.path.dirname(addon) if addon != ROOT else None
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        adir = top + (os.path.basename(addon_parent) if addon_parent else "1_WoW_AddOn") + "/"
        for f in ADDON_FILES:
            z.write(os.path.join(addon, f), adir + "WarbandCalendar/" + f)
        if addon_parent:
            for f in os.listdir(addon_parent):
                if os.path.isfile(os.path.join(addon_parent, f)):
                    z.write(os.path.join(addon_parent, f), adir + f)
        pdir = top + os.path.basename(HERE) + "/"
        for root, dirs, files in os.walk(HERE):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                if f.endswith((".pyc", ".spec", ".ico", ".part")):
                    continue
                src = os.path.join(root, f)
                z.write(src, pdir + os.path.relpath(src, HERE).replace(os.sep, "/"))
        for name in ("README.md", "README.ko.md"):
            readme = os.path.join(ROOT, name)
            if os.path.exists(readme):
                z.write(readme, top + name)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version")
    ap.add_argument("--package", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "dist"))
    ap.add_argument("--no-exe", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    addon = find_addon()
    if a.version:
        set_version(a.version, addon)
    os.makedirs(a.out, exist_ok=True)
    if not a.no_exe:
        exe = build_exe(addon)
        if os.path.abspath(os.path.dirname(exe)) != os.path.abspath(a.out):
            shutil.copy2(exe, a.out)
        print("Done: {0}".format(os.path.join(a.out, os.path.basename(exe))))
    if a.package:
        print("Zip: {0}".format(package(addon, a.out)))


if __name__ == "__main__":
    main()
