import sys,numpy as np,time,open3d as o3d,trimesh
from scipy import ndimage as nd
from scipy.ndimage import map_coordinates
from skimage import measure
from fin import toM,arr,stl
def run(src,out,h,lo=(-40,-32,23.3),hi=(40,32,202),sm=.0):
    t0=time.time(); z=np.load(src); s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(z['v']),o3d.core.Tensor(z['f'].astype(np.uint32))); del z
    L=np.array([(-1,.13,.21),(-1,-.31,-.12),(-.23,-.11,1),(1,.17,.23),(.3,-1,.2),(.21,1,.33),(.9,-.33,-.2)],np.float32)
    def q(P):
        # teken: links van de zuil stralen die er niet doorheen gaan, rechts meer stemmen
        sh=P.shape[:-1]; P=P.reshape(-1,3).astype(np.float32); d=s.compute_distance(o3d.core.Tensor(P)).numpy(); vt=np.zeros(len(P),np.int8); r=P[:,0]>8
        for i,l in enumerate(L):
            k=slice(None) if i<3 else np.where(r)[0]; p=P[k]
            if len(p): vt[k]+=np.where(s.count_intersections(o3d.core.Tensor(np.concatenate([p,np.broadcast_to(l,p.shape)],1))).numpy()%2==1,1,-1).astype(np.int8)
        return np.where(vt>0,-d,d).reshape(sh)
    H=1.; cx=[np.arange(a-H,b+2*H,H,dtype=np.float32) for a,b in zip(lo,hi)]; G=np.stack(np.meshgrid(*cx,indexing='ij'),-1); C=np.stack([q(g) for g in G]); del G; ax=[np.arange(a,b,h,dtype=np.float32) for a,b in zip(lo,hi)]
    D=np.empty([len(a) for a in ax],np.float32); lim=3*h; Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i,x in enumerate(ax[0]):
        d=map_coordinates(C,[np.full(Y.shape,(x-cx[0][0])/H),(Y-cx[1][0])/H,(Z-cx[2][0])/H],order=1); k=np.abs(d)<lim+.9
        if k.any(): d[k]=q(np.stack([np.full(k.sum(),x),Y[k],Z[k]],-1))
        D[i]=np.clip(d,-lim,lim)
    print(D.shape,round(time.time()-t0),flush=True); D=nd.median_filter(D,size=3)
    if sm: D=nd.gaussian_filter(D,sm/h)
    for a in range(3): 
        sl=[slice(None)]*3
        for e in(0,-1): sl[a]=e; D[tuple(sl)]=lim
    v,f,_,_=measure.marching_cubes(D,0,spacing=(h,)*3); del D; v=v+np.array([a[0] for a in ax]); t=trimesh.Trimesh(v,f,process=False)
    if t.volume<0: f=f[:,[0,2,1]]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    n=len(v); _,lb=cc(coo_matrix((np.ones(len(f)*2,np.int8),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n)),directed=False); k=np.bincount(lb).argmax(); keep=lb==k; ix=np.cumsum(keep)-1; f=ix[f[keep[f[:,0]]]]; v=v[keep]; p=trimesh.Trimesh(v,f,process=False); print(out,len(p.faces),'dicht',p.is_watertight,round(p.volume),round(time.time()-t0),flush=True); stl(out,np.asarray(p.vertices),np.asarray(p.faces)); np.savez(out[:-4]+'.npz',v=np.asarray(p.vertices,np.float32),f=np.asarray(p.faces,np.int32)); return p
if __name__=='__main__': run(sys.argv[1],sys.argv[2],float(sys.argv[3]),sm=float(sys.argv[4]) if len(sys.argv)>4 else 0)
