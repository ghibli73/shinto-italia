---
name: pacchetto-reel
description: Modello completo del pacchetto reel di Shinto in Italia (idea, script, storyboard, testi a schermo, musica, copertina, caption, hashtag) e comandi FFmpeg per il montaggio 9:16. Usala per ogni reel o video breve.
---

# Pacchetto reel

## Modello `redazione/video/<slug>.md`
```markdown
# Reel: <titolo>
- Pagina collegata: <url>
- Dossier: redazione/dossier/<slug>.md
- Durata: 15–35 s · Formato 1080×1920 · 30 fps
- Voce: sì/no (se sì, testo integrale sotto)
- Musica: <file o "libreria Meta">

## Idea (una frase)
## Aggancio (0–3 s)
## Script
| Tempo | Scena | Immagine/clip | Testo a schermo | Voce |
| 0–3 | 1 | ... | domanda o affermazione forte | ... |
## Copertina
## Caption
## Hashtag
## Brief clip per il proprietario
Per ogni scena: soggetto, inquadratura, movimento, durata, cosa evitare.
```

## Regole di regia
- Aggancio nei primi 3 secondi; nessun logo iniziale.
- Testi a schermo: max 7 parole per riga, 2 righe, dentro la zona sicura (250 px in alto e in basso).
- Chiusura: logo + shintoinitalia.it, 2 secondi.
- Almeno 2 scene; cambio ogni 3–6 secondi.

## Montaggio (FFmpeg)
Normalizza ogni clip:
```bash
ffmpeg -i in.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" -c:v libx264 -preset veryfast -crf 20 -an norm_1.mp4
```
Unisci con dissolvenza di 0,5 s (offset = durata clip 1 − 0,5):
```bash
ffmpeg -i norm_1.mp4 -i norm_2.mp4 -filter_complex "xfade=transition=fade:duration=0.5:offset=4.5" -c:v libx264 -preset veryfast -crf 20 out.mp4
```
Musica con dissolvenza finale:
```bash
ffmpeg -i out.mp4 -i musica.mp3 -filter_complex "[1:a]afade=t=out:st=DURATA-2:d=2[a]" -map 0:v -map "[a]" -shortest -c:v copy -c:a aac -b:a 160k reel.mp4
```
Testi a schermo: `drawtext` con font installato e `box=1:boxcolor=black@0.45`, oppure PNG trasparenti sovrapposti con `overlay`.
Controlla sempre il risultato estraendo 3 fotogrammi (`-ss` + `-frames:v 1`) e guardandoli.
Peso finale sotto 50 MB.
