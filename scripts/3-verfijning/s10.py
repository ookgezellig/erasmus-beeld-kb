import sys,os; sys.path.insert(0,'/home/claude/rr'); os.chdir('/home/claude/rr')
from stages import *
import cv2,numpy as np,trimesh,R,inspect
t=inspect.getsource(R.render).replace("n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; n*=","n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; n0=t['primitive_normals'].numpy()[hit].astype(float); n=np.where(np.abs((n*n0).sum(1))[:,None]<.86,n0,n); n*="); exec(t,R.__dict__)
src,out=sys.argv[1:3]; z=np.load(src); m=trimesh.Trimesh(z['v'],z['f'],process=False); s=Sc([(m,SAND,1)]+plinths()); g=lambda a:np.asarray(a)[...,:3]
A=np.hstack([g(shot(s,a,W=560,H=840)) for a in (0,45,120,180,225,300)]); B=np.hstack([g(shot(s,a,c=(-3,-3,177),span=56,W=840,H=700)) for a in (-15,60,200,-75)]); import imageio; h=[A,B]; w=max(x.shape[1] for x in h); imageio.imwrite(out,np.vstack([np.pad(x,((0,0),(0,w-x.shape[1]),(0,0)),constant_values=255) for x in h]).astype(np.uint8))
