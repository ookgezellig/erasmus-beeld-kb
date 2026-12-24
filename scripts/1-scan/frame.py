import numpy as np
z=np.load('c1.npz');p,n=z['p'],z['n']
def fit(th):
    a=np.radians(th); R=np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]]); return R
best=None
k=(p[:,2]>.165)&(p[:,2]<.262)&(np.abs(n[:,2])<.15)
for th in np.arange(46,54,.1):
    N=n[k]@fit(th).T; s=(np.abs(N[:,:2]).max(1)>.985).sum(); best=max(best or (0,0),(s,th))
print(best); th=best[1]; R=fit(th); Q=p@R.T; N=n@R.T
for z0,z1,nm in((.165,.262,'steen'),(.01,.145,'sokkel')):
    k=(p[:,2]>z0)&(p[:,2]<z1)
    for a,s in((0,1),(0,-1),(1,1),(1,-1)):
        g=k&(N[:,a]*s>.95); v=Q[g,a]
        if g.sum()<30: print(nm,a,s,'weinig',g.sum()); continue
        h,e=np.histogram(v,bins=np.arange(-.9,.9,.004)); i=h.argmax(); m=np.abs(v-e[i])<.012; print(nm,'xy'[a],s,g.sum(),round(np.median(v[m]),4),m.sum())
for lo,hi in((.12,.18),(.24,.30)):
    g=(N[:,2]>.97)&(p[:,2]>lo)&(p[:,2]<hi); print('top',np.median(p[g][:,2]), g.sum())
print('zmax',np.percentile(p[(np.abs(p[:,2]-2.3)<.1)][:,2],[90,99,99.9]))
