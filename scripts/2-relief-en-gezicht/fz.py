import numpy as np,os,sys,time
# per-beeld consistentiecontrole, punten naar schijf (pt/)
cams,nb=np.load('cams.npy',allow_pickle=True); t0=time.time()
have=[i for i in range(len(cams)) if os.path.exists(f'd/{i:03d}.npz')]
C={i:-cams[i][4].T@cams[i][5] for i in have}
from functools import lru_cache
@lru_cache(14)
def get(i):
    z=np.load(f'd/{i:03d}.npz'); c=z['c'].astype(np.float32); D=z['h'][...,0].copy(); D[c>.55]=0
    return D,(z['h'][...,1:]@cams[i][4]).astype(np.float16),c
force='-f' in sys.argv
for i in sorted(have,key=lambda i:cams[i][0]):
    if os.path.exists(f'pt/{i:03d}.npz') and not force: continue
    try: D,Nn,c=get(i)
    except Exception as e: print(i,e); continue
    n,W,H,K,R,t=cams[i]; y,x=np.where(D>0); d=D[y,x]
    X=np.c_[(x-K[0,2])/K[0,0]*d,(y-K[1,2])/K[1,1]*d,d]; X=((X-t)@R).astype(np.float32); N=Nn[y,x].astype(np.float32); cc=c[y,x]
    k=(np.hypot(X[:,0]-.055,X[:,1]+.045)<.75)&(X[:,2]>-.02)&(X[:,2]<2.45); X,N,cc,d=X[k],N[k],cc[k],d[k]
    o=[j for j in nb[i] if j in C]; e=sorted((j for j in have if j!=i and j not in o),key=lambda j:np.linalg.norm(C[j]-C[i]))[:7]; o=o+[j for j in e if R[2]@cams[j][4][2]>.4]
    cnt=np.zeros(len(X),np.int16);acc=X.copy();an=N.copy();fv=np.zeros(len(X),np.int16)
    for j in o:
        try: D2,Nj,cj=get(j)
        except Exception: continue
        _,W2,H2,K2,R2,t2=cams[j]; q=X@R2.T+t2; z=q[:,2]; z1=np.where(z>.05,z,1); u=np.rint(K2[0,0]*q[:,0]/z1+K2[0,2]).astype(int); v=np.rint(K2[1,1]*q[:,1]/z1+K2[1,2]).astype(int)
        ok=(z>.05)&(u>=0)&(v>=0)&(u<W2)&(v<H2); u[~ok]=0;v[~ok]=0; d2=D2[v,u]; N2=Nj[v,u].astype(np.float32)
        g=ok&(d2>0)&(np.abs(d2-z)<.0045*z+.001)&((N2*N).sum(1)>.7); fv+=ok&(d2>z*1.03)&(cj[v,u]<.2)
        Y=np.c_[(u-K2[0,2])/K2[0,0]*d2,(v-K2[1,2])/K2[1,1]*d2,d2]; Y=(Y-t2)@R2; g&=np.linalg.norm(Y-X,axis=1)<.012
        acc[g]+=Y[g];an[g]+=N2[g];cnt+=g
    k=(cnt>=2)&(fv<=cnt); m=(cnt[k]+1)[:,None]
    np.savez(f'pt/{i:03d}.npz',p=(acc[k]/m).astype(np.float32),n=(an[k]/np.linalg.norm(an[k],axis=1,keepdims=True)).astype(np.float16),w=(cnt[k]/(.05+cc[k])/d[k]).astype(np.float32),d=d[k].astype(np.float16))
    print(i,n,len(X),k.sum(),round(time.time()-t0),flush=True)
