from stages import *; import os
s=get(8)
# hoofd acht kanten, voor en na
V=[(-5,8),(-5,-12),(40,5),(-75,5),(80,5),(178,5),(-140,5),(0,60)]
for nm,i in(('na',8),):
    q=s if i==8 else get(6)
    T=[shot(q,a,el=e,c=(-3,-6,178),span=58,W=700,H=700,ao=14,ss=1.6) for a,e in V]
    cv2.imwrite(f'out/hoofd_{nm}.png',np.vstack([np.hstack(T[:4]),np.hstack(T[4:])])[...,::-1])
def pr(f): m=trimesh.load(f); return Sc([(m,SAND,0)]),m.bounds
O='3d-modellen/printen/'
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

D='/home/claude/erasmus-beeld-kb/delen/'
cv2.imwrite(D+'01-erasmus-heel-beeld.jpg',shot(s,-18,W=1500,H=2000,ao=24,ss=1.5)[...,::-1],[1,92])
cv2.imwrite(D+'02-erasmus-rondom.jpg',np.hstack([shot(s,a,W=800,H=1200,ao=16,ss=1.5) for a in(-10,80,180,-80)])[...,::-1],[1,92])
cv2.imwrite(D+'03-erasmus-hoofd.jpg',shot(s,-12,el=0,c=(-3,-6,172),span=72,W=1600,H=1600,ao=24,ss=1.4)[...,::-1],[1,92])
print('delen klaar',flush=True)
