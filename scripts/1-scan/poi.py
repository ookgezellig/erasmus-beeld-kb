import open3d as o3d,numpy as np,sys
def poi(p,n,depth=9,trim=None,sw=None):
    pc=o3d.geometry.PointCloud(o3d.utility.Vector3dVector(p));pc.normals=o3d.utility.Vector3dVector(n)
    m,d=o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(pc,depth=depth,scale=1.1,linear_fit=False,n_threads=2)
    return m,np.asarray(d)
