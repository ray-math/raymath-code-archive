import scene_bootstrap  # noqa: F401
"""Supplied ON/ON/OFF certificate, followed by all four original clause checks."""
import numpy as np
from manim import VGroup,MathTex,FadeIn,AnimationGroup,LaggedStart,DOWN
from templates import LayoutTemplateScene,LayoutBlock,BeatDirector,AudioCueBudget,source_equation,InkWrite,Emphasis,StyleBinding
from scene_library.recipes.source_derivation import tagged_tex
from scene_library.templates.bounds import center,move_visible_center
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from style import Palette
from bulb_part import Bulb
from audio_parts import TimedCall
SOURCE=r'\begin{aligned}(A\lor B\lor C)\\(\neg A\lor B\lor C)\\(A\lor\neg B\lor C)\\(A\lor B\lor\neg C)\end{aligned}'
TRUTHS=((True,True,False),(False,True,False),(True,False,False),(True,True,True))

class Manim025Scene(LayoutTemplateScene):
    def construct(self):
        cy=self._content_center_y()
        lamps=VGroup(*(Bulb(on=v,canvas_height=1.5) for v in (True,True,False))).arrange([1,0,0],buff=.35)
        labels=VGroup(*(MathTex(c,font_size=36,color=Palette.TEXT).next_to(l,DOWN,buff=.17) for c,l in zip('ABC',lamps)))
        bulbs=VGroup(lamps,labels)
        tagged,_=tagged_tex(SOURCE,(r'\neg A',r'\neg B',r'\neg C','A','B','C'))
        clauses=source_equation(tagged,font_size=44)
        rows=[r for r,_ in clauses._source_rows]
        units=[[u for _,u in us] for _,us in clauses._source_rows]
        checks=VGroup(*(MathTex(r'\checkmark',font_size=44,color=Palette.CORRECT).next_to(row,[1,0,0],buff=.35) for row in rows))
        lower=VGroup(clauses,checks)
        stack=VGroup(bulbs,lower).arrange(DOWN,buff=.45)
        move_visible_center(stack,[0,cy,0])
        self.prepare_layout([LayoutBlock('certificate-verification',stack,role='figure')],placement='fixed',centered=['certificate-verification'],style_bindings=[StyleBinding('source',clauses,'TEXT'),StyleBinding('all-passed',checks,'CORRECT')])
        pulse=checks.copy().scale(1.12)
        self.prepare_layout([LayoutBlock('pulse-envelope',pulse,preferred_font_size=49.28)],placement='fixed')
        on_shift=np.array([0,cy,0])-center(bulbs)
        off=bulbs.copy()
        for lamp in off[0]:lamp.set_state(False)
        off_shift=np.array([0,cy,0])-center(off)
        pose=PoseController(self,{'bulbs':Part(bulbs)},
            {'on-center':{'bulbs':(1.,tuple(on_shift[:2]))},'verification':{'bulbs':(1.,(0.,0.))}},
            {'bulbs':(1.,tuple(off_shift[:2]))})
        for lamp in lamps:lamp.set_state(False)
        bulbs.shift(off_shift)
        director=BeatDirector(self,__file__)
        for name,mob in [('bulbs',bulbs),('off_C',lamps[2]),('clauses',clauses),('checks',checks)]:director.register(name,mob)
        em=Emphasis(self)
        em.plan('s25-off-C',lamps[2],cue='S25.B068',kind='contrast',context=bulbs,reason='씨를끄는발화에서켜진A/B와다른회색C상태를선택해읽는다')
        em.plan('s25-all-verified',checks,cue='S25.B069',kind='pulse',reason='네조건검사가모두끝난뒤빠른검증이라는발화에서참인결과를읽는다')
        def switch_on():pose.apply('on-center',['bulbs'],seconds=.5,added_animations=[*lamps[0].state_animations(True),*lamps[1].state_animations(True)])
        def receive_certificate():
            pose.apply('verification',['bulbs'],seconds=.5)
            self.play(InkWrite(clauses,lag_ratio=0),run_time=.3)
        def verify():
            per_row=[]
            for row_units,truths,check in zip(units,TRUTHS,checks):
                per_row.append(AnimationGroup(*[u.animate.set_color(Palette.CORRECT if truth else Palette.ERROR) for u,truth in zip(row_units,truths)],InkWrite(check),run_time=.5))
            # Every row has a .5s evaluation; staggered starts keep the four
            # checks inside the measured plural 'conditions/substitute' phrase.
            return LaggedStart(*per_row,lag_ratio=1/3,run_time=1.)
        with director.beat('S25.B068'),AudioCueBudget(self,'S25.B068') as cue:
            op=cue.operation
            cue.run([('opening',op(lambda:FadeIn(bulbs),retains=('bulbs',)),.3),
                     ('on',op(TimedCall(self,switch_on,.5),retains=('bulbs',))),
                     ('off',em.action('s25-off-C')),
                     cue.release('off',em.clear_action(),reason='C가꺼진상태를읽은뒤같은증거전체를본래색으로복원')])
            cue.finish(hold_reason='A/BON·COFF라는실제전구상태가이미찾은정답증거임을읽는다')
            self.checkpoint('given-certificate',{'bulbs':bulbs},centered=['bulbs'])
        with director.beat('S25.B069'),AudioCueBudget(self,'S25.B069') as cue:
            op=cue.operation
            cue.run([('given',op(TimedCall(self,receive_certificate,(.5,.3)),retains=('clauses',))),
                     ('verify',op(verify,retains=('clauses',)),1.),
                     ('verified',em.action('s25-all-verified'))])
            cue.finish(hold_reason='직접답을탐색하지않아도주어진증거로네조건을확인할수있다는원문결론을읽는다')
            self.checkpoint('verified-certificate',{'verification':VGroup(bulbs,clauses,checks)},centered=['verification'])
