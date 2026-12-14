import json, re, sys, time, urllib.parse, urllib.request
UA={'User-Agent':'ShintoInItaliaGallery/1.0 (https://shintoinitalia.it)'}
import os
Q=json.load(open(sys.argv[1])); out=json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}
Q={k:v for k,v in Q.items() if len(out.get(k,[]))<int(sys.argv[3] if len(sys.argv)>3 else 1)}
for nome,ricerche in Q.items():
    voci,visti=[],set()
    for q in ricerche:
        u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=7,prop='imageinfo',iiprop='url|size|extmetadata|mime',iiurlwidth=330,iiextmetadatafilter='Artist|LicenseShortName|LicenseUrl|DateTimeOriginal|ImageDescription'))
        r=None
        for t in range(6):
            time.sleep(3)
            try: r=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()); break
            except urllib.error.HTTPError as e:
                time.sleep(int(e.headers.get('Retry-After') or 20)+2)
            except Exception as e: print(nome,q,e); break
        if not r: continue
        for p in sorted(r.get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',0)):
            ii=p['imageinfo'][0]
            if p['title'] in visti or ii.get('mime') not in('image/jpeg','image/png'): continue
            visti.add(p['title']); m=ii.get('extmetadata',{}); cl=lambda k,n: re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',m.get(k,{}).get('value',''))).strip()[:n]
            voci.append(dict(titolo=p['title'],w=ii['width'],h=ii['height'],thumb=ii['thumburl'],pagina=ii['descriptionurl'],autore=cl('Artist',90),licenza=cl('LicenseShortName',30),licenza_url=m.get('LicenseUrl',{}).get('value',''),data=cl('DateTimeOriginal',30),desc=cl('ImageDescription',110)))
    out[nome]=voci
    print('##',nome)
    for k,v in enumerate(voci): print(f" {k} {v['titolo'][5:75]} | {v['w']}x{v['h']} | {v['licenza']} | {v['autore'][:35]} | {v['desc'][:70]}")
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
