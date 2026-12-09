import scene_bootstrap  # noqa: F401
"""Audio-aligned adaptation of starters/examples/source_derivation.py.
Complete mathematical units and future source poses are prepared before playback.
"""
from manim import VGroup, Rectangle, MathTex, FadeOut, Succession, AnimationGroup, RIGHT, Wait
from templates import (LayoutTemplateScene, LayoutBlock, InkWrite, BeatDirector,
                       AudioCueBudget, source_equation, named_equation, EquationMorph)
from scene_library.templates.bounds import center, move_visible_center
from drawing import NotchedArrow
from scene_library.assembly.poses import PoseController,_fit,_frame_points,_move
from scene_library.parts.base import Part
from audio_parts import TimedCall
from style import Palette


def box(tex,x,y,width):
    frame=Rectangle(width=width,height=.9,color=Palette.TEXT,stroke_width=2.4)
    label=MathTex(tex,font_size=34,color=Palette.TEXT).move_to(frame)
    return VGroup(frame,label).move_to([x,y,0])


class Manim010Scene(LayoutTemplateScene):
    def construct(self):
        cy=self._content_center_y()
        question=named_equation([('sat',r'3\text{-SAT}'),('membership',r'\mathrel{\overset{?}{\in}}\mathrm P')],font_size=64)
        move_visible_center(question,[0,cy,0])
        assumption=named_equation([('sat',r'3\text{-SAT}'),('membership',r'\in\mathrm P')],font_size=48)
        move_visible_center(assumption,[3.65,cy,0])
        a=box(r'L\in\mathrm{NP}',-5.35,cy,1.8)
        b=box(r'3\text{-SAT}',-2.75,cy,2.0)
        c=box(r'\{\checkmark,\times\}',-.25,cy,1.6)
        ab=NotchedArrow(a.get_right(),b.get_left(),buff=.12)
        bc=NotchedArrow(b.get_right(),c.get_left(),buff=.12)
        pipeline=VGroup(a,ab,b,bc,c)
        final=named_equation([('premise',r'3\text{-SAT}\in\mathrm P'),('implies',r'\Longrightarrow'),('conclusion',r'\mathrm P=\mathrm{NP}')],font_size=64)
        move_visible_center(final,[0,cy,0])
        final_premise=final[0]
        conclusion=VGroup(final[1],final[2])
        self.prepare_layout([LayoutBlock('question',question)],placement='fixed',centered=['question'])
        self.prepare_layout([LayoutBlock('pipeline',pipeline,role='figure'),LayoutBlock('assumption',assumption)],placement='fixed',separate=[('pipeline','assumption')],min_gap=.65)
        self.prepare_layout([LayoutBlock('final',final)],placement='fixed',centered=['final'])
        scale,shift=_fit(_frame_points(assumption),_frame_points(final_premise))
        _move(assumption,scale,shift)
        current_final=VGroup(assumption,conclusion)
        self.prepare_layout([LayoutBlock('current-ink-final',current_final)],placement='fixed',centered=['current-ink-final'])
        _move(assumption,1/scale,(-shift[0]/scale,-shift[1]/scale))
        final_pose=PoseController(self,{'assumption':Part(assumption)},
            {'final':{'assumption':(scale,shift)}},{'assumption':(1.,(0.,0.))})
        d=BeatDirector(self,__file__)
        d.register('question',question)
        d.register('assumption',VGroup(assumption,final_premise))
        d.register('pipeline',pipeline)
        d.register('conclusion',conclusion)
        with d.beat('S10.B123'):
            with AudioCueBudget(self,'S10.B123') as cue:
                cue.run([('opening',cue.operation(lambda:InkWrite(question),retains=('question',)),.25)])
                cue.finish(hold_reason='아직 알려지지 않은 다항시간 소속 질문을 같은 식으로 읽는다')
                self.checkpoint('question-ready',{'question':question},centered=['question'])
        with d.beat('S10.B124'):
            with AudioCueBudget(self,'S10.B124') as cue:
                cue.run([
                    ('assume',cue.operation(lambda:EquationMorph(question,assumption,intent='generalize',preserve_target=True),retains=('assumption',)),.5),
                    ('route',cue.operation(lambda:InkWrite(pipeline),retains=('pipeline',)),.6),
                ])
                cue.finish(hold_reason='가정된 풀이기와 환원의 전체 경로가 다항시간이라는 원문을 읽는다')
                self.checkpoint('conditional-route',{'pipeline':pipeline,'assumption':assumption},separate=[('pipeline','assumption')],min_gap=.65)
        with d.beat('S10.B125'):
            with AudioCueBudget(self,'S10.B125') as cue:
                def form_implication():
                    final_pose.apply('final',['assumption'],seconds=.5,
                        added_animations=[Succession(FadeOut(pipeline,run_time=.2),Wait(run_time=.3))])
                    self.play(InkWrite(conclusion),run_time=.1)
                cue.run([('conclude',cue.operation(TimedCall(self,form_implication,(.5,.1)),retains=('conclusion',)))])
                cue.finish(hold_reason='P=NP는 왼쪽 전건 3-SAT∈P에 조건부인 결론으로 함께 읽는다')
                self.checkpoint('conditional-conclusion',{'final':current_final},centered=['final'])
        with d.beat('S10.B126'):
            with AudioCueBudget(self,'S10.B126') as cue:
                cue.run([('read','가정을 보존한 전체 함의식을 읽는 동안 유지한다')])
                cue.finish(hold_reason='하나의 가정된 빠른 풀이가 모든 NP 문제로 연결된다는 뜻을 읽는다')
                self.checkpoint('retained-implication',{'final':current_final},centered=['final'])
