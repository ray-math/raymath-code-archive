import scene_bootstrap  # noqa: F401
"""User revision of source_derivation: supplied state, real checks, large 3m."""
import numpy as np
from manim import VGroup, MathTex, Dot, FadeIn, FadeOut, Brace, LEFT, UP, Succession, AnimationGroup
from templates import (LayoutTemplateScene,LayoutBlock,BeatDirector,AudioCueBudget,
    source_equation,named_equation,EquationMorph,InkWrite,Emphasis,StyleBinding,size_equation_states)
from scene_library.recipes.source_derivation import tagged_tex
from scene_library.templates.bounds import center,move_visible_center
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from style import Palette
from bulb_part import Bulb
from audio_parts import TimedCall
SOURCE=r'\begin{aligned}(A\lor B\lor C)\\(\neg A\lor B\lor C)\\(A\lor\neg B\lor C)\\(A\lor B\lor\neg C)\end{aligned}'

class Manim005Scene(LayoutTemplateScene):
    def construct(self):
        cy=self._content_center_y()
        lamps=VGroup(*(Bulb(on=v,canvas_height=1.45) for v in (True,True,False))).arrange([1,0,0],buff=.3)
        labels=VGroup(*(MathTex(c,font_size=36,color=Palette.TEXT).next_to(l,[0,-1,0],buff=.18) for c,l in zip('ABC',lamps)))
        bulbs=VGroup(lamps,labels)
        tagged,_=tagged_tex(SOURCE,(r'\neg A',r'\neg B',r'\neg C','A','B','C'))
        clauses=source_equation(tagged,font_size=44)
        rows=[r for r,_ in clauses._source_rows]
        first=clauses._source_rows[0][1][0][1]
        count4=named_equation([('three','3'),('rows',r'\times4'),('value','=12')],font_size=72)
        count8=named_equation([('three','3'),('rows',r'\times8'),('value','=24')],font_size=72)
        general=named_equation([('three','3'),('rows','m')],font_size=104)
        rows8=VGroup(*(VGroup(*(Dot([(j-1)*.65,(3.5-i)*.42,0],radius=.075,color=Palette.TEXT) for j in range(3))) for i in range(8)))
        size_equation_states([count4,count8],width=5.25,height=4,preferred=72)
        size_equation_states([general],width=10.5,height=4,preferred=104)
        count_font=float(count4.font_size)
        move_visible_center(bulbs,[3.,cy,0]);move_visible_center(clauses,[-3.05,cy,0]);move_visible_center(rows8,[-3.05,cy,0])
        for c in (count4,count8):move_visible_center(c,[3.,cy,0])
        move_visible_center(general,[0,cy,0])
        self.prepare_layout([LayoutBlock('clauses',clauses,role='condition',preferred_font_size=44),LayoutBlock('bulbs',bulbs,role='figure')],placement='fixed',separate=[('clauses','bulbs')],min_gap=.75,style_bindings=[StyleBinding('source',clauses,'TEXT')])
        b4=Brace(clauses,LEFT,buff=.15,color=Palette.TEXT);four=VGroup(b4,MathTex('4',font_size=36,color=Palette.TEXT).next_to(b4,LEFT,buff=.12))
        b3=Brace(rows[0],UP,buff=.1,color=Palette.TEXT);three=VGroup(b3,MathTex('3',font_size=36,color=Palette.TEXT).next_to(b3,UP,buff=.1))
        self.prepare_layout([LayoutBlock('clauses',clauses,role='condition',preferred_font_size=44),LayoutBlock('four',four,role='condition',preferred_font_size=36),LayoutBlock('three',three,role='condition',preferred_font_size=36),LayoutBlock('bulbs',bulbs,role='figure')],placement='fixed',style_bindings=[StyleBinding('source',clauses,'TEXT'),StyleBinding('four-count',four,'TEXT'),StyleBinding('three-count',three,'TEXT')])
        for key,figure,formula in [('four-checks',clauses,count4),('eight-checks',rows8,count8)]:
            self.prepare_layout([LayoutBlock(key,figure,role='figure' if figure is rows8 else 'condition',preferred_font_size=None if figure is rows8 else 44),LayoutBlock('count',formula,preferred_font_size=count_font)],placement='fixed',separate=[(key,'count')],min_gap=.75,style_bindings=[StyleBinding('source',clauses,'TEXT')] if figure is clauses else [])
        self.prepare_layout([LayoutBlock('general',general,preferred_font_size=104)],placement='fixed',centered=['general'])
        envelope=general.copy().scale(1.12)
        self.prepare_layout([LayoutBlock('pulse-envelope',envelope,preferred_font_size=116.48)],placement='fixed')
        off=bulbs.copy()
        for lamp in off[0]:lamp.set_state(False)
        opening_shift=np.array([0,cy,0])-center(off);on_shift=np.array([0,cy,0])-center(bulbs)
        poses=PoseController(self,{'bulbs':Part(bulbs)},{'center':{'bulbs':(1.,tuple(on_shift[:2]))},'split':{'bulbs':(1.,(0.,0.))}},{'bulbs':(1.,tuple(opening_shift[:2]))})
        for lamp in lamps:lamp.set_state(False)
        bulbs.shift(opening_shift)
        self.prepare_layout([LayoutBlock('opening-bulbs',bulbs,role='figure')],placement='fixed',centered=['opening-bulbs'])
        director=BeatDirector(self,__file__)
        for name,mob in [('bulbs',bulbs),('clauses',clauses),('first_literal',first),('second_clause',rows[1]),('four',four),('three',three),('cost',VGroup(count4,count8,general,rows8)),('general',general)]:director.register(name,mob)
        em=Emphasis(self)
        em.plan('s05-first-true',first,cue='S05.B065',kind='contrast',context=clauses,reason='첫절의첫A가참임을발견하여뒤리터럴검사를생략한다')
        em.plan('s05-next-row',rows[1],cue='S05.B065',kind='contrast',context=clauses,reason='같은행뒤항목을읽는대신다음조건으로검사를넘긴다')
        em.plan('s05-read-3m',general,cue='S05.B066',kind='pulse',reason='사용자요청대로큰3m의완성후삼엠발화에서확인상계를읽는다')
        def given():poses.apply('center',['bulbs'],seconds=.5,added_animations=[*lamps[0].state_animations(True),*lamps[1].state_animations(True)])
        def conditions():
            poses.apply('split',['bulbs'],seconds=.3)
            self.play(InkWrite(clauses,lag_ratio=0),run_time=.3)
        def twelve():
            self.play(FadeOut(bulbs),FadeOut(four),FadeOut(three),run_time=.2)
            self.play(InkWrite(count4),run_time=.5)
        def generalize():
            self.play(FadeOut(rows8),count8[2].animate.set_opacity(0),run_time=.2)
            self.play(EquationMorph(count8,general,intent='generalize',preserve_target=True),run_time=.5)
        for sid in range(62,67):
            bid=f'S05.B{sid:03d}'
            with director.beat(bid),AudioCueBudget(self,bid) as cue:
                op=cue.operation
                if sid==62:
                    cue.run([('opening',op(lambda:FadeIn(bulbs),retains=('bulbs',)),.3),('given',op(TimedCall(self,given,.5),retains=('bulbs',))),('conditions',op(TimedCall(self,conditions,(.3,.3)),retains=('clauses',)))])
                    visible={'bulbs':bulbs,'clauses':clauses}
                elif sid==63:
                    cue.run([('four',op(lambda:InkWrite(four),retains=('structure',)),.35),('three',op(lambda:InkWrite(three),retains=('structure',)),.35)])
                    visible={'bulbs':bulbs,'clauses':clauses,'four':four,'three':three}
                elif sid==64:
                    cue.run([('count',op(TimedCall(self,twelve,(.2,.5)),retains=('cost',)))])
                    visible={'clauses':clauses,'count4':count4}
                elif sid==65:
                    cue.run([('truth',op(lambda:first.animate.set_color(Palette.CORRECT),retains=('clauses',)),.5),('found',em.action('s05-first-true')),('skip',em.action('s05-next-row')),cue.release('skip',em.clear_action(),reason='조기종료설명이끝나면조건전체를본래색으로복원')])
                    visible={'clauses':clauses,'count4':count4}
                else:
                    cue.run([('opening',op(lambda:Succession(FadeOut(clauses,run_time=.2),AnimationGroup(FadeIn(rows8),EquationMorph(count4,count8,intent='generalize',preserve_target=True),run_time=.5)),replaces=('cost',)),.7),('eight','여덟행의세리터럴과같이완성된3×8계산을읽는다'),('twentyfour','여덟조건의세항목을전부읽어도24번이면충분한상계'),('general',op(TimedCall(self,generalize,(.2,.5)),replaces=('cost',))),('read',em.action('s05-read-3m'))])
                    visible={'general':general}
                cue.finish(hold_reason='현재발화의검증대상과확인횟수근거만유지한다')
                self.checkpoint(f'sentence-{sid:03d}',visible,centered=['general'] if sid==66 else [])
