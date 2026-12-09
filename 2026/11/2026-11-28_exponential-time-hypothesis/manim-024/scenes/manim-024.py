import scene_bootstrap  # noqa: F401
"""Recall the two excluded D assignments with the user's actual bulbs."""
from manim import VGroup,MathTex,Cross,FadeIn,Create,DOWN,RIGHT
from templates import LayoutTemplateScene,LayoutBlock,InkWrite,BeatDirector,AudioCueBudget
from scene_library.templates.bounds import move_visible_center
from style import Palette
from bulb_part import Bulb

class Manim024Scene(LayoutTemplateScene):
    def construct(self):
        cards=VGroup()
        for d_on in (True,False):
            row=VGroup()
            for name,on in zip(('A','B','C','D'),(False,False,False,d_on)):
                lamp=Bulb(on=on,canvas_height=1.3)
                label=MathTex(name,font_size=36,color=Palette.TEXT).next_to(lamp,DOWN,buff=.13)
                row.add(VGroup(lamp,label))
            row.arrange(RIGHT,buff=.35)
            cards.add(row)
        cards.arrange(DOWN,buff=.55)
        clause=MathTex(r'(A\lor B\lor C)',font_size=48,color=Palette.TEXT)
        clause.next_to(cards,DOWN,buff=.48)
        content=VGroup(cards,clause)
        move_visible_center(content,[0,self._content_center_y(),0])
        rejection=VGroup(*(Cross(row,scale_factor=.93,stroke_color=Palette.ERROR,stroke_width=5)
                           for row in cards))
        self.prepare_layout([LayoutBlock('recall',content,role='figure',
             variants=(VGroup(cards,clause,rejection),))],placement='fixed',centered=['recall'])
        director=BeatDirector(self,__file__)
        director.register('cards',cards);director.register('clause',clause);director.register('rejection',rejection)
        with director.beat('S24.B212'),AudioCueBudget(self,'S24.B212',min_reading=.2) as cue:
            cue.run([
                ('opening',cue.operation(lambda:FadeIn(VGroup(cards,clause)),retains=('cards',)),.5),
                ('condition',cue.operation(lambda:clause.animate.set_color(Palette.ERROR),retains=('clause',)),.5),
                ('prune',cue.operation(lambda:[Create(mark) for mark in rejection],retains=('rejection',)),.5),
            ])
            cue.finish(hold_reason='ABC가 모두 꺼져 있으므로 D의 두 상태 모두 같은 첫 절에서 탈락한다. 불필요한 두 후보를 동시에 제외한 실제 전구 근거를 남긴다.')
            self.checkpoint('two-bulb-assignments-excluded',{'recall':VGroup(cards,clause,rejection)},centered=['recall'])
