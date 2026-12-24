import numpy as np
from scipy.optimize import least_squares
from fin import *
z=np.load('fin5.npz'); v=z['v']; R=np.load('reg.npz'); q=np.load('h0.npz')['P']; m=(R['zuil']>.9)
def fit(z0,z1,p0=(22,10.5,11,.0)):
    k=m&(q[:,2]>z0)&(q[:,2]<z1); p=q[k][:, :2]; p=p[::max(1,len(p)//8000)]
    def r(a):
        d=p-a[:2]; th=a[3]+np.arange(8)*np.pi/4; D=d[:,0:1]*np.cos(th)+d[:,1:2]*np.sin(th); return D.max(1)-a[2]
    best=min((least_squares(r,(p0[0],p0[1],p0[2],t),loss='soft_l1',f_scale=.15) for t in(0,.2,.4,.6)),key=lambda s:s.cost); return best.x,np.sqrt(np.mean(np.minimum(best.fun**2,1)))
if __name__=='__main__':
    for a,b in((41,45),(45,50),(50,58),(60,66),(66,72),(72,79),(80.5,82),(82,84),(84.5,86.5),(37,39),(34,36),(31,33),(26,29)): x,e=fit(a,b); print(a,b,x.round(3),np.degrees(x[3]).round(1)%45,round(float(e),3))
