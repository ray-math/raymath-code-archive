import scene_bootstrap  # noqa: F401
from templates import EquationHandoff
THEOREM=r'(n+m)^{O_k(1)}\,2^{O_k\!\left(\frac{n\log\log n}{\sqrt{\log n}}\right)}.'
PAPER_CENTER=(0.,1.4892984666666669,0.)
PAPER=EquationHandoff(tex=(THEOREM,),font_size=64,center=PAPER_CENTER)
