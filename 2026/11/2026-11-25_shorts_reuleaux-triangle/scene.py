"""륄로 삼각형: 폭이 일정한 도형과 둘레 πw. go(n)은 script.json의 n번째 문장. 본편 Manim 코드 없음 → 새로 그림.
11-16 2차(사용자): 실제로 굴러가는 모습 + 중복 설명 줄이기. 배치 B(그림 크게, 식 76, 묶음을 본문 세로 가운데).
구르기(미끄러짐 없음): 원호가 닿는 동안은 반지름 w인 바퀴처럼 접점이 w·Δθ만큼 나아가고, 꼭짓점이 닿는 동안은 그 점을 축으로 돈다.
한 바퀴(360°)에 원호 구간이 모두 180° → 나아간 거리 = πw = 둘레 (지름 w인 원과 같다). 검산: 원호 3개 × (π/3)·w = πw."""
import numpy as np
from shortskit.scene import *

P = Palette
W = 3.0                     # 정지 장면의 폭(= 원호 반지름 = 정삼각형 한 변)
WR = 1.9                    # 굴리는 장면의 폭: 한 바퀴 πw + 폭 w ≈ 7.9 ≤ 본문 폭
FIG_Y = 1.25
EQ_Y, FS, LS = -2.55, 76, 56
FIG = np.array([0, FIG_Y, 0])


def verts(w, n=3, center=ORIGIN, rot=0.0):
    k = (n - 1) // 2
    R = w / (2 * np.sin(PI * k / n))
    return [np.array(center, dtype=float) + R * np.array([np.cos(PI / 2 + rot + TAU * i / n), np.sin(PI / 2 + rot + TAU * i / n), 0])
            for i in range(n)]


def arc_pts(c, a, w, sweep, m=40):
    a0 = np.arctan2(*(a - c)[1::-1])
    return [c + w * np.array([np.cos(a0 + sweep * t), np.sin(a0 + sweep * t), 0]) for t in np.linspace(0, 1, m)]


def boundary(V, w, m=40):
    n = len(V); k = (n - 1) // 2
    pts = []
    for j in range(n):
        pts += arc_pts(V[(j - k) % n], V[j], w, PI / n, m)[:-1]
    return np.array(pts + [pts[0]])


def body(pts, color=P.OBJECT_A, fill=0.12, sw=6):
    return VMobject().set_points_as_corners(pts).set_stroke(color, sw).set_fill(color, fill)


def arc_part(th):
    """시계 방향으로 th만큼 굴렸을 때 원호가 바닥에 닿아 있던 각도의 합 (처음은 원호 가운데가 닿은 상태)"""
    th = max(0.0, th)
    full, r = divmod(th + PI / 6, 2 * PI / 3)           # 한 주기 120° = 원호 60° + 꼭짓점 60°
    return full * PI / 3 + min(r, PI / 3) - PI / 6


def rolled(th, w, ground, x0, color=P.OBJECT_A):
    """미끄러지지 않고 th만큼 구른 륄로 삼각형: 가장 낮은 점을 (x0 + w·원호각, ground)에 둔다"""
    pts = boundary(verts(w), w, 60)
    c, s = np.cos(-th), np.sin(-th)
    pts = pts @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    low = pts[np.argmin(pts[:, 1])]
    pts = pts + np.array([x0 + w * arc_part(th) - low[0], ground - low[1], 0])
    return body(pts, color)


def plates(ground, w, x1=-4.1, x2=4.1):
    return VGroup(Line([x1, ground, 0], [x2, ground, 0], color=P.RANGE_TEXT, stroke_width=8),
                  Line([x1, ground + w, 0], [x2, ground + w, 0], color=P.RANGE_TEXT, stroke_width=8))


def tex(*s, size=FS, y=EQ_Y):
    return fit_body(MathTex(*s, font_size=size)).move_to([0, y, 0])


class Short(ShortScene):
    def roll(self, th, run_time, target=TAU):
        self.play(th.animate.set_value(target), run_time=run_time, rate_func=linear)

    def animate(self):
        g1 = FIG_Y - WR / 2 - 0.2
        x0 = -PI * WR / 2                                # 한 바퀴 πw를 본문 가운데에 대칭으로

        # 1 원도 아닌데 같은 간격의 두 판 사이에서 계속 돈다 (실제로 구르기)
        self.go(1)
        th = ValueTracker(0.0)
        pl = plates(g1, WR)
        rt = always_redraw(lambda: rolled(th.get_value(), WR, g1, x0))
        self.play(Create(pl), FadeIn(rt), run_time=0.5)
        self.roll(th, max(2.0, self.D(1) - 0.4))
        rt.clear_updaters()

        # 2 각 꼭짓점에서 맞은편 두 꼭짓점을 잇는 원호 → 륄로 삼각형
        self.go(2)
        V = verts(W, 3, FIG)
        tri = Polygon(*V, color=P.GUIDE, stroke_width=4)
        dots = VGroup(*[Dot(v, radius=0.08, color=P.TEXT) for v in V])
        self.play(out_fast(VGroup(pl, rt)), in_late(Create(tri)), in_late(FadeIn(dots)), run_time=0.9)
        arcs = VGroup()
        for i in range(3):
            c, a = V[i], V[(i + 1) % 3]
            arm = Line(c, a, color=P.OBJECT_C, stroke_width=4)
            arc = VMobject().set_points_as_corners(arc_pts(c, a, W, PI / 3)).set_stroke(P.OBJECT_A, 6)
            self.play(Create(arm), run_time=0.25)
            self.play(Create(arc), Rotate(arm, PI / 3, about_point=c), run_time=0.85)
            self.play(FadeOut(arm), run_time=0.15)
            arcs.add(arc)
        rl = body(boundary(V, W))
        self.play(FadeIn(rl), run_time=0.4)
        self.remove(*arcs)              # 원호는 하나씩 Create로 들어갔다 → VGroup만 빼면 남는다 (11-16 수정)

        # 3 원호의 반지름 = 정삼각형의 한 변
        self.go(3)
        r0 = Line(V[0], V[1], color=P.OBJECT_B, stroke_width=6)
        lw = MathTex("w", font_size=LS, color=P.OBJECT_B).next_to(r0.get_center(), LEFT, buff=0.2)
        side = Line(V[1], V[2], color=P.OBJECT_B, stroke_width=6)
        ls = MathTex("w", font_size=LS, color=P.OBJECT_B).next_to(side.get_center(), UP, buff=0.15)
        self.play(Create(r0), FadeIn(lw), Create(side), FadeIn(ls), run_time=0.9)

        # 4 두 판: 한쪽엔 꼭짓점, 다른 쪽엔 그 꼭짓점이 중심인 원호
        self.go(4)
        bot_y = V[0][1] - W
        pl2 = plates(bot_y, W, -2.6, 2.6)
        vtop = Dot(V[0], radius=0.12, color=P.OBJECT_B)
        far = VMobject().set_points_as_corners(arc_pts(V[0], V[1], W, PI / 3)).set_stroke(P.OBJECT_B, 10)
        self.play(out_fast(VGroup(r0, side, lw, ls, tri, dots)), in_late(Create(pl2)), run_time=0.9)
        self.play(FadeIn(vtop, scale=1.8), run_time=0.5)
        self.play(Create(far), run_time=0.9)

        # 5 접선 ⟂ 반지름 → 두 판 사이 거리 = 반지름
        self.go(5)
        tp = V[0] + DOWN * W
        rad = Line(V[0], tp, color=P.OBJECT_B, stroke_width=6)
        sq = Square(side_length=0.3, color=P.TEXT, stroke_width=3).move_to(tp + np.array([0.15, 0.15, 0]))
        lr = MathTex("w", font_size=LS, color=P.OBJECT_B).next_to(rad.get_center(), RIGHT, buff=0.2)
        eq = tex("d", "=", "w")
        eq[2].set_color(P.HL_START)
        self.play(Create(rad), Create(sq), FadeIn(lr), run_time=0.9)
        self.play(Write(eq), run_time=0.7)
        self.emph(eq[2])

        # 6 굴러가며 닿는 곳이 바뀌어도 위의 판은 들썩이지 않는다 (중심은 오르내린다)
        self.go(6)
        th2 = ValueTracker(0.0)
        x6 = -2.5                                        # 두 주기(240°)만 굴려 오른쪽 폭 화살표와 겹치지 않게
        rt2 = always_redraw(lambda: rolled(th2.get_value(), WR, g1, x6))
        cen = always_redraw(lambda: Dot(rt2.get_center_of_mass(), radius=0.07, color=P.OBJECT_C))
        pl3 = plates(g1, WR)
        gx = 3.75
        gap = DoubleArrow([gx, g1, 0], [gx, g1 + WR, 0], buff=0, color=P.OBJECT_B, stroke_width=5, tip_length=0.22)
        gl = MathTex("w", font_size=LS, color=P.OBJECT_B).next_to(gap, LEFT, buff=0.12)
        self.play(out_fast(VGroup(rl, pl2, vtop, far, rad, sq, lr)), in_late(FadeIn(VGroup(pl3, rt2, cen, gap, gl))), run_time=0.8)
        self.roll(th2, max(2.0, self.D(6) - 1.0), 2 * TAU / 3)
        rt2.clear_updaters(); cen.clear_updaters()

        # 7 원호마다 중심각 60° → 셋이면 반원 하나
        self.go(7)
        V = verts(W, 3, FIG)
        rl = body(boundary(V, W))
        wedge = VGroup(Line(V[0], V[1], color=P.GUIDE, stroke_width=3), Line(V[0], V[2], color=P.GUIDE, stroke_width=3),
                       Arc(radius=0.6, start_angle=-2 * PI / 3, angle=PI / 3, arc_center=V[0], color=P.OBJECT_C, stroke_width=6))
        deg = MathTex(r"60^\circ", font_size=LS - 4, color=P.OBJECT_C).move_to(V[0] + DOWN * 1.05)
        eq2 = tex(r"3\times60^\circ", "=", r"180^\circ")
        eq2[2].set_color(P.HL_START)
        self.play(out_fast(VGroup(pl3, rt2, cen, gap, gl)), in_late(FadeIn(rl)), swap(eq, eq2), run_time=0.9)
        self.play(Create(wedge), FadeIn(deg), run_time=0.8)
        self.emph(eq2[2])

        # 8 둘레 = πw: 한 바퀴 굴리면 지름이 같은 원과 똑같이 πw를 간다
        self.go(8)
        wl = 1.55
        ga, gb = 1.75, -0.35                              # 위 칸: 원, 아래 칸: 륄로 삼각형
        xl = -PI * wl / 2
        ph = ValueTracker(0.0)
        circ = always_redraw(lambda: VGroup(
            Circle(radius=wl / 2, color=P.OBJECT_B, stroke_width=6).set_fill(P.OBJECT_B, 0.10)
            .move_to([xl + wl / 2 * ph.get_value(), ga + wl / 2, 0]),
            Line([xl + wl / 2 * ph.get_value(), ga + wl / 2, 0],
                 [xl + wl / 2 * ph.get_value() - wl / 2 * np.sin(ph.get_value()), ga + wl / 2 - wl / 2 * np.cos(ph.get_value()), 0],
                 color=P.OBJECT_B, stroke_width=4)))
        rl2 = always_redraw(lambda: rolled(ph.get_value(), wl, gb, xl))
        floors = VGroup(Line([-4.1, ga, 0], [4.1, ga, 0], color=P.RANGE_TEXT, stroke_width=6),
                        Line([-4.1, gb, 0], [4.1, gb, 0], color=P.RANGE_TEXT, stroke_width=6))
        ends = VGroup(*[DashedLine([x, gb - 0.3, 0], [x, ga + wl + 0.2, 0], color=P.GUIDE, dash_length=0.1)
                        for x in (xl, xl + PI * wl)])
        eq3 = tex("L", "=", r"\pi w")
        eq3[2].set_color(P.HL_START)
        self.play(out_fast(VGroup(rl, wedge, deg)), in_late(FadeIn(VGroup(floors, circ, rl2, ends))), swap(eq2, eq3), run_time=0.8)
        self.play(ph.animate.set_value(TAU), run_time=max(1.8, self.D(8) - 1.4), rate_func=linear)
        circ.clear_updaters(); rl2.clear_updaters()
        self.emph(eq3[2])
