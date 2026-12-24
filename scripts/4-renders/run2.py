from stages import *; import os
s=get(7)
# hoofd acht kanten, voor en na
V=[(-5,8),(-5,-12),(40,5),(-75,5),(80,5),(178,5),(-140,5),(0,60)]
for nm,i in(('voor',6),('na',7)):
    q=s if i==7 else get(6)
    T=[shot(q,a,el=e,c=(-3,-6,178),span=58,W=700,H=700,ao=14,ss=1.6) for a,e in V]
    cv2.imwrite(f'out/hoofd_{nm}.png',np.vstack([np.hstack(T[:4]),np.hstack(T[4:])])[...,::-1])
def pr(f): m=trimesh.load(f); return Sc([(m,SAND,0)]),m.bounds
O='/mnt/user-data/outputs/Erasmus - '
for nm,f in(('buste','buste.stl'),('schildje','heel beeld met KB-schildje.stl')):
    q,b=pr(O+f); h=b[1][2]; c=(0,0,h/2)
    cv2.imwrite(f'out/{nm}.png',np.hstack([shot(q,a,el=8,c=c,span=h*1.2,W=800,H=1000 if nm=='buste' else 1200,ao=14,ss=1.6) for a in(-20,160)])[...,::-1])
    for k in range(72): cv2.imwrite(f'f/{nm}_{k:03d}.jpg',shot(q,-18+k*5,el=8,c=c,span=h*1.2,W=640,H=800 if nm=='buste' else 960,ao=6,ss=1.35)[...,::-1],[1,94])
    print(nm,flush=True)
os.makedirs('hq',exist_ok=True)
for k in range(150):
    p=f'hq/{k:03d}.jpg'
    if not os.path.exists(p): cv2.imwrite(p,shot(s,-18+k*2.4,W=960,H=1280,ao=8,ss=1.4)[...,::-1],[1,95])
print('hq klaar',flush=True)
