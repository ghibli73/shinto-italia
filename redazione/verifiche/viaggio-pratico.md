---
slug: viaggio-pratico
materiale: redazione/dossier/viaggio-pratico.md (aggiornato 2026-12-07); viaggio.html (file locale, ramo sostegno/migliorie, righe 1-2219 e 2222-2410; righe 2220-2221 non leggibili, vedi Limiti)
data: 2026-12-07
esito: da correggere
esito_correzioni_itinerari: da correggere (le correzioni dell'elenco "pronte" si possono applicare subito)
esito_contenuti_nuovi: da correggere
---

# Verifica: Viaggio pratico nel Giappone dei santuari

## Esito in breve

| Parte | Esito | Motivo |
| --- | --- | --- |
| A. Correzioni agli itinerari, alle esperienze e ai consigli esistenti | **da correggere**: le correzioni C1-C14 si possono applicare subito con una piccola PR | E1 ed E2 confermati e più gravi di quanto scritto nel dossier; trovato un nuovo errore di mito (E7, Awaji/Onogoro); H7, H8 e H9 respinti perché riguardano campi non visibili |
| B. Contenuti nuovi (galateo, feste, informazioni pratiche) | **da correggere** | JESTA superata: la legge è stata approvata il 29 maggio 2026. La scheda Viaggiare Sicuri consultata è scaduta (13/08/2026). Manca la fonte dell'Ambasciata. Un dato degli spunti social non è nella fonte citata |

## Limiti di questa verifica (da leggere prima della PR)

1. **Non ho potuto fare il grep sul file locale.** In questa sessione non avevo né Bash né Grep. Lo strumento di lettura non apre righe oltre circa 25.000 token: la riga 2220 (circa 60.000 token, array `TOURS`) e la riga 2221 (circa 38.000 token) sono rimaste illeggibili. Per i testi giorno per giorno ho quindi letto la versione **pubblicata** (`raw.githubusercontent.com/ghibli73/shinto-italia/main/viaggio.html`) a blocchi di 100.000 caratteri, con citazioni testuali brevi. Il ramo locale è `sostegno/migliorie`, non `main`. Prima di applicare le correzioni a `TOURS`, chi apre la PR deve fare `grep -n` (o `grep -o`) sulle stringhe "Testo attuale" indicate sotto. Se una stringa non si trova, deve fermarsi e segnalarlo, non adattarla.
2. Ho verificato invece direttamente, con riga e testo esatto, tutto ciò che sta fuori da `TOURS`: schede (righe 1079-1538), esperienze (1703-1921) e consigli (1923-1942).
3. Alcune fonti sono state servite dallo strumento come copie in cache (date di recupero fra il 2 e il 7 dicembre 2026).

## Tabella delle affermazioni

### Errori negli itinerari (E)

| # | Affermazione (testo attuale) | Dove | Esito | Fonte di controllo | Correzione proposta |
| --- | --- | --- | --- | --- | --- |
| E2 | "Il viale di cedri secolari che porta al santuario superiore, con la neve alta." + "Uno dei luoghi piu' impressionanti del paese, e d'inverno spesso deserto." | `TOURS` inverno-neve, g. 4, campo `d` (versione pubblicata; in locale riga 2220, da grep) | **errata, tema di sicurezza** | Togakushi Tourism Association, PDF gen. 2025 (F32): "随神門より奥は雪崩などの危険があるため、4月中旬まで進入禁止", "奥社・九頭龍社は閉殿". Volantino 2026 (togakushi-21.jp/system/wp-content/uploads/2026/02/（最終）冬の戸隠観光について_チラシA4英・中.pdf): "Entry beyond the Zuishinmon Gate is strictly prohibited… risk of avalanches", Okusha e Kuzuryūsha chiusi "from January 7 to late April". Avviso del 2026-01-07 (togakushi-21.jp/news/54485/): divieto oltre lo Zuishinmon anche per ciaspolate e tour guidati. Città di Nagano (city.nagano.nagano.jp/site/naganohyakkei/101791.html): "随神門から参道をはさんで500mにわたって300数本の杉" | Il viale dei cedri **comincia** allo Zuishinmon: è proprio il tratto vietato d'inverno. Inoltre l'elenco notizie dell'Associazione turistica (togakushi-21.jp/news/54636) riporta l'avviso "2026.11.23【重要】戸隠神社奥社参道の立入自粛のお願い": ho letto solo il titolo, non il testo. → C1 |
| E1 | "Un santuario shintoista su una rupe sopra la spiaggia, costruito quando il Giappone annette' il regno." | `TOURS` okinawa, g. "Naminoue e il mare", campo `d` | **errata** | Sito ufficiale (naminouegu.jp/english.html): "primary shrine of the kingdom", "head of the Eight Shrines in Ryukyu", visitato dal re a ogni Capodanno; "Kanpei-shousha … in the Meiji Era"; "destroyed during the war"; ricostruzione dal 1953. Univ. delle Ryūkyū (F33, B): primo dei 琉球八社, leggenda di fondazione con Kumano Gongen nel *Ryūkyū Shintōki* (c. 1605) | Confermato, ora con fonte A. Nel regno il culto era di Kumano Gongen (*shinbutsu-shūgō*): "santuario shintoista" senza qualificazione è anacronistico per quel periodo. La frase seguente ("E' la sovrapposizione fatta pietra") resta. → C2 |
| E3 | "Per tradizione si visita prima il Gekū e poi il Naikū, mai il contrario." | riga 1886 | **da qualificare** | Ise Jingū, FAQ (F11): "特に決まりはありませんが、外宮から内宮の順にお参りするのが昔からのならわしです" | → C3 |
| E4 | "Tutto luglio, sfilata il 17" e "Le tre sere precedenti, chiamate yoiyama, valgono quanto la sfilata" | righe 1767 e 1766 | **incompleta** | Kyoto Travel (F13): 前祭 il 17 e 後祭 il 24 luglio; yoiyama 14-16 e 21-23; "約25m" confermato | → C4 |
| E5 | "3 febbraio" | riga 1807 | **da qualificare** | NAOJ 2027 (F17): 節分 2月03日; NAOJ (F18): "2021年からは2月2日も登場します" | → C5 |
| E6 | "Dal 2023 costa molto di più: per itinerari concentrati in una regione, i biglietti singoli o i pass regionali costano meno." | riga 1930 | **superata** | JR Group, comunicato 2026-04-09 (F24): aumento per gli acquisti **dal 1° ottobre 2026** in agenzia all'estero; prezzo online "unchanged for a limited time". Pagina prezzi (F23): 50.000 yen online / 53.000 yen in agenzia (7 giorni, classe ordinaria, adulti) | → C6. La pagina prezzi non nomina l'aumento: il fatto sta solo nel comunicato F24 |
| **E7 (nuovo)** | "Secondo il Kojiki e' la prima terra emersa dalla lancia di Izanagi e Izanami." | `TOURS` gran-tour, g. 2 "Awaji, la prima isola", campo `d` | **errata (mito)** | Encyclopedia of Shinto, voce "Ōyashimaguni" (Kobori Keiko, Yumiyama Tatsuya), d-museum.kokugakuin.ac.jp/eos/detail/?id=9162 (B): dalle gocce della lancia nasce **Onogoroshima**; Awaji compare in modo diverso nelle varianti (nel testo principale del *Nihon Shoki* è la "placenta") | → C7. Il titolo "Awaji, la prima isola" va riletto da `kami-miti`: con le fonti aperte qui non sono riuscito a confermare che Awaji sia "la prima isola" nel *Kojiki* |

### Affermazioni da qualificare (Q)

| # | Testo attuale | Dove | Esito | Fonte di controllo | Correzione proposta |
| --- | --- | --- | --- | --- | --- |
| Q1 | "Il Taikodani Inari e' uno dei cinque grandi santuari Inari, con mille torii in salita." | sanin g. 12 | **non verificabile** (confermo il dossier) | nessuna fonte A/B aperta | → C8 (attribuzione) |
| Q2 | Izanagi Jingū "santuario più antico citato nei testi" (citazione testuale non ottenuta: lo strumento l'ha parafrasata) | gran-tour g. 2 | **non verificabile** | trovati solo siti commerciali e wiki | togliere la frase oppure attribuirla al santuario dopo aver aperto il suo sito. Non è fra le correzioni pronte, perché non ho il testo esatto |
| Q3 | "Shimogamo e Kamigamo Jinja, i più antichi della città, immersi nella foresta di Tadasu no Mori." (kansai g. 3); "I due santuari piu' antichi della citta'" (gran-tour g. 17) | kansai g. 3, gran-tour g. 17 | **non verificabile** | — | non pronta: serve una fonte (sito dei santuari o UNESCO). Nota a margine: la foresta Tadasu no Mori è dello Shimogamo, non del Kamigamo |
| Q4 | Kasuga ricostruito "ogni vent'anni", "come Ise" (parafrasi dello strumento; "ogni vent'anni" confermato come testo) | gran-tour g. 18 | **da qualificare** | Biblioteca della Prefettura di Nara (library.pref.nara.jp/supporter/2017kikaku/gallery/07.pdf): "平成28年は第60次式年造替で、20年に一度"; il restauro si chiude quando il kami "元の本殿に…お還り". JR West (F35, C) | Ciclo ventennale confermato, con fonte B. Il 60° si chiude nel **2016**, non "2015-2016". A Kasuga il kami torna nel suo honden originale, quindi "come Ise" va tolto. Non è fra le pronte perché non ho la frase esatta: proposta "Ogni vent'anni gli edifici vengono restaurati o rifatti (shikinen zōtai; il 60° si è concluso nel 2016) e il kami torna nel proprio honden" |
| Q5 | "…l'Asakusa Jinja, sopravvissuto ai bombardamenti del 1945." | tokyo-kami g. 2 | **corretta** | Tokyo Metropolitan Board of Education (F34): costruito nel 1649, "関東大震災や戦災による被害を免れ"; Bene culturale importante dal 29/11/1946 | nessuna |
| Q6 | "Sull'isola non si sbarca: e' vietato a chiunque tranne ai sacerdoti." | grande-sud g. 3 | **corretta nella sostanza**; l'eccezione per i sacerdoti **non è in F31** | okinoshima-heritage.jp (F31): "prohibited to the general public"; circa 80.000 oggetti votivi | → C9 |
| Q7 | "È sempre aperto e non ha biglietto." / "Aperto ventiquattr'ore" / "i diecimila torii" | righe 1876-1877 | torii **confermati** ("約1万基", F36); apertura 24 ore e gratuità **non verificabili** con fonti A/B | inari.jp/about/faq/ | non pronta: serve la pagina ufficiale degli orari |
| Q8 | "E poi il Niutsuhime, santuario shintoista: la montagna fu concessa a Kūkai dai kami del luogo." | koyasan-kii g. 4 "Danjō Garan" | **da qualificare** | nessuna fonte aperta | (a) "la montagna fu concessa a Kūkai dai kami del luogo" è una **leggenda** e va presentata come tale (regola 2). (b) Il Niutsuhime Jinja principale non si trova al Danjō Garan: va controllato a quale santuario si riferisce la frase. Non pronta |
| Q9 | "Trasferimento al punto di partenza classico del Kumano Kodō, con il Kumano Hongū Taisha come meta." | koyasan-kii g. 6 | **corretta** | — | nessuna |
| Q10 | "il santuario capostipite di quarantamila Hachiman" | riga 1179 (scheda 05) | **da qualificare** | JTA, Usa Jingū (mlit.go.jp/tagengo-db/en/R3-00230.html): Hachiman shrines "counting tens of thousands", "Usa Jingu serves as their head shrine" | → C10 |
| Q11 | "24 luglio: riti di apertura al Tenmangū in onore di Sugawara no Michizane." | matsuri g. 12 | **da precisare** | OSAKA INFO (F15) | → C11 |
| Q12 | "poi Nezu o Asakusa a seconda del volo." | kanto g. 7 | **ambigua** (confermo) | — | non pronta: deve decidere l'autore se intende Sensō-ji o Asakusa Jinja |
| Q13 | "Konpira-san" (setouchi g. 4, shikoku-88 g. 9, grande-sud g. 19; scheda 10, riga 1294) | — | **corretto come soprannome**. "Kotohira-gū" non compare mai nel testo visibile (solo "Kotohira-gu" nei campi `w`) | sito ufficiale non aperto | aggiungere "(Kotohira-gū)" alla prima occorrenza di ogni itinerario, dopo la conferma sul sito ufficiale. Non pronta |
| Q14 | "Kanda Myōjin" (kanto g. 2, traversata g. 2, matsuri g. 2, tokyo-kami g. 7) | — | **corretto come nome d'uso**; nome ufficiale non verificato | la National Diet Library (ndl.go.jp/landmarks/sights/kandamyojin) usa solo 神田明神 | nessuna correzione necessaria |

### Hepburn e grafie (H)

| # | Testo attuale | Dove | Esito | Proposta |
| --- | --- | --- | --- | --- |
| H1 | "Osaki Hachimangū, laccato nero e oro, tesoro nazionale." | nord g. 1, `d` | **confermato** (大崎 = おおさき) | → C12 |
| H2 | "Onuma e verso Sapporo" | nord-completo g. 13, `t` | **confermato** (大沼 = おおぬま) | → C12. Il campo `w` "Onuma Quasi-National Park" non si tocca: è la chiave di ricerca delle immagini |
| H3 | "con i piccoli oji lungo il sentiero" | koyasan-kii g. 8, `d` | **confermato** | → C12 |
| H4 | "Amano Iwato Jinja custodisce la caverna…" (kyushu g. 5); "Ama-no-Iwato e il kagura" (grande-sud g. 7, `t`); "Ama-no-Iwato" (gran-tour g. 6, `t`) | — | **confermato**: la proposta del dossier è accettata | santuario: "Amano Iwato Jinja"; grotta del mito: "Ama-no-Iwato". I due titoli parlano del luogo e della grotta, quindi vanno bene così: nessuna modifica. Vedi Termini |
| H5 | "Kōyasan" (scheda 08 riga 1249; montagna g. 1 `l`) e "Kōya-san" (righe 1453, 1455, 1456; koyasan-kii g. 2-5) | — | **incoerenza confermata** | scelta redazionale, non un errore: proposta "Kōyasan" (forma unita), da fissare nel glossario prima di cambiare circa 10 occorrenze. Non pronta |
| H6 | "Tsurugaoka Hachiman-gū, Kamakura" | riga 1784 | **confermato** | → C13 |
| H7 | "Shiogama-jinja" | nord-completo g. 3, campo **`w`** (non visibile) | **respinto** | il testo visibile (`t`) è "Shiogama" ed è corretto. Il campo `w` è la chiave di ricerca su Wikimedia Commons: non va "corretto" |
| H8 | "Udo-jingu" | gran-tour g. 8, campo `w` | **respinto** | come H7 |
| H9 | "Cape Ashizuri" | setouchi g. 8, campo **`w`** | **respinto** | non è testo visibile |
| H10 | "Aomori, Tohoku" | riga 1774 | **confermato** | → C13 |
| H11 | "Kinosaki o Nyutō, montagna" | riga 1894 | **confermato** (乳頭 = にゅうとう) | → C13 |
| H12 | "+ volo su Nagoya (Chubu) o Kansai" e "Chubu Centrair" | righe 1348-1349 e `TOURS` ise-shima, campi `volo` e `aeroporto` | **confermato** | → C13 |
| H13 | "Il valico di Shōsanji" | shikoku-88 g. 3, `t` | **confermato** (焼山寺) | → C12 |
| H14 | "Kamo e Shimogamo" | gran-tour g. 17, `t` | **confermato** | → C12 |
| H15 | apostrofi al posto degli accenti | schede e `TOURS` | **confermato e più esteso** di quanto indicato nel dossier: compaiono anche nelle schede 12, 14, 16, 19 e 20 | → C14 |

## Informazioni pratiche (contenuti nuovi)

| # | Dato | Fonte | Att. | "Da riverificare"? | Esito |
| --- | --- | --- | --- | --- | --- |
| 17 | Italia esente dal visto, 90 giorni | MOFA (F20), pagina del 2025-09-01; riaperta: Italia in elenco, 90 giorni | A | sì | corretto |
| 18-19 | Viaggiare Sicuri: niente visto fino a 90 giorni ogni 180, passaporto valido per tutto il soggiorno, biglietto di ritorno, impronte, Visit Japan Web, farmaci | F21 PDF: "Ultimo aggiornamento 1/4/2026", "Valida al 13/08/2026" | A | sì | contenuto confermato, ma **scheda scaduta**: per pubblicare serve la scheda online, riaperta a mano, con la data |
| 20 | JESTA "oggi non è richiesta"; anno fiscale 2028; "il documento non dice chi dovrà richiederla né se si pagherà" | F22 | A | sì | **superata**. La legge di modifica dell'Immigration Control Act che crea JESTA è stata **approvata il 29 maggio 2026 e promulgata il 5 giugno 2026** (Legge n. 32 di Reiwa 8): moj.go.jp/isa/policies/bill/05_00001.html. Secondo la scheda di sintesi (moj.go.jp/isa/content/001464339.pdf) riguarda chi è esente dal visto e viene per turismo o soggiorni brevi, quindi anche i cittadini italiani. Entra in vigore in una data fissata per decreto, **entro il 31 marzo 2029**. È previsto un **contributo** di importo da stabilire per decreto. "Oggi non è richiesta" resta vero. Le cifre circolate sulla stampa (circa 3.000 yen, travelvoice.jp, 2026-02-19) **non** vanno usate |
| 21-22 | JR Pass: aumento dal 1° ottobre 2026 per gli acquisti in agenzia; prezzi online e in agenzia | F24, F23 (riaperti) | A | sì | corretto. La pagina F23 non parla dell'aumento: va citato F24. F25 non riaperto |
| 23-24 | età dei bambini, Nozomi/Mizuho | F23 | A | no | corretto |
| 25-26 | IC card, deposito di 500 yen, Welcome Suica e TOURIST PASMO senza deposito | F26 (riaperto) | A | sì (26) | corretto |
| 27 | Welcome Suica valida 28 giorni, app mobile | F27 (riaperto) | A | sì | corretto |
| 28-30 | piogge e tifoni | F28, F29 | A | n. a. (dati statistici) | non riaperti da me; sono statistici e datati, quindi accettati |
| 31 | Viaggiare Sicuri: tifoni e piogge | F21 | A | — | confermato, stessa riserva sulla scadenza |
| 32 | tassa di visita di Miyajima | F30 (riaperto, aggiornato 2026-01-28) | A | sì | corretto |
| 33 | Okinoshima, 80.000 oggetti | F31 | A | — | corretto |
| 34 | Togakushi d'inverno | F32 + fonti 2026 | A | sì | corretto; aggiornare con il volantino 2026 e con l'avviso del 23/11/2026 |
| 14 | orari di Ise | F10, F11 | A | sì | confermati gli amuleti (6-18, 17 da ottobre a dicembre) e l'apertura alle 5 |

**Fonti ufficiali italiane.** Viaggiare Sicuri c'è, ma la scheda consultata è scaduta. **Manca l'Ambasciata del Giappone in Italia**: non ho trovato una pagina in italiano sull'esenzione dal visto per turismo. La ricerca ha restituito solo PDF dell'Ambasciata sui visti d'affari e di visita, che non trattano l'esenzione. Prima di pubblicare il blocco "Ingresso" servono quindi la scheda Viaggiare Sicuri online e la pagina dell'Ambasciata (o la conferma che non esiste).

**Altri punti sui contenuti nuovi**
- Spunto social 2, "tornata nel 2014 dopo 48 anni": la fonte F13 conferma il 2014, ma non i 48 anni (dice invece "150年ぶり" per il carro Ōfune-hoko). Togliere "dopo 48 anni" oppure trovare una fonte.
- Consiglio "I santuari sono gratuiti" (riga 1931): troppo assoluto, ed è anche il punto aperto 15 del dossier. Va verificato il caso di Itsukushima, che dovrebbe avere un biglietto d'ingresso al complesso: fonte non aperta.
- Riga 1225, scheda 07: "Il Gion Matsuri di Kyoto e il Tenjin di Osaka cadono in date fisse". Per il Gion è confermato (F13); per il Tenjin la fonte F15 non lo dice esplicitamente. È una nota, non un errore.
- Riga 1804, setsubun "Ovunque, grandi santuari": il *mamemaki* si fa anche nei templi buddhisti (il dossier stesso scrive "santuari e templi"). Proposta: "Santuari e templi, ovunque".

## Termini e traslitterazioni

Voci di glossario proposte dal dossier:

| Termine | Kanji | Esito | Nota |
| --- | --- | --- | --- |
| setsubun | 節分 | **approvato** | "giorno prima del *risshun*, 2 o 3 febbraio" (F17, F18) |
| risshun | 立春 | **approvato** | 4 febbraio nel 2027 (F17) |
| tsuyu / baiu | 梅雨 | **approvato** | uso: "tsuyu, stagione delle piogge" |
| yabusame | 流鏑馬 | **approvato** | rito di tiro con l'arco a cavallo |
| Kamiarizuki | 神在月 | **non ancora** | il dossier stesso dice che i kanji sono da verificare sul sito giapponese del santuario |
| Ama-no-Iwato / Amano Iwato | 天岩戸 | **approvato con regola** | `{"termine": "Ama-no-Iwato", "kanji": "天岩戸", "uso": "Ama-no-Iwato per la grotta del mito; Amano Iwato Jinja per il santuario di Takachiho", "significato": "grotta celeste in cui si ritira Amaterasu"}`. Prima di fissarla, `redattore` controlli che leggende.html e kami.html usino la stessa forma |
| Okusha | 奥社 | aggiunta proposta | "santuario superiore (interno)" |
| ōji | 王子 | aggiunta proposta | "santuari sussidiari lungo il Kumano Kodō" |

## Conformità alle regole del progetto

- **Santuario e tempio (regola 4):** confermo che nelle schede, nelle esperienze e nei consigli letti in locale non ci sono scambi. "Il momiji ai templi di montagna" (riga 1823) riguarda Ōhara e Kurama, dove ci sono templi: va bene.
- **Fonte, mito e leggenda (regola 2):** E7 (mito attribuito male al *Kojiki*) e Q8 (leggenda di Kūkai presentata come fatto) violano la regola; E1 era un errore storico.
- **Sicurezza:** E2 ha la priorità assoluta. Il testo attuale invita, in un itinerario di dicembre-marzo, a percorrere un tratto chiuso per pericolo di valanghe e lo descrive come "spesso deserto".
- **Kami e Yōkai, stereotipi, immagini AI:** nessun problema nel materiale verificato. Gli spunti social escludono correttamente le foto delle aree di preghiera.
- **Fonti:** nessuna fonte inventata. Le 12 fonti che ho riaperto dicono quello che il dossier riporta. Due affermazioni sono superate (JESTA, Viaggiare Sicuri) e una non sta nella fonte citata ("48 anni").

## Correzioni pronte da applicare (PR piccola)

Righe 1-2219: testo verificato sul file locale. `TOURS` (riga 2220): testo verificato sulla versione pubblicata, **fare prima il grep in locale**. Le stringhe in `TOURS` mantengono gli apostrofi originali: l'accento si corregge con C14.

| # | Dove | Testo attuale | Testo nuovo |
| --- | --- | --- | --- |
| C1 | `TOURS` inverno-neve g. 4, `d` | `Il viale di cedri secolari che porta al santuario superiore, con la neve alta. Uno dei luoghi piu' impressionanti del paese, e d'inverno spesso deserto.` | `D'inverno si visita il Chūsha, il santuario di mezzo, dove si prega e si riceve il goshuin. Il viale verso il santuario superiore (Okusha) si percorre solo fino al portale Zuishinmon: oltre, dove comincia il viale dei cedri, l'ingresso è vietato fino a fine aprile per pericolo di valanghe e di cadute di neve, ghiaccio e rami, e l'Okusha e il Kuzuryūsha sono chiusi. Prima di partire leggi gli avvisi del santuario e dell'Associazione turistica di Togakushi: per l'inverno 2026-27 un avviso del 23 novembre chiede già di non entrare nel viale dell'Okusha.` |
| C1b | `TOURS` inverno-neve, `nota` | `Scarpe impermeabili con suola scolpita: i sentieri per le scimmie e i vicoli di Shirakawa-gō sono ghiaccio battuto.` | stesso testo + ` A Togakushi, oltre il portale Zuishinmon non si passa fino a fine aprile: pericolo di valanghe.` |
| C2 | `TOURS` okinawa g. "Naminoue e il mare", `d` | `Un santuario shintoista su una rupe sopra la spiaggia, costruito quando il Giappone annette' il regno.` | `Un santuario su una rupe sopra la spiaggia, che esisteva già nel regno delle Ryūkyū: era il primo degli otto santuari del regno, e la sua leggenda di fondazione, legata a Kumano Gongen, è già nel Ryūkyū Shintōki (circa 1605). Dopo l'annessione, in epoca Meiji, divenne santuario di Stato; distrutto in guerra, è stato ricostruito dal 1953.` (titolo facoltativo: `Naminoue-gū e il mare`) |
| C3 | riga 1886 | `Per tradizione si visita prima il Gekū e poi il Naikū, mai il contrario.` | `Per un'antica usanza si visita prima il Gekū e poi il Naikū: il santuario precisa che non è una regola fissa.` |
| C4a | riga 1766 | `Le tre sere precedenti, chiamate yoiyama, valgono quanto la sfilata:` | `Le tre sere che precedono ciascuna sfilata (14–16 e 21–23 luglio), chiamate yoiyama, valgono quanto la sfilata:` |
| C4b | riga 1767 | `Tutto luglio, sfilata il 17` | `Tutto luglio, sfilate il 17 e il 24` |
| C5 | riga 1807 | `3 febbraio` | `2 o 3 febbraio (3 febbraio nel 2027)` |
| C5b | riga 1804 (facoltativa) | `Ovunque, grandi santuari` | `Santuari e templi, ovunque` |
| C6 | riga 1930 | `Dal 2023 costa molto di più: per itinerari concentrati in una regione, i biglietti singoli o i pass regionali costano meno.` | `Dal 2023 costa molto di più, e dal 1° ottobre 2026 chi lo compra da un'agenzia all'estero paga più che sul sito ufficiale (7 giorni, classe ordinaria: 53.000 yen contro 50.000; prezzi di dicembre 2026, da ricontrollare prima di partire). Per itinerari concentrati in una regione, i biglietti singoli o i pass regionali costano meno.` |
| C7 | `TOURS` gran-tour g. 2, `d` | `Secondo il Kojiki e' la prima terra emersa dalla lancia di Izanagi e Izanami.` | `Secondo il Kojiki, dalle gocce cadute dalla lancia di Izanagi e Izanami nacque l'isola di Onogoro; Awaji compare poi nel racconto della nascita delle isole, con ruoli diversi nel Kojiki e nel Nihon Shoki.` |
| C8 | `TOURS` sanin g. 12, `d` | `Il Taikodani Inari e' uno dei cinque grandi santuari Inari,` | `Il Taikodani Inari si presenta come uno dei cinque grandi santuari Inari (le liste variano),` |
| C9 | `TOURS` grande-sud g. 3, `d` | `e' vietato a chiunque tranne ai sacerdoti.` | `l'accesso è vietato al pubblico.` |
| C10 | riga 1179 | `il santuario capostipite di quarantamila Hachiman` | `il santuario capostipite delle decine di migliaia di santuari Hachiman` |
| C11 | `TOURS` matsuri g. 12, `d` | `riti di apertura al Tenmangū` | `riti di apertura all'Ōsaka Tenmangū` |
| C12 | `TOURS` (testo visibile) | `Osaki Hachimangū` · `Onuma e verso Sapporo` · `i piccoli oji` · `Il valico di Shōsanji` · `Kamo e Shimogamo` | `Ōsaki Hachimangū` · `Ōnuma e verso Sapporo` · `i piccoli ōji` · `Il valico di Shōsan-ji` · `Kamigamo e Shimogamo` |
| C13 | righe 1784, 1774, 1894, 1348, 1349 + `TOURS` ise-shima `volo`/`aeroporto` | `Tsurugaoka Hachiman-gū` · `Aomori, Tohoku` · `Nyutō` · `(Chubu)` · `Chubu Centrair` | `Tsurugaoka Hachimangū` · `Aomori, Tōhoku` · `Nyūtō` · `(Chūbu)` · `Chūbu Centrair` |
| C14 | apostrofi visibili nelle schede | riga 1316 `citta&#x27;` · 1317 `piu' antico della citta'`, `la citta' esistesse` · 1326 `piu&#x27; vicino` · 1339 `piu&#x27; sacro` · 1340 `perche'` · 1386 `ed e' il punto` · 1391 `umidita'` · 1408 `piu&#x27; famoso` · 1431 `e&#x27; rimasto` · 1437 `difficolta'` · 1501 `non e' shintoista` · 1524 `e' questo` | `città` · `più antico della città`, `la città esistesse` · `più vicino` · `più sacro` · `perché` · `ed è il punto` · `umidità` · `più famoso` · `è rimasto` · `difficoltà` · `non è shintoista` · `è questo` |
| C14b | `TOURS` (campi `t`, `d`, `nota`, `sintesi`) | vocale + apostrofo a fine parola (`e'`, `E'`, `piu'`, `citta'`, `annette'`, `c'e'`…) | `è`, `È`, `più`, `città`, `annetté`, `c'è`… Sostituire **solo** l'apostrofo che segue una vocale a fine parola. Non toccare elisioni come `dell'`, `vent'anni`, `d'inverno`, né i commenti JS. Dopo la modifica, `python3 tools/controlla_sito.py` |

**Non pronte (servono fonte o decisione):** Q2, Q3, Q4, Q7, Q8, Q12, Q13, H5, il titolo "Awaji, la prima isola", "I santuari sono gratuiti" (riga 1931).
