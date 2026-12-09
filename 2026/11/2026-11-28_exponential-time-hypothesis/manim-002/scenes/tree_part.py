import scene_bootstrap  # noqa: F401
"""The authored four-variable binary choice diagram reused by groups002/024."""
from manim import VGroup,Circle,Line,MathTex
from style import Palette

def binary_tree():
    levels=[]
    for depth in range(5):
        count=2**depth
        nodes=VGroup(*(Circle(radius=.05,color=Palette.TEXT,fill_color=Palette.TEXT,
                            fill_opacity=1,stroke_width=1).move_to(
                            [-2.7+(i+.5)*5.4/count,1.6-depth*.75,0]) for i in range(count)))
        edges=VGroup()
        if depth:
            for i,node in enumerate(nodes):
                edges.add(Line(levels[-1][1][i//2].get_center(),node.get_center(),
                               color=Palette.TEXT,stroke_width=2))
        labels=VGroup()
        if depth==3:
            for i,node in enumerate(nodes):
                labels.add(MathTex(f'{i:03b}',font_size=28,color=Palette.TEXT).next_to(node,[0,-1,0],buff=.08))
        levels.append(VGroup(edges,nodes,labels))
    levels[3][2].shift([0,-.85,0])
    return VGroup(*levels)

def first_prune_targets(tree):
    return VGroup(tree[4][0][0],tree[4][0][1],tree[4][1][0],tree[4][1][1])

def commit_first_prune(scene,tree,targets):
    # FadeOut(targets) first; otherwise adding the ancestor revives its children.
    tree[4][0].remove(*targets.submobjects[:2])
    tree[4][1].remove(*targets.submobjects[2:])
    scene.remove(*tree.get_family())
    scene.add(tree)
