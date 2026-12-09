import scene_bootstrap  # noqa: F401
"""Source proof plus a declared d=3 exponent-growth illustration."""
import numpy as np
from manim import VGroup,MathTex,FadeOut,Create,Succession,AnimationGroup,DOWN,UP
from templates import LayoutTemplateScene,LayoutBlock,InkWrite,source_equation,BeatDirector,AudioCueBudget,Emphasis,size_equation_states,named_equation
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.recipes.source_derivation import tagged_tex
from scene_library.templates.bounds import center,move_visible_center
from style import Palette,ColorRoles
from audio_parts import TimedCall
from exponent_compare import ExponentComparison

SOURCE=r'''\begin{aligned}
n^d&=(2^{2k})^d=2^{2dk},\\
\sqrt{n}&=\sqrt{2^{2k}}=2^k,\\
2^{\sqrt{n}}&=2^{2^k}.
\end{aligned}'''

class Manim017Scene(LayoutTemplateScene):
    def construct(self):
        self.color_roles=ColorRoles({'linear':Palette.ORANGE,'doubling':Palette.BLUE},contracts={
            'linear':{'meaning':'the fixed-d linear exponent2dk and its illustrative curve','targets':['linear-curve','linear-label','linear-point','source-linear','dominance-linear'],'phases':['compare']},
            'doubling':{'meaning':'the doubling exponent2^k and its illustrative curve','targets':['doubling-curve','doubling-label','doubling-point','source-double0','source-double1','dominance-double'],'phases':['compare']}})
        colors=self.color_roles.for_phase('compare')
        fixed=source_equation(r'd\in\mathbb N_{>0}',font_size=36)
        substitution=source_equation(r'n=2^{2k}',font_size=36)
        tagged,_=tagged_tex(SOURCE,['2dk','2^k']);source=source_equation(tagged,font_size=46)
        rows=[row for row,_ in source._source_rows]
        targets={};number=0
        for _,units in source._source_rows:
            for token,unit in units:
                if token=='2dk':targets['source-linear']=unit
                elif token=='2^k':targets[f'source-double{number}']=unit;number+=1
        quantifier=source_equation(r'\begin{gathered}\forall d\in\mathbb N_{>0}\quad\exists k_0(d)\\\forall k\ge k_0(d),\quad n=2^{2k}\end{gathered}',font_size=29,color=Palette.RANGE_TEXT)
        dominance=named_equation([('doubling','2^k'),('greater','>'),('linear','2dk')],font_size=46)
        result=source_equation(r'2^{\sqrt n}>n^d',font_size=46)
        size_equation_states([source,dominance,result],width=5.4,height=3.1,preferred=46,minimum=36)
        mathobjects={'fixed':fixed,'substitution':substitution,'source':source,'quantifier':quantifier,'dominance':dominance,'result':result}
        poses={}
        for name,keys in [('fixed',['fixed']),('header',['fixed','substitution'])]:
            group=VGroup(*(mathobjects[k] for k in keys)).arrange(DOWN,buff=.4);move_visible_center(group,[0,self._content_center_y(),0])
            self.prepare_layout([LayoutBlock(name,group)],placement='fixed',centered=[name]);poses[name]={k:(1.,tuple(center(mathobjects[k])[:2])) for k in keys}
        for name,keys in [('proof',['fixed','substitution','source']),('dominance',['quantifier','dominance']),('result',['quantifier','dominance','result'])]:
            group=VGroup(*(mathobjects[k] for k in keys)).arrange(DOWN,buff=.33);move_visible_center(group,[3.1,self._content_center_y(),0])
            self.prepare_layout([LayoutBlock(name,group)],placement='fixed');poses[name]={k:(1.,tuple(center(mathobjects[k])[:2])) for k in keys}
        chart=ExponentComparison().place_at([-3.25,self._content_center_y(),0])
        targets.update({'linear-point':chart.p_linear,'doubling-point':chart.p_doubling,'dominance-linear':dominance[2],'dominance-double':dominance[0],'linear-curve':chart.curve_linear,'linear-label':chart.linear_label,'doubling-curve':chart.curve_doubling,'doubling-label':chart.doubling_label})
        bindings=self.color_roles.bindings('compare',targets)
        self.prepare_layout([LayoutBlock('chart',chart,role='figure'),LayoutBlock('future-tags',chart.future_tags,role='figure'),LayoutBlock('source',source,variants=(dominance,result))],placement='fixed',style_bindings=bindings)
        for mob in mathobjects.values():mob.shift(-center(mob))
        pose=PoseController(self,{k:Part(v) for k,v in mathobjects.items()},poses,{k:(1.,(0.,0.)) for k in mathobjects});pose.apply('fixed',[],seconds=.5)
        director=BeatDirector(self,__file__)
        for key,mob in mathobjects.items():director.register(key,mob)
        for key,mob in [('poly-row',rows[0]),('chart',chart.core),('linear-graph',chart.linear),('doubling-graph',chart.doubling)]:director.register(key,mob)
        double_rows=VGroup(rows[1],rows[2]);director.register('double-rows',double_rows)
        em=Emphasis(self)
        em.plan_relation('s17-linear',cue='S17.B167',reason='현재읽는선형지수와그그래프를같이선택한다.',pairs={'formula':(rows[0],source),'graph':(chart.linear,chart.context)})
        em.plan_relation('s17-double',cue='S17.B167',reason='현재읽는매번두배의지수와그그래프를같이선택한다.',pairs={'formula':(double_rows,source),'graph':(chart.doubling,chart.context)})
        em.plan('s17-dom',dominance,cue='S17.B168',kind='pulse',reason='충분히큰k에서성립하는일반지수비교를읽는다.')
        def proof_ready():
            pose.apply('proof',['fixed','substitution'],seconds=.3)
            self.play(InkWrite(source,lag_ratio=0),run_time=.5)
        def dominate():
            em.clear_contrast(run_time=.25)
            self.play(FadeOut(fixed),FadeOut(substitution),FadeOut(source),run_time=.2)
            pose.apply('dominance',[],seconds=.5)
            self.play(InkWrite(quantifier),InkWrite(dominance),run_time=.5)
        for sid in range(165,169):
            bid=f'S17.B{sid}'
            with director.beat(bid),AudioCueBudget(self,bid,min_reading=.2) as cue:
                op=cue.operation
                if sid==165:
                    acts=[('fixed',op(lambda:InkWrite(fixed),retains=('fixed',)),.5),('substitution',op(TimedCall(self,lambda:pose.apply('header',['fixed'],seconds=.5,introduction_factory=lambda:[InkWrite(substitution)]),.5),retains=('substitution',)))]
                    visible={'header':VGroup(fixed,substitution)}
                elif sid==166:
                    acts=[('source',op(TimedCall(self,proof_ready,(.3,.5)),retains=('source',))),('chart',op(lambda:chart.entrance(),retains=('chart',)),.5)]
                    visible={'chart':chart,'proof':VGroup(fixed,substitution,source)}
                elif sid==167:
                    acts=[('step',op(lambda:chart.animations_to(3),retains=('chart',)),.5),('linear',em.action('s17-linear')),
                          ('step2',op(lambda:chart.animations_to(4),retains=('chart',)),.5),('double',em.action('s17-double')),
                          ('steps',op(TimedCall(self,lambda:[self.play(*chart.animations_to(k),run_time=.5) for k in (5,6)],(.5,.5)),retains=('chart',)))]
                    visible={'chart':chart,'proof':VGroup(fixed,substitution,source)}
                else:
                    acts=[('dominance',op(TimedCall(self,dominate,(.25,.2,.5)),retains=('dominance',))),('dom_focus',em.action('s17-dom')),
                          ('result',op(TimedCall(self,lambda:pose.apply('result',['quantifier','dominance'],seconds=.5,introduction_factory=lambda:[InkWrite(result)]),.5),retains=('result',)))]
                    visible={'chart':chart,'proof':VGroup(quantifier,dominance,result)}
                cue.run(acts);cue.result_ready();cue.finish(hold_reason='그래프는d=3의예시이며일반결론은고정된모든d에대한양화조건과원문계산으로읽는다.')
                self.checkpoint(f'beat-{sid}',visible,centered=list(visible) if sid==165 else [])
