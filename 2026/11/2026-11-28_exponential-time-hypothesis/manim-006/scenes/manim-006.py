import scene_bootstrap  # noqa: F401
"""Existing decision-procedure scene extended with both possible Venn configurations."""
from manim import VGroup,Ellipse,Rectangle,MathTex,Dot,VMobject,FadeIn,FadeOut,MoveAlongPath,RIGHT,DOWN
from templates import LayoutTemplateScene,LayoutBlock,BeatDirector,AudioCueBudget,source_equation,InkWrite
from scene_library.templates.bounds import center,move_visible_center
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from drawing import NotchedArrow
from style import Palette
from audio_parts import TimedCall


def venn(equal):
    outer=Ellipse(width=3.0,height=2.25,color=Palette.TEXT,stroke_width=2.8,fill_color=Palette.TEXT,fill_opacity=.025)
    if equal:
        names=MathTex(r'\mathrm P,\ \mathrm{NP}',font_size=38,color=Palette.TEXT)
        claim=MathTex(r'\mathrm P=\mathrm{NP}',font_size=38,color=Palette.TEXT)
        figure=VGroup(outer,names)
    else:
        inner=Ellipse(width=1.55,height=1.25,color=Palette.TEXT,stroke_width=2.8,fill_color=Palette.TEXT,fill_opacity=.055).shift([-.32,-.18,0])
        p=MathTex(r'\mathrm P',font_size=38,color=Palette.TEXT).move_to(inner)
        np=MathTex(r'\mathrm{NP}',font_size=38,color=Palette.TEXT).move_to([.55,.65,0])
        claim=MathTex(r'\mathrm P\subsetneq\mathrm{NP}',font_size=38,color=Palette.TEXT)
        figure=VGroup(outer,inner,p,np)
    claim.next_to(outer,DOWN,buff=.22)
    return VGroup(figure,claim)


class Manim006Scene(LayoutTemplateScene):
    def construct(self):
        cy=self._content_center_y()
        left,right=venn(False),venn(True)
        diagrams=VGroup(left,right).arrange(RIGHT,buff=1.05)
        inclusion=source_equation(r'\mathrm P\subseteq\mathrm{NP}',font_size=52)
        x=MathTex('x',font_size=42,color=Palette.TEXT).move_to([-2.8,0,0])
        machine=Rectangle(width=1.3,height=.9,color=Palette.TEXT,stroke_width=2.4)
        algorithm=MathTex(r'\mathcal A',font_size=40,color=Palette.TEXT).move_to(machine)
        accepted=MathTex(r'\{\checkmark,\times\}',font_size=43,color=Palette.TEXT).move_to([2.65,0,0])
        a=NotchedArrow(x.get_right(),machine.get_left(),buff=.23)
        b=NotchedArrow(machine.get_right(),accepted.get_left(),buff=.23)
        flow=VGroup(x,a,machine,algorithm,b,accepted)
        marker=Dot(a.get_start(),radius=.07,color=Palette.TEXT)
        objects={'diagrams':diagrams,'inclusion':inclusion,'flow':flow};poses={}
        for name,keys in [('intro',['diagrams','inclusion']),('proof',['diagrams','flow'])]:
            group=VGroup(*(objects[k] for k in keys)).arrange(DOWN,buff=.5)
            move_visible_center(group,[0,cy,0])
            blocks=[LayoutBlock(key,objects[key],role='figure' if key!='inclusion' else 'formula') for key in keys]
            self.prepare_layout(blocks,placement='fixed',centered=keys)
            poses[name]={key:(1.,tuple(center(objects[key])[:2])) for key in keys}
        for mob in objects.values():mob.shift(-center(mob))
        pose=PoseController(self,{k:Part(m) for k,m in objects.items()},poses,{k:(1.,(0.,0.)) for k in objects})
        pose.apply('intro',[],seconds=.5)
        self.prepare_layout([LayoutBlock('marker',marker,role='figure')],placement='fixed')
        d=BeatDirector(self,__file__)
        d.register('diagrams',diagrams);d.register('inclusion',inclusion);d.register('proof',VGroup(flow,marker))
        def proof():
            self.play(FadeOut(inclusion),run_time=.2)
            pose.apply('proof',['diagrams'],seconds=.5,introduction_factory=lambda:[InkWrite(flow)])
        def execute():
            marker.move_to(a.get_start())
            current=VMobject().set_points_as_corners([a.get_start(),machine.get_center(),b.get_end()])
            self.play(MoveAlongPath(marker,current),run_time=.8)
        def restore():
            self.play(FadeOut(flow),run_time=.2)
            pose.apply('intro',['diagrams'],seconds=.5,introduction_factory=lambda:[InkWrite(inclusion)])
        with d.beat('S06.B081'),AudioCueBudget(self,'S06.B081') as cue:
            cue.run([('opening',cue.operation(lambda:[FadeIn(diagrams),InkWrite(inclusion)],retains=('inclusion',)),.5)])
            cue.finish(hold_reason='P⊆NP를 두 가능한 포함 그림으로 읽고 같을 가능성을 배제하지 않는다')
            self.checkpoint('venn-inclusion',{'diagrams':diagrams,'inclusion':inclusion},centered=['diagrams','inclusion'])
        with d.beat('S06.B082'),AudioCueBudget(self,'S06.B082') as cue:
            cue.run([('claim','두 가능한 포함 그림을 유지한다'),
                ('proof',cue.operation(TimedCall(self,proof,(.2,.5)),retires=('inclusion',),retains=('proof',))),
                ('execute',cue.operation(TimedCall(self,execute,.8),retains=('proof',))),
                ('clear',cue.operation(lambda:FadeOut(marker),retains=('proof',)),.2)])
            cue.finish(hold_reason='주어진 빠른 판정법을 실행하면 별도 증거 없이도 예 주장을 확인할 수 있다')
            self.checkpoint('same-procedure',{'diagrams':diagrams,'proof':flow},centered=['diagrams','proof'])
        with d.beat('S06.B083'),AudioCueBudget(self,'S06.B083') as cue:
            cue.run([('return',cue.operation(TimedCall(self,restore,(.2,.5)),retires=('proof',),retains=('inclusion',))),
                     ('read','등호를 허용하는 포함 기호와 두 가능 상태를 함께 읽는다')])
            cue.finish(hold_reason='P와NP가 같은지 엄격히 포함되는지는 이 설명으로 결정하지 않는다')
            self.checkpoint('venn-inclusion-returned',{'diagrams':diagrams,'inclusion':inclusion},centered=['diagrams','inclusion'])
