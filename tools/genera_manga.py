#!/usr/bin/env python3
"""Compendio «Lo Shinto nei manga»: una sola sorgente, una pagina.

Sorgente:  redazione/dati/manga-sorgente.json  (si modifica solo questa)
Prodotti:  le parti di manga.html fra <!-- GEN:nome --> e <!-- /GEN:nome -->, più title e description

Uso (dalla radice del repository):
  python3 tools/genera_manga.py              scrive manga.html
  python3 tools/genera_manga.py --controlla  non scrive: esce con 1 se la pagina non è allineata

I numeri (opere, edizioni italiane, radici) non si scrivono mai a mano.
Le immagini sono file locali in media/manga/ (o media/santuari/), elencate nel campo «immagini»
della sorgente con autore e licenza: i crediti in fondo alla pagina nascono da lì.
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
SORGENTE = RADICE / "redazione" / "dati" / "manga-sorgente.json"
PAGINA = RADICE / "manga.html"

AREE = [("kami", "神", "Kami e miti"), ("santuari", "社", "Santuari e miko"), ("natura", "森", "Natura e spiriti"),
        ("yokai", "妖", "Yōkai e folklore"), ("onmyodo", "陰", "Onmyōdō ed esorcismi")]
GRADI = {1: "Shinto al centro", 2: "Ricorre spesso", 3: "Sullo sfondo"}
TIPI = {"manga": "Manga", "anime": "Anime", "film": "Film", "saggio": "Repertorio"}
PRIMA_PAGINA = 24


def e(s):
    return html.escape(str(s), quote=True)


def piatto(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"\s+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip()


def carica():
    return json.loads(SORGENTE.read_text(encoding="utf-8"))


def anno(o):
    m = re.search(r"(1[89]|20)\d\d", o["anni"])
    return int(m.group(0)) if m else 0


def ordinate(d):
    ev = d.get("evidenza", [])
    return sorted(d["opere"], key=lambda o: (ev.index(o["id"]) if o["id"] in ev else 999, o["g"], 0 if o["it"] else 1, piatto(o["t"])))


def img_tag(d, chiave, cls, w, h):
    im = d["immagini"][chiave]
    pos = f' style="object-position:{im["fuoco"]}"' if im.get("fuoco") else ""
    return (f'<img class="{cls}" src="{e(im["file"])}" alt="{e(im["alt"])}" width="{w}" height="{h}" '
            f'loading="lazy" decoding="async"{pos}>')


def gen_stat(d):
    n = len(d["opere"])
    it = sum(1 for o in d["opere"] if o["it"])
    return (f'<span><b>{n}</b> opere</span>\n      <span><b>{it}</b> uscite in Italia</span>\n'
            f'      <span><b>{len(d["radici"])}</b> radici</span>')


def gen_filtri(d):
    r = ['<button class="fbtn on" type="button" data-area="all" aria-pressed="true">Tutte <i>%d</i></button>' % len(d["opere"])]
    for k, kanji, nome in AREE:
        n = sum(1 for o in d["opere"] if k in o["aree"])
        r.append(f'<button class="fbtn" type="button" data-area="{k}" aria-pressed="false">'
                 f'<span lang="ja" aria-hidden="true">{kanji}</span> {nome} <i>{n}</i></button>')
    return "\n    ".join(r)


def gen_opere(d):
    rad = {r["id"]: r for r in d["radici"]}
    aree = {k: nome for k, _, nome in AREE}
    out = []
    for i, o in enumerate(ordinate(d)):
        r = rad[o["r"]]
        chiave = o.get("img") or o["r"]
        meta = " · ".join(x for x in [o["aut"], o["anni"], (TIPI[o["tipo"]] + (" " + o["dem"].lower() if o["dem"] else ""))] if x)
        pub = (f'<p class="op-pub"><span class="it-dot" aria-hidden="true"></span>In Italia: {e(o["it"])}</p>' if o["it"] else "")
        link = o.get("link") or ""
        sito = (f'<a class="op-sito" href="{e(link)}">Sul sito: {e(o.get("link_t") or etichetta_link(d, link))} →</a>' if link else "")
        out.append(
            f'<article class="op" id="op-{o["id"]}" data-aree="{" ".join(o["aree"])}" data-g="{o["g"]}" '
            f'data-it="{1 if o["it"] else 0}" data-tipo="{o["tipo"]}" data-r="{o["r"]}" data-anno="{anno(o)}" '
            f'data-n="{i}" data-t="{e(piatto(o["t"]))}"{" hidden" if i >= PRIMA_PAGINA else ""}>\n'
            f'  <div class="op-fig">{img_tag(d, chiave, "op-img", 320, 240)}</div>\n'
            f'  <div class="op-body">\n'
            f'    <h3>{e(o["t"])}</h3>\n'
            f'    <p class="op-jp" lang="ja">{e(o["jp"])}</p>\n'
            f'    <p class="op-meta">{e(meta)}</p>\n'
            f'    <p class="op-txt">{e(o["txt"])}</p>\n'
            f'    {pub}\n'
            f'    <p class="op-piede"><span class="op-g g{o["g"]}"><i aria-hidden="true"></i>{GRADI[o["g"]]}</span>'
            f'<button class="op-r" type="button" data-radice="{o["r"]}">Radice: {e(r["nome"])}</button>{sito}</p>\n'
            f'  </div>\n</article>')
    return "\n".join(out)


def etichetta_link(d, link):
    pagina = link.split(".html")[0].capitalize()
    for r in d["radici"]:
        if r["link"] == link:
            return r["link_t"]
    return pagina


def gen_radici(d):
    out = []
    for r in d["radici"]:
        n = sum(1 for o in d["opere"] if o["r"] == r["id"])
        out.append(
            f'<article class="radice" id="radice-{r["id"]}">\n'
            f'  <div class="rd-fig">{img_tag(d, r["id"], "rd-img", 640, 480)}<span class="rd-jp" lang="ja" aria-hidden="true">{e(r["jp"])}</span></div>\n'
            f'  <div class="rd-body">\n'
            f'    <h3>{e(r["nome"])}</h3>\n'
            f'    <p>{e(r["txt"])}</p>\n'
            f'    <p class="rd-azioni"><button class="rd-btn" type="button" data-radice="{r["id"]}">{n} {"opera" if n == 1 else "opere"}</button>'
            f'<a href="{e(r["link"])}">{e(r["link_t"])} →</a></p>\n'
            f'  </div>\n</article>')
    return "\n".join(out)


def gen_radici_opzioni(d):
    return "\n      ".join(['<option value="">Tutte le radici</option>'] +
                           [f'<option value="{r["id"]}">{e(r["nome"])}</option>' for r in d["radici"]])


def gen_luoghi(d):
    out = []
    for l in d["luoghi"]:
        link = f'<a href="{e(l["link"])}">{"Scheda del santuario" if "templi" in l["link"] else "Sul sito"} →</a>' if l["link"] else ""
        out.append(
            f'<article class="luogo">\n'
            f'  <div class="lg-fig">{img_tag(d, "l-" + l["id"], "lg-img", 640, 480)}</div>\n'
            f'  <div class="lbody"><span class="lg-opera">{e(l["opera"])}</span><h3>{e(l["nome"])}</h3><p>{e(l["txt"])}</p>{link}</div>\n'
            f'</article>')
    return "\n".join(out)


def gen_crediti(d):
    voci, visti = [], set()
    for k, im in d["immagini"].items():
        if im["file"] in visti:
            continue
        visti.add(im["file"])
        chi = im["autore"] + " · " if im.get("autore") else ""
        voci.append(f'<li>{e(im["alt"])}: {e(chi)}{e(im["licenza"])} · Wikimedia Commons, '
                    f'<a href="{e(im["pagina"])}" target="_blank" rel="noopener">pagina dell\'immagine</a>.</li>')
    return f'<details><summary>Crediti delle immagini ({len(voci)})</summary><ul class="crediti">' + "".join(voci) + "</ul></details>"


def blocchi(d):
    return {"stat": gen_stat(d), "filtri": gen_filtri(d), "opere": gen_opere(d), "radici": gen_radici(d),
            "radici-opzioni": gen_radici_opzioni(d), "luoghi": gen_luoghi(d), "crediti": gen_crediti(d),
            "n-opere": str(len(d["opere"])), "n-radici": str(len(d["radici"]))}


def descrizione(d):
    return (f"Compendio di {len(d['opere'])} manga, anime e film con riferimenti allo Shinto: kami, santuari, miko, "
            f"yōkai e onmyōdō. Con le radici di ogni storia, le edizioni italiane e la ricerca.")


def pagina_attesa(d, s):
    for nome, corpo in blocchi(d).items():
        pat = re.compile(r"(<!-- GEN:%s -->).*?(<!-- /GEN:%s -->)" % (re.escape(nome), re.escape(nome)), re.S)
        if not pat.search(s):
            raise SystemExit(f"manga.html: manca il segnaposto GEN:{nome}")
        s = pat.sub(lambda m: m.group(1) + corpo + m.group(2), s)
    desc = e(descrizione(d))
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    return s


def main():
    d = carica()
    ids = [o["id"] for o in d["opere"]]
    assert len(ids) == len(set(ids)), "id doppi nella sorgente"
    rad = {r["id"] for r in d["radici"]}
    for o in d["opere"]:
        assert o["r"] in rad, f'{o["id"]}: radice sconosciuta'
        assert (o.get("img") or o["r"]) in d["immagini"], f'{o["id"]}: immagine mancante'
        assert o["g"] in GRADI and o["tipo"] in TIPI and all(a in dict((k, 1) for k, _, _ in AREE) for a in o["aree"]), o["id"]
    for im in d["immagini"].values():
        assert (RADICE / im["file"]).exists(), f'manca il file {im["file"]}'
    attuale = PAGINA.read_text(encoding="utf-8")
    attesa = pagina_attesa(d, attuale)
    if "--controlla" in sys.argv:
        if attesa != attuale:
            print("manga.html non è allineata a redazione/dati/manga-sorgente.json (python3 tools/genera_manga.py)")
            sys.exit(1)
        print("manga.html allineata alla sorgente")
        return
    PAGINA.write_text(attesa, encoding="utf-8")
    print(f"manga.html: {len(d['opere'])} opere, {len(d['radici'])} radici, {len(d['luoghi'])} luoghi, {len(d['immagini'])} immagini")


if __name__ == "__main__":
    main()
