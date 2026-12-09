import scene_bootstrap  # noqa: F401
"""Actual bulb assignments, one-bulb additions and D-independent failure."""
from itertools import product
from manim import VGroup,MathTex,FadeIn,FadeOut,Succession,Wait,DOWN,RIGHT,Brace
from templates import (LayoutTemplateScene,LayoutBlock,InkWrite,BeatDirector,
                       AudioCueBudget,named_equation,EquationMorph)
from scene_library.templates.bounds import center,move_visible_center
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from bulb_part import Bulb
from audio_parts import TimedCall
from style import Palette


class Manim002Scene(LayoutTemplateScene):
    def construct(self):
        cy=self._content_center_y()
        proto=Bulb(on=False,canvas_height=1.6)
        def bulb(on=False,height=1.6):
            result=proto.copy();result.scale(height/1.6);result.set_state(on);return result
        def labelled(name,height=1.6,on=False):
            b=bulb(on,height);label=MathTex(name,font_size=28,color=Palette.TEXT).next_to(b,DOWN,buff=.1)
            result=VGroup(b,label);move_visible_center(result,[0,0,0]);return result
        def assignment(bits,height):
            return VGroup(*(bulb(bool(v),height) for v in bits)).arrange(RIGHT,buff=height*.22)
        single=labelled('A',1.8);two=MathTex('2',font_size=48,color=Palette.TEXT).next_to(single,RIGHT,buff=.85)
        single_view=VGroup(single,two);move_visible_center(single_view,[0,cy,0])
        eight=VGroup(*(assignment(bits,.6) for bits in product((0,1),repeat=3)))
        eight.arrange_in_grid(rows=2,cols=4,buff=(.42,.4));move_visible_center(eight,[0,cy-.25,0])
        sixteen=VGroup(*(assignment(bits,.38) for bits in product((0,1),repeat=4)))
        sixteen.arrange_in_grid(rows=4,cols=4,buff=(.55,.18));move_visible_center(sixteen,[0,cy-.25,0])
        main=VGroup(*(labelled(chr(65+i) if i<10 else f'x_{{{i+1}}}') for i in range(20)))
        original_heights=[m.height for m in main];current_scales=[1.]*20;maps={}
        def reserve_pose(name,count,scale,positions):
            for i,m in enumerate(main):
                m.scale(scale/current_scales[i]);current_scales[i]=scale
                move_visible_center(m,positions[i] if i<count else [0,cy,0])
            self.prepare_layout([LayoutBlock(name,VGroup(*main[:count]),role='figure')],placement='fixed')
            maps[name]={f'm{i}':(main[i].height/original_heights[i],tuple(center(main[i])[:2])) for i in range(20)}
        reserve_pose('three',3,1.,[[1.75*(i-1),cy+1.8,0] for i in range(3)])
        reserve_pose('four',4,1.,[[1.75*(i-1.5),cy+1.8,0] for i in range(4)])
        reserve_pose('five',5,1.,[[1.75*(i-2),cy+1.35,0] for i in range(5)])
        reserve_pose('ten',10,.65,[[.9*(i-4.5),cy+1.0,0] for i in range(10)])
        reserve_pose('twenty',20,.6,[[.9*((i%10)-4.5),cy+1.8-(i//10)*1.3,0] for i in range(20)])
        for i,m in enumerate(main):m.scale(1/current_scales[i]);move_visible_center(m,[0,0,0])
        main_pose=PoseController(self,{f'm{i}':Part(m) for i,m in enumerate(main)},maps,{f'm{i}':(1.,(0.,0.)) for i in range(20)})
        main_pose.apply('three',[],seconds=.5)
        count3=named_equation([('factors',r'2\times2\times2'),('eq1','='),('power',r'2^3'),('eq2','='),('value','8')],font_size=48)
        countD=named_equation([('power',r'2^3'),('factor',r'\times2')],font_size=48)
        count4=named_equation([('power',r'2^4'),('equals','='),('value','16')],font_size=48)
        count5=named_equation([('power',r'2^5'),('equals','='),('value','32')],font_size=48)
        ten=named_equation([('power',r'2^{10}'),('equals','='),('value','1024')],font_size=52)
        twenty=named_equation([('power',r'2^{20}'),('equals','='),('value','1048576')],font_size=52)
        general=named_equation([('power',r'2^n')],font_size=52)
        for obj in (count3,countD,count4):move_visible_center(obj,[0,cy-1.95,0])
        move_visible_center(count5,[0,cy-1.0,0])
        for obj in (ten,twenty,general):move_visible_center(obj,[0,cy-1.8,0])
        prefixD=VGroup(countD[0]);prefixD._equation_keys=('power',)
        prefix4=VGroup(count4[0]);prefix4._equation_keys=('power',)
        prefix10=VGroup(ten[0]);prefix10._equation_keys=('power',)
        prefix20=VGroup(twenty[0]);prefix20._equation_keys=('power',)
        generic_row=VGroup(*(bulb(False,.65) for _ in range(3)),MathTex(r'\cdots',font_size=38,color=Palette.TEXT),bulb(False,.65)).arrange(RIGHT,buff=.32)
        move_visible_center(generic_row,[0,cy+1.95,0])
        brace=Brace(generic_row,DOWN,buff=.15,color=Palette.TEXT)
        n_label=MathTex('n',font_size=34,color=Palette.TEXT).next_to(brace,DOWN,buff=.08)
        generic=VGroup(generic_row,brace,n_label)
        swarm=VGroup()
        for j in range(16):
            bits=tuple(bool((j>>k)&1) for k in (3,2,1,0))
            row=VGroup(*(bulb(v,.18) for v in bits[:3]),MathTex(r'\cdots',font_size=16,color=Palette.TEXT),bulb(bits[3],.18)).arrange(RIGHT,buff=.04)
            swarm.add(row)
        swarm.arrange_in_grid(rows=4,cols=4,buff=(.42,.16));move_visible_center(swarm,[0,cy-.35,0])
        check=VGroup(*(labelled(name,1.65,on=i<3) for i,name in enumerate('ABCD'))).arrange(RIGHT,buff=.34)
        move_visible_center(check,[0,cy,0])
        clause=named_equation([('open','('),('A','A'),('orA',r'\lor'),('B','B'),('orB',r'\lor'),('C','C'),('close',')')],font_size=56)
        move_visible_center(clause,[0,cy-1.3,0])
        fail=MathTex(r'\times',font_size=60,color=Palette.ERROR).next_to(clause,RIGHT,buff=.35)
        pair=VGroup()
        for on in (False,True):
            row=VGroup(*(labelled(name,1.15,on=(i==3 and on)) for i,name in enumerate('ABCD'))).arrange(RIGHT,buff=.22)
            pair.add(row)
        pair.arrange(RIGHT,buff=1.4);move_visible_center(pair,[0,cy+.1,0])
        crosses=VGroup(*(MathTex(r'\times',font_size=86,color=Palette.ERROR).next_to(row,DOWN,buff=.28) for row in pair))
        for name,group in [('single',single_view),('eight',eight),('sixteen',sixteen),('count3',count3),('countD',countD),('count4',count4),('count5',count5),('ten',ten),('twenty',twenty),('general',general),('generic',generic),('swarm',swarm),('check',check),('clause',VGroup(clause,fail)),('pair',VGroup(pair,crosses))]:
            self.prepare_layout([LayoutBlock(name,group,role='figure' if name in ('single','eight','sixteen','generic','swarm','check','pair') else 'formula')],placement='fixed')
        check_pose=PoseController(self,{'check':Part(check),'clause':Part(clause)},
            {'top':{'check':(1.,(0.,1.4)),'clause':(1.,(0.,0.))},
             'pair':{'check':(1.,(0.,1.4)),'clause':(1.,(0.,3.2))}},
            {'check':(1.,(0.,0.)),'clause':(1.,(0.,0.))})
        d=BeatDirector(self,__file__)
        for name,obj in [('single',single_view),('main',main),('cases',VGroup(eight,sixteen)),('count',VGroup(count3,countD,count4,count5,ten,twenty,general)),('generic',generic),('swarm',swarm),('check',check),('clause',clause),('fail',fail),('pair',pair),('crosses',crosses)]:d.register(name,obj)
        def add_d():
            main_pose.apply('four',['m0','m1','m2'],seconds=.5,
                introduction_factory=lambda:[FadeIn(main[3]),EquationMorph(count3,prefixD,intent='generalize',preserve_target=True)])
            self.play(InkWrite(countD[1]),run_time=.25)
        def main_state(index):
            return [a for i,item in enumerate(main[:3]) for a in item[0].state_animations(bool(index & (1 << (2-i))))]
        def middle_states():
            for index in (2,3,4):self.play(*main_state(index),run_time=.3)
        def expand_cases():
            self.play(FadeOut(eight),run_time=.2);self.play(FadeIn(sixteen),run_time=.4)
        def add_e():
            main_pose.apply('five',[f'm{i}' for i in range(4)],seconds=.5,
                introduction_factory=lambda:[FadeIn(main[4]),FadeOut(sixteen),EquationMorph(count4,count5,intent='generalize',preserve_target=True)])
        def ten_bulbs():
            main_pose.apply('ten',[f'm{i}' for i in range(5)],seconds=.5,
                move_fraction=.6,introduction_factory=lambda:[Succession(Wait(.3),FadeIn(VGroup(*main[5:10]),run_time=.2)),EquationMorph(count5,prefix10,intent='generalize',preserve_target=True)])
        def twenty_bulbs():
            main_pose.apply('twenty',[f'm{i}' for i in range(10)],seconds=.5,
                move_fraction=.6,introduction_factory=lambda:[Succession(Wait(.3),FadeIn(VGroup(*main[10:20]),run_time=.2)),EquationMorph(ten,prefix20,intent='generalize',preserve_target=True)])
        def generic_picture():
            self.play(FadeOut(VGroup(*main[:20])),FadeOut(twenty),run_time=.2)
            self.play(FadeIn(generic),run_time=.3)
        def clause_in():
            check_pose.apply('top',['check'],seconds=.5);self.play(InkWrite(clause),run_time=.5)
        def all_off():
            self.play(*[a for item in check[:3] for a in item[0].state_animations(False)],
                      *[clause[j].animate.set_color(Palette.ERROR) for j in (1,3,5)],run_time=.5)
        def pair_in():
            self.play(FadeOut(check),FadeOut(fail),run_time=.2)
            check_pose.apply('pair',['clause'],seconds=.5,move_fraction=.6,
                introduction_factory=lambda:[Succession(Wait(.3),FadeIn(pair,run_time=.2))])
        def prune_pair():
            # Dim only the visible layers; OFF rays/sparkle must stay at zero.
            visible_parts=[part for row in pair for item in row
                           for part in (item[0].glass,item[0].socket,item[0].outline,item[1])]
            on_d=pair[1][3][0]
            visible_parts.extend((on_d.sparkle,on_d.rays))
            return [InkWrite(crosses),*[part.animate.set_opacity(.65) for part in visible_parts]]
        for sid in range(27,40):
            bid=f'S02.B{sid}'
            with d.beat(bid),AudioCueBudget(self,bid,min_reading=.2) as cue:
                op=cue.operation
                if sid==27:
                    cue.run([('opening',op(lambda:FadeIn(single),retains=('single',)),.5),
                        ('on',op(lambda:single[0].state_animations(True),retains=('single',)),.25),
                        ('off',op(lambda:[*single[0].state_animations(False),InkWrite(two)],retains=('single',)),.4)])
                elif sid==28:
                    cue.run([('opening',op(lambda:Succession(FadeOut(single_view,run_time=.1),FadeIn(VGroup(*main[:3],eight),run_time=.3)),retains=('main',)),.4),
                        ('product',op(lambda:[InkWrite(count3[0]),*main_state(1)],retains=('count','main')),.5),
                        ('enumerate',op(TimedCall(self,middle_states,(.3,)*3),retains=('main',))),
                        ('power',op(lambda:[InkWrite(VGroup(count3[1],count3[2])),*main_state(5)],retains=('count','main')),.5),
                        ('value',op(lambda:[InkWrite(VGroup(count3[3],count3[4])),*main_state(6)],retains=('count','main')),.5),
                        ('last',op(lambda:main_state(7),retains=('main',)),.4)])
                elif sid==29:
                    cue.run([('add',op(TimedCall(self,add_d,(.5,.25)),retains=('main',))),
                        ('cases',op(TimedCall(self,expand_cases,(.2,.4)),retains=('cases',))),
                        ('on',op(lambda:main[3][0].state_animations(True),retains=('main',)),.4),
                        ('off',op(lambda:main[3][0].state_animations(False),retains=('main',)),.4)])
                elif sid==30:
                    cue.run([('power',op(lambda:EquationMorph(countD,prefix4,intent='generalize',preserve_target=True),retains=('count',)),.5),
                        ('value',op(lambda:InkWrite(VGroup(count4[1],count4[2])),retains=('count',)),.4)])
                elif sid==31:cue.run([('add',op(TimedCall(self,add_e,.5),retains=('main',)))])
                elif sid==32:
                    cue.run([('ten',op(TimedCall(self,ten_bulbs,.5),retains=('main',))),
                        ('ten_value',op(lambda:InkWrite(VGroup(ten[1],ten[2])),retains=('count',)),.4),
                        ('twenty',op(TimedCall(self,twenty_bulbs,.5),retains=('main',))),
                        ('twenty_value',op(lambda:InkWrite(VGroup(twenty[1],twenty[2])),retains=('count',)),.4)])
                elif sid==33:
                    cue.run([('picture',op(TimedCall(self,generic_picture,(.2,.3)),retains=('generic',))),
                        ('general',op(lambda:InkWrite(general),retains=('count',)),.5)])
                elif sid==34:
                    cue.run([('four',op(lambda:FadeIn(VGroup(*swarm[:4])),retains=('swarm',)),.5),
                        ('eight',op(lambda:FadeIn(VGroup(*swarm[4:8])),retains=('swarm',)),.5),
                        ('sixteen',op(lambda:FadeIn(VGroup(*swarm[8:])),retains=('swarm',)),.5)])
                elif sid==35:
                    cue.run([('return',op(lambda:Succession(FadeOut(VGroup(generic,general,swarm),run_time=.2),FadeIn(check,run_time=.4)),retains=('check',)),.6)])
                elif sid==36:cue.run([('clause',op(TimedCall(self,clause_in,(.5,.5)),retains=('clause',)))])
                elif sid==37:
                    cue.run([('off',op(TimedCall(self,all_off,.5),retains=('check',))),
                        ('d_on',op(lambda:check[3][0].state_animations(True),retains=('check',)),.4),
                        ('d_off',op(lambda:check[3][0].state_animations(False),retains=('check',)),.4),
                        ('fail',op(lambda:InkWrite(fail),retains=('fail',)),.4)])
                elif sid==38:
                    cue.run([('pair',op(TimedCall(self,pair_in,(.2,.5)),retains=('pair',))),
                        ('prune',op(prune_pair,retains=('crosses',)),.5)])
                else:cue.run([('read','같은 ABC 소등 조건으로 D의 두 후보를 함께 제외한 근거를 유지한다')])
                cue.finish(hold_reason='이 문장의 실제 발화가 읽는 전구·후보·수학 근거를 유지하며 음성을 늘이지 않는다')
                if sid==27:visible={'single':single_view}
                elif sid==28:visible={'main':VGroup(*main[:3]),'cases':eight,'count':count3}
                elif sid==29:visible={'main':VGroup(*main[:4]),'cases':sixteen,'count':countD}
                elif sid==30:visible={'main':VGroup(*main[:4]),'cases':sixteen,'count':count4}
                elif sid==31:visible={'main':VGroup(*main[:5]),'count':count5}
                elif sid==32:visible={'main':main,'count':twenty}
                elif sid==33:visible={'generic':generic,'count':general}
                elif sid==34:visible={'generic':generic,'swarm':swarm,'count':general}
                elif sid==35:visible={'check':check}
                elif sid==36:visible={'check':check,'clause':clause}
                elif sid==37:visible={'check':check,'clause':clause,'fail':fail}
                else:visible={'pair':pair,'clause':clause,'crosses':crosses}
                self.checkpoint(f'sentence-{sid}',visible,centered=list(visible) if sid in (27,35) else [])
