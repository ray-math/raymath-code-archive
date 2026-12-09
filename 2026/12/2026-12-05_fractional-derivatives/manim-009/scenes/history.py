import manimgx as m

from tooling.gx_longform import MeasuredScene


INK = "#171C22"
BLUE = "#225EB1"
VIOLET = "#6D497E"
ACCENT = "#A14C18"
MUTED = "#65717B"
CURRENT = 2
PAST_END = 1
CURRENT_SLOPE = 0.33
TANGENT_SPAN = 0.55
SIDE_X = 3.46


def tex(*parts, size=44):
    return m.MathTex(*parts, font_size=size, color=INK)


def first_history(t):
    elapsed = t - CURRENT
    return 0.55 + CURRENT_SLOPE * elapsed + 0.22 * elapsed**2


def second_history(t):
    past_bump = 16 * t**2 * (PAST_END - t)**2 if 0 < t < PAST_END else 0
    return first_history(t) + past_bump


class History(MeasuredScene):
    def construct(self):
        inherited = tex(
            r"D^\alpha f(x)=\frac{d^{\lceil\alpha\rceil}}{dx^{\lceil\alpha\rceil}}"
            r"I^{\lceil\alpha\rceil-\alpha}f(x)", size=66,
        ).move_to([0, 0.55, 0])
        definition = tex(
            r"D^\alpha f(x)=\frac{d}{dx}I^{1-\alpha}f(x)", size=53,
        ).move_to([0, 0.55, 0])
        domain = tex(r"0<\alpha<1", size=36).set_color(ACCENT).move_to([0, 1.66, 0])
        integral = tex(
            r"I^{1-\alpha}f(x)=\int_0^x\frac{(x-t)^{-\alpha}}{\Gamma(1-\alpha)}f(t)\,dt",
            size=42,
        )
        integral.scale_to_fit_width(min(integral.width, 5.45)).move_to([SIDE_X, 0.49, 0])

        axes = m.Axes(
            x_range=[-0.12, 2.75, 1], y_range=[0, 1.8, 0.5],
            x_length=6.15, y_length=3.15,
            axis_config={"color": INK, "stroke_width": 2.5, "include_ticks": False},
        ).move_to([-3.00, 0.58, 0])
        axis_name = tex("t", size=32).next_to(axes.x_axis.get_end(), m.RIGHT, buff=0.14)
        origin_label = tex("0", size=30).next_to(axes.c2p(0, 0), m.DOWN, buff=0.14)
        past_tick = m.Line(
            axes.c2p(PAST_END, 0) + m.UP * 0.065, axes.c2p(PAST_END, 0) + m.DOWN * 0.065,
            color=INK, stroke_width=2.5,
        )
        past_label = tex("1", size=30).next_to(past_tick, m.DOWN, buff=0.10)
        first_curve = axes.plot(first_history, x_range=[0, 2.60, 0.025], color=BLUE, stroke_width=4.2)
        second_curve = axes.plot(
            second_history, x_range=[0, PAST_END, 0.020], color=VIOLET, stroke_width=4.2,
        )
        first_name = tex("f_1", size=42).set_color(BLUE).move_to(axes.c2p(0.38, 0.30))
        second_name = tex("f_2", size=42).set_color(VIOLET).move_to(axes.c2p(0.54, 1.69))

        current_baseline = axes.c2p(CURRENT, 0)
        current_point = axes.c2p(CURRENT, first_history(CURRENT))
        guide = m.DashedLine(
            current_baseline, current_point, color=MUTED, stroke_width=2.4, dash_length=0.11,
        )
        point = m.Dot(current_point, radius=0.065, color=INK).set_z_index(3)
        current_label = tex("x=2", size=34).next_to(current_baseline, m.DOWN, buff=0.14)
        # The coincident branches have this same tangent at the current point.
        tangent = m.Line(
            axes.c2p(CURRENT - TANGENT_SPAN, first_history(CURRENT) - TANGENT_SPAN * CURRENT_SLOPE),
            axes.c2p(CURRENT + TANGENT_SPAN, first_history(CURRENT) + TANGENT_SPAN * CURRENT_SLOPE),
            color=INK, stroke_width=2.6,
        ).set_z_index(2)
        local = tex("f_1'(2)", "=", "f_2'(2)").move_to([SIDE_X, -0.61, 0])
        local[0].set_color(BLUE)
        local[2].set_color(VIOLET)
        result = tex(r"D^\alpha f_2(2)", "<", r"D^\alpha f_1(2)").move_to([SIDE_X, -1.65, 0])
        result[0].set_color(VIOLET)
        result[2].set_color(BLUE)

        interval_start = axes.c2p(0, 0) + m.DOWN * 0.87
        interval_end = current_baseline + m.DOWN * 0.87
        interval = m.Line(interval_start, interval_end, color=ACCENT, stroke_width=5)
        endpoints = tuple(
            m.Line(p + m.DOWN * 0.09, p + m.UP * 0.09, color=ACCENT, stroke_width=3)
            for p in (interval_start, interval_end)
        )
        samples = [PAST_END * index / 40 for index in range(41)]
        lower = [axes.c2p(t, first_history(t)) for t in samples]
        upper = [axes.c2p(t, second_history(t)) for t in reversed(samples[1:-1])]
        difference = m.Polygon(
            *lower, *upper, fill_color=VIOLET, fill_opacity=0.25, stroke_width=0,
        ).set_z_index(-1)

        self.add(inherited)
        with self.beat("S09.B092"):
            self.at_cue("inherit")
            self.at_cue(
                "real-order", lambda: [
                    m.Succession(
                        m.FadeOut(inherited, run_time=0.22),
                        m.AnimationGroup(m.Write(definition), m.Write(domain), run_time=0.55),
                    ),
                ], run_time=0.77,
            )

        with self.beat("S09.B093"):
            self.at_cue(
                "histories", lambda: [
                    definition.animate.move_to([SIDE_X, 1.60, 0]),
                    domain.animate.move_to([SIDE_X, 2.53, 0]),
                    m.Create(axes), m.Create(first_curve), m.Create(second_curve),
                    m.Write(axis_name), m.Write(origin_label), m.Create(past_tick),
                    m.Write(past_label), m.Write(first_name), m.Write(second_name),
                ], run_time=0.8,
            )
            self.at_cue(
                "current", lambda: [m.Create(guide), m.FadeIn(point), m.Write(current_label)],
                run_time=0.42,
            )
            self.at_cue("same-slope", lambda: [m.Create(tangent), m.Write(local)], run_time=0.33)
            self.at_cue("weighted-integral", lambda: [m.Write(integral)], run_time=0.70)
            self.at_cue(
                "full-interval", lambda: [
                    m.Create(interval, rate_func=m.linear),
                    m.Succession(m.Create(endpoints[0]), m.Create(endpoints[1])),
                ], run_time=0.64,
            )
            self.at_cue("read-interval")

        with self.beat("S09.B094"):
            self.at_cue("comparison")
            self.at_cue("past-difference", lambda: [m.FadeIn(difference)], run_time=0.55)
            self.at_cue("different-results", lambda: [m.Write(result)], run_time=0.36)
            self.at_cue("read-results")
