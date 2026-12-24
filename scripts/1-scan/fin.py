import numpy as np,open3d as o3d,manifold3d as mf
TH=np.radians(49.9); RZ=np.array([[np.cos(TH),np.sin(TH),0],[-np.sin(TH),np.cos(TH),0],[0,0,1]])
CX,CY=(.3448-.3803)/2,(.2643-.3808)/2; ZT=.2747; ZS=.1565; ZTOP=2.341
S=200/ZTOP  # vorm op 200 mm totale hoogte, zelfde assen als het ontwerp
W1,D1=(.3448+.3803)*S,(.2643+.3808)*S; W0,D0=(.4241+.4616)*S,(.459*2-.1165)*S
def tr(v): q=v@RZ.T; return (q-[CX,CY,0])*S
def toM(v,f): 
    m=mf.Manifold(mf.Mesh(v.astype(np.float32),f.astype(np.uint32))); return m
def big(m): return max(m.decompose(),key=lambda a:a.volume())
def arr(m): a=m.to_mesh(); return a.vert_properties[:,:3].astype(float),a.tri_verts.astype(int)
def stl(p,v,f):
    t=v[f].astype('<f4'); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-20
    d=np.zeros(len(f),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]); d['n']=n;d['v']=t; open(p,'wb').write(b'\0'*80+np.uint32(len(f)).tobytes()+d.tobytes())
def figure(ply,sm=0):
    m=o3d.io.read_triangle_mesh(ply); m.remove_duplicated_vertices(); m.remove_degenerate_triangles(); 
    if sm: m=m.filter_smooth_taubin(sm)
    v=tr(np.asarray(m.vertices)); f=np.asarray(m.triangles)
    M=toM(v,f); print(M.status(),M.num_tri(),M.volume())
    # alleen boven de voetplaat, binnen een ruime kolom
    box=mf.Manifold.cube([W1+30,D1+30,260],True).translate([0,0,130+ZT*S+.25]); M=M^box; M=big(M); print('figuur',M.num_tri(),M.volume(),M.genus(),M.bounding_box()); return M
def plinthpts(p,n):
    """echte punten boven de voetplaat + kunstmatige gesloten voetplaat"""
    q=p@RZ.T-[CX,CY,0]; N=n@RZ.T; w,d=(.3448+.3803)/2,(.2643+.3808)/2; ins=(np.abs(q[:,0])<w)&(np.abs(q[:,1])<d)
    top=(np.abs(q[:,2]-ZT)<.012)&(N[:,2]>.9)&ins; up=(q[:,2]>ZT+.004)&~top
    P=[q[up],np.c_[q[top][:,:2],np.full(top.sum(),ZT)]]; Q=[N[up],np.tile([0,0,1.],(top.sum(),1))]; g=.005
    X,Z=np.meshgrid(np.arange(-w,w,g),np.arange(0,ZT,g)); 
    for s in(1,-1): P.append(np.c_[X.ravel(),np.full(X.size,s*d),Z.ravel()]);Q.append(np.tile([0,s,0.],(X.size,1)))
    X,Z=np.meshgrid(np.arange(-d,d,g),np.arange(0,ZT,g))
    for s in(1,-1): P.append(np.c_[np.full(X.size,s*w),X.ravel(),Z.ravel()]);Q.append(np.tile([s,0,0.],(X.size,1)))
    X,Y=np.meshgrid(np.arange(-w,w,g),np.arange(-d,d,g)); P.append(np.c_[X.ravel(),Y.ravel(),np.zeros(X.size)]);Q.append(np.tile([0,0,-1.],(X.size,1)))
    # randen van de bovenkant (niet onder de voeten)
    return np.concatenate(P),np.concatenate(Q),up.sum()
def fig2(p,n,depth=9,sm=0,out=None):
    from poi import poi
    P,N,_=plinthpts(p,n); m,_=poi(P,N,depth); 
    if sm: m=m.filter_smooth_taubin(sm)
    m.remove_duplicated_vertices(); v=np.asarray(m.vertices)*S; M=toM(v,np.asarray(m.triangles)); print(M.status(),M.num_tri())
    M=M^mf.Manifold.cube([W1+40,D1+40,260],True).translate([0,0,130+ZT*S+.15]); M=big(M); print('figuur',M.num_tri(),M.volume(),M.genus(),M.bounding_box()); return M
