"""PC 프로그램의 '달력' 화면 — 애드온이 저장한 일정을 게임 밖에서 보기

폰 화면과 같은 데이터(calendar_server.build_calendar)를 씁니다.
왼쪽: 월 달력(칸마다 시간·제목, 왼쪽 띠 = 난이도, 글자 색 = 내 응답)
오른쪽: 고른 날 / 다가오는 일정 카드 → 누르면 세부 정보(내 캐릭터, 공대 인원, 역할별 명단, 빠진 직업)
"""
import calendar as pycal
import json
import time
import tkinter as tk
from datetime import date, datetime

BG, PANEL, CARD, BORDER = "#0b0d14", "#11141f", "#1a2036", "#2a3150"
CARD2, CARD3, HOVER = "#151a2c", "#1f2540", "#232b4a"
ROWBG, ROWHOVER = "#1a1a26", "#24243a"   # 게임 패널 카드와 같은 바탕
FG, MUTED, DIM, ACC = "#e8ecf7", "#8a93ad", "#5d6582", "#7c8cff"
GOLD = "#ffd100"
# 색은 게임 애드온(WarbandCalendar.lua)과 같은 값을 씁니다
DIFF = {"mythic": ("신화", "#ff8000"), "heroic": ("영웅", "#a336ed"), "normal": ("일반", "#0070de")}
UNKNOWN = "#595a6b"
KINDC = {"accept": "#6fdc8c", "tentative": "#f5a855", "decline": "#f07272", "pending": "#c9cdd8"}
PENDING_NAME = "#8f93a3"     # 응답 안 한 내 캐릭터 이름
TIME_FG, SOFT = "#d0d0d8", "#b0b0b8"
TAGC = {"잠김": "#ffd100", "겹침": "#ff9f1a", "메모": "#66ccff", "난이도 확인": "#ff9f1a"}
KINDN = {"accept": "수락", "tentative": "미정", "pending": "응답 없음", "decline": "거절"}
STATUS = ["초대됨", "수락", "거절", "확정", "불참", "대기", "신청", "미신청", "미정"]
PRIORITY = {1: 1, 3: 1, 6: 1, 8: 2, 5: 3, 0: 4, 7: 4, 2: 5, 4: 5}
RANK = {"decline": 0, "pending": 1, "tentative": 2, "accept": 3}
CHAR_ORDER = {"accept": 0, "tentative": 1, "pending": 2, "decline": 3}
ROLE = {"T": ("탱커", "#4da6ff"), "H": ("힐러", "#4dff6e"), "D": ("딜러", "#ff5555")}
CLASS_COLOR = {"WARRIOR": "#C79C6E", "PALADIN": "#F58CBA", "HUNTER": "#ABD473", "ROGUE": "#FFF569", "PRIEST": "#FFFFFF",
               "DEATHKNIGHT": "#C41F3B", "SHAMAN": "#0070DE", "MAGE": "#40C7EB", "WARLOCK": "#8788EE", "MONK": "#00FF96",
               "DRUID": "#FF7D0A", "DEMONHUNTER": "#A330C9", "EVOKER": "#33937F"}
CLASS_KO = {"WARRIOR": "전사", "PALADIN": "성기사", "HUNTER": "사냥꾼", "ROGUE": "도적", "PRIEST": "사제",
            "DEATHKNIGHT": "죽음의 기사", "SHAMAN": "주술사", "MAGE": "마법사", "WARLOCK": "흑마법사", "MONK": "수도사",
            "DRUID": "드루이드", "DEMONHUNTER": "악마 사냥꾼", "EVOKER": "기원사"}
ETYPE = {0: "공격대", 1: "던전", 2: "PvP", 3: "모임", 4: "기타"}
WD = "일월화수목금토"


def kind_of(s):
    if s in (1, 3, 6):
        return "accept"
    if s in (2, 4):
        return "decline"
    if s in (8, 5):
        return "tentative"
    return "pending"


def parse_color(v):
    for lim, col in ((100, "#e5cc80"), (99, "#e268a8"), (95, "#ff8000"), (75, "#a335ee"), (50, "#0070ff"), (25, "#1eff00")):
        if v >= lim:
            return col
    return "#9d9d9d"


def ev_dt(ev):
    y, m, d = (int(x) for x in ev["date"].split("-"))
    return datetime(y, m, d, int(ev["hour"]), int(ev["minute"]))


def wd_of(dt):
    return (dt.weekday() + 1) % 7          # 일요일 = 0


def rel_time(ev):
    mins = round((ev_dt(ev) - datetime.now()).total_seconds() / 60)
    if -240 < mins <= 0:
        return "진행 중", KINDC["accept"]
    if mins <= 0:
        return "지남", DIM
    if mins < 60:
        return f"{mins}분 후", KINDC["tentative"]
    if mins < 1440:
        return f"{mins // 60}시간 후", FG
    return f"{mins // 1440}일 후", MUTED


def status_name(s):
    s = s or 0
    return STATUS[s] if 0 <= s < len(STATUS) else "?"


def shorten(text, n):
    text = text or ""
    return text if len(text) <= n else text[:max(1, n - 1)] + "…"


def blend(hex_color, bg=CARD3, a=0.28):
    """난이도 색을 어두운 바탕에 섞은 색 (칸 안 일정 바탕)"""
    def rgb(h):
        h = h.lstrip("#")
        return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    c, b = rgb(hex_color), rgb(bg)
    return "#%02x%02x%02x" % tuple(int(b[i] + (c[i] - b[i]) * a) for i in range(3))


class Scroll(tk.Frame):
    """세로 스크롤 영역. 마우스가 이 영역(안의 카드 포함) 위에 있으면 휠로 스크롤"""

    def __init__(self, parent, bg):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0, yscrollincrement=24)
        self.bar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview, width=10,
                                bg=bg, troughcolor=bg, bd=0, highlightthickness=0, relief="flat")
        self.inner = tk.Frame(self.canvas, bg=bg)
        self.win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.bar.pack(side="right", fill="y")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.win, width=e.width))
        root = self.winfo_toplevel()
        root.bind_all("<MouseWheel>", self._wheel, add="+")                      # Windows / macOS
        root.bind_all("<Button-4>", lambda e: self._wheel(e, -1), add="+")       # Linux
        root.bind_all("<Button-5>", lambda e: self._wheel(e, 1), add="+")

    def _inside(self, e):
        try:
            w = self.winfo_containing(e.x_root, e.y_root)
        except (KeyError, tk.TclError):
            return False
        while w is not None:
            if w is self.canvas or w is self.bar:
                return True
            w = w.master
        return False

    def _wheel(self, e, step=None):
        if not self.winfo_ismapped() or not self._inside(e):
            return
        if self.inner.winfo_height() <= self.canvas.winfo_height():
            return                                   # 내용이 다 보이면 굴릴 필요 없음
        if step is None:
            step = -1 if e.delta > 0 else 1
            step *= max(1, abs(int(e.delta)) // 120) * 2
        self.canvas.yview_scroll(step, "units")

    def clear(self):
        for w in self.inner.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)


class CalendarPage:
    """MainWindow 에 붙는 '달력' 화면"""

    def __init__(self, win, page):
        self.win, self.page = win, page
        self.data, self.payload, self.error = None, None, None
        t = date.today()
        self.year, self.month, self.sel = t.year, t.month, t.isoformat()
        self.char, self.need_only, self.detail_key = "", False, None
        self.roster_filter = "all"
        self._char_keys = {"모든 캐릭터": ""}
        self._resize_job, self._last_w = None, 0
        self._build()

    def F(self, size=10, bold=False):
        return self.win.font(size, bold)

    def L(self, parent, text="", size=10, fg=FG, bold=False, bg=None, **kw):
        return tk.Label(parent, text=text, font=self.F(size, bold), fg=fg, bg=bg or parent["bg"], anchor="w", justify="left", **kw)

    # ------------------------------------------------------------------ 뼈대
    def _build(self):
        page = self.page
        top = tk.Frame(page, bg=BG)
        top.pack(fill="x")
        self.L(top, "달력", 20, FG, True).pack(side="left")
        self.chips = tk.Frame(top, bg=BG)
        self.chips.pack(side="left", padx=(14, 0), pady=(6, 0))

        bar = tk.Frame(page, bg=BG)
        bar.pack(fill="x", pady=(12, 10))
        self._btn(bar, "‹", lambda: self.shift(-1), w=3).pack(side="left")
        self.title = self.L(bar, "", 15, FG, True)
        self.title.pack(side="left", padx=12)
        self._btn(bar, "›", lambda: self.shift(1), w=3).pack(side="left")
        self._btn(bar, "오늘", self.go_today, w=5).pack(side="left", padx=(10, 0))
        self.need_btn = self._btn(bar, "응답 필요만", self.toggle_need, w=11)
        self.need_btn.pack(side="right")
        self.char_var = tk.StringVar(value="모든 캐릭터")
        self.char_menu = tk.OptionMenu(bar, self.char_var, "모든 캐릭터")
        self.char_menu.config(font=self.F(10), bg=CARD, fg=FG, activebackground=HOVER, activeforeground=FG, relief="flat",
                              bd=0, highlightthickness=1, highlightbackground=BORDER, width=14, indicatoron=False, cursor="hand2")
        self.char_menu["menu"].config(font=self.F(10), bg=CARD, fg=FG, activebackground="#2b3358", bd=0)
        self.char_menu.pack(side="right", padx=(0, 8))
        self.L(bar, "캐릭터", 9, MUTED).pack(side="right", padx=(0, 6))

        body = tk.Frame(page, bg=BG)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=3, uniform="c")
        body.columnconfigure(1, weight=2, uniform="c")
        body.rowconfigure(0, weight=1)

        # 왼쪽: 월 달력
        left = tk.Frame(body, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        head = tk.Frame(left, bg=BG)
        head.pack(fill="x")
        for i, w in enumerate(WD):
            head.columnconfigure(i, weight=1, uniform="w")
            tk.Label(head, text=w, font=self.F(9, True), bg=BG,
                     fg="#ff7b7b" if i == 0 else "#7ba4ff" if i == 6 else MUTED).grid(row=0, column=i, pady=(0, 4))
        self.grid = tk.Frame(left, bg=BG)
        self.grid.pack(fill="both", expand=True)
        self.grid.bind("<Configure>", self._on_resize)
        self.cells = []
        for r in range(6):
            for col in range(7):
                self.grid.columnconfigure(col, weight=1, uniform="w")
                cell = tk.Frame(self.grid, bg=CARD2, highlightthickness=1, highlightbackground=BORDER, cursor="hand2")
                nrow = tk.Frame(cell, bg=CARD2)
                nrow.pack(fill="x", padx=6, pady=(4, 2))
                num = tk.Label(nrow, text="", font=self.F(10, True), bg=CARD2, fg=MUTED, anchor="w")
                num.pack(side="left")
                dot = tk.Label(nrow, text="", font=self.F(8), bg=CARD2, fg=KINDC["tentative"])
                dot.pack(side="right")
                box = tk.Frame(cell, bg=CARD2)
                box.pack(fill="both", expand=True, padx=4, pady=(0, 4))
                self.cells.append({"frame": cell, "num": num, "dot": dot, "nrow": nrow, "box": box, "date": None, "r": r, "c": col})
        leg = tk.Frame(left, bg=BG)
        leg.pack(fill="x", pady=(8, 0))
        for name, col in DIFF.values():
            tk.Label(leg, text="■", font=self.F(9), bg=BG, fg=col).pack(side="left")
            self.L(leg, name + "   ", 9, MUTED).pack(side="left")
        self.L(leg, "│  글자 색 = 내 응답  ", 9, DIM).pack(side="left")
        for k in ("accept", "tentative", "decline"):
            self.L(leg, KINDN[k] + "  ", 9, KINDC[k]).pack(side="left")
        tk.Label(leg, text="│  ●", font=self.F(9), bg=BG, fg=KINDC["tentative"]).pack(side="left")
        self.L(leg, " 응답 필요", 9, MUTED).pack(side="left")

        # 오른쪽: 카드 목록 / 세부
        right = tk.Frame(body, bg=BORDER)
        right.grid(row=0, column=1, sticky="nsew")
        self.side = tk.Frame(right, bg=PANEL)
        self.side.pack(fill="both", expand=True, padx=1, pady=1)
        self.actions = tk.Frame(self.side, bg=PANEL)
        self.actions.pack(side="bottom", fill="x")
        self.scroll = Scroll(self.side, PANEL)
        self.scroll.pack(fill="both", expand=True, padx=(14, 4), pady=(12, 6))
        self._side_w, self._side_job = 0, None
        self.side.bind("<Configure>", self._on_side_resize)

    def _btn(self, parent, text, cmd, w=None, bg=CARD, fg=FG):
        b = tk.Button(parent, text=text, command=cmd, font=self.F(10), bg=bg, fg=fg, activebackground=HOVER,
                      activeforeground=FG, relief="flat", bd=0, padx=10, pady=5, cursor="hand2",
                      highlightthickness=1, highlightbackground=BORDER)
        if w:
            b.config(width=w)
        return b

    def _on_resize(self, e):
        if abs(e.width - self._last_w) < 8:
            return
        self._last_w = e.width
        if self._resize_job:
            self.win.root.after_cancel(self._resize_job)
        self._resize_job = self.win.root.after(120, self.render_grid)

    def _on_side_resize(self, e):
        if abs(e.width - self._side_w) < 20:
            return
        first = self._side_w == 0
        self._side_w = e.width
        if self._side_job:
            self.win.root.after_cancel(self._side_job)
        if not first:
            self._side_job = self.win.root.after(150, self.render_side)

    # ------------------------------------------------------------------ 데이터
    def load(self):
        """폰 화면과 같은 데이터를 읽음 (바뀌었을 때만 다시 그림)"""
        try:
            payload = self.win.app.state.calendar_json()
            self.error = None
        except Exception as exc:
            payload, self.error = None, str(exc)
        if payload is not None and payload == self.payload:
            return False
        self.payload = payload
        self.data = json.loads(payload.decode("utf-8")) if payload else None
        self._update_char_menu()
        return True

    def refresh(self, force=False):
        if self.load() or force:
            self.render()

    def _update_char_menu(self):
        menu = self.char_menu["menu"]
        menu.delete(0, "end")
        chars = sorted((self.data or {}).get("chars", []), key=lambda c: str(c.get("name")))
        self._char_keys = {"모든 캐릭터": ""}
        menu.add_command(label="모든 캐릭터", command=lambda: self.pick_char("모든 캐릭터"))
        for c in chars:
            label = c.get("name") or c.get("key")
            if label in self._char_keys:
                label = c.get("key")
            self._char_keys[label] = c.get("key")
            menu.add_command(label=label, command=lambda l=label: self.pick_char(l))
        if self.char and self.char not in self._char_keys.values():
            self.char = ""
            self.char_var.set("모든 캐릭터")

    def pick_char(self, label):
        self.char_var.set(label)
        self.char = self._char_keys.get(label, "")
        self.render()

    def mine(self, ev):
        return [c for c in ev["mine"] if not self.char or c.get("char") == self.char]

    def my_kind(self, ev):
        m = self.mine(ev)
        if not m:
            return "pending"
        return max((kind_of(c.get("status")) for c in m), key=lambda k: RANK[k])

    def needs(self, ev):
        return any(kind_of(c.get("status")) == "pending" for c in self.mine(ev)) and ev_dt(ev) > datetime.now()

    def events(self):
        out = []
        for ev in (self.data or {}).get("events", []):
            if self.char and not any(c.get("char") == self.char for c in ev["mine"]):
                continue
            if self.need_only and not self.needs(ev):
                continue
            out.append(ev)
        return sorted(out, key=ev_dt)

    # ------------------------------------------------------------------ 조작
    def shift(self, d):
        m = self.month + d
        self.year += (m - 1) // 12
        self.month = (m - 1) % 12 + 1
        self.render()

    def go_today(self):
        t = date.today()
        self.year, self.month, self.sel, self.detail_key = t.year, t.month, t.isoformat(), None
        self.render()

    def toggle_need(self):
        self.need_only = not self.need_only
        self.render()

    def pick_day(self, dk):
        self.sel, self.detail_key = dk, None
        self.render()

    def open_event(self, key):
        self.detail_key, self.roster_filter = key, "all"
        self.render_side()

    def _click_ev(self, dk, key):
        self.sel, self.detail_key, self.roster_filter = dk, key, "all"
        self.render()

    # ------------------------------------------------------------------ 위쪽
    def render_top(self):
        for w in self.chips.winfo_children():
            w.destroy()

        def chip(text, fg=MUTED, bg=CARD, cmd=None):
            lab = tk.Label(self.chips, text=text, font=self.F(9, True), bg=bg, fg=fg, padx=9, pady=3)
            lab.pack(side="left", padx=(0, 6))
            if cmd:
                lab.config(cursor="hand2")
                lab.bind("<Button-1>", lambda e: cmd())
            return lab

        d = self.data
        if not d:
            chip(self.error or "불러오는 중…", KINDC["tentative"] if self.error else MUTED)
        else:
            upd = max([c.get("updated") or 0 for c in d.get("chars", [])] + [0])
            chip("게임 데이터 " + (time.strftime("%m/%d %H:%M", time.localtime(upd)) if upd else "알 수 없음") + " 기준")
            chip(f"캐릭터 {len(d.get('chars', []))}명")
            need = sum(1 for ev in d.get("events", []) if self.needs(ev))
            if need:
                chip(f"응답 필요 {need}건", "#1a1206", KINDC["tentative"], self.toggle_need)
        self.title.config(text=f"{self.year}년 {self.month}월")
        self.need_btn.config(bg="#3a2a0e" if self.need_only else CARD, fg=KINDC["tentative"] if self.need_only else FG,
                             highlightbackground=KINDC["tentative"] if self.need_only else BORDER)
        self.char_menu.config(highlightbackground=ACC if self.char else BORDER, fg=GOLD if self.char else FG)

    # ------------------------------------------------------------------ 월 달력
    def render(self):
        self.render_top()
        self.render_grid()
        self.render_side()

    def render_grid(self):
        evs = self.events()
        by_day = {}
        for ev in evs:
            by_day.setdefault(ev["date"], []).append(ev)
        today = date.today().isoformat()
        first_wd = wd_of(datetime(self.year, self.month, 1))
        ndays = pycal.monthrange(self.year, self.month)[1]
        weeks = (first_wd + ndays + 6) // 7
        cw = max(60, (self.grid.winfo_width() or 600) // 7)
        nchar = max(2, (cw - 50) // 9)                  # 칸 너비에 맞춘 제목 글자 수
        for r in range(6):
            self.grid.rowconfigure(r, weight=1 if r < weeks else 0, uniform="r" if r < weeks else "")
        for i, cell in enumerate(self.cells):
            day = i - first_wd + 1
            for w in cell["box"].winfo_children():
                w.destroy()
            fr = cell["frame"]
            if cell["r"] >= weeks:
                fr.grid_forget()
                continue
            fr.grid(row=cell["r"], column=cell["c"], sticky="nsew", padx=2, pady=2)
            if not (1 <= day <= ndays):
                cell["date"] = None
                for w in (fr, cell["nrow"], cell["num"], cell["dot"], cell["box"]):
                    w.config(bg=BG)
                    w.unbind("<Button-1>")
                fr.config(highlightbackground=BG, cursor="arrow")
                cell["num"].config(text="")
                cell["dot"].config(text="")
                continue
            dk = f"{self.year:04d}-{self.month:02d}-{day:02d}"
            cell["date"] = dk
            day_evs = by_day.get(dk, [])
            sel, is_today, past = dk == self.sel, dk == today, dk < today
            bg = "#202750" if sel else CARD2
            fr.config(bg=bg, cursor="hand2", highlightbackground=GOLD if sel else ACC if is_today else BORDER,
                      highlightthickness=2 if (sel or is_today) else 1)
            for w in (cell["nrow"], cell["box"], cell["dot"]):
                w.config(bg=bg)
            wd = cell["c"]
            numfg = "#bcd0ff" if is_today else "#ff7b7b" if wd == 0 else "#7ba4ff" if wd == 6 else FG
            if past and not sel:
                numfg = DIM
            cell["num"].config(text=f"{day}", bg=bg, fg=numfg, font=self.F(10, True))
            cell["dot"].config(text="●" if any(self.needs(e) for e in day_evs) else "")
            show = day_evs[:2]
            for ev in show:
                name, col = DIFF.get(ev.get("diff"), (None, UNKNOWN))
                k = self.my_kind(ev)
                pill = tk.Frame(cell["box"], bg=blend(col, CARD2, 0.22) if not past else CARD3)
                pill.pack(fill="x", pady=1)
                tk.Frame(pill, bg=col if not past else DIM, width=3).pack(side="left", fill="y")
                txt = tk.Frame(pill, bg=pill["bg"])
                txt.pack(side="left", fill="x", expand=True)
                # 게임 칸과 같은 두 줄: 시간·제목(내 응답 색) / 수락한 내 캐릭터(직업 색, 없으면 회색 '미수락')
                lab = tk.Label(txt, text=f"{int(ev['hour']):02d}:{int(ev['minute']):02d} {shorten(ev['title'], nchar)}",
                               anchor="w", font=self.F(8, True), bg=pill["bg"], fg=DIM if past else KINDC[k], padx=4, pady=0)
                lab.pack(fill="x")
                acc = [c for c in self.mine(ev) if kind_of(c.get("status")) == "accept"]
                if acc:
                    who = shorten(acc[0].get("name") or "?", max(3, nchar + 2)) + (f" +{len(acc) - 1}" if len(acc) > 1 else "")
                    wfg = DIM if past else CLASS_COLOR.get(acc[0].get("class"), FG)
                else:
                    who, wfg = "미수락", PENDING_NAME if not past else DIM
                lab2 = tk.Label(txt, text=who, anchor="w", font=self.F(8), bg=pill["bg"], fg=wfg, padx=4, pady=0)
                lab2.pack(fill="x")
                for w in (pill, txt, lab, lab2):
                    w.bind("<Button-1>", lambda e, key=ev["key"], d_=dk: self._click_ev(d_, key))
            if len(day_evs) > len(show):
                more = tk.Label(cell["box"], text=f"+{len(day_evs) - len(show)}개 더", font=self.F(8), bg=bg, fg=MUTED, anchor="w")
                more.pack(fill="x", padx=2)
                more.bind("<Button-1>", lambda e, d_=dk: self.pick_day(d_))
            for w in (fr, cell["num"], cell["box"], cell["nrow"], cell["dot"]):
                w.bind("<Button-1>", lambda e, d_=dk: self.pick_day(d_))

    # ------------------------------------------------------------------ 오른쪽
    def _clear_actions(self):
        for w in self.actions.winfo_children():
            w.destroy()

    def render_side(self):
        self.scroll.clear()
        self._clear_actions()
        box = self.scroll.inner
        if not self.data:
            self.L(box, "달력 정보를 아직 읽지 못했어요", 13, FG, True).pack(fill="x", pady=(4, 6))
            self.L(box, self.error or "게임에서 애드온을 켜고 한 번 접속/로그아웃하면 일정이 저장돼요.", 10, MUTED,
                   wraplength=360).pack(fill="x")
            return
        ev = next((e for e in self.data.get("events", []) if e["key"] == self.detail_key), None) if self.detail_key else None
        if ev:
            self._detail(box, ev)
        else:
            self._lists(box)

    def _section(self, parent, text, sub=None, top=14):
        row = tk.Frame(parent, bg=parent["bg"])
        row.pack(fill="x", pady=(top, 6))
        self.L(row, text, 12, GOLD, True).pack(side="left")
        if sub:
            self.L(row, "  " + sub, 9, MUTED).pack(side="left", pady=(3, 0))
        return row

    def _lists(self, box):
        dk = self.sel
        y, m, d = (int(x) for x in dk.split("-"))
        lab = "오늘" if dk == date.today().isoformat() else ""
        head = tk.Frame(box, bg=PANEL)
        head.pack(fill="x", pady=(0, 8))
        self.L(head, f"{m}월 {d}일 ({WD[wd_of(datetime(y, m, d))]})", 15, FG, True).pack(side="left")
        if lab:
            tk.Label(head, text=lab, font=self.F(9, True), bg="#2b3358", fg=GOLD, padx=8, pady=1).pack(side="left", padx=8, pady=(3, 0))
        evs = [e for e in self.events() if e["date"] == dk]
        if not evs:
            self.L(box, "이 날은 일정이 없어요", 10, MUTED).pack(fill="x", pady=(0, 4))
        for ev in evs:
            self._card(box, ev, False)
        now = datetime.now()
        up = [e for e in self.events() if ev_dt(e) > now and e["date"] != dk][:10]
        if up:
            self._section(box, "다가오는 일정", f"{len(up)}개")
            for ev in up:
                self._card(box, ev, True)

    def _card(self, parent, ev, show_date):
        """게임 오른쪽 패널의 카드와 같은 배치
        [난이도 띠] [날짜/요일] 21:00  제목(내 응답 색)              잠김 겹침 메모
                               신화   공대 수락 8/20                     2일 후
                               수도잠탱이(확정) 기사잠탱이(초대됨) ...
        """
        name, col = DIFF.get(ev.get("diff"), (None, UNKNOWN))
        k = self.my_kind(ev)
        card = tk.Frame(parent, bg=ROWBG, cursor="hand2")
        card.pack(fill="x", pady=(0, 4), padx=(0, 6))
        widgets = [card]
        stripe = tk.Frame(card, bg=col, width=4)
        stripe.pack(side="left", fill="y")
        widgets.append(stripe)
        dt = ev_dt(ev)
        if show_date:
            db = tk.Frame(card, bg=ROWBG, width=50)
            db.pack(side="left", fill="y")
            db.pack_propagate(False)
            wd = wd_of(dt)
            a = tk.Label(db, text=f"{dt.month}/{dt.day}", font=self.F(10, True), bg=ROWBG, fg=FG)
            a.pack(pady=(8, 0))
            b = tk.Label(db, text=WD[wd], font=self.F(9), bg=ROWBG, fg="#ff6060" if wd == 0 else "#70a0ff" if wd == 6 else "#b0b0b8")
            b.pack()
            widgets += [db, a, b]
        body = tk.Frame(card, bg=ROWBG)
        body.pack(side="left", fill="both", expand=True, padx=(8 if show_date else 10, 10), pady=(6, 7))
        widgets.append(body)
        sw = self.side.winfo_width()
        if sw < 200:                                     # 아직 화면에 배치되기 전
            sw = 420
        # 첫 줄: 시간 · 제목 / 오른쪽 표시
        r1 = tk.Frame(body, bg=ROWBG)
        r1.pack(fill="x")
        widgets.append(r1)
        tags = [t for t, on in (("잠김", ev.get("locked")), ("겹침", ev.get("overlap")), ("메모", ev.get("memo"))) if on]
        for t in reversed(tags):
            lt = tk.Label(r1, text=t, font=self.F(8, True), bg=ROWBG, fg=TAGC[t])
            lt.pack(side="right", padx=(6, 0))
            widgets.append(lt)
        t1 = tk.Label(r1, text=f"{int(ev['hour']):02d}:{int(ev['minute']):02d}", font=self.F(10, True), bg=ROWBG, fg=TIME_FG)
        t1.pack(side="left")
        room = sw - (50 if show_date else 0) - 40 - 50 - len(tags) * 34
        t2 = tk.Label(r1, text=shorten(ev["title"], max(4, room // 13)), font=self.F(10, True), bg=ROWBG, fg=KINDC[k], anchor="w")
        t2.pack(side="left", padx=(8, 0), fill="x", expand=True)
        widgets += [t1, t2]
        # 둘째 줄: 난이도(색 글자) · 공대 수락 / 남은 시간
        r2 = tk.Frame(body, bg=ROWBG)
        r2.pack(fill="x", pady=(2, 0))
        widgets.append(r2)
        rel, relc = rel_time(ev)
        lr = tk.Label(r2, text=rel, font=self.F(9), bg=ROWBG, fg=relc if relc != FG else "#9e9eb3")
        lr.pack(side="right")
        widgets.append(lr)
        if name:
            ln = tk.Label(r2, text=name, font=self.F(9, True), bg=ROWBG, fg=col)
            ln.pack(side="left", padx=(0, 10))
            widgets.append(ln)
        roster = ev.get("roster")
        if roster is not None:
            cnt = sum(1 for p in roster if kind_of(p.get("s")) == "accept")
            tgt = ev.get("target")
            l1 = tk.Label(r2, text="공대 수락", font=self.F(9), bg=ROWBG, fg=SOFT)
            l1.pack(side="left")
            l2 = tk.Label(r2, text=f"{cnt}/{tgt}" if tgt else f"{cnt}명", font=self.F(9, True), bg=ROWBG,
                          fg=(KINDC["accept"] if cnt >= tgt else KINDC["tentative"]) if tgt else FG)
            l2.pack(side="left", padx=(4, 0))
            widgets += [l1, l2]
        # 셋째 줄: 내 캐릭터(상태) — 수락한 캐릭터 먼저
        mine = sorted(enumerate(self.mine(ev)), key=lambda ic: (CHAR_ORDER[kind_of(ic[1].get("status"))], ic[0]))
        if mine:
            g = tk.Frame(body, bg=ROWBG)
            g.pack(fill="x", pady=(3, 0))
            g.columnconfigure(0, weight=1, uniform="m")
            g.columnconfigure(1, weight=1, uniform="m")
            widgets.append(g)
            for j, (_, c) in enumerate(mine):
                kk = kind_of(c.get("status"))
                cf = tk.Frame(g, bg=ROWBG)
                cf.grid(row=j // 2, column=j % 2, sticky="w")
                n = tk.Label(cf, text=c.get("name") or "?", font=self.F(9), bg=ROWBG, padx=0, bd=0,
                             fg=PENDING_NAME if kk == "pending" else CLASS_COLOR.get(c.get("class"), FG))
                n.pack(side="left")
                s_ = tk.Label(cf, text=f"({status_name(c.get('status'))})", font=self.F(9), bg=ROWBG, padx=0, bd=0,
                              fg=PENDING_NAME if kk == "pending" else KINDC[kk])
                s_.pack(side="left")
                widgets += [cf, n, s_]

        def enter(_e):
            for w in widgets:
                if w is not stripe and w["bg"] == ROWBG:
                    w.config(bg=ROWHOVER)

        def leave(_e):
            x, y = card.winfo_pointerxy()
            inside = card.winfo_rootx() <= x < card.winfo_rootx() + card.winfo_width() and \
                card.winfo_rooty() <= y < card.winfo_rooty() + card.winfo_height()
            if inside:
                return
            for w in widgets:
                if w is not stripe and w["bg"] == ROWHOVER:
                    w.config(bg=ROWBG)
        card.bind("<Enter>", enter)
        card.bind("<Leave>", leave)
        for w in widgets:
            w.bind("<Button-1>", lambda e, key=ev["key"]: self.open_event(key))

    # ------------------------------------------------------------------ 세부
    def _detail(self, box, ev):
        name, col = DIFF.get(ev.get("diff"), (None, UNKNOWN))
        back = tk.Label(box, text="‹  목록으로", font=self.F(10), bg=PANEL, fg=ACC, cursor="hand2")
        back.pack(anchor="w")
        back.bind("<Button-1>", lambda e: (setattr(self, "detail_key", None), self.render_side()))
        tk.Frame(box, bg=col, height=3).pack(fill="x", pady=(8, 10), padx=(0, 6))
        self.L(box, ev["title"], 16, KINDC[self.my_kind(ev)], True, wraplength=380).pack(fill="x")
        r = tk.Frame(box, bg=PANEL)
        r.pack(fill="x", pady=(6, 0))
        if name:
            tk.Label(r, text=name, font=self.F(9, True), bg=col, fg="#fff", padx=8, pady=1).pack(side="left", padx=(0, 8))
        dt = ev_dt(ev)
        rel, relc = rel_time(ev)
        self.L(r, f"{dt.month}월 {dt.day}일 ({WD[wd_of(dt)]}) {dt:%H:%M}", 10, FG).pack(side="left")
        self.L(r, "  ·  " + rel, 10, relc).pack(side="left")
        for text, fg, on in (("잠김", GOLD, ev.get("locked")), ("겹침", KINDC["tentative"], ev.get("overlap"))):
            if on:
                tk.Label(r, text=text, font=self.F(8, True), bg=PANEL, fg=fg, padx=5,
                         highlightthickness=1, highlightbackground=fg).pack(side="left", padx=(8, 0))
        info = tk.Frame(box, bg=PANEL)
        info.pack(fill="x", pady=(8, 0))
        rows = []
        if ev.get("label"):
            rows.append(("장소", f"{ETYPE.get(ev.get('etype'), '')} · {ev['label']}"))
        if ev.get("creator"):
            rows.append(("만든 캐릭터", ev["creator"]))
        for i, (k, v) in enumerate(rows):
            self.L(info, k, 9, MUTED).grid(row=i, column=0, sticky="w", padx=(0, 12), pady=1)
            self.L(info, v, 10, FG).grid(row=i, column=1, sticky="w", pady=1)

        # 내 캐릭터
        mine = sorted(enumerate(ev["mine"]), key=lambda ic: (CHAR_ORDER[kind_of(ic[1].get("status"))], ic[0]))
        self._section(box, "내 캐릭터", f"{len(mine)}명")
        g = tk.Frame(box, bg=PANEL)
        g.pack(fill="x")
        g.columnconfigure(0, weight=1, uniform="m")
        g.columnconfigure(1, weight=1, uniform="m")
        for j, (_, c) in enumerate(mine):
            kk = kind_of(c.get("status"))
            cf = tk.Frame(g, bg=CARD, padx=8, pady=4)
            cf.grid(row=j // 2, column=j % 2, sticky="ew", padx=(0, 6), pady=2)
            tk.Label(cf, text=c.get("name") or "?", font=self.F(10, True), bg=CARD,
                     fg=PENDING_NAME if kk == "pending" else CLASS_COLOR.get(c.get("class"), FG)).pack(side="left")
            tk.Label(cf, text=status_name(c.get("status")), font=self.F(9), bg=CARD, fg=KINDC[kk]).pack(side="right")

        for title, text in (("초청 메모", ev.get("desc")), ("내 개인 메모", ev.get("memo"))):
            if text:
                self._section(box, title)
                tk.Label(box, text=text, font=self.F(10), bg=CARD, fg=FG, anchor="w", justify="left",
                         wraplength=360, padx=10, pady=8).pack(fill="x", padx=(0, 6))

        roster = ev.get("roster")
        if roster is None:
            self._section(box, "공대")
            self.L(box, "참가자 정보가 아직 저장되지 않았어요.\n게임에서 이 일정을 한 번 열어 보면 저장돼요.", 10, MUTED).pack(fill="x")
            return
        cnt = {k: 0 for k in KINDC}
        for p in roster:
            cnt[kind_of(p.get("s"))] += 1
        self._section(box, "공대", f"{len(roster)}명 초대")
        # 숫자 상자 4개 (누르면 그 상태만)
        stats = tk.Frame(box, bg=PANEL)
        stats.pack(fill="x", padx=(0, 6))
        for i, k in enumerate(("accept", "tentative", "pending", "decline")):
            stats.columnconfigure(i, weight=1, uniform="s")
            on = self.roster_filter == k
            sb = tk.Frame(stats, bg="#26305a" if on else CARD, highlightthickness=1,
                          highlightbackground=KINDC[k] if on else BORDER, cursor="hand2")
            sb.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 4, 0))
            v = tk.Label(sb, text=str(cnt[k]), font=self.F(15, True), bg=sb["bg"], fg=KINDC[k])
            v.pack(pady=(4, 0))
            kl = tk.Label(sb, text=KINDN[k], font=self.F(8), bg=sb["bg"], fg=MUTED)
            kl.pack(pady=(0, 5))
            for w in (sb, v, kl):
                w.bind("<Button-1>", lambda e, kk=k: self._set_filter(kk))
        # 비율 막대
        cv = tk.Canvas(box, height=6, bg=CARD3, highlightthickness=0)
        cv.pack(fill="x", pady=(8, 4), padx=(0, 6))
        total = max(1, len(roster))

        def draw_bar(_e=None):
            cv.delete("all")
            w, x = cv.winfo_width(), 0
            for k in ("accept", "tentative", "pending", "decline"):
                ww = w * cnt[k] / total
                if ww > 0:
                    cv.create_rectangle(x, 0, x + ww, 6, fill=KINDC[k], width=0)
                x += ww
        cv.bind("<Configure>", draw_bar)

        line = tk.Frame(box, bg=PANEL)
        line.pack(fill="x", pady=(4, 0))
        if ev.get("target"):
            short = ev["target"] - cnt["accept"]
            txt = "인원 충족" if short == 0 else (f"{short}명 부족" if short > 0 else f"{-short}명 초과")
            fg = KINDC["accept"] if short == 0 else KINDC["decline"] if short > 0 else KINDC["tentative"]
            self.L(line, f"목표 {ev['target']}명  ", 10, FG, True).pack(side="left")
            tk.Label(line, text=txt, font=self.F(9, True), bg=PANEL, fg=fg).pack(side="left")
        scored = [p["score"] for p in roster if kind_of(p.get("s")) == "accept" and p.get("score") is not None]
        if ev.get("diff"):
            avg = sum(scored) / len(scored) if scored else None
            self.L(line, f"{len(scored)}/{cnt['accept']}명", 9, MUTED).pack(side="right")
            tk.Label(line, text=f"{avg:.1f}" if avg is not None else "-", font=self.F(11, True), bg=PANEL,
                     fg=parse_color(avg) if avg is not None else DIM).pack(side="right", padx=(0, 6))
            self.L(line, f"{name} 평균 로그 ", 9, MUTED).pack(side="right")
        if ev.get("logBasis"):
            self.L(box, f"로그 기준: {ev['logBasis']} {name or ''}" + ("  (수동 지정)" if ev.get("logManual") else ""), 9, DIM).pack(fill="x", pady=(2, 0))
        if ev.get("diffWarn"):
            self.L(box, "! " + ev["diffWarn"], 9, KINDC["tentative"], wraplength=360).pack(fill="x", pady=(2, 0))

        # 역할별 명단
        order = sorted(roster, key=lambda p: (PRIORITY.get(p.get("s"), 9), -(p.get("score") or 0), str(p.get("n"))))
        if self.roster_filter != "all":
            order = [p for p in order if kind_of(p.get("s")) == self.roster_filter]
            fr = tk.Label(box, text=f"{KINDN[self.roster_filter]}만 보는 중 · 전체 보기", font=self.F(9), bg=PANEL, fg=ACC, cursor="hand2")
            fr.pack(anchor="w", pady=(8, 0))
            fr.bind("<Button-1>", lambda e: self._set_filter("all"))
        for code, (label, rc) in list(ROLE.items()) + [("?", ("역할 모름", MUTED))]:
            ps = [p for p in order if (p.get("role") if p.get("role") in ROLE else "?") == code]
            if not ps:
                continue
            acc = [p for p in ps if kind_of(p.get("s")) == "accept"]
            sc = [p["score"] for p in acc if p.get("score") is not None]
            grp = tk.Frame(box, bg=BORDER)
            grp.pack(fill="x", pady=(10, 0), padx=(0, 6))
            gi = tk.Frame(grp, bg=CARD)
            gi.pack(fill="x", padx=1, pady=1)
            gh = tk.Frame(gi, bg=CARD3)
            gh.pack(fill="x")
            tk.Label(gh, text=label, font=self.F(10, True), bg=CARD3, fg=rc, padx=10, pady=4).pack(side="left")
            tk.Label(gh, text=f"{len(acc)}명 수락" + (f" / {len(ps)}명" if len(ps) > len(acc) else ""),
                     font=self.F(9), bg=CARD3, fg=MUTED).pack(side="left")
            if sc:
                a = sum(sc) / len(sc)
                tk.Label(gh, text=f"{a:.1f}", font=self.F(10, True), bg=CARD3, fg=parse_color(a), padx=10).pack(side="right")
                tk.Label(gh, text="평균", font=self.F(8), bg=CARD3, fg=MUTED).pack(side="right")
            tbl = tk.Frame(gi, bg=CARD)
            tbl.pack(fill="x", padx=10, pady=(2, 6))
            tbl.columnconfigure(0, weight=1)
            for i, p in enumerate(ps):
                n = (p.get("n") or "?").split("-")[0]
                kk = kind_of(p.get("s"))
                nm = n + (" ★" if p.get("m") in ("MODERATOR", "CREATOR") else "")
                tk.Label(tbl, text=nm, font=self.F(10), bg=CARD, fg=CLASS_COLOR.get(p.get("c"), FG), anchor="w").grid(row=i, column=0, sticky="w", pady=1)
                s = p.get("score")
                tk.Label(tbl, text=(f"{s:.1f}" + ("*" if p.get("scoreFrom") else "")) if s is not None else "-",
                         font=self.F(10, True), bg=CARD, fg=parse_color(s) if s is not None else DIM, width=6, anchor="e").grid(row=i, column=1, sticky="e")
                tk.Label(tbl, text=status_name(p.get("s")), font=self.F(9), bg=CARD, fg=KINDC[kk], width=6, anchor="e").grid(row=i, column=2, sticky="e")
        # 직업
        cc = {}
        for p in roster:
            if kind_of(p.get("s")) == "accept" and p.get("c"):
                cc[p["c"]] = cc.get(p["c"], 0) + 1
        miss = [c for c in CLASS_KO if c not in cc] if ev.get("diff") else []
        if ev.get("diff"):
            self._section(box, "빠진 직업" if miss else "직업", f"{len(miss)}개" if miss else "모두 1명 이상")
            if miss:
                gw = tk.Frame(box, bg=PANEL)
                gw.pack(fill="x")
                for j, c in enumerate(miss):
                    tk.Label(gw, text=CLASS_KO[c], font=self.F(9, True), bg=CARD, fg=CLASS_COLOR[c], padx=8, pady=2
                             ).grid(row=j // 4, column=j % 4, sticky="ew", padx=(0, 4), pady=2)
                for col_ in range(4):
                    gw.columnconfigure(col_, weight=1, uniform="cls")
        if ev.get("rosterSavedAt"):
            self.L(box, f"참가자 정보: {time.strftime('%m/%d %H:%M', time.localtime(ev['rosterSavedAt']))} 저장", 8, DIM).pack(fill="x", pady=(12, 4))
        # 복사 버튼 (아래 고정)
        inner = tk.Frame(self.actions, bg=PANEL)
        inner.pack(fill="x", padx=12, pady=(4, 12))
        for i, (text, kinds) in enumerate((("응답 안 한 사람 복사", ("pending",)), ("수락 명단 복사", ("accept",)))):
            inner.columnconfigure(i, weight=1, uniform="b")
            tk.Button(inner, text=text, command=lambda k=kinds: self.copy(ev, k), font=self.F(10, True), bg="#26305a", fg=FG,
                      activebackground="#2f3966", activeforeground=FG, relief="flat", bd=0, pady=7, cursor="hand2"
                      ).grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 6, 0))

    def _set_filter(self, k):
        self.roster_filter = "all" if self.roster_filter == k else k
        y = self.scroll.canvas.yview()[0]
        self.render_side()
        self.win.root.after(10, lambda: self.scroll.canvas.yview_moveto(y))

    def copy(self, ev, kinds):
        dt = ev_dt(ev)
        when = f"{dt.month}/{dt.day}({WD[wd_of(dt)]}) {dt:%H:%M}"
        names = [(p.get("n") or "").split("-")[0] for p in ev.get("roster") or [] if kind_of(p.get("s")) in kinds]
        if "pending" in kinds:
            if not names:
                self.win.toast("응답 안 한 사람이 없어요.")
                return
            text = f"[{when} {ev['title']}] 아직 응답 안 하신 분: {', '.join(names)}\n게임 달력에서 수락/거절 부탁드려요!"
        else:
            text = f"[{when} {ev['title']}] 수락 {len(names)}명" + (f"/{ev['target']}" if ev.get("target") else "") + f": {', '.join(names)}"
        self.win.root.clipboard_clear()
        self.win.root.clipboard_append(text)
        self.win.toast("복사했어요. 디스코드나 채팅에 붙여 넣으세요.")
