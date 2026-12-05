---
name: articolo
description: Struttura, stile e controlli per gli articoli e gli aggiornamenti di pagina di Shinto in Italia. Usala quando il redattore scrive o amplia un contenuto del sito.
---

# Articolo

## Struttura obbligatoria
1. **Titolo (H1 o H2 di sezione)**: chiaro, con il termine giapponese e la sua resa italiana ("Hatsumōde, la prima visita dell'anno al santuario").
2. **Introduzione** (2–3 frasi): cos'è, perché interessa, cosa troverà il lettore.
3. **Corpo** in sezioni H2/H3: cos'è, origini (storia vs mito distinti), come si svolge, dove, varianti locali, oggi.
4. **Box "In breve"** o curiosità verificata, se la pagina usa già box simili.
5. **Collegamenti interni**: almeno 3 link a pagine o schede del sito.
6. **Fonti**: elenco dal dossier, con link.

## Stile
- Italiano naturale, frasi sotto le 25 parole, paragrafi di 2–4 frasi.
- Termine giapponese in corsivo alla prima occorrenza, con kanji e spiegazione: *hatsumōde* (初詣, "prima visita").
- Formule prudenti dove serve: "secondo il Kojiki", "in molti santuari", "la tradizione popolare vuole".
- Niente toni esotici o mistificanti, niente superlativi non verificati.

## Inserimento nel sito
- Individua la pagina di destinazione (Rituali, Pillole, Templi, Kami, Leggende, Storia, Viaggio, Oltremare, Manga, Yōkai).
- Copia la struttura e le classi CSS di una sezione esistente della stessa pagina: non introdurre nuovo CSS se non indispensabile.
- Se la pagina ha un indice o una navigazione interna, aggiungi la voce.
- Nuova pagina solo con approvazione: deve avere head completo (title, description, canonical, Open Graph, JSON-LD), menu identico alle altre, Cloudflare Analytics, e va aggiunta a `sitemap.xml`.

## Controlli
- `python3 tools/controlla_sito.py` senza errori.
- Rileggi da telefono (375 px) le sezioni modificate.
