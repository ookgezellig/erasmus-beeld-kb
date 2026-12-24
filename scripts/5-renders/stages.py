from R import *; from fin import tr
def low(): return (box(W0,D0,0,H0),BLUE,0)
def ab(f,k,dz): m=trimesh.load(f); m.apply_scale(k); m.apply_translation((0,0,dz)); return m
def P(f,col=None):
    a=o3d.io.read_point_cloud(B+f); p=tr(np.asarray(a.points))
    if col: return p,np.full((len(p),3),232.)
    n=tr(np.asarray(a.normals)); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; return p,(n+1)*127
def get(i):
    if i==0: return Sc(sketch())
    if i==1: return Sc([(ab('oud/eerste.stl',1,12),SAND,0),low()])
    if i==2: return Sc([(ab('oud/commons.stl',200/2300,13),SAND,0),low()])
    if i==3: return P('stadium-2-losse-meetpunten/punten.ply',1)
    if i==4: return P('stadium-3-ruwe-scan/puntenwolk.ply')
    if i==5: return Sc([(load('stadium-3-ruwe-scan/ruw_beeld.stl'),SAND,1)]+plinths())
    if i==6: return Sc([(load('stadium-4-opgeschoond/beeld_200mm.stl'),SAND,1)]+plinths())
    if i==7: return Sc([(load('stadium-6-gezicht-af/beeld_200mm_hoge_resolutie.stl'),SAND,1)]+plinths())
GET0=get
def get(i): return Sc([(load('stadium-10-verfijnd/beeld_200mm_verfijnd.stl'),SAND,1)]+plinths()) if i==8 else GET0(i)
def shot(s,az,**k):
    k={**dict(c=(0,0,101),span=230,W=600,H=900),**k}
    return pts(*s,az,r=2,**{q:v for q,v in k.items() if q not in("ao","ss")}) if isinstance(s,tuple) else rend(s,az,**k)
