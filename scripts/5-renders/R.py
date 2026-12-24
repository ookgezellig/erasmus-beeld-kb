import sys; sys.path[:0]=['/home/claude/repo-bron/stadium-6-gezicht-af']
import numpy as np,open3d as o3d,trimesh,cv2,re,os
os.environ.setdefault('OMP_NUM_THREADS','1')
B='/home/claude/repo-bron/'; S=200/2.341; H0=.1565*S; ZT=.2747*S
W1,D1=.7251*S,.6451*S; W0,D0=.8857*S,(.918-.1165)*S
BG=np.array([30,27,24],float)            # rgb
SAND=np.array([214,190,158],float); BLUE=np.array([112,120,126],float)
def box(w,d,z0,z1): b=trimesh.creation.box((w,d,z1-z0)); b.apply_translation((0,0,(z0+z1)/2)); return b
def vnorm(v,f):
    # oppervlaktegewogen, zodat flinterdunne driehoekjes op de naad van het hoofd niet meetellen
    c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n=np.stack([np.bincount(f.ravel(),np.repeat(c[:,i],3),len(v)) for i in range(3)],1); return (n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-20)).astype(np.float32)
class Sc:
    def __init__(s,parts):
        s.V=[];s.s=o3d.t.geometry.RaycastingScene()
        for m,c,smooth in parts:
            v=np.asarray(m.vertices,np.float32);f=np.asarray(m.faces,np.uint32)
            s.s.add_triangles(o3d.core.Tensor(v),o3d.core.Tensor(f)); s.V.append((vnorm(v,f) if smooth else None,f,np.array(c,float)))
    def cast(s,o,d): return s.s.cast_rays(o3d.core.Tensor(np.concatenate([o,d],-1).astype(np.float32)))
def camera(az,el,c,span,W,H,dist=None):
    a,e=np.radians(az),np.radians(el); dist=dist or span*3.2
    p=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); f=-p; r=np.array([np.cos(a),np.sin(a),0]); u=np.cross(r,f)
    y,x=np.mgrid[0:H,0:W]; k=span/H; X=(x-W/2+.5)*k; Y=(H/2-y-.5)*k
    o=np.array(c)+p*dist; d=f*dist+X[...,None]*r+Y[...,None]*u; d/=np.linalg.norm(d,axis=-1,keepdims=True); return o,d,r,u,f
rng=np.random.default_rng(1)
def render(sc,az,el=6,c=(0,0,100),span=215,W=600,H=900,ao=8):
    o,d,r,u,f=camera(az,el,c,span,W,H); O=np.broadcast_to(o,d.shape)
    t=sc.cast(O,d); th=t['t_hit'].numpy(); hit=np.isfinite(th); im=np.empty((H,W,3)); im[:]=BG
    if not hit.any(): return im.astype(np.uint8)
    dd=d[hit]; P=o+dd*th[hit][:,None]; n=t['primitive_normals'].numpy()[hit].astype(float); gi=t['geometry_ids'].numpy()[hit]; pi=t['primitive_ids'].numpy()[hit]; uv=t['primitive_uvs'].numpy()[hit]
    col=np.empty((len(P),3))
    for g,(vn,F,cc) in enumerate(sc.V):
        k=gi==g; col[k]=cc
        if vn is not None and k.any():
            q=F[pi[k]]; b=uv[k]; n[k]=vn[q[:,0]]*(1-b.sum(1))[:,None]+vn[q[:,1]]*b[:,:1]+vn[q[:,2]]*b[:,1:]
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; n*=np.where((n*dd).sum(1)>0,-1,1)[:,None]
    L=-f*.55-r*.62+u*.62; L/=np.linalg.norm(L); L2=-f*.6+r*.75+u*.1; L2/=np.linalg.norm(L2)
    e=P+n*.12
    sh=np.isfinite(sc.cast(e,np.broadcast_to(L,e.shape))['t_hit'].numpy())
    A=np.zeros(len(P))
    for i in range(ao):
        q=rng.normal(size=P.shape); q/=np.linalg.norm(q,axis=1,keepdims=True); q=q+n; q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9
        A+=np.clip(sc.cast(e,q)['t_hit'].numpy()/22,0,1)
    A/=ao
    a=np.zeros((H,W)); a[hit]=A; w=hit.astype(float); a=cv2.GaussianBlur(a,(0,0),1.6)/np.maximum(cv2.GaussianBlur(w,(0,0),1.6),1e-6); A=a[hit]
    s=np.zeros((H,W)); s[hit]=~sh; s=cv2.GaussianBlur(s,(0,0),.9)/np.maximum(cv2.GaussianBlur(w,(0,0),.9),1e-6)
    I=.95*np.clip(n@L,0,1)*s[hit]+.16*np.clip(n@L2,0,1)+.36*A
    im[hit]=255*np.clip(col/255*np.clip(I,0,1.35)[:,None],0,1)**(1/1.15); return im.astype(np.uint8)
def rend(sc,*a,ss=1.6,W=600,H=900,**k): return cv2.resize(render(sc,*a,W=int(W*ss),H=int(H*ss),**k),(W,H),interpolation=cv2.INTER_AREA)
def pts(P,C,az,el=6,c=(0,0,100),span=215,W=600,H=900,r=1):
    a,e=np.radians(az),np.radians(el); p=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);f=-p;R=np.array([np.cos(a),np.sin(a),0]);u=np.cross(R,f); D=span*3.2
    q=P-np.array(c); z=q@f+D; k=H/span; x=(W/2+(q@R)*D/z*k).astype(int); y=(H/2-(q@u)*D/z*k).astype(int); im=np.empty((H,W,3)); im[:]=BG
    i=np.argsort(-z); x,y,C=x[i],y[i],C[i]
    for dx in range(r):
        for dy in range(r):
            g=(x+dx>=0)&(x+dx<W)&(y+dy>=0)&(y+dy<H); im[y[g]+dy,x[g]+dx]=C[g]
    return im.astype(np.uint8)
def plinths(): return [(box(W1,D1,H0-.1,ZT),SAND,0),(box(W0,D0,0,H0),BLUE,0)]
def load(f,dz=0): m=trimesh.load(B+f); m.apply_translation((0,0,dz)); return m
def sketch():
    t=open(B+'stadium-0-schets/sketch-1.txt').read().split('did Enlarged')[0].split('---'); parts={}
    for blk in t:
        cur=None;seen=set()
        for l in blk.strip().splitlines():
            w=l.split()
            if not w or w[0] in('did','doing'): continue
            if w[0]=='drop': parts.pop(w[1],0);continue
            if w[0]=='part': cur=w[1]; parts[cur]=[];continue
            if w[0]=='add': cur=w[1]; parts.setdefault(cur,[]);continue
            sm='smooth' in w; w=[x for x in w if x!='smooth']
            if 'round' in w: w=w[:w.index('round')]
            def cap(a,b,r): 
                a,b=np.array(a,float),np.array(b,float); return trimesh.creation.cylinder(r,segment=(a,b),sections=20) if np.linalg.norm(a-b)>1e-6 else None
            if w[0]=='box': a=np.array(w[1:7],float); m=trimesh.creation.box(a[3:]-a[:3]); m.apply_translation((a[3:]+a[:3])/2); parts[cur].append(m)
            elif w[0]=='ball': a=np.array(w[1:7],float); m=trimesh.creation.icosphere(3); m.apply_scale(a[3:]/2); m.apply_translation(a[:3]); parts[cur].append(m)
            elif w[0]=='rod': a=np.array(w[1:8],float); parts[cur].append(cap(a[:3],a[3:6],a[6]/2))
            elif w[0]=='tube':
                q=np.array([x.split(',') for x in w[2:]],float); d=float(w[1])
                if sm and len(q)>2:
                    from scipy.interpolate import PchipInterpolator as Pc; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; q=Pc(s,q)(np.linspace(0,s[-1],24))
                for a,b in zip(q,q[1:]): parts[cur].append(cap(a,b,d/2))
                for a in q: m=trimesh.creation.icosphere(2,d/2); m.apply_translation(a); parts[cur].append(m)
            elif w[0]=='lathe':
                o=np.array(w[2:5],float); q=np.array([x.split(',') for x in w[5:]],float); m=trimesh.creation.revolve(q,sections=64); m.apply_translation(o); parts[cur].append(m)
            elif w[0]=='plate':
                from shapely.geometry import Polygon; a0,a1=float(w[2]),float(w[3]); q=np.array([x.split(',') for x in w[4:]],float); m=trimesh.creation.extrude_polygon(Polygon(q).buffer(0),a1-a0)
                if w[1]=='z': m.apply_translation((0,0,a0))
                else: v=m.vertices.copy(); m.vertices=np.c_[v[:,0],a0+v[:,2],v[:,1]]; m.invert()
                parts[cur].append(m)
    pl=parts.pop('plinth',[]); al=[m for k in parts.values() for m in k if m is not None]
    M=trimesh.util.concatenate(al); M.merge_vertices(); return [(M,SAND,1)]+[(pl[0],BLUE,0),(pl[1],SAND,0)]
