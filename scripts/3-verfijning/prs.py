# printversie: relief iets dieper (x1,5 op schaal 0,9 mm), zodat het bij 121 mm hoogte zichtbaar blijft
import numpy as np
from g import G
z=np.load('s4.npz'); v,f=z['v'],z['f'].astype(np.int64); g=G(v,f); g.el=.11; s=g.sig(v,.7); d=v-s; m=np.linalg.norm(d,axis=1,keepdims=True); d*=np.minimum(1,.45/np.maximum(m,1e-6)); R=np.load('s2_in.npz'); face=np.clip(R['hoofd'],0,1)*(v[:,1]<-6); k=.5*(1-.75*face)[:,None]*(v[:,2:]>24.5); np.savez('s4p.npz',v=(v+k*d).astype(np.float32),f=z['f']); print('ok',np.abs(k*d).max())
