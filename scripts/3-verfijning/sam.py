# samenvoegen: scanlichaam (voxels) + zuil + boek + vinger + knoop
import sys,numpy as np,manifold3d as mf,time
from fin import toM,arr,stl
from vox2 import run
import zuil,boek
src,out,hb,hk=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); t=time.time()
z=np.load(src); v=z['v'].astype(float); f=z['f']; RZg=np.load('s2_in.npz')['zuil'] if len(sys.argv)<6 else np.load(sys.argv[5])
V_,K_=zuil.profiel(); zz=v[:,2]; a=np.where(zz<zuil.Z0,np.interp(zz,*np.array(V_).T),np.where(zz>=zuil.Z1,np.interp(zz,*np.array(K_).T),zuil.AF)); a=np.where(zz>85.9,99,a)-.75
th=zuil.OT+np.arange(8)*np.pi/4; d=((v[:,0]-zuil.OX)[:,None]*np.cos(th)+(v[:,1]-zuil.OY)[:,None]*np.sin(th)).max(1); fac=np.minimum(1,a/np.maximum(d,1e-6)); m=np.clip(RZg*1.6,0,1); fac=1+(fac-1)*m; v[:,0]=zuil.OX+(v[:,0]-zuil.OX)*fac; v[:,1]=zuil.OY+(v[:,1]-zuil.OY)*fac; BK=np.load('s2_in.npz')['boek']; v=boek.duik(v,BK); np.savez('/tmp/sam_in.npz',v=v.astype(np.float32),f=f)
import os
def vx(nm,h,lo,hi):
    c=f'/tmp/vox_{src[:-4]}_{nm}.npz'
    if not os.path.exists(c): run('/tmp/sam_in.npz','/tmp/t_'+nm+'.stl',h,lo=lo,hi=hi); os.replace('/tmp/t_'+nm+'.npz',c)
    q=np.load(c); return toM(q['v'],q['f'])
A=vx('b',hb,(-40,-32,23.3),(40,32,166.2)); B=vx('k',hk,(-37,-27,165.6),(29,24,201.5))
A=A.trim_by_plane((0,0,-1),-165.95); B=B.trim_by_plane((0,0,1),165.85); M=A+B; print('lichaam',M.num_tri(),time.time()-t,flush=True)
Z=zuil.bouw(); bk=boek.boek(); vi=boek.vinger(); M=M-boek.snij(); M=M+Z+bk+vi
top=max(v[(np.hypot(v[:,0]+3.3,v[:,1]+6.8)<1.5)&(zz>195)][:,2]); M+=mf.Manifold.sphere(1.25,48).scale([1,1,.62]).translate([-3.3,-6.8,top-.35])
M=M.trim_by_plane((0,0,1),23.45); D=M.decompose(); M=max(D,key=lambda q:q.volume()); v,f=arr(M)
from apply import lap
w=np.clip((.9-np.abs(v[:,2]-165.9))/.5,0,1)[:,None]   # naad tussen de twee voxelroosters wegstrijken
for _ in range(4): v=v*(1-w)+lap(v,f.astype(np.int64),4,v)*w
print(out,len(D),len(f),M.volume(),M.genus(),M.bounding_box(),time.time()-t); np.savez(out,v=v.astype(np.float32),f=f.astype(np.int32)); stl(out[:-4]+'.stl',v,f)
