"""날짜만 넣으면 요일이 나오는 식 (3000년 1월 1일). go(n)은 script.json의 n번째 문장.
w ≡ d + [2.6m − 0.2] + y + [y/4] + [c/4] − 2c (mod 7), 0 = SUN, m: MAR=1 … FEB=12, 1·2월은 앞 해, 연도 = 100c + y.
3000.1.1 → d=1, m=11, c=29, y=99 → 1+28+99+24+7−58 = 101 = 7×14+3 → WED (검증: 작업자료/검증.md).
11-22 사용자: 식은 위에 고정, 그 문장이 말하는 항만 펄스하고 아래에 이유. 날짜는 마지막 문장에만, 요일 카드는 필요할 때만.
11-22 사용자 3차: 식의 네 부분(날 d / 달 [2.6m−0.2] / 해 y·[y/4] / 세기 [c/4]·−2c)은 색이 다르다.
  아직 설명 안 한 부분은 회색, 지금 설명하는 부분은 검정 → 펄스 뒤 제 색으로 고정, 다음 부분으로 넘어가면 앞 색은 옅게.
11-22 사용자 4차: 줄이 더해질 때마다 모든 줄이 최적 간격으로 다시 자리 잡는다(Flow, CE shortskit.scene.Stack의 GX판).
  공간이 모자라면 위 식(anchor)을 조금 줄여(최소 0.78배) 올리고, 그래도 모자라면 간격을 줄인다(최소 0.25, 넘으면 오류)."""
import json
import os
from pathlib import Path

import manimgx as m

_V = json.loads((Path(os.environ["SHORTS_KIT_SHORT"]) / "voice.json").read_text())
_S = [l["start"] for l in _V["lines"]]


def _cue(n, word):
    """n번째 문장에서 word가 들어간 첫 어절의 시작 시각 (없으면 문장 시작)"""
    line = _V["lines"][n - 1]
    for w in line.get("words", []):
        if word in w["w"]:
            return line["start"] + w["s"]
    return line["start"]


def _has(seq, x):
    return any(x is y for y in seq)


class Flow:
    """본문 세로 흐름: 위에 고정한 anchor(식) 아래로 행(row)을 쌓는다.
    add/remove/update는 모든 행의 새 자리를 계산해 이미 보이는 행의 이동(과 anchor 축소) 애니메이션을 돌려주고,
    새 행은 바로 제자리에 놓는다(등장 효과는 장면이 고른다).
      - 여유가 있으면: anchor 1배, 행 사이·anchor와 첫 행 사이 gap, 행 묶음은 anchor 아래 빈 영역의 세로 가운데
      - 모자라면: anchor를 줄여(위 끝 고정) 공간을 만들고, min_scale에서도 모자라면 gap을 줄인다. min_gap보다 좁으면 오류."""

    def __init__(self, anchor, top, bot, gap=0.5, min_gap=0.25, min_scale=0.78):
        self.anchor, self.top, self.bot = anchor, top, bot
        self.base_gap, self.gap, self.min_gap, self.min_scale = gap, gap, min_gap, min_scale
        self.h0, self.k, self.rows = anchor.height, 1.0, []

    def _solve(self):
        sr, n, span = sum(r.height for r in self.rows), len(self.rows), self.top - self.bot
        if n == 0 or self.h0 + n * self.gap + sr <= span:
            return 1.0, self.gap
        k = (span - n * self.gap - sr) / self.h0
        if k >= self.min_scale:
            return k, self.gap
        k = self.min_scale
        g = (span - self.h0 * k - sr) / n
        if g < self.min_gap:
            raise ValueError(f"본문 공간 부족: 간격 {g:.2f} < {self.min_gap}")
        return k, g

    def _settle(self, new=(), shown=()):
        k, g = self._solve()
        anims = []
        if abs(k - self.k) > 1e-3:
            anims.append(self.anchor.animate.scale(k / self.k).move_to([0, self.top - self.h0 * k / 2, 0]))
            self.k = k
        if self.rows:
            region_top = self.top - self.h0 * k - g
            block = sum(r.height for r in self.rows) + g * (len(self.rows) - 1)
            y = (region_top + self.bot) / 2 + block / 2
            for r in self.rows:
                c = [0, y - r.height / 2, 0]
                if _has(new, r) and not _has(shown, r):
                    r.move_to(c)
                elif abs(r.get_y() - c[1]) > 1e-3 or abs(r.get_x()) > 1e-3:
                    anims.append(r.animate.move_to(c))
                y -= r.height + g
        return anims

    def update(self, add=(), remove=(), at=None, shown=()):
        """행 빼기·더하기를 한 번에 (at: 더할 위치, shown: 이미 화면에 있어 움직여 올 행)"""
        self.rows = [r for r in self.rows if not _has(remove, r)]
        i = len(self.rows) if at is None else at
        self.rows[i:i] = list(add)
        return self._settle(new=add, shown=shown)

    def add(self, *rows, at=None, shown=()):
        return self.update(add=rows, at=at, shown=shown)

    def replace(self, old, new):
        """같은 자리의 행을 바꿔 끼운다 (식 변환 뒤)"""
        self.rows = [new if r is old else r for r in self.rows]

    def clear(self):
        """모든 행 퇴장 + anchor 원래 크기. 퇴장·복귀 애니메이션을 돌려준다"""
        anims = [m.FadeOut(m.VGroup(*self.rows))] if self.rows else []
        self.rows, self.gap = [], self.base_gap
        if abs(self.k - 1.0) > 1e-3:
            anims.append(self.anchor.animate.scale(1 / self.k).move_to([0, self.top - self.h0 / 2, 0]))
            self.k = 1.0
        return anims


class Short(m.Scene):
    """ManimGX 파일럿: 발화 시각까지 pause, 끝은 음성 길이에 맞춤"""

    def go(self, n):
        self.pause(max(0.0, _S[n - 1] - self.time))

    def at(self, n, word):
        self.pause(max(0.0, _cue(n, word) - self.time))

    def construct(self):
        TXT, GRAY, OFF, YEL = "#000000", "#9A9A9A", "#BDBDBD", "#FFD60A"
        DAY, MON, YEAR, CENT = "#7A3FB0", "#0F8B8D", "#245CB0", "#E07A10"          # 날 보라 / 달 청록 / 해 파랑 / 세기 주황
        LIGHT = {DAY: "#BC9FD7", MON: "#87C5C6", YEAR: "#91ADD7", CENT: "#EFBC87"}  # 흰색과 반반 섞은 옅은 색
        DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
        BODY_TOP, BODY_BOT = 4.05, -4.7               # 12-02 새 배치: 본문 띠 4.6..-5.0, 가운데 -0.2

        def tx(*s, size=64, color=TXT):
            return m.MathTex(*s, font_size=size, color=color)

        def pulse(*mobs, k=1.18, t=0.45):
            self.play(*[x.animate(rate_func=m.there_and_back).scale(k) for x in mobs], run_time=t)

        # ---- 식 (3줄, 위에 고정 = Flow의 anchor) ----
        A = tx(r"w", r"\equiv", r"d", r"+", r"[\,2.6", r"m", r"-0.2\,]")
        B = tx(r"+", r"y", r"+", r"\left[\frac{y}{4}\right]")
        C = tx(r"+", r"\left[\frac{c}{4}\right]", r"-", r"2c", r"\ (\mathrm{mod}\ 7)")
        F = m.VGroup(A, B, C).arrange(m.DOWN, buff=0.22)
        for row in (B, C):
            row.align_to(A[2], m.LEFT).shift(m.LEFT * 0.62)
        F.set_x(0).set_y(BODY_TOP - F.height / 2)
        flow = Flow(F, BODY_TOP, BODY_BOT)
        PART = {}                                         # 항 → 그 부분 색
        for mobs, col in (((A[2],), DAY), ((A[4], A[5], A[6]), MON), ((B[1], B[3]), YEAR), ((C[1], C[2], C[3]), CENT)):
            for x in mobs:
                PART[id(x)] = col
        TERMS = [A[2], A[4], A[5], A[6], B[1], B[3], C[1], C[2], C[3]]
        SIGNS = [A[0], A[1], A[3], B[0], B[2], C[0], C[4]]
        MONTH = m.VGroup(A[4], A[5], A[6])
        lit = []      # 제 색으로 고정된 항
        deco = []     # 행이 아닌 곁그림(화살표 등), 문장마다 비운다

        def focus(*mobs, extra=(), keep=False):
            """문장 시작: 아래 설명을 비우고(keep이면 그대로), 앞에서 색을 입힌 항은 옅게, 지금 설명할 항은 검정 (나머지는 회색 그대로)"""
            anims = [x.animate.set_color(LIGHT[PART[id(x)]]) for x in lit if not _has(mobs, x)]
            anims += [x.animate.set_color(TXT) for x in mobs]
            anims += ([] if keep else flow.clear()) + list(extra)
            if deco:
                anims.append(m.FadeOut(m.VGroup(*deco)))
                deco.clear()
            lit[:] = [x for x in lit if not _has(mobs, x)]
            if anims:
                self.play(*anims, run_time=0.3)

        def emph(*mobs, k=1.2):
            """펄스하면서 제 색으로 (식의 항)"""
            self.play(*[x.animate.set_color(PART[id(x)]) for x in mobs], run_time=0.15)
            pulse(*mobs, k=k)
            lit.extend(mobs)

        def mark(color, *mobs, k=1.3):
            """아래 설명의 숫자 강조: 색 바꾸고 펄스"""
            self.play(*[x.animate.set_color(color) for x in mobs], run_time=0.15)
            pulse(*mobs, k=k)

        # ---- 요일 카드 (이름 + 번호) ----
        def card(i, d):
            box = m.RoundedRectangle(corner_radius=0.12, width=1.0, height=1.15, stroke_color=GRAY, stroke_width=4,
                                     fill_color="#FFFFFF", fill_opacity=1)
            name = tx(r"\text{%s}" % d, size=32).move_to(box).shift(m.UP * 0.2)
            num = tx(str(i), size=34, color=GRAY).move_to(box).shift(m.DOWN * 0.27)
            return m.VGroup(box, name, num)

        cards = m.VGroup(*[card(i, d) for i, d in enumerate(DAYS)]).arrange(m.RIGHT, buff=0.15)

        # 1 날짜만 듣고 요일을 맞힐 수 있을까요? (요일 카드 위로 ?가 칸을 옮겨 다님)
        self.go(1)
        cards.move_to([0, -0.4, 0])
        frame = m.RoundedRectangle(corner_radius=0.14, width=1.16, height=1.31, stroke_color=YEAR, stroke_width=7).move_to(cards[0])
        q = tx(r"?", size=110, color=YEAR).next_to(frame, m.UP, buff=0.25)
        self.play(m.LaggedStart(*[m.FadeIn(c, shift=m.UP * 0.15) for c in cards], lag_ratio=0.06), run_time=0.8)
        self.play(m.FadeIn(frame), m.FadeIn(q), run_time=0.3)
        for i in (2, 5, 1, 4, 6):
            self.play(frame.animate.move_to(cards[i]), q.animate.next_to(cards[i], m.UP, buff=0.25), run_time=0.32)

        # 2 이 식에 날짜만 넣으면 됩니다. (식은 처음엔 모두 검정, 카드는 식 아래 빈 곳 가운데로)
        self.go(2)
        self.play(m.FadeOut(m.VGroup(frame, q)), *flow.add(cards, shown=(cards,)), run_time=0.5)
        self.play(m.Write(F), run_time=1.2)

        # 3 하루가 지나면 요일이 하루 밀리니, 날짜 d를 그대로 더합니다. (d만 검정, 나머지 회색 → d 보라)
        self.go(3)
        flow.gap = 1.3                                      # 카드 위 화살표(+1) 자리
        e3 = tx(r"d", r"\to", r"d+1", r"\;\Rightarrow\;", r"w+1", size=72)
        self.play(*[x.animate.set_color(OFF) for x in TERMS + SIGNS if x is not A[2]], *flow.add(e3, at=0), run_time=0.4)
        arc = m.CurvedArrow(cards[0].get_top() + m.UP * 0.1, cards[1].get_top() + m.UP * 0.1, angle=-1.6,
                            color=TXT, stroke_width=5)
        p1 = tx(r"+1", size=52).next_to(arc, m.UP, buff=0.08)
        self.play(m.Write(e3), run_time=0.8)
        self.play(m.Create(arc), m.FadeIn(p1), run_time=0.5)
        deco += [arc, p1]
        self.at(3, "디를")
        self.play(e3[0].animate.set_color(DAY), p1.animate.set_color(DAY), run_time=0.15)
        emph(A[2])

        # 4 1년은 365일, 7로 나누면 1이 남아 해마다 하루 밀리니, y를 더합니다. (카드 퇴장, 365 = 7×52 + 1)
        self.go(4)
        focus(B[1])
        e4 = tx(r"365", r"=", r"7 \times 52", r"+", r"1", size=90)
        flow.add(e4)
        self.play(m.Write(e4), run_time=0.8)
        self.at(4, "일이")
        mark(YEAR, e4[4])
        self.at(4, "와이를")
        emph(B[1], k=1.3)

        # 5 윤년은 4년마다 하루를 더 밀어서, y를 4로 나눈 몫을 더합니다. (365→366, 1→2 그 자리만, [y/4])
        self.go(5)
        focus(B[3], keep=True)            # e4는 비우지 않고 그 자리에서 바꿔 끼운다
        e5 = tx(r"366", r"=", r"7 \times 52", r"+", r"2", size=90)
        e5.move_to(e4)
        self.play(m.TransformMatchingTex(e4, e5, transform_mismatches=True), run_time=0.6)
        flow.replace(e4, e5)
        mark(YEAR, e5[4])
        self.at(5, "와이를")
        emph(B[3])

        # 6 100년은 윤년이 24번이라 124일, 7로 나누면 5가 남는데, 5일 밀리는 건 이틀 당기는 것과 같아 2c를 뺍니다.
        self.go(6)
        focus(C[2], C[3])
        e6a = tx(r"100 + 24", r"=", r"124", size=72)
        e6b = tx(r"124", r"=", r"7 \times 17", r"+", r"5", size=72)
        e6c = tx(r"+5", r"\equiv", r"-2", r"\ (\mathrm{mod}\ 7)", size=72)
        flow.add(e6a)
        self.play(m.Write(e6a), run_time=0.8)
        self.at(6, "칠로")
        move = flow.add(e6b)                                 # e6a가 올라가며 e6b가 아래로
        self.play(*move, m.ReplacementTransform(e6a[2].copy(), e6b[0]), m.FadeIn(e6b[1:]), run_time=0.6)
        mark(CENT, e6b[4])
        self.at(6, "오일")
        move = flow.update(remove=(e6a,), add=(e6c,))
        self.play(m.FadeOut(e6a), *move, run_time=0.4)
        self.play(m.Write(e6c), run_time=0.6)
        self.at(6, "이틀")
        mark(CENT, e6c[2])
        self.at(6, "이씨를")
        emph(C[2], C[3])

        # 7 400년마다는 윤년을 다시 넣으니, c를 4로 나눈 몫을 더합니다. (2000 +1, 2100 0, 2400 +1, [c/4])
        self.go(7)
        focus(C[1])
        yrs = m.VGroup()
        for yv, plus in (("2000", True), ("2100", False), ("2400", True)):
            box = m.RoundedRectangle(corner_radius=0.12, width=2.2, height=1.0, stroke_color=TXT if plus else GRAY,
                                     stroke_width=4)
            lab = tx(yv, size=60, color=TXT if plus else GRAY).move_to(box)
            sub = tx(r"+1" if plus else r"0", size=56, color=TXT if plus else GRAY).next_to(box, m.DOWN, buff=0.2)
            yrs.add(m.VGroup(box, lab, sub))
        yrs.arrange(m.RIGHT, buff=0.4)
        flow.add(yrs)
        self.play(m.LaggedStart(*[m.FadeIn(g[:2], shift=m.UP * 0.15) for g in yrs], lag_ratio=0.2), run_time=0.8)
        self.play(m.FadeIn(yrs[0][2]), m.FadeIn(yrs[2][2]), m.FadeIn(yrs[1][2]), run_time=0.4)
        self.at(7, "넣으니")
        mark(CENT, yrs[0][2], yrs[2][2], k=1.2)
        self.at(7, "씨를")
        emph(C[1])

        # 8 윤일은 2월 끝에 있어서, 1년을 3월부터 세면 이 규칙이 깔끔해집니다. (MAR=1 … FEB=12, m)
        self.go(8)
        focus(A[5])
        MONS = ["MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC", "JAN", "FEB"]
        VAL = [(26 * k - 2) // 10 for k in range(1, 13)]          # [2.6m − 0.2] = 2,5,7,10,12,15,18,20,23,25,28,31
        grid = m.VGroup()
        for k, name in enumerate(MONS):
            col = m.VGroup(tx(r"\text{%s}" % name, size=34), tx(str(k + 1), size=48))
            col[1].next_to(col[0], m.DOWN, buff=0.18)
            grid.add(col)
        row1, row2 = m.VGroup(*grid[:6]), m.VGroup(*grid[6:])
        for row in (row1, row2):
            row.arrange(m.RIGHT, buff=0.42, aligned_edge=m.UP)
        flow.add(row1, row2)
        febbox = m.SurroundingRectangle(grid[11], buff=0.12, color=TXT, stroke_width=5)
        self.play(m.FadeIn(grid[11], shift=m.DOWN * 0.1), run_time=0.18)
        self.at(8, "이월")
        self.play(m.Create(febbox), run_time=0.18)
        mark(MON, grid[11], k=1.2)
        self.at(8, "삼월부터")
        self.play(m.LaggedStart(*[m.FadeIn(c, shift=m.DOWN * 0.1) for c in grid[:11]], lag_ratio=0.05), run_time=0.4)
        mark(MON, grid[0], k=1.2)
        self.at(8, "규칙이")
        emph(A[5], k=1.3)

        # 9 한 달은 평균 30.6일이라 7로 나누면 2.6일씩 밀리고, 소수점 아래를 버려 달마다 정수로 맞춥니다.
        self.go(9)
        e9 = tx(r"30.6", r"=", r"7 \times 4", r"+", r"2.6", size=68)
        move = flow.add(e9, at=0)                             # 달 표가 내려가며 위에 식 자리가 생긴다
        self.play(*[x.animate.set_color(TXT) for x in MONTH], m.FadeOut(febbox),
                  grid[0].animate.set_color(TXT), grid[11].animate.set_color(TXT), *move, run_time=0.4)
        lit[:] = [x for x in lit if not _has(list(MONTH), x)]
        self.play(m.Write(e9), run_time=0.8)
        self.at(9, "이쩜육일씩")
        mark(MON, e9[4], k=1.25)
        self.at(9, "소수점")
        emph(*MONTH)
        newv = [tx(str(v), size=48, color=MON).move_to(col[1]) for col, v in zip(grid, VAL)]
        self.play(*[m.Transform(col[1], nv) for col, nv in zip(grid, newv)], run_time=0.8)

        # 10 3000년 1월 1일을 넣어 보면 1월은 앞 해의 열한 번째 달이라 2999년으로 계산하고 7로 나누면 3이므로, 수요일입니다.
        # 줄이 더해질 때마다 위의 줄들이 올라가고, 모자라면 위 식이 조금 줄어든다 (Flow)
        self.go(10)
        anims = [x.animate.set_color(PART[id(x)]) for x in TERMS] + [x.animate.set_color(TXT) for x in SIGNS]
        self.play(*flow.clear(), *anims, run_time=0.3)    # 마지막엔 식 전체가 제 색
        lit.clear()
        d10 = tx(r"3000.\,1.\,1", size=72)
        vals = tx(r"d=1", r",\ ", r"m=11", r",\ ", r"c=29", r",\ ", r"y=99", size=56)
        vals[0].set_color(DAY); vals[2].set_color(MON); vals[4].set_color(CENT); vals[6].set_color(YEAR)
        # 12-04 사용자: 1월이 왜 11번째 달인지 — 이 식은 3월 1일부터 센다는 배찌체 메모 (하드비거와 같은 색)
        note = m.VGroup(
            m.Text("이 식은 3월 1일을 한 해의 시작으로 셉니다", font="Bazzi", font_size=44, color="#A43B56"),
            m.Text("그래서 1월은 앞 해(2999년)의 11번째 달", font="Bazzi", font_size=44, color="#A43B56"),
        ).arrange(m.DOWN, buff=.10)
        if note.width > 7.8:
            note.scale_to_fit_width(7.8)
        E = tx(r"w", r"\equiv", r"1", r"+", r"28", r"+", r"99", r"+", r"24", r"+", r"7", r"-", r"58", size=56)
        E[2].set_color(DAY); E[4].set_color(MON); E[6].set_color(YEAR); E[8].set_color(YEAR)
        E[10].set_color(CENT); E[11].set_color(CENT); E[12].set_color(CENT)
        R = tx(r"=", r"101", r"=", r"7 \times 14", r"+", r"3", size=58)
        flow.add(d10)
        self.play(m.FadeIn(d10, shift=m.DOWN * 0.2), run_time=0.5)
        self.at(10, "일월은")
        move = flow.add(vals, note)
        self.play(*move, m.FadeIn(vals[2], shift=m.DOWN * 0.15), m.FadeIn(note, shift=m.DOWN * 0.1), run_time=0.4)
        self.at(10, "이천구백구십구년")
        self.play(m.FadeIn(vals[4], shift=m.DOWN * 0.15), m.FadeIn(vals[6], shift=m.DOWN * 0.15),
                  m.FadeIn(vals[0], shift=m.DOWN * 0.15), m.FadeIn(vals[1]), m.FadeIn(vals[3]), m.FadeIn(vals[5]), run_time=0.4)
        # 식의 항이 그 자리 숫자로 내려온다 (항만 바뀐다)
        self.play(m.FadeOut(note), run_time=0.25)            # 12-04 사용자: 메모는 11번째 달 설명 동안만 (먼저 사라지고 식이 들어온다)
        move = flow.update(remove=(note,), add=(E,))
        src = {2: A[2], 4: MONTH, 6: B[1], 8: B[3], 10: C[1], 12: C[3]}
        self.play(*move, m.FadeIn(E[0]), m.FadeIn(E[1]), *[m.FadeIn(E[i]) for i in (3, 5, 7, 9, 11)],
                  *[m.ReplacementTransform(src[i].copy(), E[i]) for i in src], run_time=0.8)
        self.at(10, "칠로")
        move = flow.add(R, cards)                             # 여기서 위 식이 조금 줄며 올라간다
        self.play(*move, m.Write(R), m.FadeIn(cards), run_time=0.6)
        self.at(10, "삼이므로")
        b3 = m.Rectangle(width=R[5].width + 0.24, height=R[5].height + 0.24, stroke_width=0,
                         fill_color=YEL, fill_opacity=0.9).move_to(R[5])
        self.play(m.FadeIn(b3), run_time=0.3)
        self.bring_to_front(R[5])
        self.at(10, "수요일")
        self.play(cards[3][0].animate.set_fill(YEL, opacity=1).set_stroke(TXT), run_time=0.3)
        pulse(cards[3], k=1.2)

        self.pause(max(0.0, _V["total"] - self.time - 1 / 30))
