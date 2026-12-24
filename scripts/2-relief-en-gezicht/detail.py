import numpy as np,cv2,pickle,trimesh,open3d as o3d,sys,os,time
from multiprocessing import Pool
from fin import RZ,CX,CY,S as SC
OUT=sys.argv[2] if len(sys.argv)>2 else 'dt'; MESH=sys.argv[1] if len(sys.argv)>1 else 'base.stl'
def load():
    t=trimesh.load(MESH); v=(np.asarray(t.vertices)/SC+[CX,CY,0])@RZ; return v,np.asarray(t.faces),np.asarray(t.vertex_normals)@RZ
def jobs():
    J=[]
    for n,W,H,K,R,t,I,res in pickle.load(open('fine3.pkl','rb')):
        if n[0]=='p' or n in('v/0390.jpg','v/0446.jpg','v/0459.jpg'):
            q=min(1,1500/res)
            if q<1: I=cv2.resize(I,None,fx=q,fy=q,interpolation=cv2.INTER_AREA); K=K.copy();K[:2]*=q
            J.append(('h_'+n[:-4].replace('/','_'),K,R,t,I))
    import pycolmap as pc
    rec=pc.Reconstruction('best2'); prm={i.name:rec.cameras[i.camera_id].params for i in rec.images.values()}
    C=np.load('cams.npy',allow_pickle=True)[0]; vs=[c for c in C if c[0][0]=='v'][::6]
    for n,W,H,K,R,t in [c for c in C if c[0][0]=='p']+vs:
        F,cx,cy,k=prm[n]; src=cv2.imread('all/'+n,0); h,w=src.shape; K2=np.array([[F,0,w/2],[0,F,h/2],[0,0,1.]]); m1,m2=cv2.initUndistortRectifyMap(np.array([[F,0,cx],[0,F,cy],[0,0,1.]]),np.array([k,0,0,0.]),None,K2,(w,h),cv2.CV_32FC1)
        J.append(('b_'+n[:-4].replace('/','_'),K2,R,t,cv2.remap(src,m1,m2,cv2.INTER_LINEAR)))
    return J
def init():
    global V,F_,N,SCN; V,F_,N=load(); SCN=o3d.t.geometry.RaycastingScene(nthreads=1); SCN.add_triangles(o3d.core.Tensor(V.astype(np.float32)),o3d.core.Tensor(F_.astype(np.uint32)))
def Du(h): o=np.zeros_like(h); o[:,:-1]=h[:,1:]-h[:,:-1]; return o
def Dv(h): o=np.zeros_like(h); o[:-1]=h[1:]-h[:-1]; return o
def Dut(g): o=np.zeros_like(g); o[:,1:]+=g[:,:-1]; o[:,:-1]-=g[:,:-1]; return o
def Dvt(g): o=np.zeros_like(g); o[1:]+=g[:-1]; o[:-1]-=g[:-1]; return o
def one(j):
    n,K,R,t,I=j; f=f'{OUT}/{n}.npz'
    if os.path.exists(f): return
    t0=time.time(); H,W=I.shape; C=-np.linalg.inv(R)@t; y,x=np.mgrid[0:H,0:W]; d=np.stack([(x-K[0,2])/K[0,0],(y-K[1,2])/K[1,1],np.ones((H,W))],-1)@R
    r=SCN.cast_rays(o3d.core.Tensor(np.concatenate([np.broadcast_to(C,d.shape),d],-1).astype(np.float32)),nthreads=1); D=r['t_hit'].numpy(); hit=np.isfinite(D); D=np.where(hit,D,0); pid=r['primitive_ids'].numpy(); uv=r['primitive_uvs'].numpy(); pid=np.where(hit,pid,0).astype(np.int64); T=F_[pid]
    n_=N[T[...,0]]*(1-uv.sum(-1))[...,None]+N[T[...,1]]*uv[...,:1]+N[T[...,2]]*uv[...,1:]; n_/=np.linalg.norm(n_,axis=-1,keepdims=True)+1e-9; n_=n_.astype(np.float32)
    dl=np.linalg.norm(d,axis=-1); cs=-(n_*d).sum(-1)/dl; px=np.median(D[hit])/K[0,0] if hit.any() else 1
    dd=np.where(hit,D,99).astype(np.float32); edge=(cv2.dilate(dd,np.ones((3,3)))-cv2.erode(dd,np.ones((3,3))))>.018; edge=cv2.dilate(edge.astype(np.uint8),np.ones((5,5)))>0
    m=hit&(cs>.22)&(I<250)&~edge
    if m.sum()<5000: return
    G=cv2.GaussianBlur(cv2.medianBlur(I,3).astype(np.float32),(0,0),.8); mf=m.astype(np.float32)
    sg=max(8,.035/px); B=lambda a:cv2.GaussianBlur(a,(0,0),sg); mu=B(G*mf)/(B(mf)+1e-6); I1=G/(mu+8)
    # plaatselijke belichting: I ~ b0 + b.n
    q=cv2.resize; st=4; g=lambda a:cv2.GaussianBlur(q(a,(W//st,H//st),interpolation=cv2.INTER_AREA),(0,0),max(3,.06/px/st)); M=np.empty((H//st,W//st,4,4),np.float32);Rh=np.empty((H//st,W//st,4),np.float32); bas=[np.ones_like(mf)]+[n_[...,i] for i in range(3)]
    for i in range(4):
        for k in range(i,4): M[...,i,k]=M[...,k,i]=g(mf*bas[i]*bas[k])
        Rh[...,i]=g(mf*bas[i]*I1)
    k=m[::3,::3]; A=np.stack([b[::3,::3][k] for b in bas],-1); bg=np.linalg.lstsq(A.T@A+1e-3*np.eye(4)*len(A),A.T@I1[::3,::3][k],rcond=None)[0]; lam=np.diag([1e-3,.02,.02,.02]).astype(np.float32); s_=np.maximum(M[...,0,0],1e-4)[...,None]; b=np.linalg.solve(M+lam*s_[...,None],(Rh+(lam@bg)*s_)[...,None])[...,0].astype(np.float32); b=q(b,(W,H))
    pred=sum(b[...,i]*bas[i] for i in range(4)); r_=np.where(m,I1-pred,0).astype(np.float32); s5=.05/px; r_-=np.where(m,cv2.GaussianBlur(r_,(0,0),s5)/(cv2.GaussianBlur(mf,(0,0),s5)+1e-6),0); r_=np.clip(r_,-.3,.3)
    bv=b[...,1:]; bm=np.linalg.norm(bv,axis=-1); fl=.45; bv=bv*np.maximum(1,fl/(bm+1e-6))[...,None]; bm=max(fl,np.median(np.linalg.norm(bv,axis=-1)[m]))
    ru=(R[0]/K[0,0]).astype(np.float32);rv=(R[1]/K[1,1]).astype(np.float32); nd_=(n_*d).sum(-1); nd_=np.where(np.abs(nd_)<.05,-.05,nd_)
    Xu=(D[...,None]*(ru-d*((n_@ru)/nd_)[...,None])).astype(np.float32); Xv=(D[...,None]*(rv-d*((n_@rv)/nd_)[...,None])).astype(np.float32)
    E=(Xu*Xu).sum(-1);Fm=(Xu*Xv).sum(-1);Gm=(Xv*Xv).sum(-1); det=E*Gm-Fm*Fm+1e-20; bu=(bv*Xu).sum(-1);bw=(bv*Xv).sum(-1); au=-(Gm*bu-Fm*bw)/det*px; av=-(-Fm*bu+E*bw)/det*px
    au=np.where(m,np.clip(au,-3,3),0).astype(np.float32);av=np.where(m,np.clip(av,-3,3),0).astype(np.float32)
    def dog(s1,s2):
        z=lambda s:cv2.GaussianBlur(r_*mf,(0,0),max(.6,s/px))/(cv2.GaussianBlur(mf,(0,0),max(.6,s/px))+1e-3)
        return z(s1)-z(s2)
    h0=(.009*dog(.001,.007)+.010*dog(.004,.016))/px; h0=np.where(m,h0,0).astype(np.float32)
    lam_=(bm*2*np.pi*px/.035)**2; mu_=(.22*bm)**2; lm=np.where(m,lam_,1.).astype(np.float32)
    def Aop(h): hu,hv=Du(h),Dv(h); e=(au*hu+av*hv)*mf; return Dut(au*e+mu_*hu)+Dvt(av*e+mu_*hv)+lm*h
    rhs=Dut(au*mf*r_+mu_*Du(h0))+Dvt(av*mf*r_+mu_*Dv(h0))+lm*h0
    h=h0.copy(); rr=rhs-Aop(h); p=rr.copy(); rs=float((rr*rr).sum()); r0=rs
    for it in range(60):
        Ap=Aop(p); al=rs/float((p*Ap).sum()+1e-20); h+=al*p; rr-=al*Ap; rn=float((rr*rr).sum())
        if rn<1e-4*r0: break
        p=rr+rn/rs*p; rs=rn
    h=np.clip(h*px,-.012,.012)
    dist=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,3); wt=np.where(m,np.clip(cs,0,1)**2*np.clip(dist/12,0,1)*(.001/max(px,.0008)),0).astype(np.float32)
    np.savez(f,h=h.astype(np.float32),w=wt,D=D.astype(np.float32),K=K,R=R,t=t)
    cv2.imwrite(f'{OUT}/{n}.jpg',np.hstack([I,np.clip(pred*110,0,255).astype(np.uint8),np.clip(128+h*16000,0,255).astype(np.uint8)]))
    print(n,(W,H),'px mm',round(px*1000,2),'b',bg.round(2),it,round(time.time()-t0),'std mm',(h[m].std()*1000).round(2),flush=True)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); J=jobs(); print(len(J))
    if len(sys.argv)>3: J=[j for j in J if j[0] in sys.argv[3].split(',')]
    
    if len(sys.argv)>4: init(); [one(j) for j in J]
    else:
        with Pool(2,init) as p: p.map(one,J,1)
    print('DONE')
