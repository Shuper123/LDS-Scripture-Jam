"""Draws the map of the town that every shot of the film plays in.

    python3 videos/small-and-simple-things/townmap.py names OUT.png     the town with the names of its places
    python3 videos/small-and-simple-things/townmap.py shots OUT.png     the same town with a pin for every shot: where the camera stands and which way it looks

Both are drawn from scenes/town.py, so they always show the town as it is in the film.
The pins are read from the scenes themselves: each shot is built once and its camera is looked up on the map.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, f'{ROOT}/engine'); os.chdir(ROOT)
from film import *
import cairocffi as cairo
load(MODS)
import town as TN

W, H = 2560, 1440
EYE, TGT, FOV = (0, 268, 402), (0, -8, 51), 30          # from the south, high above the lake: north is up
PAPER, INK, GOLD_, INDIGO = (1., .965, .885), (.23, .15, .11), (.95, .66, .20), (.11, .094, .20)

# name, the place on the map (x, z, height above the ground), where its tag goes (pixels, or None: right on the place), size
PLACES = [
    ('The great tree', (-6, 0, 17), (1046, 272), 50), ('Tree Hill', (8, 27, 0), None, 38), ("The girl's home", (47, 41, 6), (1796, 584), 44),
    ('Main Street', (0, 70, 0), (938, 712), 44), ('The square', (14.2, 93, 3), (1614, 752), 38), ('Meeting house', (-17, 93.6, 7), (1052, 972), 38), ('School', (12.5, -72, 6), (1516, 226), 36),
    ('Windmill', (-105, 60, 13), (520, 594), 38), ('Stone bridge', (-51.2, 91, 2), (706, 952), 36), ('Farm fields', (-108, -44, 0), None, 40), ('River', (-98, -88, 0), (930, 146), 36),
    ('Orchard', (92, -84, 3), (1728, 208), 40), ('Pine Wood', (118, 38, 4), None, 46), ('Dock', (2, 163, 1), (1444, 1254), 40), ('Landing', (-13, 171, 0), (1000, 1316), 38),
    ('The lake', (88, 172, -2), None, 52), ('Road to the eastern pass', (184, 58, 0), (2236, 508), 36)]

# the same for the map of the shots, with the film seconds at which each shot in that place begins
STAGES = [
    ('Tree Hill', (0, 24, 0), (1322, 604), (0., 8.5, 12.02, 19.1, 21.16, 25.07, 43.46, 45.42, 55.4, 156.23, 172.02)),
    ("The girl's home", (47, 41, 6), (1930, 560), (28.12, 32.12, 50.78, 56.3, 69.1, 94.2, 111.18, 186.5)),
    ('Over the roofs', (24, 90, 9), (2010, 906), (36.5,)), ('Main Street', (0, 70, 0), (880, 730), (51.7, 57.88, 72.52, 165.15)),
    ('The square', (6, 93, 0), (1716, 1010), (52.6, 85.0, 179.38)), ('Ring lane', (-50.3, -.6, 0), (800, 486), (53.5,)), ('Orchard', (89, -77, 0), (1736, 196), (54.4,)),
    ('Farm fields', (-100, 0, 0), (560, 424), (61.5,)), ('Path in Pine Wood', (73, 67, 0), (2010, 742), (65.3,)), ('Dock', (0, 172, 0), (1560, 1262), (57.2, 121.86)), ('Landing', (-13, 171, 0), (960, 1262), (136.42,)),
    ('The lake', (-128, 176, 0), (420, 1330), (101.38, 114.62, 143.12)), ('To the eastern pass', (196, 56, 0), (2306, 420), (128.95,))]
# film seconds at which the cameras are looked up
SHOTS = [9.6, 14.2, 24.2, 27.3, 40.6, 44.6, 47.2, 51.2, 52.2, 53.1, 54.0, 54.9, 55.8, 56.7, 57.5, 58.6, 64.0, 67.6, 71.4, 76.0, 85.6, 107.5, 113.6, 117.6, 126.0, 140.5, 147.6, 157.4, 166.6, 177.6, 183.6]


def clock(t):
    v = int(video_t(t)); return f'{v // 60}:{v % 60:02d}'


def base(sub=12):
    """the town in afternoon light, seen like a map"""
    P = TN.Place(0., 0., 0., 0.); R = Renderer(W, H)
    def build(t, first):
        cam = Cam(EYE, TGT, FOV, focus=480, ap=0.)
        e = TN.day_env(P, keydir=nrm((-.62, .60, .42)), keycol=(2.05, 1.62, 1.18), sky=(.29, .37, .56), shc=(0, 0, 40), shr=195, shn=4096, fogd=.00006, soft=.06)
        s = Shot(cam, e, exposure=.80, bloom=.10, vig=0., contrast=1.10)
        TN.draw(s, P, 100., [(0, 0, z) for z in (-60, 0, 40, 80, 120)] + [(-60, 0, 60), (50, 0, 40)], lit=.10, tree='green', hi=150., mid=320.); return s
    return R.frame(build, 100., sub, 1 / 60)


def project():
    cam = Cam(EYE, TGT, FOV, focus=480, ap=0.)
    return lambda x, z, up=0.: tuple(float(v) for v in cam.px((x, TN.h1(x, z) + up, z), W, H)[:2])


class Paper:
    """a cairo page over a finished picture"""
    def __init__(s, im):
        a = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]).copy(); s.a = a
        s.c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, im.shape[1], im.shape[0], memoryview(a.reshape(-1)), im.shape[1] * 4))
    def round(s, x, y, w, h, r):
        c = s.c; c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
    def text(s, x, y, txt, size, font='Film Text', col=INK, al='c'):
        """y is the baseline"""
        c = s.c; c.select_font_face(font); c.set_font_size(size); e = c.text_extents(txt); c.set_source_rgb(*col); c.move_to(x - (e[0] + e[2] / 2 if al == 'c' else 0), y); c.show_text(txt); return e
    def width(s, txt, size, font='Film Text'): s.c.select_font_face(font); s.c.set_font_size(size); return s.c.text_extents(txt)[2]
    def plate(s, x, y, txt, size, to=None, fill=PAPER, ink=INK, edge=(.55, .38, .24), font='Film Text'):
        """a name on a paper tag centred on x, y, with a thin line to the place it names"""
        c = s.c; w = s.width(txt, size, font) + size * .95; h = size * 1.42
        if to:
            c.set_line_width(5.5); c.set_source_rgba(*INK, .55); c.move_to(x, y); c.line_to(*to); c.stroke(); c.set_line_width(3.2); c.set_source_rgb(*fill); c.move_to(x, y); c.line_to(*to); c.stroke()
            c.new_path(); c.arc(*to, 8, 0, TAU); c.set_source_rgb(*fill); c.fill_preserve(); c.set_line_width(3); c.set_source_rgb(*edge); c.stroke()
        s.round(x - w / 2 + 3, y - h / 2 + 6, w, h, h * .30); c.set_source_rgba(.10, .08, .06, .38); c.fill()
        s.round(x - w / 2, y - h / 2, w, h, h * .30); c.set_source_rgb(*fill); c.fill_preserve(); c.set_line_width(2.6); c.set_source_rgb(*edge); c.stroke()
        s.text(x, y + size * .335, txt, size, font, ink)
    def picture(s): return s.a[:, :, :3]


def frame_(p, title, sub):
    """a paper border, the title and a north arrow"""
    c = p.c; b = 26; c.set_source_rgb(*PAPER); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(0, 0, W, H); p.round(b, b, W - 2 * b, H - 2 * b, 26); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    p.round(b, b, W - 2 * b, H - 2 * b, 26); c.set_line_width(4); c.set_source_rgb(.55, .38, .24); c.stroke()
    w = max(p.width(title, 66, 'Film Hero'), p.width(sub, 33, 'Film Italic')) + 84; p.round(58, 58, w, 158, 22); c.set_source_rgba(.10, .08, .06, .30); c.fill(); p.round(54, 52, w, 158, 22); c.set_source_rgb(*PAPER); c.fill_preserve(); c.set_line_width(3); c.set_source_rgb(.55, .38, .24); c.stroke()
    p.text(54 + w / 2, 130, title, 66, 'Film Hero'); p.text(54 + w / 2, 182, sub, 33, 'Film Italic', (.42, .29, .20))
    x, y = W - 122, 136; c.new_path(); c.arc(x, y, 58, 0, TAU); c.set_source_rgb(*PAPER); c.fill_preserve(); c.set_line_width(3); c.set_source_rgb(.55, .38, .24); c.stroke()
    for sg, col_ in ((-1, (.78, .27, .20)), (1, (.55, .42, .32))): c.move_to(x, y + sg * 46 + (6 if sg < 0 else 0)); c.line_to(x + 13, y + 6); c.line_to(x - 13, y + 6); c.close_path(); c.set_source_rgb(*col_); c.fill()
    p.text(x + 32, y - 16, 'N', 30)


def names(im):
    p = Paper(im); q = project(); frame_(p, 'The town', 'one map for every shot in the video')
    for n, at, tag, size in PLACES: a = q(*at); p.plate(*(tag or a), n, size, a if tag else None)
    return p.picture()


def cameras():
    """[(time in the video, map x, map z, looking dx, dz, half angle)] read from the scenes"""
    seen = []; draw = TN.draw
    def spy(s, P, *a, **k): seen.append((s, P)); return draw(s, P, *a, **k)
    TN.draw = spy; out = []
    for t in SHOTS:
        seen.clear(); FT[0] = t; f = find(t)[2]; s = f(t)
        if not seen: print('no town in the shot at', t); continue
        P = seen[-1][1]; e = P.map(s.cam.eye); d = P.map(s.cam.eye + s.cam.F) - e; d = d / max(math.hypot(d[0], d[2]), 1e-6); out.append((t, float(e[0]), float(e[2]), float(d[0]), float(d[2]), math.atan(math.tan(math.radians(s.cam.fov) / 2) * 16 / 9)))
    TN.draw = draw; return out


def shots(im, cams):
    im = (im.astype(np.float32) * .84 + np.array([34, 38, 44], np.float32) * .4).clip(0, 255).astype(np.uint8); p = Paper(im); c = p.c; q = project()
    for t, x, z, dx, dz, a in cams: # what each camera sees
        L = 24.; pts = [q(x, z, 1.)] + [q(x + L * (dx * math.cos(u) - dz * math.sin(u)), z + L * (dx * math.sin(u) + dz * math.cos(u)), 1.) for u in np.linspace(-a, a, 9)]
        g = cairo.RadialGradient(*pts[0], 4, *pts[0], 150); g.add_color_stop_rgba(0, 1., .74, .18, .95); g.add_color_stop_rgba(1, 1., .90, .55, .12); c.new_path(); c.move_to(*pts[0]); [c.line_to(*v) for v in pts[1:]]; c.close_path(); c.set_source(g); c.fill()
    for t, x, z, *_ in cams: c.new_path(); c.arc(*q(x, z, 1.), 10, 0, TAU); c.set_source_rgb(*INDIGO); c.fill_preserve(); c.set_line_width(3.4); c.set_source_rgb(1, .93, .75); c.stroke()
    for name, at, tag, ts in STAGES:
        rows = [ts[i:i + 5] for i in range(0, len(ts), 5)]; n = len(rows); w = max(p.width(name, 36), max(82 * len(r) for r in rows)) + 34; h = 54 + 44 * n; x, y = tag; to = q(*at)
        c.new_path(); c.set_line_width(5.5); c.set_source_rgba(*INK, .6); c.move_to(x, y); c.line_to(*to); c.stroke(); c.set_line_width(3.2); c.set_source_rgb(*PAPER); c.move_to(x, y); c.line_to(*to); c.stroke()
        p.round(x - w / 2 + 3, y - h / 2 + 6, w, h, 18); c.set_source_rgba(.10, .08, .06, .38); c.fill(); p.round(x - w / 2, y - h / 2, w, h, 18); c.set_source_rgb(*PAPER); c.fill_preserve(); c.set_line_width(2.6); c.set_source_rgb(.55, .38, .24); c.stroke()
        p.text(x, y - h / 2 + 38, name, 36)
        for j, r in enumerate(rows):
            for i, t in enumerate(r): u = x + (i - (len(r) - 1) / 2) * 82; v = y - h / 2 + 70 + 44 * j; p.round(u - 38, v - 18, 76, 36, 12); c.set_source_rgb(*GOLD_); c.fill(); p.text(u, v + 10, clock(t + .02), 28, col=INDIGO)
    frame_(p, 'Where every shot happens', 'gold: minute in the video.  wedges: what each camera sees'); return p.picture()


if __name__ == '__main__':
    what, out = sys.argv[1:3]; im = base(int(sys.argv[3]) if len(sys.argv) > 3 else 12)
    cv2.imwrite(out, names(im) if what == 'names' else shots(im, cameras()))
