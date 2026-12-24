from stages import *; import os
os.makedirs('f',exist_ok=True)
for i in (7,):
    s=get(i)
    for k in range(72):
        p=f'f/s{i}_{k:03d}.jpg'
        if not os.path.exists(p): cv2.imwrite(p,shot(s,-18+k*5,ao=6,ss=1.35)[...,::-1],[1,94])
    print('stadium',i,flush=True)
