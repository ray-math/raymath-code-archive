"""둠스데이 규칙 (ManimGX로 처음부터 작성, 2026-11-22). go(n)은 script.json의 n번째 문장, at(n, '말', k)은 그 말이 k번째로 시작되는 때.
수학: 4/4 → 6/6 = 26 + 31 + 6 = 63 = 7 × 9일. 이어진 두 달(4·5, 6·7, 8·9, 10·11월)은 늘 61일, 날짜가 2 늘어 63일.
2026년 둠스데이 SAT, 2027년 SUN, 2026-12-25 = 12/12 + 13 = SAT + 6 = FRI (datetime으로 확인).
11-22 사용자: 3초 훅 — 첫 프레임부터 요일 줄과 SAT 칸 카드. 요일 줄을 끝까지 들고 간다.
11-23 사용자: 로그인 일화 삭제 → 3/14·2/28(보라), 홀수 달 5/9↔9/5·7/11↔11/7(주황, 달과 날짜가 자리를 바꿈)로 둠스데이 판.
카드는 투명(종이가 비침), 크리스마스 계산은 판을 치우고 가운데서 따로.
콘웨이는 사진(Thane Plambeck, CC BY 2.0)을 참조해 Codex로 그린 그림. 2026·DOOMSDAY는 필요한 문장에만."""
import json
import os
from pathlib import Path

import manimgx as m

_V = json.loads((Path(os.environ["SHORTS_KIT_SHORT"]) / "voice.json").read_text())
_S = [l["start"] for l in _V["lines"]]

TXT, GRAY, BLUE, RED, ORANGE, YEL, PURPLE = "#000000", "#AAAAAA", "#245CB0", "#E02020", "#F08A24", "#FFD60A", "#8E44AD"
# 카드 색 (11-23 사용자): 짝수 달 같은 날 파랑, 2월 마지막 날·파이데이 보라, 달과 날짜가 바뀌는 홀수 달 주황
DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
CW, GX0, HY = 1.2, -3.6, 3.7             # 요일 줄: 칸 너비, SUN 칸 x, y (11-22: 처음 판은 너무 작아 키움)
SY, SH = 2.85, 0.95                      # 카드 쌓기: 첫 카드 y, 간격 (12-02: 0.82 → 0.95, 늘어난 본문 높이에 맞춰)
# 12-02 새 배치: 장면 띠 x -4.5..4.5, y 4.6..-5.0, 본문 가운데 (0, -0.2) = 화면 (510, 945), 1유닛 = 100px.
# 예전(띠 아래 끝 -4.2, 가운데 0.2)보다 아래로 0.8 늘어나 판·식·그림을 아래로 내리고 키웠다.
WD = "SUN MON TUE WED THU FRI SAT".split()


ASSETS = Path(os.environ["SHORTS_KIT_SHORT"]) / "assets"
GS = 1.45                                 # 둠스데이 판에서 카드 크기 (12-02: 1.35 → 1.45)
# 둠스데이 판 (11-23 사용자): 종류별로 한 줄씩. 위 보라(2/28, 3/14), 가운데 파랑(4/4 … 12/12), 아래 주황(5/9 ↔ 9/5, 7/11 ↔ 11/7).
# 1/3(평년만, 윤년은 1/4)은 대사에 없고 해마다 달라 넣지 않는다.
# 12-02: 세 줄 y 2.5/0.7/-1.1 → 2.4/-0.2/-2.8 (본문 가운데 -0.2), x 간격도 넓혀 판이 본문 폭의 약 90 %
SLOT = {(2, 28): (-1.2, 2.4), (3, 14): (1.2, 2.4),
        (4, 4): (-3.5, -0.2), (6, 6): (-1.75, -0.2), (8, 8): (0.0, -0.2), (10, 10): (1.75, -0.2), (12, 12): (3.5, -0.2),
        (5, 9): (-3.35, -2.8), (9, 5): (-1.05, -2.8), (7, 11): (1.05, -2.8), (11, 7): (3.35, -2.8)}


def slot(mo, d):
    x, y = SLOT[(mo, d)]
    return m.np.array([x, y, 0])


def split_card(a, b):
    """달·날짜 숫자를 따로 둔 카드: 둘이 자리를 바꾸는 장면용"""
    t = m.VGroup(tx(str(a), 42), tx("/", 42), tx(str(b), 42)).arrange(m.RIGHT, buff=0.03)
    if t.width > 0.92:
        t.scale_to_fit_width(0.92)
    box = m.RoundedRectangle(corner_radius=0.1, width=1.12, height=0.66, stroke_color=ORANGE, stroke_width=5, fill_opacity=0)
    return m.VGroup(box, t.move_to(box)).scale(GS)


def tx(s, size=40, color=TXT):
    return m.MathTex(s, font_size=size, color=color)


def col(c):
    return GX0 + c * CW


def card(s, color=BLUE):
    box = m.RoundedRectangle(corner_radius=0.1, width=1.12, height=0.66, stroke_color=color, stroke_width=5,
                             fill_opacity=0)          # 11-23 사용자: 카드 속은 종이가 비치게 (흰 칠 X)
    t = tx(s, 42, color if color == RED else TXT)
    if t.width > 0.92:                       # 10/10·12/12·12/25가 테두리를 넘지 않게
        t.scale_to_fit_width(0.92)
    return m.VGroup(box, t.move_to(box))


def row(*parts, y=-2.1, size=84):
    """식을 항마다 따로 둔다: 바뀌는 항만 바꾸고 말하는 항만 펄스하려고"""
    return m.VGroup(*[tx(p, size) for p in parts]).arrange(m.RIGHT, buff=0.18).move_to([0, y, 0])


class Short(m.Scene):
    def go(self, n):
        self.pause(max(0.0, _S[n - 1] - self.time))

    def at(self, n, word, k=1, *, lead=0.0):
        hits = [x for x in _V["lines"][n - 1]["words"] if word in x["w"]]
        w = hits[min(k, len(hits)) - 1]
        self.pause(max(0.0, _S[n - 1] + w["s"] - lead - self.time))

    def pulse(self, *mobs, k=1.15, t=0.4):
        """색은 그대로 두고 커졌다 돌아온다: 대사가 말하는 것에만"""
        self.play(*[x.animate(rate_func=m.there_and_back).scale(k) for x in mobs], run_time=t)

    def drop(self, c, i, color=BLUE):
        x = card(c, color).move_to([col(6), SY - i * SH, 0])
        self.play(m.FadeIn(x, shift=m.DOWN * 0.5), run_time=0.3)
        return x

    def construct(self):
        # 1 4/4·6/6·8/8 올해 전부 SAT (첫 프레임부터 요일 줄, SAT 칸, 4/4 카드)
        head = m.VGroup(*[tx(r"\text{%s}" % d, 40, BLUE if d == "SAT" else GRAY).move_to([col(c), HY, 0]) for c, d in enumerate(DAYS)])
        sat = m.RoundedRectangle(corner_radius=0.12, width=1.14, height=0.56, stroke_width=0, fill_color=BLUE,
                                 fill_opacity=0.18).move_to(head[6])
        year = tx("2026", 120).move_to([-0.6, 2.3, 0])          # 11-23: 왼쪽 빈 곳의 가운데
        cards = m.VGroup(card("4/4").move_to([col(6), SY, 0]))
        self.add(sat, head, year, cards)
        self.go(1)
        self.at(1, "유월")
        cards.add(self.drop("6/6", 1))
        self.at(1, "팔월")
        cards.add(self.drop("8/8", 2))
        self.at(1, "토요일")
        self.pulse(head[6], cards, k=1.1)

        # 2 10/10·12/12도 SAT, 내년(2027)엔 다섯 장 모두 SUN
        self.go(2)
        cards.add(self.drop("10/10", 3))
        self.at(2, "십이월")
        cards.add(self.drop("12/12", 4))
        self.at(2, "내년")
        sun = sat.copy().move_to(head[0])
        self.play(m.Transform(year, tx("2027", 120, ORANGE).move_to(year)), run_time=0.4)
        self.play(m.FadeOut(cards, shift=m.UP * 0.2), run_time=0.3)      # 투명 카드라 set_opacity 대신 Fade
        cards.shift(m.LEFT * 6 * CW)
        self.play(m.FadeIn(cards, shift=m.DOWN * 0.2), m.Transform(sat, sun),
                  head[6].animate.set_color(GRAY), head[0].animate.set_color(ORANGE), run_time=0.4)
        self.pulse(head[0], *cards, k=1.08)

        # 3 다시 2026: 4/4 → 6/6 = 26 + 31 + 6 = 63
        self.go(3)
        back = sat.copy().move_to(head[6])
        self.play(m.FadeOut(year), run_time=0.12)
        self.play(m.Transform(sat, back), cards.animate.move_to([col(6), SY - 2 * SH, 0]),
                  head[0].animate.set_color(GRAY), head[6].animate.set_color(BLUE), run_time=0.40)
        year.become(tx("2026", 120).move_to(year))
        self.play(m.FadeIn(year), run_time=0.12)
        e3 = row("26", "+", "31", "+", "6", "=", "63")
        mon = m.VGroup(*[tx(r"\text{%s}" % s, 34, GRAY).next_to(e3[i], m.UP, buff=0.2) for i, s in ((0, "APR"), (2, "MAY"), (4, "JUN"))])
        arc = m.CurvedArrow(cards[0].get_left() + m.LEFT * 0.05, cards[1].get_left() + m.LEFT * 0.05, angle=1.6, color=ORANGE, stroke_width=5)
        self.play(m.Create(arc), run_time=0.4)
        for word, k, i in (("이십육", 1, 0), ("삼십일", 1, 2), ("육일", 3, 4)):   # '육일': 육일까지·이십육일·육일 중 셋째
            self.at(3, word, k)
            self.play(m.FadeIn(e3[i], shift=m.UP * 0.2), m.FadeIn(mon[i // 2]), *([m.FadeIn(e3[i - 1])] if i else [m.FadeOut(year)]),
                      run_time=0.3)                                   # 2026은 연도가 바뀌는 1~3번에만
        self.at(3, "육십삼")
        self.play(m.FadeIn(e3[5:]), run_time=0.3)
        t63 = tx("63", 40, ORANGE).next_to(arc, m.LEFT, buff=0.1)
        self.play(m.FadeIn(t63), run_time=0.3)
        self.pulse(e3[6], t63, k=1.2)

        # 4 63 = 7 × 9, 딱 9주 (주 블록 9개)
        self.go(4)
        e4 = row("63", "=", "7", r"\times", "9", y=-3.45)
        self.play(m.Write(e4), run_time=0.7)
        blocks = m.VGroup(*[m.VGroup(m.RoundedRectangle(corner_radius=0.08, width=0.78, height=0.5, stroke_color=BLUE, stroke_width=4,
                                                        fill_color=BLUE, fill_opacity=0.12), tx("7", 36, BLUE)) for _ in range(9)])
        for b in blocks:
            b[1].move_to(b[0])
        blocks.arrange(m.RIGHT, buff=0.1).move_to([0, -4.45, 0])     # 7일짜리 주 9개
        self.at(4, "구주")
        self.play(
            m.LaggedStart(*[m.FadeIn(b, scale=0.5) for b in blocks], lag_ratio=0.12),
            e4[4].animate(rate_func=m.there_and_back).scale(1.25),
            run_time=0.7,
        )
        self.at(4, "그대로")
        self.pulse(cards[0], cards[1], head[6], k=1.1)

        # 5 두 달은 늘 61일 + 날짜 2 = 63: 6/6 → 8/8 → 10/10 → 12/12도 63
        self.go(5)
        e5 = row("61", "+", "2", "=", "63")
        self.play(m.FadeOut(m.VGroup(e3, mon)), m.FadeOut(blocks), run_time=0.3)
        self.play(m.FadeIn(e5[:1]), run_time=0.3)
        self.at(5, "이씩")
        self.play(m.FadeIn(e5[1:3]), run_time=0.3)
        self.pulse(e5[2], k=1.25)
        self.at(5, "다음")
        self.play(m.FadeIn(e5[3:]), run_time=0.3)
        arcs = m.VGroup(*[m.CurvedArrow(cards[i].get_left() + m.LEFT * 0.05, cards[i + 1].get_left() + m.LEFT * 0.05, angle=1.6,
                                        color=ORANGE, stroke_width=5) for i in (1, 2, 3)])
        labs = m.VGroup(*[tx("63", 40, ORANGE).next_to(a, m.LEFT, buff=0.1) for a in arcs])
        self.play(m.LaggedStart(*[m.AnimationGroup(m.Create(a), m.FadeIn(l)) for a, l in zip(arcs, labs)], lag_ratio=0.35), run_time=1.0)
        self.pulse(t63, labs, e5[4], k=1.15)

        # 6 콘웨이(그림) = 둠스데이 → 카드가 열두 달 판으로, 3/14 파이데이·2/28도 SAT
        self.go(6)
        self.play(m.FadeOut(m.VGroup(e4, e5, arc, arcs, t63, labs)), run_time=0.3)
        face = m.ImageMobject(str(ASSETS / "conway_cut.png")).scale_to_fit_height(4.3).move_to([-0.9, 0.95, 0])
        name = tx(r"\text{John H. Conway}", 50).next_to(face, m.DOWN, buff=0.15)
        self.play(m.FadeIn(face, shift=m.UP * 0.2), m.FadeIn(name), run_time=0.5)
        self.at(6, "둠스데이")
        dd = tx(r"\text{DOOMSDAY}", 60, BLUE).next_to(name, m.DOWN, buff=0.3)
        self.play(m.FadeIn(dd, shift=m.UP * 0.2), run_time=0.3)
        self.pulse(dd, head[6], *cards, k=1.1, t=0.4)
        self.at(6, "삼월", lead=0.7)
        self.play(m.FadeOut(m.VGroup(name, dd)), m.FadeOut(face),
                  *[cards[i].animate.scale(GS).move_to(slot(mo, mo)) for i, mo in enumerate((4, 6, 8, 10, 12))], run_time=0.7)
        special = m.VGroup()
        for (mo, d), tag, word in (((3, 14), r"\pi\ \text{DAY}", "삼월"), ((2, 28), r"\text{LAST DAY}", "이월")):
            self.at(6, word)
            c = card("%d/%d" % (mo, d), PURPLE).scale(GS).move_to(slot(mo, d))
            t = tx(tag, 36, PURPLE).next_to(c, m.DOWN, buff=0.1)
            self.play(m.FadeIn(c, scale=0.6), m.FadeIn(t), run_time=0.35)
            self.pulse(c, t, k=1.15)
            special.add(c, t)

        # 7 홀수 달: 5/9 ↔ 9/5, 7/11 ↔ 11/7 (달과 날짜가 자리를 바꾼다, 주황)
        self.go(7)
        odd = m.VGroup()
        for (a, b), w1, w2 in (((5, 9), "오월", "구월"), ((7, 11), "칠월", "십일월")):
            self.at(7, w1)
            c1 = split_card(a, b).move_to(slot(a, b))
            self.play(m.FadeIn(c1, scale=0.6), run_time=0.3)
            self.at(7, w2)
            c2 = c1.copy()
            self.add(c2)
            goal = split_card(b, a).move_to(slot(b, a))
            self.play(m.Transform(c2[0], goal[0]), m.Transform(c2[1][0], goal[1][2], path_arc=-m.PI),
                      m.Transform(c2[1][1], goal[1][1]), m.Transform(c2[1][2], goal[1][0], path_arc=-m.PI), run_time=0.6)
            sw = tx(r"\leftrightarrow", 48, ORANGE).move_to((c1.get_center() + c2.get_center()) / 2)
            self.play(m.FadeIn(sw), run_time=0.2)
            odd.add(c1, c2, sw)
        self.at(7, "바꾸면")
        grid = m.VGroup(special, cards, odd)
        self.pulse(*odd, k=1.1)
        self.pulse(*special, *cards, *odd, head[6], k=1.05)

        # 8 크리스마스는 따로 가운데서: 12/12 SAT +13일 → 12/25, 13 = 7 + 6 → SAT에서 6칸 → FRI
        self.go(8)
        XS, XY, XK = 2.3, 0.7, 1.85                         # 12-02: 크리스마스 카드 x ±1.9 → ±2.3, y 1.0 → 0.7, 크기 1.5 → 1.85
        xmas = card("12/25", RED).scale(XK).move_to([0, XY, 0])
        q = tx("?", 84, RED).next_to(xmas, m.RIGHT, buff=0.2)
        self.play(m.FadeOut(grid), m.FadeIn(xmas, scale=0.6), m.FadeIn(q), run_time=0.5)
        self.at(8, "십이월")
        dec = card("12/12").scale(XK).move_to([-XS, XY, 0])
        sat_l = tx(r"\text{SAT}", 52, BLUE).next_to(dec, m.DOWN, buff=0.2)
        hw = 1.12 * XK / 2
        self.play(xmas.animate.move_to([XS, XY, 0]), q.animate.next_to(m.np.array([XS + hw, XY, 0]), m.RIGHT, buff=0.1),
                  m.FadeIn(dec), m.FadeIn(sat_l), run_time=0.5)
        self.at(8, "십삼일")
        arr = m.Arrow(dec.get_right(), [XS - hw, XY, 0], buff=0.12, color=RED, stroke_width=6)
        p13 = tx("+13", 56, RED).next_to(arr, m.UP, buff=0.1)
        self.play(m.GrowArrow(arr), m.FadeIn(p13), run_time=0.4)
        self.at(8, "십삼은")
        e7 = row("13", "=", "7", "+", "6", y=-2.0, size=96)
        ring = m.RoundedRectangle(corner_radius=0.12, width=1.14, height=0.56, stroke_color=RED, stroke_width=5).move_to(head[6])   # 원은 안전 영역 위로 넘쳤다
        self.play(m.Write(e7), m.Create(ring), run_time=0.5)
        self.at(8, "더하기")
        for c in range(6):                                   # SAT → SUN(한 바퀴 넘어감) → … → FRI ('금요일' 전에 닿게)
            self.play(ring.animate.move_to(head[c]), run_time=0.1)
        self.at(8, "금요일")
        fri = tx(r"\text{FRI}", 52, RED).next_to(xmas, m.DOWN, buff=0.2)
        self.play(m.FadeOut(q), m.FadeIn(fri), head[5].animate.set_color(RED), run_time=0.4)
        self.pulse(xmas, fri, head[5], ring, e7[4], k=1.15)
        calc = m.VGroup(xmas, fri, dec, sat_l, arr, p13, e7, ring)

        # 9 이 규칙만 알아 두면 해마다 모든 요일이 빨리 나온다 (둠스데이 판으로 돌아옴)
        self.go(9)
        self.play(m.FadeOut(calc), head[5].animate.set_color(GRAY), run_time=0.4)
        self.play(m.FadeIn(grid, scale=0.9), run_time=0.5)
        self.pulse(*special, *cards, *odd, head[6], k=1.05)
        self.pause(max(0.0, _V["total"] - self.time - 1 / 30))
