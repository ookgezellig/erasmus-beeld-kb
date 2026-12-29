"""Waar stond de fotograaf van de 3D-print? Berekend uit de hoeken van de sokkel en de omtrek. Snijdt de print daarna uit de foto."""
from R import *
from scipy.optimize import least_squares
F='/tmp/pr/3677.png'; im=cv2.imread(F); H,W=im.shape[:2]; m=trimesh.load('/mnt/user-data/outputs/Erasmus - heel beeld.stl'); v=m.vertices; top=v[v[:,2].argmax()]
a,b,c,d=21.94,20.16,17.96,16.27; h0,zt=13.1,18.96
P=np.array([[-a,-b,h0],[a,-b,h0],[-a,-b,0],[a,-b,0],[-c,-d,zt],[c,-d,zt],[-c,-d,h0],[c,-d,h0],top,[-a,19.5,h0]],float)
U=np.array([[57,418],[922,425],[42,716],[935,718],[145,262],[817,262],[140,378],[825,378],[0,0],[122,135]],float)/1.3+[170,1179]; U[8]=[506,54]
def pr(x,P): return cv2.projectPoints(P,x[:3],x[3:6],np.array([[x[6]*1000,0,W/2+x[7]*100],[0,x[6]*1000,H/2+x[8]*100],[0,0,1.]]),None)[0][:,0]
def cam(az,el,D,f):
    A,E=np.radians([az,el]); p=np.array([np.sin(A)*np.cos(E),-np.cos(A)*np.cos(E),np.sin(E)]); z=-p; r=np.array([np.cos(A),np.sin(A),0]); u=np.cross(r,z); R=np.stack([r,-u,z]); return np.r_[cv2.Rodrigues(R)[0][:,0],-R@(np.array([0,0,60.])+p*D),f,0,0]
best=None
for az in(-10,0,10):
  for D in(150,250,400):
    r=least_squares(lambda x:np.r_[(pr(x,P)-U).ravel(),x[7:]*.15],cam(az,10,D,D/80),loss='soft_l1',f_scale=4,x_scale=np.r_[.01,.01,.01,1,1,1,.05,.3,.3])
    if best is None or r.cost<best.cost: best=r
x=best.x; print('kosten',best.cost,(pr(x,P)-U).round(1).tolist(),x.round(3))
sc=Sc([(m,SAND,0)]); k=np.ones((3,3),np.uint8)
def rays(x,s=1): R=cv2.Rodrigues(x[:3])[0]; C=-R.T@x[3:6]; yy,xx=np.mgrid[0:H,0:W]; dd=np.stack([(xx+.5-W/2-x[7]*100)/x[6]/1000,(yy+.5-H/2-x[8]*100)/x[6]/1000,np.ones((H,W))],-1)@R; return np.broadcast_to(C,dd.shape),dd
def cast(x): o,dd=rays(x); t=sc.cast(o,dd)['t_hit'].numpy(); return np.isfinite(t),o+dd*np.where(np.isfinite(t),t,0)[...,None]
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); wit=(hsv[...,1]<60)&(hsv[...,2]>140); zwart=hsv[...,2]<75
for it in range(6):
    s,Q=cast(x); s8=s.astype(np.uint8); mask=np.full((H,W),cv2.GC_PR_BGD,np.uint8); mask[wit|zwart]=cv2.GC_PR_FGD; r1,r2=((40,24),(25,16),(18,12),(14,9),(14,9),(12,8))[it]
    mask[cv2.dilate(s8,k,iterations=r1)==0]=cv2.GC_BGD; mask[(cv2.erode(s8,k,iterations=r2)>0)]=cv2.GC_PR_FGD; hout=(hsv[...,1]>85)&(hsv[...,2]>60)&(hsv[...,0]>5)&(hsv[...,0]<25); mask[hout&(cv2.erode(s8,k,iterations=60)==0)]=cv2.GC_BGD; mask[(hsv[...,1]<45)&(hsv[...,2]>150)&(mask!=0)]=cv2.GC_FGD; cv2.grabCut(im,mask,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK); M=((mask==1)|(mask==3))
    print(it,'IoU',round((M&s).sum()/(M|s).sum(),4)); dt=(cv2.distanceTransform((~M).astype(np.uint8),2,5)-cv2.distanceTransform(M.astype(np.uint8),2,5)).astype(np.float32)
    E=(s8-cv2.erode(s8,k))>0; E&=np.abs(dt)<(30,20,12,9,8,8)[it]; E[-3:]=0; q3=Q[E]
    def res(y): q=pr(y,q3).astype(np.float32); return np.r_[cv2.remap(dt,q[:,:1],q[:,1:],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0]*.1,(pr(y,P)-U).ravel()*.25,y[7:]*.15]
    if it<5: x=least_squares(res,x,loss='soft_l1',f_scale=1,x_scale=np.r_[.01,.01,.01,1,1,1,.05,.3,.3]).x
R=cv2.Rodrigues(x[:3])[0]; C=-R.T@x[3:6]; print('camera',C,'az',np.degrees(np.arctan2(C[0],-C[1])),'afstand cm',np.linalg.norm(C-[0,0,60])/10,'f',x[6]*1000,(pr(x,P)-U).round(1).tolist()); np.save('pose_print.npy',x)
n,l,st,_=cv2.connectedComponentsWithStats(M.astype(np.uint8)); M=l==1+st[1:,4].argmax(); M=cv2.morphologyEx(M.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); fl=1-M; n,l,st,_=cv2.connectedComponentsWithStats(fl); 
for i in range(1,n):
    if st[i,4]<400: M[l==i]=1
s8=cast(x)[0].astype(np.uint8); M[1290:]=np.where(np.arange(H)[1290:,None]<1379,M[1290:]|s8[1290:],s8[1290:]); np.save('masker_print.npy',M); e=cv2.morphologyEx(M,cv2.MORPH_GRADIENT,k); s8=cast(x)[0].astype(np.uint8); e2=cv2.morphologyEx(s8,cv2.MORPH_GRADIENT,k); o=im.copy(); o[e2>0]=(255,120,0); o[e>0]=(40,40,255); cv2.imwrite('/tmp/pr/o.jpg',np.hstack([o,np.where(M[...,None]>0,im,np.array([160,130,110],np.uint8))]))
