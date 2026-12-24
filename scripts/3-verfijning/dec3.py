import numpy as np,fast_simplification as fs
from fin import toM,arr,stl
z=np.load('v10p.npz')
for doel,uit in((500000,'prd.npz'),(1000000,'prdb.npz')):
    v,f=z['v'],z['f']
    for ag in(3,4,6,8):
        if len(f)>doel*1.02: v,f=fs.simplify(v,f,target_count=doel,agg=ag)
    M=toM(v,f); print(M.status(),M.num_tri(),M.volume(),M.genus(),M.bounding_box()); M=max(M.decompose(),key=lambda q:q.volume()); v,f=arr(M); np.savez(uit,v=v,f=f)
