import scene_bootstrap  # noqa: F401
"""Exact two-row source-derivation starter, scheduled by selected original WAVs."""
from math import ceil
from manim import VGroup, FadeOut, FadeIn, Succession, AnimationGroup, DOWN, MathTex, Dot, Line, Create, UpdateFromAlphaFunc
from templates import (LayoutTemplateScene,LayoutBlock,InkWrite,BeatDirector,AudioCueBudget,
                       source_equation,named_equation,EquationMorph,size_equation_states)
from scene_library.templates.bounds import center,move_visible_center
from scene_library.recipes.source_derivation import tagged_tex,copy_row_animations
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from audio_parts import TimedCall
from style import Palette,ColorRoles
from drawing import MathAxes

SOURCE=r'\begin{aligned} 2^{\frac{(n+2)}{2}} &=2^{\frac{n}{2}+1}\\ &=2\times2^{\frac{n}{2}}. \end{aligned}'


def growth_state(figure,n):
    state=figure.copy();ax=state.axis
    state.point.move_to(ax.c2p(n,2**(n/2)))
    state.guide.put_start_and_end_on(ax.c2p(n,0),ax.c2p(n,2**(n/2)))
    return state

class Manim012Scene(LayoutTemplateScene):
    def construct(self):
        cy=self._content_center_y();left,right=self._safe_x_bounds();bottom,top=self._content_y_bounds()
        first=named_equation([('bruteforce',r'2^n')],font_size=64)
        comparison=named_equation([('bruteforce',r'2^n'),('arrow',r'\longrightarrow'),('improved',r'2^{\frac n2}')],font_size=64)
        example=named_equation([('bruteforce',r'2^{100}'),('arrow',r'\longrightarrow'),('improved',r'2^{50}')],font_size=64)
        n100=source_equation('n=100',font_size=36)
        for mob in (first,comparison):move_visible_center(mob,[0,cy,0])
        example_block=VGroup(n100,example).arrange(DOWN,buff=.4);move_visible_center(example_block,[0,cy,0])
        tagged,_=tagged_tex(SOURCE,(r'2^{\frac{(n+2)}{2}}',r'2^{\frac{n}{2}+1}',r'2\times2^{\frac{n}{2}}.'))
        block=source_equation(tagged)
        size_equation_states([block],width=right-left,height=top-bottom)
        move_visible_center(block,[0,cy,0]);rows,unit_rows=zip(*block._source_rows)
        delta=cy-center(rows[0])[1]
        self.prepare_layout([LayoutBlock('comparison',first,variants=(comparison,))],placement='fixed',centered=['comparison'])
        self.prepare_layout([LayoutBlock('example',example_block)],placement='fixed',centered=['example'])
        self.prepare_layout([LayoutBlock('source',block)],placement='fixed',centered=['source'])
        block.shift([0,delta,0])
        pose=PoseController(self,{'row1':Part(rows[0]),'row2':Part(rows[1])},
                            {'complete':{'row1':(1.,(0.,0.)),'row2':(1.,(0.,0.))}},
                            {'row1':(1.,(0.,delta)),'row2':(1.,(0.,delta))})
        base=source_equation(r'2^{\frac n2}=(\sqrt2)^n',font_size=64)
        barrier_rate=source_equation(r'2^{cn}',font_size=64)
        barrier_cond=source_equation(r'\exists c>0',font_size=36,color=Palette.RANGE_TEXT)
        eth=source_equation(r'\mathrm{ETH}',font_size=36,color=Palette.RANGE_TEXT)
        barrier=VGroup(eth,barrier_rate,barrier_cond).arrange(DOWN,buff=.38)
        for name,mob in [('base',base),('barrier',barrier)]:
            move_visible_center(mob,[0,cy,0]);self.prepare_layout([LayoutBlock(name,mob)],placement='fixed',centered=[name])
        # This is the already introduced c=1/2 example, not an assertion that
        # ETH gives the exact running time of a particular algorithm.
        axis=MathAxes(x_range=[0,8.6],y_range=[0,18],x_length=8.4,y_length=3.8,
                      x_ticks=[2,4,6,8],y_ticks=[2,4,8,16])
        axis._declared_axis_symbols={'x':'n','y':r'2^{n/2}'}
        axis._equal_units_required=False
        axis._scale_reason='Variable count and the displayed exponential value are different quantities.'
        axis.refresh_display()
        curve=axis.plot(lambda n:2**(n/2),x_range=[0,8],color=Palette.BLUE)
        point=Dot(axis.c2p(2,2),radius=.075,color=Palette.BLUE)
        guide=Line(axis.c2p(2,0),axis.c2p(2,2),color=Palette.GUIDE,stroke_width=2)
        function=MathTex(r'2^{\frac n2}=(\sqrt2)^n',font_size=48,color=Palette.BLUE)
        chart=VGroup(axis,curve,guide,point)
        function.next_to(chart,DOWN,buff=.5)
        growth=VGroup(chart,function)
        growth.axis=axis;growth.curve=curve;growth.point=point;growth.guide=guide;growth.function=function
        move_visible_center(growth,[0,cy,0])
        future=[growth_state(growth,n) for n in (4,6,8)]
        targets={'curve':curve,'point':point,'function':function,'dependent_symbol':axis.label_roles['y']}
        for n,state in zip((4,6,8),future):
            targets.update({f'n{n}curve':state.curve,f'n{n}point':state.point,f'n{n}function':state.function,
                            f'n{n}dependent_symbol':state.axis.label_roles['y']})
        self.color_roles=ColorRoles({'exp':Palette.BLUE},contracts={
            'exp':{'meaning':'the same 2^(n/2) function, its curve and exact sampled point',
                   'targets':list(targets),'phases':['growth']}})
        self.prepare_layout([LayoutBlock('growth',growth,role='figure',variants=tuple(future))],
                            placement='fixed',centered=['growth'],
                            style_bindings=self.color_roles.bindings('growth',targets))
        comparison_shift=center(comparison[0])-center(first)
        comparison_pose=PoseController(self,{'first':Part(first)},
            {'space':{'first':(1.,tuple(comparison_shift[:2]))}},{'first':(1.,(0.,0.))})
        d=BeatDirector(self,__file__)
        for name,mob in [('comparison',VGroup(first,comparison)),('example',example_block),('row1',rows[0]),('row2',rows[1]),('base',base),('barrier',barrier),('growth',growth)]:d.register(name,mob)
        with d.beat('S12.B133'):
            with AudioCueBudget(self,'S12.B133') as cue:
                cue.run([('opening',cue.operation(lambda:InkWrite(first),retains=('comparison',)),.4),
                         ('space',cue.operation(TimedCall(self,lambda:comparison_pose.apply('space',['first'],seconds=.5),.5),retains=('comparison',))),
                         ('improve',cue.operation(lambda:InkWrite(VGroup(comparison[1],comparison[2])),retains=('comparison',)),.5)])
                self.remove(first)
                self.add(comparison[0])
                cue.finish(hold_reason='전수검사보다 개선된 가정의 두 성장률을 읽는다')
                self.checkpoint('improvement',{'comparison':comparison},centered=['comparison'])
        with d.beat('S12.B134'):
            with AudioCueBudget(self,'S12.B134') as cue:
                cue.run([('input',cue.operation(lambda:InkWrite(n100),retains=('example',)),.25),
                         ('values',cue.operation(lambda:EquationMorph(comparison,example,intent='generalize',preserve_target=True),retains=('example',)),.5)])
                cue.finish(hold_reason='n=100에서 두 함수의 값 2^100과2^50을 함께 비교한다')
                self.checkpoint('n100',{'example':example_block},centered=['example'])
        with d.beat('S12.B135'):
            with AudioCueBudget(self,'S12.B135') as cue:
                def first_row():return Succession(FadeOut(example_block,run_time=.2),InkWrite(rows[0],run_time=.6))
                def second_row():
                    pose.apply('complete',['row1'],seconds=.5)
                    animations,ghosts,targets=copy_row_animations(rows[0],rows[1],unit_rows[0],unit_rows[1])
                    with d.annotation(rows[0],ghosts):
                        self.play(*animations,run_time=.5)
                        self.remove(ghosts,*ghosts.submobjects,*targets,rows[1]);self.add(rows[1])
                cue.run([('increment',cue.operation(first_row,retains=('row1',)),.8),
                         ('double',cue.operation(TimedCall(self,second_row,(.5,.5)),retains=('row1','row2')))])
                cue.finish(hold_reason='n+2에서 두 배라는 원문 두 행을 읽는다')
                self.checkpoint('source-double',{'source':block},centered=['source'])
        with d.beat('S12.B136'):
            with AudioCueBudget(self,'S12.B136') as cue:
                cue.run([('fixed',cue.operation(lambda:Succession(FadeOut(VGroup(*rows),run_time=.2),InkWrite(base,run_time=.5)),retains=('base',)),.7)])
                cue.finish(hold_reason='2^(n/2)와(sqrt2)^n의 같은 지수 증가를 읽는다')
                self.checkpoint('fixed-base',{'base':base},centered=['base'])
        with d.beat('S12.B137'):
            with AudioCueBudget(self,'S12.B137') as cue:
                cue.run([('read','고정된 양의 밑이라는 앞 식을 유지한다')]);cue.finish(hold_reason='ETH가 짚는 지점을 현재의 고정 밑 식으로 읽는다')
                self.checkpoint('fixed-base-retained',{'base':base},centered=['base'])
        with d.beat('S12.B138'):
            with AudioCueBudget(self,'S12.B138') as cue:
                cue.run([('barrier',cue.operation(lambda:Succession(FadeOut(base,run_time=.2),InkWrite(barrier,run_time=.6)),retains=('barrier',)),.8)])
                cue.finish(hold_reason='어떤 고정 양수 c의 성장률을 예상한 최악 입력 가설을 읽으며 정확 실행시간 등식은 표시하지 않는다')
                self.checkpoint('eth-rate',{'barrier':barrier},centered=['barrier'])
        with d.beat('S12.B139'):
            with AudioCueBudget(self,'S12.B139') as cue:
                def graph_entrance():
                    return Succession(FadeOut(barrier,run_time=.2),
                        AnimationGroup(*axis.entrance(),run_time=.4),
                        AnimationGroup(Create(curve),InkWrite(function),FadeIn(VGroup(guide,point)),run_time=.4))
                def exact_growth():
                    for old,new in ((2,4),(4,6),(6,8)):
                        def position(alpha,a=old,b=new):
                            n=a+(b-a)*alpha
                            return axis.c2p(n,2**(n/2))
                        def vertical(mob,alpha,a=old,b=new):
                            n=a+(b-a)*alpha
                            mob.put_start_and_end_on(axis.c2p(n,0),axis.c2p(n,2**(n/2)))
                        self.play(UpdateFromAlphaFunc(point,lambda mob,alpha,pos=position:mob.move_to(pos(alpha))),
                                  UpdateFromAlphaFunc(guide,vertical),run_time=1.)
                cue.run([('graph',cue.operation(graph_entrance,retains=('growth',)),1.),
                         ('increase',cue.operation(TimedCall(self,exact_growth,(1.,1.,1.)),retains=('growth',)))])
                cue.finish(hold_reason='이전두행의 n+2마다두배라는관계가중앙의같은지수곡선과정확한표본점으로남는다')
                self.checkpoint('exponential-growth',{'growth':growth},centered=['growth'])
