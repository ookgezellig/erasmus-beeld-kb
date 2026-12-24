import numpy as np
def refine(v,f,mask,attrs=()):
    """deelt vlakken met mask>.05 in vieren, sluit netjes aan; attrs: lijst arrays per punt"""
    f=f.astype(np.int64); mk=(mask[f]>.05).any(1); n=len(v); E=np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1); a=E.min(2)*n+E.max(2); u=np.unique(a[mk]); ix=np.searchsorted(u,a); ix=np.minimum(ix,len(u)-1); s=u[ix]==a; m=np.where(s,ix+n,-1); p,q=u//n,u%n
    V=np.r_[v,(v[p]+v[q])/2].astype(np.float32); A=[np.concatenate([x,(x[p]+x[q])/2]).astype(np.float32) for x in attrs]; c=s.sum(1); out=[f[c==0]]
    k=c==3; F,M=f[k],m[k]; out+=[np.c_[F[:,0],M[:,0],M[:,2]],np.c_[M[:,0],F[:,1],M[:,1]],np.c_[M[:,2],M[:,1],F[:,2]],M]
    for r in range(3):
        R=[(r+i)%3 for i in range(3)]; F,M,S=f[:,R],m[:,R],s[:,R]
        k=(c==1)&S[:,0]; out+=[np.c_[F[k,0],M[k,0],F[k,2]],np.c_[M[k,0],F[k,1],F[k,2]]]
        k=(c==2)&~S[:,2]; out+=[np.c_[M[k,0],F[k,1],M[k,1]],np.c_[F[k,0],M[k,0],M[k,1]],np.c_[F[k,0],M[k,1],F[k,2]]]
    return V,np.concatenate(out).astype(np.int64),A
