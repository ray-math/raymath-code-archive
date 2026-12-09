import scene_bootstrap  # noqa: F401
"""Project-local comparison figure using the shared mathematical axes.

The finite d=3 graph is an illustration. The scene keeps the general quantified
claim separately; no sampled curve is presented as a proof for every fixed d.
"""
from manim import VGroup,MathTex,Dot,Line,Create,FadeIn,UpdateFromAlphaFunc,Transform,Succession,AnimationGroup,UP,DOWN,RIGHT
from drawing import MathAxes
from templates import InkWrite
from scene_library.templates.bounds import move_visible_center,center
from style import Palette,GraphLayer


class ExponentComparison(VGroup):
    def __init__(self,*,shifted=False,growth=False):
        self.shifted=shifted;self.growth=growth
        self.d=3
        if growth:
            self.linear_fn=lambda x:self.d*x
            self.doubling_fn=lambda x:2**(x/2)
            xr=(0,16.8);yr=(0,280);xt=(8,12,16);yt=(64,128,256)
            start=12.;domain=(0,16)
            xname=r'\log_2n';yname=r'\log_2f(n)'
            left=r'f(n)=n^d';right=r'f(n)=2^{\sqrt n}'
        else:
            self.linear_fn=lambda k:2*self.d*(k+1 if shifted else k)
            self.doubling_fn=lambda k:2**k
            xr=(0,6.8);yr=(0,72);xt=(2,4,6);yt=(16,32,64)
            start=4. if shifted else 2.;domain=(0,6)
            xname='k';yname='y'
            left=r'2d(k+1)' if shifted else r'2dk';right=r'2^k'
        self.axis=MathAxes(x_range=xr,y_range=yr,x_length=4.65,y_length=2.65,
                           x_ticks=xt,y_ticks=yt)
        self.axis._declared_axis_symbols={'x':xname,'y':yname}
        self.axis._equal_units_required=False
        self.axis._scale_reason='Independent mathematical input and output scales are declared for this finite illustration.'
        self.axis.refresh_display()
        self.curve_linear=self.axis.plot(self.linear_fn,x_range=[domain[0],domain[1],.04],color=Palette.ORANGE)
        self.curve_doubling=self.axis.plot(self.doubling_fn,x_range=[domain[0],domain[1],.04],color=Palette.BLUE)
        self.linear_label=MathTex(left,font_size=32,color=Palette.ORANGE)
        self.doubling_label=MathTex(right,font_size=32,color=Palette.BLUE)
        self.legends=VGroup(self.linear_label,self.doubling_label).arrange(RIGHT,buff=.55)
        self.legends.next_to(self.axis,UP,buff=.25)
        self.example=MathTex('d=3',font_size=29,color=Palette.RANGE_TEXT).next_to(self.legends,UP,buff=.18)
        self.guide=Line(self.axis.c2p(start,0),self.axis.c2p(start,max(self.linear_fn(start),self.doubling_fn(start))),
                        color=Palette.GUIDE,stroke_width=2)
        self.p_linear=Dot(self.axis.c2p(start,self.linear_fn(start)),radius=.065,color=Palette.ORANGE)
        self.p_doubling=Dot(self.axis.c2p(start,self.doubling_fn(start)),radius=.065,color=Palette.BLUE)
        tex=(rf'n=2^{{{int(start)}}}' if growth else f'k={int(start)}')
        self.cursor_tag=MathTex(tex,font_size=29,color=Palette.TEXT).next_to(self.axis,DOWN,buff=.18)
        values=(12,14,16) if growth else (2,3,4,5,6)
        self.tags={int(start):self.cursor_tag}
        for value in values:
            if value==start:continue
            target=(rf'n=2^{{{value}}}' if growth else f'k={value}')
            self.tags[value]=MathTex(target,font_size=29,color=Palette.TEXT).move_to(self.cursor_tag)
        self.future_tags=VGroup(*(tag for value,tag in self.tags.items() if value!=start))
        self.core=VGroup(self.axis,self.guide,self.p_linear,self.p_doubling,self.example,self.cursor_tag)
        self.linear=VGroup(self.curve_linear,self.linear_label)
        self.doubling=VGroup(self.curve_doubling,self.doubling_label)
        self.context=VGroup(self.linear,self.doubling)
        super().__init__(self.core,self.linear,self.doubling)
        self.value=start
        self.guide.set_z_index(GraphLayer.GUIDE)
        self.p_linear.set_z_index(GraphLayer.POINT);self.p_doubling.set_z_index(GraphLayer.POINT)
        self.legends.set_z_index(GraphLayer.LABEL);self.example.set_z_index(GraphLayer.LABEL)
        for tag in self.tags.values():tag.set_z_index(GraphLayer.LABEL)

    def place_at(self,position):
        before=center(self).copy();move_visible_center(self,position)
        self.future_tags.shift(center(self)-before)
        return self

    def entrance(self):
        # Axes and their coordinate labels complete before any curve/point.
        return [Succession(AnimationGroup(*self.axis.entrance(),run_time=.2),
            AnimationGroup(Create(self.curve_linear),Create(self.curve_doubling),Create(self.guide),
                FadeIn(self.p_linear),FadeIn(self.p_doubling),InkWrite(self.example),InkWrite(self.cursor_tag),
                InkWrite(self.linear_label),InkWrite(self.doubling_label),run_time=.3))]

    def animations_to(self,end):
        start=self.value;self.value=float(end)
        moving=VGroup(self.guide,self.p_linear,self.p_doubling)
        def update(group,alpha):
            x=(1-alpha)*start+alpha*end
            group[0].put_start_and_end_on(self.axis.c2p(x,0),self.axis.c2p(x,max(self.linear_fn(x),self.doubling_fn(x))))
            group[1].move_to(self.axis.c2p(x,self.linear_fn(x)))
            group[2].move_to(self.axis.c2p(x,self.doubling_fn(x)))
        tag=self.tags[int(end)]
        return [UpdateFromAlphaFunc(moving,update),Transform(self.cursor_tag,tag)]
