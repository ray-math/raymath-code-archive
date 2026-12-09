"""빛의 속도로 돌아와도 평균 60을 못 넘는다 (조화평균 2편). go(n)은 script.json의 n번째 문장. 1편(261116_왕복평균속도)과 같은 그림 말.
갈 때 30(파랑) → 1km에 2분. 올 때 b(주황) → 1km에 60/b분 → 0. 평균 (2+0)/2 = 1분 → 시속 60 = 2/(1/30+0).
배치 B (그림 크게, 식 크게, 묶음을 본문 가운데)."""
from pathlib import Path
import numpy as np
from shortskit.scene import *

P = Palette
A, B = P.OBJECT_A, P.OBJECT_B
ROAD_Y, X0, X1 = 2.4, -3.2, 3.2
EQ_Y, FS, LS = -2.7, 84, 58     # 11-21: 평균 막대와 식이 닿아 내림
MIN = 2.0                                       # 1분 = 막대 길이 (11-21: 1편과 같이 키움)
BX = -3.2
H = 0.75
YA, YB, YM = 1.1, 0.1, -0.9                     # 갈 때·올 때·평균 막대


ASSET = Path(__file__).resolve().parent / "assets"   # 11-21 사용자: 아이콘은 @podenthusiast(POD Gladiator, Magnific)에서 (CREDITS.txt)


def house(x):
    return ImageMobject(str(ASSET / "house.png")).set(height=1.25).move_to([x, ROAD_Y + 0.6, 0])


def office(x):
    return ImageMobject(str(ASSET / "office.png")).set(height=1.35).move_to([x, ROAD_Y + 0.65, 0])


def car(color, x, facing=1):
    name = "car_blue" if color == A else "car_orange"
    return ImageMobject(str(ASSET / (name + ("" if facing > 0 else "_left") + ".png"))).set(width=1.45).move_to([x, ROAD_Y + 0.38, 0])


def bar(minutes, color, y, opacity=0.9):
    w = max(0.03, MIN * minutes)
    return Rectangle(width=w, height=H, stroke_width=0, fill_color=color, fill_opacity=opacity).move_to([BX + w / 2, y, 0])


def hmean(a, b, res=None, size=None, y=None):
    """조화평균 식. 11-21 사용자: 1/a 분수 전체는 파랑, 1/b 분수 전체는 주황. 결과 강조는 형광펜(파랑 겹침 방지)"""
    fb = r"\frac{1}{%s}" % b if b != "0" else "0"
    parts = [r"\bar v", "=", r"\frac{2}{", r"\frac{1}{%s}" % a, "+", fb, "}"]
    if res:
        parts += [res[0], res[1]]
    m = tex(*parts, size=size or FS, y=EQ_Y if y is None else y)
    m[3].set_color(A); m[5].set_color(B)
    return m


def tex(*s, size=FS, y=EQ_Y, **kw):
    return fit_body(MathTex(*s, font_size=size, **kw)).move_to([0, y, 0])


class Short(ShortScene):
    def mark(self, owner, i):
        """형광펜 강조. 식에 붙여 식과 함께 사라지게"""
        box = focus_box(owner[i]).set_z_index(-1)
        self.play(FadeIn(box), run_time=0.4)
        return box        # 11-21: 바뀌는 항 교체 뒤 식에 붙이면 사라져서, 장면에 그대로 둔다

    def trip(self, go, back, flash=False):
        """차가 파랑(30)으로 갔다가 주황으로 돌아온다 (11-21 사용자: 대사에 나올 때마다 오가기)"""
        c1 = car(A, X0)
        v1 = MathTex("30", font_size=LS, color=A).add_updater(lambda m: m.next_to(c1, UP, buff=0.1))
        self.add(c1, v1)
        self.play(c1.animate.move_to([X1, c1.get_y(), 0]), run_time=go, rate_func=linear)
        v1.clear_updaters(); self.remove(c1, v1)
        c2 = car(B, X1, -1)
        self.add(c2)
        if flash:   # 11-21 사용자: 선 대신 차 뒤에 번개
            bl = ImageMobject(str(ASSET / "bolt.png")).set(height=0.8).add_updater(lambda m: m.next_to(c2, RIGHT, buff=0.05))
            self.add(bl)
            self.play(c2.animate.move_to([X0, c2.get_y(), 0]), run_time=back, rate_func=rush_into)
            self.wait(0.15)
            bl.clear_updaters(); self.remove(bl)
        else:
            self.play(c2.animate.move_to([X0, c2.get_y(), 0]), run_time=back, rate_func=linear)
        return c2

    def animate(self):
        road = Line([X0, ROAD_Y, 0], [X1, ROAD_Y, 0], color=P.RANGE_TEXT, stroke_width=8)
        towns = Group(house(X0 - 0.65), office(X1 + 0.65))    # 11-21 사용자: 집과 회사

        # 1 갈 때 30이면, 빛의 속도로 돌아와도 평균 60을 못 넘는다 (천천히 갔다가 번쩍 돌아옴, 평균 59.99…)
        self.go(1)
        self.play(Create(road), FadeIn(towns), run_time=0.5)
        c = self.trip(max(1.4, self.D(1) * 0.4), 0.3, flash=True)
        lim = tex(r"\bar v", r"\;<\;", r"2\times", r"30\,\mathrm{km/h}", size=FS + 16, y=0.3)   # 11-21 사용자: 시속 60 대신 '갈 때 속도의 두 배'
        lim[3].set_color(A)
        self.play(FadeOut(c), Write(lim), run_time=0.9)
        hl = self.mark(lim, 2)

        # 2 같은 거리 왕복 평균 = 조화평균 (식부터, a 파랑 b 주황)
        self.go(2)
        hm = hmean("a", "b", size=FS + 20, y=0.3)
        self.play(swap(VGroup(lim, hl), hm), run_time=1.0)
        self.pulse(hm)

        # 3 갈 때 30 → 1km에 2분 (차가 천천히 가는 동안 파랑 막대)
        self.go(3)
        ba = bar(2, A, YA)
        ta = MathTex(r"2\,\mathrm{min}", font_size=LS, color=A).next_to(ba, RIGHT, buff=0.15)
        hm2 = hmean("30", "b")
        self.play(swap_terms(hm, hm2), run_time=0.8)      # 11-21 사용자: 식 전체를 다시 쓰지 말고 바뀌는 항만
        self.pulse(hm2[3])                                  # '시속 30이면': 1/30
        c1 = car(A, X0)
        self.add(c1)
        self.play(c1.animate.move_to([X1, c1.get_y(), 0]), GrowFromEdge(ba, LEFT), run_time=max(1.2, self.D(3) - 1.4), rate_func=linear)
        self.play(FadeIn(ta), FadeOut(c1), run_time=0.4)

        # 4 올 때 빨라질수록 1분 → 30초 → 1초: 돌아오는 차도 빨라지고, 식의 b와 평균도 바뀐다
        self.go(4)
        steps = [("60", 1, r"1\,\mathrm{min}", ("=", r"40\,\mathrm{km/h}")), ("120", 0.5, r"30\,\mathrm{s}", ("=", r"48\,\mathrm{km/h}")),
                 ("3600", 1 / 60, r"1\,\mathrm{s}", (r"\approx", r"59.5\,\mathrm{km/h}"))]
        per = max(1.2, self.D(4) / 3)
        bb = tb = None
        for k, (b, m, lab, res) in enumerate(steps):
            nb = bar(m, B, YB)
            nt = MathTex(lab, font_size=LS, color=B).next_to(nb, RIGHT, buff=0.15)
            eq = hmean("30", b, res)
            cr = car(B, X1, -1)
            self.add(cr)
            back = max(0.15, per * 0.5 * m)
            anims = [cr.animate.move_to([X0, cr.get_y(), 0])]
            if bb is None:
                bb, tb = nb, nt
                anims += [GrowFromEdge(bb, LEFT), FadeIn(tb)]
            else:
                anims += [Transform(bb, nb), Transform(tb, nt)]
            self.play(*anims, swap_terms(hm2, eq), run_time=max(0.6, back), rate_func=linear)   # 주황 1/b와 결과만 바뀜
            self.remove(cr)
            hm2 = eq
            self.wait(max(0.05, per - max(0.6, back)))

        # 5 0분보다 짧을 수는 없다 (주황 막대 0, 식의 1/b → 0)
        self.go(5)
        z = bar(0, B, YB)
        t0 = MathTex(r"0", font_size=LS, color=B).next_to(z, RIGHT, buff=0.15)
        wall = DashedLine([BX, YB - 0.5, 0], [BX, YA + 0.5, 0], color=P.TEXT, dash_length=0.1)
        hm3 = hmean("30", "0")
        self.play(Transform(bb, z), Transform(tb, t0), Create(wall), swap_terms(hm2, hm3), run_time=0.9)
        self.pulse(hm3[5])                                  # '0분': 1/b → 0

        # 6 평균은 (2분 + 0분)/2 = 1km에 1분에서 멈춤 (평균 막대)
        self.go(6)
        bm = bar(1, P.TEXT, YM, opacity=0.75)
        tm = MathTex(r"1\,\mathrm{min}", font_size=LS).next_to(bm, RIGHT, buff=0.15)
        stop = DashedLine([BX + MIN, YM - 0.5, 0], [BX + MIN, YA + 0.5, 0], color=P.TEXT, dash_length=0.1)
        self.play(TransformFromCopy(ba, bm), FadeIn(tm), run_time=1.0)
        self.play(Create(stop), run_time=0.5)
        self.pulse(bm, tm)

        # 7 1km에 1분 = 시속 60 = 갈 때의 두 배
        self.go(7)
        two = tex(r"\bar v", "=", r"60\,\mathrm{km/h}", "=", r"2\times", "30", size=FS + 6)   # 11-21: 한 줄에 다 넣으니 너무 작아져 분수를 접고 결과만
        two[5].set_color(A)
        self.play(swap_terms(hm3, two), run_time=1.0)
        self.pulse(two[4], two[5])                          # '두 배'
        self.mark(two, 4)

        # 8 갈 때 써 버린 시간은 되찾을 수 없다 (차가 다시 오가고, 파랑 막대만 남음)
        self.go(8)
        self.play(out_fast(VGroup(bb, tb, bm, tm, stop, wall)), run_time=0.5)  # 식(two)은 끝까지 둔다
        c = self.trip(max(1.0, self.D(8) * 0.45), 0.25, flash=True)
        self.play(FadeOut(c), Indicate(ba, color=A, scale_factor=1.06), run_time=0.8)
