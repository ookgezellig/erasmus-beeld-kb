import sys,time
from apply import *
import eyes
fa,am,ea,out=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
z=np.load('det2.npz'); v,f=z['v'].astype(float),z['f'].astype(np.int64); v,f=subdiv(v,f); n=normals(v,f)
if not __import__('os').path.exists('h2c.npy'):
    h,B=collect(v,n,'dt2/*.npz'); h=lap(v,f,2,h); cov=lap(v,f,60,(B>1e-7).astype(np.float32)); h=h*np.clip(cov*2-1,0,1); s2=lap(v,f,120,h*h); h=h*s2/(s2+.05**2); np.save('h2c.npy',h.astype(np.float32))
h=np.load('h2c.npy'); nn=lap(v,f,20,n); nn/=np.linalg.norm(nn,axis=1,keepdims=True)
c=(np.array([.045,-.155,2.13])@RZ.T-[CX,CY,0])*S; fr=(np.array([.02,-.30,2.12])@RZ.T-[CX,CY,0])*S-c; fr/=np.linalg.norm(fr); d=np.linalg.norm(v-c,axis=1); w=np.clip((9.5-d)/3,0,1)*np.clip(((v-c)@fr+4)/3,0,1)*np.clip((189-v[:,2])/1.5,0,1); print('gezicht punten',(w>.5).sum(),c)
a=am*(1-w)+fa*w; e=eyes.add(v,lap(v,f,30,n),ea); foot=np.clip((v[:,2]-24.2)/.6,0,1); v2=v+nn*(h*a*foot+e)[:,None]
for _ in range(2): v2=lap(v2,f,1,v2); v2=v2+1.06*(v2-lap(v2,f,1,v2))
np.savez(out,v=v2.astype(np.float32),f=f.astype(np.int32))
