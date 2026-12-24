import numpy as np,time
from g import *
z=np.load('fin5.npz'); f=z['f'].astype(np.int64); q=np.load('h0.npz'); r=np.load('h1.npz'); R={k:x.astype(np.float32) for k,x in np.load('reg.npz').items()}; P=q['P'].astype(np.float32); d=-q['d']; nn=np.load('nb.npy').astype(np.float32); t=time.time()
g=G(P,f); P0=g.sm(P,3); g=G(P0,f)
robe=np.clip(1-sum(R[k] for k in('hoofd','hand_l','hand_r','boek','zuil','voet','hals')),0,1)
# basis: kleine vorm alleen langs de plooien doorgeven, zwakke vlekken dempen
S3=g.sig(P0,1.6); k=((P0-S3)*nn).sum(1); e1,coh,m=g.tensor(k,1.5); k2=g.along(k,e1,3.); s2=np.sqrt(g.sig(k2*k2,1.5)); gain=np.clip((s2-.012)/.03,0,1); print('basisdetail',np.percentile(s2,[10,50,90]),time.time()-t)
kb=k2*gain*1.45
# relief: richting voorgeschreven op de rug (langs zwaartekracht), gordel dwars, elders de plooirichting van de basis zelf
up=np.array([0,0,1.],np.float32); vert=up-nn*nn[:,2:]; vert/=np.linalg.norm(vert,axis=1,keepdims=True)+1e-6; hor=np.cross(nn,vert)
h=g.sig(d,.2); er,cr,mr=g.tensor(g.sig(d,.35),1.6)
x,y,zz=P0.T; back=np.clip((nn[:,1]+.05)/.3,0,1)*np.clip((x+27)/3,0,1)*np.clip((13-x)/2,0,1)*robe*np.clip((zz-26)/3,0,1)
def comb(e0,w): # mengrichting: tensor + voorkeur
    M=(cr[:,None,None]*np.einsum('ni,nj->nij',er,er)+w*np.einsum('ni,nj->nij',e0,e0)); _,V=np.linalg.eigh(M); return V[:,:,2].astype(np.float32)
eb=comb(hor,.9); hb=g.along(h,eb,4.5,14); print(time.time()-t)
eg=comb(vert,1.2); hg=g.along(h,comb(vert*np.clip(nn[:,1:2]*3,0,1),1.2),1.1,14)
e2,c2,m2=g.tensor(hb,1.6); cb=np.clip((c2-.6)/.3,0,1)
hr=g.along(h,er,4.,14); e3,c3,m3=g.tensor(hr,2.); cs=np.clip((c3-.75)/.2,0,1)*np.clip((zz-100)/15,0,1)*.8   # mouwen/boven: alleen lange plooien
soft=lambda a,t:np.sign(a)*np.maximum(np.abs(a)-t,0)
H=soft(hb,.012)*np.clip((c2-.5)/.3,0,1)*back*1.7+soft(hr,.03)*cs*(1-back)
H=H*(1-R['gordel'])+(hg*1.3)*R['gordel']
bont=np.clip(R['kraag']+R['revers']+R['mrechts']+R['mlinks']+R['zoom']+R['voorrand'],0,1)
kb=kb*(1-R['gordel'])+k*R['gordel']*1.15
V1=S3+nn*(kb+H*(1-bont))[:,None]; keep=np.clip(1-robe,0,1); F5=z['v']
V=V1*(1-keep)[:,None]+F5*keep[:,None]; V=g.sm(V,2)*robe[:,None]+V*(1-robe[:,None]); print(time.time()-t)
np.savez('s1.npz',v=V.astype(np.float32),f=z['f']); np.savez('s1_d.npz',S3=S3,kb=kb.astype(np.float32),H=H.astype(np.float32),nn=nn,robe=robe,bont=bont,back=back)
