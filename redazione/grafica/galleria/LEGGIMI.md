# Galleria foto dei santuari (templi.html)

Foto reali da Wikimedia Commons, 4 per santuario principale. Servono fra i domini consentiti:
commons.wikimedia.org, upload.wikimedia.org, thumb.wikimedia.org. Wikimedia limita spesso le richieste (errore 429): lavorare un santuario alla volta.

1. `python3 foglio.py <slug> "ricerca 1" "ricerca 2"` → foglio provini numerato in `fogli/` (cartella di lavoro locale).
2. `python3 scarica.py <slug> <slug> i1 i2 i3 i4` → file in `media/santuari/`, voci in `scelte.json`.
3. Scrivere le didascalie in `scelte.json`.
4. `python3 applica.py` → galleria nella scheda, visore, crediti in fondo alla pagina, registro immagini. Si può rilanciare.

Fatti (dic 2026): tutti i 12 santuari principali, 4 foto ciascuno.
Nota: le foto più strette di 960 px si scaricano come miniatura da 500 px; gli originali su upload.wikimedia.org vengono quasi sempre rifiutati (429).
