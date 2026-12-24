import numpy as np,cv2,open3d as o3d
def scene(v,f): s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(np.asarray(v,np.float32)),o3d.core.Tensor(np.asarray(f,np.uint32))); return s
def basis(az): a=np.radians(az); r=np.array([np.cos(a),np.sin(a),0]); d=np.array([-np.sin(a),np.cos(a),0]); return r,d   # az0: van voren, r = rechts in beeld, d = kijkrichting
def ortho(s,az,u0,u1,z0,z1,px,n=None,f=None,L=(-.5,-.7,.6)):
    r,d=basis(az); u=np.arange(u0,u1,px);z=np.arange(z1,z0,-px); U,Z=np.meshgrid(u,z); O=U[...,None]*r+Z[...,None]*[0,0,1.]-120*d; q=s.cast_rays(o3d.core.Tensor(np.concatenate([O,np.broadcast_to(d,O.shape)],-1).astype(np.float32))); N=q['primitive_normals'].numpy(); h=np.isfinite(q['t_hit'].numpy())
    l=L[0]*r+L[1]*-d*-1+np.array([0,0,L[2]]); l/=np.linalg.norm(l); N=N*np.sign(-(N@d))[...,None]; im=.8*np.clip(N@l,0,1)+.2*np.clip(-(N@d),0,1)+.05; im[~h]=0; return (np.clip(im,0,1)*255).astype(np.uint8)
def grid(a,u0,z1,px,st=10):
    a=cv2.cvtColor(a,cv2.COLOR_GRAY2BGR); H,W=a.shape[:2]
    for u in np.arange(np.ceil(u0/st)*st,u0+W*px,st): x=int((u-u0)/px); cv2.line(a,(x,0),(x,H),(0,170,255),1); cv2.putText(a,f'{u:g}',(x+2,10),0,.36,(0,255,0),1)
    for z in np.arange(np.floor(z1/st)*st,z1-H*px,-st): y=int((z1-z)/px); cv2.line(a,(0,y),(W,y),(0,170,255),1); cv2.putText(a,f'{z:g}',(1,y+11),0,.36,(0,255,0),1)
    return a
def inside(v,s,az,poly,n=None,tol=.6,back=False):
    """punten binnen veelhoek (u,z) en zichtbaar vanuit az"""
    r,d=basis(az); u=v@r; z=v[:,2]; P=np.array(poly,float); lo,hi=P.min(0),P.max(0); k=np.where((u>=lo[0])&(u<=hi[0])&(z>=lo[1])&(z<=hi[1]))[0]; q=20
    m=np.zeros((int((hi[1]-lo[1])*q)+3,int((hi[0]-lo[0])*q)+3),np.uint8); cv2.fillPoly(m,[((P-lo)*q).round().astype(np.int32)],1); k=k[m[((z[k]-lo[1])*q).astype(int),((u[k]-lo[0])*q).astype(int)]>0]
    O=v[k]-d*150; t=s.cast_rays(o3d.core.Tensor(np.concatenate([O,np.broadcast_to(d,O.shape)],-1).astype(np.float32)))['t_hit'].numpy(); o=np.zeros(len(v),bool); o[k[t>150-tol]]=True; return o
if __name__=='__main__':
    z=np.load('fin5.npz'); s=scene(z['v'],z['f'])
    for j,A in enumerate(((0,45,90),(135,180,225),(270,315))): cv2.imwrite(f'/tmp/o{j}.jpg',np.hstack([grid(ortho(s,a,-42,42,22,202,.11),-42,202,.11) for a in A]))
