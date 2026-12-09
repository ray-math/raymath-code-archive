"""The same curve gives two local cues before the order axis opens."""
import manimgx as m

from tooling.gx_longform import MeasuredScene


INK = "#171C22"
BLUE = "#225EB1"
FRACTION = "#A14C18"


def tex(value, size=38, color=INK):
    return m.MathTex(value, font_size=size, color=color)


def parabola(x):
    return 0.4 * x**2


class DerivativeOrders(MeasuredScene):
    def construct(self):
        axes = m.Axes(
            x_range=[-2.7, 2.7, 1],
            y_range=[-0.5, 3.25, 1],
            x_length=6.1,
            y_length=6.1 * 3.75 / 5.4,
            axis_config={"include_ticks": False, "color": INK, "stroke_width": 2.3},
        ).move_to(2.55 * m.LEFT + 0.37 * m.UP)
        graph = axes.plot(parabola, x_range=[-2.52, 2.52, 0.06], color=BLUE, stroke_width=4.3)
        axis_names = m.VGroup(
            tex("x", size=28).next_to(axes.x_axis, m.RIGHT, buff=0.15),
            tex("y", size=28).next_to(axes.y_axis, m.UP, buff=0.15),
        )
        formula_slot = 3.35 * m.RIGHT + 0.4 * m.UP
        function = tex("y=f(x)", size=49).move_to(formula_slot + 0.91 * m.UP)

        x0 = 1.25
        y0 = parabola(x0)
        slope = 0.8 * x0
        tangent = m.Line(
            axes.c2p(x0 - 1.05, y0 - 1.05 * slope),
            axes.c2p(x0 + 1.05, y0 + 1.05 * slope),
            color=INK,
            stroke_width=2.7,
        )
        contact = m.Dot(axes.c2p(x0, y0), radius=0.066, color=BLUE)
        guide = m.DashedLine(
            axes.c2p(x0, 0), axes.c2p(x0, y0),
            dash_length=0.085, color=INK, stroke_width=1.5,
        )
        contact_label = tex("x_0", size=27).next_to(axes.c2p(x0, 0), m.DOWN, buff=0.18)
        slope_label = tex(r"f'(x_0)", size=49).move_to(formula_slot + 0.3 * m.DOWN)

        left, right = -1.75, 1.75
        chord_start, chord_end = axes.c2p(left, parabola(left)), axes.c2p(right, parabola(right))
        chord = m.Line(chord_start, chord_end, color=INK, stroke_width=2.5)
        chord_points = m.VGroup(
            m.Dot(chord_start, radius=0.062, color=BLUE),
            m.Dot(chord_end, radius=0.062, color=BLUE),
        )
        curve_samples = [left + (right - left) * i / 48 for i in range(49)]
        cup = m.Polygon(
            *(axes.c2p(x, parabola(x)) for x in curve_samples),
            color=BLUE,
            fill_opacity=0.18,
            stroke_width=0,
        ).set_z_index(-1)
        concavity = tex(r"f''(x)>0", size=49).move_to(slope_label)

        with self.beat("S01.B002"):
            self.at_cue(
                "curve",
                lambda: (m.Create(axes), m.Create(graph), m.Write(axis_names), m.Write(function)),
                run_time=0.75,
            )
            self.at_cue(
                "slope",
                lambda: (m.Create(tangent), m.Create(guide), m.FadeIn(contact),
                         m.Write(contact_label), m.Write(slope_label)),
            )
            self.at_cue(
                "clear_tangent",
                lambda: tuple(m.FadeOut(obj) for obj in (
                    tangent, guide, contact, contact_label, slope_label,
                )),
                run_time=0.32,
            )
            self.at_cue(
                "concavity",
                lambda: (m.Create(chord), m.FadeIn(chord_points), m.FadeIn(cup), m.Write(concavity)),
            )

        order = m.NumberLine(
            x_range=[-2.35, 2.35, 1],
            length=10.7,
            include_ticks=False,
            include_tip=True,
            color=INK,
            stroke_width=2.8,
        ).move_to(0.50 * m.DOWN)
        alpha = tex(r"\alpha", size=36).next_to(order, m.RIGHT, buff=0.19)

        def tick(position, label, color=INK):
            point = order.n2p(position)
            mark = m.Line(point + 0.09 * m.DOWN, point + 0.09 * m.UP, color=color, stroke_width=2.8)
            number = tex(label, size=37, color=color).next_to(mark, m.DOWN, buff=0.17)
            return m.VGroup(mark, number)

        def at_order(position, formula):
            return tex(formula, size=44).move_to(order.n2p(position) + 0.71 * m.UP)

        def step(start, end, operator):
            start_point = order.n2p(start) + 1.43 * m.UP
            end_point = order.n2p(end) + 1.43 * m.UP
            arrow = m.Arrow(
                start_point, end_point, color=INK, stroke_width=2.5, buff=0.20, tip_length=0.15,
            )
            label = tex(operator, size=34).next_to(arrow, m.UP, buff=0.18)
            return m.VGroup(arrow, label)

        zero, one, two = (tick(n, str(n)) for n in (0, 1, 2))
        f, df, ddf = (at_order(n, label) for n, label in enumerate(("f", "Df", "D^2f")))
        derivative_steps = m.VGroup(step(0, 1, r"\frac{d}{dx}"), step(1, 2, r"\frac{d}{dx}"))

        with self.beat("S01.B003"):
            self.at_cue(
                "clear_curve",
                lambda: tuple(m.FadeOut(obj) for obj in (
                    axes, graph, axis_names, function, concavity, chord, chord_points, cup,
                )),
                run_time=0.40,
            )
            self.at_cue(
                "positive_orders",
                lambda: (m.Create(order), m.Write(alpha), m.FadeIn(zero), m.FadeIn(one), m.FadeIn(two),
                         m.Write(f), m.Write(df), m.Write(ddf)),
                run_time=0.65,
            )
            self.at_cue(
                "repeat",
                lambda: (m.LaggedStart(*(m.FadeIn(arrow) for arrow in derivative_steps), lag_ratio=0.44),),
                run_time=0.85,
            )

        with self.beat("S01.B004"):
            self.at_cue("integer_read")

        definition = tex(r"If(x)=\int_0^x f(t)\,dt", size=43).move_to(0.9 * m.LEFT + 2.63 * m.UP)
        minus_one, minus_two = (tick(n, str(n)) for n in (-1, -2))
        integral, double_integral = (
            at_order(n, label) for n, label in ((-1, "If"), (-2, "I^2f"))
        )
        integral_step, second_integral_step = step(0, -1, "I"), step(-1, -2, "I")

        with self.beat("S01.B005"):
            self.at_cue("fixed_lower_bound", lambda: (m.Write(definition),))
            self.at_cue(
                "opposite",
                lambda: (m.FadeIn(minus_one), m.Write(integral), m.FadeIn(integral_step)),
            )
            self.at_cue(
                "signed_orders",
                lambda: (m.FadeIn(minus_two), m.Write(double_integral), m.FadeIn(second_integral_step)),
            )

        half_tick = tick(0.5, r"\frac{1}{2}", FRACTION)
        half_question = tex(r"D^{\frac{1}{2}}f\,=?", size=52, color=FRACTION).move_to(
            order.n2p(0.5) + 2.08 * m.UP
        )
        half_guide = m.DashedLine(
            order.n2p(0.5) + 0.12 * m.UP,
            order.n2p(0.5) + 1.55 * m.UP,
            dash_length=0.10,
            stroke_width=1.9,
            color=FRACTION,
        )

        with self.beat("S01.B006"):
            self.at_cue(
                "clear_steps",
                lambda: tuple(m.FadeOut(obj) for obj in (
                    definition, *derivative_steps, integral_step, second_integral_step,
                )),
                run_time=0.40,
            )
            self.at_cue("half_order", lambda: (m.FadeIn(half_tick), m.Create(half_guide)))
            self.at_cue("question", lambda: (m.Write(half_question),))
