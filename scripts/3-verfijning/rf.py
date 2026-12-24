import numpy as np,cv2,pickle,open3d as o3d,os
from fin import RZ,CX,CY,S
UP='45bc8de8 6e2793f3 5cbe1bea 44e72664 b7e828f0 b1601c4c 81a0bcca 25d8dd6c 95703dce 418dfd2f c84ef7c9 a277bdad 44eadb5d 4f78d1c7 6ed9662b 4fdb2cae be3b03a7 66d9cf9f 8551f6d5 bb79deb0 3f5d4874 a2534d7f'.split()
def orig(i): return cv2.imread(f'fotos/{UP[i]}-image.jpg')
def build():
    import pycolmap as pc
    rec=pc.Reconstruction('best2'); prm={i.name:rec.cameras[i.camera_id].params for i in rec.images.values()}
    f3={c[0]:c for c in pickle.load(open('fine3.pkl','rb'))}; C={c[0]:c for c in np.load('cams.npy',allow_pickle=True)[0]}; out={}
    ba=pickle.load(open('ba.pkl','rb'))
    for i in range(22):
        n=f'p/{i:02d}.jpg'; src=orig(i); a=cv2.imread('all/'+n,0); assert a.shape==src.shape[:2],(n,a.shape,src.shape); h,w=a.shape
        if os.path.exists(f'pose{i:02d}.pkl') and n not in C: R,t,F,k,_,_=pickle.load(open(f'pose{i:02d}.pkl','rb')); R=cv2.Rodrigues(np.asarray(R,float))[0] if np.size(R)==3 else R; F,cx,cy,k=F,w/2,h/2,k
        else: _,_,_,_,R,t=C[n]; F,cx,cy,k=prm[n]
        t=np.ravel(t); K2=np.array([[F,0,w/2],[0,F,h/2],[0,0,1.]]); m1,m2=cv2.initUndistortRectifyMap(np.array([[F,0,cx],[0,F,cy],[0,0,1.]]),np.array([k,0,0,0.]),None,K2,(w,h),cv2.CV_32FC1)
        out[i]=(K2,R,t,cv2.remap(src,m1,m2,cv2.INTER_LINEAR)); f=f3.get(n); print(i,round(F),'C',(-R.T@t).round(2),'fine C',None if f is None else (-f[4].T@np.ravel(f[5])).round(3))
    pickle.dump(out,open('rf.pkl','wb'))
def loadc(): return pickle.load(open('rf.pkl','rb'))
def m2w(v): return (np.asarray(v,float)/S+[CX,CY,0])@RZ
def w2m(X): return (np.asarray(X)@RZ.T-[CX,CY,0])*S
class Mesh:
    def __init__(s,p,f=None):
        if isinstance(p,str): z=np.load(p); v,f=z['v'],z['f']
        else: v=p
        s.v=np.asarray(v,np.float32); s.f=np.asarray(f,np.uint32); s.s=o3d.t.geometry.RaycastingScene(); s.s.add_triangles(o3d.core.Tensor(m2w(s.v).astype(np.float32)),o3d.core.Tensor(s.f))
        t=s.v[s.f]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); s.n=np.stack([np.bincount(s.f.ravel(),np.repeat(n[:,i],3),len(s.v)) for i in range(3)],1); s.n/=np.linalg.norm(s.n,axis=1,keepdims=True)+1e-20; s.nw=(s.n@RZ).astype(np.float32)
    def view(s,cam,box,sz,L=(-.5,-.6,-.6)):
        K,R,t,_=cam; x0,y0,x1,y1=box; W=sz;H=int(sz*(y1-y0)/(x1-x0)); y,x=np.mgrid[0:H,0:W]; k=(x1-x0)/W; X=x0+(x+.5)*k;Y=y0+(y+.5)*k; d=np.stack([(X-K[0,2])/K[0,0],(Y-K[1,2])/K[1,1],np.ones_like(X)],-1)@R; C=-R.T@t
        q=s.s.cast_rays(o3d.core.Tensor(np.concatenate([np.broadcast_to(C,d.shape),d],-1).astype(np.float32))); th=q['t_hit'].numpy(); h=np.isfinite(th); T=s.f[np.where(h,q['primitive_ids'].numpy(),0)]; uv=q['primitive_uvs'].numpy(); n=s.nw[T[...,0]]*(1-uv.sum(-1))[...,None]+s.nw[T[...,1]]*uv[...,:1]+s.nw[T[...,2]]*uv[...,1:]; n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; n0=q['primitive_normals'].numpy(); n=np.where(np.abs((n*n0).sum(-1))[...,None]<.86,n0,n)
        l=R.T@np.array(L,float); l/=np.linalg.norm(l); P=C+d*np.where(h,th,0)[...,None]+n*.0015
        sh=np.isfinite(s.s.cast_rays(o3d.core.Tensor(np.concatenate([P,np.broadcast_to(l,P.shape)],-1).astype(np.float32)))['t_hit'].numpy()); dn=d/np.linalg.norm(d,axis=-1,keepdims=True)
        im=.75*np.clip(n@l,0,1)*~sh+.25*np.clip(-(n*dn).sum(-1),0,1)+.1; im[~h]=.08; return (np.clip(im,0,1)*255).astype(np.uint8)
def crop(cam,box,sz):
    x0,y0,x1,y1=[int(a) for a in box]; g=cv2.cvtColor(cam[3],cv2.COLOR_BGR2GRAY)[y0:y1,x0:x1]; g=cv2.resize(g,(sz,int(sz*(y1-y0)/(x1-x0))),interpolation=cv2.INTER_AREA); lo,hi=np.percentile(g,[1,99]); return np.clip((g.astype(float)-lo)/(hi-lo)*255,0,255).astype(np.uint8)
VW={'mantel_voor':(13,(150,0,1500,1500)),'borst':(12,(0,300,1659,2212)),'rechts':(0,(400,700,1400,2212)),'rug':(9,(450,300,1400,1300)),'achter':(8,(250,0,1250,1700)),'kraag_achter':(19,(150,750,1500,2212)),'zij':(14,(450,250,1200,1900)),'hand_boek':(11,(600,250,1200,1050)),'hand_boek2':(10,(600,150,1100,1150)),'zuil':(11,(620,950,1150,2100)),'hand':(12,(650,500,1400,1400)),'hoofd_r':(18,(700,300,1500,1400)),'hoofd_l':(17,(550,450,1450,1700)),'hoofd_b':(21,(300,300,1500,1700)),'gezicht':(15,(550,300,1300,1200)),'zoom':(13,(150,1000,1200,1700)),'links':(5,(450,0,1150,1500))}
def cmpv(names,ms,out,sz=700,cams=None):
    cams=cams or loadc(); rows=[]
    for n in names:
        i,b=VW[n]; r=[crop(cams[i],b,sz)]+[m.view(cams[i],b,sz) for m in ms]; h=min(a.shape[0] for a in r); rows.append(np.hstack([a[:h] for a in r]))
    w=max(r.shape[1] for r in rows); cv2.imwrite(out,np.vstack([np.pad(r,((0,6),(0,w-r.shape[1]))) for r in rows]))
VW.update(kraag_r=(18,(780,900,1450,1500)),manchet_l=(11,(780,180,1130,700)),zoom2=(0,(500,1500,1300,2212)),revers_l=(17,(560,950,1300,1659)),rand=(14,(450,1200,900,1900)))
if __name__=='__main__': build()
