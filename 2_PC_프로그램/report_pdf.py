"""응답 현황 PDF — PC가 꺼져 있어도 폰(구글 드라이브 앱)에서 공대원 응답을 보기 위한 파일

폰 화면과 같은 데이터(calendar_server.build_calendar 결과)를 받아,
다가오는 일정마다 수락 / 미정 / 응답 없음 / 거절 명단을 폰 화면 비율의 PDF로 만듭니다.
색은 게임 애드온·PC 프로그램·폰 화면과 같은 값을 씁니다.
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

# ---- 색 (애드온과 같은 값) -------------------------------------------------
BG, ROWBG, HEAD = "#0b0d14", "#1a1a26", "#232338"
FG, MUTED, DIM, SOFT, GOLD = "#e8ecf7", "#9a9fb8", "#6b7090", "#b0b0b8", "#ffd100"
KINDC = {"accept": "#6fdc8c", "tentative": "#f5a855", "decline": "#f07272", "pending": "#c9cdd8"}
PENDING_NAME = "#8f93a3"
DIFF = {"mythic": ("신화", "#ff8000"), "heroic": ("영웅", "#a336ed"), "normal": ("일반", "#0070de")}
UNKNOWN = "#595a6b"
TAGC = {"잠김": "#ffd100", "겹침": "#f5a855", "메모": "#66ccff", "난이도 확인": "#f5a855"}
ROLE = {"T": ("탱", "#4da6ff"), "H": ("힐", "#4dff6e"), "D": ("딜", "#ff5555")}
CLASS_COLOR = {"WARRIOR": "#C79C6E", "PALADIN": "#F58CBA", "HUNTER": "#ABD473", "ROGUE": "#FFF569", "PRIEST": "#FFFFFF",
               "DEATHKNIGHT": "#E0505F", "SHAMAN": "#2C8CF0", "MAGE": "#40C7EB", "WARLOCK": "#8788EE", "MONK": "#00FF96",
               "DRUID": "#FF7D0A", "DEMONHUNTER": "#B65BE0", "EVOKER": "#33B79F"}   # 어두운 직업색은 PDF에서 조금 밝게
CLASS_KO = {"WARRIOR": "전사", "PALADIN": "성기사", "HUNTER": "사냥꾼", "ROGUE": "도적", "PRIEST": "사제",
            "DEATHKNIGHT": "죽음의 기사", "SHAMAN": "주술사", "MAGE": "마법사", "WARLOCK": "흑마법사", "MONK": "수도사",
            "DRUID": "드루이드", "DEMONHUNTER": "악마 사냥꾼", "EVOKER": "기원사"}
STATUS = ["초대됨", "수락", "거절", "확정", "불참", "대기", "신청", "미신청", "미정"]
CHAR_ORDER = {"accept": 0, "tentative": 1, "pending": 2, "decline": 3}
RANK = {"decline": 0, "pending": 1, "tentative": 2, "accept": 3}
WD = "일월화수목금토"

PAGE_W, PAGE_H = 400, 720          # 폰 화면 비율 (pt)
MARGIN = 16

# ---- 글꼴 ------------------------------------------------------------------
FONT_CANDIDATES = [
    (r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\malgunbd.ttf", None),                 # Windows 맑은 고딕
    (r"C:\Windows\Fonts\gulim.ttc", r"C:\Windows\Fonts\gulim.ttc", 0),                       # Windows 굴림 (예비)
    ("/System/Library/Fonts/AppleSDGothicNeo.ttc", "/System/Library/Fonts/AppleSDGothicNeo.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 1),
    ("/usr/share/fonts/truetype/nanum/NanumGothic.ttf", "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf", None),
]
_fonts = None


def fonts():
    """한글 글꼴을 등록하고 (보통, 굵게) 이름을 돌려줌"""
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
    raise RuntimeError("PDF에 쓸 한글 글꼴(맑은 고딕)을 찾지 못했어요.")


# ---- 계산 (폰 화면과 같은 규칙) ---------------------------------------------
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
        return c("진행 중", KINDC["accept"])
    if mins < 60:
        return c(f"{mins}분 후", KINDC["tentative"])
    if mins < 1440:
        return c(f"{mins // 60}시간 후", FG)
    return c(f"{mins // 1440}일 후", MUTED)


# ---- PDF -------------------------------------------------------------------
def build_report(cal, path, days=30, now=None):
    """cal = calendar_server.build_calendar() 결과. path 에 PDF 를 씀. 일정 수를 돌려줌"""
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
    gen_txt = time.strftime("%m/%d %H:%M", time.localtime(gen)) if gen else "알 수 없음"
    events = [e for e in cal.get("events", [])
              if (ev_dt(e) - now).total_seconds() > -4 * 3600 and (ev_dt(e) - now).days < days]
    events.sort(key=ev_dt)

    story = [Paragraph("레이드 응답 현황", st["h1"]),
             Paragraph(f"게임 데이터 {gen_txt} 기준 · PDF {now:%m/%d %H:%M} 생성 · 다가오는 일정 {len(events)}개", st["sub"]),
             Paragraph("공대원 응답은 게임에 접속했을 때만 갱신돼요. 위의 '게임 데이터' 시각을 확인하세요.", st["s"]),
             Spacer(1, 6)]

    # 응답이 필요한 내 일정 요약
    need = [e for e in events if any(kind_of(m.get("status")) == "pending" for m in e.get("mine") or []) and ev_dt(e) > now]
    if need:
        story.append(Paragraph(f"내가 응답할 일정 {len(need)}개", st["sec"]))
        for e in need:
            dt = ev_dt(e)
            who = ", ".join(m.get("name") or "?" for m in e["mine"] if kind_of(m.get("status")) == "pending")
            story.append(Paragraph(f"{c(f'{dt.month}/{dt.day}({WD[(dt.weekday() + 1) % 7]}) {dt:%H:%M}', SOFT)}  "
                                   f"{c(e['title'], FG, True)}  {c('· ' + who, PENDING_NAME)}", st["n"]))

    story.append(Paragraph("다가오는 일정", st["sec"]))
    if not events:
        story.append(Paragraph("앞으로 30일 안에 잡힌 일정이 없어요.", st["m"]))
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
        canvas.drawRightString(PAGE_W - MARGIN, 9, f"Warband Calendar · {doc.page}쪽")
        canvas.restoreState()

    tmp = path + ".tmp"
    doc = BaseDocTemplate(tmp, pagesize=(PAGE_W, PAGE_H), leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=MARGIN, bottomMargin=MARGIN + 6, title="레이드 응답 현황", author="Warband Calendar")
    frame = Frame(MARGIN, MARGIN + 6, inner_w, PAGE_H - MARGIN * 2 - 6, id="f", leftPadding=0, rightPadding=0,
                  topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=page_bg)])
    doc.build(story)
    os.replace(tmp, path)            # 다 만든 뒤 바꿔 끼워서, 드라이브가 반쯤 쓴 파일을 올리지 않게
    return len(events)


def event_table(ev, st, now, width):
    """게임 카드와 같은 배치의 일정 한 장 (왼쪽 난이도 띠 + 내용 줄들)"""
    name, col = DIFF.get(ev.get("diff"), (None, UNKNOWN))
    dt = ev_dt(ev)
    k = my_kind(ev)
    rows = []
    # 1) 날짜·시간·제목
    tags = [t for t, on in (("잠김", ev.get("locked")), ("겹침", ev.get("overlap")), ("난이도 확인", ev.get("diffWarn"))) if on]
    wd = (dt.weekday() + 1) % 7
    wdc = "#ff6060" if wd == 0 else "#70a0ff" if wd == 6 else SOFT
    rows.append(Paragraph(f"{c(f'{dt.month}/{dt.day}', FG, True)}{c('(' + WD[wd] + ')', wdc)}  {c(f'{dt:%H:%M}', '#d0d0d8', True)}  "
                          f"{c(ev['title'], KINDC[k], True)}" + "".join("  " + c(t, TAGC[t]) for t in tags), st["t"]))
    # 2) 난이도 · 공대 수락 · 남은 시간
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
            meta.append("공대 수락 " + c(f"{acc}/{tgt}", KINDC["accept"] if short <= 0 else KINDC["tentative"], True)
                        + ("  " + c(f"{short}명 부족", KINDC["decline"]) if short > 0 else ""))
        else:
            meta.append("공대 수락 " + c(f"{acc}명", FG, True))
    meta.append(rel_text(ev, now))
    rows.append(Paragraph("   ".join(meta), st["m"]))
    # 3) 내 캐릭터
    mine = sorted(enumerate(ev.get("mine") or []), key=lambda ic: (CHAR_ORDER[kind_of(ic[1].get("status"))], ic[0]))
    if mine:
        parts = []
        for _, m in mine:
            kk = kind_of(m.get("status"))
            if kk == "pending":
                parts.append(c(f"{m.get('name')}({status_name(m.get('status'))})", PENDING_NAME))
            else:
                parts.append(c(m.get("name"), CLASS_COLOR.get(m.get("class"), FG)) + c(f"({status_name(m.get('status'))})", KINDC[kk]))
        rows.append(Paragraph("내 캐릭터  " + "  ".join(parts), st["m"]))
    # 4) 공대원 응답 (메인)
    if roster is None:
        rows.append(Paragraph("참가자 정보가 아직 저장되지 않았어요. 게임에서 이 일정을 한 번 열어 보면 저장돼요.", st["s"]))
    else:
        for kk, label in (("accept", "수락"), ("tentative", "미정"), ("pending", "응답 없음"), ("decline", "거절")):
            ps = cnt[kk]
            if not ps:
                continue
            head = c(f"{label} {len(ps)}", KINDC[kk], True)
            if kk == "accept":
                # 수락은 역할별로 묶어서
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
                rows.append(Paragraph(c(f"빠진 직업 {len(miss)}  ", KINDC["decline"], True)
                                      + ", ".join(c(CLASS_KO[cl], CLASS_COLOR[cl]) for cl in miss), st["m"]))
        if ev.get("rosterSavedAt"):
            rows.append(Paragraph(f"참가자 정보 {time.strftime('%m/%d %H:%M', time.localtime(ev['rosterSavedAt']))} 저장", st["s"]))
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
