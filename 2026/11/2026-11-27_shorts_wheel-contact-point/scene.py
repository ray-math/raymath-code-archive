"""바퀴에 붙은 껌은 바퀴보다 더 멀리 간다 (사이클로이드 아치 8r vs 둘레 2πr). go(n)은 script.json의 n번째 문장.
11-16 3차(사용자 승인). 바퀴는 직접 그린 바퀴(아이콘은 사용자가 별로라 함), 껌은 분홍 점.
껌(처음 바닥) = 중심 + r(−sin t, −cos t), 중심 = (x0 + r t, g + r). 아치 길이 = 8r, 평균 속력 = (4/π)v ≈ 1.27v,
껌의 순간 속력 = 2v·|sin(t/2)| (꼭대기 2v, 바닥 0). 배치 B: 그림 크게, 식 76, 묶음을 본문 세로 가운데."""
from pathlib import Path
import numpy as np
from shortskit.scene import *

P = Palette
ASSET = Path(__file__).resolve().parent / "assets"
R = 1.0                      # 바퀴 반지름: 한 바퀴 2πR + 지름 2R ≈ 8.3 ≤ 본문 폭, 아치 길이 8R = 8
G = 1.0                      # 바닥 높이
X0 = -PI * R                 # 한 바퀴를 가운데 대칭으로
BAR1, BAR2 = -0.35, -1.05    # 펴 놓은 길이 막대 (8r, 2πr)
EQ_Y, FS, LS = -2.75, 76, 50
GUM = "#E85A9B"              # 껌 분홍 (장면 전용 사물색)


def tex(*s, size=FS, y=EQ_Y):
    return fit_body(MathTex(*s, font_size=size)).move_to([0, y, 0])


def center(t):
    return np.array([X0 + R * t, G + R, 0])


def gum(t):
    return center(t) + R * np.array([-np.sin(t), -np.cos(t), 0])


def wheel(t):
    """11-16 사용자: 아이콘보다 기존 바퀴(테두리 + 바큇살 셋)가 낫다"""
    c = center(t)
    w = VGroup(Circle(radius=R, color=P.TEXT, stroke_width=6).move_to(c).set_fill(P.GUIDE, 0.08))
    for k in range(3):
        a = -t + PI / 2 + k * TAU / 3
        w.add(Line(c, c + R * np.array([np.cos(a), np.sin(a), 0]), color=P.GUIDE, stroke_width=4))
    return w


def gum_dot(t):
    return Dot(gum(t), radius=0.13, color=GUM).set_z_index(5)


def arrow(p, v, color, sw=7):
    return Arrow(p, p + v, buff=0, color=color, stroke_width=sw, max_tip_length_to_length_ratio=0.3, tip_length=0.24).set_z_index(6)


class Short(ShortScene):
    def roll(self, t0, t1, run_time, trace=False, extra=None):
        """t0 → t1 굴리기. 끝나면 정지 사본(바퀴, 껌, 자취)을 남긴다"""
        tt = ValueTracker(t0)
        wh = always_redraw(lambda: wheel(tt.get_value()))
        gd = always_redraw(lambda: gum_dot(tt.get_value()))
        movers = [wh, gd]
        if trace:
            movers.append(always_redraw(lambda: VMobject().set_points_as_corners(
                [gum(t) for t in np.linspace(t0, max(t0 + 1e-3, tt.get_value()), 120)]).set_stroke(P.OBJECT_B, 6)))
        if extra:
            movers.append(always_redraw(lambda: extra(tt.get_value())))
        self.add(*movers)
        self.play(tt.animate.set_value(t1), run_time=run_time, rate_func=linear)
        self.remove(*movers)
        still = [wheel(t1), gum_dot(t1)]
        path = None
        if trace:
            path = VMobject().set_points_as_corners([gum(t) for t in np.linspace(t0, t1, 160)]).set_stroke(P.OBJECT_B, 6)
            self.add(path)
        self.add(*still)
        return still[0], still[1], path

    def animate(self):
        ground = Line([-4.3, G, 0], [4.3, G, 0], color=P.RANGE_TEXT, stroke_width=6)

        # 1 바퀴가 1m 굴러가는 동안 껌은 몇 m? (한 바퀴 굴리며 껌의 자취)
        self.go(1)
        first = Group(wheel(0), gum_dot(0))
        self.play(Create(ground), FadeIn(first), run_time=0.4)
        self.remove(first)          # 11-16: 이 첫 바퀴가 남아 끝까지 두 바퀴로 보였다
        wh, gd, arch = self.roll(0, TAU, max(2.0, self.D(1) - 0.5), trace=True)

        # 2 껌은 함께 돌면서 앞으로 → 아치
        self.go(2)
        self.play(arch.animate.set_stroke(P.OBJECT_B, 10), Indicate(gd, color=GUM, scale_factor=1.6), run_time=1.0)

        # 3 한 바퀴 동안 바퀴(중심)는 둘레 2πr만큼
        self.go(3)
        cpath = Line(center(0), center(TAU), color=P.OBJECT_A, stroke_width=6)
        c0 = Dot(center(0), radius=0.08, color=P.OBJECT_A)
        br = BraceBetweenPoints(center(0) + UP * 0.05, center(TAU) + UP * 0.05, direction=UP, color=P.OBJECT_A)
        bl = MathTex(r"2\pi r", font_size=LS + 6, color=P.OBJECT_A).next_to(br, UP, buff=0.08)
        self.play(FadeIn(c0), Create(cpath), run_time=0.9)
        self.play(GrowFromCenter(br), FadeIn(bl), run_time=0.6)

        # 4 아치 하나의 길이는 정확히 8r: 아치를 곧게 펴서 2πr과 나란히
        self.go(4)
        bar8 = Line([-4.0, BAR1, 0], [4.0, BAR1, 0], color=P.OBJECT_B, stroke_width=12)
        bar2 = Line([-4.0, BAR2, 0], [-4.0 + TAU * R, BAR2, 0], color=P.OBJECT_A, stroke_width=12)
        l8 = MathTex("8r", font_size=LS, color=P.OBJECT_B).next_to(bar8, UP, buff=0.08).align_to(bar8, RIGHT)
        l2 = MathTex(r"2\pi r", font_size=LS, color=P.OBJECT_A).next_to(bar2, RIGHT, buff=0.15)
        self.play(TransformFromCopy(arch, bar8), run_time=1.2)
        # 11-16 사용자: 가운데 파란 선은 한 번 보여 주고 들어가야 한다 → 그대로 아래 막대로 옮기고 괄호·점은 지운다
        self.play(FadeIn(l8), ReplacementTransform(cpath, bar2), out_fast(VGroup(br, bl, c0)), run_time=1.0)
        self.play(FadeIn(l2), run_time=0.3)

        # 5 바퀴가 1m 갈 때 껌은 4/π m ≈ 1.27m
        self.go(5)
        eq = tex(r"\frac{8r}{2\pi r}", "=", r"\frac{4}{\pi}", r"\approx", "1.27")
        eq[4].set_color(P.HL_START)
        self.play(Write(eq), run_time=1.2)
        self.emph(eq[4])

        # 6 같은 시간에 껌이 27% 더 움직였다 (11-16 사용자: '평균' 대신 거리로만)
        self.go(6)
        eq2 = tex("8r", r"\approx", r"1.27\times", r"2\pi r")
        eq2[0].set_color(P.OBJECT_B); eq2[3].set_color(P.OBJECT_A); eq2[2].set_color(P.HL_START)
        self.play(swap(eq, eq2), Indicate(bar8, color=P.OBJECT_B, scale_factor=1.03), run_time=1.0)

        # 7 꼭대기: 도는 빠르기 + 앞으로 가는 빠르기 = 바퀴 중심의 두 배 (바퀴를 아치 가운데로)
        self.go(7)
        tm = PI
        whm, gdm = wheel(tm), gum_dot(tm)
        self.play(out_fast(Group(bar8, bar2, l8, l2, wh, gd)), in_late(FadeIn(Group(whm, gdm))), run_time=0.7)
        top = gum(tm)
        a1 = arrow(top, RIGHT * 1.0, P.OBJECT_A); a2 = arrow(top + RIGHT * 1.0, RIGHT * 1.0, P.OBJECT_C)
        eq3 = tex("v", "+", "v", "=", "2v")
        eq3[4].set_color(P.HL_START)
        self.play(GrowArrow(a1), swap(eq2, eq3), run_time=0.7)
        self.play(GrowArrow(a2), run_time=0.5)
        self.emph(eq3[4])

        # 8 땅에 닿는 순간: 상쇄되어 멈춘다
        self.go(8)
        self.play(out_fast(VGroup(a1, a2)), run_time=0.3)
        self.remove(whm, gdm)
        whe, gde, _ = self.roll(tm, TAU, 0.8)
        bot = gum(TAU)
        b1 = arrow(bot + UP * 0.03, RIGHT * 1.0, P.OBJECT_A); b2 = arrow(bot + RIGHT * 1.0 + UP * 0.03, LEFT * 1.0, P.OBJECT_C)
        eq4 = tex("v", "-", "v", "=", "0")
        eq4[4].set_color(P.HL_START)
        self.play(GrowArrow(b1), swap(eq3, eq4), run_time=0.6)
        self.play(GrowArrow(b2), run_time=0.5)
        self.emph(eq4[4])

        # 9 바닥에서 멈췄다가 꼭대기에서 두 배로 → 27% 더 (껌의 속도 화살표가 0 ↔ 2v, 처음부터 다시 한 바퀴)
        self.go(9)
        eq5 = tex(r"0", r"\;\le\;", r"v_{\text{gum}}", r"\;\le\;", "2v", size=FS - 6)
        eq5[2].set_color(GUM)
        w0, g0 = wheel(0), gum_dot(0)
        self.play(FadeOut(VGroup(b1, b2)), out_fast(Group(whe, gde)), in_late(FadeIn(Group(w0, g0))), swap(eq4, eq5), run_time=0.7)
        self.remove(w0, g0)

        def vel(t):
            d = R * np.array([1 - np.cos(t), np.sin(t), 0])   # 껌의 속도 (중심 속도 v를 길이 1로): 크기 2|sin(t/2)|
            return arrow(gum(t), d, GUM, 6) if np.linalg.norm(d) > 0.05 else VMobject()
        self.roll(0, TAU, max(1.8, self.D(9) - 0.9), extra=vel)
