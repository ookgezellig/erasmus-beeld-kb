import open3d as o3d,numpy as np,cv2
def scene(m):
    s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(m)); return s
def shade(s,o,d,L,amb=.12):
    r=s.cast_rays(o3d.core.Tensor(np.concatenate([o,d],-1).astype(np.float32))); t=r['t_hit'].numpy(); n=r['primitive_normals'].numpy(); n*=-np.sign((n*d).sum(-1,keepdims=True))
    im=np.clip((n@L),0,1)*.8+np.clip(-(n*d).sum(-1),0,1)*.2+amb; im[~np.isfinite(t)]=.1; return (np.clip(im,0,1)*255).astype(np.uint8)
def ortho(s,az,el=0,c=(.05,-.05,1.15),span=2.4,W=560,H=1000,la=-40,le=35):
    # az 0 = kijkend langs +x ... richting van camera naar beeld
    a,e=np.radians(az),np.radians(el); f=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),-np.sin(e)]); r=np.array([np.sin(a),-np.cos(a),0]); u=np.cross(r,f)
    y,x=np.mgrid[0:H,0:W]; k=span/H; o=np.array(c)+((x-W/2)*k)[...,None]*r+((H/2-y)*k)[...,None]*u-f*max(3,span*2)
    L=-f*np.cos(np.radians(la))*np.cos(np.radians(le))+r*np.sin(np.radians(la))*np.cos(np.radians(le))+u*np.sin(np.radians(le))
    return shade(s,o,np.broadcast_to(f,o.shape),L)
def cam(s,c,sc=1.,L=None,crop=None):
    n,W,H,K,R,t=c; x0,y0,x1,y1=crop or (0,0,W,H); w,h=int((x1-x0)*sc),int((y1-y0)*sc); y,x=np.mgrid[0:h,0:w]; x=x/sc+x0;y=y/sc+y0
    d=np.stack([(x-K[0,2])/K[0,0],(y-K[1,2])/K[1,1],np.ones_like(x)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); d=d@R; o=np.broadcast_to(-R.T@t,d.shape)
    l=R.T@np.array(L or [-.45,-.6,-.66]); return shade(s,o,d,l/np.linalg.norm(l))
