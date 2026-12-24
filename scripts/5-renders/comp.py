import cv2,numpy as np,os,subprocess
from PIL import Image,ImageDraw,ImageFont
F=lambda s,b=0: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf'%('SemiBold' if b else 'Regular'),s)
BG=(30,27,24); ST=[("Schets","09:45","Eenvoudige vormen, terwijl het echte ontwerp nog moest beginnen"),("Eerste model","09:49","Gebouwd uit losse CAD-vormen, op basis van twee foto's van Commons"),("Geboetseerd naar Commons","10:07","De voorkant volgt de foto. Rug en diepte zijn geraden"),("Losse meetpunten","11:30","44.000 punten die op meerdere beelden uit video en foto's zijn herkend"),("Puntenwolk","13:00","1,1 miljoen punten. De kleur geeft de richting van het oppervlak aan"),("Ruwe scan","13:20","Eerste gesloten oppervlak, met gaten en ruis rond de baret"),("Opgeschoonde scan","14:26","De vorm klopt, maar het oppervlak is nog te glad"),("Gezicht en reliëf","","Ogen, mond en beitelsporen uit de close-ups, met hier en daar een vlek als hobbel"),("Verfijnde versie","","Vlekken eruit. Zuil, boek, bont, haar en baret opnieuw uitgewerkt")]
O='/home/claude/erasmus-beeld-kb/beelden/'
def wrap(d,t,f,w):
    L=[];c=''
    for x in t.split():
        if d.textlength((c+' '+x).strip(),font=f)>w: L.append(c);c=x
        else: c=(c+' '+x).strip()
    return L+[c]
def pipe(p,W,H,fps): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',p],stdin=subprocess.PIPE)
fr=lambda n,k: Image.open(f'f/{n}_{k%72:03d}.jpg')
# 1 evolutie-video
v=pipe(O+'evolutie-van-het-beeld.mp4',1080,900,24); prev=None
for i,(a,t,u) in enumerate(ST):
    pan=Image.new('RGB',(480,900),BG); d=ImageDraw.Draw(pan)
    d.text((30,300),f'Stap {i+1} van 9',font=F(24),fill=(176,160,138)); y=340
    for l in wrap(d,a,F(42,1),430): d.text((30,y),l,font=F(42,1),fill=(245,238,226)); y+=52
    y+=12
    for l in wrap(d,u,F(25),420): d.text((30,y),l,font=F(25),fill=(214,204,190)); y+=35
    for j in range(9): d.rectangle((30+j*46,800,30+j*46+37,806),fill=(214,190,158) if j<=i else (74,68,61))
    N=72 if i<8 else 144
    for k in range(N):
        im=Image.new('RGB',(1080,900),BG); im.paste(fr(f's{i}',k),(0,0)); im.paste(pan,(600,0))
        if prev is not None and k<8: im=Image.blend(prev,im,(k+1)/9)
        v.stdin.write(im.tobytes())
    prev=im
v.stdin.close(); v.wait()
# 2 raster-gif en stilstaand raster
def grid(k,w,h,fs):
    lb=int(fs*2.6); im=Image.new('RGB',(w*3,(h+lb)*3),BG); d=ImageDraw.Draw(im)
    for i in range(9):
        x,y=i%3*w,i//3*(h+lb); im.paste(fr(f's{i}',k).resize((w,h),Image.LANCZOS),(x,y)); t=f'{i+1}. {ST[i][0]}'; d.text((x+w/2,y+h+lb*.4),t,font=F(fs,1),fill=(240,232,218),anchor='mm')
    return im
grid(0,480,720,24).save(O+'evolutie-overzicht.jpg',quality=90)
os.makedirs('g',exist_ok=True)
for k in range(0,72,2): grid(k,220,330,14).save(f'g/g{k//2:03d}.png')
for k in range(0,72,2): fr('buste',k).resize((420,525),Image.LANCZOS).save(f'g/b{k//2:03d}.png'); 
for k in range(0,72,2): fr('s8',k).resize((420,630),Image.LANCZOS).save(f'g/e{k//2:03d}.png'); 
def gif(p,o,fps=10,col=96): subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(fps),'-i',f'g/{p}%03d.png','-vf',f'split[a][b];[a]palettegen=max_colors={col}:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle',O+o],check=1); print(o,os.path.getsize(O+o)//1000)
gif('g','evolutie-van-het-beeld.gif',9,128); gif('b','buste-draaiend.gif'); gif('e','eindversie-draaiend.gif')
subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i','f/buste_%03d.jpg','-vf','loop=2:72:0','-c:v','libx264','-crf','19','-pix_fmt','yuv420p',O+'buste-draaiend.mp4'])
