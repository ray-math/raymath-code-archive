"""비비아니 정리: 정삼각형 안 점에서 세 변까지 거리의 합 = 높이. go(n)은 script.json의 n번째 문장. 본편 코드 없음 → 새로 그림.
놀랄 지점: 점이 돌아다니며 세 수선 길이가 제각각 바뀌는데, 옆에 한 줄로 쌓은 막대는 늘 정삼각형 높이와 같다.
이유: 꼭짓점과 이어 작은 삼각형 셋 → a·d1/2 + a·d2/2 + a·d3/2 = a·h/2. 배치 B (그림 크게, 식 70, 묶음을 본문 가운데)."""
import numpy as np
from shortskit.scene import *

P = Palette
SIDE = 5.0
H = SIDE * np.sqrt(3) / 2
BASE_Y, CX = -1.25, -0.85
V = [np.array([CX - SIDE / 2, BASE_Y, 0]), np.array([CX + SIDE / 2, BASE_Y, 0]), np.array([CX, BASE_Y + H, 0])]
CEN = sum(V) / 3
BAR_X, BAR_W = 2.95, 0.62
COLS = [P.OBJECT_A, P.OBJECT_B, P.OBJECT_C]
EQ_Y, FS, LS = -2.75, 68, 46
SIDES = [(0, 1), (1, 2), (2, 0)]               # 아래 변, 오른쪽 변, 왼쪽 변


def foot(p, i, j):
    a, b = V[i], V[j]
    u = (b - a) / np.linalg.norm(b - a)
    return a + np.dot(p - a, u) * u


def pos(t):
    """삼각형 안을 도는 점 (내접원 반지름 H/3 ≈ 1.44 안쪽)"""
    return CEN + np.array([0.95 * np.cos(t), 0.62 * np.sin(2 * t) + 0.15 * np.sin(3 * t), 0])


def perps(p):
    return VGroup(*[Line(p, foot(p, i, j), color=c, stroke_width=7) for (i, j), c in zip(SIDES, COLS)])


def stack(p):
    ds = [np.linalg.norm(p - foot(p, i, j)) for i, j in SIDES]
    g, y = VGroup(), BASE_Y
    for d, c in zip(ds, COLS):
        g.add(Rectangle(width=BAR_W, height=d, stroke_width=0, fill_color=c, fill_opacity=0.9).move_to([BAR_X, y + d / 2, 0]))
        y += d
    return g


def tex(*s, size=FS, y=EQ_Y):
    return fit_body(MathTex(*s, font_size=size)).move_to([0, y, 0])


class Short(ShortScene):
    def animate(self):
        tri = Polygon(*V, color=P.TEXT, stroke_width=6)
        tt = ValueTracker(0.0)
        dot = always_redraw(lambda: Dot(pos(tt.get_value()), radius=0.11, color=P.TEXT).set_z_index(3))
        ps = always_redraw(lambda: perps(pos(tt.get_value())))
        st = always_redraw(lambda: stack(pos(tt.get_value())))

        # 1 정삼각형 안 어디에 찍어도 세 변까지 거리의 합이 같다 (점이 돌아다니고, 옆에 세 길이를 쌓은 막대)
        self.go(1)
        self.play(Create(tri), run_time=0.8)
        self.add(ps, dot, st)
        self.play(tt.animate.set_value(PI * 0.8), run_time=max(1.5, self.D(1) - 0.9), rate_func=smooth)

        # 2 거리는 제각각인데 합은 그대로: 막대 꼭대기가 꼭짓점 높이에 붙어 있다
        self.go(2)
        top = DashedLine(V[2], [BAR_X + BAR_W / 2, V[2][1], 0], color=P.GUIDE, dash_length=0.1)
        self.play(Create(top), run_time=0.6)
        self.play(tt.animate.set_value(PI * 2.2), run_time=max(1.5, self.D(2) - 0.8), rate_func=smooth)

        # 3 점을 세 꼭짓점과 이으면 작은 삼각형 셋
        self.go(3)
        for m in (dot, ps, st):
            m.clear_updaters()
        p = pos(tt.get_value())
        smalls = VGroup(*[Polygon(V[i], V[j], p, stroke_color=c, stroke_width=3, fill_color=c, fill_opacity=0.18)
                          for (i, j), c in zip(SIDES, COLS)])
        spokes = VGroup(*[Line(p, v, color=P.GUIDE, stroke_width=3) for v in V])
        self.play(Create(spokes), run_time=0.7)
        self.play(FadeIn(smalls), run_time=0.7)

        # 4 밑변은 모두 한 변 a, 높이는 세 거리 d1, d2, d3
        self.go(4)
        alab = VGroup()
        for (i, j) in SIDES:
            mid = (V[i] + V[j]) / 2
            out = mid - CEN
            alab.add(MathTex("a", font_size=LS).move_to(mid + 0.38 * out / np.linalg.norm(out)))
        dlab = VGroup()
        for k, ((i, j), c) in enumerate(zip(SIDES, COLS), 1):
            f = foot(p, i, j)
            m = (p + f) / 2
            n = np.array([-(f - p)[1], (f - p)[0], 0])
            n = n / (np.linalg.norm(n) + 1e-9)
            dlab.add(MathTex(f"d_{k}", font_size=LS - 4, color=c).move_to(m + 0.3 * n))
        self.play(FadeIn(alab), run_time=0.6)
        self.play(FadeIn(dlab), run_time=0.6)

        # 5 세 넓이의 합 = a(d1+d2+d3)/2
        self.go(5)
        eq = tex(r"\tfrac{a d_1}{2}", "+", r"\tfrac{a d_2}{2}", "+", r"\tfrac{a d_3}{2}", "=", r"\frac{a(d_1+d_2+d_3)}{2}")
        for k, c in zip((0, 2, 4), COLS):
            eq[k].set_color(c)
        self.play(Write(eq), run_time=1.4)

        # 6 그 값은 큰 정삼각형의 넓이 a·h/2 — 11-20 사용자: 식이 깜박이며 바뀌지 말고 이어져야 한다
        #   → 오른쪽 a(d1+d2+d3)/2를 그대로 왼쪽으로 옮기고, 옆에 = ah/2를 쓴다
        self.go(6)
        hline = DashedLine(V[2], [CX, BASE_Y, 0], color=P.TEXT, dash_length=0.1)
        hlab = MathTex("h", font_size=LS).next_to(hline, RIGHT, buff=0.1).shift(UP * 0.6)
        eq2 = tex(r"\frac{a(d_1+d_2+d_3)}{2}", "=", r"\frac{a h}{2}")
        self.play(out_fast(eq[:6]), ReplacementTransform(eq[6], eq2[0]), Create(hline), FadeIn(hlab), run_time=1.0)
        self.play(Write(eq2[1:]), run_time=0.8)

        # 7 그러니 세 거리의 합 = 높이: 양변의 a와 2를 지우고(약분) 남은 것이 그대로 d1+d2+d3 = h
        #   eq2[0] 글자 순서: a ( d 1 + d 2 + d 3 ) 분수선 2 / eq2[2]: a h 분수선 2
        self.go(7)
        lhs, rhs = eq2[0], eq2[2]
        gone = [lhs[0], lhs[12], rhs[0], rhs[3]]                      # 약분되는 a, 2 (양변)
        cuts = VGroup(*[Line(g.get_corner(DL) + DL * 0.06, g.get_corner(UR) + UR * 0.06, color=P.RED, stroke_width=6)
                        for g in gone])
        self.play(LaggedStart(*[Create(c) for c in cuts], lag_ratio=0.2), run_time=0.7)
        eq3 = tex(r"d_1+d_2+d_3", "=", "h")
        eq3[2].set_color(P.HL_START)
        bh = BraceBetweenPoints([BAR_X + BAR_W / 2 + 0.05, BASE_Y, 0], [BAR_X + BAR_W / 2 + 0.05, V[2][1], 0], direction=RIGHT)
        bl = MathTex("h", font_size=LS).next_to(bh, RIGHT, buff=0.08)
        self.play(FadeOut(VGroup(*gone, cuts, lhs[1], lhs[10], lhs[11], rhs[2])),
                  ReplacementTransform(lhs[2:10], eq3[0]), ReplacementTransform(eq2[1], eq3[1]),
                  ReplacementTransform(rhs[1], eq3[2]), GrowFromCenter(bh), FadeIn(bl), run_time=1.0)
        self.emph(eq3[2])

        # 8 어디로 옮겨도 높이는 그대로 → 합도 그대로 (다시 돌아다님)
        self.go(8)
        self.play(out_fast(VGroup(smalls, spokes, alab, dlab, hline, hlab, dot, ps, st)), run_time=0.5)
        t0 = tt.get_value()
        dot2 = always_redraw(lambda: Dot(pos(tt.get_value()), radius=0.11, color=P.TEXT).set_z_index(3))
        ps2 = always_redraw(lambda: perps(pos(tt.get_value())))
        st2 = always_redraw(lambda: stack(pos(tt.get_value())))
        self.add(ps2, dot2, st2)
        self.play(tt.animate.set_value(t0 + PI * 1.6), run_time=max(1.5, self.D(8) - 0.8), rate_func=smooth)
