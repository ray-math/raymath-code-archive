import scene_bootstrap  # noqa: F401
"""Adapted from source_derivation.py and central_evidence_followup.py.
The scene declares source mathematics and measured speech actions. Existing
source_equation, layout_equation_rows, PoseController and AudioCueBudget own
source rows, complete-state reservation, live affine motion and the audio clock.
"""
import json
import math
from dataclasses import replace
from pathlib import Path
import numpy as np
from manim import VGroup,MathTex,FadeIn,FadeOut,Succession,AnimationGroup,Create,DOWN,RIGHT,Line,UpdateFromAlphaFunc,config
from templates import (LayoutTemplateScene,LayoutBlock,InkWrite,source_equation,
    named_equation,size_equation_states,layout_equation_rows,EquationMorph,
    BeatDirector,AudioCueBudget)
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.recipes.source_derivation import tagged_tex,copy_row_animations
from scene_library.templates.bounds import center,move_visible_center,arrange_visible
from style import Palette,ColorRoles,GraphLayer
from audio_parts import TimedCall
from drawing import MathAxes,PointMark
from scene_library.drawing.labels import protect_label


def eq(units):return named_equation(units,font_size=44)
def condition(tex):return source_equation(tex,font_size=30)

def source_rows(tex,units):
    tagged,_=tagged_tex(tex,units);block=source_equation(tagged,font_size=44)
    rows,unit_rows=zip(*block._source_rows)
    return block,list(rows),list(unit_rows)

def pose_state(scene,objects,poses,name,visible,*,alignment='center',row_gap=.42):
    # The explicit visible list owns this phase; no future target is inferred.
    group=VGroup(*(objects[k] for k in visible))
    if alignment=='relation':
        layout_equation_rows(scene,[objects[k] for k in visible[1:]],alignment='relation',anchors=[1]*(len(visible)-1),condition=objects[visible[0]],preferred=44,row_gap=row_gap,condition_gap=.35)
    else:
        group.arrange(DOWN,buff=row_gap)
        move_visible_center(group,[3.1,scene._content_center_y(),0])
    move_visible_center(group,[3.1,scene._content_center_y(),0])
    scene.prepare_layout([LayoutBlock(name,group)],placement='fixed')
    poses[name]={key:(1.,tuple(center(mob)[:2])) for key,mob in objects.items()}

def capture(scene,objects,poses,name,visible):
    scene.prepare_layout([LayoutBlock(name,VGroup(*(objects[k] for k in visible)))],placement='fixed')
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

class Manim016Scene(LayoutTemplateScene):
    def construct(self):
        self.color_roles=ColorRoles({},contracts={})
        intro=eq([('sub',r'2^{\sqrt n}')])
        pair=eq([('sub',r'2^{\sqrt n}'),('poly',r'\qquad n^3')])
        c1=condition(r'n=2^{10}')
        p1a=eq([('lhs',r'n^3'),('eq','='),('plug',r'(2^{10})^3')])
        p1b=eq([('lhs',r'n^3'),('eq','='),('plug',r'(2^{10})^3'),('result',r'=2^{30}')])
        s1a=eq([('lhs',r'2^{\sqrt n}'),('eq','='),('plug',r'2^{2^5}')])
        s1b=eq([('lhs',r'2^{\sqrt n}'),('eq','='),('plug',r'2^{2^5}'),('result',r'=2^{32}')])
        r1=eq([('fraction',r'\frac{2^{32}}{2^{30}}'),('eq','='),('result','4')])
        c2=condition(r'n=2^{12}')
        p2=eq([('lhs',r'n^3'),('eq','='),('result',r'2^{36}')])
        s2a=eq([('lhs',r'2^{\sqrt n}'),('eq','='),('plug',r'2^{2^6}')])
        s2b=eq([('lhs',r'2^{\sqrt n}'),('eq','='),('plug',r'2^{2^6}'),('result',r'=2^{64}')])
        r2=eq([('fraction',r'\frac{2^{64}}{2^{36}}'),('eq','='),('result',r'2^{28}')])
        wide=eq([('poly',r'n^{100}'),('question',r'\mathrel{\overset{?}{<}}'),('sub',r'2^{\sqrt n}')])
        intro[0].set_color(Palette.BLUE);pair[0].set_color(Palette.BLUE);pair[1].set_color(Palette.PLUM);wide[2].set_color(Palette.BLUE)
        objects=dict(intro=intro,pair=pair,c1=c1,p1a=p1a,p1b=p1b,s1a=s1a,s1b=s1b,r1=r1,
                     c2=c2,p2=p2,s2a=s2a,s2b=s2b,r2=r2,wide=wide)
        poses={}
        for name,keys in [('intro',['intro']),('pair',['pair']),('input1',['c1']),('poly1a',['c1','p1a']),
          ('poly1b',['c1','p1b']),('sub1a',['c1','p1b','s1a']),('sub1b',['c1','p1b','s1b']),
          ('ratio1',['c1','p1b','s1b','r1']),('input2',['c2']),('poly2',['c2','p2']),
          ('sub2a',['c2','p2','s2a']),('sub2b',['c2','p2','s2b']),('ratio2',['c2','p2','s2b','r2']),('wide',['wide'])]:
            pose_state(self,objects,poses,name,keys,alignment='relation' if name.startswith(('poly','sub','ratio')) else 'center')
        # The ratio is a new reading state after the completed calculation.
        # Retiring old calculation rows first avoids crossing their moving ink.
        for name,keys in [('ratio1',['c1','r1']),('ratio2',['c2','r2'])]:
            pose_state(self,objects,poses,name,keys)
        row1=VGroup(c1,r1).arrange(RIGHT,buff=.3)
        row2=VGroup(c2,r2).arrange(RIGHT,buff=.3)
        rows=VGroup(row1,row2).arrange(DOWN,buff=.7)
        move_visible_center(rows,[3.1,self._content_center_y(),0])
        capture(self,objects,poses,'compare',['c1','r1','c2','r2'])
        # Replace every unselected map by its last safe pose, and retain only the
        # intended targets in each transition. Hidden alternate states stay hidden.
        wanted={'intro':['intro'],'pair':['pair'],'input1':['c1'],'poly1a':['c1','p1a'],
          'poly1b':['c1','p1b'],'sub1a':['c1','p1b','s1a'],'sub1b':['c1','p1b','s1b'],
          'ratio1':['c1','r1'],'input2':['c2'],'poly2':['c2','p2'],
          'sub2a':['c2','p2','s2a'],'sub2b':['c2','p2','s2b'],'ratio2':['c2','r2'],
          'compare':['c1','r1','c2','r2'],'wide':['wide']}
        poses={name:{k:poses[name][k] for k in keys} for name,keys in wanted.items()}
        # A named append keeps the original prefix intact. Reserve its final
        # prefix centre separately, so the new relation cannot cross old ink.
        from scene_library.assembly.poses import _fit,_frame_points
        for phase,old_key,new_key in [('poly1b','p1a','p1b'),('sub2b','s2a','s2b')]:
            old,new=objects[old_key],objects[new_key]
            if tuple(old._equation_keys)!=tuple(new._equation_keys[:len(old)]):
                raise ValueError('Append must preserve the exact named prefix units')
            prefix=VGroup(*new[:len(old)])
            scale,_=_fit(_frame_points(old),_frame_points(prefix))
            if abs(scale-1.)>1e-7:raise ValueError('Same-level append prefix changed size')
            offset=center(prefix)-center(new)
            x,y=poses[phase][new_key][1]
            poses[phase][old_key]=(1.,(x+float(offset[0]),y+float(offset[1])))
        axes=MathAxes(x_range=(0,4352),y_range=(0,70),x_length=4.7,y_length=2.8,
                      x_ticks=(1024,4096),y_ticks=(16,32,48,64))
        axes._declared_axis_symbols={'x':'n','y':r'\log_2 T'}
        axes._equal_units_required=False
        axes._scale_reason='Vertical position explicitly measures log₂ of the operation count, so the gap is an exponent difference.'
        axes.refresh_display()
        pcurve=axes.plot(lambda n:3*math.log2(n),x_range=(1,4096,16),color=Palette.PLUM)
        scurve=axes.plot(lambda n:math.sqrt(n),x_range=(1,4096,16),color=Palette.BLUE)
        plabel=MathTex(r'T(n)=n^3',font_size=30,color=Palette.PLUM)
        slabel=MathTex(r'T(n)=2^{\sqrt n}',font_size=30,color=Palette.BLUE)
        legends=VGroup(plabel,slabel).arrange(RIGHT,buff=.35,aligned_edge=DOWN).next_to(axes,[0,1,0],buff=.3)
        graph=VGroup(axes,scurve,slabel)
        guide=Line(axes.c2p(1024,0),axes.c2p(1024,66),color=Palette.GUIDE,stroke_width=1.8)
        marker_style=replace(axes.drawing_style,pt_unit=.025,curve_width=2.)
        pmark=PointMark(axes,id='poly-value',xy=(1024,30),marker='closed',color=Palette.PLUM,style=marker_style)
        smark=PointMark(axes,id='sub-value',xy=(1024,32),marker='closed',color=Palette.BLUE,style=marker_style)
        gap1line=Line(axes.c2p(1024,30),axes.c2p(1024,32),color=Palette.TEXT,stroke_width=4)
        gap1label=MathTex(r'\Delta=2',font_size=28,color=Palette.TEXT).next_to(gap1line,[0,1,0],buff=.4)
        gap1=VGroup(gap1line,gap1label)
        gap2line=Line(axes.c2p(4096,36),axes.c2p(4096,64),color=Palette.TEXT,stroke_width=3)
        gap2label=MathTex(r'\Delta=28',font_size=28,color=Palette.TEXT).next_to(gap2line,[-1,0,0],buff=.16)
        gap2=VGroup(gap2line,gap2label)
        protect_label(gap1label,background_color=config.background_color,z_index=GraphLayer.LABEL)
        protect_label(gap2label,background_color=config.background_color,z_index=GraphLayer.LABEL)
        poly_display=VGroup(pcurve,plabel)
        guide.set_z_index(GraphLayer.GUIDE)
        for curve in (pcurve,scurve):curve.set_z_index(GraphLayer.CURVE)
        for mark in (pmark,smark):mark.set_z_index(GraphLayer.POINT)
        for line in (gap1line,gap2line):line.set_z_index(GraphLayer.GUIDE)
        for label in (plabel,slabel,gap1label,gap2label):label.set_z_index(GraphLayer.LABEL)
        complete_graph=VGroup(graph,poly_display,guide,pmark,smark,gap1,gap2)
        move_visible_center(complete_graph,[-3.25,self._content_center_y(),0])
        # The same-function points always use actual transformed axes.c2p.
        p1a[0].set_color(Palette.PLUM);p1b[0].set_color(Palette.PLUM);p2[0].set_color(Palette.PLUM)
        for row in (s1a,s1b,s2a,s2b):row[0].set_color(Palette.BLUE)
        self.color_roles=ColorRoles({'poly':Palette.PLUM,'sub':Palette.BLUE},contracts={
            'poly':{'meaning':'n³ operation count, its semilog curve, marker and source lhs','targets':['pcurve','plabel','pmark','p1a','p1b','p2','pairpoly'],'phases':['comparison']},
            'sub':{'meaning':'2^(sqrt n) count, its semilog curve, marker and source lhs','targets':['scurve','slabel','smark','s1a','s1b','s2a','s2b','intro','pairsub','widesub'],'phases':['comparison']}})
        bindings=self.color_roles.bindings('comparison',dict(pcurve=pcurve,plabel=plabel,pmark=pmark,
            p1a=p1a[0],p1b=p1b[0],p2=p2[0],scurve=scurve,slabel=slabel,smark=smark,
            s1a=s1a[0],s1b=s1b[0],s2a=s2a[0],s2b=s2b[0],intro=intro[0],pairsub=pair[0],widesub=wide[2],pairpoly=pair[1]))
        gids={id(m) for m in complete_graph.get_family()}
        self.prepare_layout([LayoutBlock('growth-graph',complete_graph,role='figure')],placement='fixed',style_bindings=[b for b in bindings if id(b.target) in gids])
        self.prepare_layout([LayoutBlock('source-equations',VGroup(intro,pair,p1a,p1b,p2,s1a,s1b,s2a,s2b,wide),preferred_font_size=44,min_font_size=44,max_font_size=44)],placement='fixed',style_bindings=[b for b in bindings if id(b.target) not in gids])
        pose=controller(self,objects,poses)
        # Set the initial hidden ink to the actual first phase without animation.
        pose.apply('intro',[],seconds=.5)
        director=BeatDirector(self,__file__)
        for name,mob in [('intro',intro),('pair',pair),('c1',c1),('p1',VGroup(p1a,p1b)),('s1',VGroup(s1a,s1b)),('r1',r1),
          ('c2',c2),('p2',p2),('s2',VGroup(s2a,s2b)),('r2',r2),('wide',wide),('graph',graph),('poly_curve',poly_display),('guide',guide),('pmark',pmark),('smark',smark),('gap1',gap1),('gap2',gap2)]:director.register(name,mob)
        def append_result(phase,live,old,new):
            pose.apply(phase,live,seconds=.2)
            # The untouched source ink is already in the destination prefix slot.
            # Only the complete authored new term writes during the last .3s.
            self.play(InkWrite(new[len(old)]),*([FadeIn(pmark)] if phase=='poly1b' else []),run_time=.3)
            self.remove(old,new[len(old)])
            self.add(new)
        def marker_move(mark,start,end,fn):
            def update(mob,alpha):
                n=(1-alpha)*start+alpha*end;mob.set_coordinates((n,fn(n)))
            return UpdateFromAlphaFunc(mark,update)
        def guide_move():
            def update(mob,alpha):
                n=1024+(4096-1024)*alpha;mob.put_start_and_end_on(axes.c2p(n,0),axes.c2p(n,66))
            return UpdateFromAlphaFunc(guide,update)
        def ratio_state(name,condition_key,retired,result,gap):
            self.play(*(FadeOut(objects[k]) for k in retired),run_time=.2)
            pose.apply(name,[condition_key],seconds=.3,introduction_factory=lambda:[InkWrite(result),Create(gap[0]),InkWrite(gap[1])])
        visible=[]
        for sid in range(157,165):
            bid=f'S16.B{sid}'
            with director.beat(bid),AudioCueBudget(self,bid,min_reading=.2) as cue:
                if sid==157:
                    # A deferred entrance factory keeps the opening visible
                    # from frame one; its second stage begins after axes finish.
                    acts=[('open',cue.operation(lambda:Succession(
                        AnimationGroup(*axes.entrance(),run_time=.35),
                        AnimationGroup(Create(scurve),InkWrite(slabel),InkWrite(intro),run_time=.35)
                    ),retains=('intro',)),.7)];visible=[intro]
                elif sid==158:
                    # Preparing an absent target is instantaneous and owns no play.
                    pose.apply('pair',[],seconds=.5)
                    acts=[('poly',cue.operation(lambda:[EquationMorph(intro,pair,intent='generalize',preserve_target=True),Create(pcurve),InkWrite(plabel)],retains=('pair',)),.5)];visible=[pair]
                elif sid==159:
                    pose.apply('input1',[],seconds=.5)
                    acts=[('input',cue.operation(lambda:[Succession(FadeOut(pair,run_time=.1),InkWrite(c1,run_time=.2)),Create(guide)],retains=('c1',)),.3),
                     ('poly',cue.operation(TimedCall(self,lambda:pose.apply('poly1a',['c1'],seconds=.5,introduction_factory=lambda:[InkWrite(p1a)]),.5),retains=('p1',))),
                     ('poly_result',cue.operation(TimedCall(self,lambda:append_result('poly1b',['c1','p1a'],p1a,p1b),(.2,.3)),retains=('p1',))),
                     ('sub',cue.operation(TimedCall(self,lambda:pose.apply('sub1a',['c1','p1b'],seconds=.5,introduction_factory=lambda:[InkWrite(s1a)]),.5),retains=('s1',))),
                     ('sub_result',cue.operation(TimedCall(self,lambda:pose.apply('sub1b',['c1','p1b'],seconds=.5,introduction_factory=lambda:[EquationMorph(s1a,s1b,intent='generalize',preserve_target=True),FadeIn(smark)]),.5),retains=('s1',)))]
                    visible=[c1,p1b,s1b]
                elif sid==160:
                    acts=[('gap',cue.operation(TimedCall(self,lambda:ratio_state('ratio1','c1',['p1b','s1b'],r1,gap1),(.2,.3)),retains=('r1',)))];visible=[c1,r1]
                elif sid==161:
                    pose.apply('input2',[],seconds=.5)
                    acts=[('input',cue.operation(lambda:[Succession(FadeOut(VGroup(c1,r1),run_time=.1),InkWrite(c2,run_time=.2)),guide_move()],retains=('c2',)),.3),
                     ('poly',cue.operation(TimedCall(self,lambda:pose.apply('poly2',['c2'],seconds=.5,introduction_factory=lambda:[InkWrite(p2)],added_animations=[marker_move(pmark,1024,4096,lambda n:3*math.log2(n))]),.5),retains=('p2',))),
                     ('sub',cue.operation(TimedCall(self,lambda:pose.apply('sub2a',['c2','p2'],seconds=.5,introduction_factory=lambda:[InkWrite(s2a)],added_animations=[marker_move(smark,1024,4096,math.sqrt)]),.5),retains=('s2',))),
                     ('result',cue.operation(TimedCall(self,lambda:append_result('sub2b',['c2','p2','s2a'],s2a,s2b),(.2,.3)),retains=('s2',)))]
                    visible=[c2,p2,s2b]
                elif sid==162:
                    acts=[('gap',cue.operation(TimedCall(self,lambda:ratio_state('ratio2','c2',['p2','s2b'],r2,gap2),(.2,.3)),retains=('r2',)))];visible=[c2,r2]
                elif sid==163:
                    def compare():
                        # Retire the condition before the fraction crosses its
                        # old slot; restore it only at the safe comparison pose.
                        self.play(FadeOut(c2),run_time=.1)
                        pose.apply('compare',['r2'],seconds=.5)
                        self.play(FadeIn(c1),FadeIn(r1),FadeIn(c2),run_time=.2)
                    acts=[('compare',cue.operation(TimedCall(self,compare,(.1,.5,.2)),retains=('comparison',)))];visible=[c1,r1,c2,r2]
                else:
                    pose.apply('wide',[],seconds=.5)
                    acts=[('wide',cue.operation(lambda:Succession(FadeOut(VGroup(c1,r1,c2,r2),run_time=.2),InkWrite(wide,run_time=.5)),retains=('wide',)),.7)];visible=[wide]
                cue.run(acts);cue.result_ready();cue.finish(hold_reason='현재 원문 문장은 방금 준비한 정확한 계산 또는 두 입력의 격차를 읽는다.')
                left=[graph]
                if sid>=158:left.append(poly_display)
                if sid>=159:left.extend([guide,pmark,smark])
                if sid>=160:left.append(gap1)
                if sid>=162:left.append(gap2)
                self.checkpoint(f'beat-{sid}',{'graph':VGroup(*left),'calculation':VGroup(*visible)},separate=[('graph','calculation')],min_gap=.35)
