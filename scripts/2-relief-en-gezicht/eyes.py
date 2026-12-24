# ogen, mond en petrand: met de hand geboetseerd op de scan, lijnen overgenomen uit close-up p/15
import numpy as np,cv2,pickle
from scipy.interpolate import splprep,splev
from fin import RZ,CX,CY,S
U0,V0=794-230,790-230; Z=2.4; SS=1104
def cv(p,n=120): 
    p=np.array(p,float); t,_=splprep(p.T,s=0,k=min(3,len(p)-1)); return np.array(splev(np.linspace(0,1,n),t)).T
def poly(a,b): m=np.zeros((SS,SS),np.uint8); cv2.fillPoly(m,[np.r_[cv(a),cv(b)[::-1]].round().astype(np.int32)],255,cv2.LINE_AA); return m/255.
def line(a,w): m=np.zeros((SS,SS),np.uint8); cv2.polylines(m,[cv(a).round().astype(np.int32)],False,255,w,cv2.LINE_AA); return m/255.
g=lambda m,s:cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
def hmap():
    H=np.zeros((SS,SS),np.float32)
    for cr,um,lm,le in((
        [(700,458),(760,402),(850,370),(930,398),(978,457)],[(733,466),(790,427),(860,413),(915,430),(952,462)],[(733,466),(800,489),(860,491),(915,477),(952,462)],[(712,470),(780,522),(850,547),(910,522),(968,462)]),(
        [(346,515),(375,460),(425,443),(480,463),(522,505)],[(360,536),(390,501),(430,486),(480,490),(522,518)],[(360,536),(400,553),(440,553),(485,536),(522,518)],[(348,540),(385,592),(430,602),(490,567),(522,535)])):
        H+=3.2*g(poly(cr,um),5)-2.2*g(line(cr,10),7)*1.6; o=poly(um,lm); H-=3.6*g(o,3.5); H+=-1.6*g(line(um,8),4)*1.5
        # iris iets uitgediept, lichtpuntje blijft staan
        H+=1.3*g(poly(lm,le),6)-1.0*g(line(le,8),7)*1.5
    ml=[(468,934),(510,912),(570,906),(620,902),(660,880),(720,885),(780,888),(830,900),(852,906)]
    H-=4.2*g(line(ml,9),4.5)*1.4
    H+=1.6*g(poly([(482,908),(560,884),(612,858),(660,870),(720,860),(800,872),(842,896)],ml),7)
    low=[(490,985),(560,968),(620,968),(700,960),(780,938),(850,908)]; H+=2.6*g(poly(ml,low),9); H-=1.8*g(line([(540,1000),(620,1000),(700,985),(770,960)],22),14)*1.6
    # neusgaten en onderkant neus
    H-=3.0*g(poly([(635,745),(660,730),(690,735)],[(640,765),(665,765),(692,750)]),6)
    H=cv2.GaussianBlur(H,(0,0),2.2); return H*.85/1000
def add(v,n,amp=1.):
    """hoogte (200 mm-stelsel) per punt"""
    c={q[0]:q for q in pickle.load(open('fine3.pkl','rb'))}['p/15.jpg']; K,R,t=c[3:6]; import open3d as o3d
    X=(v/S+[CX,CY,0])@RZ; q=X@R.T+t; u=((K[0,0]*q[:,0]/q[:,2]+K[0,2])-U0)*Z; w=((K[1,1]*q[:,1]/q[:,2]+K[1,2])-V0)*Z; ok=(u>2)&(w>2)&(u<SS-3)&(w<SS-3)&(q[:,2]>0); C=-np.linalg.inv(R)@t; Nn=n@RZ; d=X-C; cs=-(d*Nn).sum(1)/np.linalg.norm(d,axis=1); ok&=cs>.05
    i=np.where(ok)[0]; s=o3d.t.geometry.RaycastingScene(); H=hmap(); 
    z=np.load('dt2/h_p_15.npz'); D=z['D']; K2=z['K']; uu=np.clip(np.rint(K2[0,0]*q[i,0]/q[i,2]+K2[0,2]).astype(int),0,D.shape[1]-1); vv=np.clip(np.rint(K2[1,1]*q[i,1]/q[i,2]+K2[1,2]).astype(int),0,D.shape[0]-1); vis=np.abs(D[vv,uu]-q[i,2])<.012
    o=np.zeros(len(v)); h=np.empty(len(i),np.float32)
    for a in range(0,len(i),30000): h[a:a+30000]=cv2.remap(H.astype(np.float32),u[i[a:a+30000]].astype(np.float32)[None],w[i[a:a+30000]].astype(np.float32)[None],cv2.INTER_LINEAR)[0]
    o[i]=h*vis*np.clip(cs[i]/.3,0,1)*S*amp; return o
if __name__=='__main__': cv2.imwrite('e.png',np.clip(128+hmap()*20000,0,255))
