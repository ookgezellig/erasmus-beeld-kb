# beeldsignaal per punt: donker = diep, uit de oorspronkelijke foto's
import numpy as np,cv2,open3d as o3d
from rf import *
def signal(v,n,f,cams,use,s1=.12,s2=.9,pw=3,top=None):
    """v in 200 mm-stelsel; s1,s2 in mm op 200 mm"""
    sc=o3d.t.geometry.RaycastingScene(); sc.add_triangles(o3d.core.Tensor(m2w(v).astype(np.float32)),o3d.core.Tensor(f.astype(np.uint32))); X=m2w(v).astype(np.float32); N=(n@RZ).astype(np.float32); A=np.zeros(len(v),np.float32);B=np.zeros(len(v),np.float32)
    for i in use:
        K,R,t,I=cams[i]; g=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype(np.float32); H,W=g.shape; q=X@R.T+t; C=-R.T@t; z=q[:,2]; zz=np.where(z>.05,z,1); u=K[0,0]*q[:,0]/zz+K[0,2]; w=K[1,1]*q[:,1]/zz+K[1,2]; d=X-C; L=np.linalg.norm(d,axis=1); cs=-(d*N).sum(1)/L; k=np.where((z>.05)&(u>3)&(w>3)&(u<W-4)&(w<H-4)&(cs>.2))[0]
        if len(k)<50: continue
        r=sc.cast_rays(o3d.core.Tensor(np.concatenate([np.broadcast_to(C,(len(k),3)),d[k]],1).astype(np.float32)))['t_hit'].numpy(); k=k[r>1-.006/L[k]]
        if len(k)<50: continue
        px=np.median(z[k])/K[0,0]*S   # mm (200-stelsel) per beeldpunt
        l=np.log(g+12); G=lambda s:cv2.GaussianBlur(l,(0,0),max(.5,s/px)); D=G(s1)-G(s2); sd=np.sqrt(cv2.GaussianBlur(D*D,(0,0),4/px)); sat=cv2.GaussianBlur(((g>250)|(g<4)).astype(np.float32),(0,0),2); D=np.clip(D/(sd+.035),-2.5,2.5)*(1-sat)
        o=np.empty(len(k),np.float32); m=np.empty(len(k),np.float32); uu,ww=u[k].astype(np.float32),w[k].astype(np.float32)
        for a in range(0,len(k),30000): o[a:a+30000]=cv2.remap(D.astype(np.float32),uu[None,a:a+30000],ww[None,a:a+30000],1)[0]; m[a:a+30000]=cv2.remap(1-sat,uu[None,a:a+30000],ww[None,a:a+30000],1)[0]
        wt=((cs[k]**1.5)*min(1.5,.05/px)*m)**pw; A[k]+=wt*o; B[k]+=wt; print(i,len(k),'px',round(px,3),flush=True)
    return A/np.maximum(B,1e-9),B
