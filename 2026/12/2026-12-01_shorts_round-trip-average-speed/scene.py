"""왕복 평균 속도는 45일까 (조화평균 1편). go(n)은 script.json의 n번째 문장. 본편 코드 없음 → 새로 그림.
갈 때 30(파랑), 올 때 60(주황), 편도 60km → 2시간 + 1시간, 120km/3h = 40. 1km당 2분·1분 → 평균 1.5분 → 시속 40 = 2/(1/30+1/60).
본문에 한글 라벨 없음: 단위는 km·h·min. 배치 B (그림 크게, 식 크게, 묶음을 본문 가운데)."""
from pathlib import Path
import numpy as np
from shortskit.scene import *

P = Palette
A, B = P.OBJECT_A, P.OBJECT_B
ROAD_Y, X0, X1 = 2.2, -3.2, 3.2                # 길 (11-21: 그림이 작고 위로 몰려 키우고 내림)
STRIP_Y, HOUR = 0.5, (X1 - X0) / 3              # 시간 띠: 3시간 = 길 폭
EQ_Y, FS, LS = -1.6, 84, 58
MIN = 2.0                                       # 1km당 시간 막대: 1분 길이
BX = -3.2                                       # 막대 왼쪽 끝
H = 0.75                                        # 띠·막대 두께


ASSET = Path(__file__).resolve().parent / "assets"   # 11-21 사용자: 아이콘은 @podenthusiast(POD Gladiator, Magnific)에서 (CREDITS.txt)


def house(x):
    return ImageMobject(str(ASSET / "house.png")).set(height=1.25).move_to([x, ROAD_Y + 0.6, 0])


def office(x):
    return ImageMobject(str(ASSET / "office.png")).set(height=1.35).move_to([x, ROAD_Y + 0.65, 0])


def car(color, x, facing=1):
    name = "car_blue" if color == A else "car_orange"
    return ImageMobject(str(ASSET / (name + ("" if facing > 0 else "_left") + ".png"))).set(width=1.45).move_to([x, ROAD_Y + 0.38, 0])


def seg(x0, hours, color):
    return Rectangle(width=HOUR * hours, height=H, stroke_width=0, fill_color=color, fill_opacity=0.9).move_to(
        [x0 + HOUR * hours / 2, STRIP_Y, 0])


def bar(minutes, color, y):
    w = max(0.02, MIN * minutes)
    return Rectangle(width=w, height=H, stroke_width=0, fill_color=color, fill_opacity=0.9).move_to([BX + w / 2, y, 0])


def tex(*s, size=FS, y=EQ_Y, **kw):
    return fit_body(MathTex(*s, font_size=size, **kw)).move_to([0, y, 0])


class Short(ShortScene):
    def mark(self, owner, i):
        """결과 강조는 형광펜으로 (11-21 사용자: 30의 파랑과 강조 파랑이 겹쳤다). 형광펜은 식에 붙여 식과 함께 사라지게"""
        box = focus_box(owner[i]).set_z_index(-1)
        self.play(FadeIn(box), run_time=0.4)
        self.remove(box)
        owner.add_to_back(box)

    def trip(self, go, back, labels=True, during_go=(), during_back=(), bolt=False):
        """차가 파랑(30)으로 갔다가 주황(60)으로 돌아온다 (11-21 사용자: 대사에 나올 때마다 오가기)"""
        c1 = car(A, X0)
        v1 = MathTex("30", font_size=LS, color=A).add_updater(lambda m: m.next_to(c1, UP, buff=0.1))
        self.add(c1, *([v1] if labels else []))
        self.play(c1.animate.move_to([X1, c1.get_y(), 0]), *during_go, run_time=go, rate_func=linear)
        v1.clear_updaters(); self.remove(c1, v1)
        c2 = car(B, X1, -1)
        v2 = MathTex("60", font_size=LS, color=B).add_updater(lambda m: m.next_to(c2, UP, buff=0.1))
        self.add(c2, *([v2] if labels else []))
        if bolt:   # 11-21 사용자: 빛의 속도는 선 대신 차 뒤에 번개
            bl = ImageMobject(str(ASSET / "bolt.png")).set(height=0.8).add_updater(lambda m: m.next_to(c2, RIGHT, buff=0.05))
            self.add(bl)
        self.play(c2.animate.move_to([X0, c2.get_y(), 0]), *during_back, run_time=back, rate_func=linear)
        v2.clear_updaters()
        if bolt:
            bl.clear_updaters(); self.remove(bl)
        return Group(c2, v2) if labels else c2

    def animate(self):
        road = Line([X0, ROAD_Y, 0], [X1, ROAD_Y, 0], color=P.RANGE_TEXT, stroke_width=8)
        towns = Group(house(X0 - 0.65), office(X1 + 0.65))    # 11-21 사용자: 집과 회사

        # 1 갈 때 30, 올 때 60 → 평균은 45일까? (차가 천천히 갔다가 빠르게 돌아옴)
        self.go(1)
        self.play(Create(road), FadeIn(towns), run_time=0.5)
        go_t = max(1.2, (self.D(1) - 1.6) * 2 / 3)
        c = self.trip(go_t, go_t / 2)
        q = tex(r"\bar v", "=", r"45\,?", size=110)      # 11-21: '45?'만 떠 있으면 무슨 뜻인지 어색 → 평균 자리에
        q[2].set_color(P.RANGE_TEXT)
        self.play(FadeIn(q, scale=1.4), FadeOut(c), run_time=0.5)

        # 2 편도 60km
        self.go(2)
        br = BraceBetweenPoints([X0, ROAD_Y - 0.12, 0], [X1, ROAD_Y - 0.12, 0], direction=DOWN, color=P.TEXT)   # 11-21: 길 양 끝에 맞춤
        km = MathTex(r"60\,\mathrm{km}", font_size=LS).next_to(br, DOWN, buff=0.08)
        self.play(GrowFromCenter(br), FadeIn(km), run_time=0.7)

        # 3 갈 때 2시간, 올 때 1시간 (시간 띠: 파랑 2칸 | 주황 1칸)
        self.go(3)
        sa, sb = seg(X0, 2, A), seg(X0 + 2 * HOUR, 1, B)
        la = MathTex(r"2\,\mathrm{h}", font_size=LS, color=WHITE).move_to(sa)
        lb = MathTex(r"1\,\mathrm{h}", font_size=LS, color=WHITE).move_to(sb)
        self.play(out_fast(VGroup(br, km)), run_time=0.4)
        t3 = max(1.5, self.D(3) - 0.9)
        c = self.trip(t3 * 2 / 3, t3 / 3, labels=False, during_go=[GrowFromEdge(sa, LEFT)], during_back=[GrowFromEdge(sb, LEFT)])
        self.play(FadeIn(la), FadeIn(lb), FadeOut(c), run_time=0.4)

        # 4 120km를 3시간에 → 40
        self.go(4)
        eq = tex(r"\bar v", "=", r"\frac{120\,\mathrm{km}}{3\,\mathrm{h}}", "=", r"40\,\mathrm{km/h}")   # 11-21: 단위
        self.play(swap(q, eq), run_time=1.0)
        self.mark(eq, 4)

        # 5 느리게 달린 시간이 두 배 → 평균이 느린 쪽으로 (파랑 띠 가운데 점선, ×2)
        self.go(5)
        mid = DashedLine([X0 + HOUR, STRIP_Y - H / 2, 0], [X0 + HOUR, STRIP_Y + H / 2, 0], color=WHITE, dash_length=0.08)
        x2 = MathTex(r"\times 2", font_size=LS + 6, color=A).next_to(sa, UP, buff=0.35)
        self.play(Create(mid), FadeIn(x2, shift=DOWN * 0.2), run_time=0.7)
        self.pulse(sa, la)

        # 6 1km 가는 데 걸리는 시간으로 (길에서 1km 조각을 떼어 냄)
        self.go(6)
        piece = Line([X0, ROAD_Y, 0], [X0 + 0.9, ROAD_Y, 0], color=P.TEXT, stroke_width=16)
        one = MathTex(r"1\,\mathrm{km}", font_size=LS).next_to(piece, DOWN, buff=0.15)
        self.play(out_fast(VGroup(sa, sb, la, lb, mid, x2, eq)), in_late(Create(piece)), in_late(FadeIn(one)), run_time=0.9)
        clock = ImageMobject(str(ASSET / "clock.png")).set(height=1.6).move_to([0, STRIP_Y, 0])
        self.play(FadeIn(clock, scale=0.8), run_time=0.5)
        self.play(Wiggle(clock, scale_value=1.08), run_time=1.0)

        # 7 갈 때 2분, 올 때 1분 → 반반 평균 1.5분 (막대 두 개를 고르게)
        self.go(7)
        ya, yb, ym = 1.0, 0.1, -0.8
        ba, bb = bar(2, A, ya), bar(1, B, yb)
        ta = MathTex(r"2\,\mathrm{min}", font_size=LS, color=A).next_to(ba, RIGHT, buff=0.15)
        tb = MathTex(r"1\,\mathrm{min}", font_size=LS, color=B).next_to(bb, RIGHT, buff=0.15)
        self.play(out_fast(clock), in_late(GrowFromEdge(ba, LEFT)), in_late(FadeIn(ta)), run_time=0.8)
        self.play(GrowFromEdge(bb, LEFT), FadeIn(tb), run_time=0.6)
        # 11-21 사용자: 막대를 줄이며 윤곽선을 남긴 게 어색 → 두 막대는 그대로 두고 아래 줄에 회색 평균 막대
        bm = bar(1.5, P.RANGE_TEXT, ym)
        tm = MathTex(r"1.5\,\mathrm{min}", font_size=LS).next_to(bm, RIGHT, buff=0.15)
        avg = DashedLine([BX + MIN * 1.5, ym - H / 2 - 0.1, 0], [BX + MIN * 1.5, ya + H / 2 + 0.1, 0], color=P.TEXT, dash_length=0.1)
        self.play(TransformFromCopy(VGroup(ba, bb), bm), run_time=1.0)
        self.play(FadeIn(tm), run_time=0.6)     # 11-21: 평균 점선이 '1 min' 글자를 가로질러 뺐다

        # 8 1.5분이면 시속 40 → 뒤집어 평균 내고 다시 뒤집은 값 = 조화평균
        self.go(8)
        e1 = tex(r"1.5\,\mathrm{min/km}", r"\;\Rightarrow\;", r"40\,\mathrm{km/h}", y=EQ_Y - 0.4)
        self.play(Write(e1), run_time=1.0)
        self.pulse(e1[2])
        e2 = tex(r"\frac{2}{", r"\frac{1}{30}", "+", r"\frac{1}{60}", "}", "=", r"40\,\mathrm{km/h}", size=FS + 4, y=EQ_Y - 1.1)   # 11-21: 회색 평균 막대와 닿아 내림
        e2[1].set_color(A); e2[3].set_color(B)     # 11-21 사용자: 1/30 분수 전체를 파랑, 1/60 전체를 주황
        self.wait(max(0.1, self.D(8) / 2 - 1.6))
        self.play(swap(e1, e2), run_time=1.0)
        self.pulse(e2[1], e2[3])   # '뒤집어서 평균': 1/30, 1/60 (형광펜을 붙이면 번호가 밀리므로 먼저)
        self.mark(e2, 6)

        # 9 그럼 올 때 빛의 속도로 달리면 평균은? (돌아오는 차가 점점 빨라지다 번쩍)
        self.go(9)
        self.play(out_fast(VGroup(ba, bb, ta, tb, bm, tm, e2, piece, one)), run_time=0.5)
        q2 = tex("?", size=160, color=P.RANGE_TEXT, y=0.0)
        go = max(0.7, (self.D(9) - 1.6) / 3.2)
        for k, back in enumerate((go / 2, go / 5, 0.12)):
            c = self.trip(go * (0.6 if k else 1.0), back, labels=False, bolt=(k == 2))
            self.remove(c)
            if k == 0:
                self.play(FadeIn(q2, scale=1.5), run_time=0.3)
