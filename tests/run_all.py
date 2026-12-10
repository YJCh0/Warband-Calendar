"""Run the add-on tests in a mock WoW (lupa) in both languages.

    pip install lupa pillow
    python tests/run_all.py            # all tests, koKR + enUS
    python tests/run_all.py lanetest   # only the tests whose name contains "lanetest"

Each test loads 1_WoW_AddOn/WarbandCalendar/WarbandCalendar.lua into tests/addon/mock.lua (fake WoW API),
clicks through the UI and prints what it sees. A test fails on a Python/Lua error or a non-empty
"=== errors ===" line. Screenshots (render.py) go to tests/out/ (ignored by git).
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ADDON_TESTS = os.path.join(HERE, "addon")
TESTS = ["run.py", "preset_test.py", "caltest.py", "toggletest.py", "grouptest.py", "langtest.py",
         "leavetest.py", "holtest.py", "lanetest.py", "weektest.py", "tztest.py", "busytest.py", "desctest.py"]
BAD = re.compile(r"Traceback|LuaError|오류:|=== errors2? === \[[^\]]")


def main():
    only = sys.argv[1:]
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    failed = []
    for t in TESTS:
        if only and not any(o in t for o in only):
            continue
        for loc in ("koKR", "enUS"):
            env = dict(os.environ, WBC_LOCALE=loc, PYTHONIOENCODING="utf-8")
            p = subprocess.run([sys.executable, t], cwd=ADDON_TESTS, env=env, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=300)
            out = p.stdout + p.stderr
            ok = p.returncode == 0 and not BAD.search(out)
            print(f"{'ok  ' if ok else 'FAIL'} {t:<18} {loc}")
            if not ok:
                failed.append((t, loc))
                print("\n".join("     " + l for l in out.strip().splitlines()[-25:]))
    print(f"\n{len(failed)} failed" if failed else "\nall passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
