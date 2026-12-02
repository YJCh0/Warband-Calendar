"""Response PDF — lets you see raid responses on your phone (Google Drive app) even with the PC off

Takes the same data as the mobile page (calendar_server.build_calendar) and writes, for each
upcoming event, the accepted / tentative / no reply / declined lists as a phone-sized PDF.
Colors match the add-on, the PC program and the mobile page.
"""
import os
import time
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle

from i18n import T

# ---- colors (same as the add-on) -------------------------------------------
BG, ROWBG, HEAD = "#0b0d14", "#1a1a26", "#232338"
FG, MUTED, DIM, SOFT, GOLD = "#e8ecf7", "#9a9fb8", "#6b7090", "#b0b0b8", "#ffd100"
KINDC = {"accept": "#6fdc8c", "tentative": "#f5a855", "decline": "#f07272", "pending": "#c9cdd8"}
PENDING_NAME = "#8f93a3"
DIFF = {"mythic": (T("Mythic"), "#ff8000"), "heroic": (T("Heroic"), "#a336ed"), "normal": (T("Normal"), "#0070de")}
UNKNOWN = "#595a6b"
TAGC = {T("Locked"): "#ffd100", T("Overlap"): "#f5a855", T("Note"): "#66ccff", T("Check difficulty"): "#f5a855"}
ROLE = {"T": (T("Tank"), "#4da6ff"), "H": (T("Healer"), "#4dff6e"), "D": (T("DPS"), "#ff5555")}
CLASS_COLOR = {"WARRIOR": "#C79C6E", "PALADIN": "#F58CBA", "HUNTER": "#ABD473", "ROGUE": "#FFF569", "PRIEST": "#FFFFFF",
               "DEATHKNIGHT": "#E0505F", "SHAMAN": "#2C8CF0", "MAGE": "#40C7EB", "WARLOCK": "#8788EE", "MONK": "#00FF96",
               "DRUID": "#FF7D0A", "DEMONHUNTER": "#B65BE0", "EVOKER": "#33B79F"}   # dark class colors are brightened a little for the PDF
CLASS_KO = {"WARRIOR": T("Warrior"), "PALADIN": T("Paladin"), "HUNTER": T("Hunter"), "ROGUE": T("Rogue"), "PRIEST": T("Priest"),
            "DEATHKNIGHT": T("Death Knight"), "SHAMAN": T("Shaman"), "MAGE": T("Mage"), "WARLOCK": T("Warlock"), "MONK": T("Monk"),
            "DRUID": T("Druid"), "DEMONHUNTER": T("Demon Hunter"), "EVOKER": T("Evoker")}
STATUS = [T("Invited"), T("Accepted"), T("Declined"), T("Confirmed"), T("Out"), T("Standby"), T("Signed up"), T("Not signed up"), T("Tentative")]
CHAR_ORDER = {"accept": 0, "tentative": 1, "pending": 2, "decline": 3}
RANK = {"decline": 0, "pending": 1, "tentative": 2, "accept": 3}
WD = T("Sun Mon Tue Wed Thu Fri Sat").split()

PAGE_W, PAGE_H = 400, 720          # phone screen proportions (pt)
MARGIN = 16

# ---- fonts -----------------------------------------------------------------
FONT_CANDIDATES = [
    (r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\malgunbd.ttf", None),                 # Windows Malgun Gothic
    (r"C:\Windows\Fonts\gulim.ttc", r"C:\Windows\Fonts\gulim.ttc", 0),                       # Windows Gulim (fallback)
    ("/System/Library/Fonts/AppleSDGothicNeo.ttc", "/System/Library/Fonts/AppleSDGothicNeo.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 1),
    ("/usr/share/fonts/truetype/nanum/NanumGothic.ttf", "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf", None),
]
_fonts = None


def fonts():
    """register a font with Korean glyphs and return its (regular, bold) names"""
    global _fonts
    if _fonts:
        return _fonts
    for reg, bold, idx in FONT_CANDIDATES:
        if os.path.exists(reg):
            try:
                kw = {"subfontIndex": idx} if idx is not None else {}
                pdfmetrics.registerFont(TTFont("WCReg", reg, **kw))
                pdfmetrics.registerFont(TTFont("WCBold", bold if os.path.exists(bold) else reg, **kw))
                _fonts = ("WCReg", "WCBold")
                return _fonts
            except Exception:
                continue
    import i18n
    if i18n.LANG != "ko":                                  # English text works with the built-in font
        _fonts = ("Helvetica", "Helvetica-Bold")
        return _fonts
    raise RuntimeError(T("No font for the PDF was found (Malgun Gothic)."))


# ---- calculations (same rules as the mobile page) --------------------------
def kind_of(s):
    if s in (1, 3, 6):
        return "accept"
    if s in (2, 4):
        return "decline"
    if s in (8, 5):
        return "tentative"
    return "pending"


def ev_dt(ev):
    y, m, d = (int(x) for x in ev["date"].split("-"))
    return datetime(y, m, d, int(ev["hour"]), int(ev["minute"]))


def my_kind(ev):
    m = ev.get("mine") or []
    if not m:
        return "pending"
    return max((kind_of(c.get("status")) for c in m), key=lambda k: RANK[k])


def status_name(s):
    s = s or 0
    return STATUS[s] if 0 <= s < len(STATUS) else "?"


def c(text, color, bold=False):
    t = f'<font color="{color}">{escape(str(text))}</font>'
    return f"<b>{t}</b>" if bold else t


def rel_text(ev, now):
    mins = round((ev_dt(ev) - now).total_seconds() / 60)
    if -240 < mins <= 0:
        return c(T("In progress"), KINDC["accept"])
    if mins < 60:
        return c(T("in {0} min", mins), KINDC["tentative"])
    if mins < 1440:
        return c(T("in {0}h", mins // 60), FG)
    return c(T("in {0}d", mins // 1440), MUTED)


# ---- PDF -------------------------------------------------------------------
def build_report(cal, path, days=30, now=None):
    """cal = calendar_server.build_calendar() result. Writes the PDF to path, returns the event count"""
    reg, bold = fonts()
    now = now or datetime.now()
    st = {
        "h1": ParagraphStyle("h1", fontName=bold, fontSize=18, leading=23, textColor=HexColor(FG)),
        "sub": ParagraphStyle("sub", fontName=reg, fontSize=9, leading=13, textColor=HexColor(MUTED)),
        "sec": ParagraphStyle("sec", fontName=bold, fontSize=12, leading=16, textColor=HexColor(GOLD), spaceBefore=10, spaceAfter=5),
        "t": ParagraphStyle("t", fontName=bold, fontSize=12, leading=16, textColor=HexColor(FG)),
        "m": ParagraphStyle("m", fontName=reg, fontSize=9.5, leading=13.5, textColor=HexColor(SOFT)),
        "n": ParagraphStyle("n", fontName=reg, fontSize=9.5, leading=14, textColor=HexColor(FG)),
        "g": ParagraphStyle("g", fontName=bold, fontSize=9.5, leading=14, textColor=HexColor(FG)),
        "s": ParagraphStyle("s", fontName=reg, fontSize=8, leading=11, textColor=HexColor(DIM)),
    }
    gen = max([ch.get("updated") or 0 for ch in cal.get("chars", [])] + [0])
    gen_txt = time.strftime("%m/%d %H:%M", time.localtime(gen)) if gen else T("unknown")
    events = [e for e in cal.get("events", [])
              if (ev_dt(e) - now).total_seconds() > -4 * 3600 and (ev_dt(e) - now).days < days]
    events.sort(key=ev_dt)

    story = [Paragraph(T("Raid responses"), st["h1"]),
             Paragraph(T("Game data as of {0} · PDF made {1:%m/%d %H:%M} · {2} upcoming", gen_txt, now, len(events)), st["sub"]),
             Paragraph(T("Raid responses only update while you are in game. Check the 'Game data' time above."), st["s"]),
             Spacer(1, 6)]

    # summary of my events that need a reply
    need = [e for e in events if any(kind_of(m.get("status")) == "pending" for m in e.get("mine") or []) and ev_dt(e) > now]
    if need:
        story.append(Paragraph(T("Events waiting for my reply: {0}", len(need)), st["sec"]))
        for e in need:
            dt = ev_dt(e)
            who = ", ".join(m.get("name") or "?" for m in e["mine"] if kind_of(m.get("status")) == "pending")
            story.append(Paragraph(f"{c(f'{dt.month}/{dt.day}({WD[(dt.weekday() + 1) % 7]}) {dt:%H:%M}', SOFT)}  "
                                   f"{c(e['title'], FG, True)}  {c('· ' + who, PENDING_NAME)}", st["n"]))

    story.append(Paragraph(T("Upcoming"), st["sec"]))
    if not events:
        story.append(Paragraph(T("No events in the next 30 days."), st["m"]))
    inner_w = PAGE_W - MARGIN * 2
    for ev in events:
        story.append(event_table(ev, st, now, inner_w))
        story.append(Spacer(1, 7))

    def page_bg(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(HexColor(BG))
        canvas.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
        canvas.setFont(reg, 7.5)
        canvas.setFillColor(HexColor(DIM))
        canvas.drawRightString(PAGE_W - MARGIN, 9, T("Warband Calendar · page {0}", doc.page))
        canvas.restoreState()

    tmp = path + ".tmp"
    doc = BaseDocTemplate(tmp, pagesize=(PAGE_W, PAGE_H), leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=MARGIN, bottomMargin=MARGIN + 6, title=T("Raid responses"), author="Warband Calendar")
    frame = Frame(MARGIN, MARGIN + 6, inner_w, PAGE_H - MARGIN * 2 - 6, id="f", leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=page_bg)])
    doc.build(story)
    os.replace(tmp, path)            # swap in only when complete so Drive never uploads a half-written file
    return len(events)


def event_table(ev, st, now, width):
    """one event card laid out like the in-game card (difficulty stripe + lines)"""
    name, col = DIFF.get(ev.get("diff"), (None, UNKNOWN))
    dt = ev_dt(ev)
    k = my_kind(ev)
    rows = []
    # 1) date · time · title
    tags = [t for t, on in ((T("Locked"), ev.get("locked")), (T("Overlap"), ev.get("overlap")), (T("Check difficulty"), ev.get("diffWarn"))) if on]
    wd = (dt.weekday() + 1) % 7
    wdc = "#ff6060" if wd == 0 else "#70a0ff" if wd == 6 else SOFT
    rows.append(Paragraph(f"{c(f'{dt.month}/{dt.day}', FG, True)}{c('(' + WD[wd] + ')', wdc)}  {c(f'{dt:%H:%M}', '#d0d0d8', True)}  "
                          f"{c(ev['title'], KINDC[k], True)}" + "".join("  " + c(t, TAGC[t]) for t in tags), st["t"]))
    # 2) difficulty · raid accepted · time left
    roster = ev.get("roster")
    meta = []
    if name:
        meta.append(c(name, col, True))
    cnt = {kk: [] for kk in KINDC}
    for p in roster or []:
        cnt[kind_of(p.get("s"))].append(p)
    if roster is not None:
        acc, tgt = len(cnt["accept"]), ev.get("target")
        if tgt:
            short = tgt - acc
            meta.append(T("Raid accepted ") + c(f"{acc}/{tgt}", KINDC["accept"] if short <= 0 else KINDC["tentative"], True)
                        + ("  " + c(T("{0} short", short), KINDC["decline"]) if short > 0 else ""))
        else:
            meta.append(T("Raid accepted ") + c(T("{0} players", acc), FG, True))
    meta.append(rel_text(ev, now))
    rows.append(Paragraph("   ".join(meta), st["m"]))
    # 3) my characters
    mine = sorted(enumerate(ev.get("mine") or []), key=lambda ic: (CHAR_ORDER[kind_of(ic[1].get("status"))], ic[0]))
    if mine:
        parts = []
        for _, m in mine:
            kk = kind_of(m.get("status"))
            if kk == "pending":
                parts.append(c(f"{m.get('name')}({status_name(m.get('status'))})", PENDING_NAME))
            else:
                parts.append(c(m.get("name"), CLASS_COLOR.get(m.get("class"), FG)) + c(f"({status_name(m.get('status'))})", KINDC[kk]))
        rows.append(Paragraph(T("My characters  ") + "  ".join(parts), st["m"]))
    # 4) raid responses (main part)
    if roster is None:
        rows.append(Paragraph(T("No invitee data saved yet. Open this event once in game to save it."), st["s"]))
    else:
        for kk, label in (("accept", T("Accepted")), ("tentative", T("Tentative")), ("pending", T("No reply")), ("decline", T("Declined"))):
            ps = cnt[kk]
            if not ps:
                continue
            head = c(f"{label} {len(ps)}", KINDC[kk], True)
            if kk == "accept":
                # accepted grouped by role
                groups = []
                for code, (rn, rc) in list(ROLE.items()) + [("?", ("?", MUTED))]:
                    g = [p for p in ps if (p.get("role") if p.get("role") in ROLE else "?") == code]
                    if g:
                        names = ", ".join(c((p.get("n") or "?").split("-")[0], CLASS_COLOR.get(p.get("c"), FG)) for p in g)
                        groups.append((c(f"{rn} {len(g)}", rc, True) + " " if code != "?" else "") + names)
                body = "  /  ".join(groups)
            else:
                fg = PENDING_NAME if kk in ("pending", "decline") else None
                body = ", ".join(c((p.get("n") or "?").split("-")[0], fg or CLASS_COLOR.get(p.get("c"), FG)) for p in ps)
            rows.append(Paragraph(f"{head}   {body}", st["n"]))
        if ev.get("diff"):
            have = {p.get("c") for p in cnt["accept"] if p.get("c")}
            miss = [cl for cl in CLASS_KO if cl not in have]
            if miss:
                rows.append(Paragraph(c(T("Missing classes {0}  ", len(miss)), KINDC["decline"], True)
                                      + ", ".join(c(CLASS_KO[cl], CLASS_COLOR[cl]) for cl in miss), st["m"]))
        if ev.get("rosterSavedAt"):
            rows.append(Paragraph(T("Invitees saved {0}", time.strftime('%m/%d %H:%M', time.localtime(ev['rosterSavedAt']))), st["s"]))
    data = [["", r] for r in rows]
    t = Table(data, colWidths=[4, width - 4])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), HexColor(col)),
        ("BACKGROUND", (1, 0), (1, -1), HexColor(ROWBG)),
        ("LEFTPADDING", (0, 0), (0, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 0),
        ("LEFTPADDING", (1, 0), (1, -1), 10), ("RIGHTPADDING", (1, 0), (1, -1), 10),
        ("TOPPADDING", (1, 0), (1, -1), 1.5), ("BOTTOMPADDING", (1, 0), (1, -1), 1.5),
        ("TOPPADDING", (1, 0), (1, 0), 8), ("BOTTOMPADDING", (1, -1), (1, -1), 8),
        ("LINEBELOW", (1, 2 if mine else 1), (1, 2 if mine else 1), 0.5, HexColor("#2a2a40")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t
