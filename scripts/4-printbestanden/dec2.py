import numpy as np,fast_simplification as fs,trimesh
from fin import toM,arr,stl
z=np.load('prv.npz'); v,f=z['v'],z['f']
for ag in(3,4,6): 
    if len(f)>510000: v,f=fs.simplify(v,f,target_count=500000,agg=ag)
M=toM(v,f); print(M.status(),M.num_tri(),M.volume(),M.bounding_box()); M=max(M.decompose(),key=lambda q:q.volume()); v,f=arr(M); np.savez('prd.npz',v=v,f=f); stl('prd.stl',v,f)
