import io,json,sys,time,urllib.request,pathlib
from PIL import Image
UA={'User-Agent':'ShintoInItaliaGallery/1.0 (https://shintoinitalia.it)'}
C=json.load(open(sys.argv[1])); S=json.load(open(sys.argv[2]))
meta=json.load(open('raw/meta.json')) if pathlib.Path('raw/meta.json').exists() else {}
def get(u):
    for t in range(14):
        try:
            time.sleep(2); return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(int(e.headers.get('Retry-After') or 40)+5)
for key,idxs in S.items():
    for i in idxs:
        nome=f'{key}-{i}'
        if nome in meta: continue
        v=C[key][i]; base=v['thumb'].split('?')[0]
        for size in (['960px','500px'] if v['w']>960 else ['500px','330px']):
            try:
                im=Image.open(io.BytesIO(get(base.replace('/330px-','/'+size+'-')))).convert('RGB'); break
            except Exception as e: im=None; print(nome,size,e,flush=True)
        if im is None: continue
        im.save(f'raw/{nome}.jpg',quality=88); meta[nome]=v; json.dump(meta,open('raw/meta.json','w'),ensure_ascii=False,indent=0); print('ok',nome,im.size,flush=True)
