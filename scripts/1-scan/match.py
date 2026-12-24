import onnxruntime as o,numpy as np,cv2,glob,os,time,itertools,pickle
so=o.SessionOptions(); so.log_severity_level=3; so.enable_cpu_mem_arena=False; so.enable_mem_pattern=False
fs=sorted(glob.glob('img/*.jpg')); F=pickle.load(open('F.pkl','rb')) if os.path.exists('F.pkl') else {}
cl=cv2.createCLAHE(3,(8,8)); t=time.time()
ex=None
for f in fs:
    n=f[4:6]
    if n in F: continue
    ex=ex or o.InferenceSession('mod/aliked-n16rot.onnx',so)
    im=cv2.imread(f); lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB); lab[...,0]=cl.apply(lab[...,0]); im=cv2.cvtColor(lab,cv2.COLOR_LAB2RGB)
    h,w=im.shape[:2]; s=1280/max(h,w); a=cv2.resize(im,(int(w*s)//32*32,int(h*s)//32*32),interpolation=cv2.INTER_AREA)
    k,d,sc=ex.run(None,{'image':a.transpose(2,0,1)[None].astype(np.float32)/255,'max_keypoints':np.array(2000),'min_score':np.array(.02,np.float32)})
    k=(k[0]+1)/2*[w,h]
    if n=='21': g=~((k[:,1]>h*.72)&(abs(k[:,0]-w/2)<w*.3)); k=k[g]; d=d[:,g]
    F[n]=(k.astype(np.float32),d,(w,h))
pickle.dump(F,open('F.pkl','wb')); print('ext',time.time()-t,flush=True); del ex
lg=o.InferenceSession('mod/aliked-lightglue.onnx',so)
M=pickle.load(open('M.pkl','rb')) if os.path.exists('M.pkl') else {}
for q,(i,j) in enumerate(itertools.combinations(sorted(F),2)):
    if (i,j) in M: continue
    A,B=F[i],F[j]
    m,s=lg.run(None,{'kpts0':A[0][None],'kpts1':B[0][None],'desc0':A[1],'desc1':B[1],'image_size0':np.array([A[2]],np.float32),'image_size1':np.array([B[2]],np.float32)})
    ok=np.where((m>=0)&(s>.1))[0]; M[i,j]=np.c_[ok,m[ok]].astype(np.uint32)
    if len(ok)>25: print(i,j,len(ok),int(time.time()-t),flush=True)
    if q%10==0: pickle.dump(M,open('M.pkl','wb'))
pickle.dump(M,open('M.pkl','wb')); print('DONE',time.time()-t)
