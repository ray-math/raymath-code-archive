import scene_bootstrap  # noqa: F401
"""Deferred timing adapter for existing common layout/copy methods.
No placement/math/speech times are inferred here. The caller declares duration
and lifecycle, and the existing AudioCueBudget checks actual Scene.play events.
"""
from math import ceil
class TimedCall:
    audio_callback=True
    def __init__(self,scene,callback,seconds):
        self.scene,self.callback,self.seconds=scene,callback,seconds
        self.actual=None
    def audio_timing(self,fps):
        values=(self.seconds,) if isinstance(self.seconds,(int,float)) else tuple(self.seconds)
        return {'duration':sum(ceil(x*fps-1e-9)/fps for x in values),'onset':0.}
    def __call__(self):
        start=float(self.scene.renderer.time)
        self.callback()
        end=float(self.scene.renderer.time)
        self.actual={'callback_start':start,'callback_end':end}
    def audio_timing_actual(self):
        if self.actual is None:raise ValueError('Deferred call not executed')
        return dict(self.actual)
    def audio_events(self):
        x=self.audio_timing_actual();return {'onset':x['callback_start'],'end':x['callback_end']}
