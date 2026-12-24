import pickle,numpy as np,cv2,pycolmap as pc
fs=pickle.load(open('h2/cams.pkl','rb')); f2={c[0]:c for c in pickle.load(open('fine2.pkl','rb'))}; ba=pickle.load(open('ba.pkl','rb'))
rec=pc.Reconstruction('best2'); prm={i.name:rec.cameras[i.camera_id].params for i in rec.images.values()}
for q in('18','19','21'): R,t,F,k,W,H=pickle.load(open(f'pose{q}.pkl','rb')); prm[f'p/{q}.jpg']=np.array([F,W/2,H/2,k])
B0=np.array([-.24,-.42,1.70]);B1=np.array([.44,.28,2.43]); g=np.stack(np.meshgrid(*[np.linspace(a,b,7) for a,b in zip(B0,B1)]),-1).reshape(-1,3); g=g[np.hypot(g[:,0]-.1,g[:,1]+.08)<.4]; new=[]
for n,W,H,K,R,t,I,res in fs:
    F,cx,cy,k=prm[n]; s=K[0,0]/F; src=cv2.imread('all/'+n,0); h,w=src.shape; c0=np.array([w*s/2,h*s/2]); _,_,_,K2,R2,t2,_,_=f2[n]; u=g@R2.T+t2; vis=u[:,2]>.15
    lo=np.array([0,0]);hi=np.array([w*s-1,h*s-1])
    if vis.all(): q=u[:,:2]/u[:,2:]*K2[0,0]+c0; lo=np.clip(np.floor(q.min(0)),0,hi);hi=np.clip(np.ceil(q.max(0)),lo+5,hi)
    lo=lo.astype(int);hi=hi.astype(int); W3,H3=hi-lo; pp=c0-lo; f=K2[0,0]; y,x=np.mgrid[0:H3,0:W3].astype(float); p=np.stack([(x-pp[0])/f,(y-pp[1])/f],-1)
    if n in ba: w_=ba[n]; r2=(p**2).sum(-1); p=p*(1+.1*w_[7]*r2+.1*w_[8]*r2**2)[...,None]*(K2[0,0]/K[0,0])
    # p nu in oude onvervormde stralen (f=K[0,0]); dan radiaal k van colmap
    r2=(p**2).sum(-1); d=1+k*r2; mx=(p[...,0]*d*F+cx).astype(np.float32);my=(p[...,1]*d*F+cy).astype(np.float32)
    if s<.8: src=cv2.GaussianBlur(src,(0,0),.3/s)
    elif n[0]=='v': src=cv2.GaussianBlur(src,(0,0),.8)
    im=cv2.remap(src,mx,my,cv2.INTER_LINEAR); new.append((n,int(W3),int(H3),np.array([[f,0,pp[0]],[0,f,pp[1]],[0,0,1.]]),R2,t2,im,res))
    if n in('p/18.jpg','p/15.jpg'): # controle
        a=f2[n]; o=(a[3][:2,2]-new[-1][3][:2,2]).round().astype(int); print(n,o,(W3,H3)); X=im[max(0,-o[1]):,max(0,-o[0]):][:300,:300].astype(float);Y=a[6][max(0,o[1]):,max(0,o[0]):][:300,:300].astype(float); print(np.abs(X-Y).mean())
pickle.dump(new,open('fine3.pkl','wb'))
