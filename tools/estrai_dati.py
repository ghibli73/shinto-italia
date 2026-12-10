#!/usr/bin/env python3
"""Estrae Kami, santuari e Yōkai dalle pagine del sito in redazione/dati/*.json.

Le pagine restano la fonte: questo script le legge e basta, non le modifica.
Uso: python3 tools/estrai_dati.py   (dalla radice del repository)
"""
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
USCITA = RADICE / "redazione" / "dati"


def testo(frammento: str) -> str:
    """Toglie i tag, decodifica le entità e normalizza gli spazi."""
    senza_tag = re.sub(r"<[^>]+>", " ", frammento)
    return re.sub(r"\s+", " ", html.unescape(senza_tag)).strip()


def primo(pattern: str, sorgente: str) -> str:
    m = re.search(pattern, sorgente, re.S)
    return testo(m.group(1)) if m else ""


def estrai_kami() -> list:
    pagina = (RADICE / "kami.html").read_text(encoding="utf-8")
    schede = re.findall(r'<article class="kcard( [^"]*)?"(.*?)</article>', pagina, re.S)
    risultato = []
    for classi, s in schede:
        risultato.append({
            "nome": primo(r"<h3>(.*?)</h3>", s),
            # àncora della scheda: kami.html#kami-<slug> (l'id è scritto nella pagina, qui si legge soltanto)
            "slug": primo_raw(r'^\s*id="kami-([^"]+)"', s),
            "in_evidenza": "featured" in classi,
            "categoria": primo(r'<div class="kcat">(.*?)</div>', s),
            "glifo": primo(r'<span class="kt-glifo">(.*?)</span>', s),
            "descrizione": primo(r"</div>\s*<p>(.*?)</p>", s),
            "santuari": [testo(x) for x in re.findall(r"<li>(.*?)</li>", primo_raw(r'<div class="ktempli">(.*?)</div>', s))],
            "etichette": [testo(x) for x in re.findall(r'<span class="chip">(.*?)</span>', s)],
            "approfondimento": bool(re.search(r"<details", s)),
        })
    return risultato


def primo_raw(pattern: str, sorgente: str) -> str:
    m = re.search(pattern, sorgente, re.S)
    return m.group(1) if m else ""


def estrai_santuari() -> list:
    pagina = (RADICE / "templi.html").read_text(encoding="utf-8")
    schede = re.findall(r'<article class="top-card" id="(t\d+)">(.*?)</article>', pagina, re.S)
    risultato = []
    for ident, s in schede:
        kami = primo_raw(r'<div class="tc-kami">(.*?)</div>', s)
        risultato.append({
            "id": ident,
            "nome": primo(r"<h3>(.*?)</h3>", s),
            "giapponese": primo(r'<div class="tc-jp">(.*?)</div>', s),
            "luogo": primo(r'<div class="tc-dove">(.*?)</div>', s),
            "kami": testo(re.sub(r"<b>.*?</b>", "", kami, flags=re.S)),
            "descrizione": primo(r"<p>(.*?)</p>", s),
            "mappa": html.unescape(primo_raw(r'class="tc-map" href="([^"]+)"', s)),
            "wiki": primo_raw(r'data-wiki="([^"]+)"', s),
        })
    return risultato


def slug(nome: str) -> str:
    """Come la funzione sl() di yokai.html: senza accenti, minuscolo, trattini."""
    base = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-")


def estrai_yokai() -> list:
    pagina = (RADICE / "yokai.html").read_text(encoding="utf-8")
    inizio = pagina.find("const D=[")
    fine = pagina.find("]];", inizio)
    if inizio < 0 or fine < 0:
        sys.exit("yokai.html: array D non trovato")
    righe = json.loads(pagina[inizio + len("const D="):fine + 2])
    risultato = []
    for campi in righe:
        nome, kanji, cat, pericolo, astuzia, popolarita, descr, pop = campi
        risultato.append({
            "nome": nome, "kanji": kanji, "categoria": cat,
            "pericolo": pericolo, "astuzia": astuzia, "popolarita": popolarita,
            "descrizione": descr, "cultura_pop": pop,
            "immagine": "media/yokai-" + slug(nome) + ".png",
        })
    return risultato


def main() -> None:
    USCITA.mkdir(parents=True, exist_ok=True)
    for nome, funzione in (("kami", estrai_kami), ("santuari", estrai_santuari), ("yokai", estrai_yokai)):
        dati = funzione()
        (USCITA / f"{nome}.json").write_text(
            json.dumps(dati, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{nome}: {len(dati)} schede")


if __name__ == "__main__":
    main()
