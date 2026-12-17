# Texture di invecchiamento (512 px, RGBA WebP, ripetibili):
#  eta_legno   : R aloni, G erosione delle fibre, A crepe (piu alto = compare prima)
#  eta_ossido  : RGB colore dell'ossido (da scansione ambientCG Metal058B), A dove compare prima
#  eta_muschio : RGB colore del muschio (da scansione ambientCG Moss003), A dove compare prima
import cv2,numpy as np,sys,math,random
import cairocffi as cairo
OUT=sys.argv[1] if len(sys.argv)>1 else '../tex_photo/'; S=512; rng=np.random.default_rng(7); random.seed(7)
def fnoise(sx,sy,seed):
    r=np.random.default_rng(seed).standard_normal((S,S)); fy=np.fft.fftfreq(S)[:,None]; fx=np.fft.fftfreq(S)[None,:]
    f=np.fft.ifft2(np.fft.fft2(r)*np.exp(-((fx*sx)**2+(fy*sy)**2)*20)).real; return (f-f.min())/(f.max()-f.min())
def eq(a):  # distribuzione uniforme 0..1: la copertura cresce in modo lineare con l'eta
    o=np.argsort(a,axis=None); r=np.empty(a.size); r[o]=np.linspace(0,1,a.size); return r.reshape(a.shape)
def save(name,rgb,a):
    im=np.dstack([rgb[...,2],rgb[...,1],rgb[...,0],a]); cv2.imwrite(OUT+name+'.webp',np.clip(im,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); print(name,im.shape)
# ---- legno: crepe sottili lungo la fibra (asse verticale)
sf=cairo.ImageSurface(cairo.FORMAT_A8,S,S); cx=cairo.Context(sf); cx.set_line_cap(cairo.LINE_CAP_ROUND)
for i in range(54):
    x=random.random()*S; y=random.random()*S; L=random.choice([30,45,60,90,130,190,260])*(.7+.6*random.random()); forza=.25+.75*random.random()**1.6*min(1,L/140+.25)
    n=max(4,int(L/7)); pts=[]; xx=x
    for k in range(n+1): xx+=random.gauss(0,.55); pts.append((xx,y+L*k/n))
    for dx in (-S,0,S):
        for dy in (-S,0,S):
            for k in range(n):
                t=(k+.5)/n; w=(.25+1.0*forza)*math.sin(math.pi*t)**.6+.18
                cx.set_source_rgba(0,0,0,forza); cx.set_line_width(w); cx.move_to(pts[k][0]+dx,pts[k][1]+dy); cx.line_to(pts[k+1][0]+dx,pts[k+1][1]+dy); cx.stroke()
cr=np.frombuffer(sf.get_data(),np.uint8).reshape(S,sf.get_stride())[:,:S].astype(np.float32)
aloni=eq(fnoise(26,60,1))*255; fibre=eq(fnoise(1.2,70,2))*255
save('eta_legno',np.dstack([aloni,fibre,np.zeros((S,S))]),cv2.GaussianBlur(cr,(0,0),.45))
# ---- ossido: colore e disegno dalla scansione di rame ossidato
m=cv2.resize(cv2.imread('acg/Metal058B/Metal058B_1K-JPG_Color.jpg'),(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)
b,g,r=m[...,0],m[...,1],m[...,2]; verde=np.clip((g-r+18)/50,0,1)                      # 1 dove la scansione e' verde
lum=(.114*b+.587*g+.299*r)/255; det=lum-cv2.GaussianBlur(lum,(0,0),6)
col=np.dstack([92+det*260,160+det*300,136+det*280])*(.82+.3*fnoise(3,3,5)[...,None])   # verderame con la grana della scansione
col[...,0]+=(fnoise(18,18,6)-.5)*36; col[...,2]+=(fnoise(14,14,8)-.5)*30
save('eta_ossido',col,eq(verde*.7+fnoise(20,34,3)*.3+fnoise(2,2,4)*.08)*255)
# ---- muschio: colore dalla scansione, cresce a ciuffi
mo=cv2.resize(cv2.imread('acg/Moss003/Moss003_1K-JPG_Color.jpg'),(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)
gr=mo.mean(axis=2,keepdims=True); mo=gr+(mo-gr)*.7; mo=mo*np.array([.8,.92,1.0])*1.05     # meno saturo, piu oliva (BGR)
disp=cv2.resize(cv2.imread('acg/Moss003/Moss003_1K-JPG_Displacement.jpg',0),(S,S)).astype(np.float32)/255
save('eta_muschio',mo[...,::-1],eq(fnoise(16,16,11)*.62+fnoise(5,5,12)*.25+disp*.13)*255)
