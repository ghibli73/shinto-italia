---
name: post-social
description: Formati, struttura dei testi, hashtag e procedura Metricool per post, caroselli e storie di Shinto in Italia su Instagram e Facebook. Usala per preparare qualsiasi contenuto social.
---

# Post social

## Formati
| Formato | Misura | Uso |
| --- | --- | --- |
| Post singolo | 1080×1350 (4:5) | curiosità forte con una sola immagine |
| Carosello | 1080×1350, 5–10 slide | spiegazioni a tappe, "scorri per scoprire" |
| Reel | 1080×1920 (9:16) | formato principale: skill `pacchetto-reel` |
| Storia | 1080×1920 | rilancio di post e reel, quiz con sticker (manuale) |

## Struttura del testo
1. **Prima riga = aggancio** (max 60 caratteri, 1–2 emoji pertinenti): domanda, errore comune, sorpresa. Esempi che hanno funzionato: "La volpe non è Inari. 🦊", "Pesca il tuo yōkai 🏮".
2. **Corpo** 2–4 frasi: il fatto verificato, con un termine giapponese spiegato.
3. **Rimando**: "Scopri di più su shintoinitalia.it (link in bio)" + la sezione precisa.
4. **Domanda al pubblico** quando ha senso (aumenta i commenti).
5. **Hashtag**: 5–8. Sempre `#shinto #giappone #shintoinitalia`; poi 2–5 specifici (`#kami #yokai #jinja #santuario #kitsune #inari` ...). Niente hashtag di massa non pertinenti.

## Controlli
- Fatti presi solo da pagine del sito o dossier verificati.
- Alt text descrittivo in italiano per ogni immagine.
- Immagini AI: flag `isAiGenerated` attivo.
- Niente stereotipi (geishe e samurai a caso, "misterioso Oriente").

## Metricool
- Brand `shintoinitalia` (id 7222231), fuso `Europe/Rome`, reti `instagram` e `facebook`.
- Media: URL raw del repo social, es. `https://raw.githubusercontent.com/ghibli73/shinto-italia-social/main/media/<file>`.
- Crea SOLO con `createScheduledPostForReview`. Orario di base 19:00.
- Dopo la data prevista controlla lo stato con `getScheduledPosts`; gli `ERROR` vanno nel report settimanale con la causa.
- Aggiungi la voce in `redazione/calendario.json` con data, formato, pagina collegata, id Metricool.
