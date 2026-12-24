# Klein 3D-model voor de website: minder driehoekjes, 16-bits getallen
import trimesh,numpy as np,json,struct
import fast_simplification as fs
from scipy.spatial import cKDTree
s=trimesh.load('/home/claude/erasmus-beeld-kb/3d-modellen/bekijken/erasmus-licht.glb',process=False); P=[]; import open3d as o3d; rng=np.random.default_rng(2)
sc=o3d.t.geometry.RaycastingScene()
for m in s.geometry.values(): sc.add_triangles(o3d.core.Tensor(np.asarray(m.vertices,np.float32)),o3d.core.Tensor(np.asarray(m.faces,np.uint32)))
def schaduw(v,N,n=160):
    'hoeveel licht een punt van opzij en boven bereikt (0-1)'
    A=np.zeros(len(v)); W=np.zeros(len(v))
    for _ in range(n):
        d=rng.normal(size=3); d/=np.linalg.norm(d); w=np.clip(N@d,0,1)*(1+.9*max(d[1],0)); r=np.c_[v+N*.004,np.broadcast_to(d,v.shape)].astype(np.float32)
        t=sc.cast_rays(o3d.core.Tensor(r))['t_hit'].numpy(); A+=w*np.clip(t/.5,0,1); W+=w
    return A/(W+1e-9)
for n,m in s.geometry.items():
    v,f=np.asarray(m.vertices,np.float32),np.asarray(m.faces); N=np.asarray(m.vertex_normals)
    if n=='erasmus' or len(f)>1000:
        v0=v; v,f=fs.simplify(v,f,target_count=128000); d,i=cKDTree(v0).query(v,k=3); N=N[i].sum(1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    else: v=v[f.ravel()]; N=np.repeat(np.cross(v[1::3]-v[::3],v[2::3]-v[::3]),3,0); N/=np.linalg.norm(N,axis=1,keepdims=True); f=np.arange(len(v)).reshape(-1,3)
    P.append((n,v,f,N,m.visual.material.baseColorFactor)); print(n,len(v),len(f))
b=b'';V=[];A=[];M=[];ME=[];NO=[]
def add(a,t,stride=None):
    global b
    b+=b'\0'*(-len(b)%4); V.append({'buffer':0,'byteOffset':len(b),'byteLength':a.nbytes,'target':t,**({'byteStride':stride} if stride else {})}); b+=a.tobytes(); return len(V)-1
for n,v,f,N,c in P:
    lo,hi=v.min(0),v.max(0); k=float((hi-lo).max())/65535; q=np.round((v-lo)/k).astype(np.uint16); assert len(v)<65536
    i=add(np.c_[q,np.zeros(len(q),np.uint16)].astype(np.uint16),34962,8); A.append({'bufferView':i,'componentType':5123,'count':len(v),'type':'VEC3','min':q.min(0).tolist(),'max':q.max(0).tolist()})
    i=add(np.c_[np.round(N*127),np.zeros(len(N))].astype(np.int8),34962,4); A.append({'bufferView':i,'componentType':5120,'normalized':True,'count':len(v),'type':'VEC3'})
    q=schaduw(v,N); g=np.clip(.16+.84*np.clip(q/np.percentile(q,92),0,1)**1.35,0,1) if n=='erasmus' else np.clip(.35+.65*q,0,1); i=add(np.c_[np.repeat(np.round(g*255)[:,None],3,1),np.full(len(g),255)].astype(np.uint8),34962,4); A.append({'bufferView':i,'componentType':5121,'normalized':True,'count':len(v),'type':'VEC4'})
    i=add(f.astype(np.uint16).ravel(),34963); A.append({'bufferView':i,'componentType':5123,'count':f.size,'type':'SCALAR'})
    c=np.array(c,float); c=c/255 if c.max()>1 else c
    M.append({'name':n,'pbrMetallicRoughness':{'baseColorFactor':c.tolist(),'metallicFactor':0,'roughnessFactor':.92}}); a=len(A)
    ME.append({'primitives':[{'attributes':{'POSITION':a-4,'NORMAL':a-3,'COLOR_0':a-2},'indices':a-1,'material':len(M)-1}]}); NO.append({'name':n,'mesh':len(ME)-1,'translation':lo.tolist(),'scale':[k]*3})
b+=b'\0'*(-len(b)%4)
j=json.dumps({'asset':{'version':'2.0','copyright':'CC BY-SA 4.0 Olaf Janssen / KB'},'extensionsUsed':['KHR_mesh_quantization'],'extensionsRequired':['KHR_mesh_quantization'],'scene':0,'scenes':[{'nodes':list(range(len(NO)))}],'nodes':NO,'meshes':ME,'materials':M,'accessors':A,'bufferViews':V,'buffers':[{'byteLength':len(b)}]}).encode(); j+=b' '*(-len(j)%4)
open('/home/claude/erasmus-beeld-kb/site/erasmus.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
