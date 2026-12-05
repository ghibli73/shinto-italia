# Guida rapida alla redazione AI

## Come chiedere un lavoro
Apri una sessione Claude collegata al repository `ghibli73/shinto-italia` (anche dal telefono) e scrivi la richiesta in italiano. Claude legge `CLAUDE.md` e lavora come orchestratore. Esempi:

- "Prepara il ciclo completo su Setsubun: articolo per Rituali, carosello e reel."
- "Aggiungi la scheda del kami Sarutahiko."
- "Fammi il report di novembre."
- "Ecco i commenti di questa settimana: [incolla]. Proponi le risposte."
- "Controlla il sito."

## Cosa ti arriva da approvare
| Cosa | Dove | Come approvi |
| --- | --- | --- |
| Modifiche al sito | Pull request su GitHub | Leggi la descrizione, poi "Merge" dall'app GitHub |
| Post e reel | Metricool, bozze in revisione | Approvi o modifichi in Metricool |
| Spese, campagne, contatti esterni | Messaggio in chat | Rispondi sì o no |

Nessuna modifica va su `main` e nessun post esce senza il tuo via libera.

## Cosa fai tu
- Generi le immagini realistiche e le clip (ChatGPT, Grok, Gemini) partendo dai brief del Creative Director.
- Carichi i media social nel repository `shinto-italia-social`, cartella `media/`, nomi senza spazi.
- Una volta al mese, se vuoi i dati del sito nel report, esporti il CSV da Cloudflare Web Analytics e lo metti in `redazione/report/dati/`.
- Incolli i commenti social quando vuoi risposte o FAQ.

## Dove trovare le cose
| Cosa | File |
| --- | --- |
| Lavori in corso e il loro stato | `redazione/stato.json` |
| Calendario social | `redazione/calendario.json` |
| Ricerche | `redazione/dossier/` |
| Verifiche | `redazione/verifiche/` |
| Report | `redazione/report/` |
| Regole | `CLAUDE.md` |

## Controlli automatici
Ogni lunedì e a ogni pull request GitHub esegue `tools/controlla_sito.py`: SEO di base, menu, link rotti, peso dei media, validità dell'archivio. Il risultato è nella scheda "Actions" del repository.
