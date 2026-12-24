import pycolmap as pc,numpy as np,cv2
r=max((pc.Reconstruction(f'sparse/{k}') for k in __import__('os').listdir('sparse')),key=lambda r:r.num_reg_images()); print(r.summary())
r.write('best') if __import__('os').makedirs('best',exist_ok=True) is None else 0
for c in r.cameras.values(): print(c.camera_id,c.model_name,c.params.round(3),end='; ')
P=np.array([p.xyz for p in r.points3D.values()]); T=np.array([p.track.length() for p in r.points3D.values()]); E=np.array([p.error for p in r.points3D.values()])
C={i.name:i.projection_center() for i in r.images.values() if i.has_pose}
R={i.name:i.cam_from_world().rotation.matrix() for i in r.images.values() if i.has_pose}
g=P[(T>=3)&(E<1.5)]
# rough up: mean image-up of video frames
up=np.mean([-R[n][1] for n in R if n[0]=='v'],0); up/=np.linalg.norm(up); print('\nup',up)
# focus point
A=np.zeros((3,3));b=np.zeros(3)
for n in C:
    d=R[n][2]; M=np.eye(3)-np.outer(d,d); A+=M;b+=M@C[n]
f=np.linalg.solve(A,b); D=np.median([np.linalg.norm(C[n]-f) for n in C]); print('focus',f,'dist',D)
q=g[np.linalg.norm(g-f,axis=1)<2.5*D]
# floor plane ransac with normal within 25deg of up
best=(0,);rng=np.random.default_rng(0)
for _ in range(4000):
    a=q[rng.choice(len(q),3,0)]; n=np.cross(a[1]-a[0],a[2]-a[0]); L=np.linalg.norm(n)
    if L<1e-9: continue
    n/=L; n*=np.sign(n@up)
    if n@up<.85: continue
    s=(np.abs((q-a[0])@n)<.006*D).sum()
    if s>best[0]: best=(s,n,a[0]@n)
s,n,o=best; I=np.abs(q@n-o)<.006*D; c=q[I].mean(0); u,sv,vt=np.linalg.svd(q[I]-c,full_matrices=0); n=vt[2]*np.sign(vt[2]@up); print('plane',s,n,'n.up',n@up)
h=(q-c)@n; print('heights pct',np.percentile(h,[1,5,25,50,75,95,99])/D, 'cams h',np.percentile([(C[k]-c)@n for k in C],[0,50,100])/D)
np.savez('geo.npz',n=n,c=c,f=f,D=D)
x=np.cross([0,1,0] if abs(n[1])<.9 else [1,0,0],n); x/=np.linalg.norm(x); y=np.cross(n,x)
im=np.zeros((1000,2000,3),np.uint8)
L=(q-f)
for (a,bb,ox) in((x,y,0),(x,n,1000)):
    X=(L@a/D*300+500).astype(int); Y=(500-L@bb/D*300).astype(int); k=(X>=0)&(X<1000)&(Y>=0)&(Y<1000); im[Y[k],X[k]+ox]=200
    for m in C:
        X,Y=int((C[m]-f)@a/D*300+500),int(500-(C[m]-f)@bb/D*300)
        if 0<X<1000 and 0<Y<1000: cv2.circle(im,(X+ox,Y),3,(0,0,255) if m[0]=='p' else (0,255,0),-1); 
        if m[0]=='p': cv2.putText(im,m[2:4],(X+ox,Y),0,.5,(0,200,255))
cv2.imwrite('top.png',im)
