import pycolmap as pc,os,time,cv2,glob,numpy as np,shutil
S=np.load('sharp.npy'); fs=sorted(glob.glob('vid/*.jpg')); shutil.rmtree('all',ignore_errors=True); os.makedirs('all/v'); os.makedirs('all/p')
cl=cv2.createCLAHE(3,(8,8))
def put(a,b):
    im=cv2.imread(a); l=cv2.cvtColor(im,cv2.COLOR_BGR2LAB); l[...,0]=cl.apply(l[...,0]); cv2.imwrite(b,cv2.cvtColor(l,cv2.COLOR_LAB2BGR),[1,95])
for k in range(0,len(fs),4):
    i=max(range(k,min(k+4,len(fs))),key=lambda q:S[q]); put(fs[i],'all/v/'+os.path.basename(fs[i]))
for f in sorted(glob.glob('img/*.jpg')): put(f,'all/p/'+os.path.basename(f))
t=time.time()
for f in('db.db',):
    if os.path.exists(f): os.remove(f)
o=pc.FeatureExtractionOptions(); o.use_gpu=False; o.max_image_size=1800; o.sift.max_num_features=5000; o.sift.peak_threshold=.004
r=pc.ImageReaderOptions(); r.camera_model='SIMPLE_RADIAL'
pc.extract_features('db.db','all',image_names=['v/'+x for x in sorted(os.listdir('all/v'))],camera_mode=pc.CameraMode.SINGLE,reader_options=r,extraction_options=o)
pc.extract_features('db.db','all',image_names=['p/'+x for x in sorted(os.listdir('all/p'))],camera_mode=pc.CameraMode.PER_IMAGE,reader_options=r,extraction_options=o)
print('ext',time.time()-t,flush=True)
m=pc.FeatureMatchingOptions(); m.use_gpu=False; m.max_num_matches=6000
pc.match_exhaustive('db.db',matching_options=m); print('match',time.time()-t,flush=True)
