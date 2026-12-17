# Converte le scansioni Poly Haven (CC0) nel formato del gioco: <id>_c/_n/_r.webp a 1024 e 512.
import cv2,numpy as np,json,os
OUT='../tex_photo/'; man={}
def lum(c): return (c[...,0]*.114+c[...,1]*.587+c[...,2]*.299)
def rot(c,n,r):
    c=np.rot90(c).copy(); r=np.rot90(r).copy(); n=np.rot90(n).copy().astype(np.float32)
    x=n[...,2].copy(); y=n[...,1].copy()        # BGR: R=x, G=y
    n[...,2]=255-y; n[...,1]=x; return c,n.clip(0,255).astype(np.uint8),r
def save(i,c,n,r,**k):
    for sfx,S in (('',1024),('_512',512)):
        cc,nn,rr=[cv2.resize(a,(S,S),interpolation=cv2.INTER_AREA) for a in (c,n,r)]
        if S==512:
            v=nn.astype(np.float32)/127.5-1; v/=np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-6); nn=((v+1)*127.5).clip(0,255).astype(np.uint8)
        cv2.imwrite(OUT+i+'_c'+sfx+'.webp',cc,[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite(OUT+i+'_n'+sfx+'.webp',nn,[cv2.IMWRITE_WEBP_QUALITY,86]); cv2.imwrite(OUT+i+'_r'+sfx+'.webp',rr,[cv2.IMWRITE_WEBP_QUALITY,80])
    lin=(c.astype(np.float32)/255)**2.2; a=(lin.reshape(-1,3).mean(0)**(1/2.2)*255).astype(int)
    man[i]=dict(normalScale=k.get('ns',1.0),rough=k.get('rough',1.0),metal=0,avg='#%02x%02x%02x'%(a[2],a[1],a[0]),rep=k['rep'],src=k['src'])
def load(src):
    c=cv2.imread('cand/%s_Diffuse.jpg'%src); n=cv2.imread('cand/%s_nor_gl.jpg'%src); arm=cv2.imread('cand/%s_arm.jpg'%src)
    return c,n,arm   # arm BGR: B=metal, G=rough, R=ao
def grain_vertical(c):
    g=lum(c.astype(np.float32)); return np.abs(np.diff(g,axis=1)).mean()>np.abs(np.diff(g,axis=0)).mean()
def orm(arm,ao=1.0,metal=None):
    r=arm.copy(); r[...,0]=0 if metal is None else metal; r[...,2]=255; return r
def bake_ao(c,arm,k): 
    a=arm[...,2:3].astype(np.float32)/255; return (c.astype(np.float32)*(1-k+k*a)).clip(0,255).astype(np.uint8)
def tint(c,mul=(1,1,1),gamma=1.0,sat=1.0):
    f=(c.astype(np.float32)/255)**gamma; g=lum(f)[...,None]; f=g+(f-g)*sat; f*=np.array(mul[::-1],np.float32); return (f.clip(0,1)*255).astype(np.uint8)
def recolor(c,lo,hi,contrast=1.0):
    g=lum(c.astype(np.float32))/255; g=(g-g.mean())*contrast+.5; g=g.clip(0,1)[...,None]
    lo=np.array(lo[::-1],np.float32); hi=np.array(hi[::-1],np.float32); return (lo+(hi-lo)*g).clip(0,255).astype(np.uint8)
def wood(i,src,rep,**k):
    c,n,arm=load(src); r=orm(arm)
    if not grain_vertical(c): c,n,r=rot(c,n,r); print(i,'ruotata')
    if 'tint' in k: c=tint(c,**k['tint'])
    save(i,c,n,r,rep=rep,src=src,ns=k.get('ns',1.0),rough=k.get('rough',1.0))
wood('hinoki','hinoki_planks',.5,tint=dict(mul=(1.12,1.1,1.02),gamma=.9))
wood('hinokiAntico','teak_veneer',.5)
wood('sugi','japanese_cedar_planks',.55,tint=dict(sat=.8,mul=(1,1,1.05)))
wood('keyaki','oak_veneer_01',.45,tint=dict(mul=(1.02,.9,.78),gamma=1.15,sat=1.15))
wood('kiri','white_maple_veneer',.5,tint=dict(mul=(.98,.97,.95),gamma=1.1))
wood('noce','wood_table_001',.5,tint=dict(mul=(1.12,1.2,1.25),gamma=.85,sat=.6))
wood('yakisugi','flamed_black_veneer',.5,tint=dict(mul=(.5,.5,.5),gamma=1.3),ns=1.6)
for i,src,rep,k,ns in (('kaya','thatch_roof_angled',.8,.55,1.6),('hiwada','japanese_cedar_bark',.6,.5,1.3),('kokera','roof_slates_02',1.1,.45,1.3)):
    c,n,arm=load(src); c=bake_ao(c,arm,k)
    if i=='kaya':
        g=lum(c.astype(np.float32))/255; g=((g-g.mean())*2.3+.5).clip(0,1); xs=[0,.3,.6,1]; st=[(40,28,14),(150,118,62),(205,176,108),(236,218,160)]
        c=np.stack([np.interp(g,xs,[q[ch] for q in st]) for ch in (2,1,0)],axis=2).astype(np.uint8)
    if i=='kokera': c=tint(c,mul=(1.12,1.0,.84),gamma=1.0,sat=1.1)
    save(i,c,n,orm(arm),rep=rep,src=src,ns=ns)
c,n,arm=load('roof_tiles_14'); c=bake_ao(c,arm,.5); c=tint(c,sat=.08,mul=(.95,1.0,1.06),gamma=.85); r=orm(arm); r[...,1]=(r[...,1].astype(np.float32)*.6).astype(np.uint8)
save('kawara',c,n,r,rep=1.0,src='roof_tiles_14',ns=1.4)
c,n,arm=load('white_stucco'); save('parete',tint(c,mul=(1.0,.985,.94)),n,orm(arm),rep=.25,src='white_stucco',ns=.6)
save('bianco',tint(c,mul=(1.06,1.05,1.02),gamma=.8),n,orm(arm),rep=.5,src='white_stucco',ns=.5)
c,n,arm=load('rock_surface'); save('pietra',tint(c,sat=.12,mul=(1.25,1.27,1.27),gamma=.8),n,orm(arm),rep=.6,src='rock_surface',ns=1.2)
c,n,arm=load('crepe_satin'); save('murasaki',recolor(c,(52,22,66),(128,74,150),3.0),n,orm(arm),rep=1.5,src='crepe_satin',ns=1.0)
c,n,arm=load('rough_linen'); save('indaco',recolor(c,(18,34,66),(58,92,140),2.2),n,orm(arm),rep=1.5,src='rough_linen',ns=1.2)
c,n,arm=load('clay_plaster'); save('terra',tint(c,mul=(1.25,1.2,1.1),gamma=.8),n,orm(arm),rep=.3,src='clay_plaster',ns=.9)
c,n,arm=load('plastered_wall'); save('grigio',c,n,orm(arm),rep=.3,src='plastered_wall',ns=.9)
c,n,arm=load('bamboo_wall'); c=bake_ao(c,arm,.5); save('bambu',c,n,orm(arm),rep=.45,src='bamboo_wall',ns=1.3)
json.dump(man,open(OUT+'manifest_photo.json','w'),indent=1)
ids=list(man); T=256; sh=np.zeros((2*T*2,T*2*((len(ids)+1)//2),3),np.uint8)
for k,i in enumerate(ids):
    im=cv2.resize(cv2.imread(OUT+i+'_c_512.webp'),(T,T)); t=np.tile(im,(2,2,1)); r_,c_=k%2,k//2
    sh[r_*2*T:(r_+1)*2*T,c_*2*T:(c_+1)*2*T]=t; cv2.putText(sh,i,(c_*2*T+6,r_*2*T+20),cv2.FONT_HERSHEY_SIMPLEX,.6,(255,255,255),2); cv2.putText(sh,i,(c_*2*T+6,r_*2*T+20),cv2.FONT_HERSHEY_SIMPLEX,.6,(0,0,0),1)
cv2.imwrite('sheet_final.jpg',cv2.resize(sh,(sh.shape[1]//2,sh.shape[0]//2),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,85]); print(len(ids),'ok', sum(os.path.getsize(OUT+f) for f in os.listdir(OUT))/1e6,'MB')
