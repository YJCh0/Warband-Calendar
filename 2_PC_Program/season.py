"""The game calendar's own entries for the PC program and the phone page (same rules as the add-on)

- festivals / PvP brawls / bonus events·timewalking / raid lockouts / raid reset days come from the add-on's save file
- the current raid (current season only) and its opening day come from SEASON below
"""
from datetime import date, timedelta

from i18n import T

# current season only (previous seasons are left out on purpose). us = opening day in the Americas;
# every region opens on its own weekly reset: Europe one day later, Korea/Taiwan two days later.
# Update this list (and f.SEASON in WarbandCalendar.lua) when a new season or raid comes out.
SEASON = [
    {"name": "The Venomous Abyss", "us": (2026, 8, 18)},   # Midnight Season 2: Normal, Heroic, Mythic, LFR wing 1
]
REGION_SHIFT = {"us": 0, "eu": 1, "kr": 2, "tw": 2, "cn": 2}

# entries are grouped into three switches (+ the week counter), same as the add-on's Settings
GROUPS = ("fest", "weekly", "raid")
GROUP_OF = {"fest": "fest", "brawl": "weekly", "weekly": "weekly", "lock": "raid", "reset": "raid", "raid": "raid"}
GROUP_SETTING = {"fest": "holidays", "weekly": "showWeekly", "raid": "showRaid"}   # add-on setting names (off by default)
FEST_COLORS = ["#5cc7ff", "#ff85c2", "#a98aff", "#61e69e", "#4ddbdb"]
KIND_COLORS = {"brawl": "#ff665c", "weekly": "#ffc747", "lock": "#d699ff", "reset": "#9eb3db", "raid": "#ff8f33"}


def group_label(g):
    return {"fest": T("Festivals"), "weekly": T("Weekly events"), "raid": T("Raid schedule"), "week": T("Raid week counter"),
            "localTime": T("Times in my time zone"), "ribbonSimple": T("Simple ribbons")}[g]


def group_hint(g):
    return {"fest": T("Darkmoon Faire and holidays"), "weekly": T("PvP brawls, bonus events, timewalking"),
            "raid": T("Raid opening day, raid reset days, your characters' lockouts ending"),
            "week": T("Weeks since the current raid opened, above the calendar"),
            "localTime": T("Event times are realm time, like in the game. Turn on to see this device's time instead"),
            "ribbonSimple": T("Show the game's entries only as thin color lines. Their names stay in the day list and when you hover a day.")}[g]


def fest_color(title):
    n = 0
    for b in title.encode("utf-8"):
        n = (n * 31 + b) % 997
    return FEST_COLORS[n % len(FEST_COLORS)]


def holiday_kind(h):
    if h.get("r"):
        return "reset"
    t = (h.get("t") or "").lower()
    if "난투" in t or "brawl" in t:
        return "brawl"
    if any(k in t for k in ("보너스", "시간여행", "bonus", "timewalking")):
        return "weekly"
    if any(k in t for k in ("개방", "opens", "unlock", "시즌 시작", "season")):
        return "raid"
    return "fest"


def open_date(r, region):
    y, m, d = r["us"]
    return date(y, m, d) + timedelta(days=REGION_SHIFT.get((region or "us").lower(), 0))


def season_info(region, today=None):
    """[{name, start, week, day}] for the current raid(s); week 1 = the opening week"""
    today = today or date.today()
    out = []
    for r in SEASON:
        start = open_date(r, region)
        days = (today - start).days
        out.append({"name": T(r["name"]), "start": start.isoformat(),
                    "week": days // 7 + 1 if days >= 0 else None, "day": days + 1 if days >= 0 else None,
                    "opensIn": -days if days < 0 else None})
    return out


def _lst(v):
    if isinstance(v, dict):
        return [v[k] for k in sorted(v, key=lambda x: (str(type(x)), x))]
    return list(v or [])


def day_items(db, region):
    """{date: [{key, label, kind, group, s, color, tip}]} for every kind (the clients filter by group with their own settings)"""
    out = {}
    for dk, hs in (db.get("holidays") or {}).items():
        resets = []
        for h in _lst(hs):
            if isinstance(h, str):
                h = {"t": h}                                # saved by 2.1
            if not h.get("t"):
                continue
            kind = holiday_kind(h)
            if kind == "reset":
                resets.append(h["t"])
                continue
            out.setdefault(dk, []).append({"key": f"{kind}:{h['t']}", "label": h["t"], "kind": kind, "s": h.get("s") or "",
                                           "color": KIND_COLORS.get(kind) or fest_color(h["t"])})
        if resets:
            out.setdefault(dk, []).append({"key": "reset", "label": T("Raid reset"), "kind": "reset", "s": "",
                                           "color": KIND_COLORS["reset"], "tip": resets})
    # lockouts ending, all characters together
    locks = {}
    for ck, char in (db.get("chars") or {}).items():
        for dk, ls in (char.get("lockouts") or {}).items():
            for l in _lst(ls):
                if not l.get("t"):
                    continue
                name = l["t"] + (f" ({l['d']})" if l.get("d") else "")
                locks.setdefault(dk, {}).setdefault(name, []).append((char.get("name") or ck).split("-")[0])
    for dk, by in locks.items():
        tip = [f"{n}: {', '.join(sorted(cs))}" for n, cs in sorted(by.items())]
        out.setdefault(dk, []).append({"key": "lock", "label": T("Lockouts end ({0})", len(by)), "kind": "lock", "s": "",
                                       "color": KIND_COLORS["lock"], "tip": tip})
    # raid opening day from the season list (unless the game already has its own entry that day)
    for r in SEASON:
        dk = open_date(r, region).isoformat()
        if not any(it["kind"] == "raid" for it in out.get(dk, [])):
            out.setdefault(dk, []).append({"key": "raid:" + r["name"], "label": T("{0} opens", T(r["name"])), "kind": "raid",
                                           "s": "", "color": KIND_COLORS["raid"]})
    for lst in out.values():
        for it in lst:
            it["group"] = GROUP_OF[it["kind"]]
    return out


def addon_display(db):
    """the add-on's own display settings (the PC program and phone start from these)"""
    s = db.get("settings") or {}
    d = {g: bool(s.get(v)) for g, v in GROUP_SETTING.items()}
    d["week"] = s.get("raidWeek") is not False
    d["ribbonSimple"] = bool(s.get("ribbonSimple"))
    return d


def layout_lanes(items_by_day, days):
    """days = ordered list of date keys. Gives every entry a lane it keeps while it runs (ribbons line up).
    Returns {dk: {"lanes": {lane: item+first/last}, "max": n}}"""
    out, active = {}, {}
    for i, dk in enumerate(days):
        row, taken = {}, set()
        items = [dict(it) for it in items_by_day.get(dk, [])]
        for it in items:
            ln = active.get(it["key"])
            if ln is not None and ln not in taken:
                row[ln] = it; taken.add(ln); it["lane"] = ln
        for it in items:
            if "lane" not in it:
                ln = 1
                while ln in taken:
                    ln += 1
                row[ln] = it; taken.add(ln); it["lane"] = ln
        active = {it["key"]: ln for ln, it in row.items()}
        out[dk] = {"lanes": row, "max": max(row) if row else 0, "items": items}
    for i, dk in enumerate(days):
        for ln, it in out[dk]["lanes"].items():
            p = out[days[i - 1]]["lanes"].get(ln) if i > 0 else None
            n = out[days[i + 1]]["lanes"].get(ln) if i + 1 < len(days) else None
            it["first"] = not (p and p["key"] == it["key"]) and not (i == 0 and it.get("s") in ("ONGOING", "END"))
            it["last"] = not (n and n["key"] == it["key"]) and not (i == len(days) - 1 and it.get("s") in ("ONGOING", "START"))
    return out
