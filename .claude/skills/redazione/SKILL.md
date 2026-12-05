---
name: redazione
description: Procedura dell'orchestratore (Agente 00) di Shinto in Italia. Usala per ricevere una richiesta, pianificarla, assegnarla ai subagenti, aggiornare redazione/stato.json, controllare un pacchetto prima dell'approvazione e scrivere il report settimanale.
---

# Redazione: procedura dell'orchestratore

## 1. Ricevere una richiesta
1. Riformula la richiesta in una riga e scegli lo slug (minuscole, trattini: `hatsumode`).
2. Cerca in `redazione/stato.json`, `redazione/dossier/` e nelle pagine (`grep -ril <termine> *.html`) se esiste già: aggiorna invece di duplicare.
3. Scomponi in compiti, uno per ruolo. Compiti indipendenti partono in parallelo.
4. Aggiungi la voce in `redazione/stato.json` (formato sotto).

## 2. Assegnare
Chiama il subagente con un compito autosufficiente: slug, obiettivo, file di input, file di output attesi, scadenza. Il subagente non vede questa conversazione.

## 3. Formato di `redazione/stato.json`
```json
{
  "slug": "hatsumode",
  "titolo": "Hatsumōde, la prima visita al santuario",
  "tipo": "articolo | scheda | post | reel | carosello | sviluppo | report",
  "stato": "Da iniziare",
  "responsabile": "ricerca",
  "file": ["redazione/dossier/hatsumode.md"],
  "pagina": "rituali.html",
  "uscita_prevista": "2026-12-28",
  "storico": [{"data": "2026-12-05", "stato": "Da iniziare", "nota": "proposta"}]
}
```
Ogni cambio di stato aggiunge una riga a `storico`. Stati: Da iniziare, In lavorazione, Da verificare, Da approvare, Approvato, Pubblicato, Da correggere.

## 4. Checklist del pacchetto (prima di "Da approvare")
- [ ] Dossier con almeno 2 fonti A o B per i fatti centrali
- [ ] Verbale in `redazione/verifiche/` con esito `approvato`
- [ ] Testo con H1, introduzione, H2/H3, sezione Fonti, 3+ link interni
- [ ] SEO: title, description, JSON-LD, alt delle immagini
- [ ] Immagini registrate con tipo (documento, illustrazione, AI)
- [ ] Post e reel con link alla pagina giusta e flag AI se servono
- [ ] `python3 tools/controlla_sito.py` senza errori
- [ ] Pull request aperta, bozze Metricool in revisione
Se un punto manca, il pacchetto torna al responsabile con stato `Da correggere`.

## 5. Report settimanale (ogni lunedì)
Salva in `redazione/report/settimana-AAAA-WW.md`:
1. Cosa è stato pubblicato e cosa è in attesa della tua approvazione (link a pull request e bozze).
2. Errori di pubblicazione Metricool della settimana (`getScheduledPosts`).
3. Esito del controllo automatico del sito (ultimo workflow GitHub Actions).
4. Tre proposte di argomenti per la settimana successiva, ciascuna con: perché ora (ricorrenza, stagione, dato social), pagina del sito collegata, formato suggerito.
