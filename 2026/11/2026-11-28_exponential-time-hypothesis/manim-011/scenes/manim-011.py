import scene_bootstrap  # noqa: F401
"""Source-derivation starter adapted to persistent lamps and growing input."""
from manim import VGroup,MathTex,Brace,RIGHT,UP,DOWN,Transform
from templates import LayoutTemplateScene,LayoutBlock,InkWrite,BeatDirector,AudioCueBudget,Emphasis
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.templates.bounds import center,move_visible_center
from bulb_part import Bulb
from audio_parts import TimedCall
from style import Palette

class Manim011Scene(LayoutTemplateScene):
    def construct(self):
        cy=self._content_center_y()
        bulbs=VGroup(*(Bulb(on=v,canvas_height=1.7).move_to([x,cy,0]) for x,v in zip((-5.15,-3.35,-1.55),(True,True,False))))
        names=VGroup(*(MathTex(v,font_size=36,color=Palette.TEXT).next_to(bulb,DOWN,buff=.14) for v,bulb in zip(('A','B','C'),bulbs)))
        ntag=MathTex('n=3',font_size=36,color=Palette.TEXT).next_to(bulbs,UP,buff=.25)
        lamps=VGroup(bulbs,names,ntag)
        tex=(r'(A\lor B\lor C)',r'(\neg A\lor B\lor C)',r'(A\lor\neg B\lor C)',r'(A\lor B\lor\neg C)')
        rows=VGroup(*(MathTex(tex[i%4],font_size=38,color=Palette.TEXT) for i in range(8))).arrange(DOWN,buff=.12)
        dots=MathTex(r'\vdots',font_size=34,color=Palette.TEXT).next_to(rows,DOWN,buff=.12)
        late=VGroup(rows,dots);move_visible_center(late,[2.65,cy,0])
        four=VGroup(*rows[:4]);extras=VGroup(*rows[4:],dots)
        delta=cy-center(four)[1]
        early=four.copy().shift([0,delta,0])
        m4=MathTex('m=4',font_size=34,color=Palette.TEXT).next_to(early,UP,buff=.25)
        more=MathTex('m>4',font_size=34,color=Palette.TEXT).next_to(rows,UP,buff=.25)
        bracket=Brace(early,RIGHT,buff=.15,color=Palette.TEXT)
        full_bracket=Brace(late,RIGHT,buff=.15,color=Palette.TEXT)
        Ntag=MathTex('N',font_size=36,color=Palette.TEXT).next_to(bracket,RIGHT,buff=.2)
        Nfinal=Ntag.copy().next_to(full_bracket,RIGHT,buff=.2)
        self.prepare_layout([LayoutBlock('lamps',lamps,role='figure'),LayoutBlock('late-input',VGroup(four,extras,more,full_bracket,Nfinal))],placement='fixed',separate=[('lamps','late-input')],min_gap=.7)
        four.shift([0,delta,0]);prefix=VGroup(four,m4,bracket,Ntag)
        self.prepare_layout([LayoutBlock('lamps',lamps,role='figure'),LayoutBlock('early-input',prefix)],placement='fixed',separate=[('lamps','early-input')],min_gap=.7)
        # The live prefix moves before new rows write into the lower lane.
        pose=PoseController(self,{'prefix':Part(prefix)},{'grow':{'prefix':(1.,(0.,-delta))}},{'prefix':(1.,(0.,0.))})
        input_view=VGroup(prefix,extras);whole=VGroup(lamps,input_view)
        d=BeatDirector(self,__file__);d.register('lamps',lamps);d.register('input',input_view)
        em=Emphasis(self)
        em.plan('input_focus',input_view,cue='S11.B132',kind='contrast',context=whole,reason='전체 데이터 길이를 기준으로 하는 입력 쪽을 선택한다')
        em.plan('variable_focus',lamps,cue='S11.B132',kind='contrast',context=whole,reason='ETH가 기준으로 삼는 변수 집합을 선택한다')
        with d.beat('S11.B129'):
            with AudioCueBudget(self,'S11.B129') as cue:
                cue.run([('opening',cue.operation(lambda:[InkWrite(lamps),InkWrite(prefix)],retains=('lamps',)),.7)])
                cue.finish(hold_reason='같은 세 전구와 원문 네 줄을 함께 소개한다')
                self.checkpoint('n3-m4',{'lamps':lamps,'input':prefix},separate=[('lamps','input')],min_gap=.7)
        with d.beat('S11.B130'):
            with AudioCueBudget(self,'S11.B130') as cue:
                def grow():
                    pose.apply('grow',['prefix'],seconds=.5)
                    self.play(InkWrite(extras),Transform(m4,more),Transform(bracket,full_bracket),Transform(Ntag,Nfinal),run_time=.5)
                cue.run([('extend',cue.operation(TimedCall(self,grow,(.5,.5)),retains=('input',)))])
                cue.finish(hold_reason='세 변수는 유지한 채 더 많은 조건과 더 긴 기록을 설명한다')
                self.checkpoint('n3-more-input',{'lamps':lamps,'input':input_view},separate=[('lamps','input')],min_gap=.7)
        with d.beat('S11.B131'):
            with AudioCueBudget(self,'S11.B131') as cue:
                cue.run([('read','전구 수와 전체 기록의 길이가 다르다는 같은 비교를 읽는다')]);cue.finish(hold_reason='두 수량의 소유 대상을 바꾸지 않고 설명을 유지한다')
                self.checkpoint('different-quantities',{'lamps':lamps,'input':input_view},separate=[('lamps','input')],min_gap=.7)
        with d.beat('S11.B132'):
            with AudioCueBudget(self,'S11.B132') as cue:
                cue.run([('input_focus','전체 입력을 기준으로 한다'),('variable_focus','변수 개수를 기준으로 한다'),cue.release('variable_focus',em.clear_action())],emphasis={'input_focus':em.action('input_focus'),'variable_focus':em.action('variable_focus')})
                cue.finish(hold_reason='입력 길이와 변수 수의 서로 다른 시간 기준을 읽는다')
                self.checkpoint('two-size-criteria',{'lamps':lamps,'input':input_view},separate=[('lamps','input')],min_gap=.7)
