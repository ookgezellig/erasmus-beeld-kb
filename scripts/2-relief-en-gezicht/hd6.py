import numpy as np,cv2,ctypes as ct,sys,os,time,pickle
from multiprocessing import Pool
OUT=sys.argv[1];MESH=sys.argv[2];RES=float(sys.argv[3]); names=sys.argv[4].split(','); os.makedirs(OUT,exist_ok=True)
B0=np.array([-.22,-.40,1.70]);B1=np.array([.42,.26,2.39]); ctr=np.array([.1,-.08,2.05])
L=ct.CDLL('./mvs2.so'); fp=ct.POINTER(ct.c_float); ip=ct.POINTER(ct.c_int)
fs=pickle.load(open('fine3.pkl','rb')); m4=pickle.load(open('m6.pkl','rb'))
def sc(c):
    n,W,H,K,R,t,I,res=c; q=min(1.,RES/res)
    if q<1: I=cv2.resize(I,None,fx=q,fy=q,interpolation=cv2.INTER_AREA); K=K.copy(); K[0,0]*=q;K[1,1]*=q;K[0,2]=(K[0,2]+.5)*q-.5;K[1,2]=(K[1,2]+.5)*q-.5
    return (n,I.shape[1],I.shape[0],K,R,t,I,res*q)
sel=[sc(c) for c in fs]; nm=[c[0] for c in sel]; C=np.array([-np.linalg.inv(c[4])@c[5] for c in sel])
def nbr(i):
    d={}
    for (a,b),v in m4.items():
        if a==nm[i]: d[b]=len(v[0])
        if b==nm[i]: d[a]=len(v[0])
    o=[]
    for j in sorted(d,key=lambda j:-d[j]*(.5+min(1,abs(1)))):
        jj=nm.index(j)
        if d[j]>60 and np.linalg.norm(C[jj]-C[i])>.05 and all(np.linalg.norm(C[jj]-C[q])>.05 for q in o): o.append(jj)
    return o[:7]
def one(i):
    p=f'{OUT}/{nm[i][:-4].replace("/","_")}.npz'
    if os.path.exists(p): return
    import open3d as o3d
    S=o3d.t.geometry.RaycastingScene(nthreads=1); S.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(o3d.io.read_triangle_mesh(MESH)))
    n,W,H,K,R,t,I,res=sel[i]; s=nbr(i); t0=time.time(); y,x=np.mgrid[0:H,0:W]; d=np.stack([(x-K[0,2])/K[0,0],(y-K[1,2])/K[1,1],np.ones((H,W))],-1)@R; o=np.broadcast_to(C[i],d.shape)
    D=S.cast_rays(o3d.core.Tensor(np.concatenate([o,d],-1).astype(np.float32)),nthreads=1)['t_hit'].numpy(); hit=np.isfinite(D); D=np.where(hit,D,0).astype(np.float32); X=o+d*D[...,None]
    m=(hit&((X>B0)&(X<B1)).all(-1)).astype(np.uint8); kr=np.ones((31,31),np.uint8); D=np.where(m>0,D,cv2.dilate(np.where(m>0,D,0),kr)).astype(np.float32); m=(cv2.dilate(m,kr)&(I<252)).astype(np.uint8)
    A=np.array([sel[q][3]@sel[q][4]@R.T for q in s],np.float32); B=np.array([sel[q][3]@(sel[q][5]-sel[q][4]@R.T@t) for q in s],np.float32); P=lambda a:a.ctypes.data_as(fp); J=[sel[q][6].astype(np.float32).copy() for q in s]; II=I.astype(np.float32).copy()
    out=np.zeros((H,W,4),np.float32);c=np.zeros((H,W),np.float32)
    L.run(W,H,P(II),ct.c_float(K[0,0]),ct.c_float(K[0,2]),ct.c_float(K[1,2]),len(s),(fp*len(s))(*[P(a) for a in J]),np.array([a.shape[1] for a in J],np.int32).ctypes.data_as(ip),np.array([a.shape[0] for a in J],np.int32).ctypes.data_as(ip),P(A),P(B),m.ctypes.data_as(ct.c_char_p),P(D),P(out),P(c),5,i+1,int(sys.argv[5]) if len(sys.argv)>5 else 1,min(3,max(1,len(s)-1)),ct.c_float(0))
    np.savez(p,h=out,c=c.astype(np.float16)); print(n,(W,H),round(res),[nm[q] for q in s],round(time.time()-t0),(c[m>0]<.25).mean().round(2),flush=True)
if __name__=='__main__':
    with Pool(2) as p: p.map(one,[nm.index('p/%s.jpg'%q) for q in names],1)
