from mir import *
f=lambda a:np.array([-np.cos(np.radians(a)),-np.sin(np.radians(a)),0])
import cv2
def ev(x,full=False):
    m,o=pl(x); s=(q-c0)@m-o; r=q-2*s[:,None]*m; rn=nq-2*(nq@m)[:,None]*m; d,j=T.query(r); e=((r-T.data[j])*N[j]).sum(1); bad=(d>.02)|((rn*N[j]).sum(1)<.5); return np.where(bad,.008,np.minimum(np.abs(e),.008)).mean()
best=(9,)
fd=f(118); k=(p[:,2]>1.94)&(p[:,2]<2.14)&(((p-[.1,-.1,0])@fd)>.03)&(np.hypot(p[:,0]-.1,p[:,1]+.1)<.2); print(k.sum())
P=p[k];N=n[k];T=cKDTree(P);q=P[::25];nq=n[k][::25]
from scipy.optimize import minimize
for a in range(10,56,4):
    for e in(-6,0,6):
        for o in np.arange(-.05,.051,.01):
            v=ev((np.radians(a),np.radians(e),o)); 
            if v<best[0]: best=(v,(np.radians(a),np.radians(e),o))
print(best[0],np.degrees(best[1][:2]),best[1][2])
r=minimize(ev,best[1],method='Nelder-Mead',options=dict(initial_simplex=np.array(best[1])+np.array([[0,0,0],[.05,0,0],[0,.05,0],[0,0,.006]]),xatol=1e-4,fatol=1e-7)); print(r.fun,np.degrees(r.x[:2]),r.x[2]); m,o=pl(r.x); np.savez('mirror.npz',m=m,o=o,c=c0)
