"""13일의 금요일 (ManimGX로 처음부터 작성, 2026-11-22). go(n)은 script.json의 n번째 문장, at(n, '말')은 그 말이 시작되는 때.
수학: 13일이 FRI ⇔ 1일이 SUN. 다음 달 1일은 이번 달 날수 = 4주 + 나머지만큼 밀린다(31→3, 30→2, 28→0).
그레고리력 400년 = 365×400 + 97 = 146097일 = 7×20871주 → 4800달의 1일 요일: SUN 688, TUE·FRI 687, WED·THU 685, MON·SAT 684 (datetime으로 확인).
11-22 사용자 2차: 달력은 끝까지 남겨 설명에 쓴다 / 31·30·28일은 같은 달에서 각각 보여 준다(계속 오른쪽으로 가지 않게) /
막대는 0부터로 돌려 같아 보이게 하지 않는다 → 684 선 위로 남는 4칸을 보여 준다.
11-22 사용자 3차: 끝은 '13일의 금요일이 실제로 가장 많지만 차이는 4번뿐 → 기분 탓' (요일 줄을 13일의 요일로 바꿔 FRI 막대로 읽히게)."""
import datetime
import json
import os
from pathlib import Path

import manimgx as m

_V = json.loads((Path(os.environ["SHORTS_KIT_SHORT"]) / "voice.json").read_text())
_S = [l["start"] for l in _V["lines"]]

TXT, GRAY, BLUE, RED, ORANGE, YEL = "#000000", "#AAAAAA", "#245CB0", "#E02020", "#F08A24", "#FFD60A"
DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
C1 = [688, 684, 687, 685, 685, 687, 684]        # 4800달 중 1일이 그 요일인 달 (= 13일이 5칸 뒤 요일)
HOPS = [(datetime.date(2023, mo, 1).weekday() + 1) % 7 for mo in range(2, 13)]   # 2023-01-01 = SUN, 다음 달들 1일
CW, CH, GX0, HY, RY = 1.12, 0.6, -3.36, 3.75, 3.15     # 달력: 칸 너비·높이, 첫 칸 x, 요일 줄 y, 첫 주 y
BASE, BW, KZ = -3.4, 0.84, 0.42                        # 막대: 바닥 y, 너비, 680부터 1번당 높이


def tx(s, size=40, color=TXT):
    return m.MathTex(s, font_size=size, color=color)


def col(c):
    return GX0 + c * CW


def cell(r, c):
    return m.np.array([col(c), RY - (r - 1) * CH, 0])


def bar(i, v):
    h = KZ * (v - 680)
    return m.Rectangle(width=BW, height=h, stroke_width=0, fill_color=RED if i == 0 else BLUE,
                       fill_opacity=0.9).move_to([col(i), BASE + h / 2, 0])


def row(*parts, y=-1.5, size=64):
    """식을 항마다 따로 둔다: 바뀌는 항만 바꾸려고"""
    g = m.VGroup(*[tx(p, size) for p in parts]).arrange(m.RIGHT, buff=0.18)
    return g.move_to([0, y, 0])


class Short(m.Scene):
    def go(self, n):
        self.pause(max(0.0, _S[n - 1] - self.time))

    def at(self, n, word):
        w = next(x for x in _V["lines"][n - 1]["words"] if word in x["w"])
        self.pause(max(0.0, _S[n - 1] + w["s"] - self.time))

    def pulse(self, *mobs, k=1.15, t=0.45):
        """색은 그대로 두고 커졌다 돌아온다: 대사가 말하는 항에만"""
        self.play(*[x.animate(rate_func=m.there_and_back).scale(k) for x in mobs], run_time=t)

    def swap(self, old, new, t=0.5):
        self.play(m.Transform(old, new.move_to(old)), run_time=t)

    def construct(self):
        # 1 13일의 금요일 (2023년 1월: 1일 SUN, 13일 FRI)
        self.go(1)
        head = m.VGroup(*[tx(r"\text{%s}" % d, 32, RED if d == "FRI" else GRAY).move_to([col(c), HY, 0]) for c, d in enumerate(DAYS)])
        nums = m.VGroup(*[tx(str(n), 40).move_to(cell(1 + (n - 1) // 7, (n - 1) % 7)) for n in range(1, 32)])
        self.play(m.FadeIn(head), m.LaggedStart(*[m.FadeIn(x) for x in nums], lag_ratio=0.03), run_time=1.3)
        n13 = nums[12]
        ring = m.Circle(radius=0.33, color=RED, stroke_width=6).move_to(n13)
        big = tx(r"\text{FRI}\ 13", 96, RED).move_to([0, -1.9, 0])
        self.play(n13.animate.set_color(RED), m.Create(ring), m.FadeIn(big, scale=0.8), run_time=0.7)
        self.pulse(n13, ring, big, k=1.2)

        # 2 13일이 FRI이려면 1일이 SUN (1 → 13 화살표, 13 − 1 = 12 = 7 + 5, SUN + 5 = FRI)
        self.go(2)
        n1 = nums[0]
        arc = m.CurvedArrow(n1.get_center() + m.UP * 0.25, n13.get_center() + m.UP * 0.3, angle=-0.9, color=RED, stroke_width=5)
        e2a = tx(r"13 - 1 = 12 = 7 + 5", 64).move_to([0, -1.3, 0])
        e2b = tx(r"\text{SUN} + 5 = \text{FRI}", 64).move_to([0, -2.5, 0])
        e2b[0][:3].set_color(BLUE)
        e2b[0][-3:].set_color(RED)
        self.play(m.FadeOut(big), n1.animate.set_color(BLUE), head[0].animate.set_color(BLUE), m.Create(arc), run_time=0.7)
        self.play(m.Write(e2a), run_time=0.8)
        self.play(m.Write(e2b), run_time=0.7)
        self.pulse(n1, head[0], e2b[0][:3])

        # 3 다음 달 1일은 날수 = 4주 + 나머지만큼 밀린다. 같은 달에서 31·30·28일을 하나씩 (다음 달 1일이 WED → TUE → SUN)
        self.go(3)
        self.play(m.FadeOut(m.VGroup(arc, e2a, e2b, ring)), n13.animate.set_color(TXT), run_time=0.4)
        weeks = m.Rectangle(width=7 * CW, height=4 * CH, stroke_width=0, fill_color=GRAY, fill_opacity=0.18
                            ).move_to([0, RY - 1.5 * CH, 0])
        tail = nums[28:31]
        dot = m.VGroup(m.Circle(radius=0.3, color=BLUE, stroke_width=5, fill_color=BLUE, fill_opacity=0.15),
                       tx("1", 40, BLUE)).move_to(cell(5, 3))
        e3 = row("31", "=", r"4 \times 7", "+", "3", y=-1.5)
        e3[4].set_color(ORANGE)

        def shove(c):          # 이번 달 1일(SUN 칸)에서 다음 달 1일 칸까지
            return m.Arrow([col(0) - 0.2, 0.25, 0], [col(c) + 0.2, 0.25, 0], buff=0, color=ORANGE, stroke_width=6)

        arr = shove(3)
        self.play(m.FadeIn(weeks), run_time=0.4)
        self.play(tail.animate.set_color(ORANGE), m.Write(e3), run_time=0.8)
        self.play(m.FadeIn(dot, scale=0.6), m.GrowArrow(arr), run_time=0.5)
        self.at(3, "삼십일일")
        self.pulse(tail, e3[4], dot)
        self.at(3, "삼십일이면")
        self.play(m.FadeOut(nums[30]), dot.animate.move_to(cell(5, 2)), m.Transform(arr, shove(2)),
                  m.Transform(e3[0], tx("30", 64).move_to(e3[0])), m.Transform(e3[4], tx("2", 64, ORANGE).move_to(e3[4])), run_time=0.6)
        self.pulse(e3[4], dot)
        self.at(3, "이월")
        self.play(m.FadeOut(nums[28:30]), dot.animate.move_to(cell(5, 0)), m.FadeOut(arr),
                  m.Transform(e3[0], tx("28", 64).move_to(e3[0])), m.Transform(e3[4], tx("0", 64, ORANGE).move_to(e3[4])), run_time=0.6)
        self.pulse(e3[4], dot, head[0])

        # 4 윤년 규칙까지 → 400년 = 365×400 + 97일 = 7×20871주, 400년마다 같은 달력이 되풀이
        self.go(4)
        self.play(m.FadeOut(m.VGroup(e3, weeks)), nums[:28].animate.set_color(TXT).set_opacity(0.35), run_time=0.4)
        a1 = tx(r"365 \times 400", 64)
        a2 = tx(r"+\,97", 64, ORANGE)
        a3 = tx(r"= 146097", 64)
        top = m.VGroup(a1, a2).arrange(m.RIGHT, buff=0.2).move_to([0, -0.9, 0])     # 한 줄이면 안전 영역을 넘어 세 줄로
        a3.next_to(top, m.DOWN, buff=0.4, aligned_edge=m.LEFT).shift(m.RIGHT * 0.6)
        e4b = tx(r"= 7 \times 20871", 64).next_to(a3, m.DOWN, buff=0.4, aligned_edge=m.LEFT)
        e4a = m.VGroup(a1, a2, a3)
        self.play(m.Write(a1), run_time=0.6)
        self.play(m.Write(a2), run_time=0.5)
        self.pulse(a2)
        self.at(4, "사백년이")
        self.play(m.Write(a3), run_time=0.6)
        self.play(m.Write(e4b), run_time=0.7)
        self.pulse(e4b[0][-5:], k=1.18)          # 20871
        self.at(4, "사백년마다")
        self.play(nums[:28].animate.set_opacity(1), run_time=0.3)
        self.pulse(head, nums[:28], k=1.06)      # 같은 요일 배치가 되풀이

        # 5 4800달을 하나씩 밀어 가며 센다 (요일 줄 아래 '1'이 달마다 옮겨 가고 그 칸 수가 오른다) → SUN 688, 1등
        self.go(5)
        self.play(m.FadeOut(m.VGroup(nums[:28], e4a, e4b)), dot.animate.move_to([col(0), RY, 0]),
                  head.animate.set_color(GRAY), run_time=0.5)
        e5 = tx(r"4800 = 400 \times 12", 60).move_to([0, 1.55, 0])
        cnt = [0] * 7
        cnt[0] = 1
        nums5 = m.VGroup(*[m.Integer(cnt[c], font_size=40, color=TXT).move_to([col(c), 2.5, 0]) for c in range(7)])
        self.play(m.Write(e5), m.FadeIn(nums5), run_time=0.6)
        hop = max(0.12, (_S[4] + 2.6 - self.time) / len(HOPS))
        for c in HOPS:
            cnt[c] += 1
            self.play(dot.animate.move_to([col(c), RY, 0]), run_time=hop)
            nums5[c].set_value(cnt[c]).move_to([col(c), 2.5, 0])
        start = list(cnt)

        def count_up(mob, a):
            for c in range(7):
                nums5[c].set_value(round(start[c] + (C1[c] - start[c]) * a)).move_to([col(c), 2.5, 0])

        self.play(m.UpdateFromAlphaFunc(nums5, count_up), m.FadeOut(dot), run_time=1.0)
        axis = m.Line([col(0) - 0.55, BASE, 0], [col(6) + 0.55, BASE, 0], color=GRAY, stroke_width=4)
        base_lab = tx(r"680", 32, GRAY).next_to(axis.get_left(), m.DOWN, buff=0.12).shift(m.RIGHT * 0.3)
        bars = m.VGroup(*[bar(i, v) for i, v in enumerate(C1)])
        self.play(m.Create(axis), m.FadeIn(base_lab), *[m.GrowFromEdge(b, m.DOWN) for b in bars], run_time=0.8)
        fri = tx(r"\text{FRI}\ 13 = 688", 60, RED).move_to(e5)
        self.at(5, "육백")
        self.play(nums5[0].animate.set_color(RED), head[0].animate.set_color(RED), m.Transform(e5, fri), run_time=0.5)
        self.pulse(bars[0], nums5[0], head[0], e5, k=1.12)

        # 6 그러니 13일의 금요일이 실제로 가장 많다 (요일 줄이 다섯 칸 넘어가 13일의 요일로 → 1등 막대 위에 FRI)
        self.go(6)
        head13 = m.VGroup(*[tx(r"\text{%s}" % DAYS[(c + 5) % 7], 32, RED if c == 0 else GRAY).move_to([col(c), HY, 0]) for c in range(7)])
        self.play(m.Transform(head, head13), run_time=0.7)
        self.pulse(head[0], bars[0], nums5[0], e5, k=1.15)

        # 7 하지만 꼴찌와 차이는 많아봤자 4번 → 자주 온다는 건 기분 탓 (684 점선 위로 FRI만 4칸, 배찌체 글자)
        self.go(7)
        y684 = BASE + KZ * 4
        dash = m.DashedLine([col(0) - 0.55, y684, 0], [col(6) + 0.55, y684, 0], color=TXT, stroke_width=4, dash_length=0.15)
        self.at(7, "꼴찌")
        self.play(m.Create(dash), *[x.animate(rate_func=m.there_and_back).scale(1.15) for x in (bars[1], nums5[1], bars[6], nums5[6])],
                  run_time=0.4)          # 점선과 꼴찌 펄스를 함께: '많아봤자'에 글자가 늦지 않게
        self.at(7, "차이")
        gap = m.Rectangle(width=BW, height=KZ * 4, stroke_width=0, fill_color=YEL, fill_opacity=0.9
                          ).move_to([col(0), y684 + KZ * 2, 0])
        four = tx("4", 48).move_to(gap)
        e6 = row("688", "-", "684", "=", "4", y=1.55, size=60)
        hl = m.SurroundingRectangle(e6[4], buff=0.12, stroke_width=0, fill_color=YEL, fill_opacity=0.9)
        self.play(m.FadeOut(e5), m.FadeIn(hl), m.FadeIn(e6), m.FadeIn(gap), m.FadeIn(four), run_time=0.4)
        self.at(7, "많아")
        note = m.Text("많아봤자 4번!", font="Bazzi", font_size=44, color=RED).move_to([1.6, 0.6, 0]).rotate(0.05)
        self.play(m.FadeIn(note, scale=0.5), run_time=0.35)
        self.at(7, "기분")
        self.pulse(note, k=1.15)
        self.pause(max(0.0, _V["total"] - self.time - 1 / 30))
