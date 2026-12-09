import scene_bootstrap  # noqa: F401
"""Construct a real satisfying assignment from repeated existence queries.

White glass + ? is unassigned; gray is chosen OFF; yellow is chosen ON.
The oracle is an explicitly narrated hypothetical polynomial-time decision box.
"""
import numpy as np
from manim import (VGroup,MathTex,Rectangle,Circle,SurroundingRectangle,Dot,VMobject,
    FadeIn,FadeOut,MoveAlongPath,RIGHT,DOWN,ORIGIN,TAU)
from templates import (LayoutTemplateScene,LayoutBlock,StyleBinding,source_equation,named_equation,
    InkWrite,EquationMorph,BeatDirector,AudioCueBudget)
from scene_library.recipes.source_derivation import tagged_tex
from scene_library.templates.bounds import center,move_visible_center
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from drawing import NotchedArrow
from style import Palette
from audio_parts import TimedCall
from bulb_part import Bulb

SOURCE=r'\begin{aligned}{}&(A\lor B\lor C)\\\land&(\neg A\lor B\lor C)\\\land&(A\lor\neg B\lor C)\\\land&(A\lor B\lor\neg C)\end{aligned}'
LITERAL_TRUTH=((1,1,1),(0,1,1),(1,0,1),(1,1,0))


class Manim007Scene(LayoutTemplateScene):
    def construct(self):
        cy=self._content_center_y()
        cells=VGroup();unknown=[]
        for letter in ('A','B','C'):
            bulb=Bulb(on=False,canvas_height=1.25)
            bulb.glass.set_fill('#FFFFFF',opacity=1)
            label=MathTex(letter,font_size=35,color=Palette.TEXT).next_to(bulb,DOWN,buff=.12)
            question=MathTex('?',font_size=28,color=Palette.TEXT).next_to(label,RIGHT,buff=.12)
            cells.add(VGroup(bulb,label,question));unknown.append(question)
        cells.arrange(RIGHT,buff=.55)
        question_card=Rectangle(width=1.3,height=1.0,color=Palette.TEXT,stroke_width=2.4)
        intro_question=VGroup(question_card,MathTex('?',font_size=48,color=Palette.TEXT).move_to(question_card))
        # The opening depicts the two tasks; the arrow's destination is the
        # same three live variables used by the constructive procedure below.
        intro_question.move_to([-2.9,cy,0]);cells.move_to([2.45,cy,0])
        intro_arrow=NotchedArrow(intro_question.get_right(),cells.get_left(),buff=.25)
        intro=VGroup(intro_question,intro_arrow)
        whole=VGroup(intro,cells);move_visible_center(whole,[0,cy,0])
        self.prepare_layout([LayoutBlock('opening',whole,role='figure')],placement='fixed',centered=['opening'])
        start_map=(1.,tuple(center(cells)[:2]));cells.shift(-center(cells))
        working_shift=np.array([0,2.05,0])
        cells.shift(working_shift)
        # All complete possible lamp states, including rays, have a reservation.
        future=cells.copy()
        for cell in future:cell[0].set_state(True)
        self.prepare_layout([LayoutBlock('working-bulbs',cells,role='figure',variants=(future,))],placement='fixed')
        locked=VGroup(*(SurroundingRectangle(VGroup(cell[0],cell[1]),buff=.12,color=Palette.TEXT,stroke_width=2.2) for cell in cells))
        tagged,_=tagged_tex(SOURCE,(r'\neg A',r'\neg B',r'\neg C','A','B','C'))
        conditions=source_equation(tagged,font_size=33)
        conditions.move_to([-3.05,-.52,0])
        rows=[row for row,_ in conditions._source_rows]
        units=[[mob for _,mob in literals] for _,literals in conditions._source_rows]
        checks=VGroup(*(MathTex(r'\checkmark',font_size=34,color=Palette.CORRECT).move_to([conditions.get_right()[0]+.33,row.get_center()[1],0]) for row in rows))
        box=Rectangle(width=1.55,height=1.05,color=Palette.TEXT,stroke_width=2.4).move_to([2.25,-.2,0])
        gear=VGroup(Circle(radius=.245,color=Palette.TEXT,stroke_width=2.2),
                    Circle(radius=.085,color=Palette.TEXT,stroke_width=2.2))
        for i in range(8):
            tooth=Rectangle(width=.1,height=.16,stroke_width=0,fill_color=Palette.TEXT,fill_opacity=1).move_to([0,.3,0])
            tooth.rotate(i*TAU/8,about_point=ORIGIN);gear.add(tooth)
        label=gear.move_to(box)
        arrow_in=NotchedArrow([.15,-.2,0],box.get_left(),buff=.2)
        arrow_out=NotchedArrow(box.get_right(),[4.15,-.2,0],buff=.2)
        machine=VGroup(arrow_in,box,label,arrow_out)
        marker=Dot(arrow_in.get_start(),radius=.065,color=Palette.BLUE)
        response={}
        for key,tex in [('given',r'\checkmark'),('A-question','?'),('A-yes',r'\checkmark'),
                        ('B-question','?'),('B-no',r'\times'),('C-question','?'),
                        ('C-no',r'\times'),('final',r'\checkmark')]:
            response[key]=named_equation([('result',tex)],font_size=52).move_to([4.62,-.2,0])
        # Small branches are the conditional control rule for this A-OFF query;
        # the big top row remains the one actual candidate being constructed.
        def policy_case(accepted,on):
            result=MathTex(r'\checkmark' if accepted else r'\times',font_size=31,
                           color=Palette.CORRECT if accepted else Palette.ERROR)
            bulb=Bulb(on=on,canvas_height=.63)
            name=MathTex('A',font_size=27,color=Palette.TEXT).next_to(bulb,DOWN,buff=.07)
            lamp=VGroup(bulb,name);lamp.next_to(result,RIGHT,buff=.65)
            arrow=NotchedArrow(result.get_right(),lamp.get_left(),buff=.12)
            return VGroup(result,arrow,lamp)
        rules=VGroup(policy_case(True,False),policy_case(False,True)).arrange(RIGHT,buff=.55).move_to([2.75,-1.7,0])
        self.prepare_layout([LayoutBlock('conditions-and-checks',VGroup(conditions,checks)),LayoutBlock('machine',machine,role='figure'),
            LayoutBlock('response',response['given'],variants=tuple(mob for key,mob in response.items() if key!='given')),LayoutBlock('policy',rules,role='figure'),
            LayoutBlock('fixed-choices',locked,role='figure')],placement='fixed',
            style_bindings=[*[StyleBinding(key,mob,'ERROR' if key.endswith('-no') else 'CORRECT')
                             for key,mob in response.items() if not key.endswith('-question')],
                            StyleBinding('checks',checks,'CORRECT')])
        cells.shift(-working_shift)
        pose=PoseController(self,{'bulbs':Part(cells)},
            {'opening':{'bulbs':start_map},'working':{'bulbs':(1.,tuple(working_shift[:2]))}},
            {'bulbs':(1.,(0.,0.))})
        pose.apply('opening',[],seconds=.5)
        d=BeatDirector(self,__file__)
        for key,mob in [('bulbs',cells),('intro',intro),('conditions',conditions),
                        ('machine',VGroup(machine,marker)),('response',VGroup(*response.values())),
                        ('fixed',locked),('rules',rules),('checks',checks)]:d.register(key,mob)
        known=[None,None,None]
        def paint():
            animations=[]
            for literals,signs in zip(units,LITERAL_TRUTH):
                for i,(literal,positive) in enumerate(zip(literals,signs)):
                    value=known[i]
                    color=Palette.TEXT if value is None else Palette.CORRECT if bool(value)==bool(positive) else Palette.ERROR
                    animations.append(literal.animate.set_color(color))
            return animations
        def setup():
            self.play(FadeOut(intro),run_time=.2)
            pose.apply('working',['bulbs'],seconds=.5)
            self.play(InkWrite(conditions),FadeIn(machine),run_time=.5)
        def query():
            marker.move_to(arrow_in.get_start())
            path=VMobject().set_points_as_corners([arrow_in.get_start(),box.get_center(),arrow_out.get_end()])
            self.play(MoveAlongPath(marker,path),run_time=.5)
            self.remove(marker)
        def trial_A():
            known[0]=False
            self.play(FadeOut(unknown[0]),FadeOut(response['given']),*cells[0][0].state_animations(False),*paint(),run_time=.5)
            self.play(InkWrite(response['A-question']),run_time=.3)
        def fix_A():self.play(FadeIn(locked[0]),run_time=.5)
        def trial_B():
            self.play(FadeOut(rules),run_time=.2)
            known[1]=False
            self.play(FadeOut(unknown[1]),*cells[1][0].state_animations(False),*paint(),
                      EquationMorph(response['A-yes'],response['B-question'],intent='generalize',preserve_target=True),run_time=.5)
        def answer_B():
            query()
            self.play(EquationMorph(response['B-question'],response['B-no'],intent='generalize',preserve_target=True),run_time=.5)
            self.wait(.25)
            self.play(FadeOut(response['B-no']),run_time=.2)
            known[1]=True
            self.play(*cells[1][0].state_animations(True),*paint(),FadeIn(locked[1]),run_time=.5)
        def trial_C():
            known[2]=False
            self.play(FadeOut(unknown[2]),*cells[2][0].state_animations(False),*paint(),InkWrite(response['C-question']),run_time=.5)
        def answer_C():
            query()
            self.play(EquationMorph(response['C-question'],response['C-no'],intent='generalize',preserve_target=True),run_time=.5)
        def fix_C():
            self.play(FadeOut(response['C-no']),run_time=.2)
            known[2]=True
            self.play(*cells[2][0].state_animations(True),*paint(),FadeIn(locked[2]),run_time=.5)
        def solution():
            self.play(*[InkWrite(mark) for mark in checks],InkWrite(response['final']),run_time=.5)
        for sid in range(88,95):
            bid=f'S07.B{sid:03d}'
            with d.beat(bid),AudioCueBudget(self,bid,min_reading=.2) as cue:
                op=lambda payload:cue.operation(payload,retains=('process',))
                if sid==88:actions=[('opening',op(lambda:[FadeIn(cells),InkWrite(intro)]),.6)]
                elif sid==89:actions=[('setup',op(TimedCall(self,setup,(.2,.5,.5)))),('given',op(lambda:InkWrite(response['given'])),.3)]
                elif sid==90:actions=[('trial',op(TimedCall(self,trial_A,(.5,.3)))),('query',op(TimedCall(self,query,.5)))]
                elif sid==91:actions=[('answer',op(lambda:EquationMorph(response['A-question'],response['A-yes'],intent='generalize',preserve_target=True)),.5)]
                elif sid==92:actions=[('rules',op(lambda:FadeIn(rules)),.3),('fix',op(TimedCall(self,fix_A,.5))),('no_case','아니오 분기는 일반 제어 규칙의 오른쪽 작은 A 전구이며 현재 예 판정의 큰 A는 끈 채로 고정한다')]
                elif sid==93:actions=[('trial',op(TimedCall(self,trial_B,(.2,.5)))),('answer',op(TimedCall(self,answer_B,(.5,.5,.25,.2,.5))))]
                else:actions=[('trial',op(TimedCall(self,trial_C,.5))),('answer',op(TimedCall(self,answer_C,(.5,.5)))),('fix',op(TimedCall(self,fix_C,(.2,.5)))),('solution',op(TimedCall(self,solution,.5)))]
                cue.run(actions);cue.finish(hold_reason='현재 가정·판정 응답·확정된 전구 상태를 실제 발화와 함께 읽는다')
                if sid==88:visible={'bulbs':cells,'intro':intro}
                else:
                    visible={'bulbs':cells,'conditions':conditions,'machine':machine}
                    if sid!=93:
                        key={89:'given',90:'A-question',91:'A-yes',92:'A-yes',94:'final'}[sid]
                        visible['response']=response[key]
                    if sid>=92:visible['fixed']=VGroup(*locked[:sid-91])
                    if sid==92:visible['rules']=rules
                    if sid==94:visible['checks']=checks
                self.checkpoint(f'constructive-{sid}',visible,centered=list(visible) if sid==88 else [])
