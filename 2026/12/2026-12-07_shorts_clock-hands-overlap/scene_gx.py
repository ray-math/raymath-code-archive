"""ManimGX 0.1.1 scene for the measured clock-hands Shorts narration."""

from fractions import Fraction
import json
from math import ceil, cos, pi, sin, tau
import os
from pathlib import Path
import re

import manimgx as m
import numpy as np


INK = "#000000"
GUIDE = "#777777"
BLUE = "#245CB0"
ORANGE = "#E87524"
GREEN = "#287563"
PALE_GREEN = "#95D6A1"
TRUE_RED = "#E02020"

HOUR_RATE = Fraction(1, 12)
RELATIVE_RATE = 1 - HOUR_RATE
PERIOD = 1 / RELATIVE_RATE
FIRST_MEETING = float(PERIOD)
DIAL_RADIUS = 3.05
MINUTE_HAND_RATIO = 0.74
FAST_PULSE = 0.32
APPROACH_TO_ELEVEN = 0.25
BODY_CENTER = np.array([0, -0.2, 0])
ROW_GAP = 0.45
DIM = 0.55
MEETINGS_IN_TWELVE_HOURS = int(12 / PERIOD)


def math_tex(*parts, size=74, color=INK):
    return m.MathTex(*parts, font_size=size, color=color).set_z_index(8)


def stack_positions(*heights):
    """Center the visible rows using the gap between their outer edges."""
    total = sum(heights) + ROW_GAP * (len(heights) - 1)
    top = BODY_CENTER[1] + total / 2
    positions = []
    for height in heights:
        positions.append(np.array([0, top - height / 2, 0]))
        top -= height + ROW_GAP
    return positions


def turn_direction(turns):
    angle = tau * (turns % 1)
    return np.array([sin(angle), cos(angle), 0])


def relative_turns(hours):
    return hours * float(RELATIVE_RATE)


def hangul(text):
    return re.sub(r"[^가-힣]", "", text)


# ---- 3D 다이버 시계 부품 (11-23 사용자: 서브마리너처럼 고급스럽게, GX 3D·빛, 러그 없이 동그라미+크라운, 눕히지 않음) ----
STEEL = "#E4E7EA"
BEZEL = "#0B0C0E"
DIAL_BLACK = "#050506"
PLATINUM = "#E6E8EB"
WHITE_GOLD = "#EEF0F2"
LUME = "#CFC6A8"
MAT_STEEL = dict(metallic=0.85, roughness=0.30)
MAT_POLISH = dict(metallic=1.0, roughness=0.14)
MAT_CERAMIC = dict(metallic=0.0, roughness=0.20, reflectance=0.30)
MAT_LACQUER = dict(metallic=0.0, roughness=0.30, reflectance=0.20)
MAT_LUME = dict(metallic=0.0, roughness=0.85, reflectance=0.3)
Z_DIAL, Z_MARK, Z_HOUR, Z_MIN, Z_INSERT = 0.10, 0.12, 0.20, 0.26, 0.33
BEZEL_FONT = "DIN Alternate"   # 11-23 사용자 「글자 폰트는 못 따라 하나?」: 실물 베젤 숫자(넓고 옆이 곧은 0)에 가장 가까운 설치 글꼴, 가로로 1.2배


def mat(mob, **k):
    return mob.set_material(m.Material(**k))


def polar(r, turns, z=0.0):
    p = r * turn_direction(turns)
    return np.array([p[0], p[1], z])


def lathe(profile, color, material, flute=0.0, count=120, res_v=144, center=(0, 0)):
    """(반지름, 높이) 단면을 z축으로 돌린 면. flute>0이면 바깥쪽에 둥근 홈(count개)을 판다."""
    rs = np.array([p[0] for p in profile], float)
    zs = np.array([p[1] for p in profile], float)
    s = np.linspace(0, 1, len(profile))

    def f(u, v):
        r, z = np.interp(u, s, rs), np.interp(u, s, zs)
        if flute:
            r -= flute * (1 - abs(np.sin(count / 2 * v))) ** 2 * min(1.0, 2 * u)
        return np.array([center[0] + r * np.cos(v), center[1] + r * np.sin(v), z])

    surf = m.Surface(f, u_range=(0, 1), v_range=(0, tau), resolution=(max(2, 3 * len(profile)), res_v),
                     checkerboard_colors=False, fill_color=color, fill_opacity=1, stroke_width=0)
    return mat(surf, **material)


def flat(mob, z, color, material, stroke=None, width=0):
    mob.set_fill(color, 1).set_stroke(stroke or color, width, opacity=1 if width else 0)
    mob.shift(z * m.OUT)
    return mat(mob, **material)


def framed(outer, inner, z, lume=LUME):
    """두 겹 표시: 빛나는 화이트골드 틀(아래) + 야광(위)."""
    return m.VGroup(flat(outer, z, WHITE_GOLD, MAT_POLISH), flat(inner, z + 0.008, lume, MAT_LUME))


def poly(*pts):
    return m.Polygon(*[[x, y, 0] for x, y in pts])


def hand_shape(kind, lume=LUME):
    """12시 방향(+y)으로 세운 바늘 (반지름 DIAL_RADIUS 기준): 화이트골드 틀 안에 야광, 문자판 위로 떠 있다."""
    R = DIAL_RADIUS
    if kind == "minute":            # 칼 모양 분침: 틀 안에 길쭉한 야광
        z, tip = Z_MIN, MINUTE_HAND_RATIO * R
        outer = poly((-0.026 * R, -0.09 * R), (0.026 * R, -0.09 * R), (0.044 * R, tip - 0.12 * R), (0, tip), (-0.044 * R, tip - 0.12 * R))
        inner = poly((-0.014 * R, 0.10 * R), (0.014 * R, 0.10 * R), (0.030 * R, tip - 0.125 * R), (0, tip - 0.035 * R),
                     (-0.030 * R, tip - 0.125 * R))
        return framed(outer, inner, z, lume)
    z = Z_HOUR
    ring_c, ring_r, tip = 0.395 * R, 0.092 * R, 0.55 * R
    shaft = framed(poly((-0.028 * R, -0.09 * R), (0.028 * R, -0.09 * R), (0.038 * R, ring_c - ring_r * 0.9), (-0.038 * R, ring_c - ring_r * 0.9)),
                   poly((-0.015 * R, 0.08 * R), (0.015 * R, 0.08 * R), (0.024 * R, ring_c - ring_r * 1.02), (-0.024 * R, ring_c - ring_r * 1.02)), z, lume)
    head = framed(poly((-0.052 * R, ring_c + ring_r * 0.72), (0.052 * R, ring_c + ring_r * 0.72), (0, tip)),
                  poly((-0.032 * R, ring_c + ring_r * 1.02), (0.032 * R, ring_c + ring_r * 1.02), (0, tip - 0.030 * R)), z, lume)
    ring = framed(m.Circle(radius=ring_r).move_to([0, ring_c, 0]), m.Circle(radius=ring_r * 0.74).move_to([0, ring_c, 0]), z, lume)
    spokes = m.VGroup(*[
        flat(m.Rectangle(width=0.016 * R, height=ring_r * 0.78).next_to(m.ORIGIN, m.UP, buff=0).rotate(-a, about_point=m.ORIGIN)
             .shift([0, ring_c, 0]), z + 0.014, WHITE_GOLD, MAT_POLISH)
        for a in (pi, pi / 3, -pi / 3)
    ])
    return m.VGroup(shaft, head, ring, spokes)


def engraved(mob, z):
    """새긴 글자: 아래로 비낀 어두운 홈 + 백금 칠."""
    shade = mob.copy().set_fill("#000000", 1).set_stroke(width=0).shift(0.012 * DIAL_RADIUS * (m.DOWN + m.RIGHT) * 0.6)
    return m.VGroup(flat(shade, z, "#000000", MAT_CERAMIC), flat(mob, z + 0.003, PLATINUM, MAT_POLISH))


def crown_parts():
    R = DIAL_RADIUS
    guards = m.VGroup()
    for side in (1, -1):              # 크라운 위아래 어깨
        def g(u, v, side=side):
            a = tau * (0.25 + side * (0.024 + 0.032 * v))          # 3시 기준 각
            r = R * (0.985 + 0.07 * u * (1 - ((v - 0.5) * 2) ** 4) * (1 - 0.5 * v))
            z = 0.22 * (1 - u ** 2) - 0.05
            return np.array([r * np.sin(a), r * np.cos(a), z])
        guards.add(mat(m.Surface(g, u_range=(0, 1), v_range=(0, 1), resolution=(12, 16), checkerboard_colors=False,
                                 fill_color=STEEL, fill_opacity=1, stroke_width=0), **MAT_STEEL))
    rc, x0, x1 = 0.125 * R, 0.99 * R, 1.135 * R

    def c(u, v):
        x = x0 + (x1 - x0) * u
        r = rc * (1 - 0.06 * max(0, u - 0.85) / 0.15) * (1 - 0.05 * (np.sin(30 * v) > 0)) if u > 0.25 else rc * 0.72
        return np.array([x, r * np.cos(v), 0.05 + r * np.sin(v)])

    crown = mat(m.Surface(c, u_range=(0, 1), v_range=(0, tau), resolution=(16, 120), checkerboard_colors=False,
                          fill_color=STEEL, fill_opacity=1, stroke_width=0), **MAT_POLISH)
    return m.VGroup(guards, crown)


def watch_face():
    R = DIAL_RADIUS
    case = lathe([(0.95 * R, 0.24), (0.985 * R, 0.21), (1.0 * R, 0.12), (0.995 * R, 0.0), (0.97 * R, -0.08)],
                 STEEL, MAT_STEEL, res_v=180)
    bezel = lathe([(0.937 * R, Z_INSERT), (0.950 * R, Z_INSERT + 0.012), (0.962 * R, 0.335), (0.978 * R, 0.30), (0.986 * R, 0.24)],
                  STEEL, MAT_POLISH, flute=0.016 * R, count=120, res_v=960)
    insert = flat(m.Annulus(inner_radius=0.80 * R, outer_radius=0.94 * R), Z_INSERT, BEZEL, MAT_CERAMIC)
    marks = m.VGroup()
    zt = Z_INSERT + 0.004
    for minute in range(60):
        t = minute / 60
        if minute == 0:
            tri = poly(*[tuple(polar(r, a)[:2]) for r, a in ((0.927 * R, -0.025), (0.927 * R, 0.025), (0.815 * R, 0))])
            marks.add(*engraved(tri, zt))
            hole = flat(poly(*[tuple(polar(r, a)[:2]) for r, a in ((0.912 * R, -0.017), (0.912 * R, 0.017), (0.84 * R, 0))]),
                        zt + 0.006, BEZEL, MAT_CERAMIC)
            pip = m.VGroup(flat(m.Circle(radius=0.024 * R).move_to(polar(0.894 * R, 0)), zt + 0.008, WHITE_GOLD, MAT_POLISH),
                           flat(m.Circle(radius=0.016 * R).move_to(polar(0.894 * R, 0)), zt + 0.012, LUME, MAT_LUME))
            marks.add(hole, pip)
        elif minute % 10 == 0:
            num = m.Text(str(minute), font=BEZEL_FONT, weight="BOLD", font_size=40).stretch(1.2, 0)
            num.rotate(-tau * t).move_to(polar(0.872 * R, t))
            marks.add(*engraved(num, zt))
        elif minute % 5 == 0:
            bar = m.Rectangle(width=0.020 * R, height=0.10 * R).rotate(-tau * t).move_to(polar(0.876 * R, t))
            marks.add(*engraved(bar, zt))
        elif minute < 15:
            tick = m.Rectangle(width=0.008 * R, height=0.058 * R).rotate(-tau * t).move_to(polar(0.897 * R, t))
            marks.add(*engraved(tick, zt))
    rehaut = lathe([(0.80 * R, Z_INSERT - 0.01), (0.776 * R, Z_DIAL + 0.01)], "#1A1B1E", MAT_LACQUER)
    rehaut_ticks = m.VGroup(*[
        m.Line(polar(0.797 * R, k / 60, Z_INSERT - 0.008), polar(0.782 * R, k / 60, Z_DIAL + 0.06), color="#55585C", stroke_width=1.2)
        for k in range(60)
    ])
    dial = flat(m.Circle(radius=0.778 * R), Z_DIAL, DIAL_BLACK, MAT_LACQUER)
    track = m.VGroup(*[
        m.Line(polar(0.768 * R, k / 60, Z_DIAL + 0.003), polar((0.748 if k % 5 else 0.738) * R, k / 60, Z_DIAL + 0.003),
               color="#EDEDED", stroke_width=1.8 if k % 5 else 2.6)
        for k in range(60)
    ])
    indices = m.VGroup()
    for hour in range(12):
        t = hour / 12
        if hour == 0:
            outer = poly(*[tuple(polar(r, a)[:2]) for r, a in ((0.720 * R, -0.028), (0.720 * R, 0.028), (0.540 * R, 0))])
            inner = poly(*[tuple(polar(r, a)[:2]) for r, a in ((0.706 * R, -0.0215), (0.706 * R, 0.0215), (0.568 * R, 0))])
            indices.add(framed(outer, inner, Z_MARK))
        elif hour % 3 == 0:
            outer = m.Rectangle(width=0.086 * R, height=0.185 * R).rotate(-tau * t).move_to(polar(0.628 * R, t))
            inner = m.Rectangle(width=0.060 * R, height=0.159 * R).rotate(-tau * t).move_to(polar(0.628 * R, t))
            indices.add(framed(outer, inner, Z_MARK))
        else:
            ring = lathe([(0.050 * R, Z_MARK + 0.012), (0.060 * R, Z_MARK + 0.02), (0.068 * R, Z_MARK)], WHITE_GOLD, MAT_POLISH,
                         res_v=48, center=tuple(polar(0.655 * R, t)[:2]))
            lume = flat(m.Circle(radius=0.051 * R).move_to(polar(0.655 * R, t)), Z_MARK + 0.012, LUME, MAT_LUME)
            indices.add(m.VGroup(ring, lume))
    return m.VGroup(crown_parts(), case, bezel, insert, marks, rehaut, rehaut_ticks, dial, track, indices)


TILT = 0                     # 11-23 사용자: 눕히지 마


def watch_lights():
    return (m.EnvironmentLight(intensity=1.2), m.SunLight(np.array([-3, 4, 7]), intensity=0.6),
            m.PointLight(np.array([-1.4, 2.4, 3.2]), intensity=3, radius=14),
            m.SunLight(np.array([0.5, -5, 4]), intensity=0.9, shadows=False))


class ClockDial:
    """Fixed face with two hands driven by one elapsed-time tracker. 3D 다이버 시계 (상표·글자·러그 없음)."""

    def __init__(self, elapsed):
        self.elapsed = elapsed
        self.anchor = m.Point(m.ORIGIN)                       # 회전축 (문자판 중심)
        self.reach = m.Point(DIAL_RADIUS * m.RIGHT)           # 반지름 기준점 (x축 위라 기울여도 그대로)
        balance = m.Point(-1.135 * DIAL_RADIUS * m.RIGHT).set_opacity(0)   # 크라운 반대편: 화면 배치에서 문자판이 가운데 오게
        self.face = m.VGroup(watch_face(), self.anchor, self.reach, balance)
        self.face.rotate(-TILT, axis=m.RIGHT, about_point=m.ORIGIN)
        self.rim = self.face            # 예전 코드와 맞춤 (face 전체를 옮긴다)
        self.mix = {"minute": m.ValueTracker(0), "hour": m.ValueTracker(0)}      # 0 흰 야광 → 1 강조색 (투명도 대신 색을 섞는다)
        self.target = {"minute": BLUE, "hour": ORANGE}
        self.minute = self.make_hand("minute", 1)
        self.hour = self.make_hand("hour", float(HOUR_RATE))
        self.pin = self.follow(lambda: mat(m.Circle(radius=0.042 * DIAL_RADIUS).set_fill(WHITE_GOLD, 1).set_stroke(width=0)
                                           .shift(0.29 * m.OUT), **MAT_POLISH))
        self.parts = (self.face, self.minute, self.hour, self.pin)

    @property
    def center(self):
        return self.anchor.get_center()

    @property
    def radius(self):
        return float(np.linalg.norm(self.reach.get_center() - self.anchor.get_center()))

    def to_world(self, mob):
        """문자판 평면(원점, 반지름 DIAL_RADIUS)에서 만든 것을 지금 시계 자리로 옮긴다."""
        return (mob.rotate(-TILT, axis=m.RIGHT, about_point=m.ORIGIN)
                .scale(self.radius / DIAL_RADIUS, about_point=m.ORIGIN).shift(self.center))

    def point(self, p):
        q = np.array(p, float)
        c, s = cos(-TILT), sin(-TILT)
        q = np.array([q[0], c * q[1] - s * q[2], s * q[1] + c * q[2]])
        return self.center + q * self.radius / DIAL_RADIUS

    def follow(self, build):
        mob = self.to_world(build())
        mob.add_updater(lambda x: x.become(self.to_world(build())))
        return mob

    def placed(self, kind, rate):
        turns = rate * self.elapsed.get_value()
        return self.to_world(hand_shape(kind, lume=self.lume(kind)).rotate(-tau * turns, about_point=m.ORIGIN))

    def lume(self, kind):
        """바늘 안 야광 색 (11-23 사용자: 강조는 바늘의 흰 부분 색이 바뀌게)."""
        t = min(1.0, max(0.0, self.mix[kind].get_value()))
        a = np.array([int(LUME[i:i + 2], 16) for i in (1, 3, 5)], float)
        b = np.array([int(self.target[kind][i:i + 2], 16) for i in (1, 3, 5)], float)
        return "#%02X%02X%02X" % tuple(int(round(x)) for x in a + (b - a) * t)

    def make_hand(self, kind, rate):
        hand = self.placed(kind, rate)
        hand.add_updater(lambda x: x.become(self.placed(kind, rate)))
        return hand

    def refresh(self):
        for mob in (self.minute, self.hour, self.pin):
            mob.update()

    def hand_end(self, rate, ratio, z=0.15):
        return self.point(np.append(DIAL_RADIUS * ratio * turn_direction(rate * self.elapsed.get_value())[:2], z))

    def gap(self, hours):
        minute_angle = pi / 2 - tau * (hours - 1)
        gap = max(0.001, tau * (1 - relative_turns(hours)))
        arc = m.Arc(radius=DIAL_RADIUS * 0.30, start_angle=minute_angle, angle=-gap, color=BLUE, stroke_width=6,
                    stroke_opacity=min(1.0, gap / 0.08)).shift(0.16 * m.OUT)
        return self.to_world(arc)

    def overlap_highlight(self):
        return m.Line(self.point([0, 0, 0.15]), self.hand_end(1, MINUTE_HAND_RATIO),
                      color=PALE_GREEN, stroke_width=10, stroke_opacity=0)

    def last_hour_arc(self):
        arc = m.Arc(radius=DIAL_RADIUS * 0.785, start_angle=pi / 2, angle=tau / 12, color=BLUE,
                    stroke_width=10, stroke_opacity=0.9).shift(0.16 * m.OUT)
        return self.to_world(arc)


def meeting_row():
    dots = m.VGroup(*[
        m.Circle(radius=0.087, color=GUIDE, stroke_width=2.3, stroke_opacity=0.66)
        for _ in range(MEETINGS_IN_TWELVE_HOURS)
    ])
    return dots.arrange(m.RIGHT, buff=0.30)


def mark_meeting(dot):
    dot.set_stroke(GREEN, opacity=1)
    dot.set_fill(GREEN, opacity=1)


def last_hour_display(elapsed):
    hour_digit = m.Integer(1, font_size=68, color=INK)
    tens = m.Integer(0, font_size=68, color=INK)
    ones = m.Integer(0, font_size=68, color=INK)
    display = m.VGroup(
        m.Integer(1, font_size=68, color=INK), hour_digit,
        math_tex(r"\mathord{:}", size=68), tens, ones,
    )
    for glyph, x in zip(display, (-0.57, -0.31, 0, 0.31, 0.57)):
        glyph.move_to([x, 0, 0]).set_z_index(8)

    def update_time(_display):
        minutes = int((elapsed.get_value() - 11) * 60 + 1e-9)
        minute_tens, minute_ones = divmod(minutes % 60, 10)
        for glyph, value in ((hour_digit, 1 + minutes // 60), (tens, minute_tens), (ones, minute_ones)):
            if glyph.get_value() != value:
                center = glyph.get_center()
                glyph.set_value(value).move_to(center)

    display.add_updater(update_time)
    return display


class Short(m.ThreeDScene):
    def setup(self):
        directory = Path(os.environ["SHORTS_KIT_SHORT"])
        tag = os.getenv("SHORTS_KIT_TAG", "")
        voice_name = f"voice@{tag}.json" if tag else "voice.json"
        voice = json.loads((directory / voice_name).read_text())
        script = json.loads((directory / "script.json").read_text())
        self.lines = voice["lines"]
        self.total = voice["total"]
        if len(self.lines) != 8 or [line["text"] for line in self.lines] != [
            line["text"] for line in script["lines"]
        ]:
            raise ValueError("Clock scene requires the eight selected manuscript lines.")
        for line in self.lines:
            if not line.get("words") or len(line.get("char_times", [])) != len(hangul(line["tts"])):
                raise ValueError(f"Missing measured voice cues in line {line['n']}.")

    def cue(self, line_number, phrase=""):
        line = self.lines[line_number - 1]
        if not phrase:
            return line["start"]
        index = hangul(line["tts"]).index(hangul(phrase))
        return line["start"] + line["char_times"][index]

    def until(self, timestamp):
        gap = timestamp - self.time
        if gap < -1 / m.config.frame_rate:
            raise ValueError(f"Clock cue at {timestamp:.3f}s passed at {self.time:.3f}s.")
        if gap > 1e-6:
            self.pause(gap)

    def sweep_until(self, hours, end):
        duration = end - self.time
        if duration <= 1 / m.config.frame_rate:
            raise ValueError(f"No time to sweep the clock to hour {hours:g} by {end:.3f}s.")
        self.play(self.elapsed.animate.set_value(hours), run_time=duration, rate_func=m.linear)

    def pulse_overlap(self, dial, run_time, *animations):
        """겹친 순간: 두 바늘 안 야광이 초록으로 켜졌다 돌아온다 (11-23 사용자)."""
        dial.target.update(minute=GREEN, hour=GREEN)       # 연초록은 크림 야광과 구분이 약해 진초록
        self.play(*[dial.mix[k].animate(rate_func=m.there_and_back_with_pause).set_value(1) for k in ("minute", "hour")],
                  *animations, run_time=run_time)

    def construct(self):
        self.set_camera_orientation(phi=0, theta=-90 * m.DEGREES, focal_distance=200)
        self.add(*watch_lights())
        self.elapsed = m.ValueTracker(0)
        dial = ClockDial(self.elapsed)
        at_noon = math_tex(r"12{:}00")
        at_one = math_tex(r"1{:}00")
        opening_dial, opening_time = stack_positions(dial.face.height, at_noon.height)
        dial.face.move_to(opening_dial)
        dial.refresh()
        at_noon.move_to(opening_time)
        at_one.move_to(opening_time)
        separation = dial.gap(1)

        rate = math_tex("1", "-", r"\frac{1}{12}", "=", r"\frac{11}{12}")
        rate[0].set_color(BLUE)
        rate[2].set_color(ORANGE)
        rate_terms = (rate[0], m.VGroup(*rate[1:3]), rate[3])
        rate_result = rate[4]
        rate_radius = 2.80
        rate_dial, rate_row = stack_positions(2 * rate_radius, rate.height)
        rate.move_to(rate_row)

        period = math_tex("1", r"\div", r"\frac{11}{12}", "=", r"\frac{12}{11}", ">", "1")
        period_dial, period_row = stack_positions(2 * rate_radius, period.height)
        period.move_to(period_row)
        dividend = m.VGroup(*period[:2])
        divisor_slot = period[2]
        equals = period[3]
        duration = period[4]
        comparison = m.VGroup(*period[5:])
        initial_period = m.VGroup(dividend, divisor_slot, equals, duration)
        equation_offset = period_row - initial_period.get_center()
        initial_period.shift(equation_offset)

        dots = meeting_row()
        mark_meeting(dots[0])
        clock_time = last_hour_display(self.elapsed)
        count_dial, count_dots = stack_positions(2 * DIAL_RADIUS, dots.height)
        slow_dial, slow_time, slow_dots = stack_positions(2 * DIAL_RADIUS, clock_time.height, dots.height)
        clock_time.move_to(slow_time)
        count_day = math_tex("11", "+", "11", "=", "22")
        closing_dial, closing_formula = stack_positions(2 * DIAL_RADIUS, count_day.height)
        count_day.move_to(closing_formula)
        dot_row_distance = dots.height + 0.23
        recap_dial, recap_dots = stack_positions(2 * DIAL_RADIUS, dots.height + dot_row_distance)

        # 훅 ① (11-23 사용자 채택): 「몇 번 겹칠까요? 24번이라고 하셨다면 틀렸습니다」 → 12:00이 24로, 틀렸다에서 줄을 긋는다
        guess = math_tex("24").move_to(opening_time)
        strike = m.Line(guess.get_corner(m.DL) + np.array([-0.18, -0.06, 0]), guess.get_corner(m.UR) + np.array([0.18, 0.06, 0]),
                        color=TRUE_RED, stroke_width=10).set_z_index(9)
        self.add(*dial.parts, at_noon)
        self.until(self.cue(1, "스물네 번") - 0.24)
        self.play(m.FadeOut(at_noon), m.FadeIn(guess), run_time=0.24)
        self.until(self.cue(1, "틀렸습니다") - 0.05)
        self.play(m.Create(strike), guess.animate.set_color(TRUE_RED), run_time=0.3)   # 실제 오류라 빨강 (스펙: 빨강=실제 오류)
        self.until(self.cue(2) - 0.24)
        self.play(m.FadeOut(m.VGroup(guess, strike)), m.FadeIn(at_noon), run_time=0.24)
        self.until(self.cue(2, "겹친") - 0.16)
        self.pulse_overlap(dial, 0.26)
        self.play(m.FadeOut(at_noon), run_time=0.16)
        self.sweep_until(1, self.cue(2, "한 시에는") - 0.34)
        self.play(m.FadeIn(at_one), run_time=0.34)
        self.until(self.cue(2, "아직"))
        self.play(m.Create(separation), run_time=0.42)

        self.until(self.cue(3) - 0.20)
        self.play(m.FadeOut(at_one), run_time=0.20)
        separation.add_updater(lambda arc: arc.become(dial.gap(self.elapsed.get_value())))
        self.sweep_until(FIRST_MEETING, self.cue(3, "한 시 오 분을"))
        self.remove(separation)
        self.pulse_overlap(dial, 0.36)
        self.until(self.cue(4) - 0.18)
        self.sweep_until(1.16, self.cue(4, "한 바퀴") - 0.34)
        self.play(dial.face.animate.scale(rate_radius / dial.radius).move_to(rate_dial), run_time=0.16)
        dial.target.update(minute=BLUE, hour=ORANGE)            # 식의 1(분침)·1/12(시침)과 같은 색으로 바늘 야광을 칠한다
        self.play(m.Write(rate_terms[0]), dial.mix["minute"].animate.set_value(1), run_time=0.18)
        self.until(self.cue(4, "십이 분의 일") - 0.34)
        self.play(m.Write(rate_terms[1]), dial.mix["hour"].animate.set_value(1), run_time=0.34)
        self.until(self.cue(4, "십이 분의 십일") - 0.38)
        self.play(m.Write(rate_terms[2]), m.Write(rate_result), run_time=0.38)

        self.until(self.cue(5))
        self.play(m.FadeOut(*rate_terms), dial.mix["minute"].animate.set_value(0), dial.mix["hour"].animate.set_value(0),
                  dial.face.animate.move_to(period_dial), run_time=0.20)
        self.play(rate_result.animate.move_to(divisor_slot), m.Write(dividend), run_time=0.50)
        self.play(m.Write(equals), m.Write(duration), run_time=0.30)
        self.until(self.cue(5, "한 시간이 아니라") - 0.30)
        self.play(
            dividend.animate.shift(-equation_offset).fade(DIM),
            rate_result.animate.shift(-equation_offset).fade(DIM),
            equals.animate.shift(-equation_offset).fade(DIM),
            duration.animate.shift(-equation_offset),
            m.FadeIn(comparison), run_time=0.30,
        )

        self.until(self.cue(6))
        self.play(m.FadeOut(dividend, rate_result, equals, duration, comparison), run_time=0.16)
        dots.move_to(count_dots)
        self.play(
            dial.face.animate.scale(DIAL_RADIUS / dial.radius).move_to(count_dial),
            m.FadeIn(dots), run_time=0.26,
        )

        fast_end = self.cue(7) - 0.18
        sweep_start = self.time
        # From the tenth meeting to 11:00, the minute hand travels only 1/11 of a turn.
        slot = (fast_end - sweep_start - APPROACH_TO_ELEVEN) / (MEETINGS_IN_TWELVE_HOURS - 2)
        for count in range(2, MEETINGS_IN_TWELVE_HOURS):
            slot_end = sweep_start + (count - 1) * slot
            self.sweep_until(float(PERIOD * count), slot_end - FAST_PULSE)
            mark_meeting(dots[count - 1])
            self.pulse_overlap(dial, FAST_PULSE)

        self.sweep_until(11, fast_end)
        self.play(
            dial.face.animate.move_to(slow_dial),
            dots.animate.move_to(slow_dots).fade(DIM),
            m.FadeIn(clock_time), run_time=0.24,
        )
        last_hour_arc = dial.last_hour_arc()
        self.add(last_hour_arc)
        self.until(self.cue(7, "열한 시와") + 0.28)
        self.sweep_until(12, self.cue(7, "정각에야"))
        self.pulse_overlap(dial, 0.36, dots.animate.set_stroke(GREEN, opacity=1).set_fill(GREEN, opacity=1))

        self.until(self.cue(8))
        self.play(
            m.FadeOut(last_hour_arc, clock_time),
            dial.face.animate.move_to(recap_dial),
            dots.animate.move_to(recap_dots), run_time=0.20,
        )
        row_offset = dot_row_distance / 2 * m.UP
        second_half = dots.copy().move_to(recap_dots - row_offset)
        self.until(self.cue(8, "스물네 시간") - 0.24)
        self.play(dots.animate.shift(row_offset), m.FadeIn(second_half), run_time=0.24)
        self.until(self.cue(8, "스물두 번만") - 0.44)
        self.play(m.FadeOut(dots, second_half), dial.face.animate.move_to(closing_dial), run_time=0.18)
        self.play(m.FadeIn(count_day), run_time=0.26)
        self.play(m.VGroup(*count_day[:-1]).animate.fade(DIM), count_day[-1].animate.set_color(GREEN), run_time=0.20)
        # Match Shorts' rounded-up soundtrack length and GX's inclusive closing frame.
        fps = Fraction(m.config.frame_rate)
        closing_time = Fraction(ceil(self.total * fps) - 1) / fps
        remainder = closing_time - self.clock
        if remainder < 0:
            raise ValueError("The final clock cue ran past the last soundtrack frame.")
        if remainder:
            self.pause(remainder)
