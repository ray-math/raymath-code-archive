"""평균 10분 간격 버스의 평균 기다림 (검사 역설 + 버스 몰림). go(n)은 script.json의 n번째 문장. 본편 코드 없음 → 새로 그림.
11-16 2차(사용자): 실제로 간격이 들쭉날쭉해지는 상황(늦은 버스에 승객이 쌓이고, 뒤 버스가 따라붙음)을 먼저 보여 준다.
위: 도로·정류장·버스(사용자 제공 아이콘, 정류장에 닿으면 위치 핀). 아래: 기다림 그래프(가로 = 도착 시각, 세로 = 기다림).
검산: (5²/2 + 15²/2)/20 = 6.25분, 간격 일정(10)이면 5분. 배치 B."""
from pathlib import Path
import numpy as np
from shortskit.scene import *

P = Palette
ASSET = Path(__file__).resolve().parent / "assets"
ROAD_Y, XS = 2.0, 1.9                # 도로 높이, 정류장 x
BUS_W = 1.2
AX_Y, EQ_Y, FS, LS = -0.75, -3.0, 76, 50
REG = [(0, 10), (10, 20), (20, 30), (30, 40)]
ALT = [(0, 5), (5, 20), (20, 25), (25, 40)]


def bus(x, color=P.TEXT):
    b = ImageMobject(str(ASSET / "bus.png")).set_width(BUS_W)
    if color != P.TEXT:
        b.set_color(color)
    return b.move_to([x, ROAD_Y + b.height / 2 + 0.03, 0])


def tex(*s, size=FS, y=EQ_Y):
    return fit_body(MathTex(*s, font_size=size)).move_to([0, y, 0])


class Short(ShortScene):
    def pin_for(self, b):
        """버스가 정류장에 가까울수록 진해지는 위치 핀 (사용자: 도착하면 위에 지도 표기)"""
        p = ImageMobject(str(ASSET / "pin.png")).set_height(0.72).set_color(P.OBJECT_B)
        def upd(m):
            m.next_to(b, UP, buff=0.04)
            m.set_opacity(float(np.clip(1 - abs(b.get_x() - XS) / 0.45, 0, 1)))
        p.add_updater(upd); upd(p)
        self.add(p)
        return p

    def animate(self):
        road = Line([-4.6, ROAD_Y, 0], [4.6, ROAD_Y, 0], color=P.RANGE_TEXT, stroke_width=6)
        pole = VGroup(Line([XS + 0.75, ROAD_Y - 0.55, 0], [XS + 0.75, ROAD_Y + 0.75, 0], color=P.TEXT, stroke_width=5),
                      Circle(radius=0.17, color=P.TEXT, stroke_width=5).set_fill(P.MARKER, 1).move_to([XS + 0.75, ROAD_Y + 0.88, 0]))

        def person(i):
            return Dot([XS - 0.35 + 0.3 * (i % 5), ROAD_Y - 0.35 - 0.3 * (i // 5), 0], radius=0.1, color=P.OBJECT_C)

        ax = Axes(x_range=[0, 40, 5], y_range=[0, 15, 5], x_length=7.4, y_length=2.6,
                  axis_config={"color": P.RANGE_TEXT, "include_tip": False, "stroke_width": 4}).move_to([0.2, AX_Y, 0])
        xl = MathTex("t", font_size=LS - 6, color=P.RANGE_TEXT).next_to(ax.x_axis, RIGHT, buff=0.12)
        yl = MathTex("W", font_size=LS - 6, color=P.RANGE_TEXT).next_to(ax.y_axis, UP, buff=0.1)

        def tri(a, b, color=P.OBJECT_A):
            return Polygon(ax.c2p(a, 0), ax.c2p(a, b - a), ax.c2p(b, 0), stroke_color=color, stroke_width=4,
                           fill_color=color, fill_opacity=0.30)

        def avg(y, color):
            return DashedLine(ax.c2p(0, y), ax.c2p(40, y), color=color, stroke_width=4, dash_length=0.12)

        # 1 평균 10분마다 오는 버스, 아무 때나 가면 몇 분? (버스 셋이 같은 간격, 정류장에 닿으면 핀)
        self.go(1)
        B0, B1, B2 = bus(-3.1), bus(-0.1), bus(2.9)
        man = person(0)
        eq = tex(r"\overline{W}", "=", r"\;?")
        eq[2].set_color(P.HL_START)
        self.play(Create(road), FadeIn(pole), FadeIn(B0), FadeIn(B1), FadeIn(B2), run_time=0.6)
        pins = [self.pin_for(b) for b in (B0, B1, B2)]
        self.play(FadeIn(man, scale=2), Write(eq), *[b.animate.shift(RIGHT * 2.0) for b in (B0, B1, B2)],
                  run_time=max(1.5, self.D(1) - 0.9), rate_func=linear)
        self.emph(eq[2])

        # 2 정확히 10분마다면 평균 5분 (간격마다 기다림 삼각형, 평균 높이는 절반)
        self.go(2)
        reg = VGroup(*[tri(a, b) for a, b in REG])
        a5 = avg(5, P.TEXT)
        l5 = MathTex("5", font_size=LS).next_to(ax.c2p(40, 5), RIGHT, buff=0.15)
        eq2 = tex(r"\overline{W}", "=", r"\frac{10}{2}", "=", "5")
        self.play(Create(ax), FadeIn(xl), FadeIn(yl), run_time=0.6)
        self.play(LaggedStart(*[DrawBorderThenFill(t) for t in reg], lag_ratio=0.2), run_time=1.2)
        self.play(Create(a5), FadeIn(l5), swap(eq, eq2), run_time=0.9)

        # 3 한 대가 조금 늦으면 그 사이 정류장에 승객이 쌓인다 (늦는 버스는 주황, 천천히)
        self.go(3)
        late = B0                                         # 정류장 앞(−1.1)의 버스
        late.set_color(P.OBJECT_B)
        B3 = bus(-4.9)
        pins.append(self.pin_for(B3))
        crowd = VGroup(*[person(i) for i in range(1, 8)])
        self.add(B3)
        self.play(late.animate.shift(RIGHT * 1.0), B1.animate.shift(RIGHT * 2.8), B3.animate.shift(RIGHT * 2.6),
                  LaggedStart(*[FadeIn(d, scale=1.6) for d in crowd], lag_ratio=0.3),
                  run_time=max(1.8, self.D(3) - 0.3), rate_func=linear)

        # 4 태울 사람이 많아 더 늦고, 뒤 버스는 따라붙는다
        self.go(4)
        people = VGroup(man, *crowd)
        self.play(late.animate.move_to([XS, late.get_y(), 0]), B3.animate.shift(RIGHT * 1.6), run_time=1.2, rate_func=linear)
        self.play(LaggedStart(*[p.animate.move_to(late.get_center()).set_opacity(0) for p in people], lag_ratio=0.12),
                  B3.animate.move_to([XS - BUS_W - 0.25, B3.get_y(), 0]), run_time=max(1.5, self.D(4) - 1.6))

        # 5 간격이 5분, 15분처럼 벌어진다 (도로 위 짧은·긴 간격 + 그래프가 바뀜)
        self.go(5)
        B4 = bus(-3.6)
        pins.append(self.pin_for(B4))
        gs = BraceBetweenPoints([XS - BUS_W - 0.25, ROAD_Y - 0.12, 0], [XS, ROAD_Y - 0.12, 0], direction=DOWN, color=P.OBJECT_A)
        gl_ = BraceBetweenPoints([-3.6, ROAD_Y - 0.12, 0], [XS - BUS_W - 0.25, ROAD_Y - 0.12, 0], direction=DOWN, color=P.OBJECT_B)
        n5 = MathTex("5", font_size=LS, color=P.OBJECT_A).next_to(gs, DOWN, buff=0.06)
        n15 = MathTex("15", font_size=LS, color=P.OBJECT_B).next_to(gl_, DOWN, buff=0.06)
        alt = VGroup(*[tri(a, b, P.OBJECT_A if b - a == 5 else P.OBJECT_B) for a, b in ALT])
        eq3 = tex(r"\overline{T}", "=", r"\frac{5+15}{2}", "=", "10")
        self.play(FadeIn(B4, shift=RIGHT * 0.4), out_fast(VGroup(a5, l5)), run_time=0.5)
        self.play(GrowFromCenter(gs), FadeIn(n5), GrowFromCenter(gl_), FadeIn(n15),
                  *[Transform(r, a) for r, a in zip(reg, alt)], swap(eq2, eq3), run_time=1.2)

        # 6 평균 간격은 그대로 10분, 아무 때나 오면 4번 중 3번은 긴 간격
        self.go(6)
        band = VGroup(*[Line(ax.c2p(a, 0), ax.c2p(b, 0), stroke_width=14, color=P.OBJECT_B if b - a == 15 else P.OBJECT_A)
                        for a, b in ALT])
        eq4 = tex("P", "=", r"\frac{15}{20}", "=", r"\frac{3}{4}")
        eq4[4].set_color(P.HL_START)
        self.play(Create(band), swap(eq3, eq4), run_time=1.0)
        self.emph(eq4[4])

        # 7 긴 간격이면 평균 7분 30초, 짧은 간격이면 2분 30초 (삼각형 높이의 절반)
        self.go(7)
        mids = VGroup(*[DashedLine(ax.c2p(0, h), ax.c2p(b, h), color=c, stroke_width=5, dash_length=0.08)
                        for h, b, c in ((2.5, 5, P.OBJECT_A), (7.5, 20, P.OBJECT_B))])
        lab = VGroup(MathTex("2.5", font_size=LS - 6, color=P.OBJECT_A).next_to(ax.c2p(0, 2.5), LEFT, buff=0.15),
                     MathTex("7.5", font_size=LS - 6, color=P.OBJECT_B).next_to(ax.c2p(0, 7.5), LEFT, buff=0.15))
        eq5 = tex(r"\tfrac14", r"\cdot 2.5", "+", r"\tfrac34", r"\cdot 7.5")
        eq5[0].set_color(P.OBJECT_A); eq5[3].set_color(P.OBJECT_B)
        self.play(Create(mids), FadeIn(lab), swap(eq4, eq5), run_time=1.1)

        # 8 평균 6분 15초 > 5분
        self.go(8)
        a6 = avg(6.25, P.HIGHLIGHT)
        a5g = avg(5, P.GUIDE)
        eq6 = tex(r"\overline{W}", "=", "6.25", r">", "5")
        eq6[2].set_color(P.HL_START)
        self.play(out_fast(VGroup(mids, lab)), in_late(Create(a5g)), in_late(Create(a6)), swap(eq5, eq6), run_time=1.1)
        self.emph(eq6[2])
        for p in pins:
            p.clear_updaters()
