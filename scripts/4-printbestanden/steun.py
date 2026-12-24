import sys,re,numpy as np,trimesh,subprocess
from scipy.spatial import cKDTree
stl,s,dz=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
subprocess.run(['prusa-slicer','--export-gcode','--load','../sl/20s.ini','--loglevel','1','-o','/tmp/s.gcode',stl],capture_output=True)
x=y=z=0;t='';P=[];Q=[];A=[]
for l in open('/tmp/s.gcode',errors='ignore'):
    if l.startswith(';TYPE:'): t=l[6:].strip()
    elif l[:2] in('G1','G0'):
        o=(x,y)
        for a,b in re.findall(r'([XYZE])(-?[\d.]+)',l):
            if a=='X':x=float(b)
            if a=='Y':y=float(b)
            if a=='Z':z=float(b)
            if a=='E' and float(b)>0 and (x,y)!=o:
                if 'Support' in t: P.append((x,y,z))
                elif 'xternal' in t: A.append((x,y))
    if 'estimated printing time (n' in l or 'total filament used [g]' in l: print(l.strip())
P=np.array(P);A=np.array(A); m=trimesh.load(stl); c=(A.min(0)+A.max(0))/2; P[:,:2]-=c
d,_=cKDTree(m.vertices).query(P); k=P[d<.6]; print('steunpunten',len(P),'raakt beeld',len(k))
f=np.array([-6.1*s,-6.5*s,182*s+dz]); print('gezicht rond',f.round(1))
b=np.round(k/8)*8; u,n=np.unique(b,axis=0,return_counts=True)
for q,i in sorted(zip(u.tolist(),n),key=lambda t:-t[1])[:22]: print(q,i)
g=k[(np.linalg.norm(k-f,axis=1)<11*s)]; print('bij gezicht:',len(g),g[:3])
h=m.extents[1]/2; w=k[(np.abs(k[:,1])>h-1.6)&(k[:,2]<(20 if s>1 else 19))]; print('steun bij tekst/logo:',len(w),'achter',(w[:,1]>0).sum())
