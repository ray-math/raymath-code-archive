import scene_bootstrap  # noqa: F401
"""Adapted from source_derivation.py; exact user bulb and measured speech."""
import numpy as np
from manim import VGroup,MathTex,FadeIn,FadeOut,Transform,Dot,DOWN,RIGHT
from templates import (LayoutTemplateScene,LayoutBlock,source_equation,InkWrite,
                       BeatDirector,AudioCueBudget,Emphasis)
from scene_library.recipes.source_derivation import tagged_tex
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.templates.bounds import center,bounds
from style import Palette
from bulb_part import Bulb
from audio_parts import TimedCall

SOURCE=r'\begin{aligned}(A\lor B\lor C)\\(\neg A\lor B\lor C)\\(A\lor\neg B\lor C)\\(A\lor B\lor\neg C)\end{aligned}'
VALUES100=((1,0,0),(0,0,0),(1,1,0),(1,0,1))
VALUES110=((1,1,0),(0,1,0),(1,0,0),(1,1,1))

class Manim001Scene(LayoutTemplateScene):
    def construct(self):
        lamps=VGroup()
        for name in ('A','B','C'):
            bulb=Bulb(on=False,canvas_height=1.65)
            label=MathTex(name,font_size=40,color=Palette.TEXT)
            label.next_to(bulb,[0,-1,0],buff=.18)
            lamps.add(VGroup(bulb,label))
        lamps.arrange([1,0,0],buff=.3)
        tagged,_=tagged_tex(SOURCE,(r'\neg A',r'\neg B',r'\neg C','A','B','C'))
        clauses=source_equation(tagged,font_size=48)
        rows=[x for x,_ in clauses._source_rows]
        literals=[[u for t,u in units] for _,units in clauses._source_rows]
        values=[MathTex('=1',font_size=48,color=Palette.CORRECT) for _ in rows]
        for row,value in zip(rows,values):value.next_to(row,[1,0,0],buff=.28)
        passed=VGroup(*values)
        symbols=VGroup(MathTex('A',font_size=56,color=Palette.CORRECT),
                       MathTex(r'\neg A',font_size=56,color=Palette.ERROR)).arrange(RIGHT,buff=.9)
        # A true first clause and false second clause are the only tested old values.
        f1=MathTex('=1',font_size=48,color=Palette.CORRECT).move_to(values[0])
        f2=MathTex('=0',font_size=48,color=Palette.ERROR).move_to(values[1])
        failure=VGroup(f1,f2)
        on_lamps=lamps.copy()
        for item in on_lamps:item[0].set_state(True)
        right=VGroup(clauses,passed)
        self.prepare_layout([LayoutBlock('bulbs',lamps,role='figure',variants=(on_lamps,)),
                             LayoutBlock('clauses-and-values',right)],layout='split')
        # Match the actual old values to their prepared final slots and size.
        for old,new in zip(failure,passed):old.scale(new.height/old.height).move_to(new)
        self.prepare_layout([LayoutBlock('bulbs',lamps,role='figure'),
                             LayoutBlock('old-values',VGroup(clauses,failure))],placement='fixed')
        pulse=passed.copy().scale(1.12)
        self.prepare_layout([LayoutBlock('bulbs',lamps,role='figure'),
                             LayoutBlock('pulse-envelope',VGroup(clauses,pulse))],placement='fixed')
        # Every later state is reserved before live motion. Dense dots are the
        # same variable markers at a scale where a full bulb outline cannot read.
        intro_top=bounds(lamps)[3]+self._content_center_y()-center(lamps)[1]+.65
        symbol_height=bounds(symbols)[3]-bounds(symbols)[2]
        symbols.move_to([0,2*self._content_center_y()-intro_top+symbol_height/2,0])
        candidates=VGroup(*(MathTex(f'{i:03b}',font_size=39,color=Palette.TEXT) for i in range(8)))
        candidates.arrange_in_grid(rows=4,cols=2,buff=(.65,.32)).move_to(center(clauses))
        tiny_bulb=Bulb(on=False,canvas_height=.29)
        hundred=VGroup(*(tiny_bulb.copy() for _ in range(100)))
        hundred.arrange_in_grid(rows=10,cols=10,buff=.06).move_to(center(lamps))
        thousand=VGroup(*(Dot(radius=.022,color='#777777') for _ in range(1000)))
        thousand.arrange_in_grid(rows=25,cols=40,buff=.052).move_to(center(lamps))
        quantities=VGroup(MathTex('n=100',font_size=45,color=Palette.TEXT),
                          MathTex('n=1000',font_size=45,color=Palette.TEXT))
        for quantity in quantities:quantity.next_to(hundred,DOWN,buff=.28)
        growing=VGroup(*(MathTex(rf'(x_{{{j+1}}}\lor\neg x_{{{j+2}}}\lor x_{{{j+3}}})',
                                   font_size=34,color=Palette.TEXT) for j in range(7)),
                        MathTex(r'\vdots',font_size=34,color=Palette.TEXT))
        growing.arrange(DOWN,buff=.14).move_to(center(clauses))
        for name,group in [('symbols',symbols),('candidates',candidates),
                           ('hundred',hundred),('thousand',thousand),('growing',growing)]:
            self.prepare_layout([LayoutBlock(name,group)],placement='fixed')
        self.prepare_layout([LayoutBlock('count-states',quantities)],placement='fixed')
        shift=np.array([0,self._content_center_y(),0])-center(lamps)
        lamps.shift(shift)
        poses=PoseController(self,{'bulbs':Part(lamps)},
                              {'split':{'bulbs':(1.,(0.,0.))},
                               'intro':{'bulbs':(1.,tuple((shift+np.array([0,.65,0]))[:2]))}},
                              {'bulbs':(1.,tuple(shift[:2]))})
        large_shift=np.array([0,self._content_center_y(),0])-center(hundred)
        large_poses=PoseController(self,{'hundred':Part(hundred)},
            {'center':{'hundred':(1.,tuple(large_shift[:2]))},'split':{'hundred':(1.,(0.,0.))}},
            {'hundred':(1.,(0.,0.))})
        director=BeatDirector(self,__file__)
        director.register('bulbs',lamps)
        for i,row in enumerate(rows,1):director.register(f'clause{i}',row)
        director.register('failure',failure);director.register('passed',passed)
        for key,mob in [('symbols',symbols),('candidates',candidates),
                        ('large-bulbs',VGroup(hundred,thousand)),('quantity',quantities),('growing',growing)]:
            director.register(key,mob)
        emphasis=Emphasis(self)
        emphasis.plan('s01-focus-13',rows[1],cue='S01.B013',kind='contrast',context=clauses,
                      reason='A만 켠 배정에서 실패하는 두 번째 절을 읽는다')
        emphasis.plan('s01-focus-21',passed,cue='S01.B021',kind='pulse',
                      reason='B를 켠 뒤 네 조건이 모두 참인 완성 결과를 읽는다')
        for sid in (10,22):
            for i,row in enumerate(rows,1):
                emphasis.plan(f's01-scan-{sid}-{i}',row,cue=f'S01.B{sid:03d}',kind='contrast',context=clauses,
                              reason='한 줄의 OR뿐 아니라 네 조건을 모두 확인하는 순서를 같은 절에서 추적한다')
        def paint(values):
            return [unit.animate.set_color(Palette.CORRECT if truth else Palette.ERROR)
                    for row,truths in zip(literals,values) for unit,truth in zip(row,truths)]
        def show_conditions():
            poses.apply('split',['bulbs'],seconds=.5,added_animations=[FadeOut(symbols)])
        def clear_previous():
            emphasis.clear_contrast()
            self.play(FadeOut(failure),run_time=.2)
        def symbols_in():
            poses.apply('intro',['bulbs'],seconds=.5,added_animations=[InkWrite(symbols)])
        def sample_or():
            self.play(*lamps[0][0].state_animations(True),
                      *[u.animate.set_color(Palette.CORRECT if j==0 else Palette.ERROR)
                        for j,u in enumerate(literals[0])],run_time=.5)
        def reset_sample():
            self.play(FadeOut(f1),*[u.animate.set_color(Palette.TEXT) for u in literals[0]],
                      *lamps[0][0].state_animations(False),run_time=.5)
        def all_rows():
            sid=int(director.current['id'].split('B')[-1])
            for i in range(1,5):emphasis.apply(f's01-scan-{sid}-{i}')
            emphasis.clear_contrast(run_time=.25)
        def search_setup():
            self.play(FadeOut(clauses),FadeOut(passed),run_time=.2)
            self.play(InkWrite(candidates),run_time=.3)
        def search_candidates():
            for i in (0,4,6,7):
                bits=tuple(int(x) for x in f'{i:03b}')
                truth=i in (3,5,6,7)
                self.play(*[a for lamp,bit in zip(lamps,bits) for a in lamp[0].state_animations(bit)],
                          candidates[i].animate.set_color(Palette.CORRECT if truth else Palette.ERROR),run_time=.5)
        def grow_puzzle():
            large_poses.apply('center',[],seconds=.5)
            self.play(FadeOut(lamps),FadeOut(candidates),run_time=.2)
            self.play(FadeIn(hundred),run_time=.3)
        def first_large_clause():
            large_poses.apply('split',['hundred'],seconds=.5,added_animations=[InkWrite(growing[0])])
        def more_rows():
            self.play(*[InkWrite(row) for row in growing[1:]],run_time=.5)
        def thousand_variables():
            self.play(FadeOut(hundred),FadeIn(thousand),Transform(quantities[0],quantities[1]),run_time=.5)
        for sid in range(1,27):
            bid=f'S01.B{sid:03d}'
            with director.beat(bid):
                with AudioCueBudget(self,bid,min_reading=.2) as cue:
                    op=cue.operation
                    if sid==1:
                        cue.run([('opening',op(lambda:FadeIn(lamps),retains=('bulbs',)),.3)])
                    elif sid==2:
                        cue.run([('symbols',op(TimedCall(self,symbols_in,.5),retains=('symbols',)))])
                    elif sid==3:
                        cue.run([('on',op(lambda:lamps[0][0].state_animations(True),retains=('bulbs',)),.5),
                                 ('off',op(lambda:lamps[0][0].state_animations(False),retains=('bulbs',)),.5)])
                    elif sid==4:
                        cue.run([('conditions',op(TimedCall(self,show_conditions,.5),retains=('bulbs',)))])
                    elif 5<=sid<=8:
                        cue.run([('clause',op(lambda:InkWrite(rows[sid-5]),retains=(f'clause{sid-4}',)),.5)])
                    elif sid==9:
                        cue.run([('one_true',op(TimedCall(self,sample_or,.5),retains=('clause1',))),
                                 ('row_pass',op(lambda:InkWrite(f1),retains=('failure',)),.4)])
                    elif sid==10:
                        cue.run([('reset',op(TimedCall(self,reset_sample,.5),retains=('clauses',))),
                                 ('all',op(TimedCall(self,all_rows,(.25,)*5),retains=('clauses',)))])
                    elif sid==11:
                        cue.run([('assignment',op(lambda:[*lamps[0][0].state_animations(True),*paint(VALUES100)],retains=('bulbs',)),.5)])
                    elif sid==12:
                        cue.run([('first_pass',op(lambda:InkWrite(f1),retains=('failure',)),.4)])
                    elif sid==13:
                        cue.run([('select',emphasis.action('s01-focus-13'))])
                    elif sid==16:
                        cue.run([('false',op(lambda:InkWrite(f2),retains=('failure',)),.4)])
                    elif sid==18:
                        cue.run([('clear',op(TimedCall(self,clear_previous,.45),retains=('clauses',))),
                                 ('switch',op(lambda:[*lamps[1][0].state_animations(True),*paint(VALUES110)],retains=('bulbs',)),.5)])
                    elif sid==19:
                        cue.run([('second_pass',op(lambda:InkWrite(passed[1]),retains=('passed',)),.4)])
                    elif sid==20:
                        cue.run([('all_pass',op(lambda:[InkWrite(passed[j]) for j in (0,2,3)],retains=('passed',)),.4)])
                    elif sid==21:
                        cue.run([('result',emphasis.action('s01-focus-21'))])
                    elif sid==22:
                        cue.run([('verify',op(TimedCall(self,all_rows,(.25,)*5),retains=('clauses',)))])
                    elif sid==23:
                        cue.run([('search',op(TimedCall(self,search_setup,(.2,.3)),retains=('candidates','bulbs'))),
                                 ('switches',op(TimedCall(self,search_candidates,(.5,)*4),retains=('candidates','bulbs')))])
                    elif sid==24:
                        cue.run([('grow',op(TimedCall(self,grow_puzzle,(.2,.3)),retains=('large-bulbs',)))])
                    elif sid==25:
                        cue.run([('triple',op(TimedCall(self,first_large_clause,.5),retains=('growing',))),
                                 ('more',op(TimedCall(self,more_rows,.5),retains=('growing',)))])
                    elif sid==26:
                        cue.run([('hundred',op(lambda:InkWrite(quantities[0]),retains=('quantity',)),.3),
                                 ('thousand',op(TimedCall(self,thousand_variables,.5),retains=('large-bulbs','quantity')))])
                    else:
                        cue.run([('read','현재 완성된 전구/논리절을 원문 발화에 맞춰 읽는다')])
                    cue.result_ready()
                    cue.finish(hold_reason='이 문장의 실제 발화와 남은 WAV 패딩 동안 현재 설명의 근거를 유지한다')
                visible={'bulbs':lamps} if sid<=23 else {'large-bulbs':hundred if sid<26 else thousand}
                if 2<=sid<=3:visible['symbols']=symbols
                if 5<=sid<=22:visible['clauses']=VGroup(*rows[:min(4,sid-4)])
                if sid==9:visible['failure']=VGroup(f1)
                if 12<=sid<=17:visible['failure']=failure
                if 19<=sid<=22:visible['passed']=passed
                if sid==23:visible['candidates']=candidates
                if sid>=25:visible['growing']=growing
                if sid==26:visible['quantity']=quantities[0]
                self.checkpoint(f'sentence-{sid:03d}',visible,centered=list(visible) if sid<=3 or sid==24 else [])
