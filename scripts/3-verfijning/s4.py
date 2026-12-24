import faulthandler;faulthandler.dump_traceback_later(40,repeat=True)
import numpy as np,time
from g import *
from reg import BAND,PO
from ort import *
from rf import Mesh,loadc,m2w
from pet import dicht,pix3d
from lok import *; from lijn import ZOOM
import cv2
from scipy.spatial import cKDTree
t=time.time(); z=np.load('s2_in.npz'); v,f=z['v'].copy(),z['f'].astype(np.int64); q=z['q'].copy(); N=len(v); R={k:z[k] for k in('kraag','revers','mrechts','mlinks','gordel','hoofd','hals','hand_r','hand_l')}; Pb=z['P']; B=z['B']; sig=np.clip(z['s'],-2,2)
g0=G(v,f); print('net',time.time()-t)
# ---------- hoofd: muts = gladde scan + naden + rand; haar = scanvolume + lokken; gezicht blijft
C0=np.array([-3.3,-4.5]); ph=np.degrees(np.arctan2(v[:,0]-C0[0],-(v[:,1]-C0[1]))); rad=np.hypot(v[:,0]-C0[0],v[:,1]-C0[1])
rx=[-190,-179,-161,-140,-125.0,-122.5,-104,-85.0,-82.5,-68,-42,-15,10,40,56,80,134,150,169,181,190]; rz=[188.1,188.1,188.4,187.9,187.5,186.8,186.4,185.7,186.5,186.35,186.0,185.95,186.0,186.1,186.3,186.7,187.5,188.0,188.2,188.1,188.1]
zr=np.interp(ph,rx,rz); dz=v[:,2]-zr; H=R['hoofd']; Ps=g0.sm(Pb,20); PL=g0.sm(Pb,140); wl=np.clip((v[:,2]-188.6)/.8,0,1)[:,None]*(np.hypot(v[:,0]+3.3,v[:,1]+6.8)>1.9)[:,None]; wl=g0.sm(wl.astype(np.float32),15); Ps=Ps*(1-wl)+PL*wl
top=(v[:,2]>184)&((H>.3)|(v[:,2]>189)); cap=np.clip(dz/.2,0,1)*top
Pt=np.r_[[[-3.3,-6.8,199.6]]]
seams={'voor':[(-15,199.0,2.2),(-14,196.3,7.7),(-14,194.3,10.9),(-15,192.5,12.6),(-15,190.5,12.4),(-14.5,189,11),(-14.5,187.6,10),(-14,185.95,9.2)],'rechts':[(-60,199,2.2),(-88,197.4,6),(-91,196.4,8.2),(-94,194.6,11),(-94,193,11.3),(-95,191,10.4),(-96.5,189.3,9.1),(-100,186.3,8.3)],'links':[(38,199.2,2.4),(55,198,5),(62,196.7,7.7),(65,195.3,9.9),(65,194.1,11.8),(63,192.5,12),(60,190,10.5),(57,188,9.4),(55.5,186.3,8.6)],'achter':[(125,199,1.8),(147,198.0,5),(153,197.0,8.4),(157,195.5,10.6),(160,193.5,11.2),(163,191,9.6),(164,189.5,9),(164,188.2,9.1)]}
kc=np.where(top)[0]; tr=cKDTree(Ps[kc]); hn=np.zeros(N,np.float32); L=[]
for nm,s in seams.items():
    s=np.array(s,float); a=np.radians(s[:,0]); X=np.c_[C0[0]+s[:,2]*np.sin(a),C0[1]-s[:,2]*np.cos(a),s[:,1]]; X=dicht(X,90); X=Ps[kc][tr.query(X)[1]]; X=np.apply_along_axis(lambda c:np.convolve(np.pad(c,6,mode='edge'),np.ones(13)/13,'valid'),0,X); L.append(dicht(X,400))
L=np.concatenate(L); d,_=cKDTree(L).query(Ps[kc]); pr=np.where(d<.58,.23*np.clip((.58-d)/.26,0,1)*(1-.25*(d/.55)**2),0)-.07*np.exp(-((d-.66)/.10)**2); hn[kc]=pr
band=.17*np.clip((.80-dz)/.24,0,1)*np.clip(dz/.16,0,1)-.06*np.exp(-((dz-.88)/.09)**2); hn=np.where(top,np.maximum(hn,0)*0+np.where(dz<.95,np.maximum(hn,band),hn),0)
nb=g0.sm(g0.n,25); nb/=np.linalg.norm(nb,axis=1,keepdims=True); VC=Ps+nb*hn[:,None]
# haar
s=scene(v,f); hm=np.zeros(N,bool)
for a,p in((270,[(-14,190),(3,190),(2.6,186),(.8,182.8),(-1.2,180.2),(-9,183),(-13,184)]),(90,[(-6.5,190),(16,190),(15,183.8),(8,181.8),(4,180.2),(1.2,180.5),(-2.5,183.3),(-5.5,185.5)]),(112,[(-9,190),(14,190),(11,184),(5,182.2),(0,180.4),(-5,181.5),(-8,184)]),(180,[(-12,190),(16,190),(16,182.6),(-12,182.6)]),(135,[(-12,190),(14,190),(13,183),(0,181.5),(-7,180.5)]),(225,[(-14,190),(14,190),(12,181.5),(5,181.5),(-8,183)]),(315,[(-13,190),(-9.6,188),(-9.3,184),(-10,181.5),(-12,183)]),(45,[(5.5,186.5),(3.5,184),(4,180.8),(8,180),(12,184),(12,190)])): hm|=inside(v,s,a,p,tol=.8)
hm&=(H>.3)&(dz<.1)&~((v[:,0]<-3)&(-v[:,1]>2.6-(186-v[:,2])*.65)); hm=g0.sm((g0.sm(hm.astype(np.float32),25)>.5).astype(np.float32),45)*(dz<.05)
# ---------- streken uit de foto's: bont, gordel, haar
def streken(m,s1,ts,al,bias,e0=None):
    k=np.where(m>.02)[0]; ix=-np.ones(N,np.int64); fs=f[(m[f]>.02).all(1)]; k=np.unique(fs); ix[k]=np.arange(len(k)); g=G(v[k],ix[fs]); b=np.clip(B[k]*30,0,1)+1e-4; x=g.sig(sig[k]*b,s1)/g.sig(b,s1); nn=q[k]; up=np.array([0,0,1.],np.float32); ve=up-nn*nn[:,2:]; ve/=np.linalg.norm(ve,axis=1,keepdims=True)+1e-6; ho=np.cross(nn,ve); e,c,_=g.tensor(g.sig(x,.25),ts); e0=ho if e0 is None else ve
    M=c[:,None,None]*np.einsum('ni,nj->nij',e,e)+bias*np.einsum('ni,nj->nij',e0,e0); _,V=np.linalg.eigh(M); e=V[:,:,2].astype(np.float32); a=g.along(x,e,al,16); e2,c2,_=g.tensor(a,ts); a=g.along(a,e2,al*.7,16); sd=np.sqrt(g.sig(a*a,2.5)); a=a/(sd+.25*np.median(sd)+1e-3); h=np.tanh(a*.8); h=np.where(h<0,h*1.2,h*.85); o=np.zeros(N,np.float32); o[k]=g.sig(h,.09); print(len(k),'g.el',round(float(g.el),3),time.time()-t,flush=True); return o
import os; _st=streken; _n=[0]
def streken(*a):
    _n[0]+=1; c=f'/tmp/streek_{_n[0]}.npy'
    if not os.path.exists(c): np.save(c,_st(*a))
    return np.load(c)
fm=np.clip(R['kraag']+R['revers'],0,1); hf=streken(fm,.17,.75,1.3,.35); hm2=streken(np.clip(R['mrechts']+R['mlinks'],0,1),.13,.6,1.1,.0)
CAM=loadc(); W0=v*(1-hm[:,None])+Ps*hm[:,None]; MW=Mesh(W0,f); GL=[]
for i,Ls in LOK.items():
    for l in Ls:
        X=pix3d(MW,CAM[i],dicht(l,60)); X=X[np.isfinite(X).all(1)]; st=np.linalg.norm(np.diff(X,axis=0),axis=1); 
        if (st>1.2).any(): j=np.where(st>1.2)[0][0]; X=X[:j+1] if j>25 else X[j+1:]
        if len(X)>8: GL.append(dicht(X,160))
# linksachter ziet geen foto de lokken scherp: hier doorgetekend in de slag van p/17 en p/19
def opvlak(p):
    p=dicht(np.array(p,float),60); a=np.radians(p[:,0]); d=np.c_[np.sin(a),-np.cos(a),0*a]; o=np.c_[np.tile(C0,(60,1)),p[:,1]]+30*d; t=MW.s.cast_rays(o3d.core.Tensor(np.concatenate([m2w(o),-(d@RZ)],1).astype(np.float32)))['t_hit'].numpy()*S; return o-t[:,None]*d
from fin import S,RZ
for i,a in enumerate(np.arange(80,150,7.5)):
    b=181.2 if a<112 else 182.9; a=a+1.5*np.sin(i*2.1); X=opvlak([(a-1,187.0),(a+1.5,186),(a+4,185),(a+4.5,184),(a+2.5,183),(a-1,(183+b)/2-.3),(a-4,b)]); GL.append(dicht(X,160))
DIEP=dicht(opvlak([(84,180.7),(100,180.7),(114,181.2),(124,182.3),(134,183.0),(150,183.5),(168,183.5)]),400)
kh=np.where(hm>.02)[0]; dg,ig=cKDTree(np.concatenate(GL)).query(Ps[kh]); wg=np.tile(np.clip(np.minimum(np.arange(160)/22,(159-np.arange(160))/40),0,1)**.6,len(GL))[ig]; hh=np.zeros(N,np.float32); hh[kh]=wg*(-.40+.62*(1-np.exp(-dg/.30))-.05*np.exp(-((dg-.40)/.06)**2)-.04*np.exp(-((dg-.72)/.07)**2))+(1-wg)*.12
dd_,_=cKDTree(DIEP).query(v,distance_upper_bound=1.); hals=np.where(np.isfinite(dd_),-.65*np.exp(-(np.minimum(dd_,9)/.32)**2),0).astype(np.float32)
# hand: openingen tussen de vingers en de rand van de rol, uit p/12
hd=np.zeros(N,np.float32); K,Rm,tt,I=CAM[12]; X=m2w(v)@Rm.T+tt; uu=K[0,0]*X[:,0]/X[:,2]+K[0,2]; ww=K[1,1]*X[:,1]/X[:,2]+K[1,2]; qz=4; mk=np.zeros((600*qz,700*qz),np.float32)
a=np.zeros(mk.shape,np.uint8); [cv2.fillPoly(a,[((np.array(p)-[700,740])*qz).round().astype(np.int32)],255) for p in GAT[12]]; mk-=1.25*cv2.GaussianBlur(a/255.,(0,0),3.*qz).astype(np.float32); mk+=.28*np.maximum(cv2.GaussianBlur(a/255.,(0,0),13*qz)-cv2.GaussianBlur(a/255.,(0,0),5*qz),0).astype(np.float32)
a[:]=0; [cv2.fillPoly(a,[((np.array(p)-[700,740])*qz).round().astype(np.int32)],255) for p in ROL[12]]; mk-=.8*cv2.GaussianBlur(a/255.,(0,0),2.*qz).astype(np.float32)
C=-Rm.T@tt; dd=m2w(v)-C; Ln=np.linalg.norm(dd,axis=1); from fin import RZ
k=np.where((R['hand_r']>.3)&((-(dd*(q@RZ)).sum(1)/Ln)>.05)&(uu>705)&(uu<1395)&(ww>745)&(ww<1335))[0]; tt_=MW.s.cast_rays(o3d.core.Tensor(np.concatenate([np.broadcast_to(C,(len(k),3)),dd[k]],1).astype(np.float32)))['t_hit'].numpy(); k=k[tt_>1-.01/Ln[k]]
for j in range(0,len(k),30000): e=k[j:j+30000]; hd[e]=cv2.remap(mk,((uu[e]-700)*qz).astype(np.float32)[None],((ww[e]-740)*qz).astype(np.float32)[None],1)[0]
print('hand',len(k),hd.min(),hd.max()); hg=streken(R['gordel'],.13,.5,1.6,.25,1)
amp=np.minimum(.34*R['kraag']+.14*R['revers'],.34); amp2=.11*R['mrechts']+.15*R['mlinks']
# ---------- zoom en voorrand: ronde bontband met schuine plukken (getekend, richting en steek naar de foto's)
hb=np.zeros(N,np.float32); best=np.full(N,-9.,np.float32); rg=np.random.default_rng(5); mb=np.zeros(N,np.float32)
Z=[]
ext=np.array([(-25.7,-3.8,56.1),(-24.8,-6.5,54.9),(-23.5,-9.4,53.9)]); XA=pix3d(MW,CAM[13],ZOOM['A'][1]); Z.append((np.r_[ext,XA],2.7,1.5))
Z.append((pix3d(MW,CAM[14],ZOOM['B'][1]),2.5,1.5)); Z.append((pix3d(MW,CAM[14],ZOOM['C'][1]),2.4,1.5))
r,dd=basis(270); p=dicht(np.array([(-4,127),(-8,113),(-12,101),(-14.3,91.5)],float),60); O=p[:,:1]*r+p[:,1:]*np.array([[0,0,1.]])-150*dd; th=s.cast_rays(o3d.core.Tensor(np.concatenate([O,np.broadcast_to(dd,O.shape)],1).astype(np.float32)))['t_hit'].numpy(); Z.append((O+th[:,None]*dd,4.3,2.5))
KV=cKDTree(v)
for p,w,st in Z:
    p=dicht(p,40); p=np.apply_along_axis(lambda c:np.convolve(np.pad(c,3,mode='edge'),np.ones(7)/7,'valid'),0,p); p=dicht(p,400); p=v[KV.query(p)[1]]; p=np.apply_along_axis(lambda c:np.convolve(np.pad(c,8,mode='edge'),np.ones(17)/17,'valid'),0,p); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); A=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; qi=q[KV.query(p)[1]]; qi=np.apply_along_axis(lambda c:np.convolve(np.pad(c,10,mode='edge'),np.ones(21)/21,'valid'),0,qi); cr=np.cross(qi,T); cr/=np.linalg.norm(cr,axis=1,keepdims=True); cr*=np.sign(cr[len(cr)//2,2]) if w<4 else 1
    dist,i=cKDTree(p).query(v,distance_upper_bound=w*.75); ok=np.isfinite(dist)&(i<400); i=np.where(ok,i,0); ok&=((q*qi[i]).sum(1)>-.1)&(dist*-1>best); k=np.where(ok)[0]; e=v[k]-p[i[k]]; x=(e*cr[i[k]]).sum(1)/(w/2); al=A[i[k]]+(e*T[i[k]]).sum(1); en=np.clip(np.minimum(al,A[-1]-al)/.5+.6,0,1)
    n1=int(A[-1]/1.1)+6; jit=np.interp(al,np.arange(n1)*1.1-2,rg.uniform(-.22,.22,n1)); mid=.22*np.sin(2*np.pi*al/st*.5+1); y=x-mid; fa=al/st+.75*np.abs(y)**.8+.5*(y>0)+jit; fr_=fa%1; lob=np.minimum(fr_/.78,(1-fr_)/.22); lob=np.clip(lob,0,1)**.55
    rond=np.sqrt(np.clip(1-np.clip(np.abs(x),0,1)**2.4,0,1)); mv=np.clip(np.abs(y)/.16,0,1)**.6; h=(.30+.04*(w>4))*rond-(1-lob*mv)*(.27+.05*(w>4))*rond-.045*(.5+.5*np.cos(2*np.pi*(fa*3)))*rond-.10*np.exp(-((np.abs(x)-1.07)/.09)**2); w_=np.clip((1.2-np.abs(x))/.1,0,1)*en; hb[k]=h*w_; mb[k]=w_; best[k]=-dist[k]
V=v+q*((amp*hf+amp2*hm2)*(1-mb)+hb+.20*hg*R['gordel']*(1-R['hand_r'])+hd)[:,None]
hw=hm*(1-cap); base=Ps*1.; V=V*(1-hw)[:,None]+(base+nb*(hh+.02)[:,None]-0)*hw[:,None]; V=V*(1-cap)[:,None]+VC*cap[:,None]
# gezicht: vlekken op wang en kaak dempen, harde rand rechteroog van opzij verzachten (vooraanzicht blijft)
gf=G(V.astype(np.float32),f); VS=gf.sm(V.astype(np.float32),70); VE=gf.sm(V.astype(np.float32),22); K,Rm,tt,I=CAM[15]; X=m2w(V)@Rm.T+tt; uu=K[0,0]*X[:,0]/X[:,2]+K[0,2]; ww=K[1,1]*X[:,1]/X[:,2]+K[1,2]; C=-Rm.T@tt; dd=m2w(V)-C; cs=-(dd*(gf.n@RZ)).sum(1)/np.linalg.norm(dd,axis=1)
a=np.zeros(I.shape[:2],np.uint8); [cv2.fillPoly(a,[np.array(p,np.int32)],255) for p in ([(960,850),(1040,785),(1075,850),(1072,950),(1020,1030),(960,1075),(925,1010),(990,965),(978,915)],[(702,830),(742,860),(742,925),(728,1000),(700,930)])]; a=cv2.GaussianBlur(a,(0,0),7); io=(uu>2)&(ww>2)&(uu<I.shape[1]-3)&(ww<I.shape[0]-3)&(cs>-.1)&(R['hoofd']>.3)&(hm<.3)&(V[:,1]<-3)
wf=np.zeros(N,np.float32); wf[io]=a[ww[io].astype(int),uu[io].astype(int)]/255.; oog=pix3d(MW,CAM[15],np.array([(706,772)]))[0]; print('oog',oog); we=.75*np.exp(-(np.linalg.norm(V-oog,axis=1)/.95)**2)*np.clip((.75-cs)/.3,0,1); kk=np.where(wf>.01)[0]; th=MW.s.cast_rays(o3d.core.Tensor(np.concatenate([np.broadcast_to(C,(len(kk),3)),dd[kk]],1).astype(np.float32)))['t_hit'].numpy(); wf[kk[th<1-.012/np.linalg.norm(dd[kk],axis=1)]]=0; wf=gf.sm(wf,12); V=V*(1-wf-we*(1-wf))[:,None]+VS*wf[:,None]+VE*(we*(1-wf))[:,None]; print('gezicht',(wf>.5).sum(),(we>.5).sum())
V=V+nb*(hals*(R['hoofd']+R['kraag']>.3))[:,None]
np.savez('s4.npz',v=V.astype(np.float32),f=f.astype(np.int32)); np.savez('s4_m.npz',hm=hm,cap=cap,mb=mb); print('klaar',time.time()-t)
