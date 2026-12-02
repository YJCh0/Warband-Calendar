"""Warband Calendar Companion - 데스크톱 창 (tkinter)

브라우저 없이 바로 뜨는 프로그램 창이에요. 모든 기능은 companion.App 을 직접 호출해요.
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
import companion as c

BG, PANEL, CARD, BORDER = "#0b0d14", "#11141f", "#1a2036", "#2a3150"
FG, MUTED, ACC, OK, WARN, NO = "#e8ecf7", "#8a93ad", "#7c8cff", "#4ade80", "#fb923c", "#f87171"


def pick_font():
    fams = set(tkfont.families())
    for name in ("Malgun Gothic", "맑은 고딕", "Noto Sans CJK KR", "NanumGothic", "Apple SD Gothic Neo", "Segoe UI"):
        if name in fams:
            return name
    return "TkDefaultFont"


class Flat(tk.Button):
    """눌렀을 때 반응이 보이는 납작한 버튼"""
    def __init__(self, parent, text, command, kind="main", **kw):
        colors = {"main": ("#5b6cff", "#7280ff", "#fff"), "ghost": ("#222a45", "#2d3760", FG), "danger": ("#7a2e3a", "#963846", "#fff")}
        bg, hover, fg = colors[kind]
        super().__init__(parent, text=text, command=command, bg=bg, fg=fg, activebackground=hover, activeforeground=fg,
                         relief="flat", bd=0, padx=16, pady=7, cursor="hand2", highlightthickness=0, **kw)
        self._bg, self._hover = bg, hover
        self.bind("<Enter>", lambda e: self["state"] == "normal" and self.config(bg=hover))
        self.bind("<Leave>", lambda e: self.config(bg=bg))


class Toggle(tk.Button):
    """켜기/끄기 스위치 (눌러서 바뀜)"""
    def __init__(self, parent, command, **kw):
        super().__init__(parent, relief="flat", bd=0, width=9, pady=5, cursor="hand2", highlightthickness=0, command=self._click, **kw)
        self.on, self.cmd = False, command
        self.set(False)

    def set(self, on):
        self.on = bool(on)
        self.config(text="●  켜짐" if self.on else "○  꺼짐", bg="#3b49c4" if self.on else "#222a45", fg="#fff" if self.on else MUTED,
                    activebackground="#4a58d6" if self.on else "#2d3760", activeforeground="#fff")

    def _click(self):
        self.cmd(not self.on)


class MainWindow:
    def __init__(self, root, app, quit_cb, minimized=False):
        self.root, self.app, self.quit_cb = root, app, quit_cb
        self.F = pick_font()
        root.title("Warband Calendar Companion")
        root.geometry("1280x820")
        root.minsize(1000, 680)
        root.configure(bg=BG)
        self.seq_seen, self.pages, self.navs = 0, {}, {}
        self.url_key = None
        self.msg_after = None
        self.results = queue.Queue()      # 작업 스레드의 결과를 화면 스레드로 안전하게 넘김
        self._errors, self._detect_key = set(), None
        self._build()
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.show("home")
        self.refresh()
        if minimized:
            root.iconify()

    # ------------------------------------------------------------------ 공통 부품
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

    # ------------------------------------------------------------------ 화면 구성
    def _build(self):
        side = tk.Frame(self.root, bg=PANEL, width=224)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        self.label(side, "⚔ Warband Calendar", 12, "#ffb04d", True, bg=PANEL).pack(fill="x", padx=16, pady=(20, 18))
        for key, text in (("home", "🏠  시작하기"), ("cal", "📅  달력"), ("logs", "📊  로그 점수"), ("phone", "📱  모바일 연동"), ("set", "⚙  설정")):
            b = tk.Button(side, text=text, command=lambda k=key: self.show(k), font=self.font(11), anchor="w", relief="flat", bd=0,
                          bg=PANEL, fg=MUTED, activebackground="#232c52", activeforeground=FG, padx=18, pady=10, cursor="hand2", highlightthickness=0)
            b.pack(fill="x", padx=8, pady=2)
            self.navs[key] = b
        self.ver = self.label(side, "", 9, MUTED, bg=PANEL)
        self.ver.pack(side="bottom", fill="x", padx=16, pady=14)
        Flat(side, "⏻  프로그램 종료", self.on_quit, "ghost").pack(side="bottom", fill="x", padx=12, pady=4)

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
        """새 버전 알림 띠 (평소엔 숨김)"""
        self.banner = tk.Frame(right, bg="#1c2a4a", highlightthickness=1, highlightbackground="#3a5ba0")
        inner = tk.Frame(self.banner, bg="#1c2a4a"); inner.pack(fill="x", padx=14, pady=10)
        txt = tk.Frame(inner, bg="#1c2a4a"); txt.pack(side="left", fill="x", expand=True)
        self.bn_title = self.label(txt, "", 11, FG, True, bg="#1c2a4a"); self.bn_title.pack(fill="x")
        self.bn_sub = self.label(txt, "", 9, "#b8c4e6", bg="#1c2a4a", wraplength=620); self.bn_sub.pack(fill="x")
        self.bn_later = Flat(inner, "나중에", self.update_later, "ghost"); self.bn_later.pack(side="right")
        self.bn_notes = Flat(inner, "바뀐 내용", self.update_notes, "ghost"); self.bn_notes.pack(side="right", padx=6)
        self.bn_go = Flat(inner, "지금 업데이트", self.update_go); self.bn_go.pack(side="right", padx=6)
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
            self.bn_title.config(text=f"새 버전 {u.get('latest')} 내려받는 중…{pct}")
            self.bn_sub.config(text="다 받으면 프로그램이 저절로 다시 켜져요. 잠시만 기다려 주세요.", fg="#b8c4e6")
            self.bn_go.config(state="disabled"); self._show_banner(True)
            return
        self.bn_go.config(state="normal")
        if u.get("available") and u.get("latest") != u.get("skip"):
            self.bn_kind = "app"
            self.bn_title.config(text=f"⬆  새 버전이 나왔어요 · {st['version']} → {u['latest']}")
            first = next((ln.strip("-*• ").strip() for ln in (u.get("notes") or "").splitlines()
                          if ln.strip() and not ln.lstrip().startswith("#")), "")
            if job.get("state") == "error":
                self.bn_sub.config(text=f"업데이트하지 못했어요: {job.get('error')}", fg=WARN)
            elif u.get("can_self"):
                self.bn_sub.config(text=(first + " · " if first else "") + "누르면 받아서 바꾸고 다시 켜요. 설정·로그 키는 그대로예요.", fg="#b8c4e6")
            else:
                self.bn_sub.config(text=(first + " · " if first else "") + "다운로드 페이지에서 새 압축 파일을 받아 주세요.", fg="#b8c4e6")
            self.bn_go.config(text="지금 업데이트" if u.get("can_self") else "다운로드 페이지")
            if not self.bn_later.winfo_ismapped():
                self.bn_go.pack_forget()
                self.bn_later.pack(side="right"); self.bn_notes.pack(side="right", padx=6); self.bn_go.pack(side="right", padx=6)
            self._show_banner(True)
        elif a.get("installed") and a.get("needs_update") and a.get("has_source"):
            self.bn_kind = "addon"
            self.bn_title.config(text=f"🎮  게임 애드온도 새 버전이 있어요  ({a.get('version') or '?'} → {a.get('bundled') or '?'})")
            self.bn_sub.config(text="버튼 한 번이면 바뀌어요. 게임이 켜져 있으면 /reload 해 주세요.", fg="#b8c4e6")
            self.bn_go.config(text="애드온 업데이트")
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
        if not messagebox.askyesno("업데이트", f"새 버전({st_u.get('latest')})으로 바꿀까요?\n\n받은 뒤 프로그램이 잠깐 꺼졌다가 다시 켜져요.\n(모바일 연동·자동 동기화도 몇 초 멈춰요)"):
            return
        threading.Thread(target=self.app.apply_update, daemon=True).start()

    def update_notes(self):
        u = self.app.update
        top = tk.Toplevel(self.root); top.title(f"새 버전 {u.get('latest')} 바뀐 내용"); top.configure(bg=BG); top.geometry("560x440")
        t = tk.Text(top, bg=CARD, fg=FG, font=self.font(10), relief="flat", wrap="word", padx=14, pady=12, highlightthickness=0)
        t.pack(fill="both", expand=True, padx=12, pady=(12, 6))
        t.insert("1.0", u.get("notes") or "(적어 둔 내용이 없어요)"); t.config(state="disabled")
        r = tk.Frame(top, bg=BG); r.pack(fill="x", padx=12, pady=(0, 12))
        Flat(r, "GitHub 에서 보기", lambda: webbrowser.open(u.get("page") or c.up.PAGE), "ghost").pack(side="left")
        Flat(r, "닫기", top.destroy, "ghost").pack(side="right")

    def update_later(self):
        v = self.app.update.get("latest")
        self.app.skip_update(v)
        self._show_banner(False)
        self.toast(f"버전 {v} 알림을 숨겼어요. 설정 → 업데이트에서 언제든 받을 수 있어요.", MUTED)

    def check_update_now(self):
        self.upd_check_lbl.config(text="확인하는 중…", fg=MUTED)

        def work():
            info = self.app.check_update(manual=True)

            def done():
                if info.get("available"):
                    self.app.skip_update("")              # 직접 확인했으면 숨겼던 알림도 다시 보여 줌
                    self.toast(f"새 버전({info['latest']})이 있어요. 위쪽 안내에서 업데이트하세요.")
                elif info.get("error"):
                    self.toast(info["error"], WARN)
                else:
                    self.toast(f"지금이 최신 버전이에요 ({c.VERSION}).")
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
                self._fail("달력", exc)

    # --- 달력 (애드온이 저장한 일정을 게임 밖에서 보기)
    def build_cal(self, page):
        self.calpage = gui_calendar.CalendarPage(self, page)

    # --- 시작하기
    def build_home(self, page):
        self.head(page, "시작하기", "위에서부터 차례로 하면 끝나요. 한 번만 하면 돼요.")
        b = self.card(page)
        self.n1 = self.label(b, "① 와우 폴더", 12, FG, True); self.n1.pack(fill="x")
        self.s1 = self.label(b, "", 10, MUTED, wraplength=640); self.s1.pack(fill="x", pady=(4, 8))
        row = tk.Frame(b, bg=CARD); row.pack(fill="x")
        Flat(row, "폴더 선택…", self.pick_folder).pack(side="left")
        self.detect_box = tk.Frame(b, bg=CARD); self.detect_box.pack(fill="x", pady=(6, 0))
        b = self.card(page)
        self.n2 = self.label(b, "② 애드온 설치", 12, FG, True); self.n2.pack(fill="x")
        self.s2 = self.label(b, "", 10, MUTED, wraplength=640); self.s2.pack(fill="x", pady=(4, 8))
        self.inst_btn = Flat(b, "애드온 설치", self.install); self.inst_btn.pack(anchor="w")
        b = self.card(page)
        self.n3 = self.label(b, "③ 게임에서 저장 파일 만들기", 12, FG, True); self.n3.pack(fill="x")
        self.s3 = self.label(b, "", 10, MUTED, wraplength=640); self.s3.pack(fill="x", pady=(4, 0))
        b = self.card(page)
        self.label(b, "④ 로그 점수 (선택)", 12, FG, True).pack(fill="x")
        self.label(b, "Warcraft Logs 점수를 달력에 보여주려면 키를 한 번 등록하세요. 없어도 달력은 다 쓸 수 있어요.", 10, MUTED, wraplength=640).pack(fill="x", pady=(4, 8))
        Flat(b, "로그 점수 설정으로", lambda: self.show("logs"), "ghost").pack(anchor="w")

    # --- 로그 점수
    def build_logs(self, page):
        self.head(page, "로그 점수", "게임에서 로그아웃하거나 /reload 하면 참가자의 점수를 자동으로 받아 와요.")
        b = self.card(page, "Warcraft Logs 연결")
        g = tk.Frame(b, bg=CARD); g.pack(fill="x")
        self.label(g, "클라이언트 ID", 9, MUTED).grid(row=0, column=0, sticky="w")
        self.label(g, "클라이언트 비밀키", 9, MUTED).grid(row=0, column=1, sticky="w", padx=(12, 0))
        self.e_id = tk.Entry(g, font=self.font(10), bg="#0d1020", fg=FG, insertbackground=FG, relief="flat", highlightthickness=1,
                             highlightbackground=BORDER, highlightcolor=ACC)
        self.e_id.grid(row=1, column=0, sticky="ew", ipady=6)
        sec = tk.Frame(g, bg=CARD); sec.grid(row=1, column=1, sticky="ew", padx=(12, 0))
        self.e_sec = tk.Entry(sec, font=self.font(10), show="●", bg="#0d1020", fg=FG, insertbackground=FG, relief="flat", highlightthickness=1,
                              highlightbackground=BORDER, highlightcolor=ACC)
        self.e_sec.pack(side="left", fill="x", expand=True, ipady=6)
        self.show_sec = tk.BooleanVar(value=False)
        tk.Checkbutton(sec, text="보기", variable=self.show_sec, command=lambda: self.e_sec.config(show="" if self.show_sec.get() else "●"),
                       bg=CARD, fg=MUTED, selectcolor=BG, activebackground=CARD, activeforeground=FG, font=self.font(9)).pack(side="left", padx=6)
        g.columnconfigure(0, weight=1); g.columnconfigure(1, weight=1)
        self.sec_note = self.label(b, "", 9, MUTED); self.sec_note.pack(fill="x", pady=(4, 0))
        r = tk.Frame(b, bg=CARD); r.pack(fill="x", pady=(8, 0))
        self.label(r, "지역", 9, MUTED).pack(side="left")
        self.region = tk.StringVar(value="kr")
        for code, name in (("kr", "한국"), ("us", "북미"), ("eu", "유럽"), ("tw", "대만")):
            tk.Radiobutton(r, text=name, value=code, variable=self.region, bg=CARD, fg=FG, selectcolor=BG, activebackground=CARD,
                           activeforeground=FG, font=self.font(10)).pack(side="left", padx=8)
        r = tk.Frame(b, bg=CARD); r.pack(fill="x", pady=(10, 0))
        Flat(r, "저장하고 연결 확인", self.save_creds).pack(side="left")
        self.cmsg = self.label(r, "", 10, MUTED); self.cmsg.pack(side="left", padx=12)
        self.label(b, "키 받는 법: Warcraft Logs 사이트 하단 API → 클라이언트 관리 → Create Client (V2). 나온 ID와 비밀키를 위에 붙여넣기.", 9, MUTED,
                   wraplength=640).pack(fill="x", pady=(8, 0))
        b = self.card(page)
        r = tk.Frame(b, bg=CARD); r.pack(fill="x")
        t = tk.Frame(r, bg=CARD); t.pack(side="left", fill="x", expand=True)
        self.label(t, "자동 동기화", 11, FG, True).pack(fill="x")
        self.label(t, "저장 파일이 바뀌면(로그아웃·/reload) 알아서 점수를 받아요", 9, MUTED).pack(fill="x")
        self.t_auto = Toggle(r, self.set_auto); self.t_auto.pack(side="right")
        r = tk.Frame(b, bg=CARD); r.pack(fill="x", pady=(10, 0))
        self.sync_btn = Flat(r, "지금 동기화", self.sync_now); self.sync_btn.pack(side="left")
        self.lastsync = self.label(r, "", 10, MUTED); self.lastsync.pack(side="left", padx=12)
        b = self.card(page, "진행 기록")
        wrap = tk.Frame(b, bg="#080a12"); wrap.pack(fill="both", expand=True)
        self.term = tk.Text(wrap, height=9, bg="#080a12", fg="#b9c3e6", relief="flat", font=("Consolas", 9), wrap="word", state="disabled",
                            insertbackground=FG, padx=8, pady=6)
        sb = tk.Scrollbar(wrap, command=self.term.yview); self.term.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y"); self.term.pack(side="left", fill="both", expand=True)

    # --- 모바일 연동
    QR_BOX = 160          # QR 칸 크기(픽셀). 주소 길이와 상관없이 두 칸이 항상 같은 크기예요.

    def build_phone(self, page):
        self.head(page, "모바일 연동", "휴대폰에서 일정과 공대원 응답을 확인하는 방법을 설정해요. PC가 꺼져 있을 땐 Google Drive, 켜져 있을 땐 실시간 연결을 써요.")
        # Google Drive: PC가 꺼져 있어도 보기
        dc = self.card(page, None, pad=14)
        top = tk.Frame(dc, bg=CARD); top.pack(fill="x")
        self.label(top, "Google Drive 동기화", 12, FG, True).pack(side="left")
        self.label(top, "  PC 전원과 관계없이 열람", 9, OK).pack(side="left", pady=(3, 0))
        self.t_drive = Toggle(top, self.set_drive); self.t_drive.pack(side="right")
        self.drive_sub = self.label(dc, "", 9, MUTED, wraplength=640)
        self.drive_sub.pack(fill="x", pady=(6, 0))
        self.drive_state = self.label(dc, "", 9, MUTED, wraplength=640)
        self.drive_state.pack(fill="x", pady=(2, 8))
        row = tk.Frame(dc, bg=CARD); row.pack(fill="x")
        Flat(row, "지금 저장", self.export_now).pack(side="left")
        Flat(row, "폴더 바꾸기", self.pick_drive, "ghost").pack(side="left", padx=8)
        Flat(row, "폴더 열기", self.open_drive, "ghost").pack(side="left")
        self.t_pdf = Toggle(row, self.set_pdf); self.t_pdf.pack(side="right")
        self.label(row, "오프라인 PDF 함께 저장", 9, MUTED).pack(side="right", padx=(0, 8))
        # 모바일 웹 페이지 (구글 앱스 스크립트, 주소 고정)
        gas = tk.Frame(dc, bg="#141a30", padx=12, pady=8); gas.pack(fill="x", pady=(10, 0))
        self.label(gas, "모바일 웹 페이지", 10, FG, True, bg="#141a30").pack(side="left")
        self.gas_lbl = self.label(gas, "", 9, MUTED, bg="#141a30")
        self.gas_lbl.pack(side="left", padx=(10, 0))
        self.gas_btn = Flat(gas, "만들기 (처음 한 번)", self.open_gas_setup)
        self.gas_btn.pack(side="right")
        self.gas_qr = Flat(gas, "QR · 주소", self.show_gas_qr, "ghost")
        self.label(page, "실시간 연결 (PC 실행 중)", 11, FG, True).pack(fill="x", pady=(4, 6))
        self.qr_area = tk.Frame(page, bg=BG)
        self.qr_area.pack(fill="x")
        self.qr_area.columnconfigure(0, weight=1, uniform="qr")
        self.qr_area.columnconfigure(1, weight=1, uniform="qr")
        self.qr_cards = {}
        specs = (("in", "로컬 네트워크", "같은 Wi-Fi · 별도 설정 없이 접속"),
                 ("out", "외부 네트워크", "LTE·외부 Wi-Fi · 보안 터널로 접속"))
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
            btn = Flat(inner, "주소 복사", lambda k=kind: self.copy_card(k), "ghost")
            btn.pack(fill="x")
            note = self.label(inner, "", 9, MUTED, wraplength=440)
            note.pack(fill="x", pady=(8, 0))
            card.update(canvas=cv, url=url, btn=btn, note=note, value=None)
            self.qr_cards[kind] = card
        self.tun_note = self.qr_cards["out"]["note"]
        self.qr_cards["in"]["note"].config(text="처음에 Windows 방화벽 창이 뜨면 '개인 네트워크'를 허용하세요.")

    # --- 설정
    def build_set(self, page):
        self.head(page, "설정", "프로그램 동작과 저장 위치예요.")
        b = self.card(page)
        r = tk.Frame(b, bg=CARD); r.pack(fill="x")
        t = tk.Frame(r, bg=CARD); t.pack(side="left", fill="x", expand=True)
        self.label(t, "컴퓨터를 켤 때 자동 실행", 11, FG, True).pack(fill="x")
        self.as_sub = self.label(t, "작은 창으로 시작해서 로그 점수를 계속 최신으로 유지해요 (Windows)", 9, MUTED); self.as_sub.pack(fill="x")
        self.t_as = Toggle(r, self.set_autostart); self.t_as.pack(side="right")
        b = self.card(page)
        r = tk.Frame(b, bg=CARD); r.pack(fill="x")
        t = tk.Frame(r, bg=CARD); t.pack(side="left", fill="x", expand=True)
        self.label(t, "업데이트", 11, FG, True).pack(fill="x")
        self.upd_check_lbl = self.label(t, "", 9, MUTED, wraplength=520); self.upd_check_lbl.pack(fill="x")
        self.t_upd = Toggle(r, self.set_update_check); self.t_upd.pack(side="right")
        r3 = tk.Frame(b, bg=CARD); r3.pack(fill="x", pady=(8, 0))
        Flat(r3, "지금 확인", self.check_update_now, "ghost").pack(side="left")
        Flat(r3, "다운로드 페이지", lambda: webbrowser.open(c.up.PAGE), "ghost").pack(side="left", padx=8)
        self.label(r3, "켜 두면 프로그램을 켤 때와 6시간마다 새 버전을 확인해요", 9, MUTED).pack(side="left", padx=4)
        b = self.card(page, "정보")
        self.cfgpath = self.label(b, "", 9, MUTED, wraplength=640); self.cfgpath.pack(fill="x")
        self.label(b, "비밀키는 Windows 보호 기능(DPAPI)으로 암호화해서 저장돼요. 이 PC의 이 Windows 계정에서만 읽을 수 있어요.", 9, MUTED, wraplength=640).pack(fill="x", pady=(6, 8))
        r2 = tk.Frame(b, bg=CARD); r2.pack(fill="x")
        Flat(r2, "설정 폴더 열기", self.open_folder, "ghost").pack(side="left")
        Flat(r2, "진단 정보 복사", self.copy_diagnostics, "ghost").pack(side="left", padx=8)
        self.label(b, "이 창을 닫으면 모바일 연동와 자동 동기화도 멈춰요. (창을 닫을 때 최소화를 고를 수도 있어요)", 9, MUTED, wraplength=640).pack(fill="x", pady=(10, 0))

    # ------------------------------------------------------------------ 동작
    def pick_folder(self):
        path = filedialog.askdirectory(title="와우 설치 폴더를 골라 주세요 (World of Warcraft)")
        if path:
            self.use_folder(path)

    def use_folder(self, path):
        n = c.normalize_wow_dir(path)
        if not n:
            self.toast("그 폴더에서 와우(_retail_)를 찾지 못했어요. 'World of Warcraft' 폴더를 골라 주세요.", NO)
            return
        self.app.cfg.data["wow_dir"] = n
        self.app.cfg.save(); self.app.refresh_engine()
        self.app.log(f"와우 폴더: {n}")
        self.toast("와우 폴더를 저장했어요")
        self.refresh()

    def install(self):
        try:
            dst = c.install_addon(self.app.cfg.data["wow_dir"])
            self.app.log(f"애드온을 설치했어요: {dst}")
            self.toast("설치했어요. 게임에서 /reload 하거나 다시 접속하세요.")
        except Exception as exc:
            self.toast(f"설치하지 못했어요: {exc}", NO)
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
        self.cmsg.config(text="저장했어요 · 연결 확인 중…", fg=MUTED)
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
            self.toast("동기화를 시작했어요")
        self.refresh()

    def set_tunnel(self, on):
        try:
            res = self.app.set_tunnel(on)
        except Exception as exc:
            res = {"ok": False, "msg": f"터널을 켜지 못했어요: {exc}"}
        self.t_tun.set(bool(self.app.tunnel))
        if not res.get("ok"):
            self.toast(res.get("msg", ""), WARN)
        elif on:
            self.toast("터널을 시작했어요. 주소가 만들어질 때까지 몇 초 걸려요.")

    # --- Google Drive
    def set_drive(self, on):
        try:
            self.app.set_drive(on=on)
            self.t_drive.set(on)
            if on:
                self.toast("Google Drive로 응답 현황을 저장해요. 처음 한 번 바로 만들어요.")
        except Exception as exc:
            self.toast(f"설정을 바꾸지 못했어요: {exc}", NO)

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
        self.toast("응답 현황 PDF 를 만드는 중이에요…", MUTED)

        def work():
            res = self.app.export_report("수동")
            self.results.put(lambda: self.toast(res["msg"], OK if res["ok"] else NO))
        threading.Thread(target=work, daemon=True).start()

    def pick_drive(self):
        path = filedialog.askdirectory(title="Google Drive 폴더를 골라 주세요 (예: G:\\내 드라이브)")
        if path:
            self.app.set_drive(folder=os.path.normpath(path))
            self.toast("폴더를 바꿨어요: " + os.path.normpath(path))

    def open_drive(self):
        base = self.app.drive_target()
        folder = os.path.join(base, "WarbandCalendar") if base else ""
        if not folder or not os.path.isdir(folder):
            folder = base
        if not folder:
            self.toast("Google Drive 폴더를 찾지 못했어요.", WARN)
            return
        try:
            if os.name == "nt":
                os.startfile(folder)
            else:
                subprocess.Popen(["xdg-open", folder])
        except Exception as exc:
            self.toast(f"폴더를 열지 못했어요: {exc}", NO)

    def set_autostart(self, on):
        try:
            c.set_autostart(on)
            self.t_as.set(on)
            self.toast("컴퓨터를 켤 때 자동 실행하도록 등록했어요" if on else "자동 실행을 해제했어요")
        except Exception as exc:
            self.toast(f"자동 실행을 바꾸지 못했어요: {exc}", NO)
            self.app.log(f"! 자동 실행 설정 오류: {exc}")

    def open_folder(self):
        folder = os.path.dirname(self.app.cfg.path)
        try:
            os.startfile(folder)                      # Windows
        except AttributeError:
            import subprocess
            subprocess.Popen(["xdg-open", folder])

    def on_quit(self):
        if messagebox.askyesno("종료", "프로그램을 종료할까요?\n(모바일 연동와 자동 동기화도 멈춰요)"):
            self.quit_cb()

    def on_close(self):
        ans = messagebox.askyesnocancel("창 닫기", "프로그램을 완전히 종료할까요?\n\n예 = 종료\n아니오 = 작게 줄여 두고 계속 실행\n취소 = 돌아가기")
        if ans is True:
            self.quit_cb()
        elif ans is False:
            self.root.iconify()

    # ------------------------------------------------------------------ 주기적 갱신
    def ago(self, ts):
        if not ts:
            return ""
        m = int((time.time() - ts) / 60)
        return "방금 전" if m < 1 else f"{m}분 전" if m < 60 else f"{m // 60}시간 전" if m < 1440 else f"{m // 1440}일 전"

    def draw_qr(self, cv, url):
        """정해진 크기의 칸 안에 QR 을 가운데 맞춰 그림 (주소가 길어도 칸 크기는 그대로)"""
        size = self.QR_BOX
        cv.delete("all")
        if not url:
            return False
        try:
            import qrcode
        except ImportError:
            cv.config(bg=CARD)
            cv.create_text(size / 2, size / 2, text="QR을 보려면\n'pip install qrcode' 가\n필요해요",
                           fill=WARN, font=self.font(10), justify="center")
            return False
        qr = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
        qr.add_data(url); qr.make(fit=True)
        m = qr.get_matrix()
        n = len(m)
        quiet = 14                                   # 흰 여백 (카메라가 잘 읽도록)
        cell = max(2, (size - quiet * 2) // n)
        off = (size - cell * n) // 2
        cv.config(bg="#ffffff")
        for y, row in enumerate(m):                  # 같은 줄의 검은 칸은 한 번에 그려서 가볍게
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
        """긴 주소는 가운데를 줄여서 한 줄에 보이게"""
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
                msg = "주소를 만드는 중이에요…\n몇 초만 기다려 주세요" if (kind == "out" and tun_on) else \
                      "오른쪽 위 스위치를 켜면\n여기에 QR 이 나타나요" if kind == "out" else "주소를 찾는 중이에요…"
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
        self.toast("주소를 복사했어요")

    # ------------------------------------------------------------------ 화면 갱신 (부분마다 따로 보호)
    def _fail(self, name, exc):
        """한 부분의 오류가 다른 화면 갱신을 막지 않게: 기록 + 아래쪽 빨간 안내"""
        key = (name, str(exc))
        if key not in self._errors:
            self._errors.add(key)
            self.app.log(f"! 화면 갱신 오류({name}): {exc.__class__.__name__}: {exc}")
            try:
                c.log_crash()
            except Exception:
                pass
        self.err.config(text=f"⚠ 화면 일부를 갱신하지 못했어요({name}). 설정 → '진단 정보 복사'로 내용을 알려 주세요.")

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
        self.ver.config(text=f"버전 {st['version']}")
        self.n1.config(text=("✔ " if w["valid"] else "① ") + "와우 폴더", fg=OK if w["valid"] else FG)
        self.s1.config(text=f"찾았어요: {cfg['wow_dir']}" if w["valid"] else "폴더를 골라 주세요. 아래에서 자동으로 찾은 폴더를 누르거나 '폴더 선택…'을 누르세요.")
        key = (w["valid"], tuple(w["detected"]))
        if key != self._detect_key:                       # 목록이 바뀔 때만 다시 그림
            self._detect_key = key
            for ch in self.detect_box.winfo_children():
                ch.destroy()
            if not w["valid"]:
                for p in w["detected"]:
                    Flat(self.detect_box, p, lambda path=p: self.use_folder(path), "ghost").pack(anchor="w", pady=2)
        ok2 = a["installed"] and not a["needs_update"]
        self.n2.config(text=("✔ " if ok2 else "② ") + "애드온 설치", fg=OK if ok2 else FG)
        if not w["valid"]:
            self.s2.config(text="먼저 ①을 끝내 주세요.")
        elif a["installed"]:
            self.s2.config(text=("새 버전이 있어요." if a["needs_update"] else "최신 버전이 설치돼 있어요.") + (f" (버전 {a['version']})" if a["version"] else ""))
        else:
            self.s2.config(text="아직 설치되지 않았어요. 게임이 켜져 있어도 설치할 수 있어요.")
        self.inst_btn.config(text="업데이트" if a["needs_update"] else ("다시 설치" if a["installed"] else "애드온 설치"),
                             state="normal" if w["valid"] and a["has_source"] else "disabled")
        self.n3.config(text=("✔ " if sv["found"] else "③ ") + "게임에서 저장 파일 만들기", fg=OK if sv["found"] else FG)
        self.s3.config(text=f"저장 파일을 찾았어요 · 마지막 갱신 {self.ago(sv['mtime'])}. 일정을 더 모으려면 다른 캐릭터로도 접속해 보세요." if sv["found"]
                       else "게임에서 애드온을 켠 캐릭터로 접속한 뒤 로그아웃(또는 /reload)하면 저장 파일이 만들어져요. 이 창이 자동으로 확인해요.")

    def upd_logs(self, st):
        cfg = st["config"]
        if not self.e_id.get() and cfg["client_id"] and self.root.focus_get() is not self.e_id:
            self.e_id.insert(0, cfg["client_id"])
            self.region.set(cfg["region"])
        note = "비밀키가 저장돼 있어요 (보호됨). 바꾸려면 새로 입력하세요." if cfg["has_secret"] else "비밀키를 입력해 주세요."
        if self.app.cfg.secret_error:
            note = "다른 PC에서 옮겨 온 설정이라 비밀키를 읽을 수 없어요. 다시 입력해 주세요."
        self.sec_note.config(text=note, fg=OK if cfg["has_secret"] else MUTED)
        self.t_auto.set(cfg["auto_sync"])
        last = st["sync"]["last"]
        running = st["sync"]["running"]
        self.sync_btn.config(state="disabled" if running else "normal", text="동기화 중…" if running else "지금 동기화")
        if last["time"]:
            txt = ("✔ " if last["ok"] else "⚠ ") + f"{self.ago(last['time'])} · {last['msg']}"
        else:
            txt = "아직 안 했어요"
        if st["scores"]["count"]:
            txt += f"   |   점수 {st['scores']['count']}명 저장됨"
        self.lastsync.config(text=txt)

    def upd_phone(self, st):
        dv = st.get("drive") or {}
        self.t_drive.set(dv.get("on"))
        tgt = dv.get("target") or ""
        if tgt:
            self.drive_sub.config(text=f"저장 위치: {os.path.join(tgt, 'WarbandCalendar', c.REPORT_NAME)}"
                                       + ("" if dv.get("dir") else "  (자동으로 찾음)"), fg=MUTED)
        else:
            self.drive_sub.config(text="Google Drive 폴더를 찾지 못했어요. PC용 Google Drive 를 설치·로그인하거나 '폴더 바꾸기'로 골라 주세요.", fg=WARN)
        last = dv.get("last") or {}
        if last.get("time"):
            when = time.strftime("%m/%d %H:%M", time.localtime(last["time"]))
            self.drive_state.config(text=(f"마지막 저장 {when} · {last.get('msg', '')}" if last.get("ok")
                                          else f"마지막 시도 {when} · {last.get('msg', '')}"), fg=OK if last.get("ok") else NO)
        else:
            self.drive_state.config(text="아직 저장한 적이 없어요." if dv.get("on") else "꺼져 있어요. 오른쪽 스위치로 켜세요.", fg=MUTED)
        self.t_pdf.set(dv.get("pdf", True))
        gurl = dv.get("gas_url") or ""
        g = st.get("gas") or {}
        if gurl and g.get("bundled", 0) > max(g.get("need", 0), 1):
            self.gas_lbl.config(text="모바일 웹 페이지 코드가 새로 바뀌었어요 · '다시 설정'에서 코드를 새로 붙여 넣어 주세요", fg=WARN)
            self.gas_btn.config(text="다시 설정")
            if not self.gas_qr.winfo_ismapped():
                self.gas_qr.pack(side="right", padx=(0, 8))
        elif gurl:
            self.gas_lbl.config(text="만들어 둠 · 휴대폰 홈 화면 아이콘으로 열어요", fg=OK)
            self.gas_btn.config(text="다시 설정")
            if not self.gas_qr.winfo_ismapped():
                self.gas_qr.pack(side="right", padx=(0, 8))
        else:
            self.gas_lbl.config(text="PC가 꺼져 있어도 모바일 화면 그대로 · 주소가 바뀌지 않아요", fg=MUTED)
            self.gas_btn.config(text="만들기 (처음 한 번)")
            self.gas_qr.pack_forget()
        urls = st["server"]["urls"]
        key = repr([(u["name"], u["url"]) for u in urls]) + repr(st["tunnel"]["on"])
        if key != self.url_key:
            self.url_key = key
            self.render_qr(urls)
        self.t_tun.set(st["tunnel"]["on"])
        if st["tunnel"]["installed"]:
            self.tun_note.config(text="주소는 켤 때마다 바뀌어요. 바뀌면 QR을 다시 찍어 주세요.", fg=MUTED)
        else:
            self.tun_note.config(text="cloudflared 설치가 필요해요. 명령 프롬프트에서 한 번 실행:  winget install --id Cloudflare.cloudflared", fg=WARN)

    def upd_set(self, st):
        self.t_as.set(st["autostart"])
        if os.name != "nt":
            self.as_sub.config(text="시작 프로그램 등록은 Windows 에서만 지원해요.")
        self.cfgpath.config(text=f"설정 파일: {st['config_path']}")
        u = st.get("update") or {}
        self.t_upd.set(u.get("on", True))
        when = time.strftime("%m/%d %H:%M", time.localtime(u["checked"])) if u.get("checked") else None
        if u.get("available"):
            txt, col = f"지금 {st['version']} · 새 버전({u['latest']})이 있어요", OK
        elif u.get("error"):
            txt, col = f"지금 {st['version']} · {u['error']}", MUTED
        elif when:
            txt, col = f"지금 {st['version']} · 최신이에요 (확인 {when})", MUTED
        else:
            txt, col = f"지금 {st['version']}", MUTED
        if self.upd_check_lbl.cget("text") != "확인하는 중…" or u.get("checked"):
            self.upd_check_lbl.config(text=txt, fg=col)

    def refresh(self):
        try:
            while True:                                 # 작업 스레드가 남긴 결과 처리
                self.results.get_nowait()()
        except queue.Empty:
            pass
        except Exception as exc:
            self._fail("작업 결과", exc)
        try:
            self.update_log()                           # 진행 기록은 상태 계산과 무관하게 항상 먼저
        except Exception as exc:
            self._fail("진행 기록", exc)
        try:
            st = self.app.status()
        except Exception as exc:
            self._fail("상태", exc)
            st = None
        if st:
            ok = True
            for name, fn in (("알림", self.upd_banner), ("시작하기", self.upd_home), ("로그 점수", self.upd_logs), ("모바일 연동", self.upd_phone), ("설정", self.upd_set)):
                try:
                    fn(st)
                except Exception as exc:
                    ok = False
                    self._fail(name, exc)
            if ok:
                self.err.config(text="")
        if getattr(self, "current", None) == "cal":
            try:
                self.calpage.refresh()                  # 저장 파일이 바뀌었을 때만 다시 그림
            except Exception as exc:
                self._fail("달력", exc)
        try:
            self.update_log()                           # 위 단계에서 생긴 오류 기록도 바로 보이게
        except Exception:
            pass
        self.root.after(1500, self.refresh)

    def copy_diagnostics(self):
        text = self.app.diagnostics()
        self.root.clipboard_clear(); self.root.clipboard_append(text)
        self.toast("진단 정보를 복사했어요. 문제를 알려 주실 때 붙여넣어 주세요.")


class GasSetup:
    """모바일 웹 페이지(구글 앱스 스크립트) 만들기 안내 창"""
    GAS_NEW = "https://script.google.com/home/projects/create"

    def __init__(self, win, show_only=False):
        self.win = win
        app = win.app
        t = self.top = tk.Toplevel(win.root)
        t.title("모바일 웹 페이지 만들기")
        t.configure(bg=BG)
        t.geometry("720x760")
        t.transient(win.root)
        L = win.label
        body = tk.Frame(t, bg=BG, padx=22, pady=18); body.pack(fill="both", expand=True)
        url = app.cfg.data.get("gas_url") or ""
        if show_only and url:
            L(body, "모바일 웹 페이지", 16, FG, True).pack(fill="x")
            L(body, "휴대폰 카메라로 찍어서 열고, 사파리 공유 버튼 → '홈 화면에 추가'를 누르세요. 주소는 바뀌지 않아요.", 10, MUTED, wraplength=660).pack(fill="x", pady=(4, 12))
            self._qr(body, url)
            return
        L(body, "모바일 웹 페이지 만들기", 16, FG, True).pack(fill="x")
        L(body, "구글 계정에 나만 볼 수 있는 페이지를 하나 만들어요. 드라이브에 올라간 일정을 읽어서 모바일 화면 그대로 보여 줘요. "
                "PC가 꺼져 있어도 열리고, 주소가 바뀌지 않아요. 처음 한 번만 하면 돼요 (5~10분).", 10, MUTED, wraplength=660).pack(fill="x", pady=(4, 12))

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
        f1 = step(1, "드라이브에 파일 올리기", "위의 'Google Drive 동기화'를 켜고 '지금 저장'을 눌러요. PC용 Google Drive 가 올리는 데 1분쯤 걸려요.")
        self.s1 = L(f1, "✔ 드라이브 폴더에 화면·데이터 파일이 있어요" if viewer_ok else "✗ 아직 파일이 없어요. 먼저 '지금 저장'을 눌러 주세요.",
                    9, OK if viewer_ok else WARN)
        self.s1.pack(fill="x", pady=(4, 0))
        f2 = step(2, "앱스 스크립트 새 프로젝트 열기", "아래 버튼을 누르면 브라우저에서 새 프로젝트가 열려요 (구글 로그인).")
        Flat(f2, "script.google.com 열기", lambda: webbrowser.open(self.GAS_NEW)).pack(anchor="w", pady=(6, 0))
        f3 = step(3, "코드 붙여 넣고 저장", "편집기에 있는 내용을 모두 지우고 아래 코드를 붙여 넣은 뒤 저장(Ctrl+S)해요.")
        Flat(f3, "코드 복사", self.copy_code).pack(anchor="w", pady=(6, 0))
        f4 = step(4, "웹 앱으로 배포",
                  "오른쪽 위 '배포' → '새 배포' → 톱니바퀴 → '웹 앱' 선택 → 실행 사용자: '나' / 액세스 권한이 있는 사용자: '나만' → '배포'.\n"
                  "권한을 물으면 '액세스 승인' → 내 계정 → 'Google에서 확인하지 않은 앱' 화면이 나오면 '고급' → '(프로젝트 이름)(으)로 이동' → '허용'. "
                  "(내가 만든 스크립트라서 나오는 안내예요. 드라이브 파일을 읽는 권한만 써요.)")
        f5 = step(5, "나온 웹 앱 주소 붙여 넣기", "'https://script.google.com/macros/s/…/exec' 로 끝나는 주소를 복사해 아래에 붙여 넣고 저장해요.")
        r = tk.Frame(f5, bg=CARD); r.pack(fill="x", pady=(6, 0))
        self.url_var = tk.StringVar(value=url)
        e = tk.Entry(r, textvariable=self.url_var, font=win.font(10), bg="#0d1020", fg=FG, insertbackground=FG, relief="flat", bd=6)
        e.pack(side="left", fill="x", expand=True)
        Flat(r, "저장", self.save_url).pack(side="left", padx=(8, 0))
        self.qr_box = tk.Frame(body, bg=BG); self.qr_box.pack(fill="x")
        if url:
            self._qr(self.qr_box, url)

    def copy_code(self):
        try:
            code = c.gas_code()
        except Exception as exc:
            self.win.toast(f"코드를 읽지 못했어요: {exc}", NO)
            return
        self.top.clipboard_clear(); self.top.clipboard_append(code)
        self.win.app.cfg.data["gas_ver"] = c.gas_version(code); self.win.app.cfg.save()
        self.win.toast("코드를 복사했어요. 앱스 스크립트 편집기에 붙여 넣으세요.")

    def save_url(self):
        url = self.url_var.get().strip()
        if not (url.startswith("https://script.google.com/") and "/exec" in url):
            self.win.toast("'https://script.google.com/macros/s/…/exec' 형태의 주소를 붙여 넣어 주세요.", WARN)
            return
        self.win.app.cfg.data["gas_url"] = url
        self.win.app.cfg.save()
        self.win.toast("모바일 웹 페이지 주소를 저장했어요. QR을 휴대폰으로 찍어 홈 화면에 추가하세요.")
        for w in self.qr_box.winfo_children():
            w.destroy()
        self._qr(self.qr_box, url)

    def _qr(self, parent, url):
        f = tk.Frame(parent, bg=CARD, padx=14, pady=12); f.pack(fill="x", pady=(4, 0))
        cv = tk.Canvas(f, width=self.win.QR_BOX, height=self.win.QR_BOX, bg=CARD, highlightthickness=0)
        cv.pack(side="left")
        self.win.draw_qr(cv, url)
        side = tk.Frame(f, bg=CARD, padx=14); side.pack(side="left", fill="both", expand=True)
        self.win.label(side, "휴대폰 카메라로 찍어서 열기", 11, FG, True).pack(fill="x")
        self.win.label(side, "사파리 공유 버튼 → '홈 화면에 추가'를 누르면 앱처럼 쓸 수 있어요.", 9, MUTED, wraplength=380).pack(fill="x", pady=(4, 8))
        self.win.label(side, self.win.short_url(url, 60), 9, "#9fb0ff").pack(fill="x")
        Flat(side, "주소 복사", lambda: self.win.copy(url), "ghost").pack(anchor="w", pady=(8, 0))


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
