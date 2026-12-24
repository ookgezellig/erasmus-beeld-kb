# gezicht: fijn plaatselijk raster, relief uit de twee scherpste foto's van voren, in rondes
import numpy as np,cv2,pickle,trimesh,open3d as o3d,sys
import detail as Q
from apply import normals,lap,subdiv
from fin import RZ,CX,CY,S
fs={c[0]:c for c in pickle.load(open('fine3.pkl','rb'))}
z=np.load('fin20.npz'); d2=np.load('det2.npz')
# basis: ronde 1 in het gezicht (rustiger dan ronde 2)
v,f=d2['v'].astype(float),d2['f']
c=(np.array([.045,-.155,2.14])@RZ.T-[CX,CY,0])*S; print('centrum',c)
k=np.linalg.norm(v-c,axis=1)<17; ff=f[k[f].all(1)]; u,i=np.unique(ff,return_inverse=True); v=v[u]; f=i.reshape(-1,3)
v,f=subdiv(v,f); print(len(v),len(f))
back=lambda v:((v/S+[CX,CY,0])@RZ)
o3=o3d.core
