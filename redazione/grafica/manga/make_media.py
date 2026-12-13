# -*- coding: utf-8 -*-
import json, pathlib
from PIL import Image
SITO=pathlib.Path('/home/claude/shinto-italia'); DEST=SITO/'media'/'manga'; DEST.mkdir(exist_ok=True)
M=json.load(open('raw/meta.json'))
# chiave: (raw, fx, fy, alt, autore_forzato)
S={
"amaterasu":("amaterasu-6",.5,.5,"Amaterasu esce dalla grotta: stampa di Shunsai Toshimasa, 1889","Shunsai Toshimasa"),
"susanoo":("susanoo-4",.5,.5,"Susanoo uccide il serpente a otto teste: stampa di Tsukioka Yoshitoshi","Tsukioka Yoshitoshi"),
"izanagi":("izanagi-2",.5,.3,"Izanagi e Izanami creano le isole: dipinto di Kobayashi Eitaku, 1885 circa","Kobayashi Eitaku"),
"yamato":("yamato-6",.5,.3,"Yamato Takeru con la spada Kusanagi: stampa di Ogata Gekkō","Ogata Gekkō"),
"tesori":("tesori-0",.5,.5,"Specchio, spada e gioiello: ricostruzione moderna, i tre tesori veri non sono mai stati mostrati","Kikutake Wakasa"),
"inari":("inari-2",.5,.78,"Fuochi di volpe a Ōji la notte di Capodanno: stampa di Utagawa Hiroshige, 1857","Utagawa Hiroshige"),
"fortuna":("fortuna-0",.5,.5,"I sette dei della fortuna: stampa di Utagawa Kuniyoshi","Utagawa Kuniyoshi"),
"miko":("miko-1",.5,.45,"Due miko danzano l'Urayasu no Mai, una danza kagura","Mikomai"),
"santuario":("santuario-4",.5,.55,"L'alba al santuario Kanda Myōjin: stampa di Utagawa Hiroshige, 1857","Utagawa Hiroshige"),
"harae":("harae-8",.5,.5,"Le «rocce sposate» di Futami, unite da una corda sacra shimenawa","Jean-Pierre Dalbéra"),
"matsuri":("matsuri-0",.5,.72,"Il corteo di una festa per le strade di Edo: stampa di Utagawa Hirokage","Utagawa Hirokage"),
"parata":("parata-7",.5,.5,"La parata notturna dei cento demoni, da un dipinto giapponese",""),
"oni":("oni-5",.62,.5,"Un oni assale un guerriero: particolare di una stampa giapponese dell'Ottocento",""),
"kappa":("kappa-3",.5,.62,"Un kappa, dal rotolo Bakemono no e, 1700 circa","Brigham Young University, collezione Harry F. Bruning"),
"tengu":("tengu-7",.3,.5,"Il giovane Ushiwakamaru si allena con i tengu: stampa di Utagawa Kuniyoshi","Utagawa Kuniyoshi"),
"tsukumogami":("tsukumogami-0",.42,.5,"Oggetti che hanno preso vita, da un rotolo della parata dei cento demoni",""),
"neko":("neko-3",.5,.72,"La gatta strega di Okabe: stampa di Utagawa Kuniyoshi","Utagawa Kuniyoshi"),
"yurei":("yurei-1",.6,.5,"Un fantasma, disegno attribuito a Katsushika Hokusai","Katsushika Hokusai (attribuzione)"),
"onmyoji":("onmyoji-4",.5,.38,"Abe no Seimei e il rivale Ashiya Dōman negli Hokusai Manga, volume 11","Katsushika Hokusai"),
"foresta":("foresta-0",.5,.5,"Un albero sacro cinto dalla corda shimenawa","SC36"),
"montagna":("montagna-1",.6,.45,"Il Fuji rosso: stampa di Katsushika Hokusai, 1830 circa","Katsushika Hokusai"),
"acqua":("acqua-2",.5,.5,"Drago fra le onde: dipinto di Katsushika Hokusai per un carro da festa, Obuse","Katsushika Hokusai"),
"l-suga":("l-suga-5",.5,.5,"La scalinata del santuario Suga a Yotsuya, Tokyo",None),
"l-washinomiya":("l-washinomiya-0",.5,.5,"Il torii del santuario Washinomiya",None),
"l-kanda":("l-kanda-0",.5,.5,"La porta Zuishinmon del Kanda Myōjin",None),
"l-hida":("l-hida-2",.5,.5,"I magazzini bianchi lungo il canale Seto a Hida-Furukawa",None),
"l-hikawa":("l-hikawa-5",.5,.5,"Il torii dello Hikawa Jinja di Azabu",None),
"l-tadasu":("l-tadasu-0",.5,.5,"Il bosco Tadasu no Mori, al santuario Shimogamo",None),
"l-oarai":("l-oarai-0",.5,.55,"Il torii sugli scogli dell'Ōarai Isosaki Jinja",None),
"l-shirakawa":("l-shirakawa-5",.5,.5,"L'ingresso dello Shirakawa Hachiman Jinja",None),
"l-yakushima":("l-yakushima-2",.5,.5,"La foresta di muschio di Shiratani Unsuikyō, Yakushima",None),
"l-omi":("l-omi-0",.6,.5,"La porta a torre dell'Ōmi Jingū",None),
"l-aratate":("l-aratate-1",.5,.5,"La sala di preghiera dell'Aratate Jinja a Takachiho",None),
"hokusai-manga":("hokusai-manga-0",None,None,"Una doppia pagina degli Hokusai Manga, volume 4: bagnanti e nuotatori","Katsushika Hokusai"),
"choju":("choju-0",None,None,"Rane e conigli lottano a sumo: rotolo Chōjū-jinbutsu-giga, XII secolo",""),
}
import sys
if pathlib.Path('raw/tanuki-1.jpg').exists(): S["tanuki"]=("tanuki-1",.5,.62,"La teiera-tanuki del tempio Morin-ji: stampa di Tsukioka Yoshitoshi","Tsukioka Yoshitoshi")
out={}
for k,(raw,fx,fy,alt,aut) in S.items():
    im=Image.open(f'raw/{raw}.jpg').convert('RGB'); w,h=im.size
    if k=='kappa':
        from PIL import ImageOps, ImageEnhance
        im=im.crop((int(w*.28),int(h*.48),int(w*.80),int(h*.94))); im=ImageEnhance.Contrast(ImageOps.autocontrast(im,cutoff=1)).enhance(1.25); w,h=im.size
    if fx is None:
        im.thumbnail((960,960)); fuoco=''
    else:
        r=4/3
        if w/h>r: nw=int(h*r); x=int((w-nw)*fx); im=im.crop((x,0,x+nw,h))
        else: nh=int(w/r); y=int((h-nh)*fy); im=im.crop((0,y,w,y+nh))
        im=im.resize((560,420),Image.LANCZOS)
    f=DEST/f'{k}.webp'; im.save(f,'WEBP',quality=66,method=6)
    m=M[raw]
    out[k]=dict(file=f'media/manga/{k}.webp',alt=alt,autore=(m['autore'] if aut is None else aut),licenza=m['licenza'].replace('Public domain','Pubblico dominio'),licenza_url=m['licenza_url'],pagina=m['pagina'],titolo=m['titolo'],larghezza=im.size[0],altezza=im.size[1])
# foto riusate dalla galleria dei santuari
G=json.load(open(SITO/'redazione/grafica/galleria/scelte.json'))
def riuso(k,slug,n,alt,fuoco=''):
    v=G[slug][n-1]; out[k]=dict(file=v['grande'],alt=alt,autore=v['autore'],licenza=v['licenza'],licenza_url=v['licenza_url'],pagina=v['pagina'],titolo=v['titolo'],larghezza=v['larghezza'],altezza=v['altezza'],fuoco=fuoco)
riuso("okuninushi","izumo-taisha",3,"La grande corda sacra del santuario di Izumo")
riuso("s-fushimi","fushimi-inari-taisha",1,"I tunnel di torii del Fushimi Inari Taisha, Kyoto")
riuso("s-suwa","suwa-taisha",3,"L'ingresso del santuario di Suwa")
riuso("s-itsukushima","itsukushima-jinja",1,"Il torii nel mare di Itsukushima")
riuso("s-izumo","izumo-taisha",1,"La sala di preghiera del santuario di Izumo")
riuso("s-kumano","kumano-hongu-taisha",1,"Le sale del Kumano Hongū Taisha")
d=json.load(open('sorgente.json')); d['immagini']=out
IMG={"inari-konkon":"s-fushimi","elusive-samurai":"s-suwa","heike":"s-itsukushima","kamiari":"s-izumo","red-data-girl":"s-kumano","lucky-star":"l-washinomiya","love-live":"l-kanda","girls-panzer":"l-oarai","chihayafuru":"l-omi","your-name":"l-suga","sailor-moon":"l-hikawa","uchoten":"l-tadasu","higurashi":"l-shirakawa","mononoke-hime":"l-yakushima","oshi-no-ko":"l-aratate"}
LT={'inari-konkon':'Fushimi Inari Taisha','elusive-samurai':'Suwa Taisha','heike':'Itsukushima Jinja','kamiari':'Izumo Taisha','love-live':'Kanda Myōjin','girls-panzer':'Ōarai Isosaki Jinja','red-data-girl':'Kumano Hongū Taisha','uchoten':'Shimogamo Jinja','kenshin':'Storia','hi-izuru':'Storia','oshi-no-ko':'Kami › Ame-no-Uzume','yatagarasu':'Kami › Yatagarasu','twin-star':'Rituali › Purificazione','yamato-takeru-yasuhiko':'Leggende › Yamato Takeru','sasami':'Leggende › Amaterasu','summer-time':'Leggende › Izanagi e Izanami','orochi-film':'Leggende › Susanoo','lost-voices':'Leggende › Izanagi e Izanami'}
d['evidenza']=['citta-incantata','your-name','noragami','natsume','totoro','mononoke-hime','kamisama-kiss','kitaro','inuyasha','demon-slayer','sailor-moon','naruto']
for o in d['opere']:
    if o['id']=='kamiari': o['it']=''
    if o['id'] in LT: o['link_t']=LT[o['id']]
    if o['id'] in IMG: o['img']=IMG[o['id']]
    if not o.get('link'): o.pop('link',None)
json.dump(d,open(SITO/'redazione/dati/manga-sorgente.json','w'),ensure_ascii=False,indent=1)
print(len(out),'immagini;', 'tanuki' in out)
import os; print(sum(os.path.getsize(DEST/x) for x in os.listdir(DEST))//1024,'KB')
