"""Roll a circle around a circle and compare their rim lengths."""

from math import cos, pi, sin, tau
from pathlib import Path

import manimgx as m
import numpy as np
from shortskit.gx_voice import MeasuredVoice


BLUE = "#245CB0"
ORANGE = "#E87524"
GREEN = "#287563"
INK = "#000000"
GUIDE = "#AAAAAA"
PIVOT = np.array([0.0, 0.56, 0.0])
BIG_R, SMALL_R = 1.92, 0.64
STEP = 1.55
PORTRAIT = "doug-jungreis-pencil.png"


def unit(angle):
    return np.array([cos(angle), sin(angle), 0.0])


def math(*parts, at, color=INK, size=72):
    return m.MathTex(*parts, font_size=size, color=color).move_to(at).set_z_index(5)


def outline_points(length, bottom, opened):
    """Straighten a circular arc while preserving its length and midpoint."""
    fraction = np.linspace(-.5, .5, 81)
    angle = tau * (1 - opened)
    x = length * fraction * np.sinc(angle * fraction / pi)
    # (1 − cos(angle * fraction)) / angle, with its continuous limit at zero.
    y = .5 * length * angle * fraction**2 * np.sinc(angle * fraction / tau)**2
    return bottom + np.column_stack((x, y, np.zeros_like(x)))


def rim_outline(radius, origin, color):
    return m.VMobject(color=color, stroke_width=7.5).set_points_as_corners(
        outline_points(tau * radius, origin - radius * m.UP, 0)
    ).set_z_index(6)


class Short(m.Scene):
    def construct(self):
        voice = MeasuredVoice.selected()
        progress = m.ValueTracker(0)
        distance = BIG_R + SMALL_R
        spin_ratio = distance / SMALL_R
        mark_offset = .48 * SMALL_R
        home = PIVOT + distance * m.RIGHT
        fixed = m.Circle(BIG_R, color=ORANGE, stroke_width=5.3, fill_color=ORANGE,
                         fill_opacity=.10).move_to(PIVOT)
        coin = m.Circle(SMALL_R, color=BLUE, stroke_width=5.0, fill_color=BLUE,
                        fill_opacity=.12).move_to(home).set_z_index(2)
        dot = m.Dot(home + mark_offset * m.UP, radius=.105, color=BLUE).set_z_index(4)
        path_guide = m.VGroup(*(
            m.Dot(PIVOT + distance * unit(tau * i / 48), radius=.024, color=GUIDE)
            for i in range(48)
        )).set_z_index(-2)

        def move_coin(mob):
            orbit = tau * progress.get_value()
            mob.move_to(PIVOT + distance * unit(orbit))
            dot.move_to(mob.get_center() + mark_offset * unit(pi / 2 + spin_ratio * orbit))

        coin.add_updater(move_coin)

        def now():
            return float(self.clock)

        def until(t):
            remaining = t - now()
            if remaining > 1e-5:
                self.pause(remaining)
            elif remaining < -1 / m.config.frame_rate:
                raise ValueError(f"Coin cue {t:.3f}s was passed at {now():.3f}s.")

        def release(*items, time=.18):
            self.play(*(m.FadeOut(x) for x in items), run_time=time)

        def radius_span(start, end, label, color):
            line = m.Line(start, end, color=color, stroke_width=5).set_z_index(3)
            name = math(label, at=(start + end) / 2 + .32 * m.UP, color=color, size=54)
            return line, name

        edge = PIVOT + BIG_R * m.RIGHT
        large_radius = radius_span(PIVOT, edge, "3r", ORANGE)
        small_radius = radius_span(home, home + SMALL_R * m.RIGHT, "r", BLUE)
        self.add(fixed, coin, *large_radius, *small_radius)
        opening = voice.cue(1, "큰 원 바깥을")
        until(opening - .20)
        release(*large_radius, *small_radius, time=.20)
        self.play(progress.animate.set_value(1), run_time=voice.cue(1, "몇 번 돌까요?") - now(),
                  rate_func=m.linear)
        progress.set_value(0)

        # Measure both rims at the same scale. The first 3 blue pieces are centered.
        until(voice.cue(2, "큰 원의 둘레가"))
        # Leave one frame for quantization before the next measured phrase.
        measure_gap = voice.cue(2, "세 배니까") - now() - 1 / m.config.frame_rate
        shrink_time, straighten_time = .52 * measure_gap, .48 * measure_gap
        orange = rim_outline(BIG_R, PIVOT, ORANGE)
        blue = rim_outline(SMALL_R, home, BLUE)
        self.add(orange, blue)
        scale = STEP / (tau * SMALL_R)
        orange_mid = np.array([0.0, .56, 0.0])
        blue_mid = np.array([-STEP, -.18, 0.0])
        self.play(
            m.FadeOut(fixed), m.FadeOut(coin),
            orange.animate.scale(scale).move_to(orange_mid + BIG_R * scale * m.UP),
            blue.animate.scale(scale).move_to(blue_mid + SMALL_R * scale * m.UP),
            run_time=shrink_time,
        )
        flatten = m.ValueTracker(0)

        def measure(path, length, bottom):
            path.add_updater(
                lambda obj: obj.set_points_as_corners(outline_points(length, bottom, flatten.get_value()))
            )

        measure(orange, 3 * STEP, orange_mid)
        measure(blue, STEP, blue_mid)
        self.play(flatten.animate.set_value(1), run_time=straighten_time)
        orange.clear_updaters()
        blue.clear_updaters()
        orange_label = math(r"2\pi(3r)", at=orange_mid + .55 * m.UP, color=ORANGE, size=58)
        blue_label = math(r"2\pi r", at=blue_mid + .50 * m.DOWN, color=BLUE, size=55)
        def ruler_tick(x, y):
            return m.Line([x, y - .10, 0], [x, y + .10, 0],
                          color=BLUE, stroke_width=3.8).set_z_index(7)

        until(voice.cue(2, "세 배니까"))
        copies = [blue.copy(), blue.copy()]
        self.add(*copies)
        self.play(*(piece.animate.shift((i + 1) * STEP * m.RIGHT) for i, piece in enumerate(copies)),
                  m.Write(orange_label), m.Write(blue_label), run_time=.43)
        blue_pieces = [blue, *copies]
        ticks = [ruler_tick((i - 1.5) * STEP, blue_mid[1]) for i in range(4)]
        self.play(*(m.Create(tick) for tick in ticks), run_time=.12)
        predicted = math("3", at=[0, -1.71, 0], size=76)
        until(voice.cue(2, "세 바퀴라고"))
        self.play(m.Write(predicted), run_time=.26)

        # Eight equal arc intervals on the small rim require 24 on the fixed rim.
        small_tick_count = 8
        fixed_tick_count = round(BIG_R / SMALL_R) * small_tick_count
        fixed_ticks_per_turn = fixed_tick_count // 4
        fixed_length, moving_length = .105, .092

        def rim_tick(origin, radius, angle, length, color):
            ray = unit(angle)
            return m.Line(origin + (radius - length) * ray, origin + (radius - .012) * ray,
                          color=color, stroke_width=3.5).set_z_index(7)

        fixed_marks = m.VGroup(*[
            rim_tick(PIVOT, BIG_R, tau * i / fixed_tick_count, fixed_length, ORANGE)
            for i in range(fixed_tick_count)
        ])
        # At fixed tick j, the contact is with small tick j modulo eight.
        small_phases = [pi - tau * i / small_tick_count for i in range(small_tick_count)]
        moving_marks = m.VGroup(*[
            rim_tick(home, SMALL_R, phase, moving_length, BLUE) for phase in small_phases
        ])

        def move_marks(marks):
            orbit = tau * progress.get_value()
            origin = PIVOT + distance * unit(orbit)
            for mark, phase in zip(marks, small_phases):
                ray = unit(phase + spin_ratio * orbit)
                mark.put_start_and_end_on(origin + (SMALL_R - moving_length) * ray,
                                          origin + (SMALL_R - .012) * ray)

        moving_marks.add_updater(move_marks)
        until(voice.cue(3) - .50)
        release(orange, *blue_pieces, *ticks, orange_label, blue_label, predicted)
        self.play(m.FadeIn(fixed), m.FadeIn(coin), m.FadeIn(path_guide), m.FadeIn(dot),
                  m.FadeIn(fixed_marks), m.FadeIn(moving_marks), run_time=.30)
        until(voice.cue(3))
        start = now()
        finish = voice.cue(4, "돕니다.") + .45
        quarter = (finish - start) / 4
        if quarter < .55:
            raise ValueError("Four marked rotations need at least 0.55 s each.")
        pulse_time = min(.34, .32 * quarter)
        count = None
        for n in range(1, 5):
            self.play(progress.animate.set_value(n / 4),
                      run_time=quarter - pulse_time - 1.5 / m.config.frame_rate,
                      rate_func=m.smooth)
            if count is not None:
                self.remove(count)
            count = math(str(n), at=[0, -3.49, 0], color=GREEN if n == 4 else INK, size=78)
            glow = m.Circle(.174, color=BLUE, stroke_width=4).move_to(dot.get_center()).set_z_index(5)
            self.add(count, glow)
            meeting = n * fixed_ticks_per_turn
            stationary_tick = fixed_marks[meeting % fixed_tick_count]
            ray = unit(tau * n / 4)
            rim_end = PIVOT + (BIG_R - .012) * ray

            def mark_arrival(tick, alpha):
                length = fixed_length + (.278 - fixed_length) * alpha
                tick.put_start_and_end_on(PIVOT + (BIG_R - length) * ray, rim_end)
                tick.set_stroke(width=3.5 + 2.7 * alpha + 4 * sin(pi * alpha))

            self.play(dot.animate(rate_func=m.there_and_back).scale(1.38),
                      count.animate(rate_func=m.there_and_back).scale(1.18),
                      glow.animate(rate_func=m.there_and_back).scale(1.46),
                      m.UpdateFromAlphaFunc(stationary_tick, mark_arrival),
                      run_time=pulse_time)
            self.remove(glow)
            until(start + n * quarter)

        until(voice.cue(5))
        release(count, path_guide, dot, fixed_marks, moving_marks)
        until(voice.cue(5, "작은 원의 중심은"))
        center_dot = m.Dot(home, radius=.086, color=BLUE).set_z_index(5)
        track = m.Circle(distance, color=BLUE, stroke_width=3.5).move_to(PIVOT).set_z_index(-1)
        self.play(m.FadeIn(center_dot), m.Create(track), run_time=.90)
        until(voice.cue(5, "자기 반지름만큼"))
        extra_radius = radius_span(edge, home, "r", BLUE)
        self.play(m.Create(large_radius[0]), m.Create(extra_radius[0]),
                  m.Write(large_radius[1]), m.Write(extra_radius[1]), run_time=.42)

        # Bring back the three measured pieces, then make room for one more.
        orange.shift((-2.38 - orange_mid[1]) * m.UP)
        for item in [*blue_pieces, *ticks]:
            item.shift((-2.96 - blue_mid[1]) * m.UP)
        until(voice.cue(5, "그래서 중심이 그리는 원의 둘레는"))
        self.play(m.FadeIn(orange), *(m.FadeIn(item) for item in [*blue_pieces, *ticks]), run_time=.40)
        until(max(now(), voice.cue(5, "일만큼") - .36))
        self.play(*(item.animate.shift(.5 * STEP * m.LEFT) for item in [orange, *blue_pieces, *ticks]),
                  run_time=.36)
        fourth = blue_pieces[-1].copy().shift(STEP * m.RIGHT)
        end_tick = ruler_tick(2 * STEP, -2.96)
        self.play(m.Create(fourth), run_time=.41)
        self.add(end_tick)
        equation = math("3", "+", "1", "=", "4", at=[0, -3.53, 0], size=67)
        equation[2].set_color(BLUE)
        equation[-1].set_color(GREEN)
        self.play(m.Write(equation), run_time=.43)

        until(voice.cue(6, "한 명인"))
        release(fixed, coin, center_dot, track, *large_radius, *extra_radius, orange, *blue_pieces,
                *ticks, fourth, end_tick, equation, time=.29)
        portrait = m.ImageMobject(Path(__file__).with_name(PORTRAIT))
        portrait.scale_to_fit_height(6.80)
        if portrait.width > 7.30:
            portrait.scale_to_fit_width(7.30)
        portrait.move_to([0, .33, 0])
        self.play(m.FadeIn(portrait), run_time=.48)
        name = m.Text("Doug Jungreis", font="Snell Roundhand", color="#282522", font_size=59)
        name.move_to([0, -3.18, 0])
        until(max(now(), voice.cue(6, "더그 정라이스는")))
        self.play(m.Write(name, lag_ratio=.10), run_time=1.05)
        until(voice.total)
