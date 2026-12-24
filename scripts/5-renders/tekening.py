# Maattekeningen uit het 3D-model: rechte aanzichten (zonder perspectief), maatlijnen en doorsneden
from R import *
from PIL import Image,ImageDraw,ImageFont
F=lambda s,b=0: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf'%('SemiBold' if b else 'Regular'),s)
INK=(28,52,92); PAP=(250,248,243); DIM=(178,58,40); GR=(226,229,232)
def nl(x,d=0): return f'{x:,.{d}f}'.replace(',','.') if d==0 else f'{x:.{d}f}'.replace('.',',')
def ortho(sc,az,box,k,top=False,bl=1.6,nk=1.,zt=0):
    """lijntekening; box=(u0,u1,v0,v1) in modelmaat, k=pixels per mm"""
    s=2; W=int((box[1]-box[0])*k*s); H=int((box[3]-box[2])*k*s); a=np.radians(az)
    if top: r,u,f=np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,-1.])
    else: r,u,f=np.array([np.cos(a),np.sin(a),0]),np.array([0,0,1.]),np.array([-np.sin(a),np.cos(a),0])
    y,x=np.mgrid[0:H,0:W]; U=box[0]+(x+.5)/k/s; V=box[3]-(y+.5)/k/s
    o=U[...,None]*r+V[...,None]*u-f*400; d=np.broadcast_to(f,o.shape); t=sc.cast(o,d); z=t['t_hit'].numpy(); hit=np.isfinite(z); z=np.where(hit,z,900).astype(np.float32)
    n=np.zeros((H,W,3),np.float32); g=t['geometry_ids'].numpy(); p=t['primitive_ids'].numpy(); uv=t['primitive_uvs'].numpy()
    for i,(vn,Fc,_) in enumerate(sc.V):
        m=(g==i)&hit
        if not m.any(): continue
        if vn is None: n[m]=t['primitive_normals'].numpy()[m]
        else: q=Fc[p[m]]; b=uv[m]; n[m]=vn[q[:,0]]*(1-b.sum(1))[:,None]+vn[q[:,1]]*b[:,:1]+vn[q[:,2]]*b[:,1:]
    vlak=-(n@f)>.985; n=cv2.GaussianBlur(n,(0,0),bl)
    e=nk*np.sqrt(sum(cv2.Sobel(n[...,i],cv2.CV_32F,1,0,ksize=3)**2+cv2.Sobel(n[...,i],cv2.CV_32F,0,1,ksize=3)**2 for i in range(3)))
    q=np.ones((3,3),np.uint8); zz=cv2.dilate(z,q)-cv2.erode(z,q)
    line=np.clip((e-.75)/1.5,0,.85); line=np.maximum(line,np.clip((zz-1.2)/1.5,0,1)); sil=cv2.morphologyEx(hit.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8)); line=np.maximum(line,sil)
    if zt:  # opliggende letters en logo inkleuren
        m=int(2.4*k*s)|1; bh=cv2.morphologyEx(np.where(hit,z,z[hit].max()).astype(np.float32),cv2.MORPH_CLOSE,np.ones((m,m),np.uint8))-z
        w=hit&vlak&(bh>.12)&(bh<1.5)&(V<zt)&((zt!=27)|(np.abs(U)<7)); line=np.where((V<zt)&((zt!=27)|(np.abs(U)<7)),np.where(w,1,np.where(bh>.03,0,line)),line)
    sh=np.where(hit,.10*np.clip(1-(-(n@f)),0,1)+.02,0); a_=np.clip(line+sh*(1-line),0,1)[...,None]
    im=np.array(PAP)*(1-a_)+np.array(INK)*a_; return cv2.resize(im.astype(np.uint8),(W//s,H//s),interpolation=cv2.INTER_AREA)
class Vel:
    def __init__(s,W,H,t,sub): s.im=Image.new('RGB',(W,H),PAP); s.d=ImageDraw.Draw(s.im); s.W,s.H=W,H; s.d.rectangle((24,24,W-25,H-25),outline=INK,width=3); s.d.text((56,48),t,font=F(40,1),fill=INK); s.d.text((56,100),sub,font=F(22),fill=INK)
    def put(s,a,x,y): s.im.paste(Image.fromarray(a),(int(x),int(y)))
    def arr(s,x,y,dx,dy):
        s.d.polygon([(x,y),(x+dx*13-dy*4,y+dy*13-dx*4),(x+dx*13+dy*4,y+dy*13+dx*4)],fill=DIM)
    def hor(s,x0,x1,y,t,y0=None):
        if y0 is not None: [s.d.line((x,y0,x,y+8),fill=DIM) for x in(x0,x1)]
        s.d.line((x0,y,x1,y),fill=DIM,width=2); s.arr(x0,y,1,0); s.arr(x1,y,-1,0); s.d.text(((x0+x1)/2,y+22),t,font=F(22,1),fill=DIM,anchor='mm')
    def ver(s,y0,y1,x,t,x0=None):
        if x0 is not None: [s.d.line((x-8,y,x0,y),fill=DIM) for y in(y0,y1)]
        s.d.line((x,y0,x,y1),fill=DIM,width=2)
        if abs(y1-y0)>40: s.arr(x,y0,0,1); s.arr(x,y1,0,-1)
        s.d.text((x-14,(y0+y1)/2),t,font=F(22,1),fill=DIM,anchor='rm')
    def lab(s,x,y,t): s.d.text((x,y),t,font=F(26,1),fill=INK,anchor='mm')
    def noot(s,L): 
        for i,l in enumerate(L): s.d.text((56,s.H-52-30*(len(L)-1-i)),l,font=F(20),fill=INK,anchor='lm')
O='/home/claude/erasmus-beeld-kb/beelden/bouwtekeningen/'; os.makedirs(O,exist_ok=True); Q=11.5
if __name__=='__main__':
    fig=load('stadium-10-verfijnd/beeld_200mm_verfijnd.stl'); sc=Sc([(fig,SAND,1)]+plinths()); b=fig.bounds; Q=2300/b[1][2]; print('figuur',b,'H0,ZT',H0,ZT,'platen',W0,D0,W1,D1)
    # 1 aanzichten
    k=5.6; B=(-42,42,-1,203); w=int(84*k); h=int(204*k); v=Vel(2700,2060,'Erasmus, aanzichten','Louis Royer, 1837. KB nationale bibliotheek, Den Haag. Maten in millimeters op ware grootte'); x0=230; y0=200; g=130; Y=lambda z:y0+(B[3]-z)*k
    for i,(az,t) in enumerate(((0,'Voorkant'),(90,'Linkerzijde'),(180,'Achterkant'),(270,'Rechterzijde'))):
        x=x0+i*(w+g); v.put(ortho(sc,az,B,k),x,y0); c=x+w/2; v.lab(c,Y(0)+(110),t); W=W0 if i%2==0 else D0; v.hor(c-W*k/2,c+W*k/2,Y(0)+36,nl(W*Q),Y(0))
    z1=b[1][2]; v.ver(Y(z1),Y(0),x0-30,nl(z1*Q),x0+w/2-30); v.ver(Y(z1),Y(ZT),x0+w+74,nl((z1-ZT)*Q),x0+w/2+90); v.ver(Y(ZT),Y(H0),x0+w+74,nl((ZT-H0)*Q),x0+w/2+W1*k/2); v.ver(Y(H0),Y(0),x0+w+74,nl(H0*Q),x0+w/2+W0*k/2)
    kb=6.2; T=(-42,42,-38,38); a=ortho(sc,0,T,kb,True); xx=1050; yy=1470; v.put(a,xx,yy); v.lab(xx+a.shape[1]/2,yy+a.shape[0]+24,'Bovenaanzicht')
    v.noot(['De maten volgen uit een geschatte totale hoogte','van 2,30 meter. Het beeld is nog niet nagemeten:','bij een andere hoogte schalen alle maten mee.','','Getekend uit het 3D-model van 24 december 2026','CC BY-SA 4.0, Olaf Janssen / KB'])
    v.im.save(O+'01-aanzichten-met-maten.png')
    # 2 doorsneden
    v=Vel(2400,1500,'Erasmus, doorsneden','Het beeld op zeven hoogtes doorgesneden, van bovenaf gezien. De voorkant wijst naar beneden'); k=5.6; v.put(ortho(sc,0,B,k),110,190); Y=lambda z:190+(B[3]-z)*k
    al=trimesh.util.concatenate([fig]); hs=[(185,'rand van de baret'),(171,'hals en kraag'),(150,'borst en rechterhand'),(125,'heupen en linkermouw'),(104,'hand op het boek'),(75,'mantel en zuil'),(40,'zoom en voet van de zuil')]
    for i,(z,t) in enumerate(hs):
        v.d.line((110,Y(z),110+84*k+26,Y(z)),fill=DIM,width=2); v.d.text((110+84*k+34,Y(z)),'ABCDEFG'[i],font=F(26,1),fill=DIM,anchor='lm')
        s=al.section(plane_origin=(0,0,z),plane_normal=(0,0,1)); cx=820+(i%4)*400+(200 if i>3 else 0); cy=520+(i//4)*560; kk=5.6
        from shapely.geometry import Polygon
        L=[np.c_[cx+q[:,0]*kk,cy-q[:,1]*kk] for q in s.discrete if len(q)>8]; L=[q for q in L if Polygon(q).area>150]; L.sort(key=lambda q:-Polygon(q).area)
        ps=[Polygon(q).buffer(0) for q in L]
        for j,q in enumerate(L):
            dep=sum(ps[m].contains(ps[j].representative_point()) for m in range(j)); v.d.polygon([tuple(p) for p in q],fill=PAP if dep%2 else (207,214,226))
        for q in L: v.d.line([tuple(p) for p in q],fill=INK,width=4,joint='curve')
        v.lab(cx,cy+235,f"{'ABCDEFG'[i]}. {t}"); v.d.text((cx,cy+266),f'op {nl(z*Q/1000,2)} m',font=F(22),fill=INK,anchor='mm')
    v.im.save(O+'02-doorsneden.png')
    # 3 printversies
    P='/mnt/user-data/outputs/Erasmus - '; v=Vel(3780,1660,'Erasmus, de drie printversies','Maten van de print in millimeters'); x=190
    for f,t,tt in(('heel beeld.stl','Heel beeld','2 u 07, 42 g'),('heel beeld met KB-schildje.stl','Heel beeld met KB-schildje','2 u 09, 43 g'),('buste.stl','Buste','2 u 13, 56 g')):
        m=trimesh.load(P+f); q=Sc([(m,SAND,0)]); e=m.bounds; k=9.6; hw=max(abs(e[:,0]).max(),1)+2; bx=(-hw,hw,-1,124); wx=int(2*hw*k)
        for j,az in enumerate((0,180)): 
            v.put(ortho(q,az,bx,k,bl=1.6,nk=.8,zt=(18.8 if 'heel' in f else 19.6) if az else (27 if 'schild' in f else 16 if 'buste' in f else 0)),x+j*(wx+6),190)
        Y=lambda z:190+(bx[3]-z)*k; v.ver(Y(e[1][2]),Y(0),x-22,nl(e[1][2],1),x+wx/2-40)
        ww=e[1][0]-e[0][0]; c=x+wx/2; u=(e[1][0]+e[0][0])/2; v.hor(c+(u-ww/2)*k,c+(u+ww/2)*k,Y(0)+30,nl(ww,1),Y(0)); v.lab(x+wx+3,Y(0)+110,t); v.d.text((x+wx+3,Y(0)+146),f'diep {nl(e[1][1]-e[0][1],1)} mm. Printen: {tt}',font=F(22),fill=INK,anchor='mm')
        print(f,e.tolist(),x,wx); x+=2*wx+100
    print('eind',x); v.noot(['Voor een Prusa CORE One+ met nozzle 0,4 mm. PLA, laagdikte 0,20 mm, 15% vulling','CC BY-SA 4.0, Olaf Janssen / KB']); v.im.save(O+'03-printversies-met-maten.png')
