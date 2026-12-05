---
name: report
description: Struttura e calcoli del report mensile di Shinto in Italia (sito, Instagram, Facebook, reel, donazioni). Usala per il report del primo del mese o per un'analisi dei risultati.
---

# Report mensile

Salva in `redazione/report/AAAA-MM.md`. Dati grezzi in `redazione/report/dati/AAAA-MM.json`. Calcoli con script Python, mai a mente.

## Struttura
1. **In una frase**: il risultato principale del mese con il suo numero.
2. **Sito** (export Cloudflare, se fornito): visite, pagine viste, 10 pagine più viste, provenienza (motori di ricerca, social, diretto). Altrimenti: "dato non disponibile, serve l'export CSV di Cloudflare Web Analytics".
3. **Instagram**: follower a fine mese e variazione, contenuti pubblicati, visualizzazioni reel, copertura media per reel e per post, interazioni.
4. **Facebook**: le metriche equivalenti disponibili.
5. **Classifica contenuti**: 3 migliori e 3 peggiori per copertura, con l'aggancio usato.
6. **Errori di pubblicazione**: elenco da Metricool.
7. **Donazioni**: solo se fornite.
8. **Tre azioni per il mese successivo**, ognuna legata a un dato del report.

## Confronti
Sempre con il mese precedente; dopo 3 mesi anche la media trimestrale. Variazioni in valore assoluto quando i numeri sono piccoli (sotto 100), non solo in percentuale.
