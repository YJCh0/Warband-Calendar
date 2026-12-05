"""Draws the mock frame tree to a PNG: a rough preview (not the real game look) for spotting overlaps.
Mock textures are drawn opaque, so translucent things look stronger than in game."""
import os
import re
from PIL import Image, ImageDraw, ImageFont

# a bold font with Korean glyphs: Noto CJK (Linux) or Malgun Gothic (Windows); (path, ttc index)
FONT_CANDIDATES = [("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 1),
                   (r"C:\Windows\Fonts\malgunbd.ttf", 0), (r"C:\Windows\Fonts\malgun.ttf", 0),
                   ("/System/Library/Fonts/AppleSDGothicNeo.ttc", 0)]
_fonts = {}


def font(size):
    if size not in _fonts:
        for path, idx in FONT_CANDIDATES:
            if os.path.exists(path):
                _fonts[size] = ImageFont.truetype(path, max(6, int(size)), index=idx)
                break
        else:
            _fonts[size] = ImageFont.load_default()
    return _fonts[size]


def g(o, k, d=None):
    v = o[k]
    return d if v is None else v


POINTS = {
    "TOPLEFT": (0, 0), "TOP": (.5, 0), "TOPRIGHT": (1, 0), "LEFT": (0, .5), "CENTER": (.5, .5),
    "RIGHT": (1, .5), "BOTTOMLEFT": (0, 1), "BOTTOM": (.5, 1), "BOTTOMRIGHT": (1, 1),
}


class R:
    def __init__(self, L, root, origin=(0, 0)):
        self.L, self.root, self.cache = L, root, {}
        self.origin = origin
        self.same = L.eval('rawequal')
        self.tostr = L.eval('function(x) return tostring(x) end')

    def text_size(self, o):
        t = strip(g(o, "_text", ""))
        f = font(g(o, "_fsize", 12))
        w = f.getlength(t.split("\n")[0]) if t else 0
        return w, g(o, "_fsize", 12) * 1.25 * max(1, t.count("\n") + 1)

    def rect(self, o):
        key = id(o)
        oid = self.tostr(o)
        if oid in self.cache:
            return self.cache[oid]
        self.cache[oid] = (0, 0, 0, 0)
        if self.same(o, self.root):
            r = (self.origin[0], self.origin[1], self.origin[0] + o._w, self.origin[1] + o._h)
            self.cache[oid] = r
            return r
        kind = o._kind
        w = o._w if o._wset else None
        h = o._h if o._hset else None
        if kind == "FontString":
            tw, th = self.text_size(o)
            if w is None: w = tw
            if h is None: h = th
        allr = o._all
        if allr is not None:
            r = self.rect(allr)
            self.cache[oid] = r
            return r
        pts = o._points
        n = len(list(pts.values())) if pts else 0
        par = o._parent
        if n == 0:
            r = self.rect(par) if par is not None else (0, 0, 0, 0)
            if par is not None and par._scrollParent is not None:
                pass
            self.cache[oid] = r
            return r
        L = T = Rr = B = None
        for i in range(1, n + 1):
            p = pts[i]
            rel = p.rel if p.rel is not None else par
            rr = self.rect(rel)
            # 스크롤 자식이면 스크롤 위치만큼 올림
            fx, fy = POINTS.get(p.relPoint, (0, 0))
            ax = rr[0] + (rr[2] - rr[0]) * fx + (p.x or 0)
            ay = rr[1] + (rr[3] - rr[1]) * fy - (p.y or 0)
            px, py = POINTS.get(p.point, (0, 0))
            if px == 0: L = ax
            elif px == 1: Rr = ax
            else: cx = ax; L = L if L is not None else None; self._cx = ax
            if py == 0: T = ay
            elif py == 1: B = ay
            else: self._cy = ay
            if px == .5:
                L = ax - (w or 0) / 2
            if py == .5:
                T = ay - (h or 0) / 2
        if L is None and Rr is not None: L = Rr - (w or 0)
        if Rr is None: Rr = (L or 0) + (w or 0)
        if T is None and B is not None: T = B - (h or 0)
        if B is None: B = (T or 0) + (h or 0)
        r = (L or 0, T or 0, Rr, B)
        # 스크롤 프레임 자식
        if par is not None and par._scrollParent is not None and par is not o:
            pass
        self.cache[oid] = r
        return r

    def visible(self, o):
        x = o
        while x is not None:
            if not x._shown:
                return False
            if self.same(x, self.root):
                return True
            x = x._parent
        return False


def strip(t):
    return re.sub(r"\|c[0-9a-fA-F]{8}|\|r", "", t or "")


def runs(t, default):
    out, col = [], default
    pos = 0
    for m in re.finditer(r"\|c([0-9a-fA-F]{8})|\|r", t):
        if m.start() > pos:
            out.append((t[pos:m.start()], col))
        col = ("#" + m.group(1)[2:]) if m.group(1) else default
        pos = m.end()
    if pos < len(t):
        out.append((t[pos:], col))
    return out


def draw(L, frames, root, path, scale=1):
    W, H = int(root._w) + 40, int(root._h) + 40
    img = Image.new("RGB", (W, H), "#202020")
    d = ImageDraw.Draw(img, "RGBA")
    R_ = R(L, root, (20, 20))
    # 스크롤 프레임: 자식 콘텐츠의 위치 = 스크롤 프레임 위치 - 스크롤
    clips = {}
    allf = [frames[i] for i in sorted(frames.keys())]
    for o in allf:
        sc = o._scrollChild
        if sc is not None:
            r = R_.rect(o)
            oid = L.eval("function(x) return tostring(x) end")(sc)
            v = o._vscroll or 0
            R_.cache[oid] = (r[0], r[1] - v, r[0] + (sc._w or 0), r[1] - v + (sc._h or 0))
    def under_scroll(o):
        x = o._parent
        while x is not None:
            if x._scrollParent is not None:
                return R_.rect(x._scrollParent)
            x = x._parent
        return None
    d.rectangle([20, 20, 20 + root._w, 20 + root._h], fill="#08080c", outline="#5a4a20", width=3)
    order = {"BACKGROUND": 0, "BORDER": 1, "ARTWORK": 2, "OVERLAY": 3}
    texs = [o for o in allf if o._kind == "Texture" and o._color is not None and R_.visible(o)]
    for o in texs:
        r = R_.rect(o)
        clip = under_scroll(o)
        if clip:
            r = (max(r[0], clip[0]), max(r[1], clip[1]), min(r[2], clip[2]), min(r[3], clip[3]))
            if r[2] <= r[0] or r[3] <= r[1]: continue
        c = o._color
        d.rectangle([r[0], r[1], r[2] - 1, r[3] - 1], fill=(int(c[1]*255), int(c[2]*255), int(c[3]*255), int((c[4] or 1)*255)))
    for o in allf:
        if o._kind == "Button" and o._template == "UIPanelButtonTemplate" and R_.visible(o):
            r = R_.rect(o)
            d.rounded_rectangle([r[0], r[1], r[2] - 1, r[3] - 1], 3, fill="#6b1010", outline="#c9a030")
    for o in allf:
        if o._kind != "FontString" or not R_.visible(o):
            continue
        t = o._text or ""
        if not t:
            continue
        r = R_.rect(o)
        clip = under_scroll(o)
        if clip and (r[1] < clip[1] - 1 or r[3] > clip[3] + 1):
            continue
        size = o._fsize or 12
        f = font(size)
        tc = o._tcolor
        default = "#%02x%02x%02x" % tuple(int(x * 255) for x in (tc[1], tc[2], tc[3])) if tc else "#ffffff"
        if o._kind == "FontString" and o._parent is not None and o._parent._template == "UIPanelButtonTemplate":
            default = "#ffd100"
        lines = t.split("\n")
        y = r[1]
        maxw = (r[2] - r[0]) if o._wset else None
        wrap = o._wrap is not False and o._wrap is not None and o._wrap
        out_lines = []
        for line in lines:
            rs = runs(line, default)
            if maxw and not wrap:
                # 와우처럼 넘치면 … 로 자름
                acc, total = [], 0
                cut = False
                for txt, col in rs:
                    piece = ""
                    for ch in txt:
                        if total + f.getlength(ch) > maxw - f.getlength("…"):
                            cut = True; break
                        piece += ch; total += f.getlength(ch)
                    if piece: acc.append((piece, col))
                    if cut: break
                if cut: acc.append(("…", default))
                out_lines.append(acc)
            elif maxw and wrap:
                cur, total = [], 0
                for txt, col in rs:
                    piece = ""
                    for ch in txt:
                        if total + f.getlength(ch) > maxw:
                            if piece: cur.append((piece, col))
                            out_lines.append(cur); cur, total, piece = [], 0, ""
                        piece += ch; total += f.getlength(ch)
                    if piece: cur.append((piece, col))
                out_lines.append(cur)
            else:
                out_lines.append(rs)
        for acc in out_lines:
            lw = sum(f.getlength(tx) for tx, _ in acc)
            j = o._justify or "LEFT"
            x = r[0]
            if maxw and j == "CENTER": x = r[0] + (maxw - lw) / 2
            if maxw and j == "RIGHT": x = r[2] - lw
            if not maxw and j == "RIGHT": x = r[2] - lw
            for tx, col in acc:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    d.text((x + dx, y + dy - size * 0.15), tx, font=f, fill="#000000")
                d.text((x, y - size * 0.15), tx, font=f, fill=col)
                x += f.getlength(tx)
            y += size * 1.25
    img.save(path)
