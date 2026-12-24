import numpy as np
from g import *
z=np.load('fin5.npz'); P=np.load('h0.npz')['P']; R=np.load('reg.npz'); v=z['v']; n=normals(P.astype(float),z['f'].astype(np.int64)); m=R['boek']>.95
def plane(k):
    p=P[k]; w=np.ones(len(p)); 
    for _ in range(30):
        c=np.average(p,axis=0,weights=w); q=p-c; e,V=np.linalg.eigh((q*w[:,None]).T@q); a=V[:,0]; r=q@a; w=1/(1+(r/.15)**2)**2
    return a,c@a,np.percentile(np.abs(r),[50,90]).round(3)
az=np.degrees(np.arctan2(n[:,0],-n[:,1]))  # 0=voor, 90=rechts(+x)
k=m&(np.abs(n[:,2])<.35); H,e=np.histogram(az[k],36,(-180,180)); print([(int(a),int(h)) for a,h in zip(e,H) if h>150])
B={}
for nm,a0 in(('voorkant',-42),('snede',47),('achterkant',133)):
    d=np.abs((az-a0+180)%360-180)<16; kk=k&d&(P[:,2]>89.5)&(P[:,2]<(107 if nm=='voorkant' else 98 if nm=='snede' else 97)); a,b,q=plane(kk); 
    if a@n[kk].mean(0)<0: a,b=-a,-b
    B[nm]=(a,b); p=P[kk]; r=np.cross([0,0,1.],a); r/=np.linalg.norm(r); print(nm,kk.sum(),a.round(3),round(b,2),q,'az',np.degrees(np.arctan2(a[0],-a[1])).round(1),'langs',np.percentile(p@r,[.5,99.5]).round(2),'z',np.percentile(p[:,2],[.5,99.5]).round(1))
import pickle; pickle.dump(B,open('boek.pkl','wb'))
