import numpy as np,scipy.sparse as sp,open3d as o3d,trimesh,time
from fin import *
from apply import normals
import numba as nbx
@nbx.njit(parallel=True,fastmath=True,cache=True)
def _it(p,c,w,x,n,l):
    x=x.copy(); y=np.empty_like(x); m=x.shape[1]
    for _ in range(n):
        for i in nbx.prange(len(p)-1):
            for k in range(m):
                a=np.float32(0)
                for j in range(p[i],p[i+1]): a+=w[j]*x[c[j],k]
                y[i,k]=(1-l)*x[i,k]+l*a
        x,y=y,x
    return x
class G:
    def __init__(s,v,f):
        s.v=v;s.f=f;s.n=normals(v.astype(float),f).astype(np.float32); e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1); k=np.unique(e[:,0].astype(np.int64)*len(v)+e[:,1]); a,b=k//len(v),k%len(v)
        s.r=np.r_[a,b].astype(np.int32);s.c=np.r_[b,a].astype(np.int32); s.N=len(v); s.A=s.mat(np.ones(len(s.r),np.float32)); d=v[s.c]-v[s.r]; s.L=np.linalg.norm(d,axis=1)+1e-6; s.u=(d/s.L[:,None]).astype(np.float32); s.el=np.median(s.L)
    def mat(s,w):
        A=sp.csr_matrix((w.astype(np.float32),(s.r,s.c)),(s.N,s.N)); d=np.asarray(A.sum(1)).ravel(); return sp.diags(1/np.maximum(d,1e-9)).astype(np.float32)@A
    def sm(s,x,it,A=None,l=.5):
        A=s.A if A is None else A; x=x.astype(np.float32)
        for _ in range(it): x=(1-l)*x+l*(A@x)
        return x
    def sig(s,x,mm,A=None):
        n=max(1,int(round((mm/s.el)**2*2)))
        if n<16: return s.sm(x,n,A)
        A=s.A if A is None else A; return _it(A.indptr,A.indices,A.data.astype(np.float32),x.reshape(len(x),-1).astype(np.float32),int(round(n/1.8)),np.float32(.9)).reshape(x.shape)   # var per stap ~ l*el^2/2 per as
    def grad(s,h):
        w=(h[s.c]-h[s.r])/s.L; g=np.stack([np.bincount(s.r,w*s.u[:,i],s.N) for i in range(3)],1)/np.maximum(np.bincount(s.r,minlength=s.N),1)[:,None]*2; return (g-(g*s.n).sum(1,keepdims=True)*s.n).astype(np.float32)
    def tensor(s,h,mm):
        g=s.grad(h); T=np.stack([g[:,0]**2,g[:,1]**2,g[:,2]**2,g[:,0]*g[:,1],g[:,0]*g[:,2],g[:,1]*g[:,2]],1); T=s.sig(T,mm); M=np.empty((s.N,3,3),np.float32)
        for k,(i,j) in enumerate(((0,0),(1,1),(2,2),(0,1),(0,2),(1,2))): M[:,i,j]=M[:,j,i]=T[:,k]
        w,V=np.linalg.eigh(M); e1=V[:,:,2]; coh=(w[:,2]-w[:,1])/(w[:,2]+w[:,1]+1e-9); return e1,coh,np.sqrt(np.maximum(w[:,2],0))
    def along(s,h,e1,mm,k=12.):
        """uitsmeren langs de plooi (loodrecht op e1)"""
        c=(s.u*e1[s.r]).sum(1)**2; c2=(s.u*e1[s.c]).sum(1)**2; A=s.mat(np.exp(-k*.5*(c+c2))); return s.sig(h,mm,A)
