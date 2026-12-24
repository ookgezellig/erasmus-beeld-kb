"""Printbestanden van het Erasmusbeeld. Tekst, datum en hoogte staan hieronder; het beeldhouwwerk zelf (prd.npz, voor de buste prdb.npz) blijft ongemoeid.
Gebruik: python3 print.py beeld|schild|buste uit.stl [schaal]"""
import sys,numpy as np,manifold3d as mf,cv2
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from fin import W0,D0,W1,D1,toM,arr,stl
# ---- aan te passen ----
TEKST_BEELD_BOVEN=["Desiderius Erasmus"]   # op de achterkant van de lichte voetplaat
TEKST_BEELD=["Louis Royer, 1837","KB, Den Haag","print: december 2026"]   # op de donkere sokkel eronder
TEKST_BUSTE=["Desiderius Erasmus","Louis Royer, 1837","KB nationale bibliotheek, Den Haag","print: december 2026"]
LETTER=FontProperties(fname='/usr/share/fonts/opentype/inter/Inter-Bold.otf')
RELIEF=.6            # tekst ligt zoveel mm op het vlak
SOKKEL=13.           # hoogte donkere sokkel in de print, mm (op ware verhouding zou dat 13.37*schaal zijn)
SCHAAL={'beeld':.58,'schild':.58,'buste':1.06}   # 1 = beeld van 200 mm
SNEDE=126.          # hoogte van de snede voor de buste, in het beeld van 200 mm
VOET=20.            # hoogte van de voet onder de buste, mm
# ------------------------
LOGO='kb-logo-schermbeeld.png'
def poly(cs,h):
    """contouren met gaten: buitenrand linksom, gat rechtsom"""
    from matplotlib.path import Path
    cs=[np.asarray(c,float) for c in cs]; cs=[c[:-1] if np.allclose(c[0],c[-1]) else c for c in cs]; out=[]
    for i,c in enumerate(cs):
        d=sum(Path(q).contains_point(c[0]) for j,q in enumerate(cs) if j!=i); A=np.sum(c[:,0]*np.roll(c[:,1],-1)-np.roll(c[:,0],-1)*c[:,1]); out.append(c if (A>0)==(d%2==0) else c[::-1])
    return mf.CrossSection(out).extrude(h)
SCHUIN=np.array([[1.,0,0,0],[0,1,1,0],[0,0,1,0]])   # letters lopen 45 graden naar boven uit, zodat er geen steun onder de letters nodig is
def regel(t,cap):
    """tekstregel, midden op x=0, onderkant kapitaal y=0, kapitaalhoogte cap"""
    q=TextPath((0,0),t,size=100,prop=LETTER); H=TextPath((0,0),'H',size=100,prop=LETTER).get_extents().height; k=cap/H; e=q.get_extents()
    return [(p-[(e.x0+e.x1)/2,0])*k for p in q.to_polygons(closed_only=True) if len(p)>3],e.width*k
def tekst(regels,breed,hoog,maxcap,sp=1.75):
    """achterkant: leesbaar van achteren (+Y), op vlak y=0, gecentreerd rond z=0"""
    caps=[min(maxcap,maxcap*breed/regel(t,maxcap)[1]) for t in regels]; tot=sum(caps)+sum((sp-1)*max(a,b) for a,b in zip(caps,caps[1:])); k=min(1,hoog/tot); caps=[c*k for c in caps]; tot*=k
    z=tot/2; out=[]
    for i,(t,c) in enumerate(zip(regels,caps)):
        z-=c; ps,w=regel(t,c); out.append(poly(ps,RELIEF+.3).translate([0,0,-.3]).transform(SCHUIN).translate([0,z-RELIEF/2,0])); print(f'  "{t}" kapitaal {c:.2f} mm, breed {w:.1f}')
        if i+1<len(caps): z-=(sp-1)*max(c,caps[i+1])
    return mf.Manifold.batch_boolean(out,mf.OpType.Add).rotate([90,0,180])
DUN=.42               # dunste streek van het logo in de print, mm (nozzle 0,4)
def dun(m,h):
    """het hele logo rondom evenveel aanzetten tot de dunste streek DUN is; vorm, maat en verhoudingen blijven gelijk"""
    H=np.ptp(np.nonzero(m)[0]); o=max(0,(DUN-.0239*h)/2); r=int(round(o*H/h)); print(f'  logo rondom {o:.3f} mm aangezet'); m=cv2.copyMakeBorder(m,r+2,r+2,r+2,r+2,cv2.BORDER_CONSTANT); return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))) if r else m
def logo(h,d):
    """KB> uit de officiele tekening nagetrokken, hoogte h, dikte d; ligt op vlak y=0 naar voren (-Y), midden op 0"""
    a=cv2.imread(LOGO,0)[:,228:1076]; a=cv2.resize(a,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); m=cv2.copyMakeBorder((cv2.GaussianBlur(a,(9,9),0)<90).astype(np.uint8),2,2,2,2,cv2.BORDER_CONSTANT)
    m=dun(m,h)
    cs,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); cs=[c for c in cs if cv2.contourArea(c)>200]; P=np.concatenate(cs)[:,0]; lo,hi=P.min(0),P.max(0); k=h/(hi[1]-lo[1])
    ps=[(cv2.approxPolyDP(c,1.2,True)[:,0]-(lo+hi)/2)*[k,-k] for c in cs]; print(f'  logo {(hi[0]-lo[0])*k:.1f} x {h:.1f}')
    return poly(ps,d+.3).translate([0,0,-.3]).transform(SCHUIN).translate([0,-d/2,0]).rotate([90,0,0])
def blok(w,d,h,c=.4):
    a=mf.CrossSection.square([w,d],True); b=mf.CrossSection.square([w-2*c,d-2*c],True)
    return mf.Manifold.hull(a.extrude(h-c)+b.extrude(h))
def beeld(s,schild=False):
    z=np.load('prd.npz'); F=toM(z['v'],z['f']).scale([s]*3); dz=SOKKEL-13.37*s; F=F.translate([0,0,dz])
    lt=23.47*s+dz; w0,d0,w1,d1=W0*s,D0*s,W1*s,D1*s
    M=blok(w0,d0,SOKKEL)+blok(w1,d1,lt-SOKKEL+.3,.2).translate([0,0,SOKKEL-.3])+F
    M=M+tekst(TEKST_BEELD,w0-3,SOKKEL-2.2,2.6,1.6).translate([0,d0/2,SOKKEL/2+.1])+tekst(TEKST_BEELD_BOVEN,w1-2.4,3,2.6).translate([0,d1/2,(SOKKEL+lt)/2])
    if schild:
        L=13.; w,h,t=14.2,L+2.6,2.2; x=SX*s; y=-d1/2-t+.0
        M=M+schildje(w,h,t,L).translate([x,y+t,SOKKEL-.2])
    return M
SX=2.
def schildje(w,h,t,L):
    n=40; a=np.linspace(0,np.pi/2,9); r=1.; c=[(w/2,0),*[(w/2-r+r*np.cos(q),h-r+r*np.sin(q)) for q in a]]; c=c+[(-x,y) for x,y in c[::-1]]
    P=poly([np.array(c)],t).rotate([90,0,0]); return P+logo(L,.7).translate([0,-t,h/2])
def buste(s):
    z=np.load('prdb.npz'); F=toM(z['v'],z['f']).trim_by_plane((0,0,1),SNEDE); F=max(F.decompose(),key=lambda q:q.volume()).scale([s]*3); b=F.bounding_box()
    w,d=b[3]-b[0]+2.4,b[4]-b[1]+2.4; F=F.translate([-(b[0]+b[3])/2,-(b[1]+b[4])/2,VOET-SNEDE*s-.3])
    M=blok(w,d,VOET,1.)+F+tekst(TEKST_BUSTE,w-5,VOET-3.4,3.2,1.55).translate([0,d/2,VOET/2-.2])
    return M+logo(VOET-4,.8).translate([0,-d/2,VOET/2-.3])
if __name__=='__main__':
    wat,uit=sys.argv[1:3]; s=float(sys.argv[3]) if len(sys.argv)>3 else SCHAAL[wat]
    M=buste(s) if wat=='buste' else beeld(s,wat=='schild'); D=M.decompose(); print(' delen',len(D),[round(d.volume(),2) for d in D][:6]); M=max(D,key=lambda q:q.volume()); v,f=arr(M); b=M.bounding_box(); v-=[(b[0]+b[3])/2,(b[1]+b[4])/2,b[2]]
    print(' ',wat,M.status(),len(f),'driehoeken; maat',np.round(v.max(0)-v.min(0),1),'mm; volume cm3',round(M.volume()/1000,1)); stl(uit,v,f)
