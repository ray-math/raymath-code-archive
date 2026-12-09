"""Erdős #106: 17 squares in the unit square with side sum 4.000124 > 4.

Blue is the counted quantity (side lengths and the running sum above the board), orange is the
one tilted square, grey squares are the axis-parallel ones. Red only marks real failures: an
overlapping square bouncing out, and the struck-out conjecture "<= 4 ?". The 17-square layout
is rebuilt in exact fractions from the Sprite143 table and checked (inside, pairwise disjoint,
sum = 2190452873/547596200) before anything is drawn.
"""
import json, math, os
from fractions import Fraction as F
from pathlib import Path
import manimgx as m
import numpy as np

BLUE, ORANGE, RED = '#245CB0', '#E87524', '#E02020'
INK, GRAY, SUB, FAINT = '#111111', '#A2A5AC', '#6A7077', '#C9CCD1'
SQ_FILL = '#E3E5E9'
WAVE = '#A9C0E6'                            # light blue for the counting wave over squares
TOP, BOT, LFT, RGT = 4.5, -4.9, -4.3, 4.3   # body box (12-02 layout)

L = 5.2                                     # unit square side on screen
X0, Y0 = -L / 2, -3.3                       # lower-left corner of the unit square (top at 1.9)
CNT_Y = 3.75                                # counter row
BAR_Y0, BAR_H = -4.3, .42                   # area bar (sentence 4)

# ── exact layout ────────────────────────────────────────────────────────────────────────────
CS, SN = F(255, 257), F(32, 257)
A_ = F(96363407, 219038480)
U_ = F(211886647, 1095192400)
B_ = F(67482597, 273798100)
S_ = F(189738217, 1095192400)
assert CS * CS + SN * SN == 1 and A_ - B_ == U_ and S_ == U_ / (CS + SN)


def axis_sq(x, y, w):
    return [(x, y), (x + w, y), (x + w, y + w), (x, y + w)]


def grid_cell(i, j):
    return axis_sq(F(i, 4), F(j, 4), F(1, 4))


def target_for_cell(i, j):
    """Where grid cell (i, j) of the 1/4 grid goes in the 17-square layout."""
    if i == 0:
        return axis_sq(F(0), F(j, 4), F(1, 4)), F(1, 4)
    if i == 1:
        c2 = A_ - F(1, 4)
        if j < 3:
            return axis_sq(F(1, 4), j * c2, c2), c2
        tl = F(3, 4) - 2 * B_
        return axis_sq(F(1, 4), 1 - tl, tl), tl
    k = i - 2
    if j < 2:
        h = (1 - A_) / 2
        return axis_sq(A_ + k * h, j * h, h), h
    if j == 2:
        return axis_sq(1 - 2 * U_ + k * U_, 1 - A_, U_), U_
    return axis_sq(1 - 2 * B_ + k * B_, 1 - B_, B_), B_


BOX_X, BOX_Y = 1 - 3 * U_, 1 - A_           # u x u box holding the tilted square
_d = S_ * SN
TILT = [(BOX_X + _d, BOX_Y), (BOX_X + U_, BOX_Y + _d), (BOX_X + U_ - _d, BOX_Y + U_), (BOX_X, BOX_Y + U_ - _d)]
CELLS = [(i, j) for i in range(4) for j in range(4)]
TARGETS = {c: target_for_cell(*c) for c in CELLS}


def _normals(Pp):
    return [(Pp[(k + 1) % 4][1] - Pp[k][1], Pp[k][0] - Pp[(k + 1) % 4][0]) for k in range(4)]


def _disjoint(Pp, Q):
    for nx, ny in _normals(Pp) + _normals(Q):
        a = [nx * x + ny * y for x, y in Pp]
        b = [nx * x + ny * y for x, y in Q]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False


_all = [TARGETS[c][0] for c in CELLS] + [TILT]
assert all(0 <= x <= 1 and 0 <= y <= 1 for Pp in _all for x, y in Pp)
assert all(_disjoint(_all[i], _all[j]) for i in range(17) for j in range(i + 1, 17))
SUM16 = sum(TARGETS[c][1] for c in CELLS)
SUM17 = SUM16 + S_
assert SUM17 == F(2190452873, 547596200)
assert (TILT[1][0] - TILT[0][0]) ** 2 + (TILT[1][1] - TILT[0][1]) ** 2 == S_ * S_

# sentence-4 alternative: one 1/2 square, eleven 1/4 squares, four 1/8 squares (sum 3.75)
ALT = [axis_sq(F(0), F(1, 2), F(1, 2))]
ALT += [grid_cell(i, j) for i in range(4) for j in range(4) if not (i < 2 and j >= 2) and (i, j) != (3, 0)]
ALT += [axis_sq(F(3, 4) + F(a, 8), F(b, 8), F(1, 8)) for a in range(2) for b in range(2)]
assert len(ALT) == 16
assert all(_disjoint(ALT[i], ALT[j]) for i in range(16) for j in range(i + 1, 16))
assert sum(Pp[1][0] - Pp[0][0] for Pp in ALT) == F(15, 4)
assert sum((Pp[1][0] - Pp[0][0]) ** 2 for Pp in ALT) == 1

# sentence-6 alternative with 17 squares: one 1/2, ten 1/4, six 1/8 (sum 3.75)
ALT17 = [axis_sq(F(0), F(1, 2), F(1, 2))]
ALT17 += [grid_cell(i, j) for i in range(4) for j in range(4) if not (i < 2 and j >= 2) and j > 0 or i < 2 and j == 0]
ALT17 += [axis_sq(F(3, 4) + F(a, 8), F(b, 8), F(1, 8)) for a in range(2) for b in range(2)]
ALT17 += [axis_sq(F(1, 2) + F(a, 8), F(0), F(1, 8)) for a in range(2)]
assert len(ALT17) == 17
assert all(_disjoint(ALT17[i], ALT17[j]) for i in range(17) for j in range(i + 1, 17))
assert all(0 <= x <= 1 and 0 <= y <= 1 for Pp in ALT17 for x, y in Pp)
assert sum(Pp[1][0] - Pp[0][0] for Pp in ALT17) == F(15, 4)


def P(x, y):
    return np.array([float(x), float(y), 0.])


def scr(p, mag=1.0, uc=None, sc=None):
    """Unit coords -> screen. With mag/uc/sc: magnified view centred at unit uc -> screen sc."""
    if uc is None:
        return P(X0 + L * float(p[0]), Y0 + L * float(p[1]))
    return P(sc[0] + L * mag * (float(p[0]) - uc[0]), sc[1] + L * mag * (float(p[1]) - uc[1]))


def inside(*things):
    for o in things:
        assert o.get_top()[1] <= TOP + .02 and o.get_bottom()[1] >= BOT - .02, (o.get_top()[1], o.get_bottom()[1])
        assert o.get_left()[0] >= LFT - .02 and o.get_right()[0] <= RGT + .02, (o.get_left()[0], o.get_right()[0])


def clip(poly, x0, x1, y0, y1):
    """Sutherland-Hodgman clip of a convex polygon (floats) to an axis-aligned rectangle."""
    pts = [(float(x), float(y)) for x, y in poly]
    for k, lim, keep in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            ina, inb = keep * (a[k] - lim) >= 0, keep * (b[k] - lim) >= 0
            if ina:
                out.append(a)
            if ina != inb:
                t = (lim - a[k]) / (b[k] - a[k])
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        pts = out
        if not pts:
            return []
    return pts


def fmt(v, nd=None):
    if nd is not None:
        return f"{float(v):.{nd}f}"
    s = f"{float(v):.4f}".rstrip('0').rstrip('.')
    return s


class Short(m.Scene):
    def setup(self):
        d = Path(os.environ["SHORTS_KIT_SHORT"])
        tag = os.getenv("SHORTS_KIT_TAG", "")
        v = json.loads((d / ("voice@" + tag + ".json" if tag else "voice.json")).read_text())
        self.lines, self.total = v["lines"], v["total"]
        a = json.loads((d / "script.json").read_text())["lines"]
        assert len(a) == len(self.lines) == 10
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
        line = self.lines[n - 1]
        if key:
            k = key.replace(' ', '')
            for w in self.words(n):
                if k in w['w'].replace(' ', ''):
                    return line["start"] + w['s']
        return line["start"] + frac * line["dur"]

    def at(self, n, key=None, frac=0.0, lead=0.0):
        self.until(self.cue(n, key, frac) - lead)

    # ── drawing helpers ────────────────────────────────────────────────────────
    def sq(self, poly, fill=SQ_FILL, stroke=INK, w=2.4, z=2, **kw):
        return (m.Polygon(*[scr(p, **kw) for p in poly]).set_fill(fill, 1).set_stroke(stroke, w).set_z_index(z))

    def side(self, poly, k=0, color=BLUE, w=9, z=5, **kw):
        a, b = poly[k], poly[(k + 1) % 4]
        return m.Line(scr(a, **kw), scr(b, **kw), color=color, stroke_width=w).set_z_index(z)

    def counter(self, v, nd=None, x=0.0, align=None):
        t = m.MathTex(fmt(v, nd), font_size=84, color=BLUE).set_z_index(8)
        t.move_to(P(x, CNT_Y))
        if align is not None:
            t.shift(P(align - t.get_right()[0], 0))
        return t

    def count_up(self, mob_holder, v0, v1, run, nd=None, align=None, x=0.0, steps=None):
        """Animate the counter from v0 to v1 (mob_holder is a 1-element list)."""
        last = [None]

        def upd(mob, a):
            v = v0 + (v1 - v0) * a
            if steps:
                v = v0 + (v1 - v0) * round(a * steps) / steps
            s = fmt(v, nd)
            if s != last[0]:
                last[0] = s
                mob.become(self.counter(v, nd, x=x, align=align))
        return m.UpdateFromAlphaFunc(mob_holder[0], upd, run_time=run, rate_func=m.linear)

    # ── scene ──────────────────────────────────────────────────────────────────
    def construct(self):
        frame = (m.Square(side_length=L).move_to(scr((.5, .5))).set_stroke(INK, 4).set_fill(opacity=0).set_z_index(4))
        inside(frame)

        def packing():
            g = {c: self.sq(TARGETS[c][0]) for c in CELLS}
            t = self.sq(TILT, fill=ORANGE, z=3)
            return g, t

        # ── 1. 답의 모양: 17개 배치, 기울어진 하나가 깜박인다 ────────────────────────────
        g17, tilt = packing()
        self.add(frame, *g17.values(), tilt)
        self.at(1, '문제', lead=.1)
        self.play(m.Indicate(tilt, color=ORANGE, scale_factor=1.35), run_time=.7)
        self.at(1, '풀었습니다', lead=.1)
        self.play(m.Indicate(tilt, color=ORANGE, scale_factor=1.35), run_time=.7)

        # ── 2. 단위정사각형에 겹치지 않게 넣고 변의 길이를 더한다 ─────────────────────────
        self.until(self.cue(2))
        self.play(*[m.FadeOut(x) for x in g17.values()], m.FadeOut(tilt), run_time=.35)
        one = m.MathTex('1', font_size=60, color=INK).next_to(frame, m.DOWN, buff=.14).set_z_index(6)
        self.at(2, '일인', lead=.1)
        self.play(m.Indicate(frame, color=INK, scale_factor=1.02), m.FadeIn(one), run_time=.5)
        sqA = axis_sq(F(0), F(1, 2), F(1, 2))
        sqB = axis_sq(F(1, 2), F(3, 4), F(1, 4))
        sqC = axis_sq(F(3, 10), F(11, 20), F(1, 3))
        mA, mB, mC = self.sq(sqA), self.sq(sqB), self.sq(sqC, z=3)
        self.at(2, '안에', lead=.1)
        self.play(frame.animate.set_fill(WAVE, .35), run_time=.25)
        self.play(frame.animate.set_fill(WAVE, 0), run_time=.3)
        self.at(2, '작은', lead=.1)
        self.play(m.FadeIn(mA, shift=P(1.4, 0)), run_time=.4)
        self.play(m.FadeIn(mB, shift=P(-1.0, 0)), run_time=.35)
        self.at(2, '겹치지', lead=.05)
        self.play(m.FadeIn(mC, shift=P(.9, -.9)), run_time=.3)
        self.play(mC.animate.set_fill(RED, .85).set_stroke(RED, 3), run_time=.15)
        self.play(mC.animate.shift(P(1.6, -1.6)).set_opacity(0), run_time=.4)
        self.remove(mC)
        cnt = [self.counter(0)]
        self.at(2, '변의', lead=.1)
        eA, eB = self.side(sqA), self.side(sqB)
        self.play(m.Create(eA), m.FadeIn(cnt[0]), run_time=.35)
        self.play(self.count_up(cnt, 0, .5, .35))
        self.play(m.Create(eB), run_time=.3)
        self.play(self.count_up(cnt, .5, .75, .3))

        # ── 3. 4분의 1짜리 16개: 변 하나씩 켜지며 합 4 ────────────────────────────────────
        self.until(self.cue(3))
        self.play(*[m.FadeOut(x) for x in (mA, mB, eA, eB)], m.Transform(cnt[0], self.counter(0)), run_time=.3)
        cnt[0].become(self.counter(0))
        grid = {c: self.sq(grid_cell(*c)) for c in CELLS}
        order = [(i, j) for j in reversed(range(4)) for i in range(4)]
        q14 = m.MathTex(r'\frac{1}{4}', font_size=50, color=INK).set_z_index(6)
        q14.next_to(grid[order[0]], m.LEFT, buff=.2)
        inside(q14)
        self.at(3, '사분의일인', lead=.1)
        self.play(m.FadeIn(grid[order[0]], scale=.6), m.FadeIn(q14, shift=P(.3, 0)), run_time=.45)
        self.at(3, '정사각형', lead=.05)
        self.play(m.LaggedStart(*[m.FadeIn(grid[c], scale=.7) for c in order[1:]], lag_ratio=.08), run_time=.9)
        self.at(3, '열여섯개를', lead=.15)
        self.play(m.LaggedStart(*[m.Indicate(grid[c], color=WAVE, scale_factor=1.06) for c in order],
                                lag_ratio=.12), run_time=.85)
        self.at(3, '변의', lead=.1)
        edges = {c: self.side(grid_cell(*c)) for c in CELLS}
        t_end = self.cue(3, '사입니다', frac=.85) - .05
        run = max(1.2, min(2.2, t_end - self.time))
        self.play(m.LaggedStart(*[m.Create(edges[c]) for c in order], lag_ratio=.6),
                  self.count_up(cnt, 0, 4, run, steps=16), run_time=run)
        cnt[0].become(self.counter(4))
        self.play(m.Indicate(cnt[0], color=BLUE, scale_factor=1.2), run_time=.4)

        # ── 4. 넓이의 합은 1을 넘지 못한다 → 어떻게 넣어도 4를 넘지 못한다 ────────────────────
        self.until(self.cue(4))
        self.play(*[m.FadeOut(e) for e in edges.values()], m.FadeOut(q14), run_time=.25)
        bar = (m.Rectangle(width=L, height=BAR_H).move_to(P(0, BAR_Y0 + BAR_H / 2))
               .set_stroke(INK, 3).set_fill(opacity=0).set_z_index(4))
        bar_one = m.MathTex('1', font_size=52, color=INK).next_to(bar, m.RIGHT, buff=.15).set_z_index(6)
        self.remove(one)
        self.play(m.FadeIn(bar), m.FadeIn(bar_one), run_time=.3)

        def bar_segments(polys):
            segs, x = [], -L / 2
            for Pp in polys:
                w = float((Pp[1][0] - Pp[0][0]) ** 2) * L
                segs.append(m.Rectangle(width=w, height=BAR_H).move_to(P(x + w / 2, BAR_Y0 + BAR_H / 2))
                            .set_fill(SQ_FILL, 1).set_stroke(INK, 1.6).set_z_index(3))
                x += w
            return segs

        segs = bar_segments([grid_cell(*c) for c in order])
        self.play(m.LaggedStart(*[m.TransformFromCopy(grid[c], s) for c, s in zip(order, segs)], lag_ratio=.12),
                  run_time=1.0)
        self.at(4, '넘지', lead=.1)
        wall = m.Line(P(L / 2, BAR_Y0 - .12), P(L / 2, BAR_Y0 + BAR_H + .12), color=INK, stroke_width=10).set_z_index(6)
        self.play(m.Create(wall), m.Indicate(bar_one, color=INK, scale_factor=1.3), run_time=.4)
        self.at(4, '어떻게', lead=.1)
        alt = [self.sq(Pp) for Pp in ALT]
        segs2 = bar_segments(ALT)
        self.play(*[m.FadeOut(x) for x in grid.values()], *[m.FadeOut(s) for s in segs], run_time=.3)
        self.play(m.LaggedStart(*[m.FadeIn(x, scale=.8) for x in alt], lag_ratio=.06),
                  m.LaggedStart(*[m.FadeIn(s) for s in segs2], lag_ratio=.06), run_time=.7)
        self.at(4, '변의', lead=.1)
        alt_edges = [self.side(Pp) for Pp in ALT]
        self.play(m.LaggedStart(*[m.Create(e) for e in alt_edges], lag_ratio=.3),
                  self.count_up(cnt, 0, 3.75, .9), run_time=.9)
        cnt[0].become(self.counter(3.75))
        le4 = m.MathTex(r'\le 4', font_size=84, color=INK).set_z_index(8)
        self.at(4, '못합니다', lead=.2)
        c_shift = self.counter(3.75, align=-.15)
        le4.move_to(P(0, CNT_Y)).shift(P(.15 - le4.get_left()[0], 0))
        self.play(m.Transform(cnt[0], c_shift), m.FadeIn(le4, shift=P(-.3, 0)), run_time=.4)

        # ── 5. 한 칸을 절반짜리 두 개로: 17개, 합은 그대로 4 ─────────────────────────────
        self.until(self.cue(5))
        grid = {c: self.sq(grid_cell(*c)) for c in CELLS}
        self.play(*[m.FadeOut(x) for x in alt + alt_edges + segs2 + [bar, bar_one, wall, le4]],
                  *[m.FadeIn(x) for x in grid.values()], m.Transform(cnt[0], self.counter(4)), run_time=.45)
        cnt[0].become(self.counter(4))
        SPLIT = (3, 3)
        halves = [axis_sq(F(3, 4), F(3, 4), F(1, 8)), axis_sq(F(7, 8), F(3, 4), F(1, 8))]
        m_halves = [self.sq(h) for h in halves]
        self.at(5, '절반', lead=.1)
        self.play(m.Indicate(grid[SPLIT], color=BLUE, scale_factor=1.12), run_time=.45)
        self.play(m.ReplacementTransform(grid[SPLIT], m.VGroup(*m_halves)), run_time=.5)
        seventeen = [grid[c] for c in order if c != SPLIT] + m_halves
        self.at(5, '열일곱개를', lead=.1)
        self.play(m.LaggedStart(*[m.Indicate(x, color=WAVE, scale_factor=1.06) for x in seventeen],
                                lag_ratio=.12), run_time=.9)
        self.at(5, '합은', lead=.1)
        h_edges = [self.side(h) for h in halves]
        self.play(*[m.Create(e) for e in h_edges], run_time=.35)
        eq8 = m.MathTex(r'\frac{1}{8}+\frac{1}{8}=\frac{1}{4}', font_size=60, color=BLUE).set_z_index(6)
        eq8.move_to(P(0, Y0 - .3 - (eq8.get_top()[1] - eq8.get_bottom()[1]) / 2))
        inside(eq8)
        assert eq8.get_top()[1] <= Y0 - .25
        self.at(5, '그대로', lead=.15)
        flies = [e.copy() for e in h_edges]
        self.play(*[f.animate.move_to(eq8.get_center()).set_opacity(.25) for f in flies], run_time=.35)
        self.play(m.FadeIn(eq8, scale=.8), *[m.FadeOut(f) for f in flies], run_time=.3)
        self.at(5, '사입니다', lead=.1)
        self.play(m.Indicate(cnt[0], color=BLUE, scale_factor=1.2), run_time=.45)

        # ── 6. 17개여도 4를 넘지 못할 거라는 추측: 「≤ 4 ?」 회색 ─────────────────────────
        self.until(self.cue(6))
        self.play(*[m.FadeOut(e) for e in h_edges], m.FadeOut(eq8), run_time=.25)
        c_le = m.MathTex(r'\le 4', font_size=84, color=GRAY).set_z_index(8)
        c_le.move_to(P(0, CNT_Y)).shift(P(.15 - c_le.get_left()[0], 0))
        c_q = m.MathTex('?', font_size=84, color=GRAY).set_z_index(8)
        c_q.move_to(P(0, CNT_Y)).shift(P(c_le.get_right()[0] + .14 - c_q.get_left()[0], 0))
        cond = m.VGroup(c_le, c_q)
        home = [x.copy() for x in seventeen]
        free = list(range(17))
        alt17 = [None] * 17
        for Pp in ALT17:                                   # nearest free square moves into each slot
            ctr = scr(((Pp[0][0] + Pp[2][0]) / 2, (Pp[0][1] + Pp[2][1]) / 2))
            k = min(free, key=lambda k: np.linalg.norm(seventeen[k].get_center() - ctr))
            free.remove(k)
            alt17[k] = self.sq(Pp)
        self.at(6, '열일곱개여도', lead=.1)
        self.play(*[m.Transform(x, y) for x, y in zip(seventeen, alt17)], self.count_up(cnt, 4, 3.75, .8), run_time=.8)
        cnt[0].become(self.counter(3.75))
        self.at(6, '합은', lead=.1)
        self.play(m.Indicate(cnt[0], color=BLUE, scale_factor=1.2), run_time=.45)
        self.at(6, '넘지', lead=.2)
        self.play(m.Transform(cnt[0], self.counter(3.75, align=-.15)), m.FadeIn(c_le, shift=P(-.3, 0)), run_time=.45)
        cnt[0].become(self.counter(3.75, align=-.15))
        self.at(6, '추측', lead=.15)
        self.play(m.FadeIn(c_q, scale=1.8), run_time=.4)
        self.play(m.Indicate(c_q, color=GRAY, scale_factor=1.3), run_time=.45)
        self.at(6, '있었습니다', lead=0)
        self.play(*[m.Transform(x, y) for x, y in zip(seventeen, home)],
                  self.count_up(cnt, 3.75, 4, .6, align=-.15), run_time=.6)
        cnt[0].become(self.counter(4, align=-.15))

        # ── 7. 정사각형 하나를 기울인다 ─────────────────────────────────────────────────
        self.until(self.cue(7))
        merged = self.sq(grid_cell(*SPLIT))
        self.play(m.ReplacementTransform(m.VGroup(*m_halves), merged), run_time=.4)
        grid[SPLIT] = merged
        side_len = float(S_) * L
        tilt = (m.Square(side_length=side_len).set_fill(ORANGE, 1).set_stroke(INK, 2.4).set_z_index(9)
                .move_to(P(3.3, CNT_Y)))
        inside(tilt)
        self.at(7, '정사각형', lead=.1)
        self.play(m.FadeIn(tilt, scale=.5), run_time=.35)
        ang = math.atan2(32, 255)
        self.at(7, '기울여', lead=.05)
        self.play(m.Rotate(tilt, ang), run_time=.6)
        self.play(m.Indicate(tilt, color=ORANGE, scale_factor=1.15), run_time=.4)

        # ── 8. 나머지 16개의 크기를 바꿔 틈을 만들고, 기울인 정사각형을 끼운다 → 확대 ─────────────
        self.until(self.cue(8))
        self.at(8, '나머지', lead=0)
        self.play(m.LaggedStart(*[m.Indicate(grid[c], color=WAVE, scale_factor=1.06) for c in order],
                                lag_ratio=.12), run_time=.75)
        self.at(8, '크기를', lead=.1)
        new16 = {c: self.sq(TARGETS[c][0]) for c in CELLS}
        t_gap = self.cue(8, '틈에', frac=.6) - .1
        run = max(1.2, min(2.0, t_gap - self.time - .1))
        cnt[0].become(self.counter(4, nd=6, align=-.15))
        self.play(*[m.Transform(grid[c], new16[c]) for c in CELLS],
                  self.count_up(cnt, F(4), SUM16, run, nd=6, align=-.15), run_time=run)
        cnt[0].become(self.counter(SUM16, nd=6, align=-.15))
        gb = [(BOX_X, BOX_Y), (BOX_X + U_, BOX_Y), (BOX_X + U_, BOX_Y + U_), (BOX_X, BOX_Y + U_)]
        gap_box = m.VGroup(*[m.DashedLine(scr(gb[k]), scr(gb[(k + 1) % 4]), dash_length=.07, color=BLUE,
                                          stroke_width=3).set_z_index(4) for k in range(4)])
        self.play(m.Create(gap_box), run_time=min(.4, max(.2, t_gap - self.time)))
        self.until(t_gap)
        tilt_target = self.sq(TILT, fill=ORANGE, z=3)
        self.play(m.Transform(tilt, tilt_target), run_time=.7)

        # zoom on the u x u box: vertices touch its four sides
        uc = (float(BOX_X + U_ / 2), float(BOX_Y + U_ / 2))
        W = .29                                    # unit width of the zoom window
        MAG = L / (W * L)                          # zoom window = board size
        sc = (0.0, float(Y0 + L / 2))
        x0w, x1w, y0w, y1w = uc[0] - W / 2, uc[0] + W / 2, uc[1] - W / 2, uc[1] + W / 2
        kw = dict(mag=MAG, uc=uc, sc=sc)
        zoom = []
        for c in CELLS:
            cp = clip(TARGETS[c][0], x0w, x1w, y0w, y1w)
            if len(cp) >= 3:
                zoom.append(m.Polygon(*[scr(p, **kw) for p in cp]).set_fill(SQ_FILL, 1).set_stroke(INK, 3).set_z_index(2))
        z_tilt = self.sq(TILT, fill=ORANGE, w=3, z=3, **kw)
        bx = [(BOX_X, BOX_Y), (BOX_X + U_, BOX_Y), (BOX_X + U_, BOX_Y + U_), (BOX_X, BOX_Y + U_)]
        dashes = [m.DashedLine(scr(bx[k], **kw), scr(bx[(k + 1) % 4], **kw), dash_length=.12, color=SUB,
                               stroke_width=3).set_z_index(4) for k in range(4)]
        z_dots = [m.Dot(scr(p, **kw), radius=.11, color=INK).set_z_index(6) for p in TILT]
        border = (m.Square(side_length=W * L * MAG).move_to(P(*sc)).set_stroke(INK, 4).set_fill(opacity=0)
                  .set_z_index(7))
        zoom_grp = m.VGroup(border, *zoom, z_tilt, *dashes)
        inside(border)
        small = zoom_grp.copy().scale(1 / MAG).move_to(scr(uc))
        board_all = list(grid.values()) + [tilt, frame, gap_box]
        self.at(8, '끼웁니다', lead=.2)
        self.add(small)
        self.play(m.Transform(small, zoom_grp), *[m.FadeOut(x) for x in board_all], run_time=.6)
        self.play(m.LaggedStart(*[m.FadeIn(d, scale=2) for d in z_dots], lag_ratio=.25), run_time=.6)

        # ── 9. 합은 4.000124 → 4를 넘는다 ───────────────────────────────────────────────
        self.until(self.cue(9))
        z_side = self.side(TILT, 0, w=11, z=7, **kw)
        self.at(9, '열일곱개의', lead=.05)
        self.play(m.Indicate(small[1 + len(zoom)], color=ORANGE, scale_factor=1.05), run_time=.45)
        self.at(9, '변의', lead=.1)
        self.play(m.Create(z_side), run_time=.4)
        add = m.MathTex('+' + fmt(S_, 6), font_size=64, color=BLUE).set_z_index(8)
        add.move_to(P(cnt[0].get_center()[0], cnt[0].get_bottom()[1] - .62))
        assert add.get_bottom()[1] >= Y0 + L + .1
        fly = z_side.copy()
        self.play(fly.animate.move_to(add.get_center()).set_opacity(.25), run_time=.35)
        self.play(m.FadeIn(add, scale=.8), m.FadeOut(fly), run_time=.25)
        self.at(9, '사쩜', lead=.05)
        run = 1.2
        self.play(self.count_up(cnt, SUM16, SUM17, run, nd=6, align=-.15),
                  add.animate.move_to(cnt[0].get_center()).scale(.6).set_opacity(0), run_time=run)
        self.remove(add)
        cnt[0].become(self.counter(SUM17, nd=6, align=-.15))
        cx = cnt[0].get_center()[0]
        hgt = lambda o: o.get_top()[1] - o.get_bottom()[1]
        wid = lambda o: o.get_right()[0] - o.get_left()[0]
        num = m.MathTex('2190452873', font_size=42, color=SUB).set_z_index(8)
        den = m.MathTex('547596200', font_size=42, color=SUB).set_z_index(8)
        num.move_to(P(cx, cnt[0].get_bottom()[1] - .3 - hgt(num) / 2))
        y_rule = num.get_bottom()[1] - .14
        half = max(wid(num), wid(den)) / 2 + .18
        rule = m.Line(P(cx - half, y_rule), P(cx + half, y_rule), color=SUB, stroke_width=3).set_z_index(8)
        den.move_to(P(cx, y_rule - .14 - hgt(den) / 2))
        frac = m.VGroup(num, rule, den)
        assert frac.get_bottom()[1] >= Y0 + L + .15, (frac.get_bottom()[1], Y0 + L)
        self.play(m.FadeIn(num, shift=P(0, .12)), m.Create(rule), m.FadeIn(den, shift=P(0, -.12)), run_time=.45)
        self.at(9, '넘어갑니다', lead=.3)
        board_back = list(grid.values()) + [tilt, frame]
        b_side = self.side(TILT, 0, w=9, z=5)
        self.play(m.Transform(small, zoom_grp.copy().scale(1 / MAG).move_to(scr(uc))),
                  m.FadeOut(z_side), *[m.FadeOut(d) for d in z_dots],
                  *[m.FadeIn(x) for x in board_back], m.FadeIn(b_side), run_time=.6)
        self.remove(small)
        self.play(m.Indicate(cnt[0], color=BLUE, scale_factor=1.15), run_time=.45)

        # ── 10. 추측은 틀렸다: 「≤ 4 ?」가 빨갛게 지워진다 ────────────────────────────────
        self.until(self.cue(10))
        self.at(10, '추측은', lead=.1)
        self.play(m.Indicate(cond, color=GRAY, scale_factor=1.08), run_time=.4)
        self.at(10, '틀렸습니다', lead=.25)
        strike = m.Line(cond.get_left() + P(-.1, -.05), cond.get_right() + P(.1, .05), color=RED,
                        stroke_width=8).set_z_index(9)
        self.play(cond.animate.set_color(RED), run_time=.25)
        self.play(m.Create(strike), run_time=.3)
        self.play(m.Indicate(tilt, color=ORANGE, scale_factor=1.3), run_time=.6)
        inside(cnt[0], cond, frac, bar)
        self.until(self.total)
