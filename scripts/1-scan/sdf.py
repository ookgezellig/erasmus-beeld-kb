import numpy as np,open3d as o3d,sys,trimesh,time
from scipy import ndimage as nd
from skimage import measure
from fin import stl
def sdfgrid(path,h,lo=(-40,-32,23.3),hi=(40,32,202)):
    t=trimesh.load(path); s=o3d.t.geometry.RaycastingScene(); s.add_triangles(o3d.core.Tensor(np.asarray(t.vertices),dtype=o3d.core.float32),o3d.core.Tensor(np.asarray(t.faces),dtype=o3d.core.uint32))
    ax=[np.arange(a,b,h,dtype=np.float32) for a,b in zip(lo,hi)]; H=1.; cx=[np.arange(a-H,b+2*H,H,dtype=np.float32) for a,b in zip(lo,hi)]
    q=lambda P:s.compute_signed_distance(o3d.core.Tensor(P.astype(np.float32))).numpy()
    C=q(np.stack(np.meshgrid(*cx,indexing='ij'),-1)); D=np.empty([len(a) for a in ax],np.float32); lim=6*h
    from scipy.ndimage import map_coordinates
    Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i,x in enumerate(ax[0]):
        d=map_coordinates(C,[np.full(Y.shape,(x-cx[0][0])/H),(Y-cx[1][0])/H,(Z-cx[2][0])/H],order=1); m=np.abs(d)<lim+.9; 
        if m.any(): d[m]=q(np.stack([np.full(m.sum(),x),Y[m],Z[m]],-1))
        D[i]=d
    return np.clip(D,-lim,lim),ax
def smooth(D,ax,h,wfun):
    """mengt licht en sterk vervaagde versies volgens de plaatselijke ruis"""
    M=nd.median_filter(D,size=3); a=nd.gaussian_filter(M,.30/h); b=nd.gaussian_filter(nd.median_filter(M,size=5),.75/h)
    X,Y,Z=np.meshgrid(*ax,indexing='ij',sparse=True); w=wfun(X,Y,Z,b); return a*(1-w)+b*w
def mesh(D,ax,h):
    D=np.pad(D,1,constant_values=6*h); v,f,_,_=measure.marching_cubes(D,0,spacing=(h,)*3); v=v-h+np.array([a[0] for a in ax]); return v,f[:,::-1] if False else f
