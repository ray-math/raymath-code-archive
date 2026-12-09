"""심슨의 역설: 신장결석 치료 (Charig et al., BMJ 1986; Julious & Mullee, BMJ 1994). go(n)은 script.json의 n번째 문장.
개복 수술(파랑): 작은 81/87=93%, 큰 192/263=73%, 합 273/350=78% / 내시경(주황): 작은 234/270=87%, 큰 55/80=69%, 합 289/350=83%.
본문에 한글 라벨을 쓰지 않으므로 치료법은 색과 아이콘(메스·내시경), 결석 크기는 작은·큰 돌 그림으로 나타낸다. 배치 B.
11-20 사용자: 환자 수를 나중에 꺼내지 말고 성공률과 함께 처음부터 → 막대 높이 = 성공률, 막대 폭 = 환자 수, 아래에 환자 수.
아이콘은 외곽선 스타일로 다시 그림 (11-20: 예전 아이콘이 별로)."""
import numpy as np
from shortskit.scene import *

P = Palette
A, B = P.OBJECT_A, P.OBJECT_B                   # 개복 수술, 내시경
BASE, K = -1.2, 0.033                           # 막대 바닥, 1%당 높이 (100% = 3.3)
BW, GAP = 0.95, 0.08                            # 막대 폭(모두 같게, 11-20 사용자), 한 묶음 안 두 막대 사이
EQ_Y, FS, LS, NS = -2.75, 64, 50, 40       # 11-20: 분수가 작아 보여 키움
STONE = "#8C7B6B"
# (성공률 %, 나은 환자 / 전체 환자) — 개복, 내시경
DATA = {"small": ((93, 81, 87), (87, 234, 270)), "large": ((73, 192, 263), (69, 55, 80)),
        "all": ((78, 273, 350), (83, 289, 350))}
CX0 = {"small": -1.35, "large": 1.35}          # 처음엔 두 묶음을 가운데에
CX1 = {"small": -2.5, "large": 0.0, "all": 2.5}  # 합친 결과가 나올 때 왼쪽으로 옮긴 자리


def outline(m, color, w):
    return m.set_stroke(color, w).set_fill(opacity=0)


def scalpel(c, color=A, s=1.0):
    """외곽선 메스: 손잡이(홈 두 줄) + 배가 볼록한 날"""
    w = 3.5 + 2.5 * s
    handle = outline(RoundedRectangle(corner_radius=0.07 * s, width=0.82 * s, height=0.18 * s), color, w)
    grips = VGroup(*[Line([x * s, -0.05 * s, 0], [x * s, 0.05 * s, 0]) for x in (-0.2, -0.1)]).set_stroke(color, w * 0.8)
    blade = VMobject().set_points_smoothly([np.array(p) * s for p in
                                            [(0.41, 0.09, 0), (0.62, 0.11, 0), (0.86, 0.05, 0), (0.98, -0.02, 0)]])
    blade.add_line_to(np.array([0.41, -0.09, 0]) * s).add_line_to(np.array([0.41, 0.09, 0]) * s)
    outline(blade, color, w)
    return VGroup(handle, grips, blade).rotate(PI / 7).move_to(c)


def scope(c, color=B, s=1.0):
    """외곽선 내시경: 조작부(접안부·손잡이) + 휘는 관 + 끝의 카메라"""
    w = 3.5 + 2.5 * s
    body = outline(RoundedRectangle(corner_radius=0.08 * s, width=0.3 * s, height=0.6 * s), color, w).move_to([-0.55 * s, 0.1 * s, 0])
    eye = outline(Rectangle(width=0.16 * s, height=0.12 * s), color, w).next_to(body, UP, buff=0)
    knob = outline(Circle(radius=0.08 * s), color, w).next_to(body, RIGHT, buff=0).shift(UP * 0.12 * s)
    pts = [(-0.55, -0.2), (-0.5, -0.45), (-0.2, -0.55), (0.15, -0.4), (0.35, -0.1), (0.62, 0.05)]
    tube = VMobject().set_points_smoothly([np.array([x, y, 0]) * s for x, y in pts]).set_stroke(color, w * 1.4)
    tip = outline(Circle(radius=0.09 * s), color, w).move_to(np.array([0.66, 0.07, 0]) * s)
    lens = Dot(np.array([0.66, 0.07, 0]) * s, radius=0.03 * s, color=color)
    return VGroup(body, eye, knob, tube, tip, lens).move_to(c)


def stone(c, big=False):
    r = 0.36 if big else 0.18
    pts = [c + r * (1 + 0.15 * np.sin(5 * a)) * np.array([np.cos(a), np.sin(a), 0]) for a in np.linspace(0, TAU, 30)]
    return Polygon(*pts, color=STONE, fill_opacity=1, stroke_width=0)


def group(key, cx):
    """[(막대, 성공률, 막대 안 분수 나은/전체)] × 2 (개복, 내시경). 11-20 사용자: 폭은 같게, 환자 수는 퍼센트와 함께 →
    막대 위 93%, 막대 안 81/87 (분모 = 그 치료를 받은 환자 수)"""
    out = []
    for (v, ok, n), col, dx in zip(DATA[key], (A, B), (-(BW + GAP) / 2, (BW + GAP) / 2)):
        r = Rectangle(width=BW, height=K * v, stroke_width=0, fill_color=col, fill_opacity=0.9)
        r.move_to([cx + dx, BASE + K * v / 2, 0])
        lab = MathTex(f"{v}\\%", font_size=LS, color=col).next_to(r, UP, buff=0.08)
        frac = MathTex(rf"\frac{{{ok}}}{{{n}}}", font_size=NS, color=WHITE).move_to(r.get_top() + DOWN * 0.5)
        out.append(VGroup(r, lab, frac))
    return VGroup(*out)


def grow(g):
    return [GrowFromEdge(g[0], DOWN), FadeIn(g[1]), FadeIn(g[2])]


def tex(*s, size=FS, y=EQ_Y):
    return fit_body(MathTex(*s, font_size=size)).move_to([0, y, 0])


class Short(ShortScene):
    def animate(self):
        axis = Line([-3.95, BASE, 0], [3.95, BASE, 0], color=P.RANGE_TEXT, stroke_width=4)
        sy = BASE - 0.55

        # 1 어느 쪽 결석에도 더 잘 듣는 치료법이 전체로 보면 더 못할까? (두 치료법 아이콘)
        self.go(1)
        ia, ib = scalpel([-2.3, 1.2, 0], s=1.9), scope([2.2, 1.2, 0], s=1.9)     # 11-20: 2.4배는 둘이 겹쳤다
        q = MathTex("?", font_size=110, color=P.RANGE_TEXT).move_to([0, 1.2, 0])
        self.play(FadeIn(ia, shift=RIGHT * 0.3), FadeIn(ib, shift=LEFT * 0.3), run_time=0.8)
        self.play(FadeIn(q, scale=1.5), run_time=0.5)

        # 2 1986년 연구: 아이콘이 위 범례로, 축 아래에 작은·큰 결석 자리 (두 묶음은 처음엔 가운데)
        self.go(2)
        legend = VGroup(scalpel([-1.8, 3.2, 0], s=1.4), scope([1.8, 3.2, 0], s=1.4))
        gs, gl = group("small", CX0["small"]), group("large", CX0["large"])
        stones = VGroup(stone(np.array([CX0["small"], sy, 0])), stone(np.array([CX0["large"], sy, 0]), big=True))
        self.play(out_fast(q), ReplacementTransform(VGroup(ia, ib), legend), Create(axis), run_time=0.9)
        self.play(FadeIn(stones, scale=1.4), run_time=0.6)

        # 3 작은 결석: 개복 81/87 = 93%, 내시경 234/270 = 87%
        self.go(3)
        self.play(*grow(gs[0]), run_time=0.7)
        self.play(*grow(gs[1]), run_time=0.7)

        # 4 큰 결석: 개복 192/263 = 73%, 내시경 55/80 = 69% (둘 다 파랑이 앞섬)
        self.go(4)
        self.play(*grow(gl[0]), run_time=0.7)
        self.play(*grow(gl[1]), run_time=0.7)
        wins = VGroup(*[SurroundingRectangle(VGroup(g[0][0], g[0][1]), color=A, buff=0.06, stroke_width=4) for g in (gs, gl)])
        self.play(Create(wins), run_time=0.5)

        # 5 두 묶음을 왼쪽으로 옮기고, 오른쪽에 합친 결과 78% vs 83% (11-20 사용자: 가운데 → 왼쪽 → 최종)
        self.go(5)
        self.play(out_fast(wins),
                  VGroup(gs, stones[0]).animate.shift(RIGHT * (CX1["small"] - CX0["small"])),
                  VGroup(gl, stones[1]).animate.shift(RIGHT * (CX1["large"] - CX0["large"])), run_time=0.8)
        ga = group("all", CX1["all"])
        sig = MathTex(r"\Sigma", font_size=60, color=P.TEXT).move_to([CX1["all"], sy, 0])
        self.play(FadeIn(sig), *grow(ga[0]), *grow(ga[1]), run_time=0.9)
        flip = SurroundingRectangle(VGroup(ga[1][0], ga[1][1]), color=B, buff=0.06, stroke_width=5)
        self.play(Create(flip), run_time=0.5)

        # 6 개복은 큰 결석 환자(263명)가, 내시경은 작은 결석 환자(270명)가 대부분 → 그 두 막대만 남기고 흐리게
        self.go(6)
        half = max(1.2, self.D(6) / 2 - 0.3)
        thin = VGroup(gs[0], gl[1])
        hl_a = SurroundingRectangle(gl[0], color=A, buff=0.08, stroke_width=6)
        hl_b = SurroundingRectangle(gs[1], color=B, buff=0.08, stroke_width=6)
        self.play(FadeOut(flip), thin.animate.set_opacity(0.3), run_time=0.6)
        self.play(Create(hl_a), Indicate(gl[0][2], color=WHITE, scale_factor=1.4), run_time=0.8)
        self.wait(max(0.1, half - 1.4))
        self.play(Create(hl_b), Indicate(gs[1][2], color=WHITE, scale_factor=1.4), run_time=0.8)

        # 7 전체 성공률 = 환자 수만큼 비중을 둔 값 (개복: 87/350·93% + 263/350·73%)
        self.go(7)
        eq = tex(r"78\%", "=", r"\tfrac{87}{350}", r"\cdot 93\%", "+", r"\tfrac{263}{350}", r"\cdot 73\%")
        eq[0].set_color(A); eq[5].set_color(P.HL_START)
        self.play(out_fast(VGroup(stones, sig, hl_b)), thin.animate.set_opacity(1), in_late(Write(eq)), run_time=1.4)
        self.emph(eq[5])

        # 8 어려운 환자를 많이 맡은 쪽이 합치면 더 못해 보인다
        self.go(8)
        self.play(Indicate(gl[0][0], color=A, scale_factor=1.05), hl_a.animate.set_stroke(width=9),
                  Indicate(ga[0][0], color=A, scale_factor=1.05), run_time=1.0)
