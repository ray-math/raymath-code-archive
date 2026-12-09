"""쿠폰 수집가 문제: 왜 마지막 한 장만 안 나올까? go(n)은 script.json의 n번째 문장. 본편 코드 없음 → 새로 그림.
스티커는 도형으로 그린 6종(하트·별·번개·꽃·물방울·달), 저작권 캐릭터 없음 (11-19 사용자 시안 승인).
k종을 모은 뒤 새것 확률 (6−k)/6 → 평균 6/(6−k)번: 1, 1.2, 1.5, 2, 3, 6 → 합 14.7, 마지막 6/14.7 = 40.8%. 배치 B."""
import numpy as np
from shortskit.scene import *

P = Palette
COLS = ["#E85A9B", "#F2A33A", "#E8C21E", "#4CB87A", "#3E8EDE", "#8A5CC9"]
WAIT = [1, 1.2, 1.5, 2, 3, 6]
BOARD_Y, PILE_Y, BAR_BASE, BAR_K = 3.0, 1.15, -1.85, 0.38
EQ_Y, FS, LS = -2.95, 64, 44
SLOT = 1.05


def star(c, s):
    return Star(5, outer_radius=0.36 * s, inner_radius=0.15 * s, color=WHITE, fill_opacity=1, stroke_width=0).move_to(c)


def heart(c, s):
    t = np.linspace(0, TAU, 80)
    pts = [np.array([16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a), 0]) * 0.022 * s
           for a in t]
    return Polygon(*pts, color=WHITE, fill_opacity=1, stroke_width=0).move_to(c)


def moon(c, s):
    return Difference(Circle(0.34 * s), Circle(0.29 * s).shift(RIGHT * 0.19 * s + UP * 0.07 * s),
                      color=WHITE, fill_opacity=1, stroke_width=0).move_to(c)


def bolt(c, s):
    pts = [[0.1, 0.45, 0], [-0.25, -0.02, 0], [0.0, -0.02, 0], [-0.12, -0.45, 0], [0.27, 0.08, 0], [0.02, 0.08, 0]]
    return Polygon(*[np.array(q) * 0.85 * s for q in pts], color=WHITE, fill_opacity=1, stroke_width=0).move_to(c)


def flower(c, s):
    g = VGroup(*[Circle(0.14 * s, color=WHITE, fill_opacity=1, stroke_width=0).move_to(c + 0.17 * s * np.array([np.cos(a), np.sin(a), 0]))
                 for a in np.arange(5) * TAU / 5])
    return g.add(Circle(0.09 * s, color=WHITE, fill_opacity=1, stroke_width=0).move_to(c))


def drop(c, s):
    return VGroup(Circle(0.23 * s, color=WHITE, fill_opacity=1, stroke_width=0).move_to(c + DOWN * 0.08 * s),
                  Triangle(color=WHITE, fill_opacity=1, stroke_width=0).scale(0.24 * s).move_to(c + UP * 0.17 * s))


ICONS = [heart, star, bolt, flower, drop, moon]


def sticker(i, c=ORIGIN, size=SLOT):
    s = size / SLOT
    base = RoundedRectangle(corner_radius=0.18 * s, width=size, height=size, stroke_color=WHITE, stroke_width=5,
                            fill_color=COLS[i], fill_opacity=1).move_to(c)
    return VGroup(base, ICONS[i](c, s)).set_z_index(2)


def slots():
    g = VGroup(*[RoundedRectangle(corner_radius=0.18, width=SLOT, height=SLOT, stroke_color=P.GUIDE, stroke_width=4,
                                  fill_color=WHITE, fill_opacity=0.6) for _ in range(6)])
    return g.arrange(RIGHT, buff=0.15).move_to([0, BOARD_Y, 0])


def pile_pos(k):
    """겹친 스티커가 쌓이는 자리 (두 줄)"""
    return np.array([-3.25 + 0.72 * (k % 10), PILE_Y - 0.72 * (k // 10), 0])


def bar(i, h=None):
    h = WAIT[i] if h is None else h
    r = Rectangle(width=0.82, height=max(0.01, BAR_K * h), stroke_width=0, fill_color=COLS[i], fill_opacity=0.9)
    return r.move_to([-2.85 + 1.14 * i, BAR_BASE + BAR_K * h / 2, 0])


def tex(*s, size=FS, y=EQ_Y):
    return fit_body(MathTex(*s, font_size=size)).move_to([0, y, 0])


class Short(ShortScene):
    def draw(self, i, board, got, pile, run_time=0.45):
        """한 장 뽑기: 새것이면 판의 칸으로, 겹치면 아래 더미로"""
        s = sticker(i, [0, PILE_Y + 0.8, 0], 0.75)
        self.play(FadeIn(s, scale=0.6), run_time=run_time * 0.4)
        if i in got:
            k = len(pile)
            self.play(s.animate.scale(0.82).rotate(0.15 * ((k % 3) - 1)).move_to(pile_pos(k)), run_time=run_time * 0.6)
            pile.append(s)
        else:
            self.play(s.animate.scale(SLOT / 0.75).move_to(board[i]), run_time=run_time * 0.6)
            got[i] = s

    def animate(self):
        board = slots()

        # 1 여섯 종류를 모을 때 왜 마지막 한 장만 안 나올까? (다섯 칸 채움, 마지막 ?)
        self.go(1)
        first = VGroup(*[sticker(i, board[i].get_center()) for i in range(5)])
        q = MathTex("?", font_size=80, color=P.RANGE_TEXT).move_to(board[5])
        dup0 = VGroup(*[sticker(i, pile_pos(k), SLOT * 0.62).rotate(0.15 * ((k % 3) - 1)) for k, i in enumerate([0, 2, 1, 0, 3, 4, 2])])
        self.play(Create(board), LaggedStart(*[FadeIn(s, scale=0.7) for s in first], lag_ratio=0.15), run_time=1.0)
        self.play(FadeIn(q, scale=1.4), LaggedStart(*[FadeIn(s, shift=DOWN * 0.3) for s in dup0], lag_ratio=0.12),
                  run_time=max(1.0, self.D(1) - 1.4))
        self.play(Indicate(q, scale_factor=1.3), run_time=0.4)

        # 2 여섯 종류가 똑같은 확률로 (판 아래에 1/6)
        self.go(2)
        sixth = VGroup(*[MathTex(r"\tfrac16", font_size=40, color=P.RANGE_TEXT).next_to(b, DOWN, buff=0.12) for b in board])
        self.play(out_fast(VGroup(first, q, dup0)), in_late(FadeIn(sixth)), run_time=0.8)
        demo = VGroup(*[sticker(i, board[i].get_center()).set_opacity(0.35) for i in range(6)])
        self.play(LaggedStart(*[FadeIn(s) for s in demo], lag_ratio=0.1), run_time=0.8)

        # 3 처음엔 무엇이 나와도 새것 → 한 번 (첫 막대 1)
        self.go(3)
        self.play(FadeOut(VGroup(demo, sixth)), run_time=0.3)
        axis = Line([-3.4, BAR_BASE, 0], [3.4, BAR_BASE, 0], color=P.RANGE_TEXT, stroke_width=4)
        got, pile = {}, []
        self.play(Create(axis), run_time=0.3)
        self.draw(1, board, got, pile, 0.7)
        bars, nums = VGroup(), VGroup()
        b0 = bar(0); n0 = MathTex("1", font_size=LS).next_to(b0, UP, buff=0.08)
        self.play(GrowFromEdge(b0, DOWN), FadeIn(n0), run_time=0.5)
        bars.add(b0); nums.add(n0)

        # 4 다섯 종류를 모은 뒤에는 여섯 중 하나만 새것 (2~5단계 빠르게, 막대 1.2 1.5 2 3)
        self.go(4)
        seq = [[4], [4, 2], [1, 0], [2, 4, 3]]       # 단계마다: 겹치는 것 몇 장 뒤 마지막이 새것
        lab = ["1.2", "1.5", "2", "3"]
        rt = max(0.12, (self.D(4) - 0.6) / 20)
        for k, draws in enumerate(seq):
            for i in draws:
                self.draw(i, board, got, pile, rt * 2)
            b = bar(k + 1); n = MathTex(lab[k], font_size=LS).next_to(b, UP, buff=0.08)
            self.play(GrowFromEdge(b, DOWN), FadeIn(n), run_time=rt)
            bars.add(b); nums.add(n)
        last_q = MathTex(r"\tfrac16", font_size=52, color=COLS[5]).move_to(board[5])
        self.play(FadeIn(last_q, scale=1.4), run_time=0.4)

        # 5 확률 1/6 → 마지막 단계에만 평균 6번 (겹치는 게 계속 쌓이고, 막대 6)
        self.go(5)
        rt = max(0.22, (self.D(5) - 1.0) / 7)
        for i in [0, 3, 2, 4, 1]:
            self.draw(i, board, got, pile, rt)
        self.remove(last_q)
        self.draw(5, board, got, pile, rt * 1.4)
        b = bar(5); n = MathTex("6", font_size=LS + 8, color=COLS[5]).next_to(b, UP, buff=0.08)
        self.play(GrowFromEdge(b, DOWN), FadeIn(n), run_time=0.6)
        bars.add(b); nums.add(n)

        # 6 단계마다 더하면 평균 14.7번
        self.go(6)
        eq = tex("1", "+", r"\tfrac65", "+", r"\tfrac64", "+", r"\tfrac63", "+", r"\tfrac62", "+", "6", r"\approx", "14.7")
        eq[12].set_color(P.HL_START)
        self.play(Write(eq), run_time=1.3)
        self.emph(eq[12])

        # 7 마지막 한 장에만 6번, 전체의 40%가 넘게
        self.go(7)
        eq2 = tex(r"\frac{6}{14.7}", r"\approx", r"41\%")
        eq2[2].set_color(P.HL_START)
        box = SurroundingRectangle(VGroup(bars[5], nums[5]), color=COLS[5], buff=0.1, stroke_width=5)
        self.play(swap(eq, eq2), Create(box), bars[:5].animate.set_opacity(0.35), run_time=1.0)
        self.emph(eq2[2])

        # 8 가진 게 많을수록 겹치는 게 나오기 쉽다 (쌓인 겹친 스티커)
        self.go(8)
        self.play(bars[:5].animate.set_opacity(0.9), FadeOut(box),
                  LaggedStart(*[Wiggle(s, scale_value=1.15) for s in pile], lag_ratio=0.06), run_time=1.6)
