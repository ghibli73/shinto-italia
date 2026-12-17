#!/usr/bin/env python3
"""Controlli del sito Shinto in Italia. Solo libreria standard.

Uso (dalla radice del repository):
  python3 tools/controlla_sito.py            controlli; esce con codice 1 se ci sono errori
  python3 tools/controlla_sito.py --seo      aggiunge una tabella SEO per pagina
  python3 tools/controlla_sito.py --sitemap  rigenera sitemap.xml, poi controlla

Errori = da correggere prima di una pull request. Avvisi = da valutare.
"""
import datetime
import json
import re
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
BASE = "https://shintoinitalia.it/"
PAGINE = ["index.html", "storia.html", "leggende.html", "templi.html", "kami.html", "rituali.html",
          "manga.html", "oltremare.html", "viaggio.html", "pillole.html", "yokai.html", "sostieni.html",
          "kamidana.html"]
VECCHIE = ["index_old.html", "leggende-2.html"]
MENU = ["storia.html", "leggende.html", "templi.html", "kami.html", "rituali.html",
        "manga.html", "oltremare.html", "viaggio.html", "pillole.html", "yokai.html", "kamidana.html"]
STATI = {"Da iniziare", "In lavorazione", "Da verificare", "Da approvare", "Approvato", "Pubblicato", "Da correggere"}
LIMITE_MB = 10

errori, avvisi = [], []


def err(msg): errori.append(msg)
def avv(msg): avvisi.append(msg)


def leggi(nome):
    return (RADICE / nome).read_text(encoding="utf-8")


def controlla_pagina(nome, s):
    info = {"pagina": nome}
    titolo = re.search(r"<title>(.*?)</title>", s, re.S)
    descr = re.search(r'<meta name="description" content="([^"]*)"', s)
    info["title"] = len(titolo.group(1).strip()) if titolo else 0
    info["description"] = len(descr.group(1)) if descr else 0
    if not titolo: err(f"{nome}: manca <title>")
    elif info["title"] > 65: avv(f"{nome}: title lungo ({info['title']} caratteri)")
    if not descr: err(f"{nome}: manca meta description")
    elif not 70 <= info["description"] <= 170: avv(f"{nome}: description di {info['description']} caratteri (ideale 140–160)")
    if not re.search(r'<html[^>]*lang="it"', s): err(f"{nome}: manca lang=\"it\"")
    h1 = len(re.findall(r"<h1[\s>]", s)); info["h1"] = h1
    if h1 != 1: err(f"{nome}: {h1} tag H1 (deve essere 1)")
    atteso = BASE if nome == "index.html" else BASE + nome
    can = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    info["canonical"] = bool(can)
    if not can: err(f"{nome}: manca canonical")
    elif can.group(1) != atteso: err(f"{nome}: canonical {can.group(1)} invece di {atteso}")
    og = set(re.findall(r'property="(og:[a-z_]+)"', s)); info["og"] = len(og)
    for k in ("og:title", "og:description", "og:url", "og:type"):
        if k not in og: err(f"{nome}: manca {k}")
    if "og:image" not in og: avv(f"{nome}: manca og:image (anteprima social senza immagine)")
    info["jsonld"] = len(re.findall(r"application/ld\+json", s))
    for blocco in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(blocco)
        except json.JSONDecodeError as e: err(f"{nome}: JSON-LD non valido ({e})")
    if "cloudflareinsights" not in s: avv(f"{nome}: manca Cloudflare Web Analytics")
    for img in re.findall(r"<img\b[^>]*>", s):
        if "alt=" not in img: err(f"{nome}: immagine senza alt: {img[:80]}")
    # menu: tutte le sezioni presenti
    nav = re.search(r"<nav\b.*?</nav>", s, re.S)
    if nav:
        presenti = set(re.findall(r'href="([a-z0-9-]+\.html)"', nav.group(0)))
        mancanti = [p for p in MENU if p not in presenti]
        if mancanti: err(f"{nome}: menu senza {', '.join(mancanti)}")
    else:
        err(f"{nome}: manca <nav>")
    return info


def voci_menu(s):
    """Elenco ordinato delle sezioni linkate nel menu (blocco nav-links, altrimenti tutto il <nav>)."""
    i = s.find('class="nav-links"')
    if i >= 0:
        inizio = s.rfind("<", 0, i)
        livello, pos = 0, inizio
        for m in re.finditer(r"<(/?)div\b", s[inizio:]):
            livello += -1 if m.group(1) else 1
            if livello == 0:
                pos = inizio + m.end(); break
        blocco, completo = s[inizio:pos], True
    else:
        nav = re.search(r"<nav\b.*?</nav>", s, re.S)
        blocco, completo = (nav.group(0) if nav else ""), False
    voci = []
    for h in re.findall(r'href="([a-z0-9-]+\.html)', blocco):
        if h in MENU and h not in voci: voci.append(h)
    return voci, completo


def controlla_menu_uguale(testi):
    """Il menu deve avere le stesse voci nello stesso ordine su tutte le pagine (vincolo di CLAUDE.md).
    Il markup del menu e' unificato (blocco comune): ogni differenza e' un errore."""
    for nome, s in testi.items():
        voci, completo = voci_menu(s)
        if not completo:
            err(f"{nome}: menu senza <div class=\"nav-links\"> (markup diverso dalle altre pagine)")
        if voci != MENU:
            err(f"{nome}: voci del menu diverse o in ordine diverso: {', '.join(v[:-5] for v in voci)}")


def controlla_link(nome, s):
    rif = re.findall(r'(?:src|href|poster)="([^"#?]+)', s) + re.findall(r"url\(['\"]?([^'\")]+)", s)
    for r in rif:
        if r.startswith(("#", "http:", "https:", "data:", "mailto:", "tel:", "//", "javascript:")) or "${" in r or "+" in r:
            continue
        if not (RADICE / r).exists():
            err(f"{nome}: collegamento a file inesistente {r}")
        elif r.startswith("media/") and (RADICE / r).stat().st_size > LIMITE_MB * 2**20:
            avv(f"{nome}: {r} pesa {(RADICE / r).stat().st_size / 2**20:.1f} MB")
    for vecchia in VECCHIE:
        if f'href="{vecchia}"' in s: err(f"{nome}: link alla vecchia pagina {vecchia}")


def controlla_media():
    totale = 0
    for f in (RADICE / "media").iterdir():
        mb = f.stat().st_size / 2**20; totale += mb
        if mb > LIMITE_MB: avv(f"media/{f.name}: {mb:.1f} MB (sopra {LIMITE_MB} MB)")
    if totale > 500: avv(f"media/ pesa {totale:.0f} MB in tutto")
    return totale


def controlla_redazione():
    for f in sorted((RADICE / "redazione").rglob("*.json")):
        try: dati = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            err(f"{f.relative_to(RADICE)}: JSON non valido ({e})"); continue
        if f.name == "stato.json":
            for v in dati.get("voci", []):
                if v.get("stato") not in STATI: err(f"stato.json: {v.get('slug')} ha stato non ammesso {v.get('stato')!r}")
    for p in VECCHIE:
        if (RADICE / p).exists() and 'name="robots" content="noindex"' not in leggi(p):
            err(f"{p}: vecchia pagina senza noindex")


def controlla_conteggio_kami():
    """Il numero N dichiarato («Qui ne raccontiamo N») non si scrive a mano: deve coincidere con le schede
    di kami presenti nella pagina, con la sorgente e con redazione/dati/kami.json."""
    pagina = leggi("kami.html")
    tutte = re.findall(r'<article class="kc" id="kami-([^"]+)"[^>]*data-conta="([01])"', pagina)
    schede = sum(1 for _, c in tutte if c == "1")
    if not tutte: err("kami.html: nessuna scheda trovata (<article class=\"kc\" ...>)")
    ident = re.findall(r'(?<![\w-])id="(kami-[^"]+)"', pagina)
    for i in sorted({i for i in ident if ident.count(i) > 1}): err(f"kami.html: id ripetuto {i}")
    dichiarati = (re.findall(r"data-n-kami>(\d+)<", pagina) + re.findall(r"ne raccontiamo (\d+)", pagina)
                  + re.findall(r"Kami: (\d+) schede", pagina))
    if len(dichiarati) < 5: err(f"kami.html: N dichiarato in {len(dichiarati)} punti, ne aspettavo almeno 5 (title, description, og, hero)")
    for n in dichiarati:
        if int(n) != schede: err(f"kami.html: dichiarati {n} kami ma le schede di kami sono {schede}")
    for n in re.findall(r"data-n-kami>(\d+)<", leggi("index.html")):
        if int(n) != schede: err(f"index.html: dichiarati {n} kami ma le schede di kami sono {schede}")
    for p in ("kami.html", "index.html"):
        for n in re.findall(r"(\d+)(?:</b>)? (?:voci sui |schede di )?kami\b", leggi(p)):
            if int(n) > 20 and int(n) != schede:
                err(f"{p}: scritto {n} kami ma kami.html ha {schede} schede di kami")
    # sorgente unica: pagina e JSON devono essere quelli che il generatore scriverebbe oggi
    try:
        sys.path.insert(0, str(RADICE / "tools"))
        sys.dont_write_bytecode = True
        import genera_kami
        d = genera_kami.carica()
        if genera_kami.n_kami(d) != schede: err(f"kami: la sorgente dà N = {genera_kami.n_kami(d)}, la pagina ha {schede} schede di kami")
        if genera_kami.pagina_attesa(d, pagina) != pagina: err("kami.html non è allineata a redazione/dati/kami-sorgente.json (python3 tools/genera_kami.py)")
        f = RADICE / "redazione" / "dati" / "kami.json"
        if json.loads(f.read_text(encoding="utf-8")) != genera_kami.dati_attesi(d): err("redazione/dati/kami.json non è allineato alla sorgente (python3 tools/genera_kami.py)")
    except SystemExit as e:
        err(f"kami: {e}")
    # i collegamenti alle schede (kami.html#kami-...) scritti nelle pagine devono portare a un id che esiste
    presenti = set(ident)
    for p in PAGINE:
        s = leggi(p)
        for h in re.findall(r'href="(?:kami\.html)?#(kami-[^"]+)"' if p == "kami.html" else r'href="kami\.html#(kami-[^"]+)"', s):
            if h not in presenti: err(f"{p}: collegamento a kami.html#{h}, che non esiste")
    return schede


def controlla_manga():
    """manga.html nasce da redazione/dati/manga-sorgente.json: deve essere quella che il generatore scriverebbe oggi,
    e i collegamenti interni delle schede devono portare a un id che esiste."""
    try:
        sys.path.insert(0, str(RADICE / "tools"))
        import genera_manga
        d = genera_manga.carica()
        pagina = leggi("manga.html")
        if genera_manga.pagina_attesa(d, pagina) != pagina: err("manga.html non è allineata a redazione/dati/manga-sorgente.json (python3 tools/genera_manga.py)")
        for im in d["immagini"].values():
            if not (RADICE / im["file"]).exists(): err(f"manga: manca il file {im['file']}")
        for h in sorted(set(re.findall(r'href="([a-z]+\.html)#([^"]+)"', pagina))):
            if not re.search(r'\sid="%s"' % re.escape(h[1]), leggi(h[0])): err(f"manga.html: collegamento a {h[0]}#{h[1]}, che non esiste")
    except SystemExit as e:
        err(f"manga: {e}")


def sitemap_attesa():
    oggi = datetime.date.today().isoformat()
    righe = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in PAGINE:
        url = BASE if p == "index.html" else BASE + p
        righe.append(f"  <url><loc>{url}</loc><lastmod>{oggi}</lastmod></url>")
    righe.append("</urlset>")
    return "\n".join(righe) + "\n"


def controlla_sitemap():
    f = RADICE / "sitemap.xml"
    if not f.exists(): err("manca sitemap.xml (python3 tools/controlla_sito.py --sitemap)"); return
    locs = set(re.findall(r"<loc>(.*?)</loc>", f.read_text(encoding="utf-8")))
    for p in PAGINE:
        url = BASE if p == "index.html" else BASE + p
        if url not in locs: err(f"sitemap.xml: manca {url}")
    for vecchia in VECCHIE:
        if BASE + vecchia in locs: err(f"sitemap.xml: contiene la vecchia pagina {vecchia}")
    r = RADICE / "robots.txt"
    if not r.exists() or "sitemap.xml" not in r.read_text(encoding="utf-8"): err("robots.txt mancante o senza riga Sitemap")


def main():
    args = set(sys.argv[1:])
    if "--sitemap" in args:
        (RADICE / "sitemap.xml").write_text(sitemap_attesa(), encoding="utf-8")
        print("sitemap.xml rigenerata")
    tabella, testi = [], {}
    for p in PAGINE:
        s = testi[p] = leggi(p)
        tabella.append(controlla_pagina(p, s))
        controlla_link(p, s)
    controlla_menu_uguale(testi)
    mb = controlla_media()
    controlla_redazione()
    controlla_sitemap()
    n_kami = controlla_conteggio_kami()
    controlla_manga()
    if "--seo" in args:
        print("| Pagina | Title | Description | H1 | Canonical | OG | JSON-LD |")
        print("| --- | --- | --- | --- | --- | --- | --- |")
        for i in tabella:
            print(f"| {i['pagina']} | {i['title']} | {i['description']} | {i['h1']} | {'sì' if i['canonical'] else 'no'} | {i['og']} | {i['jsonld']} |")
        print()
    print(f"Pagine controllate: {len(PAGINE)} · media/: {mb:.0f} MB · schede kami: {n_kami}")
    for a in avvisi: print("AVVISO ", a)
    for e in errori: print("ERRORE ", e)
    print(f"\n{len(errori)} errori, {len(avvisi)} avvisi")
    sys.exit(1 if errori else 0)


if __name__ == "__main__":
    main()
