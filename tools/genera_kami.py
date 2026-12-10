#!/usr/bin/env python3
"""Compendio dei kami: una sola sorgente, due prodotti.

Sorgente:  redazione/dati/kami-sorgente.json  (si modifica solo questa)
Prodotti:  le parti di kami.html fra <!-- GEN:nome --> e <!-- /GEN:nome -->, più title e description
           il numero dei kami in index.html (elementi con data-n-kami)
           redazione/dati/kami.json           (elenco piatto per la redazione)

Uso (dalla radice del repository):
  python3 tools/genera_kami.py              scrive kami.html e kami.json
  python3 tools/genera_kami.py --controlla  non scrive: esce con 1 se i prodotti non sono allineati

Il numero N del titolo («Qui ne raccontiamo N») non si scrive mai a mano: è il numero delle schede
il cui tipo non è «divinità di origine buddhista, cinese o sincretica».
Solo libreria standard.
"""
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True
RADICE = Path(__file__).resolve().parent.parent
SORGENTE = RADICE / "redazione" / "dati" / "kami-sorgente.json"
PAGINA = RADICE / "kami.html"
USCITA = RADICE / "redazione" / "dati" / "kami.json"

ALTRA_ORIGINE = "divinità di origine buddhista, cinese o sincretica"
TIPI = {
    "kami": "kami",
    "kami (tipo della religione popolare)": "tipo di kami della religione popolare",
    "gruppo di kami": "gruppo di kami",
    "figura storica divinizzata": "figura storica divinizzata",
    ALTRA_ORIGINE: ALTRA_ORIGINE,
}
AVVISO_ORIGINE = ("Non è un kami di origine shinto: è una divinità di origine buddhista, cinese o sincretica, "
                  "entrata nei culti giapponesi.")
IN_VETRINA = ["amaterasu", "susanoo", "inari", "okuninushi", "ebisu"]   # le cinque carte scritte nella pagina per chi non ha JS
TORII = '<svg class="ic" viewBox="0 0 20 20" aria-hidden="true"><use href="#ic-torii"/></svg>'


def e(t):
    return html.escape(t, quote=True)


def vis(nome):
    """Nome come si vede: trattino non separabile, così il nome non si spezza a fine riga."""
    return e(nome).replace("-", "‑")


def piano(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def chiave(t):
    """Ordinamento e ricerca: senza accenti né macron, minuscolo."""
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


def conta(v):
    return v["tipo"] != ALTRA_ORIGINE


def carica():
    d = json.loads(SORGENTE.read_text(encoding="utf-8"))
    errori = []
    ambiti = {a["id"] for a in d["ambiti"]}
    visti = {}
    for gruppo in ("voci", "santuari", "glossario", "tolte"):
        for v in d[gruppo]:
            for s in [v["slug"]] + v.get("vecchi_slug", []):
                if s in visti: errori.append(f"slug ripetuto: {s} ({gruppo} e {visti[s]})")
                visti[s] = gruppo
    schede = {v["slug"] for v in d["voci"]}
    legg = (RADICE / "leggende.html").read_text(encoding="utf-8")
    templi = (RADICE / "templi.html").read_text(encoding="utf-8")
    id_legg = set(re.findall(r'(?<![\w-])id="([^"]+)"', legg))
    id_templi = set(re.findall(r'(?<![\w-])id="([^"]+)"', templi))
    for v in d["voci"]:
        if v["tipo"] not in TIPI: errori.append(f"{v['slug']}: tipo sconosciuto {v['tipo']!r}")
        if v["ambito"] not in ambiti: errori.append(f"{v['slug']}: ambito sconosciuto {v['ambito']!r}")
        if "‑" in v["nome"]: errori.append(f"{v['slug']}: nella sorgente il nome vuole il trattino normale")
        leg = v.get("legami", {})
        # il collegamento va a #genealogia (le voci dell'albero, v-<nome>, restano nascoste finché non si toccano)
        if "albero" in leg and ("v-" + leg["albero"] not in id_legg or "genealogia" not in id_legg):
            errori.append(f"{v['slug']}: in leggende.html manca l'albero (#genealogia) o la voce v-{leg['albero']}")
        for m in leg.get("miti", []):
            if not re.search(r'<article class="mito[^"]*" id="%s"' % re.escape(m["id"]), legg):
                errori.append(f"{v['slug']}: leggende.html non ha il mito #{m['id']}")
        for a in leg.get("altri", []):
            if a.get("kami") and a["kami"] not in schede: errori.append(f"{v['slug']}: legame verso una scheda che non c'è ({a['kami']})")
        for s in v.get("santuari", []):
            if s.get("templi") and s["templi"] not in id_templi: errori.append(f"{v['slug']}: templi.html non ha l'id {s['templi']}")
    for s in d["santuari"]:
        if s.get("templi") and s["templi"] not in id_templi: errori.append(f"{s['slug']}: templi.html non ha l'id {s['templi']}")
        for k in s["kami"]:
            if k not in schede: errori.append(f"{s['slug']}: kami senza scheda ({k})")
    for t in d["tolte"]:
        if t["destinazione"] and t["destinazione"] not in schede: errori.append(f"{t['slug']}: destinazione senza scheda")
    if errori:
        sys.exit("kami-sorgente.json:\n  " + "\n  ".join(errori))
    d["voci"].sort(key=lambda v: chiave(v["nome"]))
    return d


def n_kami(d):
    return sum(1 for v in d["voci"] if conta(v))


# ---------------------------------------------------------------- schede

def riga_santuario(s):
    nome = vis(s["nome"])
    if s.get("templi"): nome = f'<a href="templi.html#{s["templi"]}">{nome}</a>'
    luogo = f' <i>{e(s["luogo"])}</i>' if s.get("luogo") else ""
    return f'<span class="kc-sn">{nome}</span>{luogo}'


def emblema(amb, classe="kc-emb", extra=""):
    return (f'<span class="{classe}"{extra}><svg viewBox="0 0 64 64" aria-hidden="true">'
            f'<use href="#emb-{amb}"/></svg></span>')


def cerca(v):
    """Parole per la ricerca che nella scheda non si vedono: vecchi nomi, categoria, etichette.
    Il resto lo script lo legge dal testo della scheda."""
    pezzi = [" ".join(v.get("alias", [])), v["categoria"], " ".join(v.get("etichette", []))]
    return e(re.sub(r"\s+", " ", " ".join(p for p in pezzi if p)).lower())


def scheda(v, ambiti, nomi):
    amb = ambiti[v["ambito"]]
    sl = v["slug"]
    r = []
    r.append(f'<article class="kc" id="kami-{sl}" data-amb="{amb["id"]}" data-l="{chiave(v["nome"])[0]}" '
             f'data-conta="{1 if conta(v) else 0}" style="--kc:{amb["colore"]}" data-s="{cerca(v)}">')
    for vecchio in v.get("vecchi_slug", []) + v.get("_assorbe", []):
        r.append(f'<span class="k-anc" id="kami-{vecchio}"></span>')
    foto = f' data-wiki="{e(v["wiki"])}"' if v.get("wiki") else ""
    r.append('<div class="kc-testa">' + emblema(amb["id"], "kc-emb" + (" kc-foto" if foto else ""), foto))
    r.append(f'<div class="kc-nomi"><h4 class="kc-nome"><a href="#kami-{sl}">{vis(v["nome"])}</a></h4>')
    if v.get("kanji"):
        r.append(f'<div class="kc-jp"><span lang="ja">{e(v["kanji"])}</span> <small>grafia del {e(v["kanji_fonte"])}</small></div>')
    if v.get("epiteto"): r.append(f'<div class="kc-di">{e(v["epiteto"])}</div>')
    r.append('</div></div>')
    r.append('<div class="kc-corpo">')
    if v.get("descrizione"): r.append(f'<p class="kc-desc">{e(v["descrizione"])}</p>')
    if v.get("nota"): r.append(f'<p class="kc-nota">{e(v["nota"])}</p>')
    if not conta(v): r.append(f'<p class="kc-avviso">{AVVISO_ORIGINE}</p>')
    sant = v.get("santuari", [])
    if sant:
        altri = f' <small>e altri {len(sant) - 1}</small>' if len(sant) > 2 else (' <small>e un altro</small>' if len(sant) == 2 else "")
        r.append(f'<p class="kc-dove">{TORII}<span><span class="kf-sr">Dove si venera: </span>{riga_santuario(sant[0])}{altri}</span></p>')
    r.append(f'<p class="kc-chips"><span class="chip cat"><span class="kf-sr">Ambito: </span>{e(amb["nome"])}</span>'
             f'<span class="chip tipo{"" if conta(v) else " altra"}">{e(TIPI[v["tipo"]])}</span></p>')
    r.append('</div>')
    # stato esteso
    x = []
    if v.get("approfondimento"): x.append(f'<div class="kc-testo"><h5>Approfondimento</h5>{v["approfondimento"]}</div>')
    if v.get("nome_nelle_fonti") or v.get("altri_nomi"):
        righe = "".join(f"<p>{e(t)}</p>" for t in (v.get("nome_nelle_fonti"), v.get("altri_nomi")) if t)
        x.append(f'<div><h5>Nome nelle fonti</h5>{righe}</div>')
    if sant:
        x.append('<div><h5>Dove si venera</h5><ul>' + "".join(f"<li>{riga_santuario(s)}</li>" for s in sant) + '</ul></div>')
    leg = v.get("legami", {})
    if leg:
        li = []
        if "albero" in leg:
            li.append(f'<li><a href="leggende.html#genealogia">{vis(v["nome"])} nell\'albero dei kami</a> <i>genealogia, in Leggende</i></li>')
        for m in leg.get("miti", []):
            li.append(f'<li>Mito: <a href="leggende.html#{m["id"]}">{e(m["titolo"])}</a></li>')
        for a in leg.get("altri", []):
            t = e(a["testo"])
            if a.get("kami"): t += f' · <a href="#kami-{a["kami"]}">scheda di {vis(nomi[a["kami"]])}</a>'
            li.append(f"<li>{t}</li>")
        x.append('<div><h5>Legami e miti</h5><ul>' + "".join(li) + '</ul></div>')
    if v.get("fonte"):
        f = v["fonte"]
        autore = f' ({e(f["autore"])})' if f.get("autore") else ""
        x.append(f'<p class="kc-fonte">Fonte: <a href="{e(f["url"])}" target="_blank" rel="noopener">{e(f["titolo"])}</a>{autore}</p>')
    copia = f'<a class="kcopia" href="#kami-{sl}">Copia il link</a>'
    if x:
        r.append('<details class="kc-piu"><summary>Scheda completa</summary><div class="kc-est">' + "".join(x) +
                 f'<div class="kc-piede">{copia}</div></div></details>')
    else:
        r.append(f'<div class="kc-piede solo">{copia}</div>')
    r.append('</article>')
    return "".join(r)


def blocco_compendio(d):
    ambiti = {a["id"]: a for a in d["ambiti"]}
    nomi = {v["slug"]: v["nome"] for v in d["voci"]}
    assorbe = {}
    for t in d["tolte"]:
        if t["destinazione"]: assorbe.setdefault(t["destinazione"], []).append(t["slug"])
    tot, n = len(d["voci"]), n_kami(d)
    lettere = sorted({chiave(v["nome"])[0] for v in d["voci"]})
    r = []
    # àncore delle voci tolte perché non attestate: portano qui, in cima al compendio
    for t in d["tolte"]:
        if not t["destinazione"]: r.append(f'<span class="k-anc" id="kami-{t["slug"]}"></span>')
    r.append('<div class="kbar">'
             '<div class="kbar-q"><label for="q">Cerca un kami</label>'
             '<input type="search" id="q" placeholder="Nome, ambito o santuario…" autocomplete="off" spellcheck="false"></div>'
             '<div class="kseg" role="group" aria-label="Vista">'
             '<button class="kbtn" type="button" data-vista="schede" aria-pressed="true">Schede</button>'
             '<button class="kbtn" type="button" data-vista="elenco" aria-pressed="false">Elenco</button></div>'
             '<div class="kseg" role="group" aria-label="Ordine">'
             '<button class="kbtn" type="button" data-ordine="az" aria-pressed="true">A–Z</button>'
             '<button class="kbtn" type="button" data-ordine="ambito" aria-pressed="false">Per ambito</button></div>'
             '<button class="kbtn kstampa" type="button" id="kstampa">Stampa</button>'
             '</div>')
    r.append('<div class="kaz" id="kaz" role="navigation" aria-label="Indice alfabetico">' + "".join(
        (f'<a href="#l-{c}">{c.upper()}</a>' if c in lettere else f'<span aria-hidden="true">{c.upper()}</span>')
        for c in "abcdefghijklmnopqrstuvwxyz") + '</div>')
    quanti = {a: sum(1 for v in d["voci"] if v["ambito"] == a) for a in ambiti}
    r.append('<div class="kamb" id="kamb" role="navigation" aria-label="Indice per ambito">' + "".join(
        f'<a href="#amb-{a["id"]}" data-amb="{a["id"]}" style="--kc:{a["colore"]}">{emblema(a["id"], "kamb-emb")}'
        f'<span>{e(a["nome"])}</span> <small>{quanti[a["id"]]}</small></a>' for a in d["ambiti"]) + '</div>')
    r.append(f'<p class="count" id="count" role="status" aria-live="polite" data-tot="{tot}">{tot} schede: {n} di kami e {tot - n} '
             f'di divinità di altra origine</p>')
    r.append('<div class="kl-testa" aria-hidden="true"><span>Nome</span><span>Kanji</span><span>Ambito</span><span>Dove si venera</span></div>')
    r.append('<div class="kgrid" id="grid">')
    corrente = None
    for v in d["voci"]:
        c = chiave(v["nome"])[0]
        if c != corrente:
            corrente = c
            r.append(f'<h3 class="k-gruppo" id="l-{c}" data-l="{c}">{c.upper()}</h3>')
        v2 = dict(v); v2["_assorbe"] = assorbe.get(v["slug"], [])
        r.append(scheda(v2, ambiti, nomi))
    r.append('</div>')
    r.append('<p class="empty" id="empty" hidden>Nessuna scheda corrisponde alla ricerca.</p>')
    r.append('<div class="kf-sr" id="kami-annuncio" role="status" aria-live="polite"></div>')
    return "\n".join(r)


def blocco_fondo(d):
    nomi = {v["slug"]: v["nome"] for v in d["voci"]}
    r = ['<section class="kfondo" id="parole" aria-labelledby="parole-t">',
         '<span class="eyebrow">Glossario</span>',
         '<h2 id="parole-t">Parole per capire i kami</h2>',
         '<p class="kfondo-lead">Queste voci non sono kami: sono parole che aiutano a leggere le schede. Per questo stanno qui e non nel compendio.</p>',
         '<dl class="kgloss">']
    for g in d["glossario"]:
        r.append(f'<div id="kami-{g["slug"]}"><dt><i lang="ja-Latn">{e(g["termine"])}</i> <small>{e(g["significato"])}</small></dt>'
                 f'<dd>{e(g["testo"])}</dd></div>')
    r += ['</dl>', '</section>',
          '<section class="kfondo" id="santuari" aria-labelledby="santuari-t">',
          '<span class="eyebrow">Santuari</span>',
          '<h2 id="santuari-t">Cerchi un santuario?</h2>',
          f'<p class="kfondo-lead">Un santuario (<i lang="ja-Latn">jinja</i>) è il luogo dove un kami è venerato: non è un kami. '
          f'Questi {len(d["santuari"])} erano nell\'elenco: ora li trovi qui, ciascuno con la scheda del suo kami. '
          f'Trovi le schede complete dei santuari nella pagina <a href="templi.html">Templi</a> del sito.</p>',
          '<ul class="ksant">']
    for s in d["santuari"]:
        nome = vis(s["nome"])
        if s.get("templi"): nome = f'<a href="templi.html#{s["templi"]}">{nome}</a>'
        luogo = f' <i>{e(s["luogo"])}</i>' if s.get("luogo") else ""
        kami = ""
        if s["kami"]:
            kami = '<span class="ksant-k">Kami: ' + ", ".join(f'<a href="#kami-{k}">{vis(nomi[k])}</a>' for k in s["kami"]) + '</span>'
        nota = f'<span class="ksant-n">{e(s["nota"])}</span>' if s.get("nota") else ""
        r.append(f'<li id="kami-{s["slug"]}"><b>{nome}</b>{luogo}<span class="ksant-d">{e(s["descrizione"])}</span>{kami}{nota}</li>')
    r += ['</ul>', '<p><a class="kbtn pieno" href="templi.html">Vai ai santuari →</a></p>', '</section>']
    return "\n".join(r)


def carta(v, ambiti):
    amb = ambiti[v["ambito"]]
    d = v.get("descrizione", "")
    sant = v.get("santuari", [])
    return (f'<a class="carta" href="#kami-{v["slug"]}" style="--cc:{amb["colore"]}">{emblema(amb["id"], "c-emb")}'
            f'<span class="c-cat">{e(amb["nome"])}</span><h3>{vis(v["nome"])}</h3><p>{e(d)}</p>'
            f'<span class="c-tempio">{vis(sant[0]["nome"]) if sant else ""}</span></a>')


def blocchi(d):
    ambiti = {a["id"]: a for a in d["ambiti"]}
    per = {v["slug"]: v for v in d["voci"]}
    n, tot = n_kami(d), len(d["voci"])
    primo = per[IN_VETRINA[0]]
    amb = ambiti[primo["ambito"]]
    sant = primo.get("santuari", [])
    mappa = {}
    for v in d["voci"]:
        for s in v.get("vecchi_slug", []): mappa[s] = v["slug"]
    for t in d["tolte"]: mappa[t["slug"]] = t["destinazione"]
    return {
        "titolo": f'<h1 id="kh-tit">I kami sono innumerevoli. <em>Qui ne raccontiamo <span data-n-kami>{n}</span>.</em></h1>',
        "numeri": (f'<div class="kh-stats"><span><b data-n-kami>{n}</b> schede di kami</span><span><b>{len(d["ambiti"])}</b> ambiti</span>'
                   f'<span><b>8+</b> milioni secondo la tradizione</span></div>'),
        "banda": "\n".join(carta(per[s], ambiti) for s in IN_VETRINA),
        "omikuji": (f'<h4 id="krName">{vis(primo["nome"])}</h4>\n'
                    f'<div class="domain" id="krDomain">{e(amb["nome"])}</div>\n'
                    f'<p id="krText">{e(primo.get("descrizione", ""))}</p>\n'
                    f'<div class="kr-temple" id="krTemple">{"⛩ " + vis(sant[0]["nome"]) if sant else ""}</div>\n'
                    f'<a class="kr-link" id="krLink" href="#kami-{primo["slug"]}">Apri la scheda</a>'),
        "compendio": blocco_compendio(d),
        "fondo": blocco_fondo(d),
        "vecchie": '<script type="application/json" id="kami-vecchie">' + json.dumps(mappa, ensure_ascii=False, sort_keys=True) + '</script>',
    }


def testa(d):
    n = n_kami(d)
    descr = (f"I kami sono innumerevoli: qui ne raccontiamo {n}, con ambito, santuari, miti e fonti. "
             f"Compendio da cercare e stampare, con l'omikuji del giorno.")
    titolo = f"Kami: {n} schede del compendio — Shinto in Italia"
    return [
        (r"<title>.*?</title>", f"<title>{e(titolo)}</title>"),
        (r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(descr)}">'),
        (r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(titolo)}">'),
        (r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(descr)}">'),
    ]


def pagina_attesa(d=None, pagina=None):
    d = d or carica()
    pagina = pagina if pagina is not None else PAGINA.read_text(encoding="utf-8")
    for nome, contenuto in blocchi(d).items():
        modello = re.compile(r"(<!-- GEN:%s -->).*?(<!-- /GEN:%s -->)" % (nome, nome), re.S)
        if len(modello.findall(pagina)) != 1: sys.exit(f"kami.html: manca (o è ripetuto) il segnaposto GEN:{nome}")
        pagina = modello.sub(lambda m: m.group(1) + "\n" + contenuto + "\n" + m.group(2), pagina)
    for modello, nuovo in testa(d):
        if len(re.findall(modello, pagina)) != 1: sys.exit(f"kami.html: non trovo {modello}")
        pagina = re.sub(modello, lambda m: nuovo, pagina)
    if 'id="ic-torii"' not in pagina: sys.exit("kami.html: manca il simbolo ic-torii")
    for a in d["ambiti"]:
        if f'id="emb-{a["id"]}"' not in pagina: sys.exit(f"kami.html: manca l'emblema emb-{a['id']}")
    return pagina


def dati_attesi(d=None):
    """Elenco piatto per la redazione (redazione/dati/kami.json)."""
    d = d or carica()
    ambiti = {a["id"]: a["nome"] for a in d["ambiti"]}
    fuori = []
    for v in d["voci"]:
        leg = v.get("legami", {})
        fuori.append({
            "nome": v["nome"], "slug": v["slug"], "url": "kami.html#kami-" + v["slug"],
            "tipo": v["tipo"], "conta_come_kami": conta(v), "in_evidenza": bool(v.get("in_evidenza")),
            "epiteto": v.get("epiteto", ""), "ambito": ambiti[v["ambito"]], "categoria": v["categoria"],
            "kanji": v.get("kanji", ""), "nome_nelle_fonti": v.get("nome_nelle_fonti", ""),
            "descrizione": v.get("descrizione", ""),
            "approfondimento": piano(v.get("approfondimento", "")),
            "santuari": [s["nome"] + (" — " + s["luogo"] if s.get("luogo") else "") for s in v.get("santuari", [])],
            "miti": ["leggende.html#" + m["id"] for m in leg.get("miti", [])],
            "etichette": v.get("etichette", []),
            "fonte": v.get("fonte", {}).get("url", ""),
            "vecchi_slug": v.get("vecchi_slug", []),
        })
    return fuori


def home_attesa(d=None):
    """In index.html il numero dei kami sta in elementi segnati con data-n-kami: lo scrive il generatore."""
    d = d or carica()
    home = (RADICE / "index.html").read_text(encoding="utf-8")
    if "data-n-kami>" not in home: sys.exit("index.html: non trovo data-n-kami")
    return re.sub(r"(data-n-kami>)\d+(<)", lambda m: m.group(1) + str(n_kami(d)) + m.group(2), home)


def main():
    d = carica()
    prodotti = ((PAGINA, pagina_attesa(d)), (USCITA, json.dumps(dati_attesi(d), ensure_ascii=False, indent=2) + "\n"),
                (RADICE / "index.html", home_attesa(d)))
    if "--controlla" in sys.argv:
        diversi = [str(f.relative_to(RADICE)) for f, atteso in prodotti if not f.exists() or f.read_text(encoding="utf-8") != atteso]
        if diversi: sys.exit("non allineati alla sorgente: " + ", ".join(diversi) + " (esegui python3 tools/genera_kami.py)")
        print(f"kami: allineati alla sorgente · {len(d['voci'])} schede, N = {n_kami(d)}")
        return
    for f, atteso in prodotti: f.write_text(atteso, encoding="utf-8")
    print(f"kami.html, index.html e redazione/dati/kami.json scritti · {len(d['voci'])} schede, N = {n_kami(d)}")


if __name__ == "__main__":
    main()
