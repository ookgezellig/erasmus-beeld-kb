# boek, wijsvinger en sluiting: vlakken gepast op de scan, maten afgelezen op p/10, p/11 en p/03
import numpy as np,manifold3d as mf,pickle
from zuil import OX
B=pickle.load(open('/home/claude/ph/boek.pkl','rb')); rng=np.random.default_rng(3)
def fr(nm): a,b=B[nm]; r=np.cross([0,0,1.],a); r/=np.linalg.norm(r); u=np.cross(a,r); return a,b,r,u
def P(nm,s,z,h=0): a,b,r,u=fr(nm); o=a*b; return o+s*r+(z-o[2])/u[2]*u+h*a
def blok(nm,s0,s1,z0,z1,h0,h1):
    a,b,r,u=fr(nm); return mf.Manifold.hull_points(np.array([P(nm,s,z,h) for s in(s0,s1) for z in(z0,z1) for h in(h0,h1)]))
def cap(p,q,r0,r1,n=28): return mf.Manifold.batch_hull([mf.Manifold.sphere(r0,n).translate(p),mf.Manifold.sphere(r1,n).translate(q)])
def keten(pts,rs): return mf.Manifold.batch_boolean([cap(pts[i],pts[i+1],rs[i],rs[i+1]) for i in range(len(pts)-1)],mf.OpType.Add)
def quad(z,o=0.):
    """hoekpunten van het boek op hoogte z, o mm naar buiten"""
    def x2(n1,n2): a1,b1=B[n1];a2,b2=B[n2]; return np.linalg.solve(np.array([a1[:2],a2[:2]]),[b1+o-a1[2]*z,b2+o-a2[2]*z])
    F0=x2('voorkant','snede');B0=x2('snede','achterkant'); rf=fr('voorkant')[2][:2];rb=fr('achterkant')[2][:2]; return np.array([F0,F0-rf*13.2,B0+rb*22.5,B0])
def prisma(L): return mf.Manifold.hull_points(np.concatenate([np.c_[quad(z,o),np.full(4,z)] for z,o in L]))
def boek():
    M=prisma([(87.7,0),(106.6,0),(106.9,-.25)])
    # boekblok iets verdiept tussen de platten, met bladzijden
    s0,s1,c0,c1=13.55,19.25,14.6,18.65
    M-=blok('snede',c0,c1,89.35,109,-.32,3)
    L=[]; s=c0+.2
    while s<c1-.1: 
        w=rng.uniform(.05,.09); d=rng.uniform(.12,.24); a,b,r,u=fr('snede'); L.append(mf.Manifold.hull_points(np.array([P('snede',s+q,z,h) for z in(89.35,108) for q,h in((-w,-.3),(w,-.3),(0,-.32-d))]))); s+=rng.uniform(.2,.36)
    M-=mf.Manifold.batch_boolean(L,mf.OpType.Add)
    # gleuf langs de rand van het voorplat en de afgeschuinde bovenrand
    g=lambda nm,p,q,w,d:mf.Manifold.hull_points(np.array([P(nm,*(np.array(e)+k)) if 0 else P(nm,e[0]+k[0],e[1]+k[1],h) for e in(p,q) for k,h in((w,.05),((-w[0],-w[1]),.05),((0,0),-d))]))
    M-=g('voorkant',(24.95,89.2),(24.95,106.2),(.13,0),.2); M-=g('voorkant',(11,106.25),(26.2,106.25),(0,.13),.2); M-=g('voorkant',(11,90.2),(26.2,90.2),(0,.13),.2)
    M-=g('achterkant',(-21.6,90.8),(-21.6,107),(.13,0),.2)
    lip=mf.Manifold.batch_boolean([prisma([(87.35+.9*(1-np.cos(t0)),-.35+.8*np.sin(t0)),(87.35+.9*(1-np.cos(t1)),-.35+.8*np.sin(t1))]) for t0,t1 in zip(np.linspace(0,np.pi,11)[:-1],np.linspace(0,np.pi,11)[1:])],mf.OpType.Add)
    M+=lip
    a,b,r,u=fr('voorkant'); 
    for s,z in((22.0,102.0),(23.95,102.0),(23.0,100.95)): M+=mf.Manifold.sphere(.72,28).translate(P('voorkant',s,z,-.2))
    return M
def vinger():
    # wijsvinger over de snede (p/11): twee kootjes, top met nagel
    p=[P('snede',16.45,105.3,.45),P('snede',16.6,103.5,.72),P('snede',16.65,101.8,.32)]; M=keten(p,[1.2,1.06,.86])
    n0=blok('snede',16.1,17.25,101.05,102.35,.7,1.17); rand=blok('snede',15.98,17.37,102.3,102.5,.9,2); M=M-blok('snede',15.98,17.37,100.6,102.5,1.0,2.6); return M+n0
def snij():
    a=blok('snede',13.9,19.15,96,103.7,-.0,4)+blok('voorkant',20.6,25.95,98,103.15,0.,4); return a+blok('snede',13.9,15.15,103.6,106.4,-.1,4)+blok('snede',17.95,19.0,103.6,106.4,-.1,4)
def duik(v,m,diep=.6):
    """scanpunten op en vlak bij de boekvlakken naar binnen, zodat alleen het strakke boek zichtbaar is"""
    D=np.stack([v@B[k][0]-B[k][1] for k in('voorkant','snede','achterkant')],1); j=D.argmax(1); d=D[np.arange(len(v)),j]; rb=fr('achterkant')[2]; k=(v[:,2]>87.6)&(v[:,2]<106.3)&(d>-diep)&(d<np.where(m>.3,1.2,.4))&(v[:,0]>15.3)&((v@rb)<-1.5 if 0 else (v[:,1]<11.5))
    A=np.stack([B[q][0] for q in('voorkant','snede','achterkant')]); w=v.copy(); w[k]-=A[j[k]]*(d[k]+diep)[:,None]; return w
if __name__=='__main__':
    b=boek()+vinger(); print(b.status(),b.num_tri(),b.volume(),len(b.decompose()),b.bounding_box()); a=b.to_mesh(); np.savez('boek.npz',v=a.vert_properties[:,:3],f=a.tri_verts)
