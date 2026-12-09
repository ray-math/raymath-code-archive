"""Measured number-line and operator comparison for real differentiation orders."""

from math import ceil, floor

import manimgx as m

from tooling.gx_longform import MeasuredScene


INK = "#171C22"
ORDER = "#A14C18"
LOWER = "#5A626D"
UPPER = r"\lceil\alpha\rceil"
GAP = UPPER + r"-\alpha"
DERIVATIVE = rf"\frac{{d^{{{UPPER}}}}}{{dx^{{{UPPER}}}}}"
INTEGRAL = rf"I^{{{GAP}}}"
DIM = 0.58


def math(*parts, size=60, color=INK):
    return m.MathTex(*parts, font_size=size, color=color)


def at_equals(equation, x, y):
    equation.set_y(y)
    return equation.shift((x - equation[1].get_x()) * m.RIGHT)


def definition(lhs, function):
    formula = math(lhs, "=", DERIVATIVE, INTEGRAL, function)
    formula[3].set_color(ORDER)
    return formula


def order_line():
    axis = m.NumberLine(
        x_range=(-3.45, 3.45, 1), length=10.8, include_ticks=False,
        include_tip=True, tip_width=0.17, tip_height=0.17,
        color=INK, stroke_width=2.8,
    ).set_y(-0.03)
    marks = []
    for integer in range(-3, 4):
        point = axis.n2p(integer)
        marks.extend((
            m.Line(point - 0.11 * m.UP, point + 0.11 * m.UP, color=INK, stroke_width=2.8),
            math(str(integer), size=34).move_to(point - 0.40 * m.UP),
        ))
    return axis, m.VGroup(axis, *marks)


def horizontal_arrow(start, end, y, color):
    direction = 1 if end > start else -1
    return m.Arrow(
        (start + 0.10 * direction, y, 0), (end - 0.09 * direction, y, 0),
        buff=0, color=color, stroke_width=3.4, tip_length=0.15,
    )


def general_marks(axis):
    value = 1.28
    upper = ceil(value)
    start, stop = axis.n2p(value), axis.n2p(upper)
    input_mark = m.VGroup(
        m.Dot(start, radius=0.09, color=ORDER),
        math(r"\alpha", size=46, color=ORDER).move_to(start + 0.73 * m.UP),
    )
    upper_mark = m.VGroup(
        horizontal_arrow(start[0], stop[0], 0.31, ORDER),
        m.Dot(stop, radius=0.075, color=INK),
        math(UPPER, size=46).move_to(stop + 0.73 * m.UP),
    )
    return input_mark, upper_mark


def numeric_marks(axis, value):
    upper, lower = ceil(value), floor(value)
    point, top, bottom = (axis.n2p(number) for number in (value, upper, lower))
    sample = m.VGroup(
        m.Dot(point, radius=0.09, color=ORDER),
        math(str(value), size=34, color=ORDER).move_to(point - 0.78 * m.UP),
    )
    ceiling = m.VGroup(
        horizontal_arrow(point[0], top[0], 0.33, ORDER),
        m.Dot(top, radius=0.075, color=INK),
        math(rf"\lceil {value}\rceil={upper}", size=48).move_to(
            ((point[0] + top[0]) / 2, 0.94, 0)
        ),
    )
    floor_result = m.VGroup(
        horizontal_arrow(point[0], bottom[0], -1.21, LOWER),
        m.Dot(bottom, radius=0.075, color=LOWER),
        math(rf"\lfloor {value}\rfloor={lower}", size=43, color=LOWER).move_to(
            ((point[0] + bottom[0]) / 2, -1.76, 0)
        ),
    )
    return sample, ceiling, floor_result


def gap_measure(input_mark, upper_mark):
    start = input_mark[0].get_center()
    stop = upper_mark[1].get_center()
    x0, x1 = start[0], stop[0]
    y = -1.04
    return m.VGroup(
        m.Line((x0, y, 0), (x1, y, 0), color=ORDER, stroke_width=3.4),
        m.Line((x0, y - 0.10, 0), (x0, y + 0.10, 0), color=ORDER, stroke_width=3.4),
        m.Line((x1, y - 0.10, 0), (x1, y + 0.10, 0), color=ORDER, stroke_width=3.4),
        math(GAP, size=48, color=ORDER).move_to(((x0 + x1) / 2, -1.64, 0)),
    )


def focus_animations(references, selected=None, *, previous=None):
    result = []
    for part, original in references:
        if part is selected:
            initial_dim = DIM if previous is not None and part is not previous else 0

            def pulse(obj, alpha, *, base=original, dim=initial_dim):
                obj.become(base).fade(dim * max(0, 1 - 4 * alpha))
                obj.scale(1 + 0.055 * m.there_and_back(alpha))

            result.append(m.UpdateFromAlphaFunc(part, pulse, rate_func=m.linear))
        else:
            dim = DIM if selected is not None else 0
            result.append(m.Transform(part, original.copy().fade(dim)))
    return result


def case_layout():
    header = math(r"D^\alpha_x f(x)", "=")
    positive = math(DERIVATIVE, INTEGRAL, r"f(x)")
    positive[1].set_color(ORDER)
    zero = math(r"f(x)")
    negative = math(r"I^{-\alpha}f(x)")
    rows = []
    for equation, condition, y in (
        (positive, r"\alpha>0", 1.76),
        (zero, r"\alpha=0", 0.36),
        (negative, r"\alpha<0", -1.02),
    ):
        equation.set_y(y).shift((-1.47 - equation.get_left()[0]) * m.RIGHT)
        rule = math(condition, size=49).move_to((3.96, y, 0))
        rows.append(m.VGroup(equation, rule))
    bracket = math(r"\{", size=65).stretch_to_fit_height(4.11).move_to((-1.90, 0.45, 0))
    at_equals(header, x=-2.50, y=0.45)
    return header, bracket, rows


class RealOrders(MeasuredScene):
    def construct(self):
        previous = m.VGroup(
            at_equals(math(
                r"I^{-1}f(x)", "=", r"\frac{d}{dx}f(x)", size=64,
            ), x=-0.35, y=1.15),
            at_equals(math(
                r"I^{-2}f(x)", "=", r"\frac{d^2}{dx^2}f(x)", size=64,
            ), x=-0.35, y=-0.55),
        )
        first = definition(r"\frac{d^\alpha}{dx^\alpha}f", "f").set_y(0.55)
        axis, axis_body = order_line()
        input_mark, upper_mark = general_marks(axis)
        positive_example = numeric_marks(axis, 2.3)
        negative_example = numeric_marks(axis, -1.5)
        measure = gap_measure(input_mark, upper_mark)

        with self.beat("S08.B082"):
            self.add(previous)
            self.at_cue("previous_orders")
            self.at_cue("definition", lambda: (m.FadeOut(previous), m.Write(first)))
            self.at_cue("read_definition")

        with self.beat("S08.B083"):
            self.at_cue("read_formula")
            self.at_cue("input_order", lambda: (
                first.animate.set_y(2.03), m.Create(axis_body), m.FadeIn(input_mark),
            ))
            self.at_cue("upper_integer", lambda: (
                m.Create(upper_mark[0]), m.FadeIn(upper_mark[1]), m.Write(upper_mark[2]),
            ))
            self.at_cue("read_ceiling")

        with self.beat("S08.B084"):
            self.at_cue("read_axis")
            self.at_cue("positive_input", lambda: (
                m.FadeOut(input_mark, upper_mark), m.FadeIn(positive_example[0]),
            ))
            self.at_cue("positive_ceiling", lambda: (
                m.Create(positive_example[1][0]),
                m.FadeIn(positive_example[1][1]),
                m.Write(positive_example[1][2]),
            ))
            self.at_cue("negative_input", lambda: (m.FadeIn(negative_example[0]),))
            self.at_cue("negative_ceiling", lambda: (
                m.Create(negative_example[1][0]),
                m.FadeIn(negative_example[1][1]),
                m.Write(negative_example[1][2]),
            ))
            self.at_cue("read_examples")

        with self.beat("S08.B085"):
            self.at_cue("read_examples")
            self.at_cue("floor_examples", lambda: tuple(
                animation
                for parts in (positive_example[2], negative_example[2])
                for animation in (m.Create(parts[0]), m.FadeIn(parts[1]), m.Write(parts[2]))
            ))
            self.at_cue("read_floor")

        first_refs = tuple((part, part.copy()) for part in first)
        with self.beat("S08.B086"):
            self.at_cue("generic_order", lambda: (
                m.FadeOut(*positive_example, *negative_example),
                m.FadeIn(input_mark, upper_mark),
            ))
            self.at_cue("derivative_order", lambda: focus_animations(first_refs, first[2]))
            self.at_cue("read_integer_order")

        with self.beat("S08.B087"):
            self.at_cue("read_positive_order")
            self.at_cue("read_upper_integer")
            self.at_cue("distance", lambda: (
                *focus_animations(first_refs, first[3], previous=first[2]),
                m.Create(measure[0]), m.Create(measure[1]), m.Create(measure[2]),
                m.Write(measure[3]),
            ))
            self.at_cue("read_distance")

        identity = math(r"I^0 f=f").move_to((0, 0.57, 0))
        formula = at_equals(definition(r"D^\alpha f(x)", r"f(x)"), first[1].get_x(), 2.03)
        formula_refs = tuple((part, part.copy()) for part in formula)
        source = math(r"f(x)", size=51).move_to((-4.72, -1.16, 0))
        integrated = math(INTEGRAL, r"f(x)", size=51).move_to((0, -1.16, 0))
        integrated[0].set_color(ORDER)
        output = math(r"D^\alpha f(x)", size=51).move_to((4.59, -1.16, 0))
        integral_arrow = horizontal_arrow(-3.85, -1.53, -1.16, ORDER)
        derivative_arrow = horizontal_arrow(1.61, 3.69, -1.16, INK)
        integral_order = math(INTEGRAL, size=38, color=ORDER).move_to((-2.69, -0.58, 0))
        derivative_order = math(DERIVATIVE, size=38).move_to((2.65, -0.53, 0))

        with self.beat("S08.B088"):
            self.at_cue("identity", lambda: (
                *focus_animations(first_refs), m.FadeOut(axis_body, input_mark, upper_mark, measure),
                m.Write(identity),
            ))
            self.at_cue("read_identity")
            self.at_cue("operator_notation", lambda: (
                m.Succession(
                    m.FadeOut(first[0], first[4], run_time=0.25),
                    m.FadeIn(formula[0], formula[4], run_time=0.25),
                ),
                *(m.ReplacementTransform(before, after)
                  for before, after in zip(first[1:4], formula[1:4], strict=True)),
            ))
            self.add(formula)
            self.at_cue("read_combination")
            self.at_cue("function_input", lambda: (m.Write(source),))
            self.at_cue("read_integral_order")
            self.at_cue("integrate", lambda: (
                *focus_animations(formula_refs, formula[3]),
                m.TransformFromCopy(formula[3], integral_order),
                m.Create(integral_arrow), m.Write(integrated),
            ))
            self.at_cue("differentiate", lambda: (
                *focus_animations(formula_refs, formula[2], previous=formula[3]),
                m.TransformFromCopy(formula[2], derivative_order),
                m.Create(derivative_arrow), m.Write(output),
            ))
            self.at_cue("read_composition")

        header, bracket, rows = case_layout()
        case_refs = tuple((row, row.copy()) for row in rows)
        with self.beat("S08.B089"):
            self.at_cue("cases", lambda: (
                m.FadeOut(identity, source, integrated, output, integral_order, derivative_order,
                          integral_arrow, derivative_arrow),
                *(m.ReplacementTransform(part, target) for part, target in zip(
                    formula, [*header, *rows[0][0]], strict=True,
                )),
                m.Write(bracket), m.FadeIn(rows[0][1], rows[1], rows[2]),
            ))
            self.add(header, bracket, *rows)
            self.at_cue("positive", lambda: focus_animations(case_refs, rows[0]))
            self.at_cue("negative", lambda: focus_animations(case_refs, rows[2], previous=rows[0]))
            self.at_cue("zero", lambda: focus_animations(case_refs, rows[1], previous=rows[2]))
            self.at_cue("read_identity_case")

        with self.beat("S08.B090"):
            self.at_cue("read_cases")
            self.at_cue("unify", lambda: focus_animations(case_refs))
            self.at_cue("read_unified")
