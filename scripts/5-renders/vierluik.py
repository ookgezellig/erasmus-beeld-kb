"""Beelden voor het vierluik op de site: voorstudie, foto, 3D-model en 3D-print precies op elkaar.
Ook van de foto van de print (Peter Boel, 2026) is het standpunt berekend (pose_print.py).
Het standpunt van de foto (S.J. de Waard, 2014) is berekend uit de hoeken van de sokkel en de omtrek (pose.py). De voorstudie is recht van voren
getekend, dus daar kijkt het model van ver, zonder perspectief. Daartussen draait het model in STAPPEN. Bovenkant en voetplaat blijven op hun plek.
Foto en tekening zijn alleen geschaald en verschoven, niet vervormd. Naast hun randen is het beeld aangevuld."""
from R import *
from scipy.spatial.transform import Rotation as Ro, Slerp
import sys
REPO='./'; UIT=REPO+'site/vierluik/'; N=13; M=1200; WAND=np.array([44,58,52],float); VLOER=np.array([70,76,78],float)
fo=cv2.imread(REPO+'bronmateriaal/fotos-commons/nieuwjaarsborrel-2014-sj-de-waard-cc-by-sa-3.0.jpg'); FH,FW=fo.shape[:2]; x=np.load('pose_dw.npy')
fig=load('stadium-10-verfijnd/beeld_200mm_verfijnd.stl'); top=fig.vertices[fig.vertices[:,2].argmax()]; A=np.array([top,[0,-D1/2,ZT],[0,0,ZT],[0,0,top[2]]],float)
def proj(R,C,P): q=(P-C)@R.T; return q[:,:2]/q[:,2:]
R0=cv2.Rodrigues(x[:3])[0]; C0=-R0.T@x[3:6]; f0=x[6]; q=proj(R0,C0,A)*f0+[FW/2,FH/2]; RIJ=(95.,935.); s=(RIJ[1]-RIJ[0])/(q[1,1]-q[0,1]); XM=M/2   # rijen van knop en voetplaat
SF=s; OX=XM-(q[2,0]+q[3,0])/2*s; OY=round(RIJ[0]-q[0,1]*s)
R1=np.array([[1.,0,0],[0,0,-1],[0,1,0]]); r0=np.hypot(*C0[:2]); a0=np.arctan2(C0[0],-C0[1]); SL=Slerp([0,1],Ro.from_matrix(np.stack([R0,R1])))
def stand(t):
    r=1/(1/r0*(1-t)+t/9000); a=a0*(1-t); el=np.arctan2(C0[2]-95,r0)*(1-t); C=np.array([np.sin(a)*r,-np.cos(a)*r,95+np.tan(el)*r]); R=SL(t).as_matrix()
    if t in(0,1): pass
    else: # kijk naar het beeld, met steeds minder kanteling
        z=np.array([0,0,95.])-C; z/=np.linalg.norm(z); z0=np.array([0,0,95.])-C0; z0/=np.linalg.norm(z0); fz=R0[2]-z0; z=z+fz*(1-t); z/=np.linalg.norm(z); h=np.cross(z,[0,0,1.]); h/=np.linalg.norm(h); rol=np.arcsin(R0[0]@[0,0,1.])*(1-t); u=np.cross(h,z); h2=h*np.cos(rol)+u*np.sin(rol); R=np.stack([h2,np.cross(z,h2),z])
    p=proj(R,C,A); f=(RIJ[1]-RIJ[0])/(p[1,1]-p[0,1]); return R,C,f,XM-f*(p[2,0]+p[3,0])/2,RIJ[0]-f*p[0,1]
# standpunt van de foto van de print, omgerekend van millimeters in het printbestand naar het beeld van 200 mm
xp=np.load('pose_print.npy'); RP=cv2.Rodrigues(xp[:3])[0]; CP=(-RP.T@xp[3:6]-[0,0,13-13.37*.58])/.58; rp=np.hypot(*CP[:2]); ap=np.arctan2(CP[0],-CP[1]); ep=np.arctan2(CP[2]-95,rp); SP=Slerp([0,1],Ro.from_matrix(np.stack([R0,RP]))); NP=7
def stand_print(t):
    a=a0*(1-t)+ap*t; r=1/(1/r0*(1-t)+t/rp); el=np.arctan2(C0[2]-95,r0)*(1-t)+ep*t; C=np.array([np.sin(a)*r,-np.cos(a)*r,95+np.tan(el)*r]); R=SP(t).as_matrix(); p=proj(R,C,A); f=(RIJ[1]-RIJ[0])/(p[1,1]-p[0,1]); return R,C,f,XM-f*(p[2,0]+p[3,0])/2,RIJ[0]-f*p[0,1]
def print_uit():
    """de print, uitgesneden, met zachte rand. Geeft beeld en dekking op het vel"""
    im=cv2.imread(REPO+'bronmateriaal/print-peter-boel/02-het-beeldje-klaar.jpg').astype(np.float32); m=np.load('masker_print.npy').astype(np.float32); m=cv2.GaussianBlur(m,(0,0),1.6); m=np.clip((m-.62)/.33,0,1)
    vol=cv2.dilate(np.where(m[...,None]>.98,im,0).astype(np.uint8),np.ones((9,9),np.uint8)); rand=(m>0)&(m<=.98); im[rand]=vol[rand]  # geen hout in de rand
    im=255*(im/255)**1.7  # witte plastic staat op de foto bijna overbelicht: iets donkerder, dan zie je de plooien
    K=np.array([[xp[6]*1000,im.shape[1]/2+xp[7]*100],[xp[6]*1000,im.shape[0]/2+xp[8]*100]]); p=proj(RP,CP,A)*K[:,0]+K[:,1]; return im,m,p
def print_op(bg,rij,xm):
    im,m,p=print_uit(); k=(rij[1]-rij[0])/(p[1,1]-p[0,1]); T_=np.array([[k,0,xm-k*(p[2,0]+p[3,0])/2],[0,k,rij[0]-k*p[0,1]]]); h,w=bg.shape[:2]; f=dict(flags=cv2.INTER_AREA if k<.6 else cv2.INTER_LINEAR)
    a=cv2.warpAffine(m,T_,(w,h),**f)[...,None]; b=cv2.warpAffine(im,T_,(w,h),borderMode=cv2.BORDER_REPLICATE,**f); sh=cv2.GaussianBlur(np.roll(a[...,0],(10,14),(0,1)),(0,0),22)[...,None]*.38; bg=bg*(1-sh); return np.clip(bg*(1-a)+b*a,0,255).astype(np.uint8)
def vlak(h,w,midden,rand):
    yy,xx=np.mgrid[0:h,0:w]; d=np.clip(np.hypot((xx/w-.5)*1.1,(yy/h-.5)*.8)/.6,0,1)[...,None]**1.5; return (np.array(midden,float)*(1-d)+np.array(rand,float)*d+rg.normal(0,1.2,(h,w,1))).astype(np.float32)[...,::-1]
rg=np.random.default_rng(1)
def beeld(sc,st,ss=1.5,ao=20):
    R,C,f,cx,cy=st; n_=int(M*ss); yy,xx=np.mgrid[0:n_,0:n_]; d=np.stack([((xx+.5)/ss-cx)/f,((yy+.5)/ss-cy)/f,np.ones((n_,n_))],-1)@R; d/=np.linalg.norm(d,axis=-1,keepdims=True); sh0=max(0,np.linalg.norm(C)-900); O=np.broadcast_to(C,d.shape)+d*sh0  # dichterbij beginnen, voor de nauwkeurigheid
    t=sc.cast(O,d); th=t['t_hit'].numpy(); hit=np.isfinite(th); im=np.empty((n_,n_,3)); r,u,v=R[0],-R[1],R[2]
    # zaal: vloer en ronde wand
    with np.errstate(all='ignore'): tf=-O[...,2]/d[...,2]
    P=O+d*tf[...,None]; rad=np.hypot(P[...,0],P[...,1]); fl=((tf>0)&((rad<165)|(P[...,1]<-60)))|(O[...,2]<0); g=1-.28*np.linspace(0,1,n_)[:,None]*0-.12*np.abs((xx+.5)/n_-.5)*2
    im[:]=WAND*g[...,None]; im[fl]=(VLOER*g[...,None]*.8)[fl]
    if fl.any():
        p=P[fl]; a=np.zeros(len(p))
        for i in range(ao): q=rg.normal(size=p.shape); q/=np.linalg.norm(q,axis=1,keepdims=True); q[:,2]=np.abs(q[:,2]); a+=np.clip(sc.cast(p+[0,0,.05],q)['t_hit'].numpy()/60,0,1)
        aa=np.zeros((n_,n_)); aa[fl]=a/ao; w=cv2.GaussianBlur(fl.astype(float),(0,0),4); aa=cv2.GaussianBlur(aa,(0,0),4)/np.maximum(w,1e-6); im[fl]*=(.35+.65*aa[fl])[:,None]
        e=cv2.GaussianBlur(im,(0,0),1.2); im=e
    dd=d[hit]; P=O[hit]+dd*th[hit][:,None]; n=t['primitive_normals'].numpy()[hit].astype(float); gi=t['geometry_ids'].numpy()[hit]; pi=t['primitive_ids'].numpy()[hit]; uv=t['primitive_uvs'].numpy()[hit]; col=np.empty((len(P),3))
    for g_,(vn,F,cc) in enumerate(sc.V):
        k=gi==g_; col[k]=cc
        if vn is not None: qq=F[pi[k]]; b=uv[k]; n[k]=vn[qq[:,0]]*(1-b.sum(1))[:,None]+vn[qq[:,1]]*b[:,:1]+vn[qq[:,2]]*b[:,1:]
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; n*=np.where((n*dd).sum(1)>0,-1,1)[:,None]
    L=-v*.55-r*.62+u*.62; L/=np.linalg.norm(L); L2=-v*.6+r*.75+u*.1; L2/=np.linalg.norm(L2); e=P+n*.15; sh=np.isfinite(sc.cast(e,np.broadcast_to(L,e.shape))['t_hit'].numpy()); Q=np.zeros(len(P))
    for i in range(ao): q=rg.normal(size=P.shape); q/=np.linalg.norm(q,axis=1,keepdims=True); q=q+n; q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9; Q+=np.clip(sc.cast(e,q)['t_hit'].numpy()/22,0,1)
    def glad(w_,sg): a=np.zeros((n_,n_)); a[hit]=w_; w=hit.astype(float); return (cv2.GaussianBlur(a,(0,0),sg)/np.maximum(cv2.GaussianBlur(w,(0,0),sg),1e-6))[hit]
    I=.95*np.clip(n@L,0,1)*glad(~sh,.9)+.16*np.clip(n@L2,0,1)+.36*glad(Q/ao,1.6); im[hit]=255*np.clip(col/255*np.clip(I,0,1.35)[:,None],0,1)**(1/1.15)
    k=cv2.resize(im.astype(np.float32),(M,M),interpolation=cv2.INTER_AREA); return np.clip(k+rg.normal(0,1.3,(M,M,1)),0,255).astype(np.uint8)
def aanvul(b,x0,y0,sg,rand=28):
    """bron op het vel; ernaast de eigen rand, uitgesmeerd"""
    h,w=b.shape[:2]; ys=np.clip(np.arange(M)-y0,0,h-1); sm=cv2.GaussianBlur(b,(0,0),1); L=cv2.GaussianBlur(sm[ys][:,:14].mean(1,keepdims=True).astype(np.float32),(1,0),sg) if 0 else sm[ys][:,:14].mean(1); Rr=sm[ys][:,-14:].mean(1)
    k=lambda a:cv2.GaussianBlur(a[:,None].astype(np.float32),(1,2*int(3*sg)+1),0,sigmaY=sg)
    vel=np.empty((M,M,3),np.float32); vel[:,:M//2]=k(L); vel[:,M//2:]=k(Rr); xs=np.arange(M); m=np.zeros((M,M,1),np.float32); a,b2=max(x0,0),min(x0+w,M); src=np.zeros((M,M,3),np.float32); ya,yb=max(y0,0),min(y0+h,M); src[ya:yb,a:b2]=b[ya-y0:yb-y0,a-x0:b2-x0]; m[ya:yb,a:b2]=1
    ram=np.clip(np.minimum(xs-x0,x0+w-1-xs)/rand,0,1)[None,:,None]; m*=ram; return (vel*(1-m)+src*m).astype(np.uint8)
T={'knop':735,'voet':2935,'midden':1228}
def tekening():
    t=cv2.imread(REPO+'bronmateriaal/voorstudie-rijksmuseum/voorstudie-louis-royer-ca-1837-rp-t-2023-168.jpg'); k=(RIJ[1]-RIJ[0])/(T['voet']-T['knop']); t=cv2.resize(t,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); return aanvul(t,round(XM-T['midden']*k),round(RIJ[0]-T['knop']*k),60)
def foto(): return aanvul(cv2.copyMakeBorder(cv2.resize(fo,None,fx=SF,fy=SF,interpolation=cv2.INTER_CUBIC),0,90,0,0,cv2.BORDER_REFLECT_101),round(OX),OY,70,110)
def bew(n,b,q=84): cv2.imwrite(UIT+n,b,[cv2.IMWRITE_WEBP_QUALITY,q]); print(n,os.path.getsize(UIT+n)//1000,'kB',flush=True)
if __name__=='__main__':
    print('rijen',RIJ); bew('foto.webp',foto(),86); bew('voorstudie.webp',tekening(),84); bew('print.webp',print_op(vlak(M,M,(128,146,176),(84,101,132)),RIJ,XM),86)
    st=vlak(1350,900,(74,68,61),(30,27,24)); st=print_op(st,(70,1000),450); cv2.imwrite(REPO+'site/stappen/stap-10.jpg',cv2.resize(st,(600,900),interpolation=cv2.INTER_AREA),[1,88])
    sc=Sc([(fig,SAND,1)]+plinths())
    for n in [int(a) for a in sys.argv[1:]] or range(N+NP): bew(f'model-{n:02d}.webp',beeld(sc,stand(n/(N-1)) if n<N else stand_print((n-N+1)/NP))[...,::-1])

    # voorstudie, model en voorstudie over het model naast elkaar, voor het bouwverhaal
    t=cv2.imread(UIT+'voorstudie.webp').astype(np.float32); m=cv2.imread(UIT+f'model-{N-1:02d}.webp').astype(np.float32)
    lijn=np.clip(t/np.maximum(cv2.GaussianBlur(cv2.morphologyEx(cv2.resize(t,(300,300)),cv2.MORPH_CLOSE,np.ones((31,31),np.uint8)),(0,0),6).repeat(4,0).repeat(4,1),1)*1.12,0,1)**1.9
    R,C,f,cx,cy=stand(1.); yy,xx=np.mgrid[0:M,0:M]; d=np.stack([(xx+.5-cx)/f,(yy+.5-cy)/f,np.ones((M,M))],-1)@R; h=np.isfinite(sc.cast(np.broadcast_to(C,d.shape)+d*8500,d)['t_hit'].numpy()).astype(np.float32); h=cv2.GaussianBlur(h,(0,0),.8)[...,None]
    licht=(cv2.cvtColor(m.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)[...,None]*.42+150)*h+np.array([222,236,240],np.float32)*(1-h); o=np.clip(licht,0,250)*lijn
    k=slice(190,1010); cv2.imwrite(REPO+'beelden/voorstudie-model-en-samen.jpg',np.hstack([t[:,k],np.full((M,16,3),255,np.float32),m[:,k],np.full((M,16,3),255,np.float32),o[:,k]]),[1,88])
