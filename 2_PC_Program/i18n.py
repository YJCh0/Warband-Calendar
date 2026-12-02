"""Language support for the PC program.

Source text is English; Korean lives in lang_ko.py (English -> Korean).
The language comes from config.json ("lang": "ko" / "en"), otherwise from the
Windows display language. It is read once at import, so module-level labels are
already in the right language. Changing it in Settings restarts the program.
"""
import json
import locale
import os
import sys

LANG = "en"
LANGS = (("ko", "한국어"), ("en", "English"))


def _config_lang():
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    for d in [a.split("=", 1)[1] for a in sys.argv if a.startswith("--config-dir=")] + [os.path.join(base, "WarbandCalendar")]:
        try:
            with open(os.path.join(d, "config.json"), encoding="utf-8") as fh:
                v = json.load(fh).get("lang")
            if v in ("ko", "en"):
                return v
        except (OSError, ValueError, AttributeError):
            pass
    return None


def system_lang():
    """'ko' when Windows (or the OS locale) is Korean, otherwise 'en'"""
    try:
        if os.name == "nt":
            import ctypes
            if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x12:   # LANG_KOREAN
                return "ko"
            return "en"
    except Exception:
        pass
    try:
        loc = (locale.getlocale()[0] or os.environ.get("LANG") or "").lower()
    except Exception:
        loc = ""
    return "ko" if loc.startswith("ko") else "en"


def set_lang(lang):
    global LANG
    LANG = lang if lang in ("ko", "en") else system_lang()
    return LANG


def T(text, *args):
    """Translate an English source string; with args, format it ({0}, {1}, ...)"""
    if LANG == "ko":
        from lang_ko import KO
        text = KO.get(text, text)
    return text.format(*args) if args else text


MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")


def month_title(year, month):
    if LANG == "ko":
        return f"{year}년 {month}월"
    return f"{MONTHS[month - 1]} {year}"


set_lang(os.environ.get("WBC_LANG") or _config_lang())
