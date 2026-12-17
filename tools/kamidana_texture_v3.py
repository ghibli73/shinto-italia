# Materiali v3 del gioco «Costruisci il tuo kamidana»: scansioni CC0 (Poly Haven, ambientCG) -> <id>_c/_n/_r.webp a 1024 e 512.
# Stesso formato di kamidana_texture_foto.py / _acg.py: _c colore sRGB, _n normale OpenGL, _r ORM (G ruvidita, B metallo, R=255).
# Uso: python3 -I tools/kamidana_texture_v3.py <cartella foto (cand/, acg/)> <cartella di uscita>
import cv2,numpy as np,json,os,sys
SRC=sys.argv[1].rstrip('/')+'/'; OUT=sys.argv[2].rstrip('/')+'/'; os.makedirs(OUT,exist_ok=True); man={}
def lum(c): return (c[...,0]*.114+c[...,1]*.587+c[...,2]*.299)
def tint(c,mul=(1,1,1),gamma=1.0,sat=1.0):
    f=(c.astype(np.float32)/255)**gamma; g=lum(f)[...,None]; f=g+(f-g)*sat; f*=np.array(mul[::-1],np.float32); return (f.clip(0,1)*255).astype(np.uint8)
def recolor(c,lo,hi,contrast=1.0):
    g=lum(c.astype(np.float32))/255; g=(g-g.mean())*contrast+.5; g=g.clip(0,1)[...,None]
    lo=np.array(lo[::-1],np.float32); hi=np.array(hi[::-1],np.float32); return (lo+(hi-lo)*g).clip(0,255).astype(np.uint8)
def flat(c,k=.6,sig=48):   # toglie le macchie larghe che si ripetono a ogni piastrella (resta il dettaglio fine)
    f=c.astype(np.float32)+1; p=sig*3; g=cv2.copyMakeBorder(f,p,p,p,p,cv2.BORDER_WRAP); b=cv2.GaussianBlur(g,(0,0),sig)[p:-p,p:-p]
    return (f*(f.reshape(-1,3).mean(0)/b)**k-1).clip(0,255).astype(np.uint8)
def flat_n(n,k):   # attenua il rilievo della normale (k<1)
    v=n.astype(np.float32)/127.5-1; v[...,0]*=k; v[...,1]*=k; v/=np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-6); return ((v+1)*127.5).clip(0,255).astype(np.uint8)
def rot(c,n,r):
    c=np.rot90(c).copy(); r=np.rot90(r).copy(); n=np.rot90(n).copy().astype(np.float32)
    x=n[...,2].copy(); y=n[...,1].copy(); n[...,2]=255-y; n[...,1]=x; return c,n.clip(0,255).astype(np.uint8),r
def vertical(c):
    g=lum(c.astype(np.float32)); return np.abs(np.diff(g,axis=1)).mean()>np.abs(np.diff(g,axis=0)).mean()
def ph(src,ao=0):
    c=cv2.imread(SRC+'cand/%s_Diffuse.jpg'%src); n=cv2.imread(SRC+'cand/%s_nor_gl.jpg'%src); arm=cv2.imread(SRC+'cand/%s_arm.jpg'%src)
    S=c.shape[0]
    if c.shape[1]!=S: c=cv2.resize(c,(S,S),interpolation=cv2.INTER_AREA)   # scansione quasi quadrata: si stira (resta ripetibile)
    n=cv2.resize(n,(S,S)); arm=cv2.resize(arm,(S,S))
    if ao: c=(c.astype(np.float32)*(1-ao+ao*arm[...,2:3]/255.)).astype(np.uint8)
    r=arm.copy(); r[...,0]=0; r[...,2]=255; return c,n,r
def acg(src,ao=.5):
    d=SRC+'acg/%s/%s_1K-JPG_'%(src,src); c=cv2.imread(d+'Color.jpg'); n=cv2.imread(d+'NormalGL.jpg'); r=cv2.imread(d+'Roughness.jpg',0)
    m=cv2.imread(d+'Metalness.jpg',0) if os.path.exists(d+'Metalness.jpg') else np.zeros_like(r)
    if ao and os.path.exists(d+'AmbientOcclusion.jpg'): a=cv2.imread(d+'AmbientOcclusion.jpg',0); c=(c.astype(np.float32)*(1-ao+ao*a[...,None]/255.)).astype(np.uint8)
    return c,n,np.dstack([m,r,np.full_like(r,255)])
LITE={'avorio':768,'verde':768,'rosso':768,'terracotta':1024,'cortecciaChiara':1024,'rameScuro':1024}   # trama fine: file piu leggeri (il «1024» dei tessuti e' a 768 px)
def save(i,c,n,r,rep,fonte,ns=1.0,metal=0,rough=1.0,parti='',nome=''):
    qc,qn,qr=(76,74,70) if i in LITE else (84,86,80)
    for sfx,S in (('',LITE.get(i,1024)),('_512',512)):
        cc,nn,rr=[cv2.resize(a,(S,S),interpolation=cv2.INTER_AREA) for a in (c,n,r)]
        nn=flat_n(nn,1.0)   # rinormalizza dopo il ridimensionamento
        cv2.imwrite(OUT+i+'_c'+sfx+'.webp',cc,[cv2.IMWRITE_WEBP_QUALITY,qc]); cv2.imwrite(OUT+i+'_n'+sfx+'.webp',nn,[cv2.IMWRITE_WEBP_QUALITY,qn]); cv2.imwrite(OUT+i+'_r'+sfx+'.webp',rr,[cv2.IMWRITE_WEBP_QUALITY,qr])
    lin=(c.astype(np.float32)/255)**2.2; a=(lin.reshape(-1,3).mean(0)**(1/2.2)*255).astype(int)
    man[i]=dict(normalScale=ns,rough=rough,metal=metal,avg='#%02x%02x%02x'%(a[2],a[1],a[0]),rep=rep,fonte=fonte,nome=nome,parti=parti)
    print('%-15s %-26s rough %.2f metal %.2f'%(i,fonte,r[...,1].mean()/255,r[...,0].mean()/255))
def wood(i,src,rep,nome,parti='struttura,frontale',t=None,rc=None,rmul=1.0,ns=1.0,fn=None):
    c,n,r=ph(src)
    if not vertical(c): c,n,r=rot(c,n,r)
    if t: c=tint(c,**t)
    if rc: c=recolor(c,*rc)
    if rmul!=1.0: r[...,1]=(r[...,1].astype(np.float32)*rmul).clip(0,255).astype(np.uint8)
    if fn: n=flat_n(n,fn)
    save(i,c,n,r,rep,'Poly Haven: '+src,ns=ns,nome=nome,parti=parti)
# ---------------- legni
wood('ciliegio','cherry_veneer',.5,'Ciliegio',t=dict(mul=(.95,.78,.68),gamma=1.3,sat=.72))
wood('rosato','okoume_veneer',.5,'Legno chiaro rosato',t=dict(gamma=1.02))
wood('mogano','sapele_veneer_02',.5,'Legno tono mogano',t=dict(mul=(.86,.78,.74),gamma=1.6,sat=.8))
wood('frassino','ash_veneer',.5,'Frassino',parti='struttura,frontale,interno')
wood('sbiancato','washed_grey_oak_veneer',.5,'Legno sbiancato grigio argento',t=dict(sat=.1,mul=(.97,.96,.94),gamma=1.05))
wood('sugiScuro','japanese_cedar_planks',.55,'Sugi tinto scuro',t=dict(sat=.42,mul=(.74,.67,.62),gamma=1.5))
wood('venato','smoke_speckled_veneer',.5,'Legno scuro venato')
wood('laccaNera','cherry_veneer',.5,'Laccato nero, venatura visibile',parti='struttura,frontale,tetto,interno',rc=((9,8,8),(44,36,32),1.6),rmul=.32,fn=.35,ns=.6)
wood('laccaRossa','cherry_veneer',.5,'Laccato rosso, venatura visibile',parti='struttura,frontale,interno',rc=((128,24,16),(186,50,32),1.4),rmul=.38,fn=.35,ns=.6)
c,n,r=acg('Bamboo001C'); save('bambuScuro',tint(flat(c,.6),gamma=1.25,sat=.85),n,r,.45,'ambientCG: Bamboo001C',ns=1.3,nome='Canne di bambù scure',parti='parete,struttura')
# ---------------- tetti
c,n,r=acg('Metal047B'); save('rameScuro',flat(c,.75),n,r,.5,'ambientCG: Metal047B',metal=1,nome='Rame brunito',parti='tetto,oggetti')
c,n,r=ph('metasequoia_bark',ao=.45); save('cortecciaChiara',tint(c,mul=(1.1,1.04,.98),sat=.7,gamma=.8),n,r,.45,'Poly Haven: metasequoia_bark',ns=1.3,nome='Corteccia chiara',parti='tetto')
c,n,r=ph('roof_tiles_14',ao=.5); r[...,1]=(r[...,1].astype(np.float32)*.6).astype(np.uint8)
save('kawaraScuro',tint(c,sat=.06,mul=(.78,.81,.86),gamma=1.2),n,r,1.0,'Poly Haven: roof_tiles_14',ns=1.4,nome='Tegole grigio scuro',parti='tetto')
c,n,r=ph('grey_roof_tiles_02',ao=.45); save('ardesia',tint(c,sat=.35,gamma=1.1),n,r,1.0,'Poly Haven: grey_roof_tiles_02',ns=1.3,nome='Ardesia',parti='tetto')
# ---------------- metalli
c,n,r=acg('Metal007'); save('ottoneBrunito',tint(flat(c,.65),mul=(.8,.7,.52),gamma=1.45,sat=.75),n,r,.5,'ambientCG: Metal007',metal=1,nome='Ottone brunito',parti='oggetti')
c,n,r=acg('Metal015'); save('bronzo',tint(flat(c,.55),mul=(1.08,.98,.82),gamma=1.05),n,r,.5,'ambientCG: Metal015',metal=1,nome='Bronzo scuro',parti='oggetti')
c,n,r=acg('Metal046A'); save('ferro',tint(c,gamma=1.4),n,r,.5,'ambientCG: Metal046A',metal=1,nome='Ferro scuro',parti='oggetti')
c,n,r=acg('Metal055A'); save('peltro',tint(flat(c,.7),gamma=1.35,sat=.08,mul=(.96,.97,.98)),n,r,.5,'ambientCG: Metal055A',metal=1,nome='Peltro',parti='oggetti')
c,n,r=acg('Metal049A'); r[...,1]=np.maximum(r[...,1],46); save('argento',tint(c,mul=(.96,.96,.97)),n,r,.5,'ambientCG: Metal049A',metal=1,nome='Argento',parti='oggetti')
# ---------------- ceramiche
c,n,r=acg('Porcelain001'); save('smaltoCeladon',tint(c,mul=(.69,.82,.735)),n,r,.5,'ambientCG: Porcelain001',ns=.5,nome='Smalto celadon',parti='oggetti')
save('smaltoBlu',tint(c,mul=(.16,.28,.55),gamma=1.0),n,r,.5,'ambientCG: Porcelain001',ns=.5,nome='Smalto blu',parti='oggetti')
c,n,r=acg('Porcelain003'); save('smaltoNero',(c.astype(np.float32)*.6+12).astype(np.uint8),n,r,.5,'ambientCG: Porcelain003',ns=.5,nome='Ceramica nera lucida',parti='oggetti')
c,n,r=acg('Clay001'); save('terracotta',tint(c,gamma=.95),n,r,.5,'ambientCG: Clay001',ns=.8,nome='Terracotta non smaltata',parti='oggetti')
# ---------------- tessuti
c,n,r=acg('Fabric036'); save('avorio',recolor(c,(200,188,164),(242,234,214),1.8),n,r,1.5,'ambientCG: Fabric036',nome='Tessuto avorio',parti='interno')
c,n,r=ph('velour_velvet'); save('rosso',tint(c,gamma=1.12,mul=(.96,.9,.92)),n,r,1.2,'Poly Haven: velour_velvet',nome='Velluto rosso',parti='interno')
c,n,r=acg('Fabric039'); save('verde',recolor(c,(18,42,30),(64,100,74),1.8),n,r,1.5,'ambientCG: Fabric039',nome='Tessuto verde scuro',parti='interno')
# ---------------- pareti
c,n,r=ph('beige_wall_001'); save('sabbia',tint(c,mul=(1.16,1.1,.98),gamma=.8),n,r,.2,'Poly Haven: beige_wall_001',ns=.6,nome='Intonaco color sabbia',parti='parete')
c,n,r=ph('wood_plank_wall',ao=.4); save('doghe',c,n,r,.5,'Poly Haven: wood_plank_wall',ns=1.0,nome='Doghe di legno scuro',parti='parete')
c,n,r=acg('Paper006'); save('cartaFibre',recolor(c,(196,184,160),(246,240,226),3.2),n,r,.6,'ambientCG: Paper006',ns=.8,nome='Carta con fibre',parti='parete,interno')
json.dump(man,open(OUT+'manifest_v3.json','w'),indent=1,ensure_ascii=False)
print(len(man),'materiali', sum(os.path.getsize(OUT+f) for f in os.listdir(OUT) if f.endswith('.webp'))/1e3,'KB')
