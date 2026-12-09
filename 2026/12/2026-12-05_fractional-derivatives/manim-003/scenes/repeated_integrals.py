"""Measured narration for the derivative operator and Cauchy's repeated integral."""

import manimgx as m

from tooling.gx_longform import MeasuredScene


INK = "#171C22"
BLUE = "#225EB1"
BODY_Y = 0.45
DIMMED_OPACITY = 0.48


def equation(*parts, y=BODY_Y, size=62):
    tex = m.MathTex(*parts, font_size=size, color=INK)
    for function in ("f", "f(x)", "f(t)"):
        tex.set_color_by_tex(function, BLUE, substring=False)
    return tex.move_to(y * m.UP)


def focus(formula, indices):
    """Pulse the selected terms while their neighbors stay dimmed."""
    animations = []
    for index, part in enumerate(formula):
        selected = index in indices
        start = part.family_members_with_points()[0].fill_opacity
        end = 1 if selected else DIMMED_OPACITY
        original = part.copy()

        def update(mob, alpha, original=original, start=start, end=end, selected=selected):
            progress = min(1, 4 * alpha)
            mob.become(original).set_opacity(start + (end - start) * progress)
            if selected:
                mob.scale(1 + 0.055 * m.there_and_back(alpha))

        animations.append(m.UpdateFromAlphaFunc(part, update, rate_func=m.linear))
    return tuple(animations)


def restore(formula):
    return tuple(part.animate.set_opacity(1) for part in formula)


class RepeatedIntegrals(MeasuredScene):
    def construct(self):
        derivative_parts = (r"\frac{d^n", "f", r"}{dx^n}")
        derivative = equation(*derivative_parts)
        repeated = equation(
            *derivative_parts, "=",
            r"\left( \frac{d}{dx} \cdots \frac{d}{dx} \right)", "f",
        )
        integer = equation(r"n\in\mathbb{Z}_{>0}", y=-0.67, size=34)
        mapping = equation("f", r"\longmapsto", *derivative_parts, y=-1.3, size=48)
        derivative_operator = equation("D^n", "f(x)", "=", r"\frac{d^n}{dx^n}", "f(x)")

        integral = equation("I", "f(x)", "=", r"\int_0^x", "f(t)", r"\,dt")
        power = equation("I^n", "f(x)")
        triple = equation(
            "I^3", "f(x)", "=", r"\int_0^x", r"\int_0^{v}", r"\int_0^{u}",
            "f(t)", r"\,dt", r"\,du", r"\,dv",
        )
        cauchy = equation(
            "I^n", "f(x)", "=", r"\dfrac{1}{(n-1)!}", r"\int_0^x",
            r"(x-t)^{n-1}", "f(t)", r"\,dt",
        )
        domain = equation(r"n\in\mathbb{Z}_{>0},\quad x>0", y=-0.67, size=34)
        comparison_shift = (
            (cauchy[2].get_center()[0] - triple[2].get_center()[0]) * m.RIGHT
            + (2.34 - BODY_Y) * m.UP
        )

        with self.beat("S03.B016"):
            self.at_cue("notation", lambda: (m.Write(derivative),))

        with self.beat("S03.B017"):
            self.at_cue("count")

        with self.beat("S03.B018"):
            self.at_cue("repeat", lambda: (m.TransformMatchingTex(derivative, repeated),))

        with self.beat("S03.B019"):
            self.at_cue("integer", lambda: (m.FadeIn(integer),))

        with self.beat("S03.B020"):
            self.at_cue("reinterpret")

        with self.beat("S03.B021"):
            self.at_cue("mapping", lambda: (m.FadeOut(integer), m.FadeIn(mapping)))

        with self.beat("S03.B022"):
            self.at_cue("input", lambda: focus(mapping, (0,)))
            self.at_cue("output", lambda: focus(mapping, (2, 3, 4)))

        with self.beat("S03.B023"):
            self.at_cue("operator", lambda: (
                m.TransformMatchingTex(repeated, derivative_operator), m.FadeOut(mapping),
            ))

        with self.beat("S03.B024"):
            self.at_cue("analogy")

        with self.beat("S03.B025"):
            self.at_cue("integral", lambda: (
                m.TransformMatchingTex(derivative_operator, integral),
            ))

        with self.beat("S03.B026"):
            self.at_cue("reinterpret")

        with self.beat("S03.B027"):
            self.at_cue("input", lambda: focus(integral, (4,)))
            self.at_cue("output", lambda: focus(integral, (0, 1)))
            self.at_cue("restore", lambda: restore(integral), run_time=0.35)

        with self.beat("S03.B028"):
            self.at_cue("power", lambda: (m.TransformMatchingTex(integral, power),))

        with self.beat("S03.B029"):
            self.at_cue("triple", lambda: (m.TransformMatchingTex(power, triple),))

        with self.beat("S03.B030"):
            self.at_cue("lhs", lambda: focus(triple, (0, 1)))
            self.at_cue("rhs", lambda: focus(triple, range(3, len(triple))))
            self.at_cue("restore", lambda: restore(triple), run_time=0.35)

        with self.beat("S03.B031"):
            self.at_cue("rows", lambda: (triple.animate.shift(comparison_shift),))
            self.at_cue("cauchy", lambda: (
                m.TransformFromCopy(triple[1], cauchy[1]),
                m.TransformFromCopy(triple[2], cauchy[2]),
                m.TransformFromCopy(triple[3], cauchy[4]),
                m.TransformFromCopy(triple[6], cauchy[6]),
                m.TransformFromCopy(triple[7], cauchy[7]),
                m.FadeIn(cauchy[0], cauchy[3], cauchy[5]),
            ))
            self.remove(*cauchy)
            self.add(cauchy)
            self.at_cue("condition", lambda: (m.FadeOut(triple), m.FadeIn(domain)))
