"""the closing scripture card every video ends on: the film fades to a near-blank gold page and the verses appear on it in indigo.

Set it up in the video's video.json:

    "endcard": {
      "ref": "Alma 37:6-8",
      "start": 224.4,          song second the fade to gold begins (null: no card yet)
      "fade": 1.8,             seconds the fade takes
      "hold": 22,              seconds the page stays once the fade is done (the video ends then)
      "verses": [[6, "Now ye may suppose ... *by small and simple things* ..."], [7, "..."]]
    }

Words between *stars* are set in italic. The text shrinks by itself until every verse fits.
The page is flat 2D, so it costs almost nothing to render; only the fade itself needs the 3D scene underneath.
"""
import math, re, numpy as np, cv2, cairocffi as cairo

W, H = 1920, 1080
GOLD = (0xE8, 0xA3, 0x3A)       # channel gold
INDIGO = (0x1C, 0x18, 0x33)     # channel indigo
FONT, ITAL, HERO = 'Film Text', 'Film Italic', 'Film Hero'


def _sm(a, b, x):
    x = min(max((x - a) / (b - a), 0.), 1.); return x * x * (3 - 2 * x)


class EndCard:
    def __init__(s, cfg):
        s.cfg = cfg; s.t0 = float(cfg['start']); s.fade = float(cfg.get('fade', 1.8)); s.hold = float(cfg.get('hold', 22))
        s.end = s.t0 + s.fade + s.hold; s.ref = cfg['ref']; s.verses = [(str(n), txt) for n, txt in cfg['verses']]
        s._bg = None; s._lay = None

    # ---------------------------------------------------------------- timing
    def alpha(s, t):
        """how much of the picture is the gold page: 0 before the fade, 1 after it"""
        return _sm(s.t0, s.t0 + s.fade, t)

    def _appear(s, t, i):
        """0..1 for the heading (i=0) and each verse (i=1..): they come in one after another once the page is gold"""
        a = s.t0 + s.fade * .75 + i * .9
        return _sm(a, a + 1.3, t)

    @property
    def still(s):
        """the second from which nothing on the page moves any more"""
        return s.t0 + max(s.fade, s.fade * .75 + len(s.verses) * .9 + 1.3)

    # ---------------------------------------------------------------- the page
    def background(s):
        """warm gold, a touch lighter in the middle, with a faint still paper grain (the same every frame, so it never crawls)"""
        if s._bg is None:
            y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / (W * .62)) ** 2 + ((y - H * .46) / (H * .78)) ** 2)
            k = 1.045 - .085 * np.clip(r, 0, 1.3) ** 1.6
            g = np.random.RandomState(7).normal(0, 1, (H // 2, W // 2)).astype(np.float32); g = cv2.resize(cv2.GaussianBlur(g, (0, 0), .7), (W, H)) * 1.6
            rgb = np.stack([np.clip(c * k + g, 0, 255) for c in GOLD], -1)
            s._bg = np.ascontiguousarray(rgb[..., ::-1]).astype(np.uint8)   # BGR, like the renderer
        return s._bg

    def _runs(s, txt):
        """split '*italic*' markup into (word, italic) pairs"""
        out = []
        for j, part in enumerate(re.split(r'\*', txt)):
            out += [(w, j % 2 == 1) for w in part.split()]
        return out

    def layout(s, c):
        """place every word once: returns size, line gap and a list of (verse index, x, y, word, italic)"""
        if s._lay: return s._lay
        top, bot, colw = 250, H - 95, 1340
        x0 = (W - colw) / 2
        for size in np.arange(50, 24, -1.):
            lh = size * 1.42; gap = size * .62; y = top + size; pl = []
            for vi, (n, txt) in enumerate(s.verses):
                x = x0
                for w, it in s._runs(txt):
                    c.select_font_face(ITAL if it else FONT); c.set_font_size(size); adv = c.text_extents(w)[4]; sp = c.text_extents(' ')[4] * 1.05
                    if x > x0 and x + adv > x0 + colw: x = x0; y += lh
                    pl.append((vi, x, y, w, it)); x += adv + sp
                y += lh + gap
            if y - lh - gap + size * .35 <= bot: break
        s._lay = (size, pl, x0); return s._lay

    def draw(s, t):
        """the page at time t, 1920x1080 BGR uint8"""
        im = s.background().copy(); surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
        ink = tuple(v / 255 for v in INDIGO)
        size, pl, x0 = s.layout(c)
        # heading: the reference, with a short rule under it
        a = s._appear(t, 0)
        if a > 0:
            c.select_font_face(HERO); c.set_font_size(66); tr = .06 * 66; ws = [c.text_extents(ch)[4] + tr for ch in s.ref]; px = W / 2 - (sum(ws) - tr) / 2; yy = 150 + 14 * (1 - a)
            c.set_source_rgba(*ink, a)
            for ch, w in zip(s.ref, ws): c.move_to(px, yy); c.show_text(ch); px += w
            rw = 150 * (.4 + .6 * a); c.set_line_width(2.2); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(W / 2 - rw, 188); c.line_to(W / 2 + rw, 188); c.set_source_rgba(*ink, a * .55); c.stroke()
            c.arc(W / 2, 188, 4.2, 0, math.tau); c.set_source_rgba(*ink, a * .8); c.fill()
        # verses: each fades up and rises a little, its number hung in the margin
        first = {}
        for vi, x, y, w, it in pl:
            first.setdefault(vi, y)
            a = s._appear(t, vi + 1)
            if a <= 0: continue
            dy = 12 * (1 - a); c.select_font_face(ITAL if it else FONT); c.set_font_size(size); c.set_source_rgba(*ink, a); c.move_to(x, y + dy); c.show_text(w)
        for vi, y in first.items():
            a = s._appear(t, vi + 1)
            if a <= 0: continue
            n = s.verses[vi][0]; c.select_font_face(HERO); c.set_font_size(size * .78); e = c.text_extents(n)
            c.set_source_rgba(*ink, a * .62); c.move_to(x0 - 26 - e[4], y + 12 * (1 - a)); c.show_text(n)
        surf.flush(); o = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
        al = o[..., 3:4].astype(np.uint16)                     # premultiplied: out = ink + bg * (1 - alpha)
        im = (o[..., :3].astype(np.uint16) + im.astype(np.uint16) * (255 - al) // 255).astype(np.uint8)
        return im

    def frame(s, t, under, w, h):
        """mix the page over the film frame `under` (or draw it alone when under is None)"""
        k = s.alpha(t); pg = s.draw(t)
        if (w, h) != (W, H): pg = cv2.resize(pg, (w, h), interpolation=cv2.INTER_AREA)
        if under is None or k >= 1: return pg
        return cv2.addWeighted(pg, k, under, 1 - k, 0)
