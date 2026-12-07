"""Warband Calendar Companion - desktop window (tkinter)

A normal program window (no browser). Every feature calls companion.App directly.
"""
import os
import queue
import subprocess
import webbrowser
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, font as tkfont

import calendar_server as cs
import gui_calendar
import season
import companion as c
import i18n
from i18n import T

BG, PANEL, CARD, BORDER = "#0b0d14", "#11141f", "#1a2036", "#2a3150"
FG, MUTED, ACC, OK, WARN, NO = "#e8ecf7", "#8a93ad", "#7c8cff", "#4ade80", "#fb923c", "#f87171"


def pick_font():
    fams = set(tkfont.families())
    for name in ("Malgun Gothic", "맑은 고딕", "Noto Sans CJK KR", "NanumGothic", "Apple SD Gothic Neo", "Segoe UI"):
        if name in fams:
            return name
    return "TkDefaultFont"


class Flat(tk.Button):
    """Flat button with visible hover/press feedback"""
    def __init__(self, parent, text, command, kind="main", **kw):
        colors = {"main": ("#5b6cff", "#7280ff", "#fff"), "ghost": ("#222a45", "#2d3760", FG), "danger": ("#7a2e3a", "#963846", "#fff")}
        bg, hover, fg = colors[kind]
        super().__init__(parent, text=text, command=command, bg=bg, fg=fg, activebackground=hover, activeforeground=fg,
                         relief="flat", bd=0, padx=16, pady=7, cursor="hand2", highlightthickness=0, **kw)
        self._bg, self._hover = bg, hover
        self.bind("<Enter>", lambda e: self["state"] == "normal" and self.config(bg=hover))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))


class Toggle(tk.Button):
    """On/off switch (click to toggle)"""
    def __init__(self, parent, command, **kw):
        super().__init__(parent, relief="flat", bd=0, width=9, pady=5, cursor="hand2", highlightthickness=0, command=self._click, **kw)
        self.on, self.cmd = False, command
        self.set(False)

    def set(self, on):
        self.on = bool(on)
        self.config(text=T("●  On") if self.on else T("○  Off"), bg="#3b49c4" if self.on else "#222a45", fg="#fff" if self.on else MUTED,
                    activebackground="#4a58d6" if self.on else "#2d3760", activeforeground="#fff")

    def _click(self):
        self.cmd(not self.on)


class MainWindow:
    def __init__(self, root, app, quit_cb, minimized=False):
        self.root, self.app, self.quit_cb = root, app, quit_cb
        self.F = pick_font()
        root.title(T("Warband Calendar"))
        root.geometry("1280x820")
        root.minsize(1000, 680)
        root.configure(bg=BG)
        self.seq_seen, self.pages, self.navs = 0, {}, {}
        self.url_key = None
        self.msg_after = None
        self.results = queue.Queue()      # hands results from worker threads to the UI thread safely
        self._errors, self._detect_key = set(), None
        self._build()
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.show("home")
        self.refresh()
        if minimized:
            root.iconify()

    # ------------------------------------------------------------------ shared widgets
    def font(self, size=10, bold=False):
        return (self.F, size, "bold" if bold else "normal")

    def label(self, parent, text="", size=10, fg=FG, bold=False, bg=None, **kw):
        return tk.Label(parent, text=text, font=self.font(size, bold), fg=fg, bg=bg or parent["bg"], anchor="w", justify="left", **kw)

    def card(self, parent, title=None, pad=12):
        outer = tk.Frame(parent, bg=BORDER)
        outer.pack(fill="x", pady=(0, 10))
        inner = tk.Frame(outer, bg=CARD)
        inner.pack(fill="x", padx=1, pady=1)
        body = tk.Frame(inner, bg=CARD)
        body.pack(fill="x", padx=pad, pady=pad)
        if title:
            self.label(body, title, 12, FG, True).pack(fill="x", pady=(0, 6))
        return body

    def toast(self, text, color=OK):
        self.msg.config(text=text, fg=color)
        if self.msg_after:
            self.root.after_cancel(self.msg_after)
        self.msg_after = self.root.after(5000, lambda: self.msg.config(text=""))

    # ------------------------------------------------------------------ layout
    def _build(self):
        side = tk.Frame(self.root, bg=PANEL, width=224)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        self.label(side, "⚔ " + T("Warband Calendar"), 12, "#ffb04d", True, bg=PANEL).pack(fill="x", padx=16, pady=(20, 18))
        for key, text in (("home", T("🏠  Get started")), ("cal", T("📅  Calendar")), ("logs", T("📊  Log scores")), ("phone", T("📱  Mobile")), ("set", T("⚙  Settings"))):
            b = tk.Button(side, text=text, command=lambda k=key: self.show(k), font=self.font(11), anchor="w", relief="flat", bd=0,
                          bg=PANEL, fg=MUTED, activebackground="#232c52", activeforeground=FG, padx=18, pady=10, cursor="hand2", highlightthickness=0)
            b.pack(fill="x", padx=8, pady=2)
            self.navs[key] = b
        self.ver = self.label(side, "", 9, MUTED, bg=PANEL)
        self.ver.pack(side="bottom", fill="x", padx=16, pady=14)
        Flat(side, T("⏻  Quit program"), self.on_quit, "ghost").pack(side="bottom", fill="x", padx=12, pady=4)

        right = tk.Frame(self.root, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        self.msg = self.label(right, "", 10, OK)
        self.msg.pack(side="bottom", fill="x", padx=26, pady=(0, 8))
        self.err = self.label(right, "", 9, NO, wraplength=700)
        self.err.pack(side="bottom", fill="x", padx=26)
        self._build_banner(right)
        wrap = tk.Frame(right, bg=BG)
        wrap.pack(fill="both", expand=True, padx=26, pady=(22, 0))
        self.wrap = wrap
        for key, builder in (("home", self.build_home), ("cal", self.build_cal), ("logs", self.build_logs), ("phone", self.build_phone), ("set", self.build_set)):
            page = tk.Frame(wrap, bg=BG)
            self.pages[key] = page
            builder(page)

    def _build_banner(self, right):
        """New-version banner (hidden normally)"""
        self.banner = tk.Frame(right, bg="#1c2a4a", highlightthickness=1, highlightbackground="#3a5ba0")
        inner = tk.Frame(self.banner, bg="#1c2a4a"); inner.pack(fill="x", padx=14, pady=10)
        txt = tk.Frame(inner, bg="#1c2a4a"); txt.pack(side="left", fill="x", expand=True)
        self.bn_title = self.label(txt, "", 11, FG, True, bg="#1c2a4a"); self.bn_title.pack(fill="x")
        self.bn_sub = self.label(txt, "", 9, "#b8c4e6", bg="#1c2a4a", wraplength=620); self.bn_sub.pack(fill="x")
        self.bn_later = Flat(inner, T("Later"), self.update_later, "ghost"); self.bn_later.pack(side="right")
        self.bn_notes = Flat(inner, T("What's new"), self.update_notes, "ghost"); self.bn_notes.pack(side="right", padx=6)
        self.bn_go = Flat(inner, T("Update now"), self.update_go); self.bn_go.pack(side="right", padx=6)
        self.bn_kind = None

    def _show_banner(self, on):
        if on and not self.banner.winfo_ismapped():
            self.banner.pack(side="top", fill="x", padx=26, pady=(16, 0), before=self.wrap)
        elif not on and self.banner.winfo_ismapped():
            self.banner.pack_forget()

    def upd_banner(self, st):
        u, a = st.get("update") or {}, st.get("addon") or {}
        job = u.get("job") or {}
        if job.get("state") == "busy":
            got, tot = job.get("got") or 0, job.get("total") or 0
            pct = f" {got * 100 // tot}%" if tot else f" {got // 1048576}MB"
            self.bn_kind = "busy"
            self.bn_title.config(text=T("Downloading version {0}…{1}", u.get('latest'), pct))
            self.bn_sub.config(text=T("The program restarts by itself when the download finishes. Please wait a moment."), fg="#b8c4e6")
            self.bn_go.config(state="disabled"); self._show_banner(True)
            return
        self.bn_go.config(state="normal")
        if u.get("available") and u.get("latest") != u.get("skip"):
            self.bn_kind = "app"
            self.bn_title.config(text=T("⬆  New version available · {0} → {1}", st['version'], u['latest']))
            first = next((ln.strip("-*• ").strip() for ln in (u.get("notes") or "").splitlines()
                          if ln.strip() and not ln.lstrip().startswith("#")), "")
            if job.get("state") == "error":
                self.bn_sub.config(text=T("Couldn't update: {0}", job.get('error')), fg=WARN)
            elif u.get("can_self"):
                self.bn_sub.config(text=(first + " · " if first else "") + T("Click to download, swap and restart. Your settings and keys stay."), fg="#b8c4e6")
            else:
                self.bn_sub.config(text=(first + " · " if first else "") + T("Get the new zip from the download page."), fg="#b8c4e6")
            self.bn_go.config(text=T("Update now") if u.get("can_self") else T("Download page"))
            if not self.bn_later.winfo_ismapped():
                self.bn_go.pack_forget()
                self.bn_later.pack(side="right"); self.bn_notes.pack(side="right", padx=6); self.bn_go.pack(side="right", padx=6)
            self._show_banner(True)
        elif a.get("installed") and a.get("needs_update") and a.get("has_source"):
            self.bn_kind = "addon"
            self.bn_title.config(text=T("🎮  The WoW add-on has a new version too  ({0} → {1})", a.get('version') or '?', a.get('bundled') or '?'))
            self.bn_sub.config(text=T("One click updates it. If the game is running, /reload afterwards."), fg="#b8c4e6")
            self.bn_go.config(text=T("Update add-on"))
            self.bn_notes.pack_forget(); self.bn_later.pack_forget()
            self._show_banner(True)
        else:
            self.bn_kind = None
            self._show_banner(False)

    def update_go(self):
        st_u = self.app.update
        if self.bn_kind == "addon":
            self.install()
            return
        if self.bn_kind != "app":
            return
        if not (c.FROZEN and os.name == "nt"):
            webbrowser.open(st_u.get("page") or c.up.PAGE)
            return
        if not messagebox.askyesno(T("Update"), T("Switch to version {0}?\n\nAfter the download the program closes and starts again.\n(Mobile access and auto sync pause for a few seconds.)", st_u.get('latest'))):
            return
        threading.Thread(target=self.app.apply_update, daemon=True).start()

    def update_notes(self):
        u = self.app.update
        top = tk.Toplevel(self.root); top.title(T("What's new in {0}", u.get('latest'))); top.configure(bg=BG); top.geometry("560x440")
        t = tk.Text(top, bg=CARD, fg=FG, font=self.font(10), relief="flat", wrap="word", padx=14, pady=12, highlightthickness=0)
        t.pack(fill="both", expand=True, padx=12, pady=(12, 6))
        t.insert("1.0", u.get("notes") or T("(no release notes)")); t.config(state="disabled")
        r = tk.Frame(top, bg=BG); r.pack(fill="x", padx=12, pady=(0, 12))
        Flat(r, T("View on GitHub"), lambda: webbrowser.open(u.get("page") or c.up.PAGE), "ghost").pack(side="left")
        Flat(r, T("Close"), top.destroy, "ghost").pack(side="right")

    def update_later(self):
        v = self.app.update.get("latest")
        self.app.skip_update(v)
        self._show_banner(False)
        self.toast(T("Hid the notice for version {0}. You can still update from Settings → Updates.", v), MUTED)

    def check_update_now(self):
        self.upd_check_lbl.config(text=T("Checking…"), fg=MUTED)

        def work():
            info = self.app.check_update(manual=True)

            def done():
                if info.get("available"):
                    self.app.skip_update("")              # a manual check brings back a hidden notice
                    self.toast(T("Version {0} is available. Update from the banner at the top.", info['latest']))
                elif info.get("error"):
                    self.toast(info["error"], WARN)
                else:
                    self.toast(T("You have the latest version ({0}).", c.VERSION))
            self.results.put(done)
        threading.Thread(target=work, daemon=True).start()

    def set_update_check(self, on):
        self.app.set_update_check(on)

    def head(self, page, title, sub):
        self.label(page, title, 20, FG, True).pack(fill="x")
        self.label(page, sub, 10, MUTED).pack(fill="x", pady=(2, 16))

    def show(self, key):
        for k, page in self.pages.items():
            page.pack_forget()
            self.navs[k].config(bg=PANEL, fg=MUTED)
        self.pages[key].pack(fill="both", expand=True)
        self.navs[key].config(bg="#232c52", fg=FG)
        self.current = key
        if key == "cal":
            try:
                self.calpage.refresh(force=True)
            except Exception as exc:
                self._fail(T("Calendar"), exc)

    # --- calendar (the add-on's saved events, outside the game)
    def build_cal(self, page):
        self.calpage = gui_calendar.CalendarPage(self, page)

    # --- get started
    def build_home(self, page):
        self.head(page, T("Get started"), T("Go through these from the top. You only do this once."))
        b = self.card(page)
        self.n1 = self.label(b, T("① WoW folder"), 12, FG, True); self.n1.pack(fill="x")
        self.s1 = self.label(b, "", 10, MUTED, wraplength=640); self.s1.pack(fill="x", pady=(4, 8))
        row = tk.Frame(b, bg=CARD); row.pack(fill="x")
        Flat(row, T("Choose folder…"), self.pick_folder).pack(side="left")
        self.detect_box = tk.Frame(b, bg=CARD); self.detect_box.pack(fill="x", pady=(6, 0))
        b = self.card(page)
        self.n2 = self.label(b, T("② Install the add-on"), 12, FG, True); self.n2.pack(fill="x")
        self.s2 = self.label(b, "", 10, MUTED, wraplength=640); self.s2.pack(fill="x", pady=(4, 8))
        self.inst_btn = Flat(b, T("Install add-on"), self.install); self.inst_btn.pack(anchor="w")
        b = self.card(page)
        self.n3 = self.label(b, T("③ Create the save file in game"), 12, FG, True); self.n3.pack(fill="x")
        self.s3 = self.label(b, "", 10, MUTED, wraplength=640); self.s3.pack(fill="x", pady=(4, 0))
        b = self.card(page)
        self.label(b, T("④ Log scores (optional)"), 12, FG, True).pack(fill="x")
        self.label(b, T("Register a key once to show Warcraft Logs scores in the calendar. Everything else works without it."), 10, MUTED, wraplength=640).pack(fill="x", pady=(4, 8))
        Flat(b, T("Go to log score setup"), lambda: self.show("logs"), "ghost").pack(anchor="w")

    # --- log scores
    def build_logs(self, page):
        self.head(page, T("Log scores"), T("Invitees' scores are fetched automatically when you log out or /reload in game."))
        b = self.card(page, T("Warcraft Logs connection"))
        g = tk.Frame(b, bg=CARD); g.pack(fill="x")
        self.label(g, T("Client ID"), 9, MUTED).grid(row=0, column=0, sticky="w")
        self.label(g, T("Client secret"), 9, MUTED).grid(row=0, column=1, sticky="w", padx=(12, 0))
        self.e_id = tk.Entry(g, font=self.font(10), bg="#0d1020", fg=FG, insertbackground=FG, relief="flat", highlightthickness=1,
                             highlightbackground=BORDER, highlightcolor=ACC)
        self.e_id.grid(row=1, column=0, sticky="ew", ipady=6)
        sec = tk.Frame(g, bg=CARD); sec.grid(row=1, column=1, sticky="ew", padx=(12, 0))
        self.e_sec = tk.Entry(sec, font=self.font(10), show="●", bg="#0d1020", fg=FG, insertbackground=FG, relief="flat", highlightthickness=1,
                              highlightbackground=BORDER, highlightcolor=ACC)
        self.e_sec.pack(side="left", fill="x", expand=True, ipady=6)
        self.show_sec = tk.BooleanVar(value=False)
        tk.Checkbutton(sec, text=T("Show"), variable=self.show_sec, command=lambda: self.e_sec.config(show="" if self.show_sec.get() else "●"),
                       bg=CARD, fg=MUTED, selectcolor=BG, activebackground=CARD, activeforeground=FG, font=self.font(9)).pack(side="left", padx=6)
        g.columnconfigure(0, weight=1); g.columnconfigure(1, weight=1)
        self.sec_note = self.label(b, "", 9, MUTED); self.sec_note.pack(fill="x", pady=(4, 0))
        r = tk.Frame(b, bg=CARD); r.pack(fill="x", pady=(8, 0))
        self.label(r, T("Region"), 9, MUTED).pack(side="left")
        self.region = tk.StringVar(value="kr")
        for code, name in (("kr", T("Korea")), ("us", T("Americas")), ("eu", T("Europe")), ("tw", T("Taiwan"))):
            tk.Radiobutton(r, text=name, value=code, variable=self.region, bg=CARD, fg=FG, selectcolor=BG, activebackground=CARD,
                           activeforeground=FG, font=self.font(10)).pack(side="left", padx=8)
        r = tk.Frame(b, bg=CARD); r.pack(fill="x", pady=(10, 0))
        Flat(r, T("Save and test"), self.save_creds).pack(side="left")
        self.cmsg = self.label(r, "", 10, MUTED); self.cmsg.pack(side="left", padx=12)
        self.label(b, T("Getting a key: Warcraft Logs site footer → API → Manage clients → Create Client (V2). Paste the ID and secret above."), 9, MUTED,
                   wraplength=640).pack(fill="x", pady=(8, 0))
        b = self.card(page)
        r = tk.Frame(b, bg=CARD); r.pack(fill="x")
        t = tk.Frame(r, bg=CARD); t.pack(side="left", fill="x", expand=True)
        self.label(t, T("Auto sync"), 11, FG, True).pack(fill="x")
        self.label(t, T("Fetch scores whenever the save file changes (log out · /reload)"), 9, MUTED).pack(fill="x")
        self.t_auto = Toggle(r, self.set_auto); self.t_auto.pack(side="right")
        r = tk.Frame(b, bg=CARD); r.pack(fill="x", pady=(10, 0))
        self.sync_btn = Flat(r, T("Sync now"), self.sync_now); self.sync_btn.pack(side="left")
        self.lastsync = self.label(r, "", 10, MUTED); self.lastsync.pack(side="left", padx=12)
        b = self.card(page, T("Activity log"))
        wrap = tk.Frame(b, bg="#080a12"); wrap.pack(fill="both", expand=True)
        self.term = tk.Text(wrap, height=9, bg="#080a12", fg="#b9c3e6", relief="flat", font=("Consolas", 9), wrap="word", state="disabled",
                            insertbackground=FG, padx=8, pady=6)
        sb = tk.Scrollbar(wrap, command=self.term.yview); self.term.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y"); self.term.pack(side="left", fill="both", expand=True)

    # --- mobile
    QR_BOX = 160          # QR box size (px). Both boxes stay the same size whatever the address length.

    def build_phone(self, page):
        self.head(page, T("Mobile"), T("Choose how you check events and raid responses on your phone: Google Drive while the PC is off, a live connection while it's on."))
        # Google Drive: view with the PC off
        dc = self.card(page, None, pad=14)
        top = tk.Frame(dc, bg=CARD); top.pack(fill="x")
        self.label(top, T("Google Drive sync"), 12, FG, True).pack(side="left")
        self.label(top, T("  works even with the PC off"), 9, OK).pack(side="left", pady=(3, 0))
        self.t_drive = Toggle(top, self.set_drive); self.t_drive.pack(side="right")
        self.drive_sub = self.label(dc, "", 9, MUTED, wraplength=640)
        self.drive_sub.pack(fill="x", pady=(6, 0))
        self.drive_state = self.label(dc, "", 9, MUTED, wraplength=640)
        self.drive_state.pack(fill="x", pady=(2, 8))
        row = tk.Frame(dc, bg=CARD); row.pack(fill="x")
        Flat(row, T("Save now"), self.export_now).pack(side="left")
        Flat(row, T("Change folder"), self.pick_drive, "ghost").pack(side="left", padx=8)
        Flat(row, T("Open folder"), self.open_drive, "ghost").pack(side="left")
        self.t_pdf = Toggle(row, self.set_pdf); self.t_pdf.pack(side="right")
        self.label(row, T("Also save an offline PDF"), 9, MUTED).pack(side="right", padx=(0, 8))
        # mobile web page (Google Apps Script, fixed address)
        gas = tk.Frame(dc, bg="#141a30", padx=12, pady=8); gas.pack(fill="x", pady=(10, 0))
        self.label(gas, T("Mobile web page"), 10, FG, True, bg="#141a30").pack(side="left")
        self.gas_lbl = self.label(gas, "", 9, MUTED, bg="#141a30")
        self.gas_lbl.pack(side="left", padx=(10, 0))
        self.gas_btn = Flat(gas, T("Set up (once)"), self.open_gas_setup)
        self.gas_btn.pack(side="right")
        self.gas_qr = Flat(gas, T("QR · address"), self.show_gas_qr, "ghost")
        self.label(page, T("Live connection (while the PC is on)"), 11, FG, True).pack(fill="x", pady=(4, 6))
        self.qr_area = tk.Frame(page, bg=BG)
        self.qr_area.pack(fill="x")
        self.qr_area.columnconfigure(0, weight=1, uniform="qr")
        self.qr_area.columnconfigure(1, weight=1, uniform="qr")
        self.qr_cards = {}
        specs = (("in", T("Local network"), T("same Wi-Fi · no setup needed")),
                 ("out", T("External network"), T("mobile data · other Wi-Fi · via secure tunnel")))
        for col, (kind, title, sub) in enumerate(specs):
            outer = tk.Frame(self.qr_area, bg=BORDER)
            outer.grid(row=0, column=col, sticky="nsew", padx=(0, 7) if col == 0 else (7, 0), pady=(0, 12))
            inner = tk.Frame(outer, bg=CARD, padx=20, pady=14)
            inner.pack(fill="both", expand=True, padx=1, pady=1)
            head = tk.Frame(inner, bg=CARD); head.pack(fill="x")
            dot = tk.Label(head, text="●", font=self.font(10), bg=CARD, fg=OK if kind == "in" else MUTED)
            dot.pack(side="left", padx=(0, 6))
            self.label(head, title, 12, FG, True).pack(side="left")
            card = {"dot": dot}
            if kind == "out":
                self.t_tun = Toggle(head, self.set_tunnel); self.t_tun.pack(side="right")
            self.label(inner, sub, 9, MUTED).pack(fill="x", pady=(4, 10))
            box = tk.Frame(inner, bg=CARD); box.pack()
            cv = tk.Canvas(box, width=self.QR_BOX, height=self.QR_BOX, bg=CARD, highlightthickness=0)
            cv.pack()
            url = tk.Label(inner, text="", font=self.font(9), bg="#0d1020", fg="#9fb0ff", anchor="center", pady=6)
            url.pack(fill="x", pady=(10, 6))
            btn = Flat(inner, T("Copy address"), lambda k=kind: self.copy_card(k), "ghost")
            btn.pack(fill="x")
            note = self.label(inner, "", 9, MUTED, wraplength=440)
            note.pack(fill="x", pady=(8, 0))
            card.update(canvas=cv, url=url, btn=btn, note=note, value=None)
            self.qr_cards[kind] = card
        self.tun_note = self.qr_cards["out"]["note"]
        self.qr_cards["in"]["note"].config(text=T("If Windows Firewall asks the first time, allow 'Private networks'."))

    # --- settings
    def build_set(self, page):
        self.head(page, T("Settings"), T("How the program behaves and where it stores things."))
        # language: automatic (Windows display language) / 한국어 / English — applies after a restart
        b = self.card(page)
        r = tk.Frame(b, bg=CARD); r.pack(fill="x")
        t = tk.Frame(r, bg=CARD); t.pack(side="left", fill="x", expand=True)
        self.label(t, "Language / 언어", 11, FG, True).pack(fill="x")
        self.label(t, T("Program and phone language. 'Automatic' follows the Windows display language."), 9, MUTED).pack(fill="x")
        self.lang_btns = {}
        sysname = dict(i18n.LANGS)[i18n.system_lang()]
        for code, text in (("", T("Automatic ({0})", sysname)), ("ko", "한국어"), ("en", "English")):
            btn = Flat(r, text, lambda v=code: self.set_lang(v), "ghost")
            btn.pack(side="left", padx=(6, 0))
            self.lang_btns[code] = btn
        # calendar display: the game calendar's own entries + raid week counter (starts from the add-on's settings)
        b = self.card(page)
        self.label(b, T("Calendar display"), 11, FG, True).pack(fill="x")
        self.label(b, T("Ribbons for the game calendar's own entries, and the current raid's week. Starts from the add-on's settings; changes here only apply to this PC."),
                   9, MUTED, wraplength=640).pack(fill="x", pady=(0, 6))
        grid = tk.Frame(b, bg=CARD); grid.pack(fill="x")
        self.t_disp = {}
        for i, k in enumerate(list(season.GROUPS) + ["week", "ribbonSimple", "localTime"]):
            cell = tk.Frame(grid, bg=CARD); cell.grid(row=i // 2, column=i % 2, sticky="ew", padx=(0, 16), pady=3)
            grid.columnconfigure(i % 2, weight=1, uniform="d")
            tx = tk.Frame(cell, bg=CARD); tx.pack(side="left", fill="x", expand=True)
            self.label(tx, season.group_label(k), 10, FG, True).pack(fill="x")
            self.label(tx, season.group_hint(k), 9, MUTED).pack(fill="x")
            tg = Toggle(cell, lambda on, kk=k: self.set_display(kk, on)); tg.pack(side="right")
            self.t_disp[k] = tg
        b = self.card(page)
        r = tk.Frame(b, bg=CARD); r.pack(fill="x")
        t = tk.Frame(r, bg=CARD); t.pack(side="left", fill="x", expand=True)
        self.label(t, T("Start with Windows"), 11, FG, True).pack(fill="x")
        self.as_sub = self.label(t, T("Starts minimized and keeps log scores up to date (Windows)"), 9, MUTED); self.as_sub.pack(fill="x")
        self.t_as = Toggle(r, self.set_autostart); self.t_as.pack(side="right")
        b = self.card(page)
        r = tk.Frame(b, bg=CARD); r.pack(fill="x")
        t = tk.Frame(r, bg=CARD); t.pack(side="left", fill="x", expand=True)
        self.label(t, T("Update"), 11, FG, True).pack(fill="x")
        self.upd_check_lbl = self.label(t, "", 9, MUTED, wraplength=520); self.upd_check_lbl.pack(fill="x")
        self.t_upd = Toggle(r, self.set_update_check); self.t_upd.pack(side="right")
        r3 = tk.Frame(b, bg=CARD); r3.pack(fill="x", pady=(8, 0))
        Flat(r3, T("Check now"), self.check_update_now, "ghost").pack(side="left")
        Flat(r3, T("Download page"), lambda: webbrowser.open(c.up.PAGE), "ghost").pack(side="left", padx=8)
        self.label(r3, T("When on, checks for a new version at start and every 6 hours"), 9, MUTED).pack(side="left", padx=4)
        b = self.card(page, T("About"))
        self.cfgpath = self.label(b, "", 9, MUTED, wraplength=640); self.cfgpath.pack(fill="x")
        self.label(b, T("The secret is encrypted with Windows protection (DPAPI). Only this Windows account on this PC can read it."), 9, MUTED, wraplength=640).pack(fill="x", pady=(6, 8))
        r2 = tk.Frame(b, bg=CARD); r2.pack(fill="x")
        Flat(r2, T("Open settings folder"), self.open_folder, "ghost").pack(side="left")
        Flat(r2, T("Copy diagnostics"), self.copy_diagnostics, "ghost").pack(side="left", padx=8)
        self.label(b, T("Quitting also stops mobile access and auto sync. (When closing the window you can minimize instead.)"), 9, MUTED, wraplength=640).pack(fill="x", pady=(10, 0))

    # ------------------------------------------------------------------ actions
    def pick_folder(self):
        path = filedialog.askdirectory(title=T("Choose the WoW install folder (World of Warcraft)"))
        if path:
            self.use_folder(path)

    def use_folder(self, path):
        n = c.normalize_wow_dir(path)
        if not n:
            self.toast(T("No WoW (_retail_) found there. Choose the 'World of Warcraft' folder."), NO)
            return
        self.app.cfg.data["wow_dir"] = n
        self.app.cfg.save(); self.app.refresh_engine()
        self.app.log(T("WoW folder: {0}", n))
        self.toast(T("WoW folder saved"))
        self.refresh()

    def install(self):
        try:
            dst = c.install_addon(self.app.cfg.data["wow_dir"])
            self.app.log(T("Add-on installed: {0}", dst))
            self.toast(T("Installed. /reload in game or log in again."))
        except Exception as exc:
            self.toast(T("Couldn't install: {0}", exc), NO)
        self.refresh()

    def save_creds(self):
        d = self.app.cfg.data
        d["client_id"] = self.e_id.get().strip()
        secret = self.e_sec.get().strip()
        if secret:
            d["client_secret"] = secret
        d["region"] = self.region.get()
        self.app.cfg.save(); self.app.refresh_engine()
        self.e_sec.delete(0, "end")
        self.cmsg.config(text=T("Saved · testing the connection…"), fg=MUTED)
        self.refresh()
        def run():
            res = self.app.test_credentials()
            self.results.put(lambda: self.cmsg.config(text=("✔ " if res["ok"] else "⚠ ") + res["msg"], fg=OK if res["ok"] else WARN))
        threading.Thread(target=run, daemon=True).start()

    def set_auto(self, on):
        self.app.cfg.data["auto_sync"] = on
        self.app.cfg.save()
        self.t_auto.set(on)

    def sync_now(self):
        if not self.app.syncing:
            threading.Thread(target=self.app.sync_now, daemon=True).start()
            self.toast(T("Sync started"))
        self.refresh()

    def set_tunnel(self, on):
        try:
            res = self.app.set_tunnel(on)
        except Exception as exc:
            res = {"ok": False, "msg": T("Couldn't start the tunnel: {0}", exc)}
        self.t_tun.set(bool(self.app.tunnel))
        if not res.get("ok"):
            self.toast(res.get("msg", ""), WARN)
        elif on:
            self.toast(T("Tunnel started. The address takes a few seconds."))

    # --- Google Drive
    def set_drive(self, on):
        try:
            self.app.set_drive(on=on)
            self.t_drive.set(on)
            if on:
                self.toast(T("Saving responses to Google Drive. Creating the first copy now."))
        except Exception as exc:
            self.toast(T("Couldn't change the setting: {0}", exc), NO)

    def set_pdf(self, on):
        self.app.cfg.data["drive_pdf"] = bool(on); self.app.cfg.save()
        self.t_pdf.set(on)

    def open_gas_setup(self):
        GasSetup(self)

    def show_gas_qr(self):
        url = self.app.cfg.data.get("gas_url")
        if url:
            GasSetup(self, show_only=True)

    def export_now(self):
        self.toast(T("Saving to Google Drive…"), MUTED)

        def work():
            res = self.app.export_report(T("manual"))
            self.results.put(lambda: self.toast(res["msg"], OK if res["ok"] else NO))
        threading.Thread(target=work, daemon=True).start()

    def pick_drive(self):
        path = filedialog.askdirectory(title=T("Choose the Google Drive folder (e.g. G:\\My Drive)"))
        if path:
            self.app.set_drive(folder=os.path.normpath(path))
            self.toast(T("Folder changed: ") + os.path.normpath(path))

    def open_drive(self):
        base = self.app.drive_target()
        folder = os.path.join(base, "WarbandCalendar") if base else ""
        if not folder or not os.path.isdir(folder):
            folder = base
        if not folder:
            self.toast(T("Google Drive folder not found."), WARN)
            return
        try:
            if os.name == "nt":
                os.startfile(folder)
            else:
                subprocess.Popen(["xdg-open", folder])
        except Exception as exc:
            self.toast(T("Couldn't open the folder: {0}", exc), NO)

    def set_display(self, k, on):
        self.app.cfg.data.setdefault("display", {})[k] = bool(on)
        self.app.cfg.save()
        self.t_disp[k].set(on)
        if getattr(self, "calpage", None):
            self.calpage.render()

    def set_autostart(self, on):
        try:
            c.set_autostart(on)
            self.t_as.set(on)
            self.toast(T("Registered to start with Windows") if on else T("No longer starts with Windows"))
        except Exception as exc:
            self.toast(T("Couldn't change start with Windows: {0}", exc), NO)
            self.app.log(T("! Start-with-Windows error: {0}", exc))

    def open_folder(self):
        folder = os.path.dirname(self.app.cfg.path)
        try:
            os.startfile(folder)                      # Windows
        except AttributeError:
            import subprocess
            subprocess.Popen(["xdg-open", folder])

    def set_lang(self, code):
        if (self.app.cfg.data.get("lang") or "") == code:
            return
        self.app.cfg.data["lang"] = code
        self.app.cfg.save()
        new = code or i18n.system_lang()
        if new == i18n.LANG:
            return                                  # same language as now: nothing to restart
        if messagebox.askyesno("Language / 언어", T("Restart now to switch the language?")):
            try:
                c.up.launch_detached(c.restart_command(), c.autostart_target()[2])
            except Exception as exc:
                self.toast(T("Couldn't restart: {0}", exc), NO)
                return
            self.quit_cb()
        else:
            self.toast(T("Language changes after a restart."), MUTED)

    def on_quit(self):
        if messagebox.askyesno(T("Quit"), T("Quit the program?\n(Mobile access and auto sync stop too.)")):
            self.quit_cb()

    def on_close(self):
        ans = messagebox.askyesnocancel(T("Close window"), T("Quit the program completely?\n\nYes = quit\nNo = minimize and keep running\nCancel = go back"))
        if ans is True:
            self.quit_cb()
        elif ans is False:
            self.root.iconify()

    # ------------------------------------------------------------------ periodic refresh
    def ago(self, ts):
        if not ts:
            return ""
        m = int((time.time() - ts) / 60)
        return T("just now") if m < 1 else T("{0} min ago", m) if m < 60 else T("{0}h ago", m // 60) if m < 1440 else T("{0}d ago", m // 1440)

    def draw_qr(self, cv, url):
        """Draw the QR centered in a fixed-size box (box size doesn't depend on the address)"""
        size = self.QR_BOX
        cv.delete("all")
        if not url:
            return False
        try:
            import qrcode
        except ImportError:
            cv.config(bg=CARD)
            cv.create_text(size / 2, size / 2, text=T("QR codes need\npip install qrcode"),
                           fill=WARN, font=self.font(10), justify="center")
            return False
        qr = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
        qr.add_data(url); qr.make(fit=True)
        m = qr.get_matrix()
        n = len(m)
        quiet = 14                                   # white quiet zone (helps cameras read it)
        cell = max(2, (size - quiet * 2) // n)
        off = (size - cell * n) // 2
        cv.config(bg="#ffffff")
        for y, row in enumerate(m):                  # draw runs of dark modules in one go to stay light
            x = 0
            while x < n:
                if row[x]:
                    x2 = x
                    while x2 + 1 < n and row[x2 + 1]:
                        x2 += 1
                    cv.create_rectangle(off + x * cell, off + y * cell, off + (x2 + 1) * cell, off + (y + 1) * cell,
                                        fill="#000", width=0)
                    x = x2 + 1
                else:
                    x += 1
        return True

    def draw_placeholder(self, cv, text):
        size = self.QR_BOX
        cv.delete("all")
        cv.config(bg=CARD)
        cv.create_rectangle(6, 6, size - 6, size - 6, outline=BORDER, dash=(6, 4), width=2)
        cv.create_text(size / 2, size / 2, text=text, fill=MUTED, font=self.font(10), justify="center")

    @staticmethod
    def short_url(url, limit=40):
        """shorten long addresses in the middle so they fit on one line"""
        u = url.replace("https://", "").replace("http://", "")
        return u if len(u) <= limit else u[:limit - 14] + "…" + u[-12:]

    def render_qr(self, urls):
        tunnel = next((u for u in urls if u["url"].startswith("https://")), None)
        lan = next((u for u in urls if not u["url"].startswith("https://")), None)
        tun_on = bool(getattr(self.app, "tunnel", None))
        for kind, u in (("in", lan), ("out", tunnel)):
            card = self.qr_cards[kind]
            card["value"] = u["url"] if u else None
            if u:
                self.draw_qr(card["canvas"], u["url"])
                card["url"].config(text=self.short_url(u["url"]), fg="#9fb0ff")
                card["btn"].config(state="normal")
                card["dot"].config(fg=OK)
            else:
                msg = T("Creating the\naddress…") if (kind == "out" and tun_on) else \
                      T("Turn on the switch\nabove for a QR code") if kind == "out" else T("Looking up the address…")
                self.draw_placeholder(card["canvas"], msg)
                card["url"].config(text="—", fg=MUTED)
                card["btn"].config(state="disabled")
                card["dot"].config(fg=MUTED)

    def copy_card(self, kind):
        url = self.qr_cards[kind]["value"]
        if url:
            self.copy(url)

    def copy(self, text):
        self.root.clipboard_clear(); self.root.clipboard_append(text)
        self.toast(T("Address copied"))

    # ------------------------------------------------------------------ screen refresh (each part guarded separately)
    def _fail(self, name, exc):
        """One failing part must not block the others: log it + red notice at the bottom"""
        key = (name, str(exc))
        if key not in self._errors:
            self._errors.add(key)
            self.app.log(T("! Screen update error ({0}): {1}: {2}", name, exc.__class__.__name__, exc))
            try:
                c.log_crash()
            except Exception:
                pass
        self.err.config(text=T("⚠ Part of the screen couldn't update ({0}). Please report it with Settings → 'Copy diagnostics'.", name))

    def update_log(self):
        with self.app.lock:
            new = [(i, t, m) for i, t, m in self.app.lines if i > self.seq_seen]
        if new:
            self.term.config(state="normal")
            for i, t, m in new:
                self.term.insert("end", f"{t}  {m}\n")
                self.seq_seen = i
            self.term.see("end")
            self.term.config(state="disabled")

    def upd_home(self, st):
        cfg, w, a, sv = st["config"], st["wow"], st["addon"], st["save"]
        self.ver.config(text=T("Version {0}", st['version']))
        self.n1.config(text=("✔ " if w["valid"] else "① ") + T("WoW folder"), fg=OK if w["valid"] else FG)
        self.s1.config(text=T("Found: {0}", cfg['wow_dir']) if w["valid"] else T("Choose the folder: click one found below or use 'Choose folder…'."))
        key = (w["valid"], tuple(w["detected"]))
        if key != self._detect_key:                       # redraw only when the list changes
            self._detect_key = key
            for ch in self.detect_box.winfo_children():
                ch.destroy()
            if not w["valid"]:
                for p in w["detected"]:
                    Flat(self.detect_box, p, lambda path=p: self.use_folder(path), "ghost").pack(anchor="w", pady=2)
        ok2 = a["installed"] and not a["needs_update"]
        self.n2.config(text=("✔ " if ok2 else "② ") + T("Install add-on"), fg=OK if ok2 else FG)
        if not w["valid"]:
            self.s2.config(text=T("Finish ① first."))
        elif a["installed"]:
            self.s2.config(text=(T("A new version is available.") if a["needs_update"] else T("The latest version is installed.")) + (T(" (version {0})", a['version']) if a["version"] else ""))
        else:
            self.s2.config(text=T("Not installed yet. You can install it even while the game is running."))
        self.inst_btn.config(text=T("Update") if a["needs_update"] else (T("Reinstall") if a["installed"] else T("Install add-on")),
                             state="normal" if w["valid"] and a["has_source"] else "disabled")
        self.n3.config(text=("✔ " if sv["found"] else "③ ") + T("Create the save file in game"), fg=OK if sv["found"] else FG)
        self.s3.config(text=T("Save file found · last updated {0}. Log in on your other characters to collect their events too.", self.ago(sv['mtime'])) if sv["found"]
                       else T("Log in on a character with the add-on enabled, then log out (or /reload) to create the save file. This window checks automatically."))

    def upd_logs(self, st):
        cfg = st["config"]
        if not self.e_id.get() and cfg["client_id"] and self.root.focus_get() is not self.e_id:
            self.e_id.insert(0, cfg["client_id"])
            self.region.set(cfg["region"])
        note = T("A secret is saved (protected). Type a new one to change it.") if cfg["has_secret"] else T("Enter the secret.")
        if self.app.cfg.secret_error:
            note = T("These settings came from another PC, so the secret can't be read. Please enter it again.")
        self.sec_note.config(text=note, fg=OK if cfg["has_secret"] else MUTED)
        self.t_auto.set(cfg["auto_sync"])
        last = st["sync"]["last"]
        running = st["sync"]["running"]
        self.sync_btn.config(state="disabled" if running else "normal", text=T("Syncing…") if running else T("Sync now"))
        if last["time"]:
            txt = ("✔ " if last["ok"] else "⚠ ") + f"{self.ago(last['time'])} · {last['msg']}"
        else:
            txt = T("not yet")
        if st["scores"]["count"]:
            txt += T("   |   scores saved for {0} players", st['scores']['count'])
        self.lastsync.config(text=txt)

    def upd_phone(self, st):
        dv = st.get("drive") or {}
        self.t_drive.set(dv.get("on"))
        tgt = dv.get("target") or ""
        if tgt:
            self.drive_sub.config(text=T("Saved to: {0}", os.path.join(tgt, 'WarbandCalendar', c.REPORT_NAME))
                                       + ("" if dv.get("dir") else T("  (found automatically)")), fg=MUTED)
        else:
            self.drive_sub.config(text=T("Google Drive folder not found. Install and sign in to Google Drive for desktop, or use 'Change folder'."), fg=WARN)
        last = dv.get("last") or {}
        if last.get("time"):
            when = time.strftime("%m/%d %H:%M", time.localtime(last["time"]))
            self.drive_state.config(text=(T("Last saved {0} · {1}", when, last.get('msg', '')) if last.get("ok")
                                          else T("Last attempt {0} · {1}", when, last.get('msg', ''))), fg=OK if last.get("ok") else NO)
        else:
            self.drive_state.config(text=T("Nothing saved yet.") if dv.get("on") else T("Off. Turn it on with the switch on the right."), fg=MUTED)
        self.t_pdf.set(dv.get("pdf", True))
        gurl = dv.get("gas_url") or ""
        g = st.get("gas") or {}
        if gurl and g.get("bundled", 0) > max(g.get("need", 0), 1):
            self.gas_lbl.config(text=T("The web page script changed · paste the new code via 'Set up again'"), fg=WARN)
            self.gas_btn.config(text=T("Set up again"))
            if not self.gas_qr.winfo_ismapped():
                self.gas_qr.pack(side="right", padx=(0, 8))
        elif gurl:
            self.gas_lbl.config(text=T("Set up · open it from your phone's home screen"), fg=OK)
            self.gas_btn.config(text=T("Set up again"))
            if not self.gas_qr.winfo_ismapped():
                self.gas_qr.pack(side="right", padx=(0, 8))
        else:
            self.gas_lbl.config(text=T("the full mobile view even with the PC off · the address never changes"), fg=MUTED)
            self.gas_btn.config(text=T("Set up (once)"))
            self.gas_qr.pack_forget()
        urls = st["server"]["urls"]
        key = repr([(u["name"], u["url"]) for u in urls]) + repr(st["tunnel"]["on"])
        if key != self.url_key:
            self.url_key = key
            self.render_qr(urls)
        self.t_tun.set(st["tunnel"]["on"])
        if st["tunnel"]["installed"]:
            self.tun_note.config(text=T("The address changes every time it's turned on. Scan the QR again when it does."), fg=MUTED)
        else:
            self.tun_note.config(text=T("Needs cloudflared. Run once in a command prompt:  winget install --id Cloudflare.cloudflared"), fg=WARN)

    def upd_set(self, st):
        cur = self.app.cfg.data.get("lang") or ""
        for code, btn in self.lang_btns.items():
            btn.config(bg="#5b6cff" if code == cur else "#222a45")
            btn._bg = btn["bg"]
        self.t_as.set(st["autostart"])
        if getattr(self, "calpage", None):
            for k, tg in self.t_disp.items():
                tg.set(self.calpage.disp(k))
        if os.name != "nt":
            self.as_sub.config(text=T("Starting with Windows is only supported on Windows."))
        self.cfgpath.config(text=T("Settings file: {0}", st['config_path']))
        u = st.get("update") or {}
        self.t_upd.set(u.get("on", True))
        when = time.strftime("%m/%d %H:%M", time.localtime(u["checked"])) if u.get("checked") else None
        if u.get("available"):
            txt, col = T("Current {0} · version {1} is available", st['version'], u['latest']), OK
        elif u.get("error"):
            txt, col = T("Current {0} · {1}", st['version'], u['error']), MUTED
        elif when:
            txt, col = T("Current {0} · up to date (checked {1})", st['version'], when), MUTED
        else:
            txt, col = T("Current {0}", st['version']), MUTED
        if self.upd_check_lbl.cget("text") != T("Checking…") or u.get("checked"):
            self.upd_check_lbl.config(text=txt, fg=col)

    def refresh(self):
        try:
            while True:                                 # handle results left by worker threads
                self.results.get_nowait()()
        except queue.Empty:
            pass
        except Exception as exc:
            self._fail(T("task result"), exc)
        try:
            self.update_log()                           # the activity log always goes first, independent of the status
        except Exception as exc:
            self._fail(T("Activity log"), exc)
        try:
            st = self.app.status()
        except Exception as exc:
            self._fail(T("status"), exc)
            st = None
        if st:
            ok = True
            for name, fn in ((T("banner"), self.upd_banner), (T("Get started"), self.upd_home), (T("Log scores"), self.upd_logs), (T("Mobile"), self.upd_phone), (T("Settings"), self.upd_set)):
                try:
                    fn(st)
                except Exception as exc:
                    ok = False
                    self._fail(name, exc)
            if ok:
                self.err.config(text="")
        if getattr(self, "current", None) == "cal":
            try:
                self.calpage.refresh()                  # redraws only when the save file changed
            except Exception as exc:
                self._fail(T("Calendar"), exc)
        try:
            self.update_log()                           # show errors logged above right away
        except Exception:
            pass
        self.root.after(1500, self.refresh)

    def copy_diagnostics(self):
        text = self.app.diagnostics()
        self.root.clipboard_clear(); self.root.clipboard_append(text)
        self.toast(T("Diagnostics copied. Paste them when you report a problem."))


class GasSetup:
    """Setup guide for the mobile web page (Google Apps Script)"""
    GAS_NEW = "https://script.google.com/home/projects/create"

    def __init__(self, win, show_only=False):
        self.win = win
        app = win.app
        t = self.top = tk.Toplevel(win.root)
        t.title(T("Set up the mobile web page"))
        t.configure(bg=BG)
        t.geometry("720x760")
        t.transient(win.root)
        L = win.label
        body = tk.Frame(t, bg=BG, padx=22, pady=18); body.pack(fill="both", expand=True)
        url = app.cfg.data.get("gas_url") or ""
        if show_only and url:
            L(body, T("Mobile web page"), 16, FG, True).pack(fill="x")
            L(body, T("Scan it with your phone camera, then Safari's share button → 'Add to Home Screen'. The address never changes."), 10, MUTED, wraplength=660).pack(fill="x", pady=(4, 12))
            self._qr(body, url)
            return
        L(body, T("Set up the mobile web page"), 16, FG, True).pack(fill="x")
        L(body, T("Creates a page in your Google account that only you can open. It reads the events uploaded to Drive and shows the full mobile view. It works with the PC off and its address never changes. You only do this once (5-10 minutes)."), 10, MUTED, wraplength=660).pack(fill="x", pady=(4, 12))

        def step(n, title, desc=None):
            f = tk.Frame(body, bg=CARD, padx=14, pady=10); f.pack(fill="x", pady=(0, 8))
            hdr = tk.Frame(f, bg=CARD); hdr.pack(fill="x")
            tk.Label(hdr, text=str(n), font=win.font(10, True), bg=ACC, fg="#fff", width=2).pack(side="left")
            L(hdr, "  " + title, 11, FG, True).pack(side="left")
            if desc:
                L(f, desc, 9, MUTED, wraplength=640).pack(fill="x", pady=(4, 0))
            return f

        base = app.drive_target()
        viewer_ok = bool(base) and os.path.exists(os.path.join(base, "WarbandCalendar", "viewer.html"))
        f1 = step(1, T("Upload the files to Drive"), T("Turn on 'Google Drive sync' above and press 'Save now'. Google Drive for desktop needs about a minute to upload."))
        self.s1 = L(f1, T("✔ The page and data files are in the Drive folder") if viewer_ok else T("✗ No files yet. Press 'Save now' first."),
                    9, OK if viewer_ok else WARN)
        self.s1.pack(fill="x", pady=(4, 0))
        f2 = step(2, T("Open a new Apps Script project"), T("The button below opens a new project in your browser (Google sign-in)."))
        Flat(f2, T("Open script.google.com"), lambda: webbrowser.open(self.GAS_NEW)).pack(anchor="w", pady=(6, 0))
        f3 = step(3, T("Paste the code and save"), T("Delete everything in the editor, paste the code below and save (Ctrl+S)."))
        Flat(f3, T("Copy code"), self.copy_code).pack(anchor="w", pady=(6, 0))
        f4 = step(4, T("Deploy as a web app"),
                  T("Top right 'Deploy' → 'New deployment' → gear icon → 'Web app' → Execute as: 'Me' / Who has access: 'Only myself' → 'Deploy'.\nWhen asked for permission: 'Authorize access' → your account → on 'Google hasn't verified this app' choose 'Advanced' → 'Go to (project name)' → 'Allow'. (It appears because you wrote the script yourself. It only reads Drive files.)"))
        f5 = step(5, T("Paste the web app URL"), T("Copy the URL ending in 'https://script.google.com/macros/s/…/exec', paste it below and save."))
        r = tk.Frame(f5, bg=CARD); r.pack(fill="x", pady=(6, 0))
        self.url_var = tk.StringVar(value=url)
        e = tk.Entry(r, textvariable=self.url_var, font=win.font(10), bg="#0d1020", fg=FG, insertbackground=FG, relief="flat", bd=6)
        e.pack(side="left", fill="x", expand=True)
        Flat(r, T("Save"), self.save_url).pack(side="left", padx=(8, 0))
        self.qr_box = tk.Frame(body, bg=BG); self.qr_box.pack(fill="x")
        if url:
            self._qr(self.qr_box, url)

    def copy_code(self):
        try:
            code = c.gas_code()
        except Exception as exc:
            self.win.toast(T("Couldn't read the code: {0}", exc), NO)
            return
        self.top.clipboard_clear(); self.top.clipboard_append(code)
        self.win.app.cfg.data["gas_ver"] = c.gas_version(code); self.win.app.cfg.save()
        self.win.toast(T("Code copied. Paste it into the Apps Script editor."))

    def save_url(self):
        url = self.url_var.get().strip()
        if not (url.startswith("https://script.google.com/") and "/exec" in url):
            self.win.toast(T("Paste a URL like 'https://script.google.com/macros/s/…/exec'."), WARN)
            return
        self.win.app.cfg.data["gas_url"] = url
        self.win.app.cfg.save()
        self.win.toast(T("Web page URL saved. Scan the QR with your phone and add it to the home screen."))
        for w in self.qr_box.winfo_children():
            w.destroy()
        self._qr(self.qr_box, url)

    def _qr(self, parent, url):
        f = tk.Frame(parent, bg=CARD, padx=14, pady=12); f.pack(fill="x", pady=(4, 0))
        cv = tk.Canvas(f, width=self.win.QR_BOX, height=self.win.QR_BOX, bg=CARD, highlightthickness=0)
        cv.pack(side="left")
        self.win.draw_qr(cv, url)
        side = tk.Frame(f, bg=CARD, padx=14); side.pack(side="left", fill="both", expand=True)
        self.win.label(side, T("Scan with your phone camera"), 11, FG, True).pack(fill="x")
        self.win.label(side, T("Safari's share button → 'Add to Home Screen' makes it work like an app."), 9, MUTED, wraplength=380).pack(fill="x", pady=(4, 8))
        self.win.label(side, self.win.short_url(url, 60), 9, "#9fb0ff").pack(fill="x")
        Flat(side, T("Copy address"), lambda: self.win.copy(url), "ghost").pack(anchor="w", pady=(8, 0))


def run(app, cfg, server_shutdown, minimized=False):
    root = tk.Tk()
    done = {"quit": False}

    def quit_all():
        done["quit"] = True
        try:
            server_shutdown()
        finally:
            root.destroy()
    win = MainWindow(root, app, quit_all, minimized)
    app.shutdown_cb = lambda: win.results.put(quit_all)
    root.mainloop()
