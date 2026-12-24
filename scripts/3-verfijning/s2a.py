import numpy as np,time,sys
from g import *; from sub import refine; from sig import signal; from rf import loadc
t=time.time(); z=np.load('s1.npz'); D=np.load('s1_d.npz'); R=np.load('reg.npz'); v,f=z['v'],z['f'].astype(np.int64)
names=['kraag','revers','mrechts','mlinks','zoom','voorrand','gordel','hoofd','hand_l','hand_r','boek','zuil','voet','hals']; at=[R[k].astype(np.float32) for k in names]
mask=sum(at[:7])+at[9]
assert "P" in open(__file__).read()
v,f,at=refine(v,f,mask,at+[D['nn'],np.load('h0.npz')['P']]); g=G(v,f); print(len(v),len(f),time.time()-t); R=dict(zip(names+['nn','P'],at)); nn=R['nn']/np.linalg.norm(R['nn'],axis=1,keepdims=True); m=np.clip(sum(R[k] for k in names[:6]),0,1); c=loadc()
q=g.sm(g.n,30); q/=np.linalg.norm(q,axis=1,keepdims=True)
s,B=signal(v,q,f,c,range(22),.10,1.0,4); print(time.time()-t)
np.savez('s2_in.npz',v=v,f=f.astype(np.int32),s=s,B=B,q=q.astype(np.float32),**{k:x for k,x in R.items()})
