import scene_bootstrap  # noqa: F401
"""Exact polynomial ceilings and a schematic worst-input column, not runtime data."""
from manim import VGroup, MathTex, Line, Dot, Create, FadeIn, FadeOut, Transform, Succession, AnimationGroup, UpdateFromAlphaFunc, DOWN, UP
from templates import LayoutTemplateScene, LayoutBlock, BeatDirector, AudioCueBudget, source_equation, InkWrite, size_equation_states
from scene_library.templates.bounds import move_visible_center
from scene_library.recipes.source_derivation import tagged_tex
from drawing import MathAxes
from style import Palette, ColorRoles
from audio_parts import TimedCall


def polynomial_state(figure,value,*,worst=False):
    # Every alternative is authored and reserved before live animation.
    state=figure.copy();ax=state.axis
    state.guide.put_start_and_end_on(ax.c2p(value,0),ax.c2p(value,3*value*value+5*value+10))
    state.p1.move_to(ax.c2p(value,value*value))
    state.p2.move_to(ax.c2p(value,3*value*value+5*value+10))
    state.n_tag.become(MathTex(f'N={value}',font_size=30,color=Palette.TEXT).move_to(state.n_tag))
    if worst:
        state.costs.set_opacity(1)
        state.p2.set_opacity(0)
    return state


class Manim004Scene(LayoutTemplateScene):
    def construct(self):
        self.color_roles=ColorRoles({'p1':Palette.BLUE,'p2':Palette.ORANGE},contracts={
            'p1':{'meaning':'first polynomial upper bound N², its curve and boundary point',
                  'targets':['curve1','upper1','point1','n4curve1','n4point1','n6curve1','n6point1','costcurve1','costpoint1','worstcurve1','worstpoint1'],
                  'phases':['bounds']},
            'p2':{'meaning':'second polynomial upper bound 3N²+5N+10, its curve and boundary point',
                  'targets':['curve2','upper2','point2','n4curve2','n4point2','n6curve2','n6point2','costcurve2','worstcurve2','worstp2a','worstp2b','worstupper2'],
                  'phases':['bounds']}})
        colors=self.color_roles.for_phase('bounds')
        definition=source_equation(r'T(N)\le p(N)',font_size=48)
        rail=Line([-2.,0,0],[2.,0,0],color=Palette.GUIDE,stroke_width=3)
        cap=Line([2.,-.3,0],[2.,.3,0],color=Palette.TEXT,stroke_width=6)
        cost=Dot([-1.6,0,0],radius=.08,color=Palette.TEXT)
        cost_name=MathTex('T(N)',font_size=30,color=Palette.TEXT).next_to(cost,DOWN,buff=.15)
        cap_name=MathTex('p(N)',font_size=30,color=Palette.TEXT).next_to(cap,UP,buff=.15)
        cap_diagram=VGroup(rail,cap,cost,cost_name,cap_name)
        initial=VGroup(definition,cap_diagram).arrange(DOWN,buff=.7)
        move_visible_center(initial,[0,self._content_center_y(),0])
        self.prepare_layout([LayoutBlock('initial',initial,role='figure')],placement='fixed',centered=['initial'])

        axes=MathAxes(x_range=[0,6.7],y_range=[0,165],x_length=4.6,y_length=1.9,
                      x_ticks=[2,4,6],y_ticks=[40,80,120,160])
        axes._declared_axis_symbols={'x':'N','y':'T'}
        axes._equal_units_required=False
        axes._scale_reason='Input length and operation count are different quantities; independently declared axis scales.'
        axes.refresh_display()
        curve1=axes.plot(lambda n:n*n,x_range=[0,6],color=colors['p1'])
        curve2=axes.plot(lambda n:3*n*n+5*n+10,x_range=[0,6],color=colors['p2'])
        guide=Line(axes.c2p(3,0),axes.c2p(3,52),color=Palette.GUIDE,stroke_width=2)
        point1=Dot(axes.c2p(3,9),radius=.075,color=colors['p1'])
        point2=Dot(axes.c2p(3,52),radius=.075,color=colors['p2'])
        n_tag=MathTex('N=3',font_size=30,color=Palette.TEXT).move_to(axes.c2p(1.4,145))
        # These isolated markers illustrate admissible costs at one fixed N.
        # They are not a measured performance curve or benchmark samples.
        costs=VGroup(*(Dot(axes.c2p(6,y),radius=.075 if j<3 else .1,color=Palette.TEXT)
                      for j,y in enumerate((55,77,99,120))))
        costs.set_opacity(0)
        figure=VGroup(axes,curve1,curve2,guide,point1,point2,n_tag,costs)
        figure.axis=axes;figure.curve1=curve1;figure.curve2=curve2
        figure.guide=guide;figure.p1=point1;figure.p2=point2;figure.n_tag=n_tag;figure.costs=costs
        n4=polynomial_state(figure,4)
        n6=polynomial_state(figure,6)
        input_costs=polynomial_state(figure,6,worst=True)
        worst_figure=input_costs.copy()
        worst_figure.costs[-1].move_to(worst_figure.axis.c2p(6,148))

        source=r'\begin{aligned}T_1(N)&\le N^2\\T_2(N)&\le3N^2+5N+10\end{aligned}'
        tagged,_=tagged_tex(source,(r'3N^2+5N+10',r'N^2'))
        examples=source_equation(tagged,font_size=44)
        upper1=examples._source_rows[0][1][0][1]
        upper2=examples._source_rows[1][1][0][1]
        upper1.set_color(colors['p1']);upper2.set_color(colors['p2'])
        worst_source=r'\begin{aligned}\max_{|x|=N}T_2(x)&\le p_2(N)\\p_2(N)&=3N^2+5N+10\end{aligned}'
        worst_tagged,_=tagged_tex(worst_source,('p_2(N)',r'3N^2+5N+10'))
        worst=source_equation(worst_tagged,font_size=44)
        targets={'curve1':curve1,'curve2':curve2,'upper1':upper1,'upper2':upper2,'point1':point1,'point2':point2}
        targets.update(worstp2a=worst._source_rows[0][1][0][1],
                       worstp2b=worst._source_rows[1][1][0][1],worstupper2=worst._source_rows[1][1][1][1])
        for prefix,view in [('n4',n4),('n6',n6),('cost',input_costs),('worst',worst_figure)]:
            targets.update({prefix+'curve1':view.curve1,prefix+'point1':view.p1,prefix+'curve2':view.curve2})
            if prefix not in ('cost','worst'):targets[prefix+'point2']=view.p2
        bindings=self.color_roles.bindings('bounds',targets)
        # Keep the normal body centre while reserving the requested upper
        # commentary/annotation band. All chart variants share one translation.
        move_visible_center(VGroup(figure,n4,n6,input_costs,worst_figure),[-3.05,self._content_center_y(),0])
        size_equation_states([examples,worst],width=5.5,height=2.5,preferred=44,minimum=32)
        for equation in (examples,worst):move_visible_center(equation,[3.1,self._content_center_y(),0])
        self.prepare_layout([LayoutBlock('chart',figure,role='figure',variants=(n4,n6,input_costs,worst_figure)),
                             LayoutBlock('examples',examples,variants=(worst,),preferred_font_size=float(examples.font_size))],
                            placement='fixed',style_bindings=bindings)
        director=BeatDirector(self,__file__)
        for name,mob in [('initial',initial),('chart',figure),('examples',examples),('worst',worst)]:director.register(name,mob)

        def illustrate_cap():
            self.play(Create(rail),Create(cap),FadeIn(cost),InkWrite(cost_name),InkWrite(cap_name),run_time=.3)
            delta=(rail.get_end()-cost.get_center())*.85
            self.play(cost.animate.shift(delta),cost_name.animate.shift(delta),run_time=.4)
        def bounds_entrance():
            return Succession(FadeOut(initial,run_time=.2),
                AnimationGroup(*axes.entrance(),run_time=.3),
                AnimationGroup(Create(curve1),Create(curve2),Create(guide),FadeIn(point1),FadeIn(point2),
                               InkWrite(n_tag),InkWrite(examples),run_time=.5))
        def move_slice(start,end,target):
            # Interpolate the declared input, then evaluate both exact bounds.
            # A straight dot-to-dot Transform would leave a quadratic curve.
            cursor=VGroup(guide,point1,point2)
            def update(group,alpha):
                value=(1-alpha)*start+alpha*end
                group[0].put_start_and_end_on(axes.c2p(value,0),axes.c2p(value,3*value*value+5*value+10))
                group[1].move_to(axes.c2p(value,value*value))
                group[2].move_to(axes.c2p(value,3*value*value+5*value+10))
            return [UpdateFromAlphaFunc(cursor,update),Transform(n_tag,target.n_tag)]

        with director.beat('S04.B057'),AudioCueBudget(self,'S04.B057') as cue:
            cue.run([('opening',cue.operation(lambda:InkWrite(definition),retains=('initial',)),.6),
                     ('limit',cue.operation(TimedCall(self,illustrate_cap,(.3,.4)),retains=('initial',)))])
            cue.finish(hold_reason='The cap illustrates T(N)≤p(N), not measured runtime data.')
            self.checkpoint('generic-ceiling',{'initial':initial},centered=['initial'])
        with director.beat('S04.B058'),AudioCueBudget(self,'S04.B058') as cue:
            cue.run([('opening',cue.operation(bounds_entrance,retains=('chart','examples')),1.),
                     ('first_bound','Read the complete first bound and its blue boundary curve.'),
                     ('second_bound','Read the complete second bound and its orange boundary curve.')])
            cue.finish(hold_reason='Both comparison cases are complete while their exact polynomial bounds are read.')
            self.checkpoint('polynomial-ceilings',{'chart':figure,'examples':examples})
        with director.beat('S04.B059'),AudioCueBudget(self,'S04.B059') as cue:
            cue.run([('input_grows',cue.operation(lambda:move_slice(3,4,n4),retains=('chart',)),.5),
                     ('larger_input',cue.operation(lambda:move_slice(4,6,n6),retains=('chart',)),.5),
                     ('fixed','The coefficients and degree stay fixed while N changes.')])
            cue.finish(hold_reason='Only the N slice moves. Both polynomial boundaries and coefficients remain fixed.')
            self.checkpoint('fixed-coefficients',{'chart':figure,'examples':examples})
        with director.beat('S04.B060'),AudioCueBudget(self,'S04.B060') as cue:
            cue.run([('same_size',cue.operation(lambda:Transform(figure,input_costs),retains=('chart',)),.5),
                     ('worst_case',cue.operation(lambda:AnimationGroup(Transform(figure,worst_figure),
                         Succession(FadeOut(examples,run_time=.2),InkWrite(worst,run_time=.3))),
                         retains=('chart','worst')), .5)])
            cue.finish(hold_reason='At the same fixed N, even the largest schematic cost stays at or below the ceiling. No benchmark samples are claimed.')
            self.checkpoint('worst-case-ceiling',{'chart':figure,'worst':worst})
