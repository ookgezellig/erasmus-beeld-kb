import numpy as np,cv2,ctypes as ct,sys,os,time
from multiprocessing import Pool
from scipy.spatial import cKDTree
L=ct.CDLL('./mvs.so'); cams,nb=np.load('cams.npy',allow_pickle=True); S=np.load('S.npy').astype(np.float32); fp=ct.POINTER(ct.c_float)
I=[cv2.imread(f'u/{i:03d}.png',0).astype(np.float32) for i in range(len(cams))]
def init(i):
    n,W,H,K,R,t=cams[i]; X=S@R.T+t; z=X[:,2]; ok=z>.08; u=K[0,0]*X[:,0]/np.where(ok,z,1)+K[0,2]; v=K[1,1]*X[:,1]/np.where(ok,z,1)+K[1,2]
    ok&=(u>0)&(v>0)&(u<W)&(v<H); u,v,z=u[ok],v[ok],z[ok]; b=20; gz=np.full((H//b+3,W//b+3),9e9); np.minimum.at(gz,((v//b).astype(int)+1,(u//b).astype(int)+1),z)
    gz=cv2.erode(gz.astype(np.float32),np.ones((3,3))); k=z<gz[(v//b).astype(int)+1,(u//b).astype(int)+1]+.16; u,v,z=u[k],v[k],z[k]
    T=cKDTree(np.c_[u,v]); yy,xx=np.mgrid[0:H:2,0:W:2]; d,j=T.query(np.c_[xx.ravel(),yy.ravel()],k=3); d0=np.median(z[j],1).reshape(yy.shape).astype(np.float32)
    f=K[0,0]; m=(d[:,0]<.05*f/d0.ravel()).reshape(yy.shape).astype(np.uint8)
    return cv2.resize(d0,(W,H),interpolation=cv2.INTER_NEAREST),cv2.resize(m,(W,H),interpolation=cv2.INTER_NEAREST)
def one(i,ret=False):
    p=f'd/{i:03d}.npz'
    if os.path.exists(p) and not ret: return
    if len(nb[i])<3: return
    t0=time.time(); n,W,H,K,R,t=cams[i]; d0,m=init(i); s=nb[i][:6]
    m[I[i]>250]=0
    A=[];B=[]
    for q in s:
        _,_,_,K2,R2,t2=cams[q]; Rr=R2@R.T; A.append(K2@Rr); B.append(K2@(t2-Rr@t))
    A=np.array(A,np.float32);B=np.array(B,np.float32); si=(fp*len(s))(*[I[q].ctypes.data_as(fp) for q in s]); sw=np.array([cams[q][1] for q in s],np.int32); sh=np.array([cams[q][2] for q in s],np.int32)
    out=np.zeros((H,W,4),np.float32);c=np.zeros((H,W),np.float32); ip=ct.POINTER(ct.c_int); P=lambda a:a.ctypes.data_as(fp)
    L.run(W,H,P(I[i]),ct.c_float(K[0,0]),ct.c_float(K[0,2]),ct.c_float(K[1,2]),len(s),si,sw.ctypes.data_as(ip),sh.ctypes.data_as(ip),P(A),P(B),m.ctypes.data_as(ct.c_char_p),P(d0),P(out),P(c),3,i+1,1,3,ct.c_float(0))
    np.savez(p,h=out.astype(np.float32),c=c.astype(np.float16)); print(i,n,round(time.time()-t0,1),int(m.sum()),(c[m>0]<.25).mean().round(2),flush=True)
if __name__=='__main__':
    os.makedirs('d',exist_ok=True)
    if len(sys.argv)>1: [one(int(a),True) for a in sys.argv[1:]]
    else:
        with Pool(2) as p: p.map(one,[i for i in range(len(cams)) if cams[i][0][0]=="p"]+[i for i in range(len(cams)) if cams[i][0][0]=="v"][::2]+list(range(len(cams))),1)
        print('DONE')
