import sys,numpy as np,manifold3d as mf,trimesh
from vox2 import run
from fin import toM,arr,stl
src,out=sys.argv[1],sys.argv[2]; hb=float(sys.argv[3]) if len(sys.argv)>3 else .2; hk=float(sys.argv[4]) if len(sys.argv)>4 else .1
a=run(src,'t_b.stl',hb,lo=(-40,-32,23.3),hi=(40,32,166.2)); A=toM(np.asarray(a.vertices),np.asarray(a.faces)); del a
b=run(src,'t_k.stl',hk,lo=(-37,-27,165.6),hi=(29,24,201.5)); B=toM(np.asarray(b.vertices),np.asarray(b.faces)); del b
A=A.trim_by_plane((0,0,-1),-165.95); B=B.trim_by_plane((0,0,1),165.85); M=A+B; M=max(M.decompose(),key=lambda q:q.volume()); v,f=arr(M); print(out,len(f),M.volume(),M.genus(),M.bounding_box()); stl(out,v,f); np.savez(out[:-4]+'.npz',v=v.astype(np.float32),f=f.astype(np.int32))
