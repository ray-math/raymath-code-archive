import scene_bootstrap  # noqa: F401
"""Adapted from source_derivation.py: authored complete TeX owners, future
state preparation and checkpoints retained; actual selected WAV clock replaces
its estimated holds. No upstream audio or source content is changed.
"""
from manim import VGroup,FadeOut,DOWN
from templates import (LayoutTemplateScene,LayoutBlock,source_equation,InkWrite,
                       BeatDirector,AudioCueBudget,Emphasis)
from scene_library.templates.bounds import move_visible_center,center
from audio_parts import TimedCall


from theorem_content import PAPER

class Manim021Scene(LayoutTemplateScene):
    def construct(self):
        d=BeatDirector(self,__file__)
        paper=PAPER.build(self)
        formal=source_equation(r'(L+1)^{O_k(1)}2^{O_k\!\left(\frac{n(\log\log n)^2}{\sqrt{\log n}}\right)}',font_size=64)
        formal.move_to([0,2*self._content_center_y()-paper.get_top()[1]+formal.height/2,0])
        comparison=VGroup(paper,formal)
        self.prepare_layout([LayoutBlock('comparison',comparison)],placement='fixed',centered=['comparison'])
        d.register('paper',paper);d.register('formal',formal)
        em=Emphasis(self)
        em.plan('s21-formal-focus',formal,cue='S21.B192',kind='contrast',context=comparison,
                reason='별도 입력길이L과 추가loglogn인자를 가진 형식화 행을 논문 행과 비교한다.')
        with d.beat('S21.B191'):
            # Authored continuation after interlude190: paper is already-read
            # evidence, sharing the outgoing exact pose; only formal is new.
            self.add(paper)
            with AudioCueBudget(self,'S21.B191') as cue:
                cue.run([('opening',cue.operation(lambda:InkWrite(formal,lag_ratio=0),retains=('comparison',)),.4)])
                cue.finish(hold_reason='두 완전한 상계를 미리 읽을 수 있게 두고 형식화 명제와 자연어 논문 대조 범위를 설명한다.')
                self.checkpoint('both-complete-bounds',{'comparison':comparison},centered=['comparison'])
        with d.beat('S21.B192'):
            with AudioCueBudget(self,'S21.B192') as cue:
                cue.run([('select',em.action('s21-formal-focus')),
                         cue.release('select',em.clear_action()),
                         ('both','선택을 푼 두 식 모두를 읽으며 준지수적 증가임을 설명한다.')])
                cue.finish(hold_reason='서로 다른 두 상계를 함께 유지하며 두 식 모두 준지수적이라는 원문 결론을 읽는다.')
                self.checkpoint('different-bounds-both-subexponential',{'comparison':comparison},centered=['comparison'])
