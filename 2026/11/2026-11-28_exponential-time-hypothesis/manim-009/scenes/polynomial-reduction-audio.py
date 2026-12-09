import scene_bootstrap  # noqa: F401
"""source_derivation/central_evidence_followup starter adaptation.
The diagram is a declared reduction, not a proof by three sampled languages.
"""
import numpy as np
from manim import (VGroup,MathTex,Rectangle,Dot,VMobject,FadeIn,FadeOut,
                   UpdateFromAlphaFunc,MoveAlongPath,UP,DOWN,RIGHT,smooth)
from templates import (LayoutTemplateScene,LayoutBlock,source_equation,size_equation_states,
                       InkWrite,BeatDirector,AudioCueBudget,Emphasis)
from drawing import NotchedArrow
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.templates.bounds import center,move_visible_center
from scene_library.recipes.source_derivation import tagged_tex
from audio_parts import TimedCall
from style import Palette

def node(tex,position,width=2.6):
    box=Rectangle(width=width,height=.8,color=Palette.TEXT,stroke_width=2.5)
    label=MathTex(tex,font_size=36,color=Palette.TEXT).move_to(box)
    return VGroup(box,label).move_to(position)

class Manim009Scene(LayoutTemplateScene):
    def construct(self):
        d=BeatDirector(self,__file__);cy=self._content_center_y()
        sat=node(r'3\text{-SAT}',[3.2,cy,0])
        inputs=VGroup(*(node(r'L_'+str(i)+r'\in\mathrm{NP}',[-3.2,cy+dy,0]) for i,dy in enumerate((1.5,0,-1.5),1)))
        arrows=VGroup(*(NotchedArrow(x.get_right(),sat.get_left(),buff=.18) for x in inputs))
        diagram=VGroup(inputs,arrows,sat)
        self.prepare_layout([LayoutBlock('reduction',diagram,role='figure')],placement='fixed',centered=['reduction'])
        sat_delta=np.array([0,cy,0])-center(sat)
        sat.shift(sat_delta)
        self.prepare_layout([LayoutBlock('sat-opening',sat,role='figure')],placement='fixed',centered=['sat-opening'])
        # Shared PoseController owns the exact affine map. Native animation
        # factory permits a new-input entrance at the same first spoken instant.
        def introduce_inputs():
            shift=(-sat_delta[0],-sat_delta[1])
            moving=UpdateFromAlphaFunc(sat,PoseController._updater(1.,shift,sat.get_center()[:2]),
                                      suspend_mobject_updating=False,rate_func=smooth)
            return [moving,InkWrite(inputs)]
        equivalence=source_equation(r'x\in L\quad\Longleftrightarrow\quad f(x)\in3\text{-SAT}')
        timebound=source_equation(r'T_f(N)\le N^{O(1)}')
        sizebound=source_equation(r'|f(x)|\le N^{O(1)}')
        left,right=self._safe_x_bounds();bottom,top=self._content_y_bounds()
        size_equation_states([equivalence,timebound,sizebound],width=right-left,height=top-bottom)
        for name,m in [('equivalence',equivalence),('timebound',timebound)]:
            move_visible_center(m,[0,cy,0]);self.prepare_layout([LayoutBlock(name,m)],placement='fixed',centered=[name])
        # Real future size bound is prepared in its target stack before play.
        bound_stack=VGroup(timebound,sizebound).arrange(DOWN,buff=.6)
        move_visible_center(bound_stack,[0,cy,0])
        stack_shift=center(timebound)-np.array([0,cy,0])
        self.prepare_layout([LayoutBlock('two-bounds',bound_stack)],placement='fixed',centered=['two-bounds'])
        timebound.shift(-stack_shift)
        time_pose=PoseController(self,{'timebound':Part(timebound)},
            {'stack':{'timebound':(1.,tuple(stack_shift[:2]))}},{'timebound':(1.,(0.,0.))})
        pin=VGroup(*(node(r'L_'+str(i)+r'\in\mathrm{NP}',[-4.3,cy+dy,0],width=2.2) for i,dy in enumerate((1.4,0,-1.4),1)))
        psat=node(r'3\text{-SAT}',[0,cy,0],width=2.4)
        pout=node(r'\{\checkmark,\times\}',[4.2,cy,0],width=1.7)
        inc=VGroup(*(NotchedArrow(x.get_right(),psat.get_left(),buff=.18) for x in pin))
        solve=NotchedArrow(psat.get_right(),pout.get_left(),buff=.18)
        assumption=MathTex(r'3\text{-SAT}\in\mathrm P',font_size=30,color=Palette.RANGE_TEXT).next_to(solve,UP,buff=.35)
        pipeline_ink=VGroup(pin,inc,psat,solve,pout,assumption)
        move_visible_center(pipeline_ink,[0,cy,0])
        self.prepare_layout([LayoutBlock('pipeline',pipeline_ink,role='figure')],placement='fixed',centered=['pipeline'])
        token=Dot(pin[1].get_right()+RIGHT*.1,radius=.07,color=Palette.TEXT)
        arrival=psat.get_left()-RIGHT*.1
        path1=VMobject().set_points_as_corners([token.get_center(),arrival])
        path2=VMobject().set_points_as_corners([arrival,psat.get_left()+RIGHT*.2+DOWN*.27,
              psat.get_right()-RIGHT*.2+DOWN*.27,psat.get_right()+RIGHT*.1,pout.get_left()-RIGHT*.1])
        self.prepare_layout([LayoutBlock('input-token',token,role='figure',variants=(token.copy().move_to(arrival),token.copy().move_to(pout.get_left()-RIGHT*.1)))],placement='fixed')
        pipeline=VGroup(pipeline_ink,token)
        latex=r'\begin{aligned}3\text{-SAT}&\in\mathrm{NP}\\\forall L\in\mathrm{NP},\quad L&\le_p3\text{-SAT}\end{aligned}'
        tagged,_=tagged_tex(latex,(r'\in\mathrm{NP}',r'\le_p3\text{-SAT}'))
        definition=source_equation(tagged)
        size_equation_states([definition],width=right-left,height=top-bottom)
        move_visible_center(definition,[0,cy,0])
        self.prepare_layout([LayoutBlock('definition',definition)],placement='fixed',centered=['definition'])
        membership,universal=[r for r,u in definition._source_rows]
        for name,mob in [('sat',sat),('inputs',inputs),('arrows',arrows),('equivalence',equivalence),
             ('timebound',timebound),('sizebound',sizebound),('pipeline',pipeline),
             ('membership',membership),('universal',universal)]:d.register(name,mob)
        em=Emphasis(self);em.plan('s09-universal',universal,cue='S09.B111',kind='contrast',context=definition,
               reason='NP 소속 근거를 유지하며 모든NP의 환원이라는 완전성 근거만 선택한다')
        def replace(old,new):
            self.play(FadeOut(old),run_time=.2);self.play(InkWrite(new),run_time=.5)
        def check(name,vis):self.checkpoint(name,{'visible':vis},centered=['visible'])
        with d.beat('S09.B104'):
            with AudioCueBudget(self,'S09.B104') as cue:
                cue.run([('opening',cue.operation(lambda:InkWrite(sat),retains=('sat',)),.6)])
                cue.finish(hold_reason='다음 설명의 공통 문제3-SAT를 소개한다');check('sat',sat)
        with d.beat('S09.B105'):
            with AudioCueBudget(self,'S09.B105') as cue:
                cue.run([('opening',cue.operation(introduce_inputs,retains=('reduction',)),.5),
                         ('arrows',cue.operation(lambda:InkWrite(arrows),retains=('reduction',)),.5)])
                cue.finish(hold_reason='NP 문제들의 입력이 같은3-SAT로 변환되는 방향을 읽는다');check('all-np-to-sat',diagram)
        with d.beat('S09.B106'):
            with AudioCueBudget(self,'S09.B106') as cue:
                cue.run([('read','완성한 환원 방향을 유지한다'),
                  ('equiv',cue.operation(TimedCall(self,lambda:replace(diagram,equivalence),(.2,.5)),retires=('reduction',),retains=('equivalence',)))])
                cue.finish(hold_reason='예와아니오가 모두 보존되는 동치를 읽는다');check('yes-no-preserved',equivalence)
        with d.beat('S09.B107'):
            with AudioCueBudget(self,'S09.B107') as cue:
                cue.run([('read','답 여부가 보존되는 동치를 유지한다'),
                  ('time',cue.operation(TimedCall(self,lambda:replace(equivalence,timebound),(.2,.5)),retires=('equivalence',),retains=('bound',)))])
                cue.finish(hold_reason='변환 시간 자체의 다항 상계를 읽는다');check('time-bound',timebound)
        with d.beat('S09.B108'):
            with AudioCueBudget(self,'S09.B108') as cue:
                def append_size():
                    time_pose.apply('stack',['timebound'],seconds=.5)
                    self.play(InkWrite(sizebound),run_time=.6)
                cue.run([('read','이미 완성한 변환 시간 상계를 읽는다'),
                  ('size',cue.operation(TimedCall(self,append_size,(.5,.6)),retains=('bound',)))])
                cue.finish(hold_reason='시간 상계와 출력 전체 길이의 상계가 함께 다항식임을 읽는다');check('time-and-size',VGroup(timebound,sizebound))
        with d.beat('S09.B109'):
            with AudioCueBudget(self,'S09.B109') as cue:
                def add_solver():
                    self.play(FadeOut(timebound),FadeOut(sizebound),run_time=.2)
                    self.play(InkWrite(pipeline_ink),run_time=.8)
                def transfer_input():
                    self.play(FadeIn(token),run_time=.2);self.play(MoveAlongPath(token,path1),run_time=.6)
                def solve_input():
                    self.play(MoveAlongPath(token,path2),run_time=.6);self.play(FadeOut(token),run_time=.2)
                cue.run([('read','변환 시간과 크기의 두 상계를 유지한다'),
                  ('solver',cue.operation(TimedCall(self,add_solver,(.2,.8)),retires=('bound',),retains=('pipeline',))),
                  ('reduce',cue.operation(TimedCall(self,transfer_input,(.2,.6)),retains=('pipeline',))),
                  ('solve',cue.operation(TimedCall(self,solve_input,(.6,.2)),retains=('pipeline',)))])
                cue.finish(hold_reason='가정한3-SAT 다항 풀이기가 전체 NP문제의 경로에 연결됨을 읽는다');check('conditional-solver',pipeline_ink)
        with d.beat('S09.B110'):
            with AudioCueBudget(self,'S09.B110') as cue:
                cue.run([('read','가정이 붙은 공통 풀이 경로를 유지한다'),
                  ('complete',cue.operation(TimedCall(self,lambda:replace(pipeline_ink,definition),(.2,.5)),retires=('pipeline',),retains=('definition',)))])
                cue.finish(hold_reason='NP 소속과 모든NP로부터의 다항 환원이라는 두 성질을 함께 제시한다');check('definition',definition)
        with d.beat('S09.B111'):
            with AudioCueBudget(self,'S09.B111') as cue:
                cue.run([('read','완성한 두 성질을 유지한다'),('universal','모든NP의 환원 성질을 읽는다'),
                         cue.release('universal',em.clear_action())],emphasis={'universal':em.action('s09-universal')})
                cue.finish(hold_reason='새 계산을 만들지 않고 이미 완성한 보편 환원 성질을 설명한다');check('completeness-reason',definition)
