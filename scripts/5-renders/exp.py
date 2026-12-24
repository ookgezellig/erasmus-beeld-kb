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
hi=load('stadium-10-verfijnd/beeld_200mm_verfijnd.stl'); pl=[('voetplaat',box(W1,D1,H0-.1,ZT),SAND),('sokkel',box(W0,D0,0,H0),BLUE)]
glb([('erasmus',hi,SAND)]+pl,G+'bekijken/erasmus-hoge-resolutie.glb',False); l=dec(hi,350000)
if not l.is_winding_consistent: print('let op normalen')
glb([('erasmus',l,SAND)]+pl,G+'bekijken/erasmus-licht.glb',True)
hi=dec(hi,1250000); gc.collect(); print('gedecimeerd',flush=True)
# een gesloten STL van het hele beeld, fijn
M=mf.Manifold(mf.Mesh(np.asarray(hi.vertices,np.float32),np.asarray(hi.faces,np.uint32))); print(M.status())
for a in(mf.Manifold.cube([W1,D1,ZT-H0+.4],True).translate([0,0,(ZT+H0-.4)/2]),mf.Manifold.cube([W0,D0,H0],True).translate([0,0,H0/2])): M=M+a
a=M.to_mesh(); u=trimesh.Trimesh(a.vert_properties[:,:3],a.tri_verts,process=False); d=u; d.export(G+'bekijken/erasmus-hoge-resolutie-200mm.stl'); t=trimesh.load(G+'bekijken/erasmus-hoge-resolutie-200mm.stl'); print('dicht',t.is_watertight,t.bounds.round(1).tolist(),len(t.faces),flush=True)
del u,M,d,t; gc.collect()
trimesh.util.concatenate([dec(trimesh.Trimesh(hi.vertices,hi.faces,process=False),180000),box(W0,D0,0,H0),box(W1,D1,H0-.1,ZT)]).export(G+'stadia/9-verfijnde-versie.stl') if 'hi' in globals() else None
