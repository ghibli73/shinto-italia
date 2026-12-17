# Converte le scansioni ambientCG (CC0) nel formato del gioco: <id>_c/_n/_r.webp a 1024 e 512.
import cv2,numpy as np,json,os,sys
OUT=sys.argv[1] if len(sys.argv)>1 else '../tex_photo/'; man={}
def lum(c): return (c[...,0]*.114+c[...,1]*.587+c[...,2]*.299)
def tint(c,mul=(1,1,1),gamma=1.0,sat=1.0):
    f=(c.astype(np.float32)/255)**gamma; g=lum(f)[...,None]; f=g+(f-g)*sat; f*=np.array(mul[::-1],np.float32); return (f.clip(0,1)*255).astype(np.uint8)
def conv(i,src,rep,metal,ns=1.0,rough=1.0,t=None):
    d='acg/%s/%s_1K-JPG_'%(src,src); c=cv2.imread(d+'Color.jpg'); n=cv2.imread(d+'NormalGL.jpg'); r=cv2.imread(d+'Roughness.jpg',0)
    m=cv2.imread(d+'Metalness.jpg',0) if os.path.exists(d+'Metalness.jpg') else np.zeros_like(r)
    ao=cv2.imread(d+'AmbientOcclusion.jpg',0) if os.path.exists(d+'AmbientOcclusion.jpg') else None
    if ao is not None: c=(c.astype(np.float32)*(.5+.5*ao[...,None]/255)).astype(np.uint8)
    if t: c=tint(c,**t)
    orm=np.dstack([m,r,np.full_like(r,255)])   # BGR: B=metal, G=rough, R=255
    for sfx,S in (('',1024),('_512',512)):
        cc,nn,rr=[cv2.resize(a,(S,S),interpolation=cv2.INTER_AREA) for a in (c,n,orm)]
        if S==512:
            v=nn.astype(np.float32)/127.5-1; v/=np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-6); nn=((v+1)*127.5).clip(0,255).astype(np.uint8)
        cv2.imwrite(OUT+i+'_c'+sfx+'.webp',cc,[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite(OUT+i+'_n'+sfx+'.webp',nn,[cv2.IMWRITE_WEBP_QUALITY,86]); cv2.imwrite(OUT+i+'_r'+sfx+'.webp',rr,[cv2.IMWRITE_WEBP_QUALITY,80])
    lin=(c.astype(np.float32)/255)**2.2; a=(lin.reshape(-1,3).mean(0)**(1/2.2)*255).astype(int)
    man[i]=dict(normalScale=ns,rough=rough,metal=metal,avg='#%02x%02x%02x'%(a[2],a[1],a[0]),rep=rep,fonte='ambientCG: '+src)
    print(i,src,'rough medio %.2f metal medio %.2f'%(r.mean()/255,m.mean()/255))
conv('rame','Metal047A',.5,1,t=dict(gamma=1.15))
conv('verderame','Metal058B',.6,1,t=dict(gamma=1.45,sat=1.15))
conv('ottone','Metal007',.5,1)
conv('oro','Foil002',.6,1,ns=1.2,t=dict(mul=(1.0,.86,.5),gamma=1.15))
conv('washi','Paper001',.6,0,ns=.8,t=dict(mul=(1.0,.985,.94)))
json.dump(man,open(OUT+'manifest_acg.json','w'),indent=1)
