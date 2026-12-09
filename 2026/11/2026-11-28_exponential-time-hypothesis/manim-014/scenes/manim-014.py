import scene_bootstrap  # noqa: F401
"""Valid implication/contrapositive and an explicitly cancelled reverse inference."""
from manim import VGroup,DOWN
from templates import LayoutTemplateScene,LayoutBlock,named_equation,size_equation_states,InkWrite,BeatDirector,AudioCueBudget,Emphasis,StyleBinding
from scene_library.assembly.poses import PoseController
from scene_library.parts.base import Part
from scene_library.templates.bounds import center,move_visible_center
from audio_parts import TimedCall
from scene_library.recipes.source_derivation import copy_row_animations
from style import Palette


class Manim014Scene(LayoutTemplateScene):
    def construct(self):
        forward=named_equation([('eth',r'\mathrm{ETH}'),('arrow',r'\Longrightarrow'),('neq',r'\mathrm P\ne\mathrm{NP}')],font_size=48)
        contra=named_equation([('eq',r'\mathrm P=\mathrm{NP}'),('arrow',r'\Longrightarrow'),('noteth',r'\neg\mathrm{ETH}')],font_size=48)
        reverse=named_equation([('eq',r'\mathrm P=\mathrm{NP}'),('notarrow',r'\not\Longleftarrow'),('noteth',r'\neg\mathrm{ETH}')],font_size=48)
        reverse[1].set_color(Palette.CANCEL)
        size_equation_states([forward,contra,reverse],width=11.3,height=1.2,preferred=48,minimum=48)
        views=dict(forward=forward,contra=contra,reverse=reverse);poses={}
        for phase,names in [('one',['forward']),('pair',['forward','contra']),('three',['forward','contra','reverse'])]:
            group=VGroup(*(views[k] for k in names)).arrange(DOWN,buff=.65)
            move_visible_center(group,[0,self._content_center_y(),0])
            self.prepare_layout([LayoutBlock(phase,group)],placement='fixed',centered=[phase],style_bindings=[StyleBinding('cancelled-inference',reverse[1],'CANCEL')] if phase=='three' else [])
            if phase=='three':
                envelope=VGroup(forward.copy(),contra.copy(),reverse.copy().scale(1.12))
                self.prepare_layout([LayoutBlock('reverse-pulse-envelope',envelope)],placement='fixed')
            poses[phase]={k:(1.,tuple(center(views[k])[:2])) for k in names}
        for mob in views.values():mob.shift(-center(mob))
        pose=PoseController(self,{k:Part(m) for k,m in views.items()},poses,{k:(1.,(0.,0.)) for k in views})
        pose.apply('one',[],seconds=.5)
        d=BeatDirector(self,__file__)
        for k,m in views.items():d.register(k,m)
        context=VGroup(forward,contra,reverse)
        em=Emphasis(self)
        em.plan('s14-reverse-inference',reverse,cue='S14.B148',kind='contrast_pulse',context=context,pulse_duration=1.0,
                reason='부정ETH에서P=NP를얻는역추론만취소하고,완성후대비를문장끝까지유지한다')
        def pair():pose.apply('pair',['forward'],seconds=.5,added_animations=[InkWrite(contra)])
        def reverse_copy():
            pose.apply('three',['forward','contra'],seconds=.5)
            anims,ghosts,targets=copy_row_animations(contra,reverse,
                [('eq',contra[0]),('valid-arrow',contra[1]),('noteth',contra[2])],
                [('eq',reverse[0]),('cancelled-arrow',reverse[1]),('noteth',reverse[2])])
            with d.annotation(contra,ghosts):
                self.play(*anims,run_time=.5)
                self.remove(ghosts,*ghosts.submobjects,*targets,reverse);self.add(reverse)
        for sid in range(145,150):
            bid=f'S14.B{sid}'
            with d.beat(bid),AudioCueBudget(self,bid) as cue:
                if sid==145:acts=[('open',cue.operation(lambda:InkWrite(forward),retains=('forward',)),.6)]
                elif sid==146:acts=[('contra',cue.operation(TimedCall(self,pair,.5),retains=('pair',)))]
                elif sid==148:
                    acts=[('reverse',cue.operation(TimedCall(self,reverse_copy,(.5,.5)),retains=('reverse',))),
                          ('focus',em.action('s14-reverse-inference'))]
                else:acts=[('read','유효한정방향/대우와금지된역추론을설명하는동안그근거를유지한다')]
                cue.run(acts);cue.finish(hold_reason='역명제의거짓이아닌추론불성립을보이며선택대비를다음설명까지유지한다')
                names=['forward'] if sid==145 else ['forward','contra'] if sid<148 else list(views)
                self.checkpoint(f's{sid}',{'visible':VGroup(*(views[k] for k in names))},centered=['visible'])
