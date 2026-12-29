from R import *
from scipy.optimize import least_squares
im=cv2.imread('bronmateriaal/fotos-commons/nieuwjaarsborrel-2014-sj-de-waard-cc-by-sa-3.0.jpg'); H,W=im.shape[:2]; m=load('stadium-10-verfijnd/beeld_200mm_verfijnd.stl'); v=m.vertices; top=v[v[:,2].argmax()]; print('knop',top)
a,b=W0/2,D0/2; c,d=W1/2,D1/2
P=np.array([[-a,-b,H0],[a,-b,H0],[-a,-b,0],[a,-b,0],[-c,-d,ZT],[c,-d,ZT],[-c,-d,H0],[c,-d,H0],top],float)
U=np.array([[193.5,857],[497,869.5],[193.5,914],[498,924],[227,813],[470.5,817],[225,850.5],[470.5,859],[340,92]])
def pr(x,P): return cv2.projectPoints(P,x[:3],x[3:6],np.array([[x[6],0,W/2],[0,x[6],H/2],[0,0,1.]]),None)[0][:,0]
def cam(az,el,D,f): 
    A,E=np.radians([az,el]); p=np.array([np.sin(A)*np.cos(E),-np.cos(A)*np.cos(E),np.sin(E)]); z=-p; r=np.array([np.cos(A),np.sin(A),0]); u=np.cross(r,z); R=np.stack([r,-u,z]); C=np.array([0,0,95.])+p*D; return np.r_[cv2.Rodrigues(R)[0][:,0],-R@C,f]
best=None
for az in(-20,0,20):
    r=least_squares(lambda x:np.r_[(pr(x,P)-U).ravel(),(x[6]-1849)*.03],cam(az,0,400,1849),loss='soft_l1',f_scale=3,x_scale=np.r_[.01,.01,.01,1,1,1,10]); 
    if best is None or r.cost<best.cost: best=r
x=best.x; print(best.cost,(pr(x,P)-U).round(1).tolist(),x)
# verfijnen op omtrek
g=im.max(2).astype(float); mask=np.full((H,W),cv2.GC_PR_BGD,np.uint8); sc=Sc([(m,SAND,1)]+plinths())
def rays(x,W=W,H=H,s=1,cx=None,cy=None):
    R=cv2.Rodrigues(x[:3])[0]; C=-R.T@x[3:6]; yy,xx=np.mgrid[0:H,0:W]; d=np.stack([(xx+.5-W/2)/x[6],(yy+.5-H/2)/x[6],np.ones((H,W))],-1)@R; return np.broadcast_to(C,d.shape),d
def sil(x): o,d=rays(x); t=sc.cast(o,d); return (t['geometry_ids'].numpy()==0)
s=sil(x); k=np.ones((3,3),np.uint8); mask[cv2.dilate(s.astype(np.uint8),k,iterations=14)==0]=cv2.GC_BGD; mask[cv2.erode(s.astype(np.uint8),k,iterations=9)>0]=cv2.GC_FGD; mask[(mask==cv2.GC_PR_BGD)&(g>95)]=cv2.GC_PR_FGD; mask[812:]=cv2.GC_BGD
bg=np.zeros((1,65));fg=bg.copy(); cv2.grabCut(im,mask,None,bg,fg,4,cv2.GC_INIT_WITH_MASK); F=((mask==1)|(mask==3)); F[800:]=0
print('IoU',(F[:800]&s[:800]).sum()/(F[:800]|s[:800]).sum())
dt=cv2.distanceTransform((~F).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform(F.astype(np.uint8),cv2.DIST_L2,5)
for it in range(4):
    s=sil(x).astype(np.uint8); o,d=rays(x); t=sc.cast(o,d); E=(s-cv2.erode(s,k))>0; E[785:]=0; E&=np.abs(dt)<[25,15,10,8][it]; z=t['t_hit'].numpy(); Q=(o+d*z[...,None])[E]
    def res(x): q=pr(x,Q).astype(np.float32); return np.r_[cv2.remap(dt.astype(np.float32),q[:,:1],q[:,1:],cv2.INTER_LINEAR)[:,0]*.12,(pr(x,P)-U).ravel()*.6,(x[6]-1849)*.03]
    x=least_squares(res,x,loss='soft_l1',f_scale=1,x_scale=np.r_[.01,.01,.01,1,1,1,10]).x; s=sil(x); print(it,'IoU',round((F[:785]&s[:785]).sum()/(F[:785]|s[:785]).sum(),4),x.round(3).tolist())
print((pr(x,P)-U).round(1).tolist()); R=cv2.Rodrigues(x[:3])[0]; C=-R.T@x[3:6]; print('C',C,'az',np.degrees(np.arctan2(C[0],-C[1])),'afstand m',np.hypot(*C[:2])*.0117,'hoogte m',C[2]*.0117); np.save('pose_dw.npy',x)
e=cv2.morphologyEx(s.astype(np.uint8),cv2.MORPH_GRADIENT,k); o_=cv2.convertScaleAbs(im,alpha=1.5); o_[e>0]=(60,60,255); cv2.imwrite('/tmp/pose.png',cv2.resize(o_,None,fx=1.5,fy=1.5))
