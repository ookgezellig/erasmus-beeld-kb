# gotische zuil: een halve travee (hoek met zuiltje -> hoek met pinakel), overgetrokken van foto p/04 en p/11, achtmaal gespiegeld herhaald
import numpy as np,cv2,manifold3d as mf
from scipy.interpolate import splprep,splev
OX,OY,OT=19.1,11.3,np.radians(26.1); P8=np.pi/4; TA=np.tan(np.pi/8); AF=9.5; W=2*9.95*TA; PX=.02
Z0,Z1=40.1,81.4; NX,NZ=int(W/PX),int((Z1-Z0)/PX)
def cv(p,n=160): p=np.array(p,float); t,_=splprep(p.T,s=0,k=min(3,len(p)-1)); return np.array(splev(np.linspace(0,1,n),t)).T
SH=4
def pt(p): return np.c_[p[:,0]/PX,(Z1-p[:,1])/PX]
def poly(*parts): 
    m=np.zeros((NZ,NX),np.uint8); cv2.fillPoly(m,[(pt(np.concatenate(parts))*2**SH).round().astype(np.int32)],255,cv2.LINE_AA,SH); return m/255.
def line(p,w): m=np.zeros((NZ,NX),np.uint8); cv2.polylines(m,[(pt(p)*2**SH).round().astype(np.int32)],False,255,max(1,int(w/PX)),cv2.LINE_AA,SH); return m/255.
G=lambda m,s:cv2.GaussianBlur(m.astype(np.float32),(0,0),s/PX)
def rond(p,w,h): # ronde staaf langs lijn, dwarsprofiel halve ellips
    m=np.ones((NZ,NX),np.uint8)*255; cv2.polylines(m,[(pt(p)*2**SH).round().astype(np.int32)],False,0,1,cv2.LINE_8,SH); d=cv2.distanceTransform(m,cv2.DIST_L2,5)*PX/(w/2); return h*np.sqrt(np.clip(1-d*d,0,1))
def knop(x,z,r,h): X,Z=np.meshgrid((np.arange(NX)+.5)*PX,Z1-(np.arange(NZ)+.5)*PX); d=np.hypot(X-x,Z-z)/r; return h*np.sqrt(np.clip(1-d*d,0,1))
def paneel():
    A=lambda *p:np.array(p,float); m=W/2; H=np.zeros((NZ,NX),np.float32)
    # bovenboog
    bo=cv([(.45,76.9),(1.1,78.4),(2.4,79.75),(m,80.5)]); bo=np.r_[bo,np.c_[W-bo[:,0],bo[:,1]][::-1]]
    bi=cv([(1.15,76.0),(1.65,77.4),(2.7,78.6),(m,79.35)]); bi=np.r_[bi,np.c_[W-bi[:,0],bi[:,1]][::-1]]
    top=poly(A((0,76.05),(1.15,76.05)),bi,A((W-1.15,76.05),(W,76.05),(W,Z1),(0,Z1))); H=np.maximum(H,.85*G(top,.02))
    H-=.32*G(line(bo,.14),.03)*1.2                      # ingesneden buitenlijn
    mid=(bo[::1]+bi)/2; H-=.12*G(line(mid,.38),.12)
    # drielob
    l=cv([(1.45,76.05),(1.95,76.75),(2.7,77.05),(3.25,76.8),(m-.45,76.55)]); c1=cv([(m-.42,76.75),(m-.62,77.5),(m-.5,78.2),(m,78.65)]); L=np.r_[l,c1]; L2=np.r_[L,np.c_[W-L[:,0],L[:,1]][::-1]]
    mas=poly(A((1.15,76.05)),L2,A((W-1.15,76.05)),bi[::-1]); H=np.maximum(H,.52*G(mas,.025)); H=np.maximum(H,(.52*G(mas,.03)+rond(L2,.2,.14))*(G(mas,.02)>.3))
    # ezelsrugboog met hogels
    ob=cv([(1.45,62.3),(1.75,63.4),(2.35,64.35),(3.6,65.55),(5.3,66.8),(6.9,68.0),(7.75,68.9),(W,70.0)]); oo=cv([(1.45,61.9),(2.75,62.2),(3.0,63.2),(3.9,64.55),(5.5,65.95),(7.0,67.15),(7.75,68.0),(W,68.9)])
    band=poly(ob,oo[::-1]); 
    kl=np.r_[cv([(1.3,61.05),(1.9,61.25),(2.5,61.9),(3.5,62.2),(4.35,61.75)]),cv([(4.4,61.75),(4.75,62.2),(4.62,62.95)]),cv([(4.65,63.0),(5.2,63.75),(5.95,63.95),(6.65,63.45)]),cv([(6.7,63.45),(7.05,63.8),(6.95,64.8)]),cv([(6.98,64.85),(7.2,65.6),(7.7,65.95),(W,66.05)])]
    plaat=poly(kl,A((W,69.0)),oo[::-1]); H=np.maximum(H,.55*G(plaat,.02)); H=np.maximum(H,(.55+0*plaat)*G(plaat,.02)+rond(kl,.16,.10)*(plaat>.3)); H=np.maximum(H,.88*G(band,.025)); H-=.25*G(line(oo,.12),.03)*1.2*(G(plaat+band,.05)>.2); H=np.maximum(H,rond((ob*2+oo)/3,.45,1.02)*(G(band,.05)>.3))
    for x,z in((2.95,65.75),(4.75,67.1),(6.45,68.45)): H=np.maximum(H,knop(x,z,.42,.95)); H=np.maximum(H,knop(x-.3,z+.22,.27,.8)); H=np.maximum(H,knop(x+.28,z+.3,.26,.8)); H-=.22*knop(x+.02,z-.05,.13,1)
    # stijlen onder de boog, met holle velden ertussen
    X=(np.arange(NX)+.5)*PX; Z=Z1-(np.arange(NZ)+.5)*PX; st=np.zeros(NX)
    for x,w in((3.75,.52),(5.95,.52)): d=np.abs(X-x)/(w/2); st=np.maximum(st,.55*np.clip((1.35-d)/.35,0,1))
    d=np.abs(X-W)/.38; st=np.maximum(st,.55*np.clip((1.35-d)/.35,0,1)); hol=-.18*np.clip(np.minimum.reduce([np.abs(X-1.5),np.abs(X-3.75)-.3,np.abs(X-5.95)-.3,np.abs(X-W)-.4])/.5,0,1)
    onder=(1-np.clip(G(plaat+band+top,.02),0,1)); zst=np.interp(X,kl[:,0],kl[:,1],left=61); Y=(Z[:,None]<zst[None]+.3); H=np.maximum(H,(st[None]*Y)); H=H+hol[None]*Y*(H<.02)
    sch=np.clip((41.1-Z)/.9,0,1)[:,None]*.6; H=np.maximum(H,sch)      # schuine voet van de velden
    # kraagsteen en kruisbloem op de andere hoek
    return H
def profiel():
    # (z, apothema) voet; lijsten gevolgd uit de scan, scherpe overgangen uit de foto
    r=lambda z0,z1,a0,h,n=14:[(z0+(z1-z0)*(1-np.cos(t))/2,a0+h*np.sin(t)) for t in np.linspace(0,np.pi,n)]
    V=[(23.2,12.1)]+r(24.0,28.1,12.05,.62,20)+[(28.15,12.05),(28.5,12.05),(28.9,12.45),(29.3,12.7)]+r(29.35,31.0,12.65,.42)+[(31.05,12.35),(31.3,12.05),(31.7,11.85),(32.3,11.75),(32.8,11.8),(32.85,11.95)]+r(32.95,34.1,11.5,.42)+[(34.15,11.2),(34.3,11.05),(34.9,10.95),(34.95,11.1),(35.35,11.05),(35.45,10.75),(36.3,10.15),(36.35,9.9),(38.2,9.9),(38.25,10.25),(38.4,10.3),(39.55,10.3),(39.65,10.2),(Z0,AF+.6)]
    K=[(Z1,AF+.85),(81.45,10.75),(82.1,10.85)]+[(82.15+1.05*np.sin(t),12.0-1.05*np.cos(t)) for t in np.linspace(0,np.pi/2,8)]+[(83.25,12.0),(83.3,11.75),(83.7,11.8),(83.75,12.3),(84.0,12.45),(85.5,12.5),(86.2,12.05),(86.3,11.9)]
    return V,K
def ring(rz,x,y,n=48):
    c=mf.CrossSection([[(0,rz[0][1])]+[(r,z) for z,r in rz]+[(0,rz[-1][1] if 0 else rz[-1][0])]]) if 0 else mf.CrossSection([np.array([(0,rz[0][0])]+[(r,z) for z,r in rz]+[(0,rz[-1][0])],float)]); return mf.Manifold.revolve(c,n).translate([x,y,0])
def bouw(dphi=.0115,dz=.075):
    H=G(paneel(),.012); V,K=profiel(); n=int(round(P8*2/dphi/2))*8; ph=np.arange(n)/n*2*np.pi; loc=(ph+P8/2)%P8-P8/2; fk=np.round((ph-loc)/P8).astype(int)%8
    zs=np.r_[sorted(set([z for z,_ in V[:-1]]+list(np.arange(23.2,Z0,.12)))),np.arange(Z0,Z1,dz),sorted(set([z for z,_ in K]+list(np.arange(Z1,86.3,.2))))]; zs=np.unique(zs.round(4)); base=np.where(zs<Z0,np.interp(zs,*np.array(V).T),np.where(zs>=Z1,np.interp(zs,*np.array(K).T),AF))
    s=np.tan(loc)/TA  # -1..1 langs vlak
    ODD=1  # hoek met zuiltje ligt bij s=-1 van vlak 7 (= hoek 6/7)
    t=np.where((fk+ODD)%2==0,(1+s)/2,(1-s)/2)*W
    A=np.repeat(base[:,None],n,1); sel=(zs>=Z0)&(zs<Z1); my=((Z1-zs[sel])/PX-.5).astype(np.float32); mx=(t/PX-.5).astype(np.float32); MX,MY=np.meshgrid(mx,my); A[sel]=AF+cv2.remap(H.astype(np.float32),MX,MY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    r=A/np.cos(loc)[None]; X=OX+r*np.cos(ph+OT);Y=OY+r*np.sin(ph+OT); v=np.stack([X,Y,np.repeat(zs[:,None],n,1)],-1).reshape(-1,3); m=len(zs); i=np.arange(m-1)[:,None]*n+np.arange(n); j=np.arange(m-1)[:,None]*n+(np.arange(n)+1)%n; f=np.r_[np.c_[i.ravel(),j.ravel(),(j+n).ravel()],np.c_[i.ravel(),(j+n).ravel(),(i+n).ravel()]]; b,tp=len(v),len(v)+1; v=np.r_[v,[[OX,OY,zs[0]],[OX,OY,zs[-1]]]]; a=np.arange(n);c=(a+1)%n; f=np.r_[f,np.c_[np.full(n,b),c,a],np.c_[np.full(n,tp),a+(m-1)*n,c+(m-1)*n]]
    M=mf.Manifold(mf.Mesh(v.astype(np.float32),f.astype(np.uint32))); print(M.status(),M.num_tri(),M.volume())
    ex=[]; Rc=9.95/np.cos(P8/2)
    for k in range(8):
        th=OT+k*P8+P8/2; q=lambda R:(OX+R*np.cos(th),OY+R*np.sin(th))
        if k%2==0: # zuiltje: hoeken 6/7,0/1,...
            x,y=q(Rc-.85); u=lambda z0,z1,a,h,n=10:[(z0+(z1-z0)*(1-np.cos(w))/2,a+h*np.sin(w)) for w in np.linspace(0,np.pi,n)]
            pr=[(35.6,1.3)]+u(35.7,37.0,1.45,.45)+[(37.05,1.4)]+u(37.1,37.7,1.35,.25)+[(37.75,1.3),(38.2,1.3)]+[(38.25,1.55),(39.2,1.6),(39.4,1.3),(60.9,1.3)]+u(60.95,61.85,1.35,.25)+[(61.9,1.3),(71.5,1.27)]+u(71.55,72.15,1.32,.27)+[(72.2,1.3),(73.2,1.38),(74.3,1.6),(75.1,2.0),(75.15,1.7),(75.3,1.7),(75.35,2.15),(76.0,2.2),(76.1,1.6),(76.15,.8)]
            ex.append(ring(pr,x,y))
            for dt in(-1,1): # krullen aan het kapiteel
                w=th+dt*np.radians(68); ex.append(mf.Manifold.sphere(.52,20).scale([1,1,1.15]).translate([x+1.55*np.cos(w),y+1.55*np.sin(w),74.55]))
            for dt in(-.5,.5): ex.append(mf.Manifold.sphere(.4,20).translate([x+1.6*np.cos(th+dt),y+1.6*np.sin(th+dt),74.7]))
        else: # kraagsteen boven, kruisbloem midden, stijl onder
            x,y=q(Rc-.95); ex.append(ring([(73.4,.15),(73.7,.55),(74.2,.8),(74.8,1.25),(75.1,1.4),(75.15,1.15),(75.3,1.15),(75.35,1.5),(75.95,1.55),(76.05,1.1),(76.1,.4)],x,y))
            x,y=q(Rc-.6); ex.append(ring([(68.6,.4),(69.4,.45),(69.7,.75),(70.1,.95),(70.45,.85),(70.6,.5),(70.8,.55),(71.1,.62),(71.45,.45),(71.65,.1)],x,y))
            x,y=q(Rc-.6); ex.append(ring([(36.2,.3),(36.5,.7),(37.0,.8),(37.4,.55),(38.2,.55)],x,y))
    box=mf.Manifold.cube([40,40,100]).translate([OX-20,OY-20,23.2]); return (M+mf.Manifold.batch_boolean(ex,mf.OpType.Add))^box
if __name__=='__main__':
    h=paneel(); cv2.imwrite('/tmp/pan.png',cv2.resize(np.clip(60+h*180,0,255).astype(np.uint8),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    M=bouw(); print(M.num_tri(),len(M.decompose()),M.genus()); a=M.to_mesh(); np.savez('zuil.npz',v=a.vert_properties[:,:3],f=a.tri_verts)
