import sys,numpy as np
from rf import *
import trimesh
def ld(p):
    if p.endswith('.stl'): t=trimesh.load(p,process=True); return Mesh(np.asarray(t.vertices),np.asarray(t.faces))
    return Mesh(p)
