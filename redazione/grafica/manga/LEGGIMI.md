# Immagini di manga.html

Le schede del compendio non mostrano copertine (protette): mostrano la «radice» della storia, con stampe e dipinti
di pubblico dominio e foto libere da Wikimedia Commons. File in `media/manga/`, 560×420 WebP.

1. `python3 cerca.py ricerche.json risultati.json` → elenco dei file trovati su Commons (titolo, misure, licenza, autore). Non scarica miniature: Commons limita le richieste (errore 429).
2. `python3 scarica.py risultati.json scelte-indici.json` → originali a 960 px in `raw/`, dati in `raw/meta.json` (copia in `scelte.json`).
3. `python3 make_media.py` → ritaglia, converte, scrive il campo `immagini` di `redazione/dati/manga-sorgente.json`.
4. `python3 tools/genera_manga.py` → schede, radici, luoghi e crediti in `manga.html`.

Gli script hanno i percorsi della sessione di lavoro (`/home/claude/work`): vanno adattati prima di rilanciarli.
Sei immagini sono riusate dalla galleria dei santuari (`media/santuari/`).
