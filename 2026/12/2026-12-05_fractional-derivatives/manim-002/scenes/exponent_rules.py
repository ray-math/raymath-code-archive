"""The three exponent laws and the extension of the exponent domain."""

from fractions import Fraction

import manimgx as m

from tooling.gx_longform import MeasuredScene


INK = "#171C22"
FRACTIONAL = "#A14C18"
DIM_OPACITY = 0.39


def equation(parts, equal_height):
    row = m.MathTex(*parts, color=INK, font_size=70)
    equals = row.get_part_by_tex("=", substring=False)
    row.shift((0.30 - equals.get_x(), equal_height - equals.get_y(), 0))
    return row


def exponent_focus(rows):
    parts = tuple(part for row in rows for part in row if len(part))
    originals = {part: part.copy() for part in parts}
    previous = set()

    def focus(*selected):
        nonlocal previous
        center = m.VGroup(*selected).get_center()

        def pulse(part):
            original = originals[part]
            initial = DIM_OPACITY if previous and part not in previous else 1.0

            def update(current, alpha):
                opacity = initial + (1.0 - initial) * min(1.0, 4 * alpha)
                scale = 1.0 + 0.12 * m.there_and_back(alpha)
                current.become(original).set_opacity(opacity).scale(scale, about_point=center)

            return m.UpdateFromAlphaFunc(part, update, rate_func=m.linear)

        dimmed = previous.difference(selected) if previous else set(parts).difference(selected)
        animations = tuple(pulse(part) for part in selected) + tuple(
            part.animate.set_opacity(DIM_OPACITY) for part in parts if part in dimmed
        )
        previous = set(selected)
        return animations

    def restore():
        nonlocal previous
        animations = tuple(part.animate.set_opacity(1.0) for part in parts if part not in previous)
        previous = set()
        return animations

    return focus, restore


def order_position(number):
    return 1.65 * float(number), -0.76, 0


def order_mark(number, *, color=INK, radius=0.068):
    return m.Dot(order_position(number), color=color, radius=radius).set_z_index(2)


def order_label(number, tex, *, color=INK):
    label = m.MathTex(tex, color=color, font_size=37)
    label.next_to(order_position(number), m.DOWN, buff=0.20)
    return label


def domain(*terms):
    return m.MathTex(*terms, color=INK, font_size=56).move_to((0, 1.45, 0))


class ExponentRules(MeasuredScene):
    def construct(self):
        positive_base = m.MathTex("a>0", color=INK, font_size=53).move_to((0, 2.66, 0))
        product = equation(
            ("a^{", "n", r"}\cdot a^{", "m", "}", "=", "a^{", "n+m", "}"),
            equal_height=1.35,
        )
        power = equation(
            ("(a^{", "n", "})^{", "m", "}", "=", "a^{", "nm", "}"),
            equal_height=0.27,
        )
        inverse = equation(
            ("a^{", "-n", "}", "=", r"\frac{", "1", "}{", "a^{", "n", "}}"),
            equal_height=-0.88,
        )
        rows = (product, power, inverse)
        focus, restore = exponent_focus(rows)
        reciprocal = tuple(part for part in inverse[4:] if len(part))

        integer_values = range(-2, 3)
        integers = m.VGroup(
            *(order_mark(value) for value in integer_values),
            *(order_label(value, str(value)) for value in integer_values),
        )
        half = Fraction(1, 2)
        rational_values = (Fraction(-3, 2), Fraction(-2, 3), Fraction(-1, 2),
                           Fraction(1, 3), Fraction(2, 3), Fraction(3, 2))
        rationals = m.VGroup(
            *(order_mark(value, radius=0.043) for value in rational_values),
            order_mark(half, color=FRACTIONAL, radius=0.083),
            order_label(half, r"\frac{1}{2}", color=FRACTIONAL),
        )
        continuous_line = m.DoubleArrow(
            start=(-4.63, -0.76, 0), end=(4.63, -0.76, 0),
            buff=0, tip_length=0.15, stroke_width=2.5, color=INK,
        ).set_z_index(0)
        exponent_axis_label = m.MathTex("n", color=INK, font_size=43)
        exponent_axis_label.next_to(continuous_line, m.RIGHT, buff=0.20)

        base_domain = (r"n\in\mathbb{Z}",)
        rational_extension = (r"\subset\mathbb{Q}",)
        integer_domain = domain(*base_domain)
        rational_domain = domain(*base_domain, *rational_extension)
        real_domain = domain(*base_domain, *rational_extension, r"\subset\mathbb{R}")
        root_example = m.MathTex(
            "a^{", r"\frac{1}{2}", "}", "=", r"\sqrt{a}", color=INK, font_size=55,
        ).move_to((-1.80, 0.28, 0))
        root_example.get_part_by_tex(r"\frac{1}{2}", substring=False).set_color(FRACTIONAL)
        rational_limit = m.MathTex(
            r"q_k\in\mathbb{Q},\quad q_k\to n", color=INK, font_size=48,
        ).move_to((1.85, 0.28, 0))

        with self.beat("S02.B009"):
            self.at_cue("opening", lambda: (m.Write(positive_base),), run_time=0.65)
            self.at_cue("show-laws", lambda: tuple(m.FadeIn(row) for row in rows), run_time=0.50)
            self.at_cue("read-laws")

        with self.beat("S02.B010"):
            self.at_cue("read-product")
            self.at_cue("first-exponent", lambda: focus(product[1]))
            self.at_cue("second-exponent", lambda: focus(product[3]))
            self.at_cue("sum-exponent", lambda: focus(product[7]))
            self.at_cue("restore-laws", restore)

        with self.beat("S02.B011"):
            self.at_cue("read-power")
            self.at_cue("inner-exponent", lambda: focus(power[1]))
            self.at_cue("outer-exponent", lambda: focus(power[3]))
            self.at_cue("product-exponent", lambda: focus(power[7]))
            self.at_cue("restore-laws", restore)

        with self.beat("S02.B012"):
            self.at_cue("read-inverse")
            self.at_cue("negative-exponent", lambda: focus(inverse[1]))
            self.at_cue("denominator-exponent", lambda: focus(inverse[8]))
            self.at_cue("reciprocal", lambda: focus(*reciprocal), run_time=0.36)
            self.at_cue("restore-laws", restore)

        with self.beat("S02.B013"):
            self.at_cue("read-order")
            self.at_cue("integers", lambda: (
                m.Succession(
                    m.AnimationGroup(*(m.FadeOut(row) for row in rows)),
                    m.AnimationGroup(m.FadeIn(integer_domain), m.FadeIn(integers)),
                ),
            ))
            self.at_cue("square-root", lambda: (m.FadeIn(root_example),))
            self.at_cue("rationals", lambda: (
                m.TransformMatchingTex(integer_domain, rational_domain), m.FadeIn(rationals),
            ))
            self.at_cue("limit", lambda: (m.FadeIn(rational_limit),))
            self.at_cue("real-line", lambda: (
                m.TransformMatchingTex(rational_domain, real_domain),
                m.Create(continuous_line),
                m.FadeIn(exponent_axis_label),
            ))
            self.at_cue("read-expansion")
