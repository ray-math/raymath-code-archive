import scene_bootstrap  # noqa: F401
"""Adapted from source_derivation.py and central_evidence_followup.py.
The scene declares source mathematics and measured speech actions. Existing
source_equation, layout_equation_rows, PoseController and AudioCueBudget own
source rows, complete-state reservation, live affine motion and the audio clock.
"""
import json
from pathlib import Path
import numpy as np
from manim import VGroup,MathTex,FadeIn,FadeOut,Succession,Create,DOWN,RIGHT
from templates import (LayoutTemplateScene,LayoutBlock,InkWrite,source_equation,
    named_equation,size_equation_states,layout_equation_rows,EquationMorph,
    BeatDirector,AudioCueBudget,Emphasis)
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.recipes.source_derivation import tagged_tex,copy_row_animations
from scene_library.templates.bounds import center,move_visible_center
from style import Palette,ColorRoles
from audio_parts import TimedCall


def eq(units):return named_equation(units,font_size=52)
def condition(tex):return source_equation(tex,font_size=36)

def source_rows(tex,units):
    tagged,_=tagged_tex(tex,units);block=source_equation(tagged,font_size=46)
    rows,unit_rows=zip(*block._source_rows)
    return block,list(rows),list(unit_rows)

def pose_state(scene,objects,poses,name,visible,*,alignment='center',row_gap=.42):
    # The explicit visible list owns this phase; no future target is inferred.
    group=VGroup(*(objects[k] for k in visible))
    group.arrange(DOWN,buff=row_gap)
    move_visible_center(group,[0,scene._content_center_y(),0])
    scene.prepare_layout([LayoutBlock(name,group)],placement='fixed',centered=[name])
    poses[name]={key:(1.,tuple(center(mob)[:2])) for key,mob in objects.items()}

def capture(scene,objects,poses,name,visible):
    scene.prepare_layout([LayoutBlock(name,VGroup(*(objects[k] for k in visible)))],placement='fixed',centered=[name])
    poses[name]={key:(1.,tuple(center(mob)[:2])) for key,mob in objects.items()}

def controller(scene,objects,poses):
    # Each object was authored around origin; maps store its declared absolute
    # centre. Reset actual ink before building the shared pose controller.
    for mob in objects.values():mob.shift(-center(mob))
    return PoseController(scene,{k:Part(m) for k,m in objects.items()},poses,
                          {k:(1.,(0.,0.)) for k in objects})

def copy_row(scene,director,owner,old,new,old_units,new_units):
    anims,ghosts,targets=copy_row_animations(old,new,old_units,new_units)
    with director.annotation(owner,ghosts):
        scene.play(*anims,run_time=.5)
        scene.remove(ghosts,*ghosts.submobjects,*targets,new);scene.add(new)

from contextlib import ExitStack
from drawing import MathNumberLine,NotchedArrow
from manim import Dot,Circle,UP,ORIGIN,AnimationGroup
from exponent_compare import ExponentComparison
BOUNDS=r"""\begin{aligned}
n^d&<(2^{2(k+1)})^d=2^{2d(k+1)},\\
\sqrt{n}&\ge\sqrt{2^{2k}}=2^k,\\
2^{\sqrt{n}}&\ge2^{2^k}.
\end{aligned}"""
CHAIN=r'\begin{aligned} n^d &<2^{2d(k+1)}\\ &<2^{2^k}\\ &\le2^{\sqrt{n}}. \end{aligned}'
class Manim018Scene(LayoutTemplateScene):
    def construct(self):
        self.color_roles=ColorRoles({'linear':Palette.ORANGE,'doubling':Palette.BLUE},contracts={
            'linear':{'meaning':'fixed d=3 polynomial exponent or reference growth curve','targets':['linear-curve','linear-label','linear-point','growth-linear-curve','growth-linear-label','growth-linear-point'],'phases':['compare']},
            'doubling':{'meaning':'doubling exponent or subexponential-reference growth curve','targets':['doubling-curve','doubling-label','doubling-point','growth-doubling-curve','growth-doubling-label','growth-doubling-point'],'phases':['compare']}})
        base=condition(r'2^{2k}\le n<2^{2(k+1)},\quad d\in\mathbb N_{>0}')
        source,rows,units=source_rows(BOUNDS,[r'(2^{2(k+1)})^d=2^{2d(k+1)}',r'\sqrt{2^{2k}}=2^k',r'2^{2^k}'])
        chain,cr,cu=source_rows(CHAIN,[r'2^{2d(k+1)}',r'2^{2^k}',r'2^{\sqrt{n}}.'])
        kcondition=condition(r'k\ge k_0(d)')
        dominance=source_equation(r'2^k>2d(k+1)',font_size=46)
        comparison_tex=r'\begin{aligned}2^{k+1}&=2\cdot2^k\\2d(k+2)&=2d(k+1)+2d\end{aligned}'
        comparison_tagged,_=tagged_tex(comparison_tex,['2^k','2d(k+1)'])
        comparison=source_equation(comparison_tagged,font_size=46)
        line=MathNumberLine(x_range=(-.15,1.15),length=4.0,ticks=((0,r'2^{2k}'),(.55,'n'),(1,r'2^{2(k+1)}')))
        closed=Dot(line.n2p(0),radius=.065,color=Palette.TEXT)
        opened=Circle(radius=.065,color=Palette.TEXT,stroke_width=2,fill_color='#FFFFFF',fill_opacity=1).move_to(line.n2p(1))
        point=Dot(line.n2p(.55),radius=.055,color=Palette.TEXT)
        upper_arrow=NotchedArrow(line.n2p(.55)+DOWN*1.,line.n2p(1)+DOWN*1.,color=Palette.TEXT)
        lower_arrow=NotchedArrow(line.n2p(.55)+DOWN*1.45,line.n2p(0)+DOWN*1.45,color=Palette.TEXT)
        basic=VGroup(line,closed,opened,point)
        interval=VGroup(basic,upper_arrow,lower_arrow)
        objects=dict(base=base,upper=rows[0],root=rows[1],lower=rows[2],comparison=comparison,kcondition=kcondition,
          dominance=dominance,chain1=cr[0],chain2=cr[1],chain3=cr[2],basic=basic,upper_arrow=upper_arrow,lower_arrow=lower_arrow)
        poses={}
        # Preserve the original source row/& positions, then translate readable
        # prefixes together. The schematic n dot remains fixed on its line.
        move_visible_center(source,[2.8,self._content_center_y(),0]);base.next_to(source,UP,buff=.4)
        move_visible_center(interval,[-3.8,self._content_center_y(),0])
        for name,keys in [('intro',['base']),('upper',['base','upper']),('lower',['base','upper','root','lower'])]:
            group=VGroup(*(objects[k] for k in keys));shift=np.array([2.8,self._content_center_y(),0])-center(group)
            for k in keys:objects[k].shift(shift)
            self.prepare_layout([LayoutBlock('interval',interval,role='figure'),LayoutBlock(name,group)],placement='fixed',separate=[('interval',name)],min_gap=.5)
            poses[name]={k:(1.,tuple(center(objects[k])[:2])) for k in ['base','upper','root','lower']}
            for k in keys:objects[k].shift(-shift)
        chain_origins=[center(row).copy() for row in cr]
        for name,keys in [('comparison',['base','comparison']),('dominance',['base','kcondition','dominance']),
           ('chain1',['base','kcondition','dominance','chain1']),('chain2',['base','kcondition','dominance','chain1','chain2']),
           ('chain3',['base','kcondition','dominance','chain1','chain2','chain3'])]:
            # Chain rows retain their authored relation column as one block.
            if name.startswith('chain'):
                for row,origin in zip(cr,chain_origins):row.shift(origin-center(row))
                count=int(name[-1]); stack=VGroup(base,kcondition,dominance,VGroup(*cr[:count])).arrange(DOWN,buff=.3)
                move_visible_center(stack,[3.1,self._content_center_y(),0]);capture(self,objects,poses,name,keys)
            else:
                group=VGroup(*(objects[k] for k in keys)).arrange(DOWN,buff=.3)
                move_visible_center(group,[3.1,self._content_center_y(),0]);capture(self,objects,poses,name,keys)
        # Reserved diagram stages prevent future arrows shifting the first line.
        diagram_poses={}
        for name,group in [('intro',basic),('upper',VGroup(basic,upper_arrow)),('lower',interval)]:
            d=self._content_center_y()-center(group)[1]
            diagram_poses[name]={k:(1.,(0.,d)) for k in ('basic','upper_arrow','lower_arrow')}
        # Geometry maps for source rows use their actual authored centres.
        allowed={'intro':['base','upper','root','lower'],'upper':['base','upper','root','lower'],
          'lower':['base','upper','root','lower'],'comparison':['base','comparison'],'dominance':['base','kcondition','dominance'],
          'chain1':['base','kcondition','dominance','chain1','chain2','chain3'],
          'chain2':['base','kcondition','dominance','chain1','chain2','chain3'],
          'chain3':['base','kcondition','dominance','chain1','chain2','chain3']}
        poses={name:{k:poses[name][k] for k in keys} for name,keys in allowed.items()}
        # Source future states not currently visible are positioned before Write.
        mathobjects={k:v for k,v in objects.items() if k not in ('basic','upper_arrow','lower_arrow')}
        pose=controller(self,mathobjects,poses);pose.apply('intro',[],seconds=.5)
        dp=PoseController(self,{'basic':Part(basic),'upper_arrow':Part(upper_arrow),'lower_arrow':Part(lower_arrow)},diagram_poses,{k:(1.,(0.,0.)) for k in diagram_poses['intro']})
        # A diagram alone starts centrally; the same line moves left when its
        # mathematical interval condition is introduced.
        center_delta=np.array([0,self._content_center_y(),0])-center(basic)
        diagram_poses['center']={k:(1.,tuple(center_delta[:2])) for k in ('basic','upper_arrow','lower_arrow')}
        dp.apply('center',[],seconds=.5)
        chart=ExponentComparison(shifted=True).place_at([-3.25,self._content_center_y(),0])
        growth=ExponentComparison(growth=True).place_at([0,self._content_center_y(),0])
        growth_result=source_equation(r'n^d<2^{\sqrt n}',font_size=46)
        growth_condition=condition(r'd\in\mathbb N_{>0},\quad n\ge n_0(d)')
        growth_result.next_to(growth,DOWN,buff=.22);growth_condition.next_to(growth_result,DOWN,buff=.16)
        group=VGroup(growth,growth_result,growth_condition);delta=np.array([0,self._content_center_y(),0])-center(group)
        growth.place_at(center(growth)+delta);growth_result.shift(delta);growth_condition.shift(delta)
        targets={'linear-point':chart.p_linear,'doubling-point':chart.p_doubling,'growth-linear-point':growth.p_linear,'growth-doubling-point':growth.p_doubling,'linear-curve':chart.curve_linear,'linear-label':chart.linear_label,
                 'doubling-curve':chart.curve_doubling,'doubling-label':chart.doubling_label,
                 'growth-linear-curve':growth.curve_linear,'growth-linear-label':growth.linear_label,
                 'growth-doubling-curve':growth.curve_doubling,'growth-doubling-label':growth.doubling_label}
        self.prepare_layout([LayoutBlock('exponent-chart',chart,role='figure'),LayoutBlock('exponent-tags',chart.future_tags,role='figure'),
                             LayoutBlock('growth-chart',growth,role='figure'),LayoutBlock('growth-tags',growth.future_tags,role='figure'),
                             LayoutBlock('growth-result',growth_result),LayoutBlock('growth-condition',growth_condition,role='condition')],
                            placement='fixed',style_bindings=self.color_roles.bindings('compare',targets))
        director=BeatDirector(self,__file__)
        for n,m in [('condition',VGroup(base,kcondition)),('interval',interval),('upper',rows[0]),('root',rows[1]),('lower',rows[2]),
                    ('comparison',comparison),('dominance',dominance),('chain1',cr[0]),('chain2',cr[1]),('chain3',cr[2])]:director.register(n,m)
        compare_rows=[row for row,_ in comparison._source_rows]
        for name,mob in [('chart',chart.core),('linear-graph',chart.linear),('doubling-graph',chart.doubling),
                         ('double-row',compare_rows[0]),('linear-row',compare_rows[1]),
                         ('growth-chart',growth.core),('growth-linear',growth.linear),('growth-doubling',growth.doubling),
                         ('growth-result',growth_result),('growth-condition',growth_condition)]:director.register(name,mob)
        em=Emphasis(self)
        em.plan_relation('s18-double',cue='S18.B171',reason='두배증가항등식과실제두배곡선을함께선택한다.',
                         pairs={'formula':(compare_rows[0],comparison),'graph':(chart.doubling,chart.context)})
        em.plan_relation('s18-linear',cue='S18.B171',reason='고정증분2d와선형지수곡선을함께선택한다.',
                         pairs={'formula':(compare_rows[1],comparison),'graph':(chart.linear,chart.context)})
        em.plan('s18-upper',cr[0],cue='S18.B172',kind='pulse',reason='현재읽는최대한크게잡은다항식상계를선택한다.')
        em.plan('s18-lower',cr[2],cue='S18.B172',kind='pulse',reason='현재읽는준지수하계와완성한부등식사슬을연결한다.')
        em.plan('s18-reported',growth.doubling,cue='S18.B175',kind='contrast',context=growth.context,
                reason='가정된준지수상계의참조함수를읽는다. 실제시간의하한을주장하지않는다.')
        em.plan('s18-polynomial',growth.linear,cue='S18.B175',kind='contrast',context=growth.context,
                reason='다항시간보장을얻은것과구별해야할다항참조함수를읽는다.')
        for sid in range(169,176):
            bid=f'S18.B{sid}'
            with director.beat(bid),AudioCueBudget(self,bid,min_reading=.2) as cue:
                if sid==169:
                    def show_condition():
                        dp.apply('intro',['basic'],seconds=.5)
                        self.play(InkWrite(base),run_time=.5)
                    acts=[('open',cue.operation(lambda:[*line.entrance(),Create(closed),Create(opened),Create(point)],retains=('interval',)),.5),
                          ('condition',cue.operation(TimedCall(self,show_condition,(.5,.5)),retains=('condition',)))]
                    visible={'interval':basic,'right':base}
                elif sid==170:
                    def upper():
                        dp.apply('upper',['basic'],seconds=.5,added_animations=[Create(upper_arrow)])
                        pose.apply('upper',['base'],seconds=.5,introduction_factory=lambda:[InkWrite(rows[0])])
                    def lower():
                        pose.apply('lower',['base','upper'],seconds=.3)
                        self.play(InkWrite(rows[1]),InkWrite(rows[2]),run_time=.5)
                    acts=[('upper',cue.operation(TimedCall(self,upper,(.5,.5)),retains=('upper',))),
                          ('lower',cue.operation(TimedCall(self,lower,(.3,.5)),retains=('lower',))),
                          ('left',cue.operation(TimedCall(self,lambda:dp.apply('lower',['basic','upper_arrow'],seconds=.5,added_animations=[Create(lower_arrow)]),.5),retains=('interval',)))]
                    visible={'interval':interval,'right':VGroup(base,*rows)}
                elif sid==171:
                    def compare():
                        self.play(FadeOut(interval),*[FadeOut(row) for row in rows],run_time=.2)
                        pose.apply('comparison',['base'],seconds=.5,introduction_factory=lambda:[InkWrite(comparison)])
                        self.play(*chart.entrance(),run_time=.5)
                    acts=[('comparison',cue.operation(TimedCall(self,compare,(.2,.5,.5)),retains=('comparison',))),
                          ('double',em.action('s18-double')),
                          ('step',cue.operation(lambda:chart.animations_to(5),retains=('chart',)),.5),
                          ('linear',em.action('s18-linear')),
                          ('grow',cue.operation(lambda:chart.animations_to(6),retains=('chart',)),.5)]
                    visible={'chart':chart,'proof':VGroup(base,comparison)}
                elif sid==172:
                    def show_dom():
                        em.clear_contrast(run_time=.25)
                        self.play(FadeOut(comparison),run_time=.2)
                        pose.apply('dominance',['base'],seconds=.5,introduction_factory=lambda:[InkWrite(kcondition),InkWrite(dominance)])
                    def show1():
                        pose.apply('chain1',['base','kcondition','dominance'],seconds=.3)
                        self.play(InkWrite(cr[0]),run_time=.5)
                    def append_chain(pose_name,old,new,old_units,new_units,live):
                        box={}
                        with ExitStack() as stack:
                            def introduction():
                                anims,ghosts,targets=copy_row_animations(old,new,old_units,new_units)
                                box.update(ghosts=ghosts,targets=targets)
                                stack.enter_context(director.annotation(old,ghosts))
                                return anims
                            pose.apply(pose_name,live,seconds=.5,introduction_factory=introduction)
                            ghosts=box['ghosts'];targets=box['targets']
                            self.remove(ghosts,*ghosts.submobjects,*targets,new);self.add(new)
                    def show2():append_chain('chain2',cr[0],cr[1],cu[0],cu[1],['base','kcondition','dominance','chain1'])
                    def show3():append_chain('chain3',cr[1],cr[2],cu[1],cu[2],['base','kcondition','dominance','chain1','chain2'])
                    acts=[('dominance',cue.operation(TimedCall(self,show_dom,(.25,.2,.5)),retains=('dominance',))),
                      ('upper',cue.operation(TimedCall(self,show1,(.3,.5)),retains=('chain',))),
                      ('upper_focus',em.action('s18-upper')),
                      ('bridge',cue.operation(TimedCall(self,show2,.5),retains=('chain',))),
                      ('result',cue.operation(TimedCall(self,show3,.5),retains=('chain',))),
                      ('lower_focus',em.action('s18-lower'))]
                    visible={'chart':chart,'proof':VGroup(base,kcondition,dominance,*cr)}
                elif sid==173:
                    def growth_entrance():
                        return Succession(AnimationGroup(FadeOut(chart),FadeOut(base),FadeOut(kcondition),FadeOut(dominance),*[FadeOut(row) for row in cr],run_time=.2),
                            AnimationGroup(*growth.entrance(),InkWrite(growth_result,lag_ratio=0,run_time=.3),InkWrite(growth_condition,lag_ratio=0,run_time=.3),run_time=.5))
                    acts=[('read_conclusion','완성한일반n부등식의결론항을먼저읽는다.'),
                          ('growth',cue.operation(growth_entrance,retires=('chain',),retains=('growth',)),.7)]
                    visible={'growth':growth,'result':VGroup(growth_result,growth_condition)}
                elif sid==174:
                    acts=[('separate',cue.operation(lambda:growth.animations_to(14),retains=('growth',)),.5)]
                    visible={'growth':growth,'result':VGroup(growth_result,growth_condition)}
                else:
                    acts=[('reported',em.action('s18-reported')),('heavier',cue.operation(lambda:growth.animations_to(16),retains=('growth',)),.5),('polynomial',em.action('s18-polynomial'))]
                    visible={'growth':growth,'result':VGroup(growth_result,growth_condition)}
                cue.run(acts);cue.result_ready();cue.finish(hold_reason='수식은일반d의증명,그래프는명시한d=3참조함수의유한예시이다. 실제알고리즘의시간이나하한을측정한그림이아니다.')
                self.checkpoint(f'beat-{sid}',visible,centered=list(visible) if sid>=171 else [],separate=[('interval','right')] if sid<=170 else [],min_gap=.5)
