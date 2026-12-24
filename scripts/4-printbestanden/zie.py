import sys,trimesh,numpy as np,open3d as o3d,cv2
from shot import *
# zie.py stl png span "az,el,cx,cy,cz;..."
t=trimesh.load(sys.argv[1]); print('dicht',t.is_watertight,len(t.faces)); s=scene(o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(t.vertices),o3d.utility.Vector3iVector(t.faces)))
im=[]
for w in sys.argv[3].split(';'): a,e,x,y,z,sp=map(float,w.split(',')); im.append(ortho(s,a,e,(x,y,z),sp,640,900,-50,40))
cv2.imwrite(sys.argv[2],np.hstack(im))
