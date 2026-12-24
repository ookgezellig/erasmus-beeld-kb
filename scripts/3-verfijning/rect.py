from rf import *
OX,OY,OA,OT=19.1,11.3,9.75,np.radians(24.5)
def face(k,z0,z1,px=.02,a=OA,w=None):
    """vlak k van de achthoek; s van -hw..hw naar rechts gezien van buiten"""
    th=OT+k*np.pi/4; n=np.array([np.cos(th),np.sin(th),0]); r=np.array([-np.sin(th),np.cos(th),0]); hw=w or a*np.tan(np.pi/8); s=np.arange(-hw,hw,px); z=np.arange(z1,z0,-px); S_,Z=np.meshgrid(s,z); return np.array([OX,OY,0])+n*a+S_[...,None]*r+Z[...,None]*[0,0,1.],n
def smp(cam,P):
    K,R,t,I=cam; q=m2w(P.reshape(-1,3))@R.T+t; g=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY); return cv2.remap(g,(K[0,0]*q[:,0]/q[:,2]+K[0,2]).astype(np.float32).reshape(P.shape[:2]),(K[1,1]*q[:,1]/q[:,2]+K[1,2]).astype(np.float32).reshape(P.shape[:2]),cv2.INTER_CUBIC)
if __name__=='__main__':
    c=loadc(); import sys
    for i in (4,11,8,3):
        K,R,t,_=c[i]; C=w2m((-R.T@t)[None])[0]; print(i,C.round(),[(k,round(float((C-face(k,60,61,.5)[0][0,0])@face(k,60,61,.5)[1]/np.linalg.norm(C-face(k,60,61,.5)[0][0,0])),2)) for k in range(8)])
