import pickle,numpy as np,cv2,time
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
fs=pickle.load(open('h2/cams.pkl','rb')); F={c[0]:c for c in fs}; out=pickle.load(open('m4.pkl','rb'))
# waarnemingen in fijne uitsnede (zonder vervorming); vrije camera's: p/*, video vast
free=sorted({n for k in out for n in k if n[0]=='p'}); fi={n:i for i,n in enumerate(free)}
def tri(a,b,ua,ub):
    A,B=F[a],F[b]; Pa=A[3]@np.c_[A[4],A[5]];Pb=B[3]@np.c_[B[4],B[5]]; X=cv2.triangulatePoints(Pa,Pb,ua.T.astype(float),ub.T.astype(float)); return (X[:3]/X[3]).T
def proj(c,X,dx=None):
    q=X@c[4].T+c[5]; u=q[:,:2]/q[:,2:]*c[3][0,0]+[c[3][0,2],c[3][1,2]]; return u
import collections
par={}; P=[];obs=[]  # sporen via union-find op (beeld, kp)
key={};
def fnd(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
pos={}
for (a,b),(ua,ub) in out.items():
    for p,q in zip(ua,ub):
        ka=(a,round(float(p[0]),1),round(float(p[1]),1));kb=(b,round(float(q[0]),1),round(float(q[1]),1))
        for k,z in((ka,p),(kb,q)):
            if k not in par: par[k]=k;pos[k]=z
        par[fnd(ka)]=fnd(kb)
g=collections.defaultdict(list)
for k in par: g[fnd(k)].append(k)
tr=[v for v in g.values() if len({k[0] for k in v})==len(v)>=2]; print('sporen',len(tr),collections.Counter(len(t) for t in tr))
def dlt(t,cams):
    A=[]
    for k in t:
        c=cams[k[0]]; Pm=c[3]@np.c_[c[4],c[5]]; u,v=pos[k]; A+= [(u*Pm[2]-Pm[0])/c[3][0,0],(v*Pm[2]-Pm[1])/c[3][0,0]]
    X=np.linalg.svd(np.array(A))[2][3]; return X[:3]/X[3]
X=np.array([dlt(t,F) for t in tr]); ok=np.linalg.norm(X-[.1,-.08,2.05],axis=1)<.7
ob=[(i,k) for i,t in enumerate(tr) if ok[i] for k in t]; oi=np.array([o[0] for o in ob]); on=[o[1][0] for o in ob]; uv=np.array([pos[o[1]] for o in ob]).astype(float)
R0=np.array([F[n][4] for n in on]);T0=np.array([F[n][5] for n in on]);f0=np.array([F[n][3][0,0] for n in on]);c0=np.array([[F[n][3][0,2],F[n][3][1,2]] for n in on]); sc=np.array([F[n][7] for n in on])/2000
ci=np.array([fi.get(n,-1) for n in on]); NP=9
def resid(x,oi,sel):
    cp=x[:len(free)*NP].reshape(-1,NP); X=x[len(free)*NP:].reshape(-1,3); q=np.einsum('nij,nj->ni',R0[sel],X[oi])+T0[sel]; i=ci[sel]; w=np.where(i[:,None]>=0,cp[i],0)
    q=q+np.cross(w[:,:3],q)+w[:,3:6]*.1; p=q[:,:2]/q[:,2:]; r2=(p**2).sum(1); d=1+w[:,7]*r2*.1+w[:,8]*r2**2*.1
    u=p*(f0[sel]*(1+w[:,6]*.1)*d)[:,None]+c0[sel]; return (u-uv[sel])/sc[sel][:,None]
use=np.arange(len(ob)); cp=np.zeros(len(free)*NP); Xc=X.copy()
for rd,(th,fs_) in enumerate(((60,6),(25,3),(10,2),(5,1.5))):
    e=np.linalg.norm(resid(np.r_[cp,Xc.ravel()],oi,np.arange(len(ob))),axis=1); good=e<th; cnt=np.bincount(oi[good],minlength=len(X)); good&=cnt[oi]>=2; sel=np.where(good)[0]
    pid,inv=np.unique(oi[sel],return_inverse=True); n=len(sel); A=lil_matrix((2*n+len(free)*NP,len(free)*NP+3*len(pid)),dtype=np.int8)
    r=np.arange(n)
    for a in(0,1):
        for k in range(NP): m=ci[sel]>=0; A[2*r[m]+a,ci[sel][m]*NP+k]=1
        for k in range(3): A[2*r+a,len(free)*NP+3*inv+k]=1
    for k in range(len(free)*NP): A[2*n+k,k]=1
    pr=np.tile([0,0,0,0,0,0,.5,2,2.],len(free))
    s=least_squares(lambda x:np.r_[resid(x,inv,sel).ravel(),x[:len(free)*NP]*pr],np.r_[cp,Xc[pid].ravel()],jac_sparsity=A,loss='soft_l1',f_scale=fs_,x_scale='jac',max_nfev=40,method='trf'); cp=s.x[:len(free)*NP]; Xc[pid]=s.x[len(free)*NP:].reshape(-1,3)
    e=np.linalg.norm(resid(s.x,inv,sel),axis=1); print(rd,n,len(pid),'med px(2000/m)',np.median(e).round(2),np.percentile(e,90).round(2),{f:(int((ci[sel]==i).sum()),np.median(e[ci[sel]==i]).round(2)) for f,i in fi.items() if (ci[sel]==i).any()},flush=True)
cp=cp.reshape(-1,NP); print({f:cp[i].round(3) for f,i in fi.items()})
np.save('bapts.npy',Xc[pid]); pickle.dump({f:cp[i] for f,i in fi.items()},open('ba.pkl','wb'))
