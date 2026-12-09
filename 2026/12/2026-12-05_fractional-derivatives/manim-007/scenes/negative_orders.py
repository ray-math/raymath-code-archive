"""The operator laws and what breaks when an integral order becomes negative."""

from math import gamma

import manimgx as m

from tooling.gx_longform import MeasuredScene


INK = '#171C22'
BLUE = '#225EB1'
ORANGE = '#A14C18'
GUIDE = '#77716A'


def equation(*parts, x=0, y=0, size=64, max_width=12, color=INK):
    formula = m.MathTex(*parts, font_size=size, color=color)
    if formula.width > max_width:
        formula.scale_to_fit_width(max_width)
    return formula.move_to([x, y, 0])


def align_equals(formula, x, token='='):
    mark = formula.get_part_by_tex(token, substring=False)
    formula.shift((x - mark.get_center()[0]) * m.RIGHT)
    return formula


def exchange(outgoing, *incoming):
    return (
        m.Succession(
            m.AnimationGroup(*(m.FadeOut(item) for item in outgoing)),
            m.AnimationGroup(*incoming),
        ),
    )


def trace(axes, points):
    return m.VMobject(color=BLUE, stroke_width=3.5).set_points_as_corners(
        [axes.c2p(x, y) for x, y in points]
    )


def gamma_plot():
    ymin, ymax = -6.5, 7
    axes = m.Axes(
        x_range=[-3.26, 1.55, 1],
        y_range=[ymin, ymax, 2],
        x_length=5.14,
        y_length=3.65,
        tips=False,
        axis_config={'color': INK, 'stroke_width': 2, 'include_ticks': False},
        y_axis_config={'stroke_opacity': 0},
    ).move_to([-3.19, 0.32, 0])
    label = equation(r'\Gamma(a)', x=-3.19, y=2.51, size=40)
    axis_name = equation(
        'a', x=axes.c2p(1.55, 0)[0] + .26, y=axes.c2p(1.55, 0)[1], size=35
    )

    segments = []
    for start, end in [
        (-3.26, -3.002), (-2.998, -2.002), (-1.998, -1.002),
        (-.998, -.002), (.002, 1.55),
    ]:
        values = [start + (end - start) * i / 350 for i in range(351)]
        inside = [(a, value) for a in values if ymin <= (value := gamma(a)) <= ymax]
        segments.append(trace(axes, inside))
    graph = m.VGroup(axes, label, axis_name, *segments)

    guides = []
    for n in [-3, -2, -1, 0]:
        bottom = axes.c2p(n, ymin)
        guides.extend([
            m.DashedLine(
                bottom, axes.c2p(n, ymax), color=GUIDE,
                stroke_width=1.6, dash_length=.09,
            ),
            equation(str(n), x=bottom[0], y=bottom[1] - .32, size=35),
        ])

    half_axis = axes.c2p(-.5, 0)
    half_point = axes.c2p(-.5, gamma(-.5))
    half = m.VGroup(
        m.DashedLine(half_axis, half_point, color=ORANGE, stroke_width=2.2, dash_length=.08),
        m.Dot(half_point, color=ORANGE, radius=.07),
        equation(r'-\frac12', x=half_axis[0], y=2.03, size=34, color=ORANGE),
    )
    return graph, m.VGroup(*guides), half


def endpoint_plot():
    axes = m.Axes(
        x_range=[0, 1.14, .25],
        y_range=[0, 25, 5],
        x_length=5.3,
        y_length=3.65,
        tips=False,
        axis_config={'color': INK, 'stroke_width': 2, 'include_ticks': False},
    ).move_to([-3.18, .32, 0])

    def integrand(t):
        return t * (1 - t) ** (-1.5)

    def samples(end):
        return [(t, integrand(t)) for t in (end * i / 80 for i in range(81))]

    axis_end = axes.c2p(1, 0)
    graph = m.VGroup(
        axes,
        equation(r'\frac{t}{(1-t)^{3/2}}', x=-3.18, y=2.55, size=37),
        equation('0', x=axes.c2p(0, 0)[0], y=axis_end[1] - .34, size=33),
        equation('x=1', x=axis_end[0], y=axis_end[1] - .34, size=33),
        equation('t', x=axes.c2p(1.14, 0)[0] + .26, y=axis_end[1], size=35),
        m.DashedLine(axis_end, axes.c2p(1, 25), color=GUIDE, stroke_width=1.7, dash_length=.09),
        trace(axes, samples(.892)).set_z_index(1),
    )

    def cutoff(t):
        region = m.Polygon(
            *[axes.c2p(u, y) for u, y in samples(t)], axes.c2p(t, 0),
            color=BLUE, fill_opacity=.17, stroke_width=0,
        )
        boundary = m.Line(
            axes.c2p(t, 0), axes.c2p(t, integrand(t)),
            color=ORANGE, stroke_width=2.4,
        )
        return m.VGroup(region, boundary)

    return graph, cutoff(.66), cutoff(.88)


class NegativeOrders(MeasuredScene):
    def construct(self):
        prior_top = equation(
            r'D^{\frac{1}{2}} x', '=', r'\frac{d}{dx}\left(I^{\frac{1}{2}} x\right)',
            size=60,
        )
        prior_middle = align_equals(
            equation('=', r'\frac{d}{dx}\left(\frac{4}{3\sqrt{\pi}} x^{\frac{3}{2}}\right)', size=60),
            prior_top[1].get_center()[0],
        )
        prior_bottom = align_equals(
            equation('=', r'\frac{2}{\sqrt{\pi}} x^{\frac{1}{2}}', size=60),
            prior_top[1].get_center()[0],
        )
        prior = m.VGroup(prior_top, prior_middle, prior_bottom).arrange(m.DOWN, buff=.45, center=False)
        anchor = prior_top[1].get_center()[0]
        align_equals(prior_middle, anchor)
        align_equals(prior_bottom, anchor)
        prior.move_to([0, .40, 0])
        self.add(prior)

        positive = align_equals(equation(
            r'I^{\frac12} x', '=', r'\frac{1}{\Gamma(\frac12)}\int_0^x (x-t)^{-\frac12}t\,dt',
            y=1.35, size=60,
        ), -2.35)
        questionable = align_equals(equation(
            r'I^{-\frac12} x', r'\overset{?}{=}', r'\frac{1}{\Gamma(-\frac12)}',
            r'\int_0^x', r'(x-t)^{-\frac32}', r't\,dt',
            y=-.53, size=60,
        ), -2.35, r'\overset{?}{=}')
        for index in [0, 2, 4]:
            questionable[index].set_color(ORANGE)

        composition = align_equals(equation(
            r'I^a', r'I^b', r'f(x)', '=', r'I^{a+b}', r'f(x)', y=1.15,
        ), 0)
        narrated_order = align_equals(equation(
            r'I^b', r'I^a', r'f(x)', '=', r'I^{a+b}', r'f(x)', y=-.23,
        ), 0)
        derivative = equation(r'\frac{d}{dx}', r'I^{a+1}', r'f(x)', '=', r'I^a', r'f(x)', y=.48)

        zero = [0, .48, 0]
        positive_orders = m.VGroup(
            m.Arrow(zero, [3.65, .48, 0], buff=0, color=INK, stroke_width=2.4),
            m.Line([0, .39, 0], [0, .57, 0], color=INK, stroke_width=2.4),
            equation('0', y=.05, size=40),
            equation('a', x=3.98, y=.48, size=40),
            equation('a>0', x=1.75, y=1.19, size=50),
        )
        negative_orders = m.VGroup(
            m.Arrow(zero, [-3.65, .48, 0], buff=0, color=INK, stroke_width=2.4),
            equation(r'a<0\;?', x=-1.75, y=1.19, size=50),
            m.Dot([-1.2, .48, 0], radius=.065, color=ORANGE),
            equation(r'-\frac12', x=-1.2, y=-.05, size=39, color=ORANGE),
        )

        gamma_graph, gamma_guides, gamma_half = gamma_plot()
        poles = equation(r'a=0,-1,-2,-3,\ldots', x=3.14, y=.58, size=55, max_width=5.75)
        finite_gamma = equation(
            r'\Gamma\!\left(-\frac12\right)', '=', r'-2\sqrt{\pi}', x=3.20, y=1.48, size=52,
        )
        finite_gamma[0].set_color(ORANGE)
        endpoint_graph, cutoff, larger_cutoff = endpoint_plot()
        divergent = equation(
            r'\lim_{\varepsilon\to0^+}\int_0^{x-\varepsilon}\frac{t}{(x-t)^{3/2}}\,dt',
            '=', r'+\infty', x=3.12, y=-.42, size=50, max_width=5.70,
        )
        domain = equation('x>0', x=3.12, y=-1.64, size=36)

        first = align_equals(equation(r'I^{-1} f(x)', '=', r'\frac{d}{dx}', 'f(x)', y=1.15), -.35)
        second = align_equals(equation(r'I^{-2} f(x)', '=', r'\frac{d^2}{dx^2}', 'f(x)', y=-.55), -.35)

        with self.beat('S07.B070'):
            self.at_cue('prior', None)  # Read the calculation carried across the cut.
            self.at_cue('integral', lambda: exchange([prior], m.FadeIn(positive)))
            self.at_cue('substitution', lambda: (m.FadeIn(questionable),))

        with self.beat('S07.B071'):
            self.at_cue('hold', None)  # Keep the two integral rows through the spoken transition.

        with self.beat('S07.B072'):
            self.at_cue('composition', lambda: exchange(
                [positive, questionable], m.FadeIn(composition)
            ))
            self.at_cue('narrated-order', lambda: (m.FadeIn(narrated_order),))
            self.at_cue('inner-a', lambda: (m.Indicate(narrated_order[1], color=INK, scale_factor=1.12),))
            self.at_cue('outer-b', lambda: (m.Indicate(narrated_order[0], color=INK, scale_factor=1.12),))
            self.at_cue('sum', lambda: (
                m.Indicate(composition[4], color=INK, scale_factor=1.10),
                m.Indicate(narrated_order[4], color=INK, scale_factor=1.10),
            ))

        with self.beat('S07.B073'):
            self.at_cue('derivative', lambda: exchange(
                [composition, narrated_order], m.FadeIn(derivative)
            ))
            self.at_cue('lower-order', lambda: (
                m.Indicate(derivative[0], color=INK, scale_factor=1.08),
                m.Indicate(derivative[1], color=INK, scale_factor=1.10),
            ))
            self.at_cue('resulting-order', lambda: (m.Indicate(derivative[4], color=INK, scale_factor=1.12),))

        with self.beat('S07.B074'):
            self.at_cue('positive', lambda: exchange([derivative], m.FadeIn(positive_orders)))
            self.at_cue('negative', lambda: (m.FadeIn(negative_orders),))

        with self.beat('S07.B075'):
            self.at_cue('hold', None)  # Leave the negative-order question on the line.

        with self.beat('S07.B076'):
            self.at_cue('gamma', lambda: exchange(
                [positive_orders, negative_orders], m.FadeIn(gamma_graph)
            ))
            self.at_cue('poles', lambda: (m.FadeIn(gamma_guides), m.FadeIn(poles)))

        with self.beat('S07.B077'):
            self.at_cue('finite-gamma', lambda: (
                *exchange([poles], m.FadeIn(finite_gamma)), m.FadeIn(gamma_half),
            ))
            self.at_cue('upper-end', lambda: exchange(
                [gamma_graph, gamma_guides, gamma_half], m.FadeIn(endpoint_graph), m.FadeIn(cutoff)
            ))
            self.at_cue('divergence', lambda: (
                m.Transform(cutoff, larger_cutoff), m.FadeIn(divergent), m.FadeIn(domain),
            ))

        with self.beat('S07.B078'):
            self.at_cue('recall-derivative', lambda: exchange(
                [endpoint_graph, cutoff, finite_gamma, divergent, domain], m.FadeIn(derivative)
            ))

        with self.beat('S07.B079'):
            self.at_cue('minus-one', lambda: exchange([derivative], m.FadeIn(first)))
            self.at_cue('minus-two', lambda: (m.FadeIn(second),))

        with self.beat('S07.B080'):
            self.at_cue('hold', None)  # Both definitions stay legible while the method is explained.
            self.at_cue('ordinary-derivatives', lambda: (
                m.Indicate(first[2], color=INK, scale_factor=1.08),
                m.Indicate(second[2], color=INK, scale_factor=1.08),
            ))

        with self.beat('S07.B081'):
            self.at_cue('hold', None)  # Carry the aligned integer cases into the next group.
