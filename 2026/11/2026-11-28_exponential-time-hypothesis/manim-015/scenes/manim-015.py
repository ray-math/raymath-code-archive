import scene_bootstrap  # noqa: F401
"""Source-derivation starter adapted to measured original selected speech."""
from manim import VGroup,MathTex,FadeOut,Succession,AnimationGroup,Transform,DOWN,UP,Create,UpdateFromAlphaFunc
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


import math
from drawing import MathAxes,PointMark
from style import ColorRoles
from scene_library.recipes.source_derivation import tagged_tex

class Manim015Scene(LayoutTemplateScene):
    def construct(self):
        d=BeatDirector(self,__file__)
        expression=source_equation(r'T(n)=2^{\sqrt n}',font_size=42)
        half=source_equation(r'T(n)=2^{n/2}',font_size=42)
        poly_label=source_equation(r'T(n)=n^3',font_size=42)
        comparison_axes=MathAxes(x_range=(0,68),y_range=(0,36),x_length=8.0,y_length=2.6,
                                 x_ticks=(16,32,64),y_ticks=(8,16,24,32))
        comparison_axes._declared_axis_symbols={'x':'n','y':r'\log_2 T'}
        comparison_axes._equal_units_required=False
        comparison_axes._scale_reason='Vertical coordinate explicitly equals log₂ of operation count; raw huge counts are never plotted as small integers.'
        comparison_axes.refresh_display()
        poly_curve=comparison_axes.plot(lambda n:3*math.log2(n),x_range=(1,64,.25),color=Palette.PLUM)
        sub_curve=comparison_axes.plot(lambda n:math.sqrt(n),x_range=(1,64,.25),color=Palette.BLUE)
        exp_curve=comparison_axes.plot(lambda n:n/2,x_range=(1,64,.25),color=Palette.ORANGE)
        legends=VGroup(expression,half,poly_label).arrange([1,0,0],buff=.65,aligned_edge=DOWN)
        legends.next_to(comparison_axes,UP,buff=.35)
        comparison_graph=VGroup(comparison_axes,poly_curve,sub_curve,poly_label)
        compare_all=VGroup(comparison_graph,expression,half,exp_curve)
        move_visible_center(compare_all,[0,self._content_center_y(),0])
        self.color_roles=ColorRoles({'sub':Palette.BLUE,'poly':Palette.PLUM,'exp':Palette.ORANGE,'ratio':Palette.BLUE},contracts={
          'sub':{'meaning':'T(n)=2^(sqrt n), its semilog curve and formula','targets':['subcurve','subformula'],'phases':['compare']},
          'poly':{'meaning':'illustrative fixed polynomial n³, its semilog curve and formula','targets':['polycurve','polyformula'],'phases':['compare']},
          'exp':{'meaning':'fixed-rate exponential 2^(n/2), its semilog curve and formula','targets':['expcurve','expformula'],'phases':['compare']},
          'ratio':{'meaning':'one over square root n','targets':['curve','label','point','limit','exp_ratio'],'phases':['rate']}})
        cbindings=self.color_roles.bindings('compare',{'subcurve':sub_curve,'subformula':expression,
                 'polycurve':poly_curve,'polyformula':poly_label,'expcurve':exp_curve,'expformula':half})
        self.prepare_layout([LayoutBlock('comparison',compare_all,role='figure')],placement='fixed',centered=['comparison'],style_bindings=cbindings)
        identity=source_equation(r'\sqrt n=\frac n{\sqrt n}',font_size=64)
        tagged,_=tagged_tex(r'\begin{aligned}2^{\sqrt n}&=2^{n\left(\frac1{\sqrt n}\right)}\end{aligned}',[r'\frac1{\sqrt n}'])
        expansion=source_equation(tagged,font_size=64);exp_ratio=expansion._source_rows[0][1][0][1]
        rate_pair=VGroup(identity,expansion).arrange(DOWN,buff=.55);move_visible_center(rate_pair,[0,self._content_center_y(),0])
        self.prepare_layout([LayoutBlock('rate-pair',rate_pair)],placement='fixed',centered=['rate-pair'])
        delta2=self._content_center_y()-center(identity)[1];identity.shift([0,delta2,0])
        rate_pose=PoseController(self,{'identity':Part(identity)},{'pair':{'identity':(1.,(0.,0.))}},{'identity':(1.,(0.,delta2))})
        axes=MathAxes(x_range=(0,280,64),y_range=(0,.6,.1),x_length=5.4,y_length=3.1,x_ticks=(64,256),y_ticks=(.25,.5))
        axes._declared_axis_symbols={'x':'n','y':'y'};axes._equal_units_required=False;axes._scale_reason='n and dimensionless ratio use different ranges';axes.refresh_display()
        curve=axes.plot(lambda n:1/math.sqrt(n),x_range=(4,256,.5),color=Palette.BLUE)
        label=axes.label_curve(curve,r'y=\frac1{\sqrt n}',direction=UP,color=Palette.BLUE)
        point=PointMark(axes,id='ratio',xy=(4,.5),marker='closed',color=Palette.BLUE)
        graph=VGroup(axes,curve,label,point)
        limit=MathTex(r'\frac1{\sqrt n}',r'\longrightarrow0',font_size=64,color=Palette.TEXT)
        bindings=self.color_roles.bindings('rate',{'curve':curve,'label':label,'point':point,'limit':limit,'exp_ratio':exp_ratio})
        # The known ratio is visible beside the curve; its future arrow/zero
        # is a separate token, explicitly reserved but withheld until spoken.
        self.prepare_layout([LayoutBlock('graph',graph,role='figure'),
                             LayoutBlock('limit',limit,preferred_font_size=64,min_font_size=64,max_font_size=64)],
                            layout='split',style_bindings=tuple(x for x in bindings if '.exp_ratio.' not in x.name))
        self.prepare_layout([LayoutBlock('expansion',expansion)],placement='fixed',
                            style_bindings=tuple(x for x in bindings if '.exp_ratio.' in x.name))
        quantifier=source_equation(r'\forall c>0\quad\exists n_0\quad\forall n\ge n_0',font_size=36)
        root_bound=source_equation(r'\sqrt n<cn',font_size=64)
        power_bound=source_equation(r'2^{\sqrt n}<2^{cn}',font_size=64)
        final=VGroup(quantifier,limit.copy(),root_bound,power_bound).arrange(DOWN,buff=.4);move_visible_center(final,[0,self._content_center_y(),0])
        # Keep the actual limit owner; its final position is a declared pose.
        limit_final=center(final[1]);final.remove(final[1])
        final.add_to_back(limit.copy().move_to(limit_final))
        self.prepare_layout([LayoutBlock('final-reservation',final)],placement='fixed',centered=['final-reservation'])
        parts={'limit':Part(limit),'quantifier':Part(quantifier),'root_bound':Part(root_bound),'power_bound':Part(power_bound)}
        # reserve prefixes with the same actual objects, recording uniform shifts
        final_refs=[quantifier,limit.copy().move_to(limit_final),root_bound,power_bound]
        original_centers={k:center(v.view).copy() for k,v in parts.items()}
        maps={}
        for key,count in [('condition',2),('root',3),('power',4)]:
            group=VGroup(*(x.copy() for x in final_refs[:count]));move_visible_center(group,[0,self._content_center_y(),0])
            self.prepare_layout([LayoutBlock('prefix-'+key,group)],placement='fixed',centered=['prefix-'+key])
            names=['quantifier','limit','root_bound','power_bound'][:count]
            maps[key]={name:(1.,tuple((center(target)-original_centers[name])[:2])) for name,target in zip(names,group)}
        final_pose=PoseController(self,parts,maps,{key:(1.,(0.,0.)) for key in parts})
        for name,mob in [('expression',expression),('half',half),('identity',identity),('expansion',expansion),('graph',graph),('limit',limit),('quantifier',quantifier),('root_bound',root_bound),('power_bound',power_bound),('comparison_graph',comparison_graph),('exp_curve',exp_curve)]:d.register(name,mob)
        context=VGroup(quantifier,limit,root_bound,power_bound)
        em=Emphasis(self);em.plan('s15-subexponential',power_bound,cue='S15.B155',kind='contrast',context=context,reason='충분히큰n에서모든고정양수c를이기는시간함수부등식만선택')
        def comparison_open():
            return Succession(
                AnimationGroup(*comparison_axes.entrance(),run_time=.4),
                AnimationGroup(Create(poly_curve),Create(sub_curve),
                               InkWrite(expression),InkWrite(poly_label),run_time=.4))
        def graph_open():
            return Succession(
                FadeOut(VGroup(identity,expansion),run_time=.1),
                AnimationGroup(*axes.entrance(),run_time=.2),
                AnimationGroup(Create(curve),InkWrite(VGroup(label,point,limit[0])),run_time=.2))
        def graph_grow():
            def move(mob,a):
                n=4+(256-4)*a;mob.set_coordinates((n,1/math.sqrt(n)))
            return UpdateFromAlphaFunc(point,move)
        def graph_limit():
            self.play(InkWrite(limit[1]),run_time=.4)
            self.remove(*limit.submobjects);self.add(limit)
        def final_condition():
            self.play(FadeOut(graph),run_time=.2)
            final_pose.apply('condition',['limit'],seconds=.3)
            self.play(InkWrite(quantifier),run_time=.3)
        def final_root():
            final_pose.apply('root',['limit','quantifier'],seconds=.5)
            self.play(InkWrite(root_bound),run_time=.5)
        def final_power():
            final_pose.apply('power',['limit','quantifier','root_bound'],seconds=.5)
            self.play(InkWrite(power_bound),run_time=.5)
        for sid in range(150,157):
            with d.beat(f'S15.B{sid}'):
                with AudioCueBudget(self,f'S15.B{sid}') as cue:
                    if sid==150:actions=[('open',cue.operation(comparison_open,retains=('comparison',)),.8)]
                    elif sid==151:actions=[('half',cue.operation(lambda:[Create(exp_curve),InkWrite(half)],retains=('comparison',)),.6)]
                    elif sid==152:actions=[('open',cue.operation(lambda:Succession(FadeOut(VGroup(expression,half,comparison_graph,exp_curve),run_time=.1),InkWrite(identity,run_time=.3)),retains=('rate',)),.4),('expand',cue.operation(TimedCall(self,lambda:rate_pose.apply('pair',['identity'],seconds=.5,added_animations=[InkWrite(expansion)]),.5),retains=('rate',)))]
                    elif sid==153:actions=[('open',cue.operation(graph_open,retains=('rate',)),.5),('grow',cue.operation(graph_grow,retains=('rate',)),1.0),('limit',cue.operation(TimedCall(self,graph_limit,.4),retains=('rate',)))]
                    elif sid==154:actions=[('condition',cue.operation(TimedCall(self,final_condition,(.2,.3,.3)),retains=('rate',))),('root',cue.operation(TimedCall(self,final_root,(.5,.5)),retains=('rate',))),('power',cue.operation(TimedCall(self,final_power,(.5,.5)),retains=('rate',)))]
                    elif sid==155:actions=[('focus',em.action('s15-subexponential')),cue.release('focus',em.clear_action())]
                    else:actions=[('compare',cue.operation(lambda:Succession(FadeOut(VGroup(limit,quantifier,root_bound,power_bound),run_time=.2),InkWrite(VGroup(expression,comparison_graph),run_time=.5)),retains=('comparison',)),.7)]
                    cue.run(actions);cue.finish(hold_reason='이문장의측정된구절은현재곡선/지수항등식/일반부등식을읽는다')
                if sid==150:visible=VGroup(expression,comparison_graph)
                elif sid==151:visible=VGroup(expression,half,comparison_graph,exp_curve)
                elif sid==152:visible=VGroup(identity,expansion)
                elif sid==153:visible=VGroup(graph,limit)
                elif sid in (154,155):visible=VGroup(limit,quantifier,root_bound,power_bound)
                else:visible=VGroup(expression,comparison_graph)
                if sid==153:self.checkpoint('s153',{'graph':graph,'limit':limit},separate=[('graph','limit')],min_gap=.5)
                else:self.checkpoint(f's{sid}',{'visible':visible},centered=['visible'])
