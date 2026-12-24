import pickle,numpy as np,cv2
F={c[0]:c for c in pickle.load(open('fine3.pkl','rb'))}; out=pickle.load(open('m5.pkl','rb')); X=[]
for (a,b),(u,v) in out.items():
    A,B=F[a],F[b]; Pa=A[3]@np.c_[A[4],A[5]];Pb=B[3]@np.c_[B[4],B[5]]; x=cv2.triangulatePoints(Pa,Pb,u.T.astype(float),v.T.astype(float));x=(x[:3]/x[3]).T
    e=[]
    for c,w in((A,u),(B,v)): q=x@c[4].T+c[5]; e.append(np.linalg.norm(q[:,:2]/q[:,2:]*c[3][0,0]+c[3][:2,2]-w,axis=1)/c[7]*2000)
    e=np.maximum(*e); ok=(e<6)&(np.linalg.norm(x-[.08,-.1,2.15],axis=1)<.35); print(a,b,len(u),ok.sum(),'med',np.median(e).round(2)); X.append(x[ok])
X=np.concatenate(X); np.save('tri5.npy',X); print(len(X),X[:,2].max())
def two(p):
    A=[]
    for n,(u,v) in p.items(): c=F[n]; P=c[3]@np.c_[c[4],c[5]]; A+=[(u*P[2]-P[0])/c[3][0,0],(v*P[2]-P[1])/c[3][0,0]]
    x=np.linalg.svd(np.array(A))[2][3]; return x[:3]/x[3]
R=[]
for n in('p/18.jpg','p/20.jpg','p/21.jpg','p/17.jpg'):
    c=F[n]; u=c[3]@(c[4]@np.array([.02,-.10,2.33])+c[5]); u=(u[:2]/u[2]).astype(int); r=int(.23*c[7]); x0,y0=np.maximum(0,u-r); I=c[6][y0:y0+2*r,x0:x0+2*r]; k=800/I.shape[0]; J=cv2.cvtColor(cv2.resize(I,None,fx=k,fy=k),cv2.COLOR_GRAY2BGR)
    for t in range(int(x0//100+1)*100,x0+I.shape[1],100): cv2.line(J,(int((t-x0)*k),0),(int((t-x0)*k),799),(0,150,150),1); cv2.putText(J,str(t),(int((t-x0)*k)+2,12),0,.45,(0,255,255),1)
    for t in range(int(y0//100+1)*100,y0+I.shape[0],100): cv2.line(J,(0,int((t-y0)*k)),(J.shape[1],int((t-y0)*k)),(0,150,150),1); cv2.putText(J,str(t),(2,int((t-y0)*k)+12),0,.45,(0,255,255),1)
    R.append(J)
cv2.imwrite('g.png',np.vstack([np.hstack([cv2.resize(r,(800,800)) if r.shape[1]!=800 else r for r in R[i:i+2]]) for i in(0,2)]))
