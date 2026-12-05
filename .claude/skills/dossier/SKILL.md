---
name: dossier
description: Modello di dossier di ricerca di Shinto in Italia con fonti, date e attendibilità. Usala quando scrivi o aggiorni un file in redazione/dossier/.
---

# Dossier di ricerca

## Scala di attendibilità (usata anche in `redazione/fonti.json`)
- **A**: fonte primaria o istituzionale (sito ufficiale del santuario, Jinja Honchō, museo, ente pubblico giapponese, testo classico in edizione critica).
- **B**: pubblicazione accademica o enciclopedia specialistica (Kokugakuin Encyclopedia of Shinto, riviste peer reviewed, monografie universitarie).
- **C**: divulgazione seria con autore identificabile (giornali, guide di editori affermati).
- **D**: fonte debole (blog, wiki aperti, siti turistici). Solo come indizio, mai unica fonte.

## Modello del file `redazione/dossier/<slug>.md`

```markdown
---
slug: <slug>
titolo: <titolo>
aggiornato: AAAA-MM-GG
stato_verifica: da verificare
---

# <Titolo>

## Sintesi
3–5 frasi sui fatti essenziali.

## Fatti
| # | Affermazione | Tipo | Fonte | Attendibilità |
| --- | --- | --- | --- | --- |
| 1 | ... | storia / mito / interpretazione / credenza popolare / ricostruzione moderna | [F1] | A |

## Interpretazioni divergenti
Chi sostiene cosa, con fonte.

## Termini giapponesi
| Termine | Kanji | Significato |

## Collegamenti col sito
Pagine e schede esistenti da collegare.

## Spunti per social e video
Agganci, curiosità verificate, immagini possibili.

## Punti aperti
Cosa non è stato possibile verificare.

## Fonti
- [F1] Autore/Ente, *Titolo*, data, URL, consultato AAAA-MM-GG. Attendibilità A.
```

## Controlli prima della consegna
- Ogni riga della tabella Fatti ha una fonte che hai aperto.
- Ogni fonte è anche in `redazione/fonti.json`.
- Nessuna citazione testuale oltre 15 parole.
