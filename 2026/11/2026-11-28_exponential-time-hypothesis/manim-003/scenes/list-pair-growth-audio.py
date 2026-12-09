import scene_bootstrap  # noqa: F401

"""source_derivation.py adapted to measured list/pair-count speech.
The diagram supplies only mathematical element identifiers; N is people count
here, not the later input-bit-length definition outside this approved group.
"""
import numpy as np
from manim import VGroup,Rectangle,MathTex,Dot,VMobject,FadeIn,FadeOut,Succession,RIGHT,DOWN
from templates import (LayoutTemplateScene,LayoutBlock,BeatDirector,AudioCueBudget,
                       source_equation,named_equation,size_equation_states,InkWrite,
                       EquationMorph,Emphasis)
from scene_library.templates.bounds import center,move_visible_center
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.templates.views import PieceRearrangement
from scene_library.recipes.source_derivation import tagged_tex
from drawing import NotchedArrow
from style import Palette
from audio_parts import TimedCall
from bulb_part import Bulb

def indexed_list(labels):
    cards=VGroup()
    for tex in labels:
        border=Rectangle(width=1.8,height=.48,color=Palette.TEXT,stroke_width=2)
        name=MathTex(tex,font_size=30,color=Palette.TEXT).move_to(border)
        cards.add(VGroup(border,name))
    cards.arrange(DOWN,buff=.14)
    tag=MathTex('N',font_size=32,color=Palette.TEXT).next_to(cards,[0,1,0],buff=.2)
    return VGroup(cards,tag)

def point_grid(n,step,radius):
    return VGroup(*(Dot([(j-(n-1)/2)*step,((n-1)/2-i)*step,0],radius=radius,color=Palette.TEXT)
                    for i in range(n) for j in range(n)))

class Manim003Scene(LayoutTemplateScene):
    def construct(self):
        cy=self._content_center_y();left,right=self._safe_x_bounds();bottom,top=self._content_y_bounds()
        listA=indexed_list((r'x_1',r'x_2',r'\vdots',r'x_N'))
        listB=indexed_list((r'x_{N+1}',r'x_{N+2}',r'\vdots',r'x_{2N}'))
        # N is introduced by the actual first "대문자 엔" in sentence 47.
        # The opening uses the same cards, with only x_N and the N tag withheld.
        initial_list=VGroup(*(row[0] for row in listA[0]),*(row[1] for row in listA[0][:-1]))
        count_labels=VGroup(listA[0][-1][1],listA[1])
        listA.shift(np.array([0,cy,0])-center(initial_list))
        move_visible_center(listB,[-2.0,cy,0])
        self.prepare_layout([LayoutBlock('list-opening',initial_list,role='figure')],placement='fixed',centered=['list-opening'])
        # Complete poses and actual future variants are prepared before caching.
        listA.shift([-3.1,0,0]);self.prepare_layout([LayoutBlock('list-left',listA,role='figure')],placement='fixed');listA.shift([3.1,0,0])
        listA.shift([-4.25,0,0]);self.prepare_layout([LayoutBlock('doubled-list',VGroup(listA,listB),role='figure')],placement='fixed');listA.shift([4.25,0,0])
        # Move only the already-visible cards before N is introduced. Animating
        # their complete future parent would add the absent N labels too early.
        linear_pose=PoseController(self,{'cards':Part(initial_list),'labels':Part(count_labels)},
            {'left':{'cards':(1.,(-3.1,0.)),'labels':(1.,(-3.1,0.))},
             'double':{'cards':(1.,(-4.25,0.)),'labels':(1.,(-4.25,0.))}},
            {'cards':(1.,(0.,0.)),'labels':(1.,(0.,0.))})
        one=source_equation('1');N=named_equation([('before','N')]);twice=named_equation([('before','N'),('map',r'\longmapsto'),('after','2N'),('ratio',r'\qquad\frac{2N}{N}=2')])
        product=named_equation([('x','N'),('times',r'\times'),('y','N')]);square=named_equation([('x','N'),('times',r'\times'),('y','N'),('equals','='),('power',r'N^2')])
        generic=named_equation([('candidate',r'2^n')])
        case10=named_equation([('input',r'n=10:\quad'),('candidate',r'2^{10}')])
        case20=named_equation([('input',r'n=20:\quad'),('candidate',r'2^{20}')])
        rt,_=tagged_tex(r'\begin{aligned}\frac{2^{20}}{2^{10}}=1024\end{aligned}',(r'2^{20}',r'2^{10}',r'=1024'));exp_ratio=source_equation(rt)
        comparison=source_equation(r'\begin{aligned}N&:\quad\frac{2N}{N}=2\\N^2&:\quad\frac{(2N)^2}{N^2}=4\\2^n&:\quad\frac{2^{20}}{2^{10}}=1024\end{aligned}')
        size_equation_states([one,N,twice,product,square,generic,case10,case20,exp_ratio,comparison],width=5.9,height=top-bottom,preferred=52)
        for name,mob in [('one',one),('N',N),('twice',twice),('product',product),('square',square)]:
            move_visible_center(mob,[3.1,cy,0]);self.prepare_layout([LayoutBlock(name,mob)],placement='fixed')
        for name,mob,y in [('generic',generic,cy),('case10',case10,cy+.8),
                           ('case20',case20,cy-.1),('exp-ratio',exp_ratio,cy-1.6),
                           ('comparison',comparison,cy)]:
            move_visible_center(mob,[3.1,y,0]);self.prepare_layout([LayoutBlock(name,mob)],placement='fixed')
        # Two generic N-element lists, then the one-person-to-N pairing view.
        X=indexed_list((r'x_1',r'x_2',r'\vdots',r'x_N'));Y=indexed_list((r'y_1',r'y_2',r'\vdots',r'y_N'))
        X.move_to([-1.4,cy,0]);Y.move_to([1.4,cy,0]);two_lists=VGroup(X,Y)
        move_visible_center(two_lists,[0,cy,0]);self.prepare_layout([LayoutBlock('two-lists',two_lists,role='figure')],placement='fixed',centered=['two-lists'])
        two_lists.shift([-3.1,0,0])
        pair_arrows=VGroup(*(NotchedArrow(X[0][0].get_right(),Y[0][i].get_left(),buff=.12) for i in (0,1,3)))
        self.prepare_layout([LayoutBlock('pairing',VGroup(two_lists,pair_arrows),role='figure'),LayoutBlock('square',square)],placement='fixed',separate=[('pairing','square')],min_gap=.7)
        two_lists.shift([3.1,0,0]);pair_pose=PoseController(self,{'lists':Part(two_lists)},{'left':{'lists':(1.,(-3.1,0.))}},{'lists':(1.,(0.,0.))})
        # Actual finite N=10/20 comparison: every dot is an ordered pair.
        grid100=point_grid(10,.28,.035);grid400=point_grid(20,.14,.018)
        move_visible_center(grid100,[-3.1,cy+.35,0]);move_visible_center(grid400,[3.1,cy+.35,0])
        n10=MathTex('N=10',font_size=32,color=Palette.TEXT).next_to(grid100,[0,1,0],buff=.28)
        n20=MathTex('N=20',font_size=32,color=Palette.TEXT).next_to(grid400,[0,1,0],buff=.28)
        value100=source_equation(r'10^2=100',font_size=52).next_to(grid100,DOWN,buff=.3)
        value400=source_equation(r'20^2=400',font_size=52).next_to(grid400,DOWN,buff=.3)
        ratio4=source_equation(r'\frac{400}{100}=4',font_size=52).move_to([0,cy-2.3,0])
        finite_ink=VGroup(grid100,grid400,n10,n20);finite_counts=VGroup(value100,value400)
        finite=VGroup(finite_ink,finite_counts,ratio4);move_visible_center(finite,[0,cy,0])
        self.prepare_layout([LayoutBlock('finite-pairs',finite)],placement='fixed',centered=['finite-pairs'])
        # The same supplied Bulb geometry now carries every exponential count.
        # Three shown variables plus an ellipsis are a representative n-row,
        # not a claim that every assignment or every variable is drawn here.
        n_lamps=VGroup(*(Bulb(on=on,canvas_height=1.5) for on in (True,False,True)))
        n_row=VGroup(n_lamps[0],n_lamps[1],MathTex(r'\cdots',font_size=48,color=Palette.TEXT),n_lamps[2]).arrange(RIGHT,buff=.32)
        n_label=MathTex('n',font_size=36,color=Palette.TEXT).next_to(n_row,DOWN,buff=.18)
        n_count=VGroup(n_label);n_figure=VGroup(n_row,n_count)
        move_visible_center(n_figure,[0,cy,0])
        all_on=n_row.copy()
        for lamp in (all_on[0],all_on[1],all_on[3]):lamp.set_state(True)
        self.prepare_layout([LayoutBlock('n-figure',n_figure,role='figure',variants=(VGroup(all_on,n_count.copy()),))],placement='fixed',centered=['n-figure'])
        row_center_shift=np.array([0,cy,0])-center(n_row)
        n_row.shift(row_center_shift)
        self.prepare_layout([LayoutBlock('n-row-opening',n_row,role='figure')],placement='fixed',centered=['n-row-opening'])
        n_pose=PoseController(self,{'row':Part(n_row),'count':Part(n_count)},
            {'n-center':{'row':(1.,(0.,0.)),'count':(1.,(0.,0.))},
             'split':{'row':(1.,(-3.1,0.)),'count':(1.,(-3.1,0.))}},
            {'row':(1.,tuple(row_center_shift[:2])),'count':(1.,(0.,0.))})
        small=Bulb(on=False,canvas_height=.85)
        first10=VGroup(*(small.copy() for _ in range(10))).arrange_in_grid(rows=2,cols=5,buff=(.15,.14))
        added10=VGroup(*(small.copy() for _ in range(10))).arrange_in_grid(rows=2,cols=5,buff=(.15,.14))
        for i,lamp in enumerate(first10):lamp.set_state(i%2==0)
        count_evidence=VGroup(case10,case20,exp_ratio).arrange(DOWN,buff=.4)
        move_visible_center(count_evidence,[3.1,cy,0])
        twenty=VGroup(first10,added10).arrange(DOWN,buff=.26)
        move_visible_center(twenty,[-3.1,cy+.12,0])
        future20=twenty.copy()
        for half in future20:
            for lamp in half:lamp.set_state(True)
        self.prepare_layout([LayoutBlock('twenty-bulbs',twenty,role='figure',variants=(future20,)),
                             LayoutBlock('count-evidence',count_evidence)],placement='fixed',separate=[('twenty-bulbs','count-evidence')],min_gap=.7)
        ten_shift=np.array([-3.1,cy,0])-center(first10)
        first10.shift(ten_shift)
        future10=first10.copy()
        for lamp in future10:lamp.set_state(True)
        self.prepare_layout([LayoutBlock('ten-bulbs',first10,role='figure',variants=(future10,))],placement='fixed')
        first10.shift(-ten_shift)
        count_pose=PoseController(self,{'first':Part(first10),'added':Part(added10)},
            {'ten':{'first':(1.,tuple(ten_shift[:2])),'added':(1.,(0.,0.))},
             'twenty':{'first':(1.,(0.,0.)),'added':(1.,(0.,0.))}},
            {'first':(1.,(0.,0.)),'added':(1.,(0.,0.))})
        count_pose.apply('ten',[],seconds=.5)
        linear=VGroup(listA,listB);linear_cost=VGroup(one,N,twice)
        pairs=VGroup(two_lists,pair_arrows,product,square,finite);exponential=VGroup(generic,case10,case20,exp_ratio)
        d=BeatDirector(self,__file__)
        for name,mob in [('linear',linear),('linear_cost',linear_cost),('pairs',pairs),('bulb-generic',n_figure),
                         ('bulb-ten',first10),('bulb-extra',added10),('exponential',exponential),('comparison',comparison)]:d.register(name,mob)
        em=Emphasis(self)
        em.plan('s03-new-ten-choices',added10,cue='S03.B053',kind='contrast',context=twenty,
                reason='입력을10에서20으로늘리며추가한10개전구의독립켜짐/꺼짐선택이1024배증가의원인임을읽는다')
        def replace(old,new,write=.5):
            self.play(*(FadeOut(x) for x in old),run_time=.2);self.play(InkWrite(new),run_time=write)
        def extend_named(old,new):
            # Existing semantic units settle before the newly added ink writes.
            old_keys=old._equation_keys;new_keys=new._equation_keys
            if not set(old_keys)<=set(new_keys):raise ValueError('Extension must retain all named units')
            PieceRearrangement(self,{key:old[i] for i,key in enumerate(old_keys)}).move(
                {key:new[new_keys.index(key)].get_center() for key in old_keys},run_time=.2)
            fresh=[new[i] for i,key in enumerate(new_keys) if key not in old_keys]
            self.play(*(InkWrite(unit) for unit in fresh),run_time=.3)
            self.remove(old,new,*old.submobjects,*new.submobjects);self.add(new)
        def double_lists():
            linear_pose.apply('double',['cards','labels'],seconds=.5);self.play(FadeIn(listB),run_time=.4)
        def enter_pairs():
            self.play(FadeOut(listA),FadeOut(listB),FadeOut(twice),run_time=.2);self.play(FadeIn(two_lists),run_time=.6)
        def enter_finite():
            self.play(FadeOut(two_lists),FadeOut(pair_arrows),FadeOut(square),run_time=.2);self.play(FadeIn(finite_ink),run_time=.6)
        def enter_power():
            self.play(FadeOut(finite_ink),FadeOut(finite_counts),FadeOut(ratio4),run_time=.2)
            self.play(FadeIn(n_row),run_time=.5)
        def switch_n(pattern):
            return [anim for lamp,on in zip(n_lamps,pattern) for anim in lamp.state_animations(on)]
        def show_n_count():
            n_pose.apply('n-center',['row'],seconds=.3,introduction_factory=lambda:[InkWrite(n_count)])
        def show_power():
            n_pose.apply('split',['row','count'],seconds=.5,added_animations=[InkWrite(generic)])
        def show_ten():
            self.play(EquationMorph(generic,case10,intent='generalize',preserve_target=True),
                      Succession(FadeOut(n_figure,run_time=.2),FadeIn(first10,run_time=.3)),run_time=.5)
            self.remove(n_row,n_count,n_figure)
        def double_bulbs():
            count_pose.apply('twenty',['first'],seconds=.5)
            self.play(FadeIn(added10),InkWrite(case20),run_time=.3)
        def show_ratio():
            self.play(InkWrite(exp_ratio),run_time=.5)
        def compare_growth():replace([case10,case20,exp_ratio],comparison,.6)
        with d.beat('S03.B046'):
            with AudioCueBudget(self,'S03.B046') as cue:
                cue.run([('opening',cue.operation(lambda:FadeIn(initial_list),retains=('linear',)),.6)])
                cue.finish(hold_reason='수학적 원소 표기로 된 명단을 읽으며 이름 찾기 예시를 도입한다')
                self.checkpoint('list-opening',{'list':initial_list},centered=['list'])
        with d.beat('S03.B047'):
            with AudioCueBudget(self,'S03.B047') as cue:
                cue.run([('read','현재의 일반N명 명단을 유지한다'),
                    ('shift',cue.operation(TimedCall(self,lambda:linear_pose.apply('left',['cards'],seconds=.5),.5),retains=('linear',))),
                    ('one',cue.operation(lambda:InkWrite(one),retains=('cost',)),.3),
                    ('size',cue.operation(lambda:InkWrite(count_labels),retains=('linear',)),.3),
                    ('total',cue.operation(TimedCall(self,lambda:replace([one],N),(.2,.5)),replaces=('cost',)))])
                cue.finish(hold_reason='한 항의 대조가 한 작업이고 N항의 최악 대조는 N번이라는 원문을 읽는다')
                self.checkpoint('linear-work',{'list':listA,'cost':N},separate=[('list','cost')],min_gap=.7)
        with d.beat('S03.B048'):
            with AudioCueBudget(self,'S03.B048') as cue:
                cue.run([('read','현재N의 명단과 N번 확인을 유지한다'),
                    ('double',cue.operation(TimedCall(self,double_lists,(.5,.4)),retains=('linear',))),
                    ('twice',cue.operation(TimedCall(self,lambda:extend_named(N,twice),(.2,.3)),retains=('cost',)))])
                cue.finish(hold_reason='명단 길이 두 배와 작업 두 배의 실제 대응을 읽는다')
                self.checkpoint('twice-as-many',{'list':VGroup(listA,listB),'cost':twice},separate=[('list','cost')],min_gap=.7)
        with d.beat('S03.B049'):
            with AudioCueBudget(self,'S03.B049') as cue:
                cue.run([('lists',cue.operation(TimedCall(self,enter_pairs,(.2,.6)),retires=('linear',),retains=('pairs',))),('read','각각N명인 두 명단의 크기를 읽는다')])
                cue.finish(hold_reason='서로 다른 두N명 명단이 모든 짝의 입력임을 읽는다')
                self.checkpoint('two-N-lists',{'lists':two_lists},centered=['lists'])
        with d.beat('S03.B050'):
            with AudioCueBudget(self,'S03.B050') as cue:
                cue.run([('read','두N명 명단을 유지한다'),
                    ('shift',cue.operation(TimedCall(self,lambda:pair_pose.apply('left',['lists'],seconds=.5),.5),retains=('pairs',))),
                    ('pair',cue.operation(lambda:InkWrite(pair_arrows),retains=('pairs',)),.6),
                    ('product',cue.operation(lambda:InkWrite(product),retains=('pairs',)),.6),
                    ('square',cue.operation(TimedCall(self,lambda:extend_named(product,square),(.2,.3)),retains=('pairs',)))])
                cue.finish(hold_reason='각 원소마다N짝이 생겨 전체가N×N=N²라는 원문 계산을 읽는다')
                self.checkpoint('all-pairs',{'pairs':VGroup(two_lists,pair_arrows),'cost':square},separate=[('pairs','cost')],min_gap=.7)
        with d.beat('S03.B051'):
            with AudioCueBudget(self,'S03.B051') as cue:
                cue.run([('read','앞서 완성한 일반N² 관계를 유지한다'),
                    ('cases',cue.operation(TimedCall(self,enter_finite,(.2,.6)),replaces=('pairs',))),
                    ('counts',cue.operation(lambda:InkWrite(finite_counts,lag_ratio=0),retains=('pairs',)),.5),
                    ('ratio',cue.operation(lambda:InkWrite(ratio4),retains=('pairs',)),.5)])
                cue.finish(hold_reason='양쪽 실제N=10/20,100/400짝,4배를 함께 읽는다')
                self.checkpoint('100-to-400',{'finite':finite},centered=['finite'])
        with d.beat('S03.B052'):
            with AudioCueBudget(self,'S03.B052') as cue:
                cue.run([('power',cue.operation(TimedCall(self,enter_power,(.2,.5)),retires=('pairs',),retains=('bulb-generic',))),
                         ('candidate-one',cue.operation(lambda:switch_n((False,True,False)),retains=('bulb-generic',)),.5),
                         ('candidate-two',cue.operation(lambda:switch_n((True,True,False)),retains=('bulb-generic',)),.5)])
                cue.finish(hold_reason='같은실제전구의상태를바꿔서검사하는후보가달라짐을읽는다')
                self.checkpoint('all-assignments',{'bulbs':n_row},centered=['bulbs'])
        with d.beat('S03.B053'):
            with AudioCueBudget(self,'S03.B053') as cue:
                cue.run([('n-size',cue.operation(TimedCall(self,show_n_count,.3),retains=('bulb-generic',))),
                    ('count',cue.operation(TimedCall(self,show_power,.5),retains=('bulb-generic','exponential'))),
                    ('ten',cue.operation(TimedCall(self,show_ten,.5),retires=('bulb-generic',),replaces=('exponential',),retains=('bulb-ten',))),
                    ('twenty',cue.operation(TimedCall(self,double_bulbs,(.5,.3)),retains=('bulb-ten','bulb-extra','exponential'))),
                    ('old-choices',cue.operation(lambda:[a for i,lamp in enumerate(first10) for a in lamp.state_animations(i%2==1)],retains=('bulb-ten',)),.5),
                    ('new-choices',cue.operation(lambda:[a for lamp in added10 for a in lamp.state_animations(True)],retains=('bulb-extra',)),.5),
                    ('ratio',cue.operation(TimedCall(self,show_ratio,.5),retains=('exponential',))),
                    ('new-choice-focus',em.action('s03-new-ten-choices')),
                    cue.release('new-choice-focus',em.clear_action(),reason='추가전구10개의선택수를읽은뒤20개전체의상태를다시본다')])
                cue.finish(hold_reason='같은10개를보존하며추가한10개까지총20개의켜짐/꺼짐선택과1024배비율을함께읽는다')
                self.checkpoint('1024-times',{'bulbs':twenty,'counts':VGroup(case10,case20,exp_ratio)},separate=[('bulbs','counts')],min_gap=.7)
        with d.beat('S03.B054'):
            with AudioCueBudget(self,'S03.B054') as cue:
                cue.run([('read','원문의 최종 비교로 전환한다'),
                    ('compare',cue.operation(TimedCall(self,compare_growth,(.2,.6)),retires=('exponential',),retains=('comparison',)))])
                cue.finish(hold_reason='명단N과짝N²의2/4배를 전구의1024배와 대비해 읽는다')
                self.checkpoint('growth-comparison',{'bulbs':twenty,'comparison':comparison},separate=[('bulbs','comparison')],min_gap=.7)
