"""Inserisce in templi.html le gallerie da scelte.json (idempotente), il visore, i crediti in fondo
e aggiorna redazione/grafica/registro.json."""
import html, json, re, pathlib, datetime

SITO = pathlib.Path('/home/claude/shinto-italia')
P = SITO / 'templi.html'
s = P.read_text(encoding='utf-8')
scelte = json.load(open('/home/claude/shinto-italia/redazione/grafica/galleria/scelte.json'))
e = lambda x: html.escape(x, quote=True)

def credito(v):
    lic = v['licenza'] or 'licenza indicata su Commons'
    return f"Foto di {v['autore'] or 'autore indicato su Commons'} · {lic} · Wikimedia Commons"

# ---- CSS (una volta) ----
CSS = """
/* ---------- galleria foto dei santuari + visore ---------- */
.db-gal{ display:grid; grid-template-columns:repeat(4,1fr); gap:6px; margin-top:12px; }
.gal-mini{ position:relative; padding:0; border:1px solid var(--paper-line); border-radius:7px; overflow:hidden;
  aspect-ratio:4/3; background:#e8dcc0; cursor:zoom-in; transition:transform .3s var(--ease), border-color .3s var(--ease); }
.gal-mini img{ display:block; width:100%; height:100%; object-fit:cover; }
.gal-mini:hover, .gal-mini:focus-visible{ transform:translateY(-2px); border-color:var(--torii); }
.gal-mini:focus-visible{ outline:3px solid var(--torii); outline-offset:2px; }
.visore{ border:0; padding:0; margin:auto; max-width:min(1040px,94vw); width:100%; background:transparent; color:#fff8ea; overflow:visible; }
.visore::backdrop{ background:rgba(14,12,20,.96); }
.visore figure{ margin:0; }
.visore img{ display:block; width:100%; height:auto; max-height:76vh; object-fit:contain; border-radius:10px; background:#14101f; }
.visore figcaption{ margin-top:12px; font-size:15px; line-height:1.55; text-align:center; }
.visore .v-cred{ display:block; margin-top:6px; font:12px/1.5 'JetBrains Mono',monospace; color:#cfc4ac; }
.visore .v-cred a{ color:#f4e6c4; }
.visore .v-bar{ display:flex; justify-content:center; align-items:center; gap:10px; margin-top:12px; }
.visore button{ min-width:44px; min-height:44px; border-radius:22px; border:1px solid rgba(255,248,234,.35);
  background:rgba(255,248,234,.08); color:#fff8ea; font-size:18px; cursor:pointer; }
.visore button:hover, .visore button:focus-visible{ background:rgba(255,248,234,.2); }
.visore .v-n{ font:12px 'JetBrains Mono',monospace; color:#cfc4ac; min-width:48px; text-align:center; }
.visore .v-chiudi{ position:absolute; top:-52px; right:0; }
@media (max-width:640px){ .db-gal{ clear:both; padding-top:4px; } .visore .v-chiudi{ top:-50px; } }
@media print{ .db-gal, .visore{ display:none !important; } }
.note-pagina details{ margin-top:4px; } .note-pagina summary{ cursor:pointer; font-size:14px; color:var(--sumi-soft); }
.note-pagina .crediti li{ font-size:13px; }
"""
if 'galleria foto dei santuari' not in s:
    s = s.replace('</style>\n<style id="blocco-comune">', CSS + '</style>\n<style id="blocco-comune">', 1)

# ---- gallerie ----
for slug, foto in scelte.items():
    art = f'<article class="db" id="santuario-{slug}"'
    i = s.index(art)
    fine = s.index('</article>', i)
    blocco = s[i:fine]
    nome = re.search(r'data-titolo="([^"]+)"', blocco).group(1)
    blocco = re.sub(r'\n\s*<div class="db-gal".*?</div><!--/gal-->', '', blocco, flags=re.S)
    bott = []
    for k, v in enumerate(foto, 1):
        bott.append(
            f'<button type="button" class="gal-mini" data-grande="{v["grande"]}" data-w="{v["larghezza"]}" data-h="{v["altezza"]}" '
            f'data-did="{e(v["didascalia"])}" data-cred="{e(credito(v))}" data-fonte="{e(v["pagina"])}" '
            f'aria-label="Ingrandisci la foto {k} di {len(foto)}: {e(v["didascalia"])}">'
            f'<img src="{v["file"]}" alt="{e(v["didascalia"])}" width="240" height="180" loading="lazy" decoding="async"></button>')
    gal = (f'\n          <div class="db-gal" role="group" aria-label="Foto di {e(nome)}">'
           + ''.join(bott) + '</div><!--/gal-->')
    if '<p class="db-fonte">' in blocco:
        blocco = re.sub(r'(<p class="db-fonte">.*?</p>)', lambda m: m.group(1) + gal, blocco, count=1, flags=re.S)
    else:  # schede senza fonte: galleria prima delle etichette
        blocco = blocco.replace('\n          <div class="db-tag">', gal + '\n          <div class="db-tag">', 1)
    s = s[:i] + blocco + s[fine:]

# ---- visore (una volta, prima della chiusura di main) ----
VIS = """<dialog class="visore" id="visore" aria-label="Foto ingrandita">
  <button type="button" class="v-chiudi" data-v="chiudi" aria-label="Chiudi">✕</button>
  <figure><img id="v-img" src="" alt="" width="960" height="640"><figcaption><span id="v-did"></span><span class="v-cred" id="v-cred"></span></figcaption></figure>
  <div class="v-bar"><button type="button" data-v="-1" aria-label="Foto precedente">←</button><span class="v-n" id="v-n" aria-live="polite"></span><button type="button" data-v="1" aria-label="Foto successiva">→</button></div>
</dialog>
"""
if 'id="visore"' not in s:
    s = s.replace('\n</main>', '\n' + VIS + '</main>', 1)

JS = """<script>
/* ---------- Galleria foto dei santuari: visore ---------- */
(function(){
  var d=document.getElementById('visore'); if(!d||!d.showModal) return;
  var img=document.getElementById('v-img'), did=document.getElementById('v-did'),
      cred=document.getElementById('v-cred'), num=document.getElementById('v-n'), gruppo=[], i=0, da=null;
  function mostra(){
    var b=gruppo[i]; img.src=b.dataset.grande; img.alt=b.dataset.did;
    img.width=+b.dataset.w; img.height=+b.dataset.h; did.textContent=b.dataset.did;
    cred.textContent=b.dataset.cred+' · ';
    var a=document.createElement('a'); a.href=b.dataset.fonte; a.target='_blank'; a.rel='noopener';
    a.textContent='pagina della foto ↗'; cred.appendChild(a);
    num.textContent=(i+1)+' / '+gruppo.length;
  }
  function vai(p){ i=(i+p+gruppo.length)%gruppo.length; mostra(); }
  document.addEventListener('click',function(ev){
    var b=ev.target.closest('.gal-mini'); if(!b) return;
    gruppo=[].slice.call(b.parentNode.querySelectorAll('.gal-mini')); i=gruppo.indexOf(b); da=b;
    mostra(); d.showModal();
  });
  d.addEventListener('click',function(ev){
    var c=ev.target.closest('[data-v]');
    if(c){ c.dataset.v==='chiudi'?d.close():vai(+c.dataset.v); return; }
    if(ev.target===d) d.close();
  });
  d.addEventListener('keydown',function(ev){
    if(ev.key==='ArrowRight') vai(1); else if(ev.key==='ArrowLeft') vai(-1);
  });
  var x0=null;
  d.addEventListener('touchstart',function(ev){ x0=ev.touches[0].clientX; },{passive:true});
  d.addEventListener('touchend',function(ev){
    if(x0===null) return; var dx=ev.changedTouches[0].clientX-x0; x0=null;
    if(Math.abs(dx)>50) vai(dx<0?1:-1);
  });
  d.addEventListener('close',function(){ img.removeAttribute('src'); if(da) da.focus(); });
})();
</script>
"""
if 'Galleria foto dei santuari: visore' not in s:
    s = s.replace('\n<script defer src=\'https://static.cloudflareinsights.com', '\n' + JS + '<script defer src=\'https://static.cloudflareinsights.com', 1)

# ---- note in fondo ----
s = re.sub(r'\n    <li id="note-foto">.*?</li><!--/note-foto-->', '', s, flags=re.S)
righe = []
for slug, foto in scelte.items():
    for v in foto:
        righe.append(f'<li>{e(v["didascalia"])}: {e(credito(v))}, <a href="{e(v["pagina"])}" target="_blank" rel="noopener">pagina della foto</a>.</li>')
NOTA = ('\n    <li id="note-foto">Le foto dei santuari sono fotografie reali prese da Wikimedia Commons, con licenza libera. '
        'Autore e licenza compaiono quando apri una foto e qui sotto.'
        '<details><summary>Crediti delle foto (' + str(len(righe)) + ')</summary><ul class="crediti">'
        + ''.join(righe) + '</ul></details></li><!--/note-foto-->')
s = s.replace('non riproduce un documento né un luogo reale.</li>', 'non riproduce un documento né un luogo reale.</li>' + NOTA, 1)
P.write_text(s, encoding='utf-8')

# ---- registro immagini ----
R = SITO / 'redazione/grafica/registro.json'
reg = json.load(open(R, encoding='utf-8'))
oggi = datetime.date.today().isoformat()
nuovi = {}
for slug, foto in scelte.items():
    for v in foto:
        for f in (v['file'], v['grande']):
            nuovi[f] = dict(file=f, tipo='documento', origine=f"Wikimedia Commons: {v['pagina']} (ridimensionata e convertita in WebP)",
                            licenza=v['licenza'], autore=v['autore'], data=oggi,
                            uso=f"templi.html, galleria della scheda santuario-{slug}: {v['didascalia']}")
reg['immagini'] = [x for x in reg['immagini'] if x['file'] not in nuovi] + list(nuovi.values())
json.dump(reg, open(R, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(R, 'a').write('\n')
print('ok:', sum(len(f) for f in scelte.values()), 'foto,', len(scelte), 'santuari')
