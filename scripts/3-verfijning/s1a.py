import numpy as np,time,trimesh
from g import G
z=np.load('fin5.npz'); v,f=z['v'],z['f'].astype(np.int64); q=np.load('h0.npz'); d=-q['d']; t=time.time()   # + = naar buiten
g=G(v,f); print('graaf',time.time()-t,g.el)
h=g.sig(d,.25); e1,coh,m=g.tensor(g.sig(d,.5),1.3); print(time.time()-t,np.percentile(coh,[5,25,50,75,95]))
h1=g.along(h,e1,2.5); e1,c2,m2=g.tensor(h1,1.6); h2=g.along(h1,e1,2.5); print(time.time()-t)
np.savez('h1.npz',h=h,h2=h2.astype(np.float32),coh=coh,c2=c2,m=m,m2=m2,e1=e1)
bs=trimesh.load('base1.stl',process=True)
