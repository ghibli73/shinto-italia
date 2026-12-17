# Texture di usura del legno v3 (ripetibili, WebP senza perdita, nessun canale alfa).
#  usura_legno_a  (dettaglio fine, stessa scala e stessa direzione della fibra delle texture di legno: si legge con vUv)
#     R  rilievo della venatura: 128 = piano, >128 fibra che sporge, <128 solco      (da Poly Haven red_oak_veneer)
#     G  crepe sottili lungo la fibra: 0 = nessuna; piu alto = la crepa compare prima (da Poly Haven weathered_planks)
#     B  graffi e piccole ammaccature: 0 = nessuno; piu alto = compare prima          (da ambientCG Scratches002/003/005)
#  usura_legno_b  (bassa frequenza, 512 e 256: si legge con vUv*0.37, scala indipendente dalle venature)
#     R  macchie d'acqua e d'unto, aloni: soglia uniforme 0..1 (copertura = eta)      (da ambientCG SurfaceImperfections001/002, Fingerprints001)
#     G  polvere e sporco: soglia uniforme 0..1                                        (da ambientCG SurfaceImperfections015)
#     B  lucidatura da uso / aloni larghi: soglia uniforme 0..1                         (da ambientCG SurfaceImperfections008)
# Uso: python3 -I tools/kamidana_texture_usura.py <cartella foto (cand/, acg/)> <cartella di uscita>
import cv2,numpy as np,sys,os
SRC=sys.argv[1].rstrip('/')+'/'; OUT=sys.argv[2].rstrip('/')+'/'; S=1024
def rd(p,flag=0): im=cv2.imread(SRC+p,flag); assert im is not None,p; return cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)
def wblur(a,s):  # sfocatura che rispetta la ripetizione
    p=int(s*3)+1; g=cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_WRAP); return cv2.GaussianBlur(g,(0,0),s)[p:-p,p:-p]
def wpaint(a,mask):  # inpaint ripetibile: lavora sulla piastrella 3x3 e tiene il centro
    t=np.tile(a,(3,3)); m=np.tile(mask,(3,3)); o=cv2.inpaint(np.clip(t,0,255).astype(np.uint8),m.astype(np.uint8),5,cv2.INPAINT_TELEA); return o[S:2*S,S:2*S].astype(np.float32)
def eq(a):  # distribuzione uniforme 0..1
    o=np.argsort(a,axis=None,kind='stable'); r=np.empty(a.size); r[o]=np.linspace(0,1,a.size); return r.reshape(a.shape)
def eqpos(a,frac):  # solo i valori piu forti (frazione frac della superficie) diventano 0..1, il resto 0
    t=np.quantile(a,1-frac); b=np.where(a>t,a,0); r=np.zeros_like(a); nz=b>0; r[nz]=eq(b[nz])*.92+.08; return r
# ---------- legno esposto: weathered_planks (fibra verticale). Si tolgono giunte tra le assi e chiodi
L=rd('cand/weathered_planks_Diffuse.jpg')
p=L.mean(0); k=31; pp=np.r_[p[-k:],p,p[:k]]; d=p-np.convolve(pp,np.ones(k)/k,'same')[k:-k]
seam=np.zeros((S,S),np.uint8)
for x in np.where(d<-12)[0]: seam[:,max(0,x-5):x+6]=1
hp=L-wblur(L,6)
spot=((hp<-28)&(cv2.morphologyEx((hp<-28).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))>0)).astype(np.uint8)  # chiodi e fori tondi
dev=np.abs(L-wblur(L,30)); knot=cv2.morphologyEx((dev>30).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
spot2=cv2.morphologyEx((np.abs(hp)>20).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(4,4)))   # chiodi (anche col bordo chiaro)
mask=cv2.dilate(np.maximum.reduce([seam,spot,cv2.dilate(knot,np.ones((15,15),np.uint8)),spot2]),np.ones((5,5),np.uint8))
print('maschera tolta: %.1f%%'%(mask.mean()*100))
Lc=wpaint(L,mask)
# R: rilievo = alta frequenza della luminanza di un'impiallacciatura di rovere rosso (fibra marcata, senza giunte ne nodi),
#    girata in verticale e mediata lungo la fibra
O=rd('cand/red_oak_veneer_Diffuse.jpg')
if np.abs(np.diff(O,axis=1)).mean()<np.abs(np.diff(O,axis=0)).mean(): O=np.rot90(O).copy()
hf=O-wblur(O,10); hf=cv2.GaussianBlur(np.tile(hf,(3,1)),(0,0),sigmaX=.7,sigmaY=5)[S:2*S]
hf=np.tanh(hf/(2.2*np.std(hf)))
R=np.clip(128+np.round(hf*14)*8,0,255)          # 29 livelli: basta per il rilievo e si comprime molto meglio
# G: crepe = solchi scuri stretti e allungati lungo la fibra (black-hat orizzontale, poi apertura verticale)
bh=cv2.morphologyEx(np.tile(Lc,(3,3)),cv2.MORPH_BLACKHAT,np.ones((1,9),np.uint8))
bh=cv2.morphologyEx(bh,cv2.MORPH_OPEN,np.ones((19,1),np.uint8))[S:2*S,S:2*S]
bh[cv2.dilate(mask,np.ones((5,9),np.uint8))>0]=0
bh=cv2.GaussianBlur(bh,(0,0),.6); G=np.zeros_like(bh)
xs=list(np.where(np.diff(seam[0].astype(int))!=0)[0]); xs=[0]+xs+[S]
for x0,x1 in zip(xs[:-1],xs[1:]):              # stessa densita di crepe in ogni asse e in ogni fascia: niente bande ripetute
    for y0 in range(0,S,256):
        blk=bh[y0:y0+256,x0:x1]
        if blk.size and blk.max()>0: G[y0:y0+256,x0:x1]=eqpos(blk,.05)
G=G*255
# B: graffi da tre scansioni ambientCG (opacita), a direzioni diverse
sc=np.maximum.reduce([rd('acg/Scratches002/Scratches002_1K-JPG_Opacity.jpg'),rd('acg/Scratches003/Scratches003_1K-JPG_Opacity.jpg')*1.2,np.rot90(rd('acg/Scratches005/Scratches005_1K-JPG_Opacity.jpg'))*1.4])
B=eqpos(sc,.07)*255
A=np.dstack([B,G,R])   # BGR per OpenCV
# ---------- bassa frequenza
st=rd('acg/SurfaceImperfections001/SurfaceImperfections001_1K-JPG_Opacity.jpg')*.6+rd('acg/SurfaceImperfections002/SurfaceImperfections002_1K-JPG_Opacity.jpg')*.25+np.rot90(rd('acg/Fingerprints001/Fingerprints001_1K-JPG_Opacity.jpg'))*.15
Rb=eq(wblur(st,1.2))*255
Gb=eq(wblur(rd('acg/SurfaceImperfections015/SurfaceImperfections015_1K-JPG_Opacity.jpg'),1.5))*255
si=rd('acg/SurfaceImperfections008/SurfaceImperfections008_1K-JPG_Opacity.jpg')
Bb=eq(wblur(si,5)+wblur(si,30)*1.2)*255                              # alto = piu lucido / aloni larghi
Bt=np.dstack([Bb,Gb,Rb])
for name,im in (('usura_legno_a',A),('usura_legno_b',Bt)):
    for sfx,sz in ((('',1024),('_512',512)) if name.endswith('_a') else (('',512),('_256',256))):   # b e' a bassa frequenza: basta 512
        o=cv2.resize(np.clip(im,0,255).astype(np.uint8),(sz,sz),interpolation=cv2.INTER_AREA)
        cv2.imwrite(OUT+name+sfx+'.webp',o,[cv2.IMWRITE_WEBP_QUALITY,101])   # 101 = senza perdita
        print(name+sfx, os.path.getsize(OUT+name+sfx+'.webp')//1024,'KB')
