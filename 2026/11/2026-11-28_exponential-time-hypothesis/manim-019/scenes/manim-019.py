import scene_bootstrap  # noqa: F401
"""Adapted from source_derivation.py: authored complete TeX owners, future
state preparation and checkpoints retained; actual selected WAV clock replaces
its estimated holds. No upstream audio or source content is changed.
"""
from manim import VGroup,FadeOut,DOWN
from templates import (LayoutTemplateScene,LayoutBlock,source_equation,InkWrite,
                       BeatDirector,AudioCueBudget,Emphasis)
from scene_library.templates.bounds import move_visible_center,center
from audio_parts import TimedCall


import itertools

class Manim019Scene(LayoutTemplateScene):
    def construct(self):
        d=BeatDirector(self,__file__)
        definition=source_equation(r'F(A,B,C)=\begin{gathered}(A\lor B\lor C)\\\land(\neg A\lor B\lor C)\\\land(A\lor\neg B\lor C)\\\land(A\lor B\lor\neg C)\end{gathered}',font_size=40)
        candidate=source_equation(r'F(1,1,0)=1',font_size=40)
        one=VGroup(definition,candidate).arrange(DOWN,buff=.35)
        move_visible_center(one,[0,self._content_center_y(),0])
        self.prepare_layout([LayoutBlock('one',one)],placement='fixed',centered=['one'])
        evaluations=[];truths=[]
        for a,b,c in itertools.product((0,1),repeat=3):
            values=(a or b or c,(not a) or b or c,a or (not b) or c,a or b or (not c))
            truth=int(all(values));truths.append(truth)
            term=r'\land'.join(str(int(v)) for v in values)
            evaluations.append(source_equation(f'F({a},{b},{c})='+term+'='+str(truth),font_size=40))
        table=VGroup(*evaluations).arrange(DOWN,buff=.10)
        counts=[source_equation(tex,font_size=40) for tex in ('1','1+1','1+1+1',r'\#F=1+1+1+1=4')]
        stack=VGroup(table,counts[-1]).arrange(DOWN,buff=.30)
        move_visible_center(stack,[0,self._content_center_y(),0])
        for c in counts[:-1]:c.move_to(counts[-1])
        self.prepare_layout([LayoutBlock('assignments',stack)],placement='fixed',centered=['assignments'])
        self.prepare_layout([LayoutBlock('counter',counts[-1],variants=tuple(counts[:-1]))],placement='fixed')
        assignments=VGroup(table,*counts)
        cases=source_equation(r'\begin{aligned}\#F=0&\Longleftrightarrow\nexists x:[F(x)=1]\\\#F\ge1&\Longleftrightarrow\exists x:[F(x)=1]\end{aligned}',font_size=40)
        domain=source_equation(r'x\in\{0,1\}^3',font_size=28)
        decision=VGroup(domain,cases).arrange(DOWN,buff=.4)
        move_visible_center(decision,[0,self._content_center_y(),0])
        self.prepare_layout([LayoutBlock('decision',decision)],placement='fixed',centered=['decision'])
        for key,mob in [('one',one),('assignments',assignments),('decision',decision)]:d.register(key,mob)
        with d.beat('S19.B181'):
            with AudioCueBudget(self,'S19.B181') as cue:
                cue.run([('opening',cue.operation(lambda:InkWrite(one,lag_ratio=0),retains=('one',)),.7)])
                cue.finish(hold_reason='원문은 앞에서 찾은110한답을 회상하므로 F의 네절 정의와 한만족배정을 읽는다.')
                self.checkpoint('one-answer',{'one':one},centered=['one'])
        def count_assignments():
            self.play(FadeOut(one),run_time=.2)
            j=0
            for row,truth in zip(evaluations,truths):
                self.play(InkWrite(row),run_time=.3)
                if truth:
                    if j==0:self.play(InkWrite(counts[j]),run_time=.5)
                    else:
                        self.play(FadeOut(counts[j-1]),run_time=.2)
                        self.play(InkWrite(counts[j]),run_time=.3)
                    j+=1
        steps=(.2,*([.3]*8),.5,*([.2,.3]*3))
        with d.beat('S19.B182'):
            with AudioCueBudget(self,'S19.B182') as cue:
                cue.run([('count',cue.operation(TimedCall(self,count_assignments,steps),retains=('assignments',)))])
                cue.finish(hold_reason='정확한 정답 개수를 세는 설명 동안 실제 검사한8배정과 최종4개의 합을 유지한다.')
                self.checkpoint('exactly-four',{'count':VGroup(table,counts[-1])},centered=['count'])
        def show_cases():
            self.play(FadeOut(VGroup(table,counts[-1])),run_time=.2)
            self.play(InkWrite(decision,lag_ratio=0),run_time=.3)
        with d.beat('S19.B183'):
            with AudioCueBudget(self,'S19.B183') as cue:
                cue.run([('cases',cue.operation(TimedCall(self,show_cases,(.2,.3)),retains=('decision',)))])
                cue.finish(hold_reason='계수0과양수의 두 존재 명제를 완성한 뒤 원문이 각각의 의미를 읽는다.')
                self.checkpoint('count-decides-existence',{'decision':decision},centered=['decision'])
