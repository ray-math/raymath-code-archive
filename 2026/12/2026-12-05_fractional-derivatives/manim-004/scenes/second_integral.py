"""Cauchy's n=2 case and its proof, timed to the selected narration."""

import manimgx as m

from tooling.gx_longform import MeasuredScene


INK = "#171C22"
FUNCTION = "#225EB1"
CANCEL = "#9F3543"
BODY_Y = 0.45
PROOF_SIZE = 48
DT = r"\,dt"
KERNEL = (r"\int_0^x", "(x-t)", "f(t)", DT)
INTEGRAL = (r"\int_0^x", "f(t)", DT)
WEIGHTED = (r"\int_0^x", "t", "f(t)", DT)
XF = ("x", "f(x)")


def equation(*terms, size=PROOF_SIZE):
    """Typeset each source row at once, grouping its complete animation units."""
    pieces = [part for term in terms for part in (term if isinstance(term, tuple) else (term,))]
    tex = m.MathTex(*pieces, font_size=size, color=INK)
    for part, source in zip(tex, pieces, strict=True):
        if source in {"f(x)", "f(t)"}:
            part.set_color(FUNCTION)

    units = []
    offset = 0
    for term in terms:
        if isinstance(term, tuple):
            units.append(m.VGroup(*tex[offset:offset + len(term)]))
            offset += len(term)
        else:
            units.append(tex[offset])
            offset += 1
    return m.VGroup(*units).move_to(BODY_Y * m.UP)


def source_stack(*rows):
    """Align the first equals sign in each independently animated source row."""
    block = m.VGroup(*rows).arrange(m.DOWN, buff=0.30, center=False)
    equals_x = rows[0][1].get_x()
    for row in rows[1:]:
        row.shift((equals_x - row[0].get_x()) * m.RIGHT)
    block.shift(BODY_Y * m.UP - block.get_center())


def write(*units):
    return tuple(m.Write(unit) for unit in units)


def leave(*units):
    return tuple(m.FadeOut(unit) for unit in units)


def shift(units, vector):
    return tuple(unit.animate.shift(vector) for unit in units)


def move(source, target):
    """Use the displayed original for a consumed term."""
    return m.ReplacementTransform(source, target)


def copy(source, target):
    return m.TransformFromCopy(source, target)


def focus(selected, neighbors):
    """Keep selected ink intact while the rest of this equation recedes."""
    for unit in selected:
        unit.set_opacity(1)
    return (
        m.VGroup(*selected).animate(rate_func=m.there_and_back).scale(1.04),
        *(unit.animate.set_opacity(0.32) for unit in neighbors),
    )


def cancellation_mark(sign, term):
    # Strike the sign and its whole term once each, without changing the glyphs.
    bounds = m.VGroup(sign, term)
    return m.Line(
        [bounds.get_left()[0] - 0.04, bounds.get_y() - 0.05, 0],
        [bounds.get_right()[0] + 0.04, bounds.get_y() + 0.13, 0],
        color=CANCEL, stroke_width=3.1,
    )


class SecondIntegral(MeasuredScene):
    def construct(self):
        general = equation("I^n", "f(x)", "=", r"\frac{1}{(n-1)!}", r"\int_0^x",
                           "(x-t)^{n-1}", "f(t)", DT, size=62)
        domain = equation(r"n\in\mathbb{Z}_{>0},\quad x>0", size=34).set_y(-0.67)
        n_two = equation("n=2", size=34).set_y(-0.67)
        substitute = equation("I^2", "f(x)", "=", r"\frac{1}{(2-1)!}", r"\int_0^x",
                              "(x-t)^{2-1}", "f(t)", DT, size=62)
        second = equation("I^2", "f(x)", "=", KERNEL)
        definition = equation("G(x)", "=", KERNEL)
        goal = equation("G(x)", r"\overset{?}{=}", "I^2", "f(x)", size=36).set_y(-0.66)
        expanded = equation("G(x)", "=", KERNEL, "=", "x", INTEGRAL, "-", WEIGHTED)

        first = equation("G'(x)", "=", r"\frac{d}{dx}\left(", "x", INTEGRAL, r"\right)",
                         "-", r"\frac{d}{dx}\left(", WEIGHTED, r"\right)")
        product = equation("=", INTEGRAL, "+", XF, "-", XF)
        reduced = equation("=", INTEGRAL)
        source_stack(first, product, reduced)

        # Reserve the complete align block's x coordinates throughout the derivation.
        first_final_y, product_final_y = first.get_y(), product.get_y()
        first.set_y(BODY_Y)
        two_row_top = BODY_Y + (product.height + 0.30) / 2
        product.set_y(BODY_Y - (first.height + 0.30) / 2)

        derivative = equation("G'(x)", "=", "I", "f(x)")
        initial = equation("G(0)", "=", "0")
        recovery = equation("G(x)", "=", "G(x)", "-", "G(0)", "=", r"\int_0^x",
                            "G'(t)", DT, "=", "I^2", "f(x)")
        derivative.set_y(1.98)
        initial.set_y(0.92)
        recovery.set_y(-0.51)
        identity = equation("G(x)", "=", "I^2", "f(x)")
        restored = general.copy()
        restored[0].set_color(INK)
        domain_again = domain.copy()
        real_question = equation(r"n\in\mathbb{R}_{>0}\,?", size=34).set_y(-0.67)

        # The preceding clip hands off the complete Cauchy identity at frame zero.
        self.add(*general, *domain)
        with self.beat("S04.B032"):
            self.at_cue("handoff")
            self.at_cue("two", lambda: (m.FadeOut(domain[0]), m.Write(n_two[0])))

        with self.beat("S04.B033"):
            self.at_cue("substitute", lambda: tuple(
                move(source, target) for source, target in zip(general, substitute, strict=True)
            ))
            self.at_cue("simplify", lambda: (
                m.FadeOut(n_two[0]), m.FadeOut(substitute[3]),
                *(move(substitute[i], second[i]) for i in range(3)),
                *(move(substitute[i], second[3][i - 4]) for i in range(4, 8)),
            ))

        with self.beat("S04.B034"):
            # Leave the completed n=2 formula in view while the narration reads it.
            self.at_cue("read")

        with self.beat("S04.B035"):
            self.at_cue("rhs", lambda: focus((second[3],), second[:3]))
            self.at_cue("name", lambda: (
                *leave(second[0], second[1]),
                move(second[2], definition[1]), move(second[3], definition[2]),
                m.Write(definition[0]),
            ))

        with self.beat("S04.B036"):
            self.at_cue("goal", lambda: (
                *shift(definition, 0.45 * m.UP),
                *write(*goal),
            ))

        with self.beat("S04.B037"):
            self.at_cue("split", lambda: (
                *leave(*goal),
                *(move(definition[i], expanded[i]) for i in range(3)),
                m.Succession(m.Wait(0.3), m.AnimationGroup(*write(*expanded[3:]), run_time=0.2)),
            ))

        with self.beat("S04.B038"):
            self.at_cue("differentiate", lambda: (
                move(expanded[0], first[0]),
                *leave(expanded[1], expanded[2]),
                move(expanded[3], first[1]), move(expanded[4], first[3]),
                move(expanded[5], first[4]), move(expanded[6], first[6]),
                move(expanded[7], first[8]),
                m.Succession(m.Wait(0.3), m.AnimationGroup(
                    *write(first[2], first[5], first[7], first[9]), run_time=0.2,
                )),
            ))

        with self.beat("S04.B039"):
            self.at_cue("first-term", lambda: focus(first[2:6], (*first[:2], *first[6:])))
            self.at_cue("product-rule", lambda: (
                *shift(first, (two_row_top - first.get_y()) * m.UP),
                copy(first[4], product[1]),
                m.Succession(m.Wait(0.30), m.AnimationGroup(
                    *write(product[0], product[2], product[3]), run_time=0.20,
                )),
            ))
            self.at_cue("second-term", lambda: focus(first[6:], first[2:6]))
            self.at_cue("fundamental", lambda: (
                *(unit.animate.set_opacity(1) for unit in first),
                *write(product[4], product[5]),
            ))

            # Offset the cancellation lines with the same recentering as their row.
            marks = [cancellation_mark(product[i], product[i + 1]) for i in (2, 4)]
            self.at_cue("cancel", lambda: tuple(m.Create(mark) for mark in marks))
            self.at_cue("remaining-integral", lambda: (
                *shift(first, (first_final_y - first.get_y()) * m.UP),
                *shift((*product, *marks), (product_final_y - product.get_y()) * m.UP),
                copy(product[1], reduced[1]),
                m.Write(reduced[0]),
            ))

        with self.beat("S04.B040"):
            self.at_cue("read-integral")
            self.at_cue("first-integral", lambda: (
                move(first[0], derivative[0]), move(reduced[0], derivative[1]),
                *leave(*first[1:], *product, reduced[1], *marks),
                m.Succession(m.Wait(0.3), m.AnimationGroup(
                    *write(derivative[2], derivative[3]), run_time=0.2,
                )),
            ))
            self.at_cue("zero", lambda: write(*initial))
            self.at_cue("subtract-zero", lambda: (
                copy(initial[0], recovery[4]), *write(*recovery[:4]),
            ))
            self.at_cue("integrate-derivative", lambda: (
                copy(derivative[0], recovery[7]), *write(recovery[5], recovery[6], recovery[8]),
            ))
            self.at_cue("second-integral", lambda: write(*recovery[9:]))

        with self.beat("S04.B041"):
            self.at_cue("conclude", lambda: (
                *leave(*derivative, *initial, *recovery[1:9]),
                move(recovery[0], identity[0]),
                *(move(recovery[i], identity[i - 8]) for i in range(9, 12)),
            ))
            self.at_cue("read-conclusion")

        with self.beat("S04.B042"):
            self.at_cue("positive-integers")
            self.at_cue("general-case", lambda: (
                m.Succession(m.FadeOut(m.VGroup(*identity), run_time=0.24),
                             m.Write(restored, run_time=0.26)),
                m.Write(domain_again[0]),
            ))

        with self.beat("S04.B043"):
            self.at_cue("read-general-case")

        with self.beat("S04.B044"):
            self.at_cue("integer-domain", lambda: (
                domain_again[0].animate(rate_func=m.there_and_back).scale(1.07),
            ))

        with self.beat("S04.B045"):
            self.at_cue("real-order", lambda: (move(domain_again[0], real_question[0]),))
            self.at_cue("factorial", lambda: focus((restored[3],), (*restored[:3], *restored[4:])),
                        run_time=0.40)
            self.at_cue("handoff-factorial", lambda: tuple(
                term.animate.set_opacity(1) for term in (*restored[:3], *restored[4:])
            ))
