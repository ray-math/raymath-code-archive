import scene_bootstrap  # noqa: F401
"""Adapted from source_derivation.py: authored complete TeX owners, future
state preparation and checkpoints retained; actual selected WAV clock replaces
its estimated holds. No upstream audio or source content is changed.
"""
from manim import VGroup,FadeOut,FadeIn,Create,UpdateFromAlphaFunc,DOWN,MathTex
from templates import (LayoutTemplateScene,LayoutBlock,source_equation,InkWrite,
                       BeatDirector,AudioCueBudget,Emphasis)
from scene_library.templates.bounds import move_visible_center,center
from audio_parts import TimedCall


from manim import ORIGIN
from templates import named_equation,EquationMorph,size_equation_states
from scene_library.recipes.source_derivation import tagged_tex
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from theorem_content import THEOREM,PAPER_CENTER
from drawing import MathAxes,PointMark,ProjectionLines
from style import Palette

class Manim020Scene(LayoutTemplateScene):
    def construct(self):
        d=BeatDirector(self,__file__)
        # Author the repeated ink by its mathematical slot. A single CNF-wide
        # match lets the middle ell/j/or travel into a different literal slot.
        # Local term correspondence retains the prefix, first literal and both
        # disjunctions; the interior generalizes to dots and the last index to k.
        clause_head=r'F(x_1,\ldots,x_n)=\bigwedge_{j=1}^{m}('
        def clause_state(middle,last):
            return named_equation([
                ('cnf-head',clause_head),('first-literal',r'\ell_{j1}'),
                ('first-or',r'\lor'),('interior',middle),('last-or',r'\lor'),
                ('last-literal',last),('clause-close',')')],
                font_size=48,arg_separator='')
        params3=clause_state(r'\ell_{j2}',r'\ell_{j3}')
        paramsk=clause_state(r'\cdots',r'\ell_{jk}')
        literal=source_equation(r'\ell_{ji}\in\{x_1,\neg x_1,\ldots,x_n,\neg x_n\}',font_size=28)
        left,right=self._safe_x_bounds();bottom,top=self._content_y_bounds()
        size_equation_states([params3,paramsk],width=right-left,height=(top-bottom)*.5,preferred=48)
        block3=VGroup(params3,literal).arrange(DOWN,buff=.45)
        move_visible_center(block3,[0,self._content_center_y(),0])
        paramsk.move_to(params3)
        self.prepare_layout([LayoutBlock('parameter-states',block3,variants=(VGroup(paramsk,literal.copy()),))],placement='fixed')
        parameters=VGroup(params3,paramsk,literal)
        # Two complete mathematical factors in one MathTex owner; concatenation
        # is byte-for-byte the original display expression, no new align rows.
        theorem=named_equation([('polynomial',r'(n+m)^{O_k(1)}\,'),
                                ('exponential',r'2^{O_k\!\left(\frac{n\log\log n}{\sqrt{\log n}}\right)}.')],font_size=64,arg_separator='')
        polynomial,exponential=theorem[0],theorem[1]
        theorem.move_to(PAPER_CENTER)
        ratio1=named_equation([('ratio',r'\frac{\log\log n}{\sqrt{\log n}}')],font_size=64)
        ratio2=named_equation([('ratio',r'\frac{\log\log n}{\sqrt{\log n}}'),('limit',r'\longrightarrow0')],font_size=64)
        # PAPER_CENTER is the one shared 64pt outgoing/incoming pose.
        ratio2.next_to(theorem,DOWN,buff=.65)
        ratio1.move_to(ratio2)
        self.prepare_layout([LayoutBlock('final',VGroup(theorem,ratio2))],placement='fixed',centered=['final'])
        self.prepare_layout([LayoutBlock('ratio-future',ratio1)],placement='fixed')
        final_ratio_center=ratio2.get_center().copy()
        delta=self._content_center_y()-theorem.get_center()[1]
        theorem.shift([0,delta,0])
        self.prepare_layout([LayoutBlock('first-bound',theorem)],placement='fixed',centered=['first-bound'])
        pose=PoseController(self,{'theorem':Part(theorem)},
            {'final':{'theorem':(1.,(0.,0.))}},{'theorem':(1.,(0.,delta))})
        ratio=VGroup(ratio1,ratio2)
        # The explicit log₂ graph uses t=log₂log₂n, so r₂=t/2^(t/2).
        # loglogn itself is not claimed to tend to zero.
        fn=lambda t:t/(2**(t/2))
        axes=MathAxes(x_range=[0,21],y_range=[0,1.15],x_length=7.7,y_length=2.65,
                      x_ticks=[4,8,12,16,20],y_ticks=[.25,.5,1.])
        axes._declared_axis_symbols={'x':'t','y':'r_2'}
        axes._equal_units_required=False
        axes._scale_reason='Horizontal is t=log₂log₂n; vertical is the dimensionless ratio.'
        axes.refresh_display()
        curve=axes.plot(fn,x_range=[4,20],color=Palette.GRAPH_LINE)
        point=PointMark(axes,id='ratio-tail',xy=(4,fn(4)),marker='closed',color=Palette.GRAPH_LINE)
        guides=ProjectionLines(axes,point.xy)
        condition=MathTex(r't=\log_2\log_2 n\ge4,\qquad r_2(n)=\frac{t}{2^{t/2}}',font_size=30,color=Palette.RANGE_TEXT)
        chart=VGroup(axes,curve,point,guides)
        graph=VGroup(condition,chart).arrange(DOWN,buff=.28)
        graph_stage=VGroup(ratio1,graph).arrange(DOWN,buff=.35)
        move_visible_center(graph_stage,[0,self._content_center_y(),0])
        ratio2.move_to(ratio1)
        self.prepare_layout([LayoutBlock('ratio-graph',graph_stage,role='figure',
            variants=(VGroup(ratio2,graph),))],placement='fixed',centered=['ratio-graph'])
        ratio_shift=final_ratio_center-ratio2.get_center()
        ratio_pose=PoseController(self,{'ratio1':Part(ratio1),'ratio2':Part(ratio2)},
            {'graph':{'ratio1':(1.,(0.,0.)),'ratio2':(1.,(0.,0.))},
             'paper':{'ratio1':(1.,tuple(ratio_shift[:2])),'ratio2':(1.,tuple(ratio_shift[:2]))}},
            {'ratio1':(1.,(0.,0.)),'ratio2':(1.,(0.,0.))})
        for key,mob in [('parameters',parameters),('polynomial',polynomial),('exponential',exponential),('ratio',ratio),('graph',graph)]:d.register(key,mob)
        emexp=Emphasis(self)
        emexp.plan('s20-exp-focus',exponential,cue='S20.B186',kind='contrast',context=theorem,
                   reason='이미 완성된 원문 상계에서 뒤쪽 지수 인자를 읽는다.')
        empoly=Emphasis(self)
        empoly.plan('s20-poly-focus',polynomial,cue='S20.B188',kind='contrast',context=VGroup(theorem,ratio2),
                    reason='중복조건 정리 뒤 앞쪽 다항식 인자를 읽으며 전체 상계까지 포함한다.')
        def generalize():
            self.play(EquationMorph(params3,paramsk,intent='generalize',preserve_target=True),run_time=.5)
            self.remove(block3,params3,paramsk)
            self.add(literal,paramsk)
        with d.beat('S20.B184'):
            with AudioCueBudget(self,'S20.B184') as cue:
                cue.run([('opening',cue.operation(lambda:InkWrite(block3,lag_ratio=0),retains=('parameters',)),.5),
                         ('general',cue.operation(TimedCall(self,generalize,.5),retains=('parameters',)))])
                cue.finish(hold_reason='일반k리터럴 절을 완성한 뒤 원문의 고정k 일반화 설명을 읽는다.')
                self.checkpoint('general-k-clause',{'parameters':VGroup(paramsk,literal)},centered=['parameters'])
        def show_bound():
            self.play(FadeOut(VGroup(paramsk,literal)),run_time=.2)
            self.play(InkWrite(theorem,lag_ratio=0),run_time=.6)
        with d.beat('S20.B185'):
            with AudioCueBudget(self,'S20.B185') as cue:
                cue.run([('read_parameters','이미 완성된 일반CNF에서 n,m,k를 읽는다.'),
                         ('bound',cue.operation(TimedCall(self,show_bound,(.2,.6)),retires=('parameters',),retains=('bound',)))])
                cue.finish(hold_reason='원문 수식m5를 전체 제시한 뒤3-SAT의k=3인 경우를 설명한다.')
                self.checkpoint('source-bound-complete',{'theorem':theorem},centered=['theorem'])
        with d.beat('S20.B186'):
            with AudioCueBudget(self,'S20.B186') as cue:
                cue.run([('read','완성된 시간 상계 전체를 읽는다.'),('exponent',emexp.action('s20-exp-focus'))])
                cue.finish(hold_reason='선택한 지수 인자를 설명하는 원문 구절 동안 완성된 상계를 유지한다.')
                self.checkpoint('exponential-factor',{'theorem':theorem},centered=['theorem'])
        def show_ratio():
            emexp.clear_contrast()
            self.play(FadeOut(theorem),run_time=.2)
            self.play(InkWrite(ratio1),InkWrite(condition),*axes.entrance(),Create(curve),
                      FadeIn(point),Create(guides),run_time=.8)
        def follow_ratio():
            def update(group,alpha):
                # Stop the finite marker above y=0; the tail continues toward it.
                value=4+12*alpha
                point.set_coordinates((value,fn(value)))
                guides.xy=point.xy;guides.refresh_display()
            self.play(UpdateFromAlphaFunc(VGroup(point,guides),update),run_time=2.)
        def ratio_to_zero():
            self.play(EquationMorph(ratio1,ratio2,intent='generalize',preserve_target=True),run_time=.5)
            self.remove(ratio1,ratio2);self.add(ratio2)
        with d.beat('S20.B187'):
            with AudioCueBudget(self,'S20.B187') as cue:
                cue.run([('ratio',cue.operation(TimedCall(self,show_ratio,(.25,.2,.8)),retains=('ratio',))),
                         ('decrease',cue.operation(TimedCall(self,follow_ratio,2.),retains=('graph',))),
                         ('zero',cue.operation(TimedCall(self,ratio_to_zero,.5),retains=('ratio',)))])
                cue.finish(hold_reason='정확한 비율의 감소와0수렴을 중앙 그래프의 같은 곡선/점으로 읽는다. 유한 그래프 자체를 일반 극한의 증명으로 삼지 않는다.')
                self.checkpoint('ratio-tends-zero',{'full':VGroup(graph,ratio2)},centered=['full'])
        def restore_bound():
            self.play(FadeOut(graph),run_time=.2)
            pose.apply('final',[],seconds=.5)
            ratio_pose.apply('paper',['ratio2'],seconds=.5)
            self.play(FadeIn(theorem),run_time=.3)
        with d.beat('S20.B188'):
            with AudioCueBudget(self,'S20.B188') as cue:
                cue.run([('restore',cue.operation(TimedCall(self,restore_bound,(.2,.5,.3)),retains=('bound',))),
                         ('poly',empoly.action('s20-poly-focus'))])
                cue.finish(hold_reason='선택된 앞쪽 다항식 인자를 전체 계산량에 포함해 준지수적임을 설명한다.')
                self.checkpoint('polynomial-factor',{'full':VGroup(theorem,ratio2)},centered=['full'])
        with d.beat('S20.B189'):
            with AudioCueBudget(self,'S20.B189') as cue:
                cue.run([('read','현재 전체 상계를 읽는 결론 구절이다.'),('clear',empoly.clear_action())])
                cue.finish(hold_reason='새 상계와 기존 ETH 지수시간 장벽의 차이를 완성식으로 읽는다.')
                self.checkpoint('retained-complete-bound',{'full':VGroup(theorem,ratio2)},centered=['full'])
