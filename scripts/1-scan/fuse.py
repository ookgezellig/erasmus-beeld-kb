import numpy as np,cv2,os,sys,pycolmap as pc,time
cams,nb=np.load('cams.npy',allow_pickle=True); t0=time.time()
have=[i for i in range(len(cams)) if os.path.exists(f'd/{i:03d}.npz')]; Dm={};Nm={};Cm={}
for i in have:
    z=np.load(f'd/{i:03d}.npz'); R=cams[i][4]; Dm[i]=z['h'][...,0]; Cm[i]=z['c'].astype(np.float32); Nm[i]=(z['h'][...,1:]@R).astype(np.float16); Dm[i][Cm[i]>.55]=0
print('load',len(have),time.time()-t0,flush=True)
Pts=[];Ns=[];Ws=[]
C={i:-cams[i][4].T@cams[i][5] for i in have}
for i in have:
    n,W,H,K,R,t=cams[i]; y,x=np.where(Dm[i]>0); d=Dm[i][y,x]
    X=np.c_[(x-K[0,2])/K[0,0]*d,(y-K[1,2])/K[1,1]*d,d]; X=((X-t)@R).astype(np.float32); N=Nm[i][y,x].astype(np.float32)
    # partners: nearest viewpoints with overlapping direction
    o=[j for j in nb[i] if j in Dm]; e=sorted((j for j in have if j!=i and j not in o),key=lambda j:np.linalg.norm(C[j]-C[i]))[:10]; o=o+[j for j in e if R[2]@cams[j][4][2]>.4]
    cnt=np.zeros(len(X),np.int16); acc=X.copy(); an=N.copy(); far=np.zeros(len(X),bool); fv=np.zeros(len(X),np.int16)
    for j in o:
        _,W2,H2,K2,R2,t2=cams[j]; q=X@R2.T+t2; z=q[:,2]; z1=np.where(z>.05,z,1); u=np.rint(K2[0,0]*q[:,0]/z1+K2[0,2]).astype(int); v=np.rint(K2[1,1]*q[:,1]/z1+K2[1,2]).astype(int)
        ok=(z>.05)&(u>=0)&(v>=0)&(u<W2)&(v<H2); u[~ok]=0;v[~ok]=0; d2=Dm[j][v,u]; N2=Nm[j][v,u].astype(np.float32)
        g=ok&(d2>0)&(np.abs(d2-z)<.0045*z+.001)&((N2*N).sum(1)>.75)
        fv+=ok&(d2>z*1.03)&(Cm[j][v,u]<.2)
        Y=np.c_[(u-K2[0,2])/K2[0,0]*d2,(v-K2[1,2])/K2[1,1]*d2,d2]; Y=(Y-t2)@R2; g&=np.linalg.norm(Y-X,axis=1)<.012
        acc[g]+=Y[g];an[g]+=N2[g];cnt+=g
    k=(cnt>=2)&(fv<=cnt)&(np.hypot(X[:,0]-.055,X[:,1]+.045)<.75)&(X[:,2]>.05)&(X[:,2]<2.45)
    m=(cnt[k]+1)[:,None]; Pts.append(acc[k]/m); Ns.append(an[k]/np.linalg.norm(an[k],axis=1,keepdims=True)); Ws.append(cnt[k])
P=np.concatenate(Pts).astype(np.float32);N=np.concatenate(Ns).astype(np.float32);W=np.concatenate(Ws).astype(np.float32); print('pts',len(P),time.time()-t0,flush=True)
# voxel average
vs=float(sys.argv[1]) if len(sys.argv)>1 else .003
k=np.floor(P/vs).astype(np.int64)+2000; key=(k[:,0]*6000+k[:,1])*6000+k[:,2]
# keep normals from opposite sides apart
sg=(np.abs(N).argmax(1)*2+(N[np.arange(len(N)),np.abs(N).argmax(1)]>0)); 
u,inv=np.unique(key,return_inverse=True); w=W
B=lambda a:np.bincount(inv,a*w,len(u))
sw=np.bincount(inv,w,len(u)); n_=np.bincount(inv,None,len(u)); p=np.stack([B(P[:,a]) for a in range(3)],1)/sw[:,None]; q=np.stack([B(N[:,a]) for a in range(3)],1); l=np.linalg.norm(q,axis=1); good=(l/sw>.6)&(n_>=int(sys.argv[2]) if len(sys.argv)>2 else 3); p=p[good];q=q[good]/l[good][:,None]
from scipy.spatial import cKDTree
d=cKDTree(p).query(p,k=9)[0][:,8]; g=d<vs*4; p=p[g];q=q[g]; print('voxels',len(p),time.time()-t0)
np.savez('cloud.npz',p=p,n=q)
