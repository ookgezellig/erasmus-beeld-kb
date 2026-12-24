from stages import *; import fast_simplification as fs, manifold3d as mf, gc
G='/home/claude/erasmus-beeld-kb/3d-modellen/'
def dec(m,n):
    v,f=np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.int32)
    if len(f)>n: v,f=fs.simplify(v,f,target_count=n,agg=5)
    return trimesh.Trimesh(v,f,process=False)
def glb(parts,p,nrm):
    s=trimesh.Scene()
    for nm,m,c in parts:
        m=m.copy(); m.apply_scale(.0115); m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
        lin=(np.array(c)/255)**2.2
        m.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=nm,baseColorFactor=[*(lin*255).astype(np.uint8),255],metallicFactor=0.,roughnessFactor=.9)); s.add_geometry(m,geom_name=nm,node_name=nm)
    open(p,'wb').write(trimesh.exchange.gltf.export_glb(s,include_normals=nrm)); print(p,os.path.getsize(p)//1000,flush=True)
hi=load('stadium-6-gezicht-af/beeld_200mm_hoge_resolutie.stl'); pl=[('voetplaat',box(W1,D1,H0-.1,ZT),SAND),('sokkel',box(W0,D0,0,H0),BLUE)]
glb([('erasmus',hi,SAND)]+pl,G+'bekijken/erasmus-hoge-resolutie.glb',False)
glb([('erasmus',dec(hi,350000),SAND)]+pl,G+'bekijken/erasmus-licht.glb',True)
# een gesloten STL van het hele beeld, fijn
M=mf.Manifold(mf.Mesh(np.asarray(hi.vertices,np.float32),np.asarray(hi.faces,np.uint32))); print(M.status())
for a in(mf.Manifold.cube([W1,D1,ZT-H0+.4],True).translate([0,0,(ZT+H0-.4)/2]),mf.Manifold.cube([W0,D0,H0],True).translate([0,0,H0/2])): M=M+a
a=M.to_mesh(); u=trimesh.Trimesh(a.vert_properties[:,:3],a.tri_verts,process=False); d=dec(u,1200000); d.export(G+'bekijken/erasmus-hoge-resolutie-200mm.stl'); t=trimesh.load(G+'bekijken/erasmus-hoge-resolutie-200mm.stl'); print('dicht',t.is_watertight,t.bounds.round(1).tolist(),len(t.faces),flush=True)
del hi,u,M,d,t; gc.collect()
S0=trimesh.util.concatenate([p[0] for p in sketch()]); S0.export(G+'stadia/1-schets.stl')
low=box(W0,D0,0,H0)
for nm,m,extra in(('2-eerste-model',ab('/home/claude/rr/oud/eerste.stl',1,12),[low]),('3-naar-commons-fotos',ab('/home/claude/rr/oud/commons.stl',200/2300,13),[low]),('6-ruwe-scan',load('stadium-3-ruwe-scan/ruw_beeld.stl'),[low,box(W1,D1,H0-.1,ZT)]),('7-opgeschoonde-scan',load('stadium-4-opgeschoond/beeld_200mm.stl'),[low,box(W1,D1,H0-.1,ZT)]),('8-eindversie',load('stadium-6-gezicht-af/beeld_200mm_hoge_resolutie.stl'),[low,box(W1,D1,H0-.1,ZT)])):
    trimesh.util.concatenate([dec(m,180000)]+extra).export(G+f'stadia/{nm}.stl')
rg=np.random.default_rng(0)
for nm,i in(('4-losse-meetpunten',3),('5-puntenwolk',4)):
    p,c=get(i); k=rg.choice(len(p),min(len(p),400000),0) if len(p)>400000 else slice(None); q=o3d.geometry.PointCloud(o3d.utility.Vector3dVector(p[k])); q.colors=o3d.utility.Vector3dVector(np.clip(c[k]/255,0,1)); o3d.io.write_point_cloud(G+f'stadia/{nm}.ply',q)
