---
name: verifica-fonti
description: Modello del verbale del Fact Checker di Shinto in Italia ed elenco degli errori ricorrenti da controllare. Usala per scrivere un file in redazione/verifiche/.
---

# Verbale di verifica

## Modello `redazione/verifiche/<slug>.md`

```markdown
---
slug: <slug>
materiale: <file verificati>
data: AAAA-MM-GG
esito: approvato | da correggere | bloccato
---

# Verifica: <titolo>

| # | Affermazione | Esito | Fonte di controllo | Correzione proposta |
| --- | --- | --- | --- | --- |
| 1 | ... | corretta / errata / non verificabile / da qualificare | URL | ... |

## Termini e traslitterazioni
## Conformità alle regole del progetto
## Per sbloccare (solo se bloccato)
```

## Errori ricorrenti da controllare sempre
- "Tempio" usato per un santuario Shinto (jinja, jingū, taisha, gū).
- Macron mancanti o sbagliati: Ōkuninushi, Jingū, Tōshō-gū, Hachiman (senza macron), Susanoo, Izanagi, Izanami, Amaterasu-Ōmikami.
- Date di feste con calendario lunare convertite male; feste che cambiano da santuario a santuario presentate come nazionali.
- Kojiki e Nihon Shoki trattati come un'unica versione dei miti.
- "Lo Shinto crede che..." al posto di "in molte tradizioni / secondo il Kojiki / nella pratica popolare".
- Shinbutsu-shūgō (fusione con il buddhismo fino al 1868) ignorata quando conta.
- Volpi, gatti, cervi presentati come Kami invece che come messaggeri (tsukai) o animali sacri, salvo i casi in cui sono davvero venerati.
- Immagini AI senza dichiarazione; simboli buddhisti in illustrazioni di santuari.
