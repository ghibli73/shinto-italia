---
name: scheda-kami
description: Modelli esatti delle schede Kami (kcard in kami.html), santuari (top-card in templi.html) e Yōkai (array D in yokai.html) di Shinto in Italia. Usala per aggiungere o modificare una scheda senza rompere il formato.
---

# Schede del sito

Prima di tutto: cerca il nome in `redazione/dati/*.json` per evitare duplicati.

## Kami — `kami.html`
Ogni scheda è un `<article class="kcard">` dentro la griglia della sua categoria:

```html
<article class="kcard" data-cat="CATEGORIA" data-search="TESTO DI RICERCA IN MINUSCOLO"><div class="kph kanji-tile" style="--kc:COLORE"><span class="kt-glifo">KANJI</span><span class="kt-onda" aria-hidden="true"></span></div>

    <div class="kbody">
      <h3>Nome (Traduzione)</h3>
      <div class="kcat">CATEGORIA</div>
      <p>Descrizione in una o due frasi.</p>
      <div class="ktempli"><b>Dove si venera</b><ul><li>Nome santuario <i>Prefettura</i></li></ul></div>
      <div class="ktags"><span class="chip">Etichetta</span></div>
    </div>
  </article>
```
- Le 12 schede dei kami principali usano `class="kcard featured"`: per un nuovo kami usa `kcard` semplice, salvo indicazione del proprietario.
- Ogni scheda deve avere una voce corrispondente negli elenchi JS `window.CARTE` e `var LIST` di kami.html (stesso nome dell'`<h3>`): senza, la scheda non compare nella banda dei cinque kami e nell'omikuji. Se aggiungi una scheda, aggiorna anche i "136" scritti nelle pagine: `tools/controlla_sito.py` segnala se non coincidono.
- `data-cat`: usa una categoria già esistente (elenco in `redazione/dati/kami.json`, campo `categoria`). Usa lo stesso `--kc` e lo stesso glifo delle altre schede della categoria.
- `data-search`: nome, traduzione, categoria, descrizione e santuari, tutto minuscolo, senza HTML.
- Alcune schede hanno un `<details>` con approfondimento dopo `ktags`: imitane la struttura se aggiungi un mito.

## Santuari — `templi.html`
```html
<article class="top-card" id="tN">
  <div class="tc-foto" data-wiki="TITOLO PAGINA WIKIPEDIA EN" data-fallback="KANJI"></div>
  <div class="tc-body">
    <div class="tc-jp">NOME IN GIAPPONESE</div>
    <h3>Nome Hepburn</h3>
    <div class="tc-dove">Prefettura · Regione</div>
    <div class="tc-kami"><b>Kami</b>Kami venerati</div>
    <p>Descrizione con un fatto distintivo verificato.</p>
    <div class="galleria" data-q="QUERY IMMAGINI" data-nome="Nome">
      <button class="mini" type="button" aria-label="Foto 1 di Nome"></button>
      <button class="mini" type="button" aria-label="Foto 2 di Nome"></button>
      <button class="mini" type="button" aria-label="Foto 3 di Nome"></button>
    </div>
    <a class="tc-map" href="https://www.google.com/maps/search/?api=1&amp;query=NOME%20PREFETTURA%20Japan" target="_blank" rel="noopener">Apri su Maps ↗</a>
  </div>
</article>
```
`id` progressivo (`t12`, `t13`...). Le foto arrivano da Wikimedia tramite `data-wiki`: verifica che la pagina esista.

## Yōkai — `yokai.html`
Una riga nell'array `const D=[...]`:
```js
["Nome","漢字","Categoria",PERICOLO,ASTUZIA,POPOLARITÀ,"Descrizione","Riferimenti in cultura pop"],
```
- Categoria: una di quelle già usate nell'array.
- I tre numeri vanno da 1 a 5.
- L'immagine attesa è `media/yokai-<nome-in-minuscolo-con-trattini>.png`: se manca, chiedila al Creative Director.

## Dopo la modifica
`python3 tools/estrai_dati.py` per aggiornare i JSON, poi `python3 tools/controlla_sito.py`.
