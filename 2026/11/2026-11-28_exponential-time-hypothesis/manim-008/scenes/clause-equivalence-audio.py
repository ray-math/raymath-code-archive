import scene_bootstrap  # noqa: F401
"""Retain the Boolean rule and extend exact De Morgan/idempotence equalities."""
from manim import FadeOut
from templates import (LayoutTemplateScene,LayoutBlock,source_equation,named_equation,
    size_equation_states,InkWrite,EquationMorph,BeatDirector,AudioCueBudget,Emphasis)
from scene_library.templates.bounds import move_visible_center
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from audio_parts import TimedCall


class Manim008Scene(LayoutTemplateScene):
    def construct(self):
        cy=self._content_center_y();d=BeatDirector(self,__file__)
        clause=source_equation(r'(A\lor B\lor C)',font_size=48)
        formula=source_equation(r'\begin{aligned}&(A\lor B\lor C)\\\land&(\neg A\lor B\lor C)\\\land&(A\lor\neg B\lor C)\\\land&(A\lor B\lor\neg C)\end{aligned}\qquad3\text{-SAT}',font_size=48)
        notboth=named_equation([('notboth',r'\neg(A\land B)')],font_size=44)
        demorgan=named_equation([('notboth',r'\neg(A\land B)'),('eq1','='),('two',r'(\neg A\lor\neg B)')],font_size=44)
        chain=named_equation([('notboth',r'\neg(A\land B)'),('eq1','='),('two',r'(\neg A\lor\neg B)'),
            ('eq2','='),('open','('),('negA',r'\neg A'),('or1',r'\lor'),('B1',r'\neg B'),('or2',r'\lor'),('B2',r'\neg B'),('close',')')],font_size=44)
        size_equation_states([notboth,demorgan,chain],width=self._safe_x_bounds()[1]-self._safe_x_bounds()[0],height=5)
        objects={'clause':clause,'formula':formula,'notboth':notboth,'demorgan':demorgan,'chain':chain}
        for key,mob in objects.items():
            move_visible_center(mob,[0,cy,0]);self.prepare_layout([LayoutBlock(key,mob)],placement='fixed',centered=[key])
            d.register(key,mob)
        # Reserve the unchanged prefix at its next position before introducing
        # appended ink, so a growing equality never writes across moving glyphs.
        poses={}
        for key,source,target in [('notboth',notboth,demorgan),('demorgan',demorgan,chain)]:
            delta=target[0].get_center()-source[0].get_center()
            shifted=source.copy().shift(delta)
            self.prepare_layout([LayoutBlock(key+'-extended-pose',shifted)],placement='fixed')
            poses[key]={key:(1.,tuple(delta[:2]))}
        pose=PoseController(self,{'notboth':Part(notboth),'demorgan':Part(demorgan)},poses,
                            {'notboth':(1.,(0.,0.)),'demorgan':(1.,(0.,0.))})
        def extend(key,source,target):
            pose.apply(key,[key],seconds=.5)
            self.play(EquationMorph(source,target,intent='generalize',preserve_target=True),run_time=.5)
        duplicate=chain[9];d.register('duplicate',duplicate)
        em=Emphasis(self)
        em.plan('s08-duplicate',duplicate,cue='S08.B103',kind='contrast',context=chain,
                reason='드모르간의동치와별개로같은부정B반복이의미를바꾸지않는멱등법칙을읽는다')
        def replace(old,new):
            self.play(FadeOut(old),run_time=.2);self.play(InkWrite(new),run_time=.5)
        def checkpoint(name,mob):self.checkpoint(name,{'visible':mob},centered=['visible'])
        with d.beat('S08.B098'),AudioCueBudget(self,'S08.B098') as cue:
            cue.run([('opening',cue.operation(lambda:InkWrite(clause),retains=('clause',)),.7)])
            cue.finish(hold_reason='세 리터럴 한 절의 OR 구조를 읽는다');checkpoint('clause',clause)
        with d.beat('S08.B099'),AudioCueBudget(self,'S08.B099') as cue:
            cue.run([('read','앞의 절을 유지한다'),('all',cue.operation(TimedCall(self,lambda:replace(clause,formula),(.2,.5)),retires=('clause',),retains=('formula',)))])
            cue.finish(hold_reason='모든 절을 함께 만족하는 3-SAT 구조를 읽는다');checkpoint('all-clauses',formula)
        with d.beat('S08.B100'),AudioCueBudget(self,'S08.B100') as cue:
            cue.run([('read','다른 규칙도 같은 절 형식으로 나타낼 수 있음을 기존 구조와 함께 읽는다')]);cue.finish();checkpoint('expressiveness',formula)
        with d.beat('S08.B101'),AudioCueBudget(self,'S08.B101') as cue:
            cue.run([('read','원래 퍼즐 형식을 유지한다'),('rule',cue.operation(TimedCall(self,lambda:replace(formula,notboth),(.2,.5)),retires=('formula',),retains=('notboth',)))])
            cue.finish(hold_reason='동시 켜짐을 금지하는 정확한 부정식을 읽는다');checkpoint('not-both',notboth)
        with d.beat('S08.B102'),AudioCueBudget(self,'S08.B102') as cue:
            cue.run([('read','동시에 켜지 않는 원식을 지우지 않고 유지한다'),
                     ('two',cue.operation(TimedCall(self,lambda:extend('notboth',notboth,demorgan),(.5,.5)),replaces=('rule',)))])
            cue.finish(hold_reason='¬(A∧B)=(¬A∨¬B)를 등호로 직접 이어 같은 조건임을 읽는다');checkpoint('de-morgan-equality',demorgan)
        with d.beat('S08.B103'),AudioCueBudget(self,'S08.B103') as cue:
            cue.run([('duplicate',cue.operation(TimedCall(self,lambda:extend('demorgan',demorgan,chain),(.5,.5)),retains=('rule',))),
                     ('read','완성된 세 항목의 절을 읽는다'),('same','같은항목반복은의미를바꾸지않는다'),
                     cue.release('same',em.clear_action())],emphasis={'same':em.action('s08-duplicate')})
            cue.finish(hold_reason='원식·드모르간 등식·반복 리터럴의 같은 의미를 한 화면에 남긴다');checkpoint('retained-equality-chain',chain)
