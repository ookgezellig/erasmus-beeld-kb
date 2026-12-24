import numpy as np
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d
from comp import build
BT=np.array([.0638,-.1262,2.337]); CO=np.array([[.137,-.248],[-.062,-.205],[-.026,-.003],[.186,-.040]])
def dome(P,N,verbose=True):
    """bovenkant van de baret: rand uit de scan, bol gepast op losse meetpunten, met vier naden en knoop"""
    d=P[:,:2]-BT[:2]; th=np.arctan2(d[:,1],d[:,0]); r=np.hypot(*d.T); k=(P[:,2]>2.21)&(P[:,2]<2.31)&(r>.09)&(r<.17); nb=180; b=((th[k]+np.pi)/(2*np.pi)*nb).astype(int)%nb
    R=np.full(nb,np.nan);Z=np.full(nb,np.nan)
    for i in range(nb):
        m=(np.abs((b-i+nb/2)%nb-nb/2)<=1)
        if m.sum()<6: continue
        rr=r[k][m];zz=P[k][m,2]; R[i]=np.percentile(rr,92); s=rr>R[i]-.006; Z[i]=np.median(zz[s])
    g=np.isfinite(R); x=np.arange(nb); R=np.interp(x,x[g],R[g],period=nb);Z=np.interp(x,x[g],Z[g],period=nb); 
    # uitschieters
    for _ in range(2):
        for A in(R,Z):
            M=np.array([np.median(np.take(A,range(i-5,i+6),mode='wrap')) for i in x]); o=np.abs(A-M)>(.008 if A is R else .012); A[o]=M[o]
    Rs=gaussian_filter1d(R,1.2,mode='wrap'); Zs=gaussian_filter1d(Z,3.5,mode='wrap')
    fr=lambda A,t:np.interp(t,x+.5,A,period=nb)
    ta=(th+np.pi)/(2*np.pi)*nb; qa=r/fr(Rs,ta); Q0=.86; ZC=np.full(nb,np.nan)
    kk=(np.abs(qa-Q0)<.05)&(P[:,2]>fr(Zs,ta)+.002)&(P[:,2]<fr(Zs,ta)+.035); bb=ta.astype(int)%nb
    for i in range(nb):
        m=kk&(np.abs((bb-i+nb/2)%nb-nb/2)<=3)
        if m.sum()>=12: ZC[i]=np.median(P[m,2]-fr(Zs,ta[m]))
    g=np.isfinite(ZC); print('randbolling',g.sum(),np.nanmedian(ZC)); md=np.nanmedian(ZC); ZC=np.where(g,ZC,md); ZC=gaussian_filter1d(np.clip(ZC,.6*md,1.4*md),5,mode='wrap')
    Zw=Zs; Rw=Rs; Rs=Rs*Q0; Zs=Zs+ZC
    tri=np.load('tri5.npy'); B=np.load('bapts.npy'); hz=np.load('hc.npz')['p'][::5]; Q=np.r_[tri,B,hz]; dq=Q[:,:2]-BT[:2]; tq=(np.arctan2(dq[:,1],dq[:,0])+np.pi)/(2*np.pi)*nb; f=lambda A,t:np.interp(t,x+.5,A,period=nb); rq=np.hypot(*dq.T)/f(Rs,tq); k=(rq>.15)&(rq<.97)&(Q[:,2]>2.255)&(Q[:,2]<2.36)
    zt=BT[2]-.008; h=(Q[k][:,2]-f(Zs,tq[k]))/(zt-f(Zs,tq[k]))
    s=least_squares(lambda a:(1-rq[k]**a[0])*(1+a[1]*rq[k])-h,[1.5,0],loss='soft_l1',f_scale=.05); a=s.x
    if verbose: print('rand r',Rs.min().round(3),Rs.max().round(3),'z',Zs.min().round(3),Zs.max().round(3),'bol',a,k.sum(),'rest mm',np.median(np.abs(s.fun)*70).round(1))
    g=.0022; X,Y=np.meshgrid(np.arange(-.17,.17,g),np.arange(-.17,.17,g)); 
    def zf(X,Y):
        t=(np.arctan2(Y,X)+np.pi)/(2*np.pi)*nb; q=np.hypot(X,Y)/f(Rs,t); z=f(Zs,t)+(zt-f(Zs,t))*np.maximum(0,(1-np.minimum(q,1.2)**a[0]))*(1+a[1]*q)
        # naden
        for c in CO:
            u=(c-BT[:2]);L=np.hypot(*u);u=u/L; l=X*u[0]+Y*u[1]; e=np.abs(-X*u[1]+Y*u[0]); z=z+.0042*np.where((l>0),np.exp(-(e/.0052)**4),0)*np.clip((1.2-q)/.06,0,1)
        # knoop
        rr=np.hypot(X,Y); z=np.maximum(z,np.where(rr<.0175,zt-.002+.015*np.sqrt(np.maximum(0,1-(rr/.0175)**2)),-9)); return z,q
    z,q=zf(X,Y); zx=(zf(X+.0006,Y)[0]-zf(X-.0006,Y)[0])/.0012; zy=(zf(X,Y+.0006)[0]-zf(X,Y-.0006)[0])/.0012; k=(q<1.0)
    n=np.stack([-zx,-zy,np.ones_like(zx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); D=np.stack([X+BT[0],Y+BT[1],z],-1)[k]
    def inside(P): 
        d=P[:,:2]-BT[:2]; t=(np.arctan2(d[:,1],d[:,0])+np.pi)/(2*np.pi)*nb; q=np.hypot(*d.T)/f(Rs,t); return (P[:,2]>2.2)&(((q<1.0)&(P[:,2]>f(Zw,t)-.012))|((q*Q0>1.08)&(q<2.4))|((P[:,2]>f(Zs,t)+.008)&(q<2.4)))
    return D,n[k],inside
