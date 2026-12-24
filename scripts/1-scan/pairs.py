import pycolmap as pc,os,time
v=sorted(os.listdir('all/v')); p=sorted(os.listdir('all/p')); P=set()
for i in range(len(v)):
    for d in(1,2,3,4,6,9,13):
        if i+d<len(v): P.add((f'v/{v[i]}',f'v/{v[i+d]}'))
for i in range(0,len(v),4):
    for j in range(i+16,len(v),4): P.add((f'v/{v[i]}',f'v/{v[j]}'))
for a in p:
    for j in range(0,len(v),3): P.add((f'v/{v[j]}',f'p/{a}'))
for i,a in enumerate(p):
    for b in p[i+1:]: P.add((f'p/{a}',f'p/{b}'))
open('pairs.txt','w').write('\n'.join(' '.join(x) for x in sorted(P))); print(len(P),flush=True)
t=time.time(); m=pc.FeatureMatchingOptions(); m.use_gpu=False; m.max_num_matches=6000
q=pc.ImportedPairingOptions(); q.match_list_path='pairs.txt'
pc.match_image_pairs('db.db',matching_options=m,pairing_options=q); print('match',time.time()-t,flush=True)
