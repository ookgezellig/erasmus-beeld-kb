import pickle,numpy as np,cv2
from scipy.optimize import least_squares
cams,_=np.load('cams.npy',allow_pickle=True)
def refine(q,rv,tv,f,k,U,src,uvs,X,W,H,it=3,thr=(12,6,3.5),wd=.12):
    x=np.r_[np.ravel(rv),np.ravel(tv),f/1000,k]
    # stralen van bekende camera's
    A=np.zeros_like(X);D=np.zeros_like(X);Z=np.zeros(len(X))
    for i in np.unique(src):
        n,W_,H_,K,R,t=cams[i]; g=src==i; d=np.c_[(uvs[g]-[K[0,2],K[1,2]])/K[0,0],np.ones(g.sum())]@R; d/=np.linalg.norm(d,axis=1,keepdims=True); C=-R.T@t; A[g]=C;D[g]=d;Z[g]=((X[g]-C)*d).sum(1)
    def pr(x,P): return cv2.projectPoints(P,x[:3],x[3:6],np.array([[x[6]*1000,0,W/2],[0,x[6]*1000,H/2],[0,0,1.]]),np.array([x[7],0,0,0.]))[0][:,0]
    def rr(x,I):
        p=pr(x,A[I]+D[I]*Z[I,None]); p2=pr(x,A[I]+D[I]*(Z[I,None]+.01)); l=p2-p; L=np.linalg.norm(l,axis=1,keepdims=True)+1e-6; l/=L; e=U[I]-p; s=(e*l).sum(1); pe=e[:,0]*l[:,1]-e[:,1]*l[:,0]; return pe,s/L[:,0]*10  # mm langs de straal
    I=np.arange(len(U))
    for th in thr:
        pe,s=rr(x,np.arange(len(U))); I=np.where((np.abs(pe)<th*(3 if th>10 else 1))&(np.abs(s)<30))[0]
        r=least_squares(lambda x:np.r_[np.concatenate([a*b for a,b in zip(rr(x,I),(1,wd))]),(x[6]-1.5)*20,x[7]*40],x,loss='soft_l1',f_scale=2); x=r.x
    pe,s=rr(x,I); print(q,len(I),'epi med',np.median(np.abs(pe)).round(2),'diepte mm',np.median(np.abs(s)).round(1),'f',x[6]*1000,'k',x[7],{int(i):int((src[I]==i).sum()) for i in np.unique(src[I])}, 'C',(-cv2.Rodrigues(x[:3])[0].T@x[3:6]).round(3)); return x,I
