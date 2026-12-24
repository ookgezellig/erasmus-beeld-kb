import pycolmap as pc,numpy as np,os,cv2,shutil
from scipy.spatial import cKDTree
r=pc.Reconstruction('best2'); G=np.load('geo2.npz'); n,c,f,D=G['n'],G['c'],G['f'],float(G['D'])
P=np.array([p.xyz for p in r.points3D.values()]); ids=list(r.points3D.keys()); L=np.array([p.track.length() for p in r.points3D.values()]);E=np.array([p.error for p in r.points3D.values()])
ax=(f-c)-((f-c)@n)*n+c
# frame: origin floor under the axis, z up, unit = D
x=np.cross([1,0,0],n);x/=np.linalg.norm(x);y=np.cross(n,x);Rw=np.stack([x,y,n])
Q=(P-ax)@Rw.T/D
g=(L>=3)&(E<1.8)&(np.hypot(Q[:,0],Q[:,1])<.75)&(Q[:,2]>.06)&(Q[:,2]<3)
tr=cKDTree(Q[g]); dd,_=tr.query(Q[g],k=8); S=Q[g][dd[:,7]<.06]
print(len(S),S.min(0),S.max(0)); ctr=(np.percentile(S,1,0)+np.percentile(S,99,0))/2; print(ctr,np.percentile(S,[.1,99.9],0))
os.makedirs('u',exist_ok=True); cams=[]
N=0
for im in sorted(r.images.values(),key=lambda i:i.name):
    if not im.has_pose: continue
    cam=r.cameras[im.camera_id]; F,cx,cy,k=cam.params; src=cv2.imread('all/'+im.name,0); h,w=src.shape
    s=(1168 if im.name[0]=='v' else 1106)/max(h,w); W,H=round(w*s),round(h*s)
    K=np.array([[F*s,0,W/2],[0,F*s,H/2],[0,0,1]])
    K0=np.array([[F,0,cx],[0,F,cy],[0,0,1]]); m1,m2=cv2.initUndistortRectifyMap(K0,np.array([k,0,0,0.]),None,K,(W,H),cv2.CV_32FC1)
    a=cv2.GaussianBlur(src,(0,0),.5/s*.6); a=cv2.remap(a,m1,m2,cv2.INTER_LINEAR); cv2.imwrite(f'u/{N:03d}.png',a)
    T=im.cam_from_world(); R=T.rotation.matrix(); t=T.translation
    # world Q: P = D*Rw^T Q + ax  -> Xc = R(D Rw^T Q+ax)+t ; divide by D
    cams.append((im.name,W,H,K,R@Rw.T,(R@ax+t)/D)); N+=1
seen=[set(p.point3D_id for p in im.points2D if p.has_point3D()) for im in sorted(r.images.values(),key=lambda i:i.name) if im.has_pose]
idx={i:k for k,i in enumerate(ids)}; tree=cKDTree(S)
good=np.zeros(len(ids),bool); good[np.where(g)[0]]=dd[:,7]<.06
C=np.array([-q[4].T@q[5] for q in cams]); nb=[]
for a in range(N):
    sc=[]
    for b in range(N):
        if a==b: sc.append(0);continue
        co=[idx[i] for i in seen[a]&seen[b]]; co=[i for i in co if good[i]]
        if len(co)<15: sc.append(0);continue
        X=Q[co]; u=X-C[a];v=X-C[b]; an=np.degrees(np.arccos(np.clip((u*v).sum(1)/np.linalg.norm(u,axis=1)/np.linalg.norm(v,axis=1),-1,1)))
        w=np.where(an<10,np.exp(-(an-10)**2/(2*4**2)),np.exp(-(an-10)**2/(2*10**2))); sc.append(w.sum())
    o=np.argsort(sc)[::-1]; pick=[]
    for b in o:
        if sc[b]<=5 or len(pick)==8: break
        if all(np.linalg.norm(C[b]-C[p])>.05 for p in pick): pick.append(int(b))
    nb.append(pick)
print([len(x) for x in nb])
np.save('cams.npy',np.array([cams,nb],dtype=object),allow_pickle=True); np.save('S.npy',S)
