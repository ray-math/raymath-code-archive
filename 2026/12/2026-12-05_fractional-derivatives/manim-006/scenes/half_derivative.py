import manimgx as m

from tooling.gx_longform import MeasuredScene


INK = "#171C22"
ORDER = "#A14C18"
BODY_CENTER = (0, 0.40, 0)
ROW_GAP = 0.45
COMPARISON_SCALE = 0.90

HALF_INTEGRAL = r"I^{\frac{1}{2}} x"
HALF_DERIVATIVE = r"D^{\frac{1}{2}} x"
INTEGRAL_VALUE = r"\frac{4}{3\sqrt{\pi}} x^{\frac{3}{2}}"
HALF_KERNEL = r"(x-t)^{-\frac{1}{2}}"
INTEGRAL = r"\int_0^x"
DT = r"\,dt"


def equation(*parts, font_size=60, color=INK):
    return m.MathTex(*parts, font_size=font_size, color=color)


def aligned_rows(*rows):
    block = m.VGroup(*rows).arrange(m.DOWN, buff=ROW_GAP)
    for row in rows:
        equals = row.get_part_by_tex("=", substring=False)
        row.shift(equals.get_x() * m.LEFT)
    return block.move_to(BODY_CENTER)


class HalfDerivative(MeasuredScene):
    def construct(self):
        cauchy = equation(
            r"I^n f(x)", "=", r"\frac{1}{(n-1)!}", INTEGRAL, r"(x-t)^{n-1}", "f(t)", DT
        ).move_to(BODY_CENTER)
        with_gamma = equation(
            r"I^n f(x)", "=", r"\frac{1}{\Gamma(n)}", INTEGRAL, r"(x-t)^{n-1}", "f(t)", DT
        ).move_to(BODY_CENTER)
        real_order = equation(
            r"I^a f(x)", "=", r"\frac{1}{\Gamma(a)}", INTEGRAL, r"(x-t)^{a-1}", "f(t)", DT
        ).move_to(BODY_CENTER)
        linear_input = equation(
            r"I^a x", "=", r"\frac{1}{\Gamma(a)}", INTEGRAL, r"(x-t)^{a-1}", "t", DT
        ).move_to(BODY_CENTER)

        gamma_integer = equation(r"\Gamma(n)=(n-1)!", font_size=42).move_to((0, 2.15, 0))
        domain = equation(r"a>0,\quad x>0", font_size=42).move_to(gamma_integer)
        function = equation("f(x)=x", font_size=48).move_to((-1.55, -0.98, 0))
        order = equation(r"a=\frac{1}{2}", font_size=48, color=ORDER).move_to((1.55, -0.98, 0))
        method = equation(
            HALF_INTEGRAL, r"\overset{\frac{d}{dx}}{\longrightarrow}", HALF_DERIVATIVE,
            font_size=44,
        ).move_to((0, -2.05, 0))

        integral_gamma = equation(
            HALF_INTEGRAL, "=", r"\frac{1}{\Gamma\left(\frac{1}{2}\right)}",
            INTEGRAL, HALF_KERNEL, "t", DT,
        ).move_to(BODY_CENTER)
        denominator, kernel = integral_gamma[2], integral_gamma[4]
        denominator.set_color(ORDER)
        kernel.set_color(ORDER)
        gamma_half = equation(
            r"\Gamma\left(\frac{1}{2}\right)=\sqrt{\pi}", font_size=42
        ).move_to((0, 2.78, 0))
        integral_evaluated = equation(
            "=", r"\frac{1}{\sqrt{\pi}}", INTEGRAL, HALF_KERNEL, "t", DT
        )
        integral_result = equation("=", INTEGRAL_VALUE)
        integral_two = aligned_rows(integral_gamma.copy(), integral_evaluated)
        integral_all = aligned_rows(integral_gamma.copy(), integral_evaluated.copy(), integral_result)

        derivative_definition = equation(
            HALF_DERIVATIVE, "=", r"\frac{d}{dx} \left(I^{\frac{1}{2}} x\right)"
        )
        derivative_substitution = equation(
            "=", r"\frac{d}{dx}", r"\left(", INTEGRAL_VALUE, r"\right)"
        )
        derivative_result = equation("=", r"\frac{2}{\sqrt{\pi}} x^{\frac{1}{2}}")
        derivatives = (derivative_definition, derivative_substitution, derivative_result)
        derivative_center = aligned_rows(*derivatives)
        centered_rows = derivative_center.copy()
        comparison = m.VGroup(integral_all.copy(), derivative_center).arrange(
            m.RIGHT, buff=0.48
        ).scale(COMPARISON_SCALE).move_to(BODY_CENTER)
        integral_left = comparison[0]
        integral_rows = (integral_gamma, integral_evaluated, integral_result)

        with self.beat("S06.B062"):
            # The preceding Gamma identity is the premise for the denominator replacement.
            self.add(gamma_integer, cauchy)
            self.at_cue("cauchy")
            self.at_cue("gamma-denominator", lambda: (m.ReplacementTransform(cauchy, with_gamma),))
            self.at_cue(
                "real-order",
                lambda: (m.ReplacementTransform(with_gamma, real_order), m.FadeOut(gamma_integer)),
            )
            self.at_cue("domain", lambda: (m.Write(domain),))

        with self.beat("S06.B063"):
            self.at_cue("question")

        with self.beat("S06.B064"):
            self.at_cue("function", lambda: (m.Write(function),), run_time=0.45)
            self.at_cue("example-order", lambda: (m.Write(order),), run_time=0.45)

        with self.beat("S06.B065"):
            self.at_cue("first-integrate", lambda: (m.Write(method[0]),), run_time=0.45)
            self.at_cue("then-differentiate", lambda: (m.Write(method[1]),))
            self.at_cue("half-derivative", lambda: (m.Write(method[2]),), run_time=0.45)

        with self.beat("S06.B066"):
            self.at_cue(
                "substitute-function", lambda: (m.ReplacementTransform(real_order, linear_input),)
            )
            self.at_cue(
                "substitute-order",
                lambda: (
                    m.ReplacementTransform(linear_input, integral_gamma),
                    m.FadeOut(function), m.FadeOut(domain), m.FadeOut(*method),
                ),
            )

        with self.beat("S06.B067"):
            self.at_cue(
                "gamma-value",
                lambda: (
                    m.Write(gamma_half), m.FadeOut(order),
                    denominator.animate.set_color(INK), kernel.animate.set_color(INK),
                ),
            )
            self.at_cue(
                "evaluated-denominator",
                lambda: (integral_gamma.animate.move_to(integral_two[0]), m.Write(integral_evaluated)),
            )
            self.at_cue(
                "integral-result",
                lambda: (
                    integral_gamma.animate.move_to(integral_all[0]),
                    integral_evaluated.animate.move_to(integral_all[1]),
                    m.Write(integral_result), m.FadeOut(gamma_half),
                ),
            )

        with self.beat("S06.B068"):
            self.at_cue(
                "differentiate-integral",
                lambda: (
                    *(
                        row.animate.scale(COMPARISON_SCALE).move_to(target)
                        for row, target in zip(integral_rows, integral_left)
                    ),
                    m.Succession(m.Wait(0.3), m.Write(derivative_definition, run_time=0.2)),
                ),
            )

            # Starting at the visible last integral row, the copy arcs below the other
            # rows. The surrounding derivative symbols appear as it reaches the slot.
            slot = derivative_substitution[3]
            carried = integral_result[1].copy()
            bracket_row = m.VGroup(*derivative_substitution[:3], derivative_substitution[4])
            self.at_cue(
                "copy-integral-result",
                lambda: (
                    m.Transform(carried, carried.copy().move_to(slot), path_arc=0.42),
                    m.Succession(m.Wait(0.34), m.Write(bracket_row, run_time=0.16)),
                ),
            )
            self.remove(carried, bracket_row)
            derivative_substitution.remove(slot).insert(3, carried)
            self.add(derivative_substitution)

            self.at_cue("derivative-result", lambda: (m.Write(derivative_result),))
            self.at_cue(
                "center-derivation",
                lambda: (
                    m.FadeOut(*integral_rows),
                    *(
                        row.animate.scale(1 / COMPARISON_SCALE).move_to(target)
                        for row, target in zip(derivatives, centered_rows)
                    ),
                ),
            )

        with self.beat("S06.B069"):
            self.at_cue("read-result")
