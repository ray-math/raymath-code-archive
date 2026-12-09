import scene_bootstrap  # noqa: F401
"""Project-local layers traced from the user's unchanged bulb PNG."""
from pathlib import Path
from manim import VGroup,SVGMobject,ORIGIN,UpdateFromAlphaFunc,ManimColor,interpolate_color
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
        # Style-only updates preserve a concurrent PoseController geometry map.
        # Ordinary child Transform builders would also interpolate cached points.
        source=self.glass.get_fill_color()
        target=ManimColor(Palette.YELLOW if on else '#DDDDDD')
        sparkle_start=float(self.sparkle.get_fill_opacity())
        rays_start=float(self.rays.get_fill_opacity())
        end=1. if on else 0.
        return [UpdateFromAlphaFunc(self.glass,lambda mob,alpha:mob.set_fill(interpolate_color(source,target,alpha),opacity=1)),
                UpdateFromAlphaFunc(self.sparkle,lambda mob,alpha:mob.set_opacity(sparkle_start+(end-sparkle_start)*alpha)),
                UpdateFromAlphaFunc(self.rays,lambda mob,alpha:mob.set_opacity(rays_start+(end-rays_start)*alpha))]
