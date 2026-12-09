import scene_bootstrap  # noqa: F401
"""Source-derivation starter adapted to the surviving algorithmic implication."""
import numpy as np
from manim import Group,VGroup,FadeOut
from templates import (LayoutTemplateScene,LayoutBlock,source_equation,size_equation_states,
                       BeatDirector,AudioCueBudget,InkWrite,Emphasis)
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.templates.bounds import center,move_visible_center
from audio_parts import TimedCall

class Manim022Scene(LayoutTemplateScene):
    def construct(self):
        # SVG semantic groups preserve the exact authored gathered rows/spacing.
        def tagged(name,tex):
            return rf"\special{{dvisvgm:raw <g id='{name}'>}}"+tex+r'\special{dvisvgm:raw </g>}'
        bridge=source_equation(r'\begin{gathered}'+tagged('r5_relation',
            tagged('r5_x',r'\mathcal A_X')+r'\Longrightarrow'+
            tagged('r5_sat',r'\mathcal A_{3\mathrm{-SAT}}'))+
            r'\\T_{3\mathrm{-SAT}}(n)=2^{o(n)}\end{gathered}')
        x=bridge.id_to_vgroup_dict['r5_x']
        sat=bridge.id_to_vgroup_dict['r5_sat']
        # A complete implication is one expression, including both math spaces.
        relation=Group(*bridge.id_to_vgroup_dict['r5_relation'].submobjects)
        premise=source_equation(r'\mathrm{ETH}\land\exists\mathcal A_X\Longrightarrow\bot',font_size=36)
        sizes=source_equation(r'N\longmapsto n',font_size=36)
        left,right=self._safe_x_bounds();bottom,top=self._content_y_bounds();c=np.array([0,self._content_center_y(),0])
        size_equation_states([bridge],width=right-left,height=(top-bottom)*.5)
        move_visible_center(bridge,c);premise.next_to(bridge,[0,1,0],buff=.5);sizes.next_to(bridge,[0,-1,0],buff=.5)
        d1=c-center(VGroup(bridge,premise));d2=c-center(VGroup(bridge,sizes))
        premise.shift(d1);sizes.shift(d2)
        self.prepare_layout([LayoutBlock('alone',bridge)],placement='fixed',centered=['alone'])
        bridge.shift(d1)
        self.prepare_layout([LayoutBlock('premise-stage',VGroup(premise,bridge))],placement='fixed',centered=['premise-stage'])
        bridge.shift(d2-d1)
        self.prepare_layout([LayoutBlock('sizes-stage',VGroup(bridge,sizes))],placement='fixed',centered=['sizes-stage'])
        bridge.shift(-d2)
        # Reserve every pulse maximum in every retained bridge pose before display.
        for phase,delta,extra in [('alone',np.zeros(3),None),('premise',d1,premise),('sizes',d2,sizes)]:
            for name,target in [('x',x),('sat',sat),('relation',relation)]:
                envelope=VGroup(bridge.copy().shift(delta),*target.copy().scale(1.12).shift(delta).submobjects)
                if extra is not None:envelope.add(extra.copy())
                self.prepare_layout([LayoutBlock(f'{phase}-{name}-pulse-envelope',envelope)],placement='fixed')
        poses=PoseController(self,{'bridge':Part(bridge)},
            {'premise':{'bridge':(1.,tuple(d1[:2]))},'alone':{'bridge':(1.,(0.,0.))},'sizes':{'bridge':(1.,tuple(d2[:2]))}},
            {'bridge':(1.,(0.,0.))})
        director=BeatDirector(self,__file__)
        for n,m in [('bridge',bridge),('premise',premise),('sizes',sizes),
                    ('x',x),('sat',sat),('relation',relation)]:director.register(n,m)
        em=Emphasis(self)
        pulses={194:[('x194',x,'발화가 가정한 빠른 X 풀이를 가리킨다'),
                     ('sat194',sat,'그 풀이로 구성하는 3-SAT 풀이를 가리킨다'),
                     ('link194',relation,'두 알고리즘 사이에 증명된 조건부 연결을 읽는다')],
                195:[('sat195',sat,'ETH 아래 금지되는 3-SAT 풀이의 식별자를 읽는다'),
                     ('x195',x,'ETH와 연결에서 배제했던 빠른 X 풀이의 식별자를 읽는다')],
                196:[('x196',x,'빠른 X 풀이 부재의 근거가 사라지는 대상만 가리키며 풀이 발견을 주장하지 않는다')],
                197:[('link197',relation,'ETH의 참거짓과 무관하게 남는 논리적 다리를 읽는다')],
                198:[('link198',relation,'보존되는 알고리즘 구성의 방향을 읽는다')]}
        for sid,rows in pulses.items():
            for key,target,reason in rows:
                em.plan(key,target,cue=f'S22.B{sid:03d}',kind='pulse',pulse_duration=1.0,reason=reason)
        def add_premise():
            poses.apply('premise',['bridge'],seconds=.5)
            self.play(InkWrite(premise),run_time=.4)
        def remove_premise():
            self.play(FadeOut(premise),run_time=.2)
            poses.apply('alone',['bridge'],seconds=.5)
        def add_sizes():
            poses.apply('sizes',['bridge'],seconds=.5)
            self.play(InkWrite(sizes),run_time=.4)
        for sid in range(194,200):
            bid=f'S22.B{sid:03d}'
            with director.beat(bid):
                with AudioCueBudget(self,bid,min_reading=.2) as cue:
                    op=cue.operation
                    if sid==194:acts=[('opening',op(lambda:InkWrite(bridge),retains=('bridge',)),.8)]
                    elif sid==195:acts=[('premise',op(TimedCall(self,add_premise,(.5,.4)),retains=('premise',)))]
                    elif sid==196:acts=[('remove',op(TimedCall(self,remove_premise,(.2,.5)),retains=('bridge',)))]
                    elif sid==198:acts=[('link198',em.action('link198')),
                                         ('sizes',op(TimedCall(self,add_sizes,(.5,.4)),retains=('sizes',)))]
                    elif sid==197:acts=[]
                    else:acts=[('read','ETH를 전제로 한 최종 결론은 다시 검토해야 하며 남은 연결을 새로운 결론으로 바꾸지 않는다')]
                    if sid!=198:acts.extend((key,em.action(key)) for key,_,_ in pulses.get(sid,[]))
                    cue.run(acts)
                    cue.result_ready();cue.finish(hold_reason='실제 원문 발화가 현재 완성된 조건부 연결과 남는 지식을 설명한다')
                visible=VGroup(bridge,premise) if sid==195 else VGroup(bridge,sizes) if sid>=198 else bridge
                self.checkpoint(f'sentence-{sid}',{'visible':visible},centered=['visible'])
