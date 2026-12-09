import scene_bootstrap  # noqa: F401
"""Adapted from source_derivation.py; original two physical source rows."""
import numpy as np
from manim import VGroup,Rectangle,Square,MathTex,FadeOut
from templates import (LayoutTemplateScene,LayoutBlock,source_equation,size_equation_states,
                       InkWrite,BeatDirector,AudioCueBudget)
from scene_library.recipes.source_derivation import tagged_tex,copy_row_animations
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.templates.bounds import center,move_visible_center
from scene_library.screens import CenterFigureToSplit
from drawing import NotchedArrow
from style import Palette
from audio_parts import TimedCall

SOURCE=r'\begin{aligned}2^{\sqrt{n}}&=2^{\sqrt{N^2}}\\&=2^N.\end{aligned}'
UNITS=(r'2^{\sqrt{n}}',r'2^{\sqrt{N^2}}',r'2^N.')

class Manim023Scene(LayoutTemplateScene):
    def construct(self):
        box=Rectangle(width=1.,height=1.4,color=Palette.TEXT)
        label=MathTex('N',font_size=40,color=Palette.TEXT).move_to(box)
        source=VGroup(box,label)
        cells=VGroup(*(Square(side_length=.45,color=Palette.TEXT) for _ in range(4))).arrange_in_grid(rows=2,cols=2,buff=.18)
        dots=MathTex(r'\cdots',font_size=36,color=Palette.TEXT).next_to(cells,[0,-1,0],buff=.2)
        n=MathTex('n',font_size=40,color=Palette.TEXT).next_to(cells,[0,1,0],buff=.3)
        target=VGroup(cells,dots,n).next_to(source,[1,0,0],buff=2.)
        arrow=NotchedArrow(source.get_right(),target.get_left(),buff=.25)
        mapping=VGroup(source,arrow,target)
        substitution=source_equation(r'n=N^2')
        destination=CenterFigureToSplit().prepare(self,mapping,substitution)
        mapping_pose=PoseController(self,{'mapping':Part(mapping)},
            {'split':{'mapping':destination._screen_pose}},{'mapping':(1.,(0.,0.))})
        tagged,_=tagged_tex(SOURCE,UNITS);block=source_equation(tagged)
        left,right=self._safe_x_bounds();bottom,top=self._content_y_bounds()
        size_equation_states([block],width=right-left,height=top-bottom)
        move_visible_center(block,[0,self._content_center_y(),0])
        self.prepare_layout([LayoutBlock('source',block)],placement='fixed',centered=['source'])
        physical,unit_rows=zip(*block._source_rows)
        lhs=unit_rows[0][0][1];ink={id(m) for m in lhs.family_members_with_points()}
        rhs=VGroup(*(m for m in physical[0].family_members_with_points() if id(m) not in ink))
        last=physical[1];units={'row1':lhs,'row2':rhs,'row3':last};poses={}
        for i,names in enumerate((('row1',),('row1','row2'),('row1','row2','row3'))):
            delta=np.array([0,self._content_center_y(),0])-center(VGroup(*(units[n] for n in names)))
            poses[str(i)]={n:(1.,tuple(delta[:2])) for n in names}
        first=poses['0']['row1'][1];block.shift([*first,0])
        calculation_pose=PoseController(self,{n:Part(m) for n,m in units.items()},poses,
                                        {n:(1.,first) for n in units})
        director=BeatDirector(self,__file__)
        for name,mob in [('mapping',mapping),('substitution',substitution),*units.items()]:director.register(name,mob)
        def quadratic():
            mapping_pose.apply('split',['mapping'],seconds=.5)
            self.play(InkWrite(substitution),run_time=.4)
        def function():
            self.play(FadeOut(mapping),FadeOut(substitution),run_time=.2)
            self.play(InkWrite(lhs),run_time=.5)
        def replace_variable():
            calculation_pose.apply('1',['row1'],seconds=.5)
            self.play(InkWrite(rhs),run_time=.5)
        def simplify():
            calculation_pose.apply('2',['row1','row2'],seconds=.5)
            animations,ghosts,targets=copy_row_animations(physical[0],last,unit_rows[0],unit_rows[1])
            with director.annotation(rhs,ghosts):
                self.play(*animations,run_time=.5)
                self.remove(ghosts,*ghosts.submobjects,*targets,last)
                self.add(last)
        for sid in (206,207,208,209):
            bid=f'S23.B{sid:03d}'
            with director.beat(bid):
                with AudioCueBudget(self,bid,min_reading=.2) as cue:
                    op=cue.operation
                    if sid==206:
                        cue.run([('opening',op(lambda:InkWrite(mapping),retains=('mapping',)),.6),
                                 ('quadratic',op(TimedCall(self,quadratic,(.5,.4)),retains=('substitution',)))])
                    elif sid==207:
                        cue.run([('function',op(TimedCall(self,function,(.2,.5)),retains=('row1',)))])
                    elif sid==208:
                        cue.run([('substitute',op(TimedCall(self,replace_variable,(.5,.5)),retains=('row2',))),
                                 ('simplify',op(TimedCall(self,simplify,(.5,.5)),retains=('row3',)))])
                    else:cue.run([('read','원래 N 기준에서는 지수시간이 된 완성 대입식을 읽는다')])
                    cue.result_ready();cue.finish(hold_reason='현재 원문은 N과n의 기준 차이 및 완성한 원문 대입식을 설명한다')
                if sid==206:self.checkpoint('quadratic-size',{'mapping':mapping,'substitution':substitution},separate=[('mapping','substitution')],min_gap=.5,gap_spacing='occupied')
                else:self.checkpoint(f'sentence-{sid}',{'calculation':lhs if sid==207 else VGroup(lhs,rhs,last)},centered=['calculation'])
