# muts: naden en rand als ruimtelijke lijnen, overgetrokken uit de foto's
import numpy as np,open3d as o3d
from rf import *
RAND={15:[(705,680),(730,640),(780,612),(850,600),(950,600),(1010,615),(1060,640),(1095,665)],18:[(895,785),(950,768),(1008,748),(1026,758),(1090,725),(1165,692),(1156,664),(1200,635),(1265,590)],21:[(620,1030),(700,1068),(780,1097),(850,1120),(900,1122),(965,1122),(967,1146),(1050,1145)],17:[(705,800),(750,870),(800,915),(900,980),(1000,1030),(1050,1042)],19:[(580,1135),(650,1110),(740,1100),(840,1085),(950,1100),(1040,1140)]}
NAAD={'voor':(15,[(798,400),(805,450),(813,500),(822,560),(832,608)]),'voor2':(17,[(1120,553),(1000,575),(880,598),(810,612),(775,650),(762,700),(765,750),(770,800),(768,865)]),'rechts':(18,[(935,392),(975,455),(1000,510),(1030,570),(1065,635),(1100,712)]),'rechts2':(21,[(1010,505),(1085,600),(1160,710),(1215,810),(1250,890),(1252,960)]),'links':(17,[(1190,570),(1235,650),(1275,740),(1310,830),(1318,900)]),'achter':(21,[(970,465),(850,497),(700,548),(580,592)]),'achter2':(19,[(718,1010),(716,1050),(716,1092)])}
def pix3d(m,cam,p):
    p=np.array(p,float); K,R,t,_=cam; d=np.stack([(p[:,0]-K[0,2])/K[0,0],(p[:,1]-K[1,2])/K[1,1],np.ones(len(p))],-1)@R; C=-R.T@t; h=m.s.cast_rays(o3d.core.Tensor(np.concatenate([np.broadcast_to(C,d.shape),d],-1).astype(np.float32)))['t_hit'].numpy(); return w2m(C+d*h[:,None])
def dicht(p,n=40):
    p=np.array(p,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; q=np.linspace(0,s[-1],n); return np.stack([np.interp(q,s,p[:,i]) for i in range(p.shape[1])],1)
if __name__=='__main__':
    from cm import ld
    b=ld('base1.stl'); c=loadc(); C0=np.array([-3.3,-4.5]); 
    for i,l in RAND.items(): X=pix3d(b,c[i],l); print('rand',i,[(int(np.degrees(np.arctan2(x[0]-C0[0],-(x[1]-C0[1])))),round(float(x[2]),1),round(float(np.hypot(*(x[:2]-C0))),1)) for x in X])
    for k,(i,l) in NAAD.items(): X=pix3d(b,c[i],l); print(k,i,[(int(np.degrees(np.arctan2(x[0]-C0[0],-(x[1]-C0[1])))),round(float(x[2]),1),round(float(np.hypot(*(x[:2]-C0))),1)) for x in X])
