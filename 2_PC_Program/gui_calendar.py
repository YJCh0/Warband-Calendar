"""The PC program's 'Calendar' page — the add-on's saved events, outside the game

Uses the same data as the mobile page (calendar_server.build_calendar).
Left: month grid (time · title per cell, stripe = difficulty, text color = my response)
Right: selected day / upcoming cards → click for details (my characters, raid size, roster by role, missing classes)
"""
import calendar as pycal
import json
import time
import tkinter as tk
from datetime import date, datetime, timedelta, timezone
import i18n
import season
from i18n import T, month_title

BG, PANEL, CARD, BORDER = "#0b0d14", "#11141f", "#1a2036", "#2a3150"
CARD2, CARD3, HOVER = "#151a2c", "#1f2540", "#232b4a"
ROWBG, ROWHOVER = "#1a1a26", "#24243a"   # same background as the in-game panel cards
FG, MUTED, DIM, ACC = "#e8ecf7", "#8a93ad", "#5d6582", "#7c8cff"
GOLD = "#ffd100"
# colors match the add-on (WarbandCalendar.lua)
DIFF = {"mythic": (T("Mythic"), "#ff8000"), "heroic": (T("Heroic"), "#a336ed"), "normal": (T("Normal"), "#0070de")}
UNKNOWN = "#595a6b"
KINDC = {"accept": "#4ee88a", "tentative": "#ffab40", "decline": "#ff5f5f", "pending": "#cfd3dc"}
PENDING_NAME = "#8f93a3"     # names of my characters that haven't replied
TIME_FG, SOFT = "#d0d0d8", "#b0b0b8"
TAGC = {T("Locked"): "#ffd100", T("Overlap"): "#ff9f1a", T("Note"): "#66ccff", T("Check difficulty"): "#ff9f1a"}
KINDN = {"accept": T("Accepted"), "tentative": T("Tentative"), "pending": T("No reply"), "decline": T("Declined")}
STATUS = [T("Invited"), T("Accepted"), T("Declined"), T("Confirmed"), T("Out"), T("Standby"), T("Signed up"), T("Not signed up"), T("Tentative")]
PRIORITY = {1: 1, 3: 1, 6: 1, 8: 2, 5: 3, 0: 4, 7: 4, 2: 5, 4: 5}
RANK = {"decline": 0, "pending": 1, "tentative": 2, "accept": 3}
CHAR_ORDER = {"accept": 0, "tentative": 1, "pending": 2, "decline": 3}
ROLE = {"T": (T("Tank"), "#4da6ff"), "H": (T("Healer"), "#4dff6e"), "D": (T("DPS"), "#ff5555")}
CLASS_COLOR = {"WARRIOR": "#C79C6E", "PALADIN": "#F58CBA", "HUNTER": "#ABD473", "ROGUE": "#FFF569", "PRIEST": "#FFFFFF",
               "DEATHKNIGHT": "#C41F3B", "SHAMAN": "#0070DE", "MAGE": "#40C7EB", "WARLOCK": "#8788EE", "MONK": "#00FF96",
               "DRUID": "#FF7D0A", "DEMONHUNTER": "#A330C9", "EVOKER": "#33937F"}
CLASS_KO = {"WARRIOR": T("Warrior"), "PALADIN": T("Paladin"), "HUNTER": T("Hunter"), "ROGUE": T("Rogue"), "PRIEST": T("Priest"),
            "DEATHKNIGHT": T("Death Knight"), "SHAMAN": T("Shaman"), "MAGE": T("Mage"), "WARLOCK": T("Warlock"), "MONK": T("Monk"),
            "DRUID": T("Druid"), "DEMONHUNTER": T("Demon Hunter"), "EVOKER": T("Evoker")}
# short class marks for the icon row (the in-game window uses the real class icons)
CLASS_ABBR = {"en": {"WARRIOR": "War", "PALADIN": "Pal", "HUNTER": "Hun", "ROGUE": "Rog", "PRIEST": "Pri", "DEATHKNIGHT": "DK",
                     "SHAMAN": "Sha", "MAGE": "Mag", "WARLOCK": "Wlk", "MONK": "Mnk", "DRUID": "Dru", "DEMONHUNTER": "DH", "EVOKER": "Evo"},
              "ko": {"WARRIOR": "전", "PALADIN": "성", "HUNTER": "냥", "ROGUE": "도", "PRIEST": "사", "DEATHKNIGHT": "죽",
                     "SHAMAN": "술", "MAGE": "법", "WARLOCK": "흑", "MONK": "수", "DRUID": "드", "DEMONHUNTER": "악", "EVOKER": "기"}}
MISS_BG, MISS_FG = "#2b2e38", "#6a6e7a"
ETYPE = {0: T("Raid"), 1: T("Dungeon"), 2: "PvP", 3: T("Meeting"), 4: T("Other")}
WD = T("Sun Mon Tue Wed Thu Fri Sat").split()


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
    """the time shown for an event (realm time, or this PC's time when that setting is on: see CalendarPage.events)"""
    y, m, d = (int(x) for x in ev["date"].split("-"))
    return datetime(y, m, d, int(ev["hour"]), int(ev["minute"]))


def ev_abs(ev):
    """the real moment of an event on this PC's clock (for "in 3h", past/upcoming). Event times are REALM time."""
    return ev.get("_abs") or ev_dt(ev)


def realm_to_local(naive, utc_off):
    """realm wall time + the realm's UTC offset (seconds) → this PC's wall time (naive). None offset = same clock."""
    if utc_off is None:
        return naive
    return naive.replace(tzinfo=timezone(timedelta(seconds=utc_off))).astimezone().replace(tzinfo=None)


def local_utc_offset():
    return round(datetime.now().astimezone().utcoffset().total_seconds() / 900) * 900


def wd_of(dt):
    return (dt.weekday() + 1) % 7          # Sunday = 0


def rel_time(ev):
    mins = round((ev_abs(ev) - datetime.now()).total_seconds() / 60)
    if -240 < mins <= 0:
        return T("In progress"), KINDC["accept"]
    if mins <= 0:
        return T("Past"), DIM
    if mins < 60:
        return T("in {0} min", mins), KINDC["tentative"]
    if mins < 1440:
        return T("in {0}h", mins // 60), FG
    return T("in {0}d", mins // 1440), MUTED


def status_name(s):
    s = s or 0
    return STATUS[s] if 0 <= s < len(STATUS) else "?"


def shorten(text, n):
    text = text or ""
    return text if len(text) <= n else text[:max(1, n - 1)] + "…"


def blend(hex_color, bg=CARD3, a=0.28):
    """difficulty color blended into the dark background (event pill background)"""
    def rgb(h):
        h = h.lstrip("#")
        return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    c, b = rgb(hex_color), rgb(bg)
    return "#%02x%02x%02x" % tuple(int(b[i] + (c[i] - b[i]) * a) for i in range(3))


class Scroll(tk.Frame):
    """Vertical scroll area. Scrolls with the wheel while the mouse is over it (cards included)"""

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
            return                                   # no scrolling when everything fits
        if step is None:
            step = -1 if e.delta > 0 else 1
            step *= max(1, abs(int(e.delta)) // 120) * 2
        self.canvas.yview_scroll(step, "units")

    def clear(self):
        for w in self.inner.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)


class CalendarPage:
    """The 'Calendar' page inside MainWindow"""

    def __init__(self, win, page):
        self.win, self.page = win, page
        self.data, self.payload, self.error = None, None, None
        t = date.today()
        self.year, self.month, self.sel = t.year, t.month, t.isoformat()
        self.char, self.need_only, self.detail_key = "", False, None
        self.roster_filter = "all"
        self._char_keys = {T("All characters"): ""}
        self._resize_job, self._last_w = None, 0
        self._build()

    def F(self, size=10, bold=False):
        return self.win.font(size, bold)

    def L(self, parent, text="", size=10, fg=FG, bold=False, bg=None, **kw):
        return tk.Label(parent, text=text, font=self.F(size, bold), fg=fg, bg=bg or parent["bg"], anchor="w", justify="left", **kw)

    # ------------------------------------------------------------------ skeleton
    def _build(self):
        page = self.page
        top = tk.Frame(page, bg=BG)
        top.pack(fill="x")
        self.L(top, T("Calendar"), 20, FG, True).pack(side="left")
        self.chips = tk.Frame(top, bg=BG)
        self.chips.pack(side="left", padx=(14, 0), pady=(6, 0))

        bar = tk.Frame(page, bg=BG)
        bar.pack(fill="x", pady=(12, 10))
        self._btn(bar, "‹", lambda: self.shift(-1), w=3).pack(side="left")
        self.title = self.L(bar, "", 15, FG, True)
        self.title.pack(side="left", padx=12)
        self._btn(bar, "›", lambda: self.shift(1), w=3).pack(side="left")
        self._btn(bar, T("Today"), self.go_today, w=5).pack(side="left", padx=(10, 0))
        # current raid: week number and day count since it opened (Settings → Calendar display)
        self.week_lbl = tk.Label(bar, text="", font=self.F(10, True), bg=BG, fg="#ff9a40", anchor="w")
        self.week_lbl.pack(side="left", padx=(16, 0))
        self.need_btn = self._btn(bar, T("Unanswered"), self.toggle_need, w=11)
        self.need_btn.pack(side="right")
        self.char_var = tk.StringVar(value=T("All characters"))
        self.char_menu = tk.OptionMenu(bar, self.char_var, T("All characters"))
        self.char_menu.config(font=self.F(10), bg=CARD, fg=FG, activebackground=HOVER, activeforeground=FG, relief="flat",
                              bd=0, highlightthickness=1, highlightbackground=BORDER, width=14, indicatoron=False, cursor="hand2")
        self.char_menu["menu"].config(font=self.F(10), bg=CARD, fg=FG, activebackground="#2b3358", bd=0)
        self.char_menu.pack(side="right", padx=(0, 8))
        self.L(bar, T("Character"), 9, MUTED).pack(side="right", padx=(0, 6))

        body = tk.Frame(page, bg=BG)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=3, uniform="c")
        body.columnconfigure(1, weight=2, uniform="c")
        body.rowconfigure(0, weight=1)

        # left: month grid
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
        self.L(leg, T("│  text color = my response  "), 9, DIM).pack(side="left")
        for k in ("accept", "tentative", "decline"):
            self.L(leg, KINDN[k] + "  ", 9, KINDC[k]).pack(side="left")
        tk.Label(leg, text="│  ●", font=self.F(9), bg=BG, fg=KINDC["tentative"]).pack(side="left")
        self.L(leg, T(" needs reply"), 9, MUTED).pack(side="left")

        # right: card list / details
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

    # ------------------------------------------------------------------ data
    def load(self):
        """Read the same data as the mobile page (redraw only when it changed)"""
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
        self._char_keys = {T("All characters"): ""}
        menu.add_command(label=T("All characters"), command=lambda: self.pick_char(T("All characters")))
        for c in chars:
            label = c.get("name") or c.get("key")
            if label in self._char_keys:
                label = c.get("key")
            self._char_keys[label] = c.get("key")
            menu.add_command(label=label, command=lambda l=label: self.pick_char(l))
        if self.char and self.char not in self._char_keys.values():
            self.char = ""
            self.char_var.set(T("All characters"))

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
        return any(kind_of(c.get("status")) == "pending" for c in self.mine(ev)) and ev_abs(ev) > datetime.now()

    # ------------------------------------------------------------------ the game calendar's own entries
    def disp(self, k):
        """display setting: this PC's own choice (Settings → Calendar display), else the add-on's setting"""
        own = self.win.app.cfg.data.get("display") or {}
        if k in own:
            return bool(own[k])
        return bool(((self.data or {}).get("display") or {}).get(k, k == "week"))

    def week_text(self):
        parts = []
        for r in (self.data or {}).get("season") or []:
            try:
                start = date.fromisoformat(r["start"])
            except (KeyError, ValueError):
                continue
            days = (date.today() - start).days
            parts.append(T("{0}  Week {1} · day {2}", r["name"], days // 7 + 1, days + 1) if days >= 0
                         else T("{0}  opens in {1} days", r["name"], -days))
        return "   ".join(parts)

    def day_items(self):
        items = (self.data or {}).get("dayItems") or {}
        return {dk: [it for it in lst if self.disp(it.get("group") or season.GROUP_OF.get(it["kind"], "fest"))] for dk, lst in items.items()}

    def _tip(self, widget, lines):
        """small hover tooltip: [(text, color)]. lines=None: read widget._tipdata at hover time (reused widgets)"""
        def show(e):
            hide()
            data = lines if lines is not None else getattr(widget, "_tipdata", None)
            if not data:
                return
            tw = tk.Toplevel(widget)
            tw.wm_overrideredirect(True)
            tw.configure(bg=BORDER)
            inner = tk.Frame(tw, bg=CARD)
            inner.pack(padx=1, pady=1)
            for text, col in data:
                tk.Label(inner, text=text, font=self.F(9), bg=CARD, fg=col, anchor="w", justify="left", padx=8).pack(fill="x")
            tw.wm_geometry(f"+{e.x_root + 12}+{e.y_root + 12}")
            widget._tipw = tw

        def hide(_e=None):
            tw = getattr(widget, "_tipw", None)
            if tw:
                tw.destroy()
                widget._tipw = None
        widget.bind("<Enter>", show, add="+")
        widget.bind("<Leave>", hide, add="+")

    def realm_utc(self):
        """the realm's UTC offset in seconds (saved by the add-on); None = unknown (treated as this PC's zone)"""
        v = (self.data or {}).get("realmUtc")
        return int(v) if isinstance(v, (int, float)) else None

    def tz_differs(self):
        u = self.realm_utc()
        return u is not None and u != local_utc_offset()

    def timed_events(self):
        """every event as a copy in the chosen zone (no filters)"""
        out = []
        utc, mine = self.realm_utc(), self.tz_differs() and self.disp("localTime")
        for ev in (self.data or {}).get("events", []):
            ev = dict(ev)
            realm = ev_dt(ev)
            ev["_realm"], ev["_abs"] = realm, realm_to_local(realm, utc)
            if mine:
                lt = ev["_abs"]
                ev["date"], ev["hour"], ev["minute"] = lt.date().isoformat(), lt.hour, lt.minute
            out.append(ev)
        return out

    def events(self):
        """events with times in the chosen zone: realm time (default, like the game) or this PC's time.
        Each copy keeps the realm time in "_realm" and the real moment in "_abs"."""
        out = []
        for ev in self.timed_events():
            if self.char and not any(c.get("char") == self.char for c in ev["mine"]):
                continue
            if self.need_only and not self.needs(ev):
                continue
            out.append(ev)
        return sorted(out, key=ev_abs)

    # ------------------------------------------------------------------ interaction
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
        """clicking a day opens its top (earliest) event; "Back to list" shows the whole day"""
        top = next((e for e in self.events() if e["date"] == dk), None)
        self.sel, self.detail_key, self.roster_filter = dk, (top["key"] if top else None), "all"
        self.render()

    def open_event(self, key):
        self.detail_key, self.roster_filter = key, "all"
        self.render_side()

    def _click_ev(self, dk, key):
        self.sel, self.detail_key, self.roster_filter = dk, key, "all"
        self.render()

    # ------------------------------------------------------------------ top bar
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
            chip(self.error or T("Loading…"), KINDC["tentative"] if self.error else MUTED)
        else:
            upd = max([c.get("updated") or 0 for c in d.get("chars", [])] + [0])
            chip(T("Game data as of {0}", time.strftime("%m/%d %H:%M", time.localtime(upd)) if upd else T("unknown")))
            chip(T("{0} characters", len(d.get('chars', []))))
            need = sum(1 for ev in self.timed_events() if self.needs(ev))
            if need:
                chip(T("{0} need a reply", need), "#1a1206", KINDC["tentative"], self.toggle_need)
        self.title.config(text=month_title(self.year, self.month))
        self.week_lbl.config(text=self.week_text() if (d and self.disp("week")) else "")
        self.need_btn.config(bg="#3a2a0e" if self.need_only else CARD, fg=KINDC["tentative"] if self.need_only else FG,
                             highlightbackground=KINDC["tentative"] if self.need_only else BORDER)
        self.char_menu.config(highlightbackground=ACC if self.char else BORDER, fg=GOLD if self.char else FG)

    # ------------------------------------------------------------------ month grid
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
        nchar = max(2, (cw - 50) // 9)                  # title length that fits the cell width
        mdays = [f"{self.year:04d}-{self.month:02d}-{dd:02d}" for dd in range(1, ndays + 1)]
        lanes = season.layout_lanes(self.day_items(), mdays)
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
            lay = lanes.get(dk) or {"lanes": {}, "max": 0, "items": []}
            room = self._draw_lanes(cell, lay, dk, bg, nchar)
            # two-line events while they fit; on busy days one line each; the rest go to "+N"
            cell_h = fr.winfo_height() if fr.winfo_height() > 40 else (self.grid.winfo_height() or 600) // max(weeks, 1)
            ch = max(30, cell_h) - 30 - room                   # minus the date row and padding
            fit = max(0, min(2, ch // 36))                      # a two-line pill is ~34 px
            compact = len(day_evs) > fit
            if compact:                                        # one-line pills are ~17 px; keep a line for "+N"
                fit = len(day_evs) if len(day_evs) * 17 <= ch else max(0, min(4, (ch - 14) // 17))
            show = day_evs[:fit]
            # hover a day: the game's entries and every event (time, title, who accepted)
            tip = [(f"{int(dk[5:7])}/{int(dk[8:])}", GOLD)]
            for it in lay["items"]:
                tip.append((it["label"], it["color"]))
                tip += [("   " + l, FG) for l in it.get("tip") or []]
            for ev in day_evs:
                tip.append((f"{int(ev['hour']):02d}:{int(ev['minute']):02d} {ev['title']}", KINDC[self.my_kind(ev)]))
                acc = [c.get("name") or "?" for c in self.mine(ev) if kind_of(c.get("status")) == "accept"]
                if acc:
                    tip.append(("   " + ", ".join(acc), FG))
            for w in (fr, cell["num"], cell["box"], cell["nrow"]):
                w._tipdata = tip if len(tip) > 1 else None     # these widgets are reused: bind once, read the data on hover
                if not getattr(w, "_tipbound", False):
                    self._tip(w, None)
                    w._tipbound = True
            for ev in show:
                name, col = DIFF.get(ev.get("diff"), (None, UNKNOWN))
                k = self.my_kind(ev)
                pill = tk.Frame(cell["box"], bg=blend(col, CARD2, 0.22) if not past else CARD3)
                pill.pack(fill="x", pady=1)
                tk.Frame(pill, bg=col if not past else DIM, width=3).pack(side="left", fill="y")
                txt = tk.Frame(pill, bg=pill["bg"])
                txt.pack(side="left", fill="x", expand=True)
                # two lines like the in-game cell: time·title (my response color) / my accepted character (class color, gray 'Not accepted' otherwise)
                lab = tk.Label(txt, text=f"{int(ev['hour']):02d}:{int(ev['minute']):02d} {shorten(ev['title'], nchar)}",
                               anchor="w", font=self.F(8, True), bg=pill["bg"], fg=DIM if past else KINDC[k], padx=4, pady=0)
                lab.pack(fill="x")
                for w in (pill, txt, lab):
                    w.bind("<Button-1>", lambda e, key=ev["key"], d_=dk: self._click_ev(d_, key))
                    self._tip(w, tip)
                if compact:
                    continue                                  # one line on busy days
                acc = [c for c in self.mine(ev) if kind_of(c.get("status")) == "accept"]
                if acc:
                    who = shorten(acc[0].get("name") or "?", max(3, nchar + 2)) + (f" +{len(acc) - 1}" if len(acc) > 1 else "")
                    wfg = DIM if past else CLASS_COLOR.get(acc[0].get("class"), FG)
                else:
                    who, wfg = T("Not accepted"), PENDING_NAME if not past else DIM
                lab2 = tk.Label(txt, text=who, anchor="w", font=self.F(8), bg=pill["bg"], fg=wfg, padx=4, pady=0)
                lab2.pack(fill="x")
                for w in (pill, txt, lab, lab2):
                    w.bind("<Button-1>", lambda e, key=ev["key"], d_=dk: self._click_ev(d_, key))
            if len(day_evs) > len(show):
                more = tk.Label(cell["box"], text=T("+{0} more", len(day_evs) - len(show)), font=self.F(8), bg=bg, fg=MUTED, anchor="w")
                more.pack(fill="x", padx=2)
                more.bind("<Button-1>", lambda e, d_=dk: self.pick_day(d_))
            for w in (fr, cell["num"], cell["box"], cell["nrow"], cell["dot"]):
                w.bind("<Button-1>", lambda e, d_=dk: self.pick_day(d_))

    def _draw_lanes(self, cell, lay, dk, bg, nchar):
        """ribbons for festivals, brawls, lockouts...: one lane per entry, kept for as long as it runs.
        Lane 1 carries the name; lanes 2+ are thin color lines (all of them with "Simple ribbons"). Returns the height used."""
        if not lay["max"]:
            return 0
        tip = [(f"{int(dk[5:7])}/{int(dk[8:])}", GOLD)]
        for it in lay["items"]:
            tip.append((it["label"], it["color"]))
            tip += [("   " + l, FG) for l in it.get("tip") or []]
        day, simple, used = int(dk[8:]), self.disp("ribbonSimple"), 0
        for ln in range(1, lay["max"] + 1):
            it = lay["lanes"].get(ln)
            thin = simple or ln > 1
            row = tk.Frame(cell["box"], bg=bg, height=4 if thin else 15)
            row.pack(fill="x", pady=(0, 1))
            row.pack_propagate(False)
            used += (5 if thin else 16)
            if not it:
                continue                                # empty lane keeps the ribbons below lined up
            col = it["color"]
            if thin:
                band = tk.Frame(row, bg=blend(col, bg, 0.80))
                band.pack(fill="both", expand=True, padx=(0 if not it["first"] else 2, 0 if not it["last"] else 2))
                for w in (row, band):
                    w.bind("<Button-1>", lambda e, d_=dk: self.pick_day(d_))
                    self._tip(w, tip)
                continue
            band = tk.Frame(row, bg=blend(col, bg, 0.30))
            band.pack(fill="both", expand=True, padx=(0 if not it["first"] else 2, 0 if not it["last"] else 2))
            if it["first"]:
                tk.Frame(band, bg=col, width=3).pack(side="left", fill="y")
            named = it["first"] or cell["c"] == 0 or day == 1
            lab = tk.Label(band, text=shorten(it["label"], nchar + 4) if named else "", font=self.F(7, True),
                           bg=band["bg"], fg=blend(col, "#ffffff", 0.55), anchor="w", padx=3, pady=0)
            lab.pack(fill="both", expand=True)
            for w in (row, band, lab):
                w.bind("<Button-1>", lambda e, d_=dk: self.pick_day(d_))
                self._tip(w, tip)
        return used

    # ------------------------------------------------------------------ right side
    def _clear_actions(self):
        for w in self.actions.winfo_children():
            w.destroy()

    def render_side(self):
        self.scroll.clear()
        self._clear_actions()
        box = self.scroll.inner
        if not self.data:
            self.L(box, T("No calendar data yet"), 13, FG, True).pack(fill="x", pady=(4, 6))
            self.L(box, self.error or T("Enable the add-on in game and log in/out once to save your events."), 10, MUTED,
                   wraplength=360).pack(fill="x")
            return
        ev = next((e for e in self.timed_events() if e["key"] == self.detail_key), None) if self.detail_key else None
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
        lab = T("Today") if dk == date.today().isoformat() else ""
        head = tk.Frame(box, bg=PANEL)
        head.pack(fill="x", pady=(0, 8))
        self.L(head, T("{2} {0}/{1}", m, d, WD[wd_of(datetime(y, m, d))]), 15, FG, True).pack(side="left")
        if lab:
            tk.Label(head, text=lab, font=self.F(9, True), bg="#2b3358", fg=GOLD, padx=8, pady=1).pack(side="left", padx=8, pady=(3, 0))
        self._day_entries(box, dk)
        evs = [e for e in self.events() if e["date"] == dk]
        if not evs:
            self.L(box, T("No events on this day"), 10, MUTED).pack(fill="x", pady=(0, 4))
        for ev in evs:
            self._card(box, ev, False)
        now = datetime.now()
        up = [e for e in self.events() if ev_abs(e) > now and e["date"] != dk][:10]
        if up:
            self._section(box, T("Upcoming"), T("{0} events", len(up)))
            for ev in up:
                self._card(box, ev, True)

    def _card(self, parent, ev, show_date):
        """Same layout as the cards in the in-game right panel
        [difficulty stripe] [date/weekday] 21:00  title (my response color)    Locked Overlap Note
                               Mythic   Raid accepted 8/20                 in 2d
                               Monktank(Confirmed) Paltank(Invited) ...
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
        if sw < 200:                                     # not laid out yet
            sw = 420
        # line 1: time · title / marks on the right
        r1 = tk.Frame(body, bg=ROWBG)
        r1.pack(fill="x")
        widgets.append(r1)
        tags = [t for t, on in ((T("Locked"), ev.get("locked")), (T("Overlap"), ev.get("overlap")), (T("Note"), ev.get("memo"))) if on]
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
        # line 2: difficulty (colored) · raid accepted / time left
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
            l1 = tk.Label(r2, text=T("Raid accepted"), font=self.F(9), bg=ROWBG, fg=SOFT)
            l1.pack(side="left")
            l2 = tk.Label(r2, text=f"{cnt}/{tgt}" if tgt else T("{0} players", cnt), font=self.F(9, True), bg=ROWBG,
                          fg=(KINDC["accept"] if cnt >= tgt else KINDC["tentative"]) if tgt else FG)
            l2.pack(side="left", padx=(4, 0))
            widgets += [l1, l2]
        # line 3: my characters (status) — accepted first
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

    # ------------------------------------------------------------------ details
    def _day_entries(self, box, dk, compact=False):
        """the game calendar's own entries on this day (festivals, brawls, lockouts...) — same switches as the ribbons"""
        for it in self.day_items().get(dk, []):
            row = tk.Frame(box, bg=blend(it["color"], PANEL, 0.18))
            row.pack(fill="x", pady=(0, 3), padx=(0, 6))
            tk.Frame(row, bg=it["color"], width=3).pack(side="left", fill="y")
            txt = tk.Frame(row, bg=row["bg"]); txt.pack(side="left", fill="x", expand=True, padx=8, pady=2 if compact else 3)
            tip = it.get("tip") or []
            if compact:
                text = it["label"] + (f"  ·  {', '.join(tip)}" if tip else "")
                tk.Label(txt, text=shorten(text, 60), font=self.F(9, True), bg=row["bg"], fg=blend(it["color"], "#ffffff", 0.6), anchor="w").pack(fill="x")
                continue
            tk.Label(txt, text=it["label"], font=self.F(10, True), bg=row["bg"], fg=blend(it["color"], "#ffffff", 0.6), anchor="w").pack(fill="x")
            for l in tip:
                tk.Label(txt, text=l, font=self.F(9), bg=row["bg"], fg=MUTED, anchor="w").pack(fill="x")

    def _detail(self, box, ev):
        name, col = DIFF.get(ev.get("diff"), (None, UNKNOWN))
        back = tk.Label(box, text=T("‹  Back to list"), font=self.F(10), bg=PANEL, fg=ACC, cursor="hand2")
        back.pack(anchor="w")
        back.bind("<Button-1>", lambda e: (setattr(self, "detail_key", None), self.render_side()))
        if self.day_items().get(ev["date"]):
            tk.Frame(box, bg=PANEL, height=6).pack(fill="x")
            self._day_entries(box, ev["date"], compact=True)  # the day's festivals etc. above the event
        tk.Frame(box, bg=col, height=3).pack(fill="x", pady=(8, 10), padx=(0, 6))
        self.L(box, ev["title"], 16, KINDC[self.my_kind(ev)], True, wraplength=380).pack(fill="x")
        r = tk.Frame(box, bg=PANEL)
        r.pack(fill="x", pady=(6, 0))
        if name:
            tk.Label(r, text=name, font=self.F(9, True), bg=col, fg="#fff", padx=8, pady=1).pack(side="left", padx=(0, 8))
        dt = ev_dt(ev)
        rel, relc = rel_time(ev)
        self.L(r, T("{2} {0}/{1} {3:%H:%M}", dt.month, dt.day, WD[wd_of(dt)], dt), 10, FG).pack(side="left")
        self.L(r, "  ·  " + rel, 10, relc).pack(side="left")
        if self.tz_differs():
            # the other clock too: realm time when showing my time, and the other way round
            mine = self.disp("localTime")
            other = ev["_realm"] if mine else ev["_abs"]
            dd = (other.date() - dt.date()).days
            txt = T("Realm time {0}", f"{other:%H:%M}") if mine else T("My time {0}", f"{other:%H:%M}")
            if dd:
                txt += T(" ({0:+d} day)", dd)
            self.L(box, txt, 9, MUTED).pack(fill="x", pady=(2, 0))
        for text, fg, on in ((T("Locked"), GOLD, ev.get("locked")), (T("Overlap"), KINDC["tentative"], ev.get("overlap"))):
            if on:
                tk.Label(r, text=text, font=self.F(8, True), bg=PANEL, fg=fg, padx=5,
                         highlightthickness=1, highlightbackground=fg).pack(side="left", padx=(8, 0))
        info = tk.Frame(box, bg=PANEL)
        info.pack(fill="x", pady=(8, 0))
        rows = []
        if ev.get("label"):
            rows.append((T("Location"), f"{ETYPE.get(ev.get('etype'), '')} · {ev['label']}"))
        if ev.get("creator"):
            rows.append((T("Created by"), ev["creator"]))
        for i, (k, v) in enumerate(rows):
            self.L(info, k, 9, MUTED).grid(row=i, column=0, sticky="w", padx=(0, 12), pady=1)
            self.L(info, v, 10, FG).grid(row=i, column=1, sticky="w", pady=1)

        # my characters
        mine = sorted(enumerate(ev["mine"]), key=lambda ic: (CHAR_ORDER[kind_of(ic[1].get("status"))], ic[0]))
        self._section(box, T("My characters"), T("{0} chars", len(mine)))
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

        for title, text in ((T("Description"), ev.get("desc")), (T("My private note"), ev.get("memo"))):
            if text:
                self._section(box, title)
                tk.Label(box, text=text, font=self.F(10), bg=CARD, fg=FG, anchor="w", justify="left",
                         wraplength=360, padx=10, pady=8).pack(fill="x", padx=(0, 6))

        roster = ev.get("roster")
        if roster is None:
            self._section(box, T("Raid roster"))
            self.L(box, T("No invitee data saved yet.\nOpen this event once in game to save it."), 10, MUTED).pack(fill="x")
            return
        cnt = {k: 0 for k in KINDC}
        for p in roster:
            cnt[kind_of(p.get("s"))] += 1
        self._section(box, T("Raid roster"), T("{0} invited", len(roster)))
        # 4 count boxes (click to show only that status)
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
        # ratio bar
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
            txt = T("Full") if short == 0 else (T("{0} short", short) if short > 0 else T("{0} over", -short))
            fg = KINDC["accept"] if short == 0 else KINDC["decline"] if short > 0 else KINDC["tentative"]
            self.L(line, T("Target {0}  ", ev['target']), 10, FG, True).pack(side="left")
            tk.Label(line, text=txt, font=self.F(9, True), bg=PANEL, fg=fg).pack(side="left")
        scored = [p["score"] for p in roster if kind_of(p.get("s")) == "accept" and p.get("score") is not None]
        if ev.get("diff"):
            avg = sum(scored) / len(scored) if scored else None
            self.L(line, T("{0}/{1}", len(scored), cnt['accept']), 9, MUTED).pack(side="right")
            tk.Label(line, text=f"{avg:.1f}" if avg is not None else "-", font=self.F(11, True), bg=PANEL,
                     fg=parse_color(avg) if avg is not None else DIM).pack(side="right", padx=(0, 6))
            self.L(line, T("{0} avg log ", name), 9, MUTED).pack(side="right")
        if ev.get("logBasis"):
            self.L(box, T("Log basis: {0} {1}", ev['logBasis'], name or '') + (T("  (manual)") if ev.get("logManual") else ""), 9, DIM).pack(fill="x", pady=(2, 0))
        if ev.get("diffWarn"):
            self.L(box, "! " + ev["diffWarn"], 9, KINDC["tentative"], wraplength=360).pack(fill="x", pady=(2, 0))

        self._class_icons(box, ev, roster)

        # roster by role
        order = sorted(roster, key=lambda p: (PRIORITY.get(p.get("s"), 9), -(p.get("score") or 0), str(p.get("n"))))
        if self.roster_filter != "all":
            order = [p for p in order if kind_of(p.get("s")) == self.roster_filter]
            fr = tk.Label(box, text=T("Showing {0} only · show all", KINDN[self.roster_filter]), font=self.F(9), bg=PANEL, fg=ACC, cursor="hand2")
            fr.pack(anchor="w", pady=(8, 0))
            fr.bind("<Button-1>", lambda e: self._set_filter("all"))
        for code, (label, rc) in list(ROLE.items()) + [("?", (T("Unknown role"), MUTED))]:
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
            tk.Label(gh, text=T("{0} accepted", len(acc)) + (T(" / {0}", len(ps)) if len(ps) > len(acc) else ""),
                     font=self.F(9), bg=CARD3, fg=MUTED).pack(side="left")
            if sc:
                a = sum(sc) / len(sc)
                tk.Label(gh, text=f"{a:.1f}", font=self.F(10, True), bg=CARD3, fg=parse_color(a), padx=10).pack(side="right")
                tk.Label(gh, text=T("avg"), font=self.F(8), bg=CARD3, fg=MUTED).pack(side="right")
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
                tk.Label(tbl, text=status_name(p.get("s")), font=self.F(9), bg=CARD, fg=KINDC[kk], width=9, anchor="e").grid(row=i, column=2, sticky="e")
        if ev.get("rosterSavedAt"):
            self.L(box, T("Invitees saved {0}", time.strftime('%m/%d %H:%M', time.localtime(ev['rosterSavedAt']))), 8, DIM).pack(fill="x", pady=(12, 4))
        # copy buttons (pinned at the bottom)
        inner = tk.Frame(self.actions, bg=PANEL)
        inner.pack(fill="x", padx=12, pady=(4, 12))
        for i, (text, kinds) in enumerate(((T("Copy who hasn't replied"), ("pending",)), (T("Copy accepted list"), ("accept",)))):
            inner.columnconfigure(i, weight=1, uniform="b")
            tk.Button(inner, text=text, command=lambda k=kinds: self.copy(ev, k), font=self.F(10, True), bg="#26305a", fg=FG,
                      activebackground="#2f3966", activeforeground=FG, relief="flat", bd=0, pady=7, cursor="hand2"
                      ).grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 6, 0))

    def _class_icons(self, box, ev, roster):
        """every class as an icon like the in-game window: accepted = class color + count, missing = gray.
        Hover or click an icon for the names."""
        names = {}
        for p in roster:
            if kind_of(p.get("s")) == "accept" and p.get("c"):
                names.setdefault(p["c"], []).append((p.get("n") or "?").split("-")[0])
        miss = [c for c in CLASS_KO if c not in names]
        head = tk.Frame(box, bg=PANEL)
        head.pack(fill="x", pady=(10, 2), padx=(0, 6))
        self.L(head, T("Classes"), 9, MUTED).pack(side="left")
        if ev.get("diff"):
            tk.Label(head, text=T("{0} missing", len(miss)) if miss else T("every class covered"), font=self.F(9, True), bg=PANEL,
                     fg=KINDC["decline"] if miss else KINDC["accept"]).pack(side="right")
        row = tk.Frame(box, bg=PANEL)
        row.pack(fill="x", padx=(0, 6))
        info = self.L(box, T("Hover a class for names"), 9, DIM)
        abbr = CLASS_ABBR.get(getattr(i18n, "LANG", "en"), CLASS_ABBR["en"])
        for j, c in enumerate(CLASS_KO):
            row.columnconfigure(j, weight=1, uniform="ci")
            have = names.get(c)
            cell = tk.Frame(row, bg=PANEL)
            cell.grid(row=0, column=j, sticky="ew", padx=1)
            ic = tk.Label(cell, text=abbr[c], font=self.F(8, True), bg=CLASS_COLOR[c] if have else MISS_BG,
                          fg="#111111" if have else MISS_FG, pady=5, cursor="hand2")
            ic.pack(fill="x")
            tk.Label(cell, text=str(len(have)) if have else "", font=self.F(8, True), bg=PANEL, fg=FG).pack(fill="x")

            def show(_e=None, c=c, have=have):
                info.config(text=f"{CLASS_KO[c]} · " + (", ".join(have) if have else T("Nobody accepted yet")),
                            fg=CLASS_COLOR[c] if have else MUTED)
            ic.bind("<Enter>", show)
            ic.bind("<Button-1>", show)
        info.pack(fill="x", pady=(0, 2))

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
                self.win.toast(T("Everyone has replied."))
                return
            text = T("[{0} {1}] Not answered yet: {2}\nPlease accept or decline in the game calendar!", when, ev['title'], ', '.join(names))
        else:
            text = T("[{0} {1}] Accepted: {2}", when, ev['title'], len(names)) + (f"/{ev['target']}" if ev.get("target") else "") + f": {', '.join(names)}"
        self.win.root.clipboard_clear()
        self.win.root.clipboard_append(text)
        self.win.toast(T("Copied. Paste it into Discord or chat."))
