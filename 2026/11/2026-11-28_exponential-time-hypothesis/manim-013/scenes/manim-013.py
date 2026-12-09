import scene_bootstrap  # noqa: F401
"""Source-derivation starter adapted to measured original selected speech."""
from manim import VGroup,MathTex,FadeOut,Succession,Transform,DOWN,UP,Create,UpdateFromAlphaFunc
from templates import (LayoutTemplateScene,LayoutBlock,source_equation,size_equation_states,
                       InkWrite,BeatDirector,AudioCueBudget,Emphasis)
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.templates.bounds import center,move_visible_center
from audio_parts import TimedCall
from style import Palette
import numpy as np

def fitted(scene,mob):
    left,right=scene._safe_x_bounds();bottom,top=scene._content_y_bounds()
    size_equation_states([mob],width=right-left,height=top-bottom)
    move_visible_center(mob,[0,scene._content_center_y(),0])
    scene.prepare_layout([LayoutBlock('state',mob)],placement='fixed',centered=['state'])


class Manim013Scene(LayoutTemplateScene):
    def construct(self):
        d=BeatDirector(self,__file__)
        c=source_equation(r'(A\lor B\lor C)');fitted(self,c)
        duplicates=VGroup(c.copy().shift(UP*1.25),c.copy().shift(DOWN*1.25))
        dedup=VGroup(c,*duplicates)
        self.prepare_layout([LayoutBlock('duplicates',dedup)],placement='fixed',centered=['duplicates'])
        slots=source_equation(r'\boxed{2n}\ \boxed{2n}\ \boxed{2n}',font_size=64)
        cb=source_equation(r"m'\le(2n)^3",font_size=64)
        lb=source_equation(r"N'\le n^{O(1)}",font_size=64)
        complete=VGroup(slots,cb,lb).arrange(DOWN,buff=.45)
        move_visible_center(complete,[0,self._content_center_y(),0])
        self.prepare_layout([LayoutBlock('complete',complete)],placement='fixed',centered=['complete'])
        names=('slots','clause_bound','length_bound');parts=dict(zip(names,map(Part,(slots,cb,lb))))
        offsets=[self._content_center_y()-center(VGroup(*[slots,cb,lb][:i]))[1] for i in (1,2,3)]
        poses={str(i):{name:(1.,(0.,off)) for name in names} for i,off in enumerate(offsets)}
        complete.shift([0,offsets[0],0]);pose=PoseController(self,parts,poses,dict(poses['0']))
        transfer=source_equation(r"\begin{aligned}N'&\le n^{O(1)}\\T(N')&\le(N')^{O(1)}\le n^{O(1)}\end{aligned}");fitted(self,transfer)
        prep=source_equation(r"\begin{gathered}N\longrightarrow N'\le n^{O(1)}\\T_{\mathrm{prep}}(N)\le N^{O(1)}\end{gathered}");fitted(self,prep)
        for key,mob in [('dedup',dedup),('slots',slots),('clause_bound',cb),('length_bound',lb),('transfer',transfer),('preparation',prep)]:d.register(key,mob)
        with d.beat('S13.B141'):
            with AudioCueBudget(self,'S13.B141') as cue:
                def merge():
                    self.play(*(Transform(x,c.copy()) for x in duplicates),run_time=.5)
                    self.remove(*duplicates);dedup.remove(*duplicates)
                    self.remove(dedup);self.add(c)
                cue.run([('open',cue.operation(lambda:InkWrite(dedup),retains=('dedup',)),.5),
                         ('merge',cue.operation(TimedCall(self,merge,.5),retains=('dedup',)))]);cue.finish(hold_reason='동일한조건은한번만남겨도답이같다는설명을읽는다')
            self.checkpoint('s141',{'visible':c},centered=['visible'])
        with d.beat('S13.B142'):
            with AudioCueBudget(self,'S13.B142') as cue:
                def append_cb():
                    pose.apply('1',['slots'],seconds=.5)
                    self.play(InkWrite(cb),run_time=.5)
                def append_lb():
                    pose.apply('2',['slots','clause_bound'],seconds=.5)
                    self.play(InkWrite(lb),run_time=.5)
                cue.run([('slots',cue.operation(lambda:Succession(FadeOut(c,run_time=.2),InkWrite(slots,run_time=.4)),retains=('bound',)),.6),
                         ('count',cue.operation(TimedCall(self,append_cb,(.5,.5)),retains=('bound',))),
                         ('length',cue.operation(TimedCall(self,append_lb,(.5,.5)),retains=('bound',)))]);cue.finish(hold_reason='세슬롯선택수와정리된입력의부호화길이를설명한다')
            self.checkpoint('s142',{'visible':VGroup(slots,cb,lb)},centered=['visible'])
        with d.beat('S13.B143'):
            with AudioCueBudget(self,'S13.B143') as cue:
                cue.run([('transfer',cue.operation(lambda:Succession(FadeOut(VGroup(slots,cb,lb),run_time=.2),InkWrite(transfer,run_time=.5)),retains=('transfer',)),.7)]);cue.finish(hold_reason='N′에대한다항풀이를n기준으로대입한같은두행을읽는다')
            self.checkpoint('s143',{'visible':transfer},centered=['visible'])
        with d.beat('S13.B144'):
            with AudioCueBudget(self,'S13.B144') as cue:
                cue.run([('prep',cue.operation(lambda:Succession(FadeOut(transfer,run_time=.2),InkWrite(prep,run_time=.5)),retains=('preparation',)),.7)]);cue.finish(hold_reason='원래N의준비시간과정리된N′를구별하는완성식을유지')
            self.checkpoint('s144',{'visible':prep},centered=['visible'])
