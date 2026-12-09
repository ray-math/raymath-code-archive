import scene_bootstrap  # noqa: F401
"""Project-local layers traced from the user's unchanged bulb PNG."""
from pathlib import Path
from manim import VGroup,SVGMobject,ORIGIN
from style import Palette

class Bulb(VGroup):
    def __init__(self,*,on=False,canvas_height=1.7,**kwargs):
        directory=Path(__file__).resolve().parent.parent/'assets/bulb'
        layers=[]
        for filename in ('glass-fill.svg','socket-fill.svg','body.svg','sparkle.svg','rays.svg'):
            layer=SVGMobject(str(directory/filename),should_center=False,height=None,width=None)
            layer.shift([0,512-(layer.get_bottom()[1]+layer.get_top()[1]),0])
            layer.scale(canvas_height/512,about_point=ORIGIN)
            layer.shift([-canvas_height/2,-canvas_height/2,0])
            layers.append(layer)
        self.glass,self.socket,self.outline,self.sparkle,self.rays=layers
        self.rays.set_color(Palette.YELLOW)
        super().__init__(*layers,**kwargs)
        self.set_state(on)

    def set_state(self,on):
        # Initial state / predeclared future copies only. Live changes use animations.
        self.glass.set_fill(Palette.YELLOW if on else '#DDDDDD',opacity=1)
        self.sparkle.set_opacity(1 if on else 0)
        self.rays.set_opacity(1 if on else 0)
        return self

    def state_animations(self,on):
        # The scene supplies on/off and the speech cue; no state is guessed.
        return [self.glass.animate.set_fill(Palette.YELLOW if on else '#DDDDDD',opacity=1),
                self.sparkle.animate.set_opacity(1 if on else 0),
                self.rays.animate.set_opacity(1 if on else 0)]
