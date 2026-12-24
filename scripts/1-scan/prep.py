import pycolmap as pc,numpy as np,os,shutil,cv2,struct
r=pc.Reconstruction('best')
for i in list(r.images.values()):
    if i.has_pose and i.name=='p/21.jpg':
        try:r.deregister_frame(i.frame_id)
        except Exception as e:print(e)
print(r.num_reg_images()); os.makedirs('best2',exist_ok=True); r.write('best2')
G=np.load('geo.npz'); D=float(G['D']); f=G['f']
R={i.name:i.cam_from_world().rotation.matrix() for i in r.images.values() if i.has_pose}
up=np.mean([-R[n][1] for n in R if n[0]=='v'],0)
P=np.array([p.xyz for p in r.points3D.values() if p.track.length()>=3 and p.error<1.5])
q=P[np.linalg.norm(P-f,axis=1)<3*D]
# statue trunk tilt is seen in the plot; search planes over a wide cone among outer points
for (minv) in (.8,):
  rng=np.random.default_rng(1);best=(0,)
  rad=np.linalg.norm(q-f,axis=1); o=q[(rad>.9*D)]
  up0=up/np.linalg.norm(up)
  for _ in range(30000):
    a=o[rng.choice(len(o),3,0)]; n=np.cross(a[1]-a[0],a[2]-a[0]); L=np.linalg.norm(n)
    if L<.05*D*D: continue
    n/=L; n*=np.sign(n@up0)
    if n@up0<minv: continue
    h=(o-a[0])@n; s=(np.abs(h)<.012*D).sum()-1.0*(h<-.03*D).sum()
    if s>best[0]: best=(s,n,a[0])
s,n,a=best; I=np.abs((o-a)@n)<.012*D; c=o[I].mean(0); n2=np.linalg.svd(o[I]-c,full_matrices=0)[2][2]; n2*=np.sign(n2@n); print('floor',s,I.sum(),n2,n2@up0)
h=(q-c)@n2; hist,e=np.histogram(h/D,120,(-.2,1.6)); print([(round(e[k],3),int(hist[k])) for k in range(120) if hist[k]>60])
np.savez('geo2.npz',n=n2,c=c,f=f,D=D)
x=np.cross([1,0,0],n2);x/=np.linalg.norm(x);y=np.cross(n2,x)
L=q-c; im=np.zeros((900,1800),np.uint8)
for a_,b_,ox in((x,n2,0),(y,n2,900)):
    X=((q-f)@a_/D*350+450).astype(int);Y=(850-h/D*450).astype(int);k=(X>=0)&(X<900)&(Y>=0)&(Y<900);im[Y[k],X[k]+ox]=220
cv2.imwrite('up.png',im)
