"""Unforced Navier-Stokes blow-up claim, told on the paper itself (Alpoge-Buckmaster, 2026-11-20).

The pages (1, 4, 5, 72; assets/page??.png at 360 dpi, made by assets/src/prep_pages.py) lie in one column
and the camera moves over them: Fig. 1 (p. 4) for the hook, the abstract and equation (1.1) (p. 1), the
Necas-Ruzicka-Sverak sentence (p. 5) for what is already ruled out, Fig. 3 (p. 72) for the vortex. Fig. 3's
disc is lifted off the page (assets/fig3_section.png, cut from the same raster) and turned by pi/19 and
shrunk by e^{-S/4} per repeat: the paper (p. 4) says an advance of s by S/2 rotates the profile by pi/19
about the y3 axis. Numbers come from the period S = 0.36: turn 9.47 deg, length x 0.914, speed x 1.094,
time x 0.835. Speed arrows sit on a ring around the centre (the speed at the centre is 0). Words on
screen are English labels and formulas only. script.json "stage": "full_screen" (shorts-kit 0.1.38) lays
the whole 9 x 16 frame under the title and captions; the pages are faded once, evenly (faded_page), and
what is being read comes back crisp as a crop of the same page at the same place (no white layers).
"""
import json, math, os
from pathlib import Path
import manimgx as m
import numpy as np
from PIL import Image

BLUE, ORANGE, RED, GREEN = '#245CB0', '#E87524', '#E02020', '#1E9E5A'
INK, GRAY, SUB, FAINT = '#111111', '#A2A5AC', '#6A7077', '#C9CCD1'
NAVY, ORANGE_L, YELLOW = '#1A2C66', '#F4B27A', '#FFD60A'
ASSETS = Path(os.environ["SHORTS_KIT_SHORT"]) / "assets"

S_BAR = .36
TURN = math.pi / 19                          # half period turn
SHRINK = math.exp(-S_BAR / 4)                # length factor per repeat
SPEED = math.exp(S_BAR / 4)                  # speed factor per repeat
TIME = math.exp(-S_BAR / 2)                  # duration factor per repeat
assert abs(math.degrees(TURN) - 9.47) < .01 and round(SHRINK, 3) == .914
assert round(SPEED, 3) == 1.094 and round(TIME, 3) == .835
assert f'{math.degrees(TURN):.1f}' == '9.5' and f'{SHRINK:.2f}' == '0.91'
assert f'{SPEED:.2f}' == '1.09' and f'{TIME:.2f}' == '0.84'
assert round(1 / (1 - .84)) == 6            # t0 / (1 - 0.84) = 6.25 t0, shown as ≈ 6 t0

SEC_HALF, SEC_PAT = 53.06, 48.5              # fig3_section.png: half width / pattern radius (plot units)
SEC_PX, SEC_C = 496, (418.5, 421.5)          # its width in raster px; disc centre in fig34-000.png px
PAGE_W, PAGE_H = 612, 792                    # pt
PH = 16.0                                    # page height in scene units
U = PH / PAGE_H                              # scene units per pt
GAP = 1.4
ORDER = (1, 4, 5, 71, 72)
# the opening figure (Ray to pick): fig1_left | fig1_right (|curl| = 85 panel) | fig2 (meridional section) | fig3 (19 arms)
HOOK = os.getenv('NS_HOOK', 'fig1_left')                  # Ray 12-08 (2nd): the original left panel, big
BAND_DY = -.2                                # design band: 9 x 9.6 'screen' units, centre .2 below (as the kit's old body box)
# Ray 12-08: only the paper ignores the safe area. script.json stage=full_screen shows the whole frame at 1x;
# everything placed in 'screen' units (scr, put, view, z) lands in the safe box x 60-960, y 465-1425 of the 1080 x 1920
# video = frame units x -4.0..3.5, y 4.125..-3.875 (7.5 x 8.0), i.e. the old 9 x 9.6 design band shrunk by K about SAFE_C.
K = 7.5 / 9
SAFE_C = np.array([-.25, .125, 0.])
FADE = .12                                   # Ray 12-08: one even fade of the paper (ink kept at 12 %)
# parts of the faded pages left white: the Fig. 1 panel not used (p. 4) and Fig. 3's colour bar (p. 72)
BLANKS = {4: [(324, 70, 530, 256)], 72: [(394, 70, 440, 330)]}


def P(x, y):
    return np.array([float(x), float(y), 0.])


def frame_for(point, at, z):
    """Camera (centre, width) that shows scene `point` at design-screen point `at` with z scene units per design unit."""
    return point - z * (SAFE_C / K + P(*at) - P(0, BAND_DY)), 9 * z / K


def page_center(p):
    return P(0, -ORDER.index(p) * (PH + GAP))


def W(p, x, y):
    """Scene point of the point (x, y) pt on page p (y down from the top)."""
    return page_center(p) + P((x - PAGE_W / 2) * U, -(y - PAGE_H / 2) * U)


def content_box(png, y0, y1, split=False):
    """Bounding box in pt of the ink of a page render between y0 and y1 pt; with split ('left' or True,
    'right'), the first or last of the column runs (one panel of a figure with two)."""
    a = np.asarray(Image.open(png).convert('L'))
    k = a.shape[1] / PAGE_W
    sub = a[int(y0 * k):int(y1 * k)] < 235
    cols = np.nonzero(sub.any(axis=0))[0]
    if split:
        gaps = np.nonzero(np.diff(cols) > 12 * k)[0]
        if len(gaps):
            cols = cols[gaps[-1] + 1:] if split == 'right' else cols[:gaps[0] + 1]
    rows = np.nonzero(sub[:, cols.min():cols.max() + 1].any(axis=1))[0]
    return cols.min() / k, rows.min() / k + y0, cols.max() / k, rows.max() / k + y0


def lifted(p, box, pad=0., feather=0., tint=None, op=0., cut=False):
    """The pt box (+ pad) of page p cut from its render as an image at the same place on the page.
    tint/op repeat a highlight mark's colour; feather (share of the shorter side) fades the edge out."""
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    a = np.asarray(Image.open(ASSETS / f'page{p:02d}.png').convert('RGB')).astype(float)
    k = a.shape[1] / PAGE_W
    a = a[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)]
    if tint:
        rgb = np.array([int(tint[i:i + 2], 16) for i in (1, 3, 5)], float)
        a = a * (1 - op) + rgb * op
    h, w = a.shape[:2]
    al = np.full((h, w), 255.)
    if feather:
        f = feather * min(h, w)
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / f
        d = np.clip(d, 0, 1)
        al = 255 * d * d * (3 - 2 * d)
    if cut:                                  # Ray 12-08: no white box behind the picture, the picture alone
        ink = np.clip((255 - a.min(axis=2)) * 3., 0, 255)
        al = al * ink / 255
        safe = np.maximum(al, 1) / 255
        a = 255 - (255 - a) / safe[..., None]
    tag = f'{int(x0 * 10)}_{int(y0 * 10)}_{int(x1 * 10)}_{int(y1 * 10)}_{int(feather * 100)}{"c" if cut else ""}{tint or ""}'
    out = ASSETS / f'lift_p{p}_{tag.replace("#", "")}.png'
    Image.fromarray(np.dstack([np.clip(a, 0, 255), al]).astype(np.uint8), 'RGBA').save(out)
    img = m.ImageMobject(str(out)).scale_to_fit_width((x1 - x0) * U)
    return img.move_to((W(p, x0, y0) + W(p, x1, y1)) / 2)


def faded_page(p):
    """Page p with its ink kept at FADE (the same fade everywhere), BLANKS left white."""
    a = np.asarray(Image.open(ASSETS / f'page{p:02d}.png').convert('RGB')).astype(float)
    k = a.shape[1] / PAGE_W
    for x0, y0, x1, y1 in BLANKS.get(p, []):
        a[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)] = 255.
    out = ASSETS / f'page{p:02d}_faded.png'
    Image.fromarray(np.clip(255 - (255 - a) * FADE, 0, 255).astype(np.uint8), 'RGB').save(out)
    return out


def raster_box(png):
    a = np.asarray(Image.open(png).convert('L')) < 235
    ys, xs = np.nonzero(a)
    return xs.min(), ys.min(), xs.max(), ys.max()


def scaled(mob, z):
    """Scale a mobject built at screen size (z = 1) to the current zoom, strokes too."""
    mob.scale(z)
    for sm in mob.get_family():
        try:
            if sm.submobjects:                       # groups pass set_stroke on to their glyphs
                continue
            hw = sm.get_stroke_width(background=True)
            if hw:                                   # the glyph halo grows with the zoom like the glyph
                sm.set_stroke(width=hw * z, background=True, family=False)
            if sm.get_fill_opacity() > 0:            # glyphs, dots: keep their outline as is
                continue
            w = sm.get_stroke_width()
            if w:
                sm.set_stroke(width=w * z)
        except Exception:
            pass
    return mob


HALO = 7                                     # white rim behind each glyph: words stay readable over the faded page


def halo(mob):
    """A thin white rim drawn behind the glyphs (no plate, no box): Ray 12-08 wants no white layers."""
    return mob.set_stroke('#FFFFFF', width=HALO, background=True)


def tex(s, fs=60, color=INK):
    return halo(m.MathTex(s, font_size=fs, color=color))


def label(s, fs=30, color=INK):
    """English words in the paper's own (LaTeX) roman, which also scales cleanly with the camera."""
    return halo(m.MathTex(r"\text{" + s + "}", font_size=fs * 1.35, color=color))


def plate(mob, buff=.12, op=1.):
    """Formerly a white card behind the text; Ray (12-08) wants no white layers beyond the page fade."""
    return m.VGroup(mob)


class Short(m.Scene):
    def setup(self):
        d = Path(os.environ["SHORTS_KIT_SHORT"])
        tag = os.getenv("SHORTS_KIT_TAG", "")
        v = json.loads((d / ("voice@" + tag + ".json" if tag else "voice.json")).read_text())
        self.lines, self.total = v["lines"], v["total"]
        a = json.loads((d / "script.json").read_text())["lines"]
        assert len(a) == len(self.lines) == 11
        assert [r['text'] for r in a] == [r['text'] for r in self.lines]

    # ── timing ─────────────────────────────────────────────────────────────────
    def until(self, t):
        gap = t - self.time
        assert gap >= -.6, (self.time, t)
        if gap > 1e-6:
            self.pause(gap)

    def words(self, n):
        line = self.lines[n - 1]
        take = next((t for t in line.get("takes", []) if t.get("take") == line.get("take")), None)
        return (take or {}).get("words") or []

    def cue(self, n, key=None, frac=0.0):
        """Absolute time of the first word of sentence n containing `key` (spaces ignored)."""
        line = self.lines[n - 1]
        if key:
            k = key.replace(' ', '')
            for w in self.words(n):
                if k in w['w'].replace(' ', ''):
                    return line["start"] + w['s']
            raise KeyError((n, key))
        return line["start"] + frac * line["dur"]

    def at(self, n, key=None, frac=0.0, lead=0.0):
        self.until(self.cue(n, key, frac) - lead)

    @staticmethod
    def seq(*parts):
        """Succession of (animation | seconds of waiting); returns it and its length."""
        anims, total = [], 0.
        for p in parts:
            if isinstance(p, (int, float)):
                if p > 1e-3:
                    anims.append(m.Wait(p))
                    total += p
            else:
                anims.append(p)
                total += p.run_time
        return m.Succession(*anims), total

    # ── camera ─────────────────────────────────────────────────────────────────
    @property
    def cam(self):
        return self.camera.frame

    def z(self):
        """Scene units per design-screen unit."""
        return self.cam.width / 9 * K

    def scr(self, x, y):
        """Scene point shown at screen point (x, y) of a 9 x 16 frame, now."""
        return self.cam.get_center() + self.cam.width / 9 * (SAFE_C + K * (P(x, y) - P(0, BAND_DY)))

    def put(self, mob, x, y):
        """A mobject built at screen size, scaled to the zoom and put at screen point (x, y)."""
        return scaled(mob, self.z()).move_to(self.scr(x, y))

    @staticmethod
    def view(p, x0, y0, x1, y1, at=(0, BAND_DY), fill=8.6, fill_h=9.4):
        """Frame (centre, width) that shows the pt box of page p at screen point `at`, as wide as `fill`
        screen units (or as tall as fill_h)."""
        a, b = W(p, x0, y0), W(p, x1, y1)
        z = max(abs(b[0] - a[0]) / fill, abs(a[1] - b[1]) / fill_h)
        return frame_for((a + b) / 2, at, z)

    def fly(self, target, run, lift=1.0, extra=()):
        c1, w1 = target
        f = self.cam
        c0, w0 = f.get_center().copy(), f.width

        def upd(fr, a):
            s = m.smooth(a)
            w = math.exp(math.log(w0) + (math.log(w1) - math.log(w0)) * s) * (1 + (lift - 1) * math.sin(math.pi * s))
            fr.scale(w / fr.width)
            fr.move_to(c0 + (c1 - c0) * s)
        self.play(m.UpdateFromAlphaFunc(f, upd), *extra, run_time=run, rate_func=m.linear)

    def drift(self, t_end, k=.96, extra=()):
        """Slow push-in about the frame centre until t_end (k < 1 zooms in)."""
        run = t_end - self.time
        if run < 1 / 30:
            return
        f = self.cam
        w0 = f.width

        def upd(fr, a):
            fr.scale(w0 * (1 + (k - 1) * a) / fr.width)
        self.play(m.UpdateFromAlphaFunc(f, upd), *extra, run_time=run, rate_func=m.linear)

    # ── marks on a page ─────────────────────────────────────────────────────────
    @staticmethod
    def mark(p, x0, y0, x1, y1, color, op=.3, pad=1.5):
        a, b = W(p, x0 - pad, y0 - pad), W(p, x1 + pad, y1 + pad)
        r = m.Rectangle(width=b[0] - a[0], height=a[1] - b[1]).move_to((a + b) / 2)
        return r.set_stroke(width=0).set_fill(color, op).set_z_index(2)

    @staticmethod
    def spot(p, x0, y0, x1, y1, pad=4.):
        """The pt box of page p, crisp, at its place on the faded page: the line being read (a tight
        1.5 pt above and below, so the neighbouring lines are not cut in half)."""
        return lifted(p, (x0 - pad, y0 - 1.5, x1 + pad, y1 + 1.5)).set_z_index(1)

    def underline(self, p, x0, x1, y, color, w=6):
        return m.Line(W(p, x0, y), W(p, x1, y), color=color, stroke_width=w * self.z()).set_z_index(3)

    # ── the lifted vortex and its arrows ────────────────────────────────────────
    @staticmethod
    def section(R, at, rot=0.):
        img = m.ImageMobject(str(ASSETS / 'fig3_section_t.png'))     # white made transparent
        img.scale_to_fit_width(2 * R * SEC_HALF / SEC_PAT).move_to(at)
        if rot:
            img.rotate(rot, about_point=at)
        return img.set_z_index(6)

    @staticmethod
    def speed_arrows(R, rot, at, n, zz):
        L = .62 * SPEED ** n * R / 3.0
        out = m.VGroup()
        for j in range(3):
            a = rot + math.radians(90 + 120 * j)
            p = at + P(.5 * R * math.cos(a), .5 * R * math.sin(a))
            d = P(-math.sin(a), math.cos(a))
            out.add(m.Arrow(p - d * L / 2, p + d * L / 2, buff=0, color=NAVY, stroke_width=8 * zz,
                            max_tip_length_to_length_ratio=.35))
        return out.set_z_index(9)

    # ── scene ──────────────────────────────────────────────────────────────────
    def construct(self):
        pages = {p: m.ImageMobject(str(faded_page(p))).scale_to_fit_height(PH).move_to(page_center(p))
                 for p in ORDER}
        for pg in pages.values():
            pg.set_z_index(0)
        self.add(*pages.values())
        # the kit's static backdrop is plain white (render --bg white): the only paper is this moving one
        f1 = content_box(ASSETS / "page04.png", 70, 255, split=True)            # Fig. 1, left panel
        g3 = content_box(ASSETS / "page72.png", 70, 328)                         # Fig. 3 on its page
        r3 = raster_box(ASSETS / 'src' / 'fig34-000.png')                        # same, in the raster
        s3 = (g3[2] - g3[0]) / (r3[2] - r3[0])                                  # pt per raster px
        disc_pt = (g3[0] + (SEC_C[0] - r3[0]) * s3, g3[1] + (SEC_C[1] - r3[1]) * s3)
        C = W(72, *disc_pt)
        R_PAGE = SEC_PX * s3 * U / 2 * SEC_PAT / SEC_HALF                       # pattern radius on the page
        print('fig1', f1, 'fig3', g3, r3, 'disc', disc_pt, 'R_PAGE', R_PAGE)

        # ── 1. 이 문제 AI가 풀었습니다: p. 4, Fig. 1 ───────────────────────────────────────
        hook = {'fig1_left': (4, f1), 'fig1_right': (4, content_box(ASSETS / "page04.png", 70, 255, split='right')),
                'fig2': (71, content_box(ASSETS / "page71.png", 80, 228)), 'fig3': (72, g3)}[HOOK]
        c, w = self.view(hook[0], *hook[1], fill=8.8, fill_h=9.0)
        START = (c, w * 1.04)                                                   # the loop's first (and last) frame
        self.cam.scale(START[1] / self.cam.width).move_to(c)

        def hook_layers():
            return lifted(hook[0], hook[1], pad=4, cut=True).set_z_index(3)   # the page itself, no fade around
        fig1 = hook_layers()
        self.add(fig1)
        # no floating source line: without a white plate it clashes with the page text, and the
        # paper's own title page (authors) closes the video; the description carries the citation
        self.drift(self.cue(2) - .05, .92)

        # ── 2. abstract: without force / blow up in finite time, t → T ⇒ |u| → ∞ ? ─────────────
        self.fly(self.view(1, 250, 165, 500, 222, at=(0, 1.6)), .85, lift=1.25,
                 extra=[m.FadeOut(fig1, run_time=.4)])
        no_force = self.mark(1, 321.9, 198.3, 375.8, 206.2, ORANGE)
        blow = self.mark(1, 379.2, 198.3, 470.3, 206.2, BLUE, .22)
        spot2 = self.spot(1, 75, 186, 537, 207)
        self.play(m.FadeIn(no_force), m.FadeIn(spot2), run_time=.35)
        q = m.VGroup(tex(r"t \to T", 64), tex(r"\Rightarrow", 64, INK), tex(r"|u| \to \infty\,?", 64, BLUE))
        q.arrange(m.RIGHT, buff=.4)
        q = plate(q, .2)
        self.drift(self.cue(2, '정해진') - .15, .985)
        self.play(m.FadeIn(blow), run_time=.35)
        self.drift(self.cue(2, '무한대가') - .15, .99)
        self.put(q, 0, -1.9).set_z_index(8)
        self.play(m.FadeIn(q, shift=.15 * self.z() * m.UP), run_time=.4)
        self.drift(self.cue(3) - .05, .985)

        # ── 3. equation (1.1), English labels ───────────────────────────────────────────
        EQ = (205, 552, 406, 567)
        TA, TV = (236.2, 554.5, 274.2, 564.8), (288.7, 554.5, 304.1, 564.8)     # (u·∇)u and Δu in (1.1)

        def eq_pieces():
            """(1.1) crisp in five touching pieces (left, advection, middle, viscosity, right), so a term can
            grow while its neighbours step aside instead of being covered."""
            y0, y1 = EQ[1] - 3.5, EQ[3] + 3.5
            xs = [EQ[0] - 3.5, TA[0] - 1.5, TA[2] + 1.5, TV[0] - 1.5, TV[2] + 1.5, EQ[2] + 3.5]
            return [lifted(1, (xs[i], y0, xs[i + 1], y1)).set_z_index(1) for i in range(5)]
        self.fly(self.view(1, *EQ, at=(0, 2.5), fill=8.4), .9, lift=1.1,
                 extra=[m.FadeOut(q, run_time=.4), m.FadeOut(spot2, run_time=.4)])
        eqL, eqA, eqM, eqV, eqR = eq3 = eq_pieces()
        self.play(*[m.FadeIn(x) for x in eq3], run_time=.3)
        self.at(3, '방정식을', lead=.1)
        y_eq = 2.5
        k_pt = 8.4 / (EQ[2] - EQ[0])            # screen units per pt now

        def x_of(xpt):
            return (xpt - (EQ[0] + EQ[2]) / 2) * k_pt

        def term_label(text, xpt0, xpt1, up, color):
            t = plate(label(text, 30, color), .08)
            x = min(max(x_of((xpt0 + xpt1) / 2), -4.3 + t.width / 2), 4.3 - t.width / 2)
            return self.put(t, x, y_eq + (.8 if up else -.8)).set_z_index(8)
        lab_v = term_label('velocity', 207.3, 222.9, False, INK)
        lab_p = term_label('pressure', 317.4, 333.0, True, INK)
        lab_d = term_label('incompressible', 358.7, 404.7, False, INK)
        self.play(m.LaggedStart(*[m.FadeIn(x) for x in (lab_v, lab_p, lab_d)], lag_ratio=.4), run_time=.9)

        # ── 4. advection (orange) tightens, viscosity (grey) spreads; a lifted Fig. 3 below ──────
        self.until(self.cue(4))
        lab_a = term_label('advection', 236.2, 274.2, True, ORANGE)
        lab_n = term_label('viscosity', 288.7, 304.1, False, BLUE)
        CARD_Y, CARD_H = -1.85, 6.1                     # the picture slot: from under the labels to the band's foot
        zz = self.z()
        C4, R4 = self.scr(0, CARD_Y), 2.6 * zz
        V = self.section(R4, C4)
        termA = lifted(1, TA, pad=1.5, tint=ORANGE, op=.3).set_z_index(3)
        termV = lifted(1, TV, pad=1.5, tint=BLUE, op=.22).set_z_index(3)
        self.play(m.FadeIn(termA), m.FadeIn(lab_a), m.FadeOut(lab_d), m.FadeIn(V, scale=1.05), run_time=.5)

        def beat(a):
            return m.there_and_back(a)                                 # one beat per term (Ray 12-08)

        def pulse(term, lab, left, right, run):
            """The formula itself grows and shrinks back once; its label follows a little, and what is on
            its left and right steps aside by the growth so nothing is covered."""
            g = .3
            d = g / 2 * term.width
            tb, lb = term.copy(), lab.copy()
            homes = [(x, x.get_center().copy(), s_) for s_, xs in ((-1, left), (1, right)) for x in xs]

            def up_t(x, a):
                x.become(tb.copy().scale(1 + g * beat(a)))

            def up_l(x, a):
                x.become(lb.copy().scale(1 + g / 2 * beat(a)))

            def up_side(_, a):
                for x, c0, s_ in homes:
                    x.move_to(c0 + s_ * d * beat(a) * m.RIGHT)
            holder = m.VGroup()
            self.play(m.UpdateFromAlphaFunc(term, up_t), m.UpdateFromAlphaFunc(lab, up_l),
                      m.UpdateFromAlphaFunc(holder, up_side), run_time=run, rate_func=m.linear)
            term.become(tb)
            lab.become(lb)
            for x, c0, _ in homes:
                x.move_to(c0)
        pulse(termA, lab_a, [eqL, lab_v], [eqM, eqV, eqR, lab_p], max(.8, min(1.6, self.cue(4, '좁게') - .3 - self.time)))
        self.at(4, '좁게', lead=.25)
        vb = V.copy()

        def tighten(x, a):
            x.become(vb.copy().rotate(.6 * a, about_point=C4).scale(1 - .3 * a, about_point=C4))
        inward = m.VGroup(*[m.Arrow(C4 + P(s * 4.25 * zz, 0), C4 + P(s * 2.75 * zz, 0), buff=0, color=ORANGE,
                                    stroke_width=8 * zz) for s in (-1, 1)]).set_z_index(9)
        self.play(m.UpdateFromAlphaFunc(V, tighten), m.GrowArrow(inward[0]), m.GrowArrow(inward[1]),
                  run_time=1.2, rate_func=m.smooth)
        self.at(4, '끈적임을', lead=.15)
        self.play(m.FadeIn(termV), m.FadeIn(lab_n), m.FadeOut(inward), run_time=.35)
        pulse(termV, lab_n, [eqL, eqA, termA, eqM, lab_v, lab_a], [eqR, lab_p], max(.6, self.cue(4, '펴서') - .32 - self.time))
        self.at(4, '펴서', lead=.3)
        vb = V.copy()
        outward = m.VGroup(*[m.Arrow(C4 + P(s * 2.7 * zz, 0), C4 + P(s * 4.3 * zz, 0), buff=0, color=BLUE,
                                     stroke_width=8 * zz) for s in (-1, 1)]).set_z_index(9)

        def spread(x, a):
            x.become(vb.copy().scale(1 + .22 * a, about_point=C4).set_opacity(1 - .6 * a))
        self.play(m.UpdateFromAlphaFunc(V, spread), m.GrowArrow(outward[0]), m.GrowArrow(outward[1]),
                  run_time=1.3, rate_func=m.smooth)

        # ── 5. which wins: a gold balance under the equation; it steps back only for $1,000,000 ─────
        # style taken from stock gold balances (Magnific, viewed only): polished gold in three tones with a
        # highlight band, stepped round base, turned column with rings, finial, arched beam with scrolled
        # ends, thin three-string hangers, shallow bowls with a lit rim; base, beam and pans drawn apart
        self.until(self.cue(5))
        G_HI, G_LT, G_MD, G_DK, G_DP = '#FFF4CF', '#F7D77E', '#E0AE45', '#B07A22', '#7E5413'
        foot = self.scr(0, -4.5)                                                # the balance stands here
        lt0 = plate(scaled(tex(r"(u\cdot\nabla)u", 50, ORANGE), zz), .07 * zz)
        rt0 = plate(scaled(tex(r"\Delta u", 50, BLUE), zz), .07 * zz)
        for t_ in (lt0, rt0):
            if t_.width > 1.9 * zz:
                t_.scale(1.9 * zz / t_.width)

        def shape(pts, fill, op=1.):
            return m.VMobject().set_points_as_corners(list(pts) + [pts[0]]).set_fill(fill, opacity=op).set_stroke(width=0)

        def arc(cx, cy, rx, ry, t0, t1, n=40):
            return [P(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in np.linspace(t0, t1, n)]

        def ellipse(cx, cy, rx, ry, fill, op=1.):
            return shape(arc(cx, cy, rx, ry, 0, 2 * math.pi, 64)[:-1], fill, op)

        def band(x0, x1, y0, y1, fill, op=1.):
            return shape([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], fill, op)

        def disc(cx, yb, h, rx, ry):
            """A short gold cylinder: shaded side and a lit top face."""
            side = shape(arc(cx, yb, rx, ry, math.pi, 2 * math.pi) + arc(cx, yb + h, rx, ry, 2 * math.pi, math.pi), G_MD)
            shade = shape(arc(cx, yb, rx, ry, 1.72 * math.pi, 2 * math.pi, 12) + arc(cx, yb + h, rx, ry, 2 * math.pi, 1.72 * math.pi, 12), G_DK)
            glow = shape(arc(cx, yb, rx, ry, 1.18 * math.pi, 1.32 * math.pi, 10) + arc(cx, yb + h, rx, ry, 1.32 * math.pi, 1.18 * math.pi, 10), G_HI, .85)
            return [side, shade, glow, ellipse(cx, yb + h, rx, ry, G_LT), ellipse(cx - .12 * rx, yb + h + .15 * ry, .55 * rx, .4 * ry, G_HI, .55)]

        def balance(tilt, k=1.):
            """The whole balance at beam angle `tilt`, scaled by k about its foot."""
            u = k * zz
            fx, fy = foot[0], foot[1]
            piv = P(fx, fy + 3.75 * u)
            B, HANG, R, D = 2.7 * u, 1.65 * u, 1.22 * u, .5 * u
            parts = [ellipse(fx, fy - .05 * u, 1.75 * u, .26 * u, '#000000', .10)]          # soft shadow
            parts += disc(fx, fy, .26 * u, 1.55 * u, .24 * u)
            parts += disc(fx, fy + .26 * u, .2 * u, 1.08 * u, .17 * u)
            y_ft = fy + .46 * u
            parts += [shape([P(fx - .62 * u, y_ft), P(fx + .62 * u, y_ft), P(fx + .2 * u, y_ft + .55 * u), P(fx - .2 * u, y_ft + .55 * u)], G_MD),
                      shape([P(fx + .3 * u, y_ft), P(fx + .62 * u, y_ft), P(fx + .2 * u, y_ft + .55 * u), P(fx + .1 * u, y_ft + .55 * u)], G_DK),
                      shape([P(fx - .38 * u, y_ft), P(fx - .2 * u, y_ft), P(fx - .1 * u, y_ft + .55 * u), P(fx - .16 * u, y_ft + .55 * u)], G_HI, .8)]
            c0, c1, cw = y_ft + .5 * u, piv[1] - .18 * u, .15 * u                   # the column
            parts += [band(fx - cw, fx + cw, c0, c1, G_MD), band(fx + .45 * cw, fx + cw, c0, c1, G_DK),
                      band(fx - .62 * cw, fx - .25 * cw, c0, c1, G_HI, .85)]
            for f_ in (.3, .62):
                parts += disc(fx, c0 + f_ * (c1 - c0), .1 * u, .26 * u, .06 * u)
            parts += disc(fx, c1 - .06 * u, .12 * u, .3 * u, .07 * u)
            c_, s_ = math.cos(tilt), math.sin(tilt)

            def rot(q):
                d = q - piv
                return piv + P(d[0] * c_ - d[1] * s_, d[0] * s_ + d[1] * c_)
            xs = np.linspace(-B, B, 41)
            yc = [.2 * u * (x / B) ** 4 for x in xs]
            hw = [(.15 - .08 * abs(x / B)) * u for x in xs]
            top = [P(fx + x, piv[1] + y + h) for x, y, h in zip(xs, yc, hw)]
            bot = [P(fx + x, piv[1] + y - h) for x, y, h in zip(xs, yc, hw)][::-1]
            lit = [P(fx + x, piv[1] + y + .55 * h) for x, y, h in zip(xs, yc, hw)]
            lit2 = [P(fx + x, piv[1] + y + .1 * h) for x, y, h in zip(xs, yc, hw)][::-1]
            beam = [shape([rot(q) for q in top + bot], G_MD), shape([rot(q) for q in lit + lit2], G_HI, .8)]
            ends = []
            for sgn in (-1, 1):
                e = P(fx + sgn * B, piv[1] + .2 * u)
                beam += [m.Circle(radius=.13 * u).move_to(rot(e + P(0, .06 * u))).set_fill(G_MD, opacity=1).set_stroke(G_DK, 3 * u),
                         m.Circle(radius=.05 * u).move_to(rot(e + P(-.03 * u, .09 * u))).set_fill(G_HI, opacity=1).set_stroke(width=0)]
                ends.append(rot(e + P(0, -.12 * u)))
            parts += beam
            fin = piv + P(0, .34 * u)                                           # finial and pivot cap
            parts += [m.Circle(radius=.2 * u).move_to(piv).set_fill(G_MD, opacity=1).set_stroke(G_DK, 3 * u),
                      m.Circle(radius=.17 * u).move_to(fin).set_fill(G_MD, opacity=1).set_stroke(width=0),
                      m.Circle(radius=.06 * u).move_to(fin + P(-.06 * u, .06 * u)).set_fill(G_HI, opacity=1).set_stroke(width=0)]
            for e, term in zip(ends, (lt0, rt0)):
                rim = e + P(0, -HANG)
                ry = .2 * R
                parts += [m.Line(e, rim + P(dx * R, dy * ry), color=G_DK, stroke_width=2.2 * u) for dx, dy in ((-.97, 0), (.97, 0), (0, -1))]
                parts += [shape(arc(rim[0], rim[1], R, D, math.pi, 2 * math.pi), G_DK),
                          shape(arc(rim[0] - .03 * R, rim[1] + .02 * D, .93 * R, .8 * D, math.pi, 2 * math.pi), G_MD),
                          ellipse(rim[0] - .42 * R, rim[1] - .38 * D, .2 * R, .1 * D, G_HI, .8),
                          ellipse(rim[0], rim[1], R, ry, G_LT),
                          ellipse(rim[0], rim[1] + .02 * ry, .9 * R, .75 * ry, G_DK)]
                parts += [term.copy().scale(k, about_point=term.get_center()).next_to(rim + P(0, -.02 * u), m.UP, buff=0)]
            return m.VGroup(*parts).set_z_index(8)
        bal = balance(0)
        self.play(m.FadeOut(V), m.FadeOut(outward), m.FadeIn(bal), run_time=.45)

        t_a = self.time
        t_prize = self.cue(5, '백만달러') - .15
        t5 = self.cue(6) - .3 - t_a
        t_back = t_a + t5 - .75
        K_SMALL = .58

        def size_at(t):
            if t < t_prize:
                return 1.
            if t < t_back:
                return 1 - (1 - K_SMALL) * m.smooth(min(1., (t - t_prize) / .4))
            return K_SMALL + (1 - K_SMALL) * m.smooth(min(1., (t - t_back) / .55))

        def rock(mob, a):
            # a lively start that settles into a slow, undecided sway
            th = math.radians(9) * math.sin(2 * math.pi * 1.3 * a) * (1 - .45 * a)
            mob.become(balance(th, size_at(t_a + a * t5)))
        prize = self.put(plate(tex(r"\$1{,}000{,}000", 64), .1), 0, -.35).set_z_index(9)
        s5, len5 = self.seq(t_prize - t_a, m.FadeIn(prize, scale=.9, run_time=.4))
        s5, len5 = self.seq(s5, t_back - t_a - len5, m.FadeOut(prize, scale=.9, run_time=.4))
        s5, _ = self.seq(s5, t5 - len5)
        self.play(m.UpdateFromAlphaFunc(bal, rock, run_time=t5, rate_func=m.linear), s5, run_time=t5)
        bal.become(balance(0))

        # ── 6. p. 5: Nečas–Růžička–Šverák (1996) rule out θ = 0 ────────────────────────────
        gone = [*eq3, termA, termV, lab_v, lab_p, lab_a, lab_n, bal, no_force, blow]
        self.fly(self.view(5, 80, 150, 532, 196, at=(0, 3.3), fill=8.6), .85, lift=1.6,
                 extra=[m.FadeOut(x, run_time=.3) for x in gone])
        zz = self.z()
        nrs = m.VGroup(self.mark(5, 276.1, 169.4, 529.5, 179.1, YELLOW, .45),
                       self.mark(5, 82.8, 182.4, 270.6, 192.0, YELLOW, .45))
        LC, RD = self.scr(0, -1.45), 3.2 * zz
        head_l = self.put(label('1996', 38, INK), -1.1, 2.45).set_z_index(7)
        th_l = self.put(tex(r"\theta = 0^\circ", 56, RED), 1.1, 2.45).set_z_index(7)
        VL = self.section(RD, LC)
        spot6 = self.spot(5, 80, 167, 532, 193)
        self.play(m.FadeIn(spot6), m.FadeIn(nrs[0]), m.FadeIn(nrs[1]), m.FadeIn(head_l),
                  m.FadeIn(VL, scale=.95), run_time=.45)
        self.at(6, '그대로', lead=.1)
        self.play(m.FadeIn(th_l, shift=.1 * zz * m.DOWN), run_time=.3)
        vb = VL.copy()
        t_x = self.cue(6, '없다고') - .1

        def shrink_only(x, a):
            x.become(vb.copy().scale(1 - .22 * a, about_point=LC))     # shrinks only, but stays big (Ray: too small at 25 s)
        self.play(m.UpdateFromAlphaFunc(VL, shrink_only), run_time=t_x - self.time, rate_func=m.smooth)
        xr = 1.7 * zz
        cross = m.VGroup(m.Line(LC + P(-xr, -xr), LC + P(xr, xr), color=RED, stroke_width=16 * zz),
                         m.Line(LC + P(-xr, xr), LC + P(xr, -xr), color=RED, stroke_width=16 * zz)).set_z_index(9)
        vb = VL.copy()
        t6 = self.cue(7) - .1 - self.time

        def creep(x, a):
            x.become(vb.copy().scale(1 - .08 * a, about_point=LC).set_opacity(1 - .3 * a))
        s6, len6 = self.seq(m.Create(cross[0], run_time=.18), m.Create(cross[1], run_time=.18), .4,
                            m.Indicate(th_l, color=RED, scale_factor=1.1, run_time=.7))
        s6, _ = self.seq(s6, t6 - len6)
        self.play(s6, m.UpdateFromAlphaFunc(VL, creep, run_time=t6), run_time=t6)

        # ── 7. 2026: Fig. 3 itself, as printed on p. 72 ───────────────────────────────────
        self.until(self.cue(7) - .15)
        gone6 = [spot6, nrs, head_l, th_l, VL, cross]
        fig3 = lifted(72, g3, pad=4, cut=True).set_z_index(3)          # Fig. 3 as printed, colour bar and all
        self.fly(self.view(72, *g3, at=(0, -.6), fill=7.6, fill_h=7.6), .9, lift=1.5,
                 extra=[m.FadeOut(x, run_time=.35) for x in gone6] + [m.FadeIn(fig3, run_time=.6)])
        zz = self.z()
        head_r = scaled(label('2026', 34, INK), zz).move_to(W(72, 223.4, 113)).set_z_index(7)   # empty top corners of the plot
        th_r = scaled(tex(r"\theta = 9.5^\circ", 46, ORANGE), zz).move_to(W(72, 356.6, 113)).set_z_index(7)
        self.play(m.FadeIn(head_r), run_time=.35)          # Fig. 3 as it sits on the page, no fade around
        self.at(7, '돌면서', lead=.1)
        self.play(m.FadeIn(th_r, shift=.1 * zz * m.DOWN), run_time=.4)
        self.drift(self.cue(8) - .85, .96)

        # zoom into its disc; the disc lifts off the page
        z8 = R_PAGE / 3.0                                                       # pattern radius 3 screen units
        target8 = frame_for(C, (0, -.75), z8)
        self.fly(target8, max(.6, self.cue(8) - .05 - self.time), lift=1.0,
                 extra=[m.FadeOut(x, run_time=.35) for x in (head_r, th_r)])
        zz = self.z()
        R0 = R_PAGE
        V = self.section(R0, C)
        self.add(V)
        self.play(m.FadeOut(fig3), run_time=.3)                        # back to the evenly faded page

        # ── 8. one repeat, slowly: θ = 9.5°, r × 0.91, same shape, u × 1.09 ──────────────────
        R, rot = R0, 0.
        slots = [(-2.15, 3.95), (2.15, 3.95), (-2.15, 2.95), (2.15, 2.95)]
        pa = self.put(tex(r"\theta = 9.5^\circ", 60, ORANGE), *slots[0]).set_z_index(10)
        pb = self.put(tex(r"r \times 0.91", 60, BLUE), *slots[1]).set_z_index(10)
        pc = self.put(tex(r"u \times 1.09", 60, NAVY), *slots[2]).set_z_index(10)
        pd = self.put(tex(r"\Delta t \times 0.84", 60, ORANGE), *slots[3]).set_z_index(10)
        ghost = V.copy().set_opacity(.28).set_z_index(5)
        a_mark = 3 * math.pi / 4
        tip0 = C + P(.93 * R * math.cos(a_mark), .93 * R * math.sin(a_mark))
        mark = m.Dot(tip0, radius=.12 * zz, color=ORANGE).set_z_index(12)
        ray0 = m.DashedLine(C, C + (tip0 - C) * 1.2, color=SUB, stroke_width=3 * zz).set_z_index(8)
        self.add(ghost)
        self.play(m.FadeIn(mark, scale=.5), m.Create(ray0), run_time=.3)

        def upd_mark(mob, a):
            c_, s_ = math.cos(TURN * a), math.sin(TURN * a)
            v = tip0 - C
            mob.move_to(C + P(c_ * v[0] - s_ * v[1], s_ * v[0] + c_ * v[1]) * SHRINK ** a)
        b = V.copy()
        R_ = R

        def upd_v(mob, a):
            mob.become(b.copy().rotate(TURN * a, about_point=C).scale(SHRINK ** a, about_point=C))
        arc_r = np.linalg.norm(tip0 - C) * 1.1
        ang = m.Arc(radius=arc_r, start_angle=a_mark, angle=TURN, arc_center=C, color=ORANGE,
                    stroke_width=7 * zz).set_z_index(10)
        self.play(m.UpdateFromAlphaFunc(V, upd_v), m.UpdateFromAlphaFunc(mark, upd_mark), m.Create(ang),
                  m.FadeIn(pa, shift=.12 * zz * m.DOWN), run_time=self.cue(8, '영점구일배로') - .3 - self.time,
                  rate_func=m.smooth)
        R, rot = R * SHRINK, rot + TURN
        ray1 = m.DashedLine(C, C + (mark.get_center() - C) * 1.2 / SHRINK, color=ORANGE,
                            stroke_width=3 * zz).set_z_index(8)
        self.add(ray1)
        out0 = m.DashedVMobject(m.Circle(radius=R_, arc_center=C).set_stroke(SUB, 3 * zz), num_dashes=48).set_z_index(8)
        out1 = m.Circle(radius=R_ * SHRINK, arc_center=C).set_stroke(BLUE, 5 * zz).set_z_index(8)
        self.play(m.Create(out0), m.Create(out1), m.FadeIn(pb, shift=.12 * zz * m.DOWN), run_time=.5)
        self.at(8, '똑같은', lead=.35)
        gb = ghost.copy()

        def land(mob, a):
            mob.become(gb.copy().rotate(TURN * a, about_point=C).scale(SHRINK ** a, about_point=C)
                       .set_opacity(.28 + .5 * a))
        self.play(m.UpdateFromAlphaFunc(ghost, land), run_time=.75, rate_func=m.smooth)
        ring = m.Circle(radius=R * 1.04, arc_center=C).set_stroke(GREEN, 7 * zz).set_z_index(10)
        self.play(m.FadeOut(ghost), m.Create(ring), run_time=.4)
        self.play(m.FadeOut(ring), run_time=.3)
        self.at(8, '속도는', lead=.15)
        arrows = self.speed_arrows(R, rot, C, 0, zz)
        self.play(*[m.GrowArrow(a) for a in arrows], run_time=.35)
        self.at(8, '일점영구배', lead=.15)
        n = 1
        self.play(m.Transform(arrows, self.speed_arrows(R, rot, C, n, zz)), m.FadeIn(pc, shift=.12 * zz * m.DOWN),
                  run_time=.55)
        marks8 = [mark, ray0, ray1, ang, out0, out1]
        self.play(m.Indicate(pc, color=NAVY, scale_factor=1.1), run_time=max(.3, min(.8, self.cue(9) - .3 - self.time)))

        def step(run, n_from, rate=m.smooth, extra=()):
            nonlocal R, rot
            b = V.copy()
            R_s, rot_s = R, rot

            def upd(mob, a):
                mob.become(b.copy().rotate(TURN * a, about_point=C).scale(SHRINK ** a, about_point=C))

            def upd_ar(mob, a):
                mob.become(self.speed_arrows(R_s * SHRINK ** a, rot_s + TURN * a, C, n_from + a, zz))
            anims = [m.UpdateFromAlphaFunc(V, upd), *extra]
            if arrows in self.mobjects:
                anims.append(m.UpdateFromAlphaFunc(arrows, upd_ar))
            self.play(*anims, run_time=run, rate_func=rate)
            R, rot = R * SHRINK, rot + TURN

        # ── 9. endless repeats, Δt × 0.84: time bars at the bottom ──────────────────────────
        self.until(self.cue(9))
        self.play(*[m.FadeOut(x) for x in marks8], run_time=.3)
        AX_Y, X0, X1 = -4.35, -3.8, 3.8
        L0 = (X1 - X0) * (1 - TIME) * zz
        axis = m.Line(self.scr(X0, AX_Y), self.scr(X1 + .25, AX_Y), color=FAINT, stroke_width=3 * zz).set_z_index(8)
        t0_tick = m.Line(self.scr(X0, AX_Y - .18), self.scr(X0, AX_Y + .18), color=INK, stroke_width=4 * zz).set_z_index(9)
        self.play(m.Create(axis), m.FadeIn(t0_tick), run_time=.3)
        bars, x_at = [], [self.scr(X0, AX_Y)[0]]
        y_ax = self.scr(0, AX_Y)[1]

        def bar_line(k, a, L):
            return m.Line(P(a, y_ax), P(a + L, y_ax), color=ORANGE if k % 2 == 0 else ORANGE_L,
                          stroke_width=22 * zz).set_z_index(9)

        def bar(k):
            L = L0 * TIME ** k
            ln = bar_line(k, x_at[-1], L)
            x_at.append(x_at[-1] + L)
            return ln

        self.at(9, '반복은', lead=.05)
        t_stop = self.cue(9, '줄어듭니다', frac=.85)
        t_pd = self.cue(9, '영점팔사배로') - .15
        d0 = max(.55, min(.85, (t_stop - self.time) * (1 - TIME) / (1 - TIME ** 6)))
        k = 0
        while True:
            d = d0 * TIME ** k
            if self.time + d > t_stop + .05 or k >= 8:
                break
            bk = bar(k)
            bars.append(bk)
            extra = [m.Create(bk)]
            if self.time <= t_pd < self.time + d:
                extra.append(m.FadeIn(pd, shift=.12 * zz * m.DOWN))
            step(d, n, rate=m.linear, extra=extra)
            n += 1
            k += 1
        if pd not in self.mobjects:
            self.play(m.FadeIn(pd, shift=.12 * zz * m.DOWN), run_time=.3)

        # ── 10. T = t0 + 0.84 t0 + … = t0/(1−0.84) < ∞,  u × 1.09ⁿ → ∞ ────────────────────
        self.until(self.cue(10))
        sum1 = tex(r"T = t_0 + 0.84\,t_0 + 0.84^2\,t_0 + \cdots", 56)
        sum2 = tex(r"= \frac{t_0}{1 - 0.84} \approx 6\,t_0 < \infty", 56)
        k_sum = min(1., 8.4 / sum1.width)
        sum1.scale(k_sum)
        sum2.scale(k_sum)
        top = m.VGroup(sum1, sum2).arrange(m.DOWN, buff=.3)
        sum2.align_to(sum1, m.LEFT).shift(.75 * m.RIGHT)
        self.put(top, 0, 3.4).set_z_index(10)
        spd = self.put(tex(r"u \times 1.09^{\,n}", 60, NAVY), 0, 1.15).set_z_index(10)
        self.play(m.FadeOut(arrows), m.FadeOut(pa), m.FadeOut(pb), m.FadeOut(pd),
                  m.ReplacementTransform(pc, spd), run_time=.35)

        t_start = self.time
        rest = self.cue(10, '유한하고') + .3 - t_start
        n_more = 40
        wts = np.array([TIME ** (k + j) for j in range(n_more)])
        cum = np.concatenate([[0.], np.cumsum(wts / wts.sum() * rest)])
        j_vis = sum(1 for j in range(n_more) if R * SHRINK ** j / R0 > .38)   # visible shrinks before 「한 점으로」
        segs, xa = [], x_at[-1]
        for j in range(n_more):
            L = L0 * TIME ** (k + j)
            segs.append((xa, L))
            xa += L
        blines = [bar_line(k + j, a0, L) for j, (a0, L) in enumerate(segs)]
        for bl in blines:
            bl.set_stroke(opacity=0)
        self.add(*blines)
        holder = m.VGroup(*blines)
        vb = V.copy()

        def done(tau):
            j = min(int(np.searchsorted(cum, tau, side='right')) - 1, n_more - 1)
            return j + min(1., (tau - cum[j]) / (cum[j + 1] - cum[j]))

        def grow(_, a):
            s = done(a * rest)
            V.become(vb.copy().rotate(TURN * s, about_point=C).scale(SHRINK ** min(s, j_vis), about_point=C))
            for j, (bl, (a0, L)) in enumerate(zip(blines, segs)):
                fr = min(1., s - j)
                if fr > 1e-3:
                    bl.put_start_and_end_on(P(a0, y_ax), P(a0 + L * fr, y_ax))
                    bl.set_stroke(opacity=1)
        t_s1, t_s2 = self.cue(10, '끝없는') - .1, self.cue(10, '다') - .1
        s10, len10 = self.seq(t_s1 - t_start, m.Write(sum1, run_time=1.1),
                              t_s2 - max(t_s1, t_start) - 1.1, m.Write(sum2, run_time=.9))
        assert len10 <= rest + .3, (len10, rest)
        rest = max(rest, len10)
        s10, _ = self.seq(s10, rest - len10)
        self.play(m.UpdateFromAlphaFunc(holder, grow, run_time=rest, rate_func=m.linear), s10, run_time=rest)
        bars += blines
        x_end = self.scr(X1, AX_Y)[0]
        fill_end = m.Line(P(xa, y_ax), P(x_end, y_ax), color=ORANGE, stroke_width=22 * zz).set_z_index(9)
        T_tick = m.Line(P(x_end, y_ax - .3 * zz), P(x_end, y_ax + .3 * zz), color=INK, stroke_width=6 * zz).set_z_index(10)
        T_lab = scaled(tex("T", 56), zz).next_to(T_tick, m.UP, buff=.12 * zz).set_z_index(10)
        self.add(fill_end)
        self.play(m.FadeIn(T_tick), m.FadeIn(T_lab), m.Indicate(sum2[0][-2:], color=ORANGE), run_time=.45)
        self.at(10, '점으로', lead=.25)
        vb = V.copy()
        spd_inf = self.put(tex(r"u \times 1.09^{\,n} \to \infty", 60, NAVY), 0, 1.15).set_z_index(10)

        def collapse(mob, a):
            mob.become(vb.copy().rotate(14 * TURN * a * a, about_point=C).scale(max(.01, 1 - a), about_point=C))
        self.play(m.UpdateFromAlphaFunc(V, collapse),
                  run_time=max(.8, min(1.3, self.cue(10, '무한대가') - .2 - self.time)), rate_func=m.linear)
        dot = m.Dot(C, radius=.09 * zz, color=NAVY).set_z_index(10)
        self.add(dot)
        self.remove(V)
        self.at(10, '무한대가', lead=.15)
        self.play(m.TransformMatchingTex(spd, spd_inf), m.Flash(dot, color=BLUE, line_length=.4 * zz), run_time=.5)
        self.play(m.Indicate(spd_inf[0][-1:], color=BLUE, scale_factor=1.4), run_time=.55)

        # ── 11. 이 논문이 맞다면 … 방정식도 어느 순간 답을 내지 못하게: equation (1.1), then all of p. 1 ──
        self.until(self.cue(11) - .1)
        timeline = [axis, t0_tick, T_tick, T_lab, fill_end, dot, top, spd_inf] + bars
        self.fly(self.view(1, *EQ, at=(0, .3), fill=8.4), 1.0, lift=1.5,
                 extra=[m.FadeOut(x, run_time=.4) for x in timeline])
        eq11 = eq_pieces()
        self.play(*[m.FadeIn(x) for x in eq11], run_time=.3)
        self.drift(self.cue(11, '답을') - .15, .97)
        fig_e = hook_layers()                                           # back to the first frame: loops
        self.fly(START, 1.1, lift=1.25, extra=[m.FadeOut(x, run_time=.5) for x in eq11] + [m.FadeIn(fig_e, run_time=.6)])
        self.until(self.total)
