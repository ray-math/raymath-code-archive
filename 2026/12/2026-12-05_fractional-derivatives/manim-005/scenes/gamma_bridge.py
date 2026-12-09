from math import gamma

import manimgx as m

from tooling.gx_longform import MeasuredScene


INK = '#171C22'
BLUE = '#225EB1'
TEAL = '#08796E'


def equation(*parts, size=62, x=0, y=0.5):
    return m.MathTex(*parts, font_size=size, color=INK).move_to([x, y, 0])


def at_equals(row, x):
    return row.shift((x - row[1].get_x()) * m.RIGHT)


def gamma_diagram():
    axes = m.Axes(
        x_range=[0, 4.3, 1],
        y_range=[0, 7.3, 2],
        x_length=5.0,
        y_length=3.8,
        axis_config={
            'color': INK,
            'stroke_width': 2,
            'include_numbers': True,
            'font_size': 32,
            'decimal_number_config': {'color': INK, 'num_decimal_places': 0},
        },
    ).move_to([-3.12, 0.5, 0])
    x_end, y_base, _ = axes.c2p(4.3, 0)
    x_base, y_end, _ = axes.c2p(0, 7.3)
    labels = m.VGroup(
        equation('z', size=39, x=x_end + 0.30, y=y_base),
        equation(r'\Gamma(z)', size=39, x=x_base, y=y_end + 0.45),
    )
    dots = tuple(
        m.Dot(axes.c2p(n, gamma(n)), radius=0.078, color=TEAL).set_z_index(2)
        for n in range(1, 5)
    )
    curve = axes.plot(
        gamma, x_range=[0.15, 4.14, 0.025], color=BLUE, stroke_width=4,
    )
    return axes, labels, dots, curve


class GammaBridge(MeasuredScene):
    def construct(self):
        factorials = (
            at_equals(equation('n!', '=', r'n \times (n-1) \times (n-2) \times \cdots \times 1', y=1.7), -3.0),
            at_equals(equation('3!', '=', r'3 \times 2 \times 1 = 6', y=0.35), -3.0),
            at_equals(equation('4!', '=', r'4 \times 3 \times 2 \times 1 = 24', y=-1.0), -3.0),
        )

        gamma_mark = equation(r'\Gamma(z)')
        domain = equation(r'\operatorname{Re} z>0', size=43, y=1.83)
        euler = equation(r'\Gamma(z)', '=', r'\int_0^\infty t^{z-1}e^{-t}\,dt')
        euler_rest = m.VGroup(*euler[1:])

        axes, axis_labels, dots, curve = gamma_diagram()
        samples = [
            equation(row, size=51, x=3.35, y=y)
            for row, y in (
                (r'\Gamma(1)=\int_0^\infty e^{-t}\,dt=0!', 2.65),
                (r'\Gamma(2)=\int_0^\infty t^1e^{-t}\,dt=1!', 1.22),
                (r'\Gamma(3)=\int_0^\infty t^2e^{-t}\,dt=2!', -0.21),
            )
        ]
        continuation = equation(r'\vdots', size=44, x=3.35, y=-1.25)
        offset_right = equation(r'\Gamma(n)=(n-1)!', x=3.35, y=-2.04)

        factorial_rule = at_equals(equation('n!', '=', r'n \times (n-1)!', y=1.51), -0.8)
        gamma_rule = at_equals(equation(r'\Gamma(z+1)', '=', r'z\Gamma(z)', y=0.05), -0.8)
        start_row = at_equals(equation(
            r'\Gamma(z+1)', '=', r'\int_0^\infty t^z e^{-t}\,dt', y=1.30,
        ), -2.58)
        uv = equation(r'u=t^z,\qquad dv=e^{-t}\,dt', size=47, y=2.63)
        lhs = r'\Gamma(z+1)'
        gamma_integral = r'z\int_0^\infty t^{z-1}e^{-t}\,dt'
        parts = at_equals(equation(
            lhs, '=', r'\left[-t^ze^{-t}\right]_0^\infty', '+', gamma_integral, y=-0.04,
        ), -2.58)
        boundary = parts[2]
        peers = m.VGroup(parts[0], parts[1], parts[3], parts[4])
        boundary_domain = equation(r'\operatorname{Re} z>0', size=43, x=-4.72, y=-1.61)
        limits = equation(
            r'\lim_{t\to0^+}(-t^ze^{-t})=\lim_{t\to\infty}(-t^ze^{-t})',
            '= 0', size=48, x=1.31, y=-1.61,
        )
        result = at_equals(equation(lhs, '=', gamma_integral, '=', r'z\Gamma(z)', y=-0.04), -2.58)
        result_tail = m.VGroup(*result[3:])
        offset = equation(r'\Gamma(n)=(n-1)!', y=-1.50)

        with self.beat('S05.B047'):
            self.at_cue('factorial', lambda: (m.Write(factorials[0]),))
            self.at_cue('three', lambda: (m.Write(factorials[1]),))
            self.at_cue('four', lambda: (m.Write(factorials[2]),))

        with self.beat('S05.B048'):
            self.at_cue('integers')

        with self.beat('S05.B049'):
            self.at_cue('gamma-name', lambda: (m.Succession(
                m.FadeOut(*factorials, run_time=0.23),
                m.Write(gamma_mark, run_time=0.27),
            ),))

        with self.beat('S05.B050'):
            self.at_cue('extension')

        with self.beat('S05.B051'):
            self.at_cue('positive-real', lambda: (m.Write(domain),))
            self.at_cue('euler', lambda: (m.Succession(
                gamma_mark.animate(run_time=0.24).move_to(euler[0]),
                m.Write(euler_rest, run_time=0.26),
            ),))

        with self.beat('S05.B052'):
            self.at_cue('definition')

        with self.beat('S05.B053'):
            self.at_cue('graph-axes', lambda: (m.Succession(
                m.FadeOut(gamma_mark, euler_rest, domain, run_time=0.23),
                m.FadeIn(axes, axis_labels, run_time=0.27),
            ),))
            self.at_cue('integer-samples', lambda: (m.LaggedStart(*(
                m.AnimationGroup(m.Write(row), m.FadeIn(dot))
                for row, dot in zip(samples, dots)
            ), lag_ratio=0.65),), run_time=1.10)
            self.at_cue('factorial-offset', lambda: (
                m.Write(continuation), m.Write(offset_right), m.FadeIn(dots[-1]),
            ))

        with self.beat('S05.B054'):
            self.at_cue('samples-hold')

        with self.beat('S05.B055'):
            self.at_cue('smooth-curve', lambda: (m.Create(curve),), run_time=0.9)

        with self.beat('S05.B056'):
            self.at_cue('factorial-recurrence', lambda: (m.Succession(
                m.FadeOut(axes, axis_labels, curve, *dots, *samples, continuation, offset_right, run_time=0.23),
                m.Write(factorial_rule, run_time=0.27),
            ),))

        with self.beat('S05.B057'):
            self.at_cue('gamma-recurrence', lambda: (m.Write(gamma_rule),))

        with self.beat('S05.B058'):
            self.at_cue('integral-recurrence', lambda: (m.Succession(
                m.AnimationGroup(
                    m.FadeOut(factorial_rule, gamma_rule[2]),
                    gamma_rule[0].animate.move_to(start_row[0]),
                    gamma_rule[1].animate.move_to(start_row[1]),
                    run_time=0.28,
                ),
                m.Write(start_row[2], run_time=0.22),
            ),))

        with self.beat('S05.B059'):
            self.at_cue('substitutions', lambda: (m.Write(uv),))
            self.at_cue('parts', lambda: (m.Write(parts),))
            self.at_cue('boundary-condition', lambda: (m.Write(boundary_domain),))
            self.at_cue('boundary-term', lambda: (
                m.Indicate(boundary, color=INK, scale_factor=1.065),
                peers.animate.set_opacity(0.42),
            ))
            self.at_cue('endpoint-limits', lambda: (m.Write(limits[0]),))
            self.at_cue('boundary-zero', lambda: (
                m.Write(limits[1]), peers.animate.set_opacity(1),
            ))

        with self.beat('S05.B060'):
            self.at_cue('recurrence-result', lambda: (m.Succession(
                m.AnimationGroup(
                    m.FadeOut(gamma_rule[0], gamma_rule[1], start_row[2], uv,
                              boundary, parts[3], boundary_domain, *limits),
                    parts[4].animate.move_to(result[2]),
                    run_time=0.31,
                ),
                m.Write(result_tail, run_time=0.19),
            ),))
            self.at_cue('offset-result', lambda: (m.Write(offset),))

        with self.beat('S05.B061'):
            self.at_cue('recover-curve', lambda: (m.Succession(
                m.FadeOut(parts[0], parts[1], parts[4], result_tail, run_time=0.22),
                m.AnimationGroup(
                    m.FadeIn(axes, axis_labels, curve, *dots),
                    offset.animate.move_to([3.35, 1.03, 0]),
                    run_time=0.28,
                ),
            ),))
