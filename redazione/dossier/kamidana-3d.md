---
slug: kamidana-3d
titolo: Gioco «Costruisci il tuo kamidana» — verifica dei testi di kamidana.html
aggiornato: 2026-12-17
stato_verifica: da verificare
---

# Gioco «Costruisci il tuo kamidana» — dossier per la verifica dei testi

File esaminato: `kamidana.html` (introduzione, paragrafo «Che cosa stai guardando», oggetti `MATS` e `MODS`, funzioni `ofuda`, `buildInner`, `buildExt`) e, per la disposizione dei modelli, `tools/kamidana_modelli.py`.
Tutte le fonti elencate sono state aperte il 2026-12-17. Dove una fonte non dice una cosa, è scritto.

## Sintesi

- Il nucleo rituale del gioco (Jingū taima al centro, ujigami a destra di chi guarda, santuario di devozione a sinistra; ordine degli ofuda sovrapposti; riso, sale, acqua; sakaki ai lati; shimenawa con shide) coincide con le indicazioni di Jinja Honchō e di Ise Jingū. Anche il codice dispone gli ofuda e le offerte nel verso giusto.
- Gli stili dei tetti (shinmei, nagare, kasuga, kirizuma) sono descritti correttamente; «lo stile più diffuso» per il nagare-zukuri è confermato dall'Encyclopedia of Shinto.
- Nessuna affermazione è risultata del tutto falsa, ma quindici sono imprecise: le principali sono «granai da cui derivano i santuari» (ipotesi, e solo per alcuni stili), «paglia» per kaya, «santuari più antichi», specchio «davanti all'ofuda», kifuda «inciso», gohei «segno della presenza del kami», «corda di Izumo», il carattere 雲, «destra» senza punto di vista.
- Cinque voci non hanno una fonte istituzionale aperta (maku-ita, tobari, candele, komainu e torii sul kamidana): vanno dichiarate come uso commerciale o ricostruzione, oppure riformulate.
- Diversi materiali sono di fantasia per un kamidana domestico (noce, yakisugi, lacche, gofun, foglia d'oro, celadon, ceramica nera, tegole): il paragrafo «Che cosa stai guardando» oggi non lo dice.

Conteggio dei testi (42 voci): 19 corrette, 15 imprecise, 0 sbagliate, 5 non verificate, 3 senza contenuto fattuale.
Conteggio dei 14 termini giapponesi dei materiali: 10 corretti, 3 imprecisi nella traduzione italiana, 1 non verificato.

## Fatti

Legenda del tipo: **uso attuale** = pratica rituale raccomandata oggi da enti shintoisti (ricade nella «tradizione»); **storia**; **interpretazione** = ipotesi accademica; **credenza popolare**; **ricostruzione moderna** = scelta del gioco o uso commerciale.
Esito: OK = corretta; IMP = imprecisa; NV = non verificata; — = nessun contenuto fattuale.

### 1. Introduzione e «Che cosa stai guardando»

| # | Testo del gioco | Esito | Cosa dicono le fonti | Formulazione consigliata | Tipo | Fonte | Att. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1.1 | «Il kamidana è la mensola dei kami, il piccolo santuario di casa.» | OK | L'Encyclopedia of Shinto definisce il kamidana come altare domestico per i riti di famiglia. Jinja Honchō distingue: kamidana (神棚) è la mensola dove stanno gli ofuda, miyagata (宮形) è il piccolo santuario che li contiene. | Facoltativo: «Il kamidana è la mensola dei kami, l'altare shintoista di casa; il piccolo santuario che ospita gli ofuda si chiama miyagata.» | uso attuale | [F1] [F7] | A, B |
| 1.2 | (contesto storico, non presente nel testo) | — | Istituzione relativamente recente: diffusione nelle case dalla metà del periodo Edo, legata al culto di Ise e agli oshi. | Utile per una riga di contesto. | storia | [F7] | B |
| 1.3 | «Forme, nomi e disposizione seguono gli usi più diffusi; nelle case e nei santuari reali le varianti sono molte.» | IMP | Vero per disposizione e forme principali. Non vero per tutti i materiali e per alcuni oggetti: vedi sezioni 6 e 8. Jinjachō di Hokkaidō ricorda che le usanze variano per zona e santuario. | Aggiungere: «Alcuni materiali e alcuni oggetti sono scelte di fantasia del gioco e non si trovano di norma su un kamidana.» | ricostruzione moderna | [F5] | A |
| 1.4 | «generati con Blender insieme a un'intelligenza artificiale… ricostruzioni stilizzate» | OK | Dichiarazione coerente con la regola 8 di CLAUDE.md. Nessuna fonte esterna necessaria. | — | ricostruzione moderna | — | — |

### 2. Strutture (`MODS.struct`)

| # | Testo del gioco | Esito | Cosa dicono le fonti | Formulazione consigliata | Tipo | Fonte | Att. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2.1 | Classica: «Miyagata su mensola (tana-ita): la forma più comune nelle case.» | IMP | Termini confermati: Jinjachō di Hokkaidō indica di procurarsi 宮形 (miyagata) e 棚板 (tana-ita). «La più comune» non è affermato da nessuna fonte aperta. | «Miyagata su mensola (tana-ita): la forma tradizionale del kamidana di casa.» | uso attuale | [F1] [F6] | A |
| 2.2 | Slanciata | — | Variante di disegno del gioco. Nessuna fonte. | Nessuna modifica. | ricostruzione moderna | — | — |
| 2.3 | Su pilastri: «Pavimento rialzato su pilastri (takayuka), come gli antichi granai da cui derivano i santuari.» | IMP | Ise Jingū presenta come ipotesi («si ritiene») che lo shinmei-zukuri si sia sviluppato dal granaio a pavimento rialzato. JAANUS riferisce la stessa ipotesi per il taisha-zukuri (granai di Toro). Non vale per «i santuari» in generale: l'Encyclopedia of Shinto non collega l'origine dell'architettura dei santuari ai granai. Un produttore di Ise usa per i kamidana la dicitura «高床式神明造». | «Pavimento rialzato su pilastri (takayuka): secondo un'ipotesi diffusa, lo stile di Ise deriva dagli antichi granai rialzati.» | interpretazione | [F3] [F17] [F14] [F23] | A, B, B, D |
| 2.4 | Con cornice: «Mensola con tettuccio e fascia frontale (maku-ita)…» | NV | Il termine maku-ita (幕板) non compare in nessuna fonte aperta. Jinjachō di Hokkaidō cita solo, tra gli elementi facoltativi, 幕 (maku, tenda). | Finché non c'è una fonte: «Mensola con tettuccio e fascia frontale che incorniciano il santuario dall'alto» (senza termine giapponese). | ricostruzione moderna | — | — |
| 2.5 | In teca: «Hakomiya: il santuario chiuso in una teca con vetro, adatto dove c'è polvere o poco spazio.» | IMP | Termine confermato: Jinjachō di Hokkaidō cita il «piccolo hakomiya» (箱宮) come alternativa. Vetro e polvere non sono menzionati. | «Hakomiya: il santuario dentro una cassa, spesso chiusa da un vetro; una soluzione compatta.» (il vetro resta da documentare) | uso attuale | [F6] | A |

### 3. Tetti (`MODS.roof`)

| # | Testo del gioco | Esito | Cosa dicono le fonti | Formulazione consigliata | Tipo | Fonte | Att. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3.1 | «Shinmei-zukuri: due falde diritte, chigi incrociati e katsuogi sul colmo, come a Ise.» | OK | Ise Jingū: tetto a due falde, linee diritte, copertura in kaya, katsuogi sul colmo, chigi alle estremità, legno di hinoki non verniciato. EOS: linea del tetto senza curvatura, chigi e katsuogi. | Nessuna modifica. | storia | [F3] [F8] [F9] [F15] | A, B |
| 3.2 | «Nagare-zukuri: la falda anteriore si allunga sopra l'ingresso. È lo stile più diffuso nei santuari.» | OK | EOS lo indica come lo stile più comune, presente in tutto il paese; esempio tipico: i due santuari di Kamo a Kyoto. JAANUS: falda anteriore allungata sopra gradini e veranda; «ampiamente usato». | Nessuna modifica. | storia | [F8] [F16] | B |
| 3.3 | «Kirizuma: due falde semplici e spesse, senza ornamenti sul colmo.» | OK | Kirizuma-zukuri (切妻造) = tetto a due falde. Anche shinmei e taisha sono tetti kirizuma: «senza ornamenti» è una scelta del modello, non una caratteristica dello stile. | Facoltativo: «Kirizuma: il tetto a due falde più semplice; qui senza ornamenti sul colmo.» | storia | [F18] | B |
| 3.4 | «Kayabuki: tetto spesso di paglia con colmo rinforzato, come nei santuari più antichi e nelle case di campagna.» | IMP | Kaya (茅) indica soprattutto il miscanto e le canne; la parola copre erbe, canne e anche paglia. Uso prevalente sulle case rurali (minka); alcuni santuari. Ise Jingū ha il tetto in kaya. «Santuari più antichi» non è sostenuto da una fonte. | «Kayabuki: tetto spesso di erbe e canne (kaya), come a Ise e nelle case di campagna.» | storia | [F19] [F3] | B, A |
| 3.5 | «Kasuga-zukuri: il timpano guarda in avanti e una tettoia ripara l'ingresso, come a Nara.» | OK | EOS: ingresso sul lato del timpano, tettoia sopra la scala; modello Kasuga Taisha a Nara; secondo stile per diffusione, concentrato nel Kinki. JAANUS: corteccia di cipresso, strutture dipinte di vermiglio. | Facoltativo: «…come a Kasuga Taisha, a Nara.» | storia | [F8] [F17b] | B |
| 3.6 | «Moderno: una lastra sottile appena inclinata, per i kamidana da parete di oggi.» | — | Prodotto commerciale contemporaneo. Nessuna fonte istituzionale. | Nessuna modifica. | ricostruzione moderna | — | — |

### 4. Frontali (`MODS.front`)

| # | Testo del gioco | Esito | Cosa dicono le fonti | Formulazione consigliata | Tipo | Fonte | Att. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4.1 | «Issha-zukuri: una sola porta. Gli ofuda si dispongono uno dietro l'altro.» | OK | Jinja Honchō (一社造), Ise Jingū, Jinjachō di Osaka, Shimane, Hokkaidō: con una porta gli ofuda si sovrappongono. | Nessuna modifica. | uso attuale | [F2] [F4] [F20] [F21] [F5b] | A |
| 4.2 | «Sansha-zukuri: tre porte, una per ciascun ofuda.» | OK | Stesse fonti (三社造). Jinja Honchō aggiunge che gli altri ofuda vanno dietro quello del santuario di devozione. | Nessuna modifica. | uso attuale | [F2] [F4] | A |
| 4.3 | «Veranda e scalinata, come il padiglione principale (honden) di un santuario in miniatura.» | IMP | Veranda con balaustra e gradini sono descritti da JAANUS per shinmei e kasuga. Il glossario del sito fissa honden = «santuario principale», non «padiglione». | «Veranda e scalinata, come nel santuario principale (honden) in miniatura.» | storia | [F15] [F17b] [F10] | B |
| 4.4 | «Moderno: cornice aperta senza porte, con grate di listelli ai lati.» | — | Disegno del gioco. Nessuna fonte. | Nessuna modifica. | ricostruzione moderna | — | — |

### 5. Interni (`MODS.inner`, `buildInner`)

| # | Testo del gioco | Esito | Cosa dicono le fonti | Formulazione consigliata | Tipo | Fonte | Att. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5.1 | «Un solo ofuda: il Jingū taima del santuario di Ise.» | OK | Il Jingū taima (神宮大麻) è l'ofuda di Ise Jingū, distribuito ogni anno in tutto il Giappone attraverso i santuari. Nome in uso dal 1872. | «Un solo ofuda: il Jingū taima di Ise Jingū.» | uso attuale / storia | [F4b] [F11] | A, B |
| 5.2 | «Tre ofuda: al centro Ise, a destra il santuario locale (ujigami), a sinistra un santuario a cui si è devoti.» | IMP | Corretto, ma tutte le fonti precisano «向かって右 / 左», cioè destra e sinistra di chi guarda. Nel codice l'ujigami sta a x positivo, quindi alla destra di chi guarda: coerente. | «…a destra di chi guarda il santuario locale (ujigami), a sinistra un santuario a cui si è devoti (sūkei jinja).» | uso attuale | [F2] [F4] [F20] [F21] [F5b] | A |
| 5.3 | Ordine degli ofuda sovrapposti con una porta (codice: Ise davanti, ujigami in mezzo, sūkei dietro) | OK | Jinja Honchō e Ise Jingū: davanti il Jingū taima, dietro l'ujigami, poi il santuario di devozione. | Si può dirlo nel testo della scheda «Tre ofuda» quando il frontale ha una porta. | uso attuale | [F2] [F4] | A |
| 5.4 | «Shinkyō: lo specchio sacro posto davanti all'ofuda.» | IMP | Jinja Honchō: lo shinkyō (神鏡) si mette davanti al miyagata. Jinjachō di Hokkaidō lo elenca come 御神鏡. EOS: lo specchio come sede del kami (mitamashiro) e oggetto di culto; non parla di kamidana. Nel modello lo specchio è appena dentro l'apertura. | «Shinkyō: lo specchio sacro, posto davanti al miyagata, al centro.» | uso attuale | [F1] [F6] [F12] | A, A, B |
| 5.5 | «Misu: la tendina di bambù che vela l'interno.» | OK | Misu (御簾): stuoia fine di bambù con bordo di stoffa, usata in palazzi e santuari. Jinjachō di Hokkaidō la elenca tra gli elementi facoltativi del kamidana. | Nessuna modifica. | uso attuale | [F24] [F6] | B, A |
| 5.6 | «Kifuda: l'ofuda inciso su una tavoletta di legno invece che su carta.» | IMP | EOS: gli shinsatsu possono essere di legno, carta o metallo e portano un'iscrizione scritta o stampata. «Inciso» non è documentato. Kifuda (木札) nei dizionari significa in generale «targhetta di legno»; l'uso per l'ofuda di legno è corrente ma non definito in una fonte istituzionale aperta. | «Kifuda: l'ofuda su tavoletta di legno, con il nome scritto o impresso, invece che su carta.» | uso attuale | [F13] [F25] [F26] | B, B, C |
| 5.7 | «Ofuda di Inari, kami del riso e della prosperità. Si accompagna alle volpi e al torii rosso.» | OK | EOS: culto legato a riso e cereali, poi alla prosperità del commercio. Fushimi Inari Taisha: le volpi sono messaggere e Inari Ōkami non è una volpe; il vermiglio è il colore della fecondità di Inari, ma non tutti i santuari vermigli sono di Inari. | Facoltativo: «…Nei suoi santuari si incontrano le volpi, sue messaggere, e i torii vermigli.» | credenza popolare / uso attuale | [F27] [F28] | B, A |
| 5.8 | «Gohei: l'asta con le strisce di carta a zigzag, segno della presenza del kami.» | IMP | EOS: il gohei nasce come offerta al kami; in seguito è stato considerato anche oggetto in cui risiede lo spirito del kami, ed è usato pure per purificare. «Segno della presenza» coglie uno solo dei tre sensi. Il gohei al posto dell'ofuda dentro un kamidana non è documentato dalle fonti aperte. | «Gohei: l'asta con le strisce di carta a zigzag. Nata come offerta al kami, è intesa anche come sede della sua presenza.» | interpretazione | [F29] | B |
| 5.9 | «Tobari: le tende di seta aperte ai lati, davanti all'ofuda.» | NV | L'unica fonte aperta è un produttore di Ise, che scrive 内陣戸帳 con lettura «tochō» e materiali kinran, donsu, aya. La lettura «tobari» per 戸帳 e la forma «aperte ai lati» non sono confermate. Jinjachō di Hokkaidō cita solo 幕 (maku). | Da decidere dopo verifica: «Tochō (o tobari): la tenda di stoffa preziosa appesa davanti all'interno del santuario.» | uso attuale (commerciale) | [F23] [F6] | D, A |

### 6. Oggetti (`MODS.ext`, `buildExt`)

| # | Testo del gioco | Esito | Cosa dicono le fonti | Formulazione consigliata | Tipo | Fonte | Att. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6.1 | Shimenawa con shide («delle tre corde ne resta una») | OK | Jinja Honchō: la shimenawa segna il confine di uno spazio puro e porta gli shide. EOS: corda di paglia, di norma con torsione a sinistra; shide di carta. Jinjachō di Hokkaidō: di solito quattro shide; la corda resta tutto l'anno e si cambia a Capodanno. | Nessuna modifica. | uso attuale | [F1] [F30] [F31] [F5c] | A, B, B, A |
| 6.2 | «La gobō-jime è più spessa a destra» | IMP | EOS: davanti al santuario l'estremità spessa sta di norma a destra. Jinjachō di Hokkaidō: nomi 牛蒡注連 (gobō-jime) e 大根注連 (daikon-jime); nel Kantō e a nord la parte spessa va a destra di chi guarda; le usanze variano. Nel modello la parte spessa è a x positivo (destra di chi guarda): coerente. | «La gobō-jime ha di norma la parte più spessa a destra di chi guarda; l'uso cambia secondo la zona.» | uso attuale | [F30] [F5c] | B, A |
| 6.3 | «Corda di Izumo… quella di Izumo [è più spessa] al centro» | IMP | Izumo Ōyashiro spiega solo il verso: lì la corda comincia a sinistra di chi guarda, al contrario degli altri santuari, perché la sinistra è il lato d'onore. Il testo della Japan Tourism Agency descrive la grande corda del Kaguraden con l'estremità sinistra grossa e la destra affusolata. Un autore (Toya Manabu) scrive che le corde tese in orizzontale sono in genere spesse al centro e sottili ai lati, senza legarlo a Izumo. Il nome del tipo «spesso al centro» (鼓胴型) compare solo in un sito di confronto prodotti. «Corda di Izumo» come nome di un tipo non è attestato. | Nome: «Corda spessa al centro». Descrizione: «…quella spessa al centro ricorda le grandi corde di Izumo Ōyashiro, dove la shimenawa parte da sinistra, al contrario dell'uso comune.» | uso attuale / ricostruzione moderna | [F32] [F33] [F34] [F35] | A, A, C, D |
| 6.4 | Sakaki (coppia ai lati) | OK | Jinja Honchō: sempreverde, ai due lati del kamidana, acqua cambiata ogni giorno. EOS: *Cleyera japonica*. Hokkaidō: in mancanza, altri sempreverdi. | Nessuna modifica. | uso attuale | [F1] [F36] [F6] | A, B, A |
| 6.5 | «Riso, sale, acqua» (modello: riso al centro verso il santuario; davanti, sale a destra di chi guarda e acqua a sinistra) | OK | Ise Jingū: riso al centro dal lato del kamidana, sale a destra di chi guarda, acqua a sinistra, su due file. Jinja Honchō: riso, sale e acqua sono la base; riso al centro; la disposizione dipende dallo spazio; recipienti di ceramica bianca (hiraka, suiki). | Nessuna modifica; il modello coincide con lo schema di Ise. | uso attuale | [F4] [F1] | A |
| 6.6 | «Sake» (modello: due heishi ai lati del riso, nella fila posteriore) | OK | Jinja Honchō: il sake si offre nello heishi (瓶子). Jinjachō di Hokkaidō: heishi per l'omiki. Ise Jingū: con il sake le file diventano tre e il sake sta nella seconda. La posizione del modello è una variante, non lo schema di Ise. | Se si aggiunge un testo: «Sake (omiki) in due bottigliette heishi.» Valutare di portare gli heishi nella fila di mezzo. | uso attuale | [F1] [F6] [F4] | A |
| 6.7 | «Lanterne» | OK | Jinjachō di Hokkaidō: tōrō (燈籠), anche elettrici, o lucerne. Jinja Honchō: luce del kami (神灯). EOS: i tōrō sono nati nei templi buddhisti e poi adottati dai santuari. | Se si aggiunge un testo: «Lanterne (tōrō): la luce offerta al kami.» | uso attuale / storia | [F6] [F1] [F37] | A, A, B |
| 6.8 | «Candele» | NV | Le fonti aperte parlano di luce (神灯), lucerne e lanterne; nessuna nomina le candele. | Lasciare il nome; non aggiungere spiegazioni finché manca la fonte. | uso attuale (commerciale) | [F1] [F6] | A |
| 6.9 | «Volpi di Inari» | OK | Fushimi Inari Taisha: le volpi sono messaggere di Inari Ōkami, che non è una volpe. Il glossario del sito ha già shinshi (神使). La coppia di volpi di ceramica sul kamidana è uso commerciale non documentato da una fonte aperta. | Se si aggiunge un testo: «Volpi: le messaggere di Inari, non il kami.» | credenza popolare | [F28] | A |
| 6.10 | «Komainu» | NV | EOS: coppia di guardiani all'ingresso degli edifici del santuario, accanto ai torii o lungo il viale; di norma una bocca aperta e una chiusa. L'uso sul kamidana non è documentato. | Dichiararlo nel paragrafo finale come elemento del santuario portato in miniatura. | ricostruzione moderna | [F38] | B |
| 6.11 | «Torii» (modello in stile myōjin, rosso e nero) | NV | EOS: portale che segna l'ingresso allo spazio sacro; non parla di colore. L'uso sul kamidana non è documentato. | Come 6.10. | ricostruzione moderna | [F39] | B |
| 6.12 | «Il carattere 雲 (nuvola) sopra il kamidana indica che sopra c'è soltanto il cielo.» | IMP | Jinjachō di Hokkaidō: quando il piano di sopra preoccupa, si usa attaccare sopra il miyagata un foglio con 雲, 天 o 空 scritto a inchiostro. È un'usanza facoltativa e la fonte non ne spiega il significato. Jinja Honchō non ne parla. | «Quando sopra il kamidana c'è un altro piano, si usa attaccare sopra il santuario un foglio con 雲 (kumo, nuvola), oppure 天 o 空: lo spazio sopra il kami è pensato come cielo.» (la seconda parte è credenza popolare: dichiararla come tale) | credenza popolare | [F5] | A |

### 7. Scritte sugli ofuda (`ofuda`, `buildInner`)

| # | Scritta | Esito | Cosa dicono le fonti | Formulazione consigliata | Tipo | Fonte | Att. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 7.1 | 天照皇大神宮 (Jingū taima) | OK | I Jinjachō di Shimane e di Hokkaidō identificano il Jingū taima con la dicitura «天照皇大神宮». EOS dà la lettura Tenshō Kōtaijingū. Le pagine di Ise Jingū aperte non riportano il testo del taima. | Nessuna modifica. | uso attuale | [F21] [F5b] [F11] | A, A, B |
| 7.2 | 氏神神社 | IMP | Jinja Honchō usa «氏神神社» come nome di categoria (il santuario del kami tutelare del luogo). Su un ofuda vero c'è il nome di un santuario preciso. | Tenere come segnaposto e dichiararlo nel paragrafo «Che cosa stai guardando»: «Sugli ofuda laterali compaiono le categorie 氏神神社 e 崇敬神社, non nomi di santuari reali.» | ricostruzione moderna | [F40] [F2] | A |
| 7.3 | 崇敬神社 | IMP | Come sopra: categoria definita da Jinja Honchō (santuario venerato per devozione personale). | Come 7.2. | ricostruzione moderna | [F40] | A |
| 7.4 | 稲荷大神 | OK | Fushimi Inari Taisha chiama il kami «稲荷大神様». La dicitura effettiva degli ofuda di Fushimi non è stata verificata. | Nessuna modifica. | uso attuale | [F28] | A |
| 7.5 | Kifuda con la scritta 氏神神社; sigillo rosso quadrato in basso | — | Stilizzazione. Nessuna fonte aperta descrive la posizione dei sigilli. | Coprire con la dichiarazione di 7.2. | ricostruzione moderna | — | — |

### 8. Materiali (`MATS`)

| # | Nome nel gioco | Termine | Esito | Cosa dicono le fonti | Formulazione consigliata | Plausibilità su kamidana / santuario | Fonte | Att. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 8.1 | Hinoki chiaro / Hinoki antico | 檜 hinoki | OK | *Chamaecyparis obtusa*; Ise usa hinoki al naturale. | Nessuna modifica. | Plausibile (santuario). | [F3] [F41] | A, B |
| 8.2 | Sugi (cedro) | 杉 sugi | IMP | *Cryptomeria japonica*, specie giapponese; non è un cedro (*Cedrus*). | «Sugi (criptomeria)» oppure «Sugi (cedro giapponese)». | Plausibile come legno da costruzione; uso sui kamidana non verificato. | [F42] | B |
| 8.3 | Keyaki (zelkova) | 欅 keyaki | OK | *Zelkova serrata*, legno pregiato da costruzione e mobili. | Nessuna modifica. | Uso sui kamidana non verificato. | [F43] | B |
| 8.4 | Kiri (paulonia) | 桐 kiri | OK | *Paulownia tomentosa*; cassettoni, scatole, geta. | Nessuna modifica. | Uso sui kamidana non verificato. | [F44] | B |
| 8.5 | Noce scuro | — | — | Nessun termine giapponese. | — | Fantasia / arredo moderno. | — | — |
| 8.6 | Yakisugi (cedro bruciato) | 焼杉 yakisugi | OK (termine) | Sugi con la superficie carbonizzata e lucidata; i dizionari citano oggetti e geta. | «Yakisugi (sugi carbonizzato)». | Fantasia su un kamidana. | [F45] | B |
| 8.7 | Lacca vermiglio | 朱 shu | IMP | A Kasuga le parti strutturali sono dipinte di vermiglio: pittura, non lacca. | «Vermiglio (shu)». | Tipico di alcuni santuari; fantasia su un kamidana domestico. | [F17b] [F28] | B, A |
| 8.8 | Lacca nera | — | — | Nessuna fonte. | — | Fantasia. | — | — |
| 8.9 | Gofun bianco | 胡粉 gofun | OK (termine) | Pigmento bianco di conchiglie (carbonato di calcio), usato in pittura e nella coloritura degli edifici. | Nessuna modifica. | Fantasia su un kamidana. | [F46] | B |
| 8.10 | Corteccia di cipresso (hiwada) | 檜皮 hiwada | OK | Copertura di corteccia di hinoki, tipica dei santuari, in uso dall'VIII secolo. | «Corteccia di hinoki (hiwada)». | Plausibile (santuario). | [F47] [F48] | B, A |
| 8.11 | Paglia (kaya) | 茅 kaya | IMP | Vedi 3.4. | «Erbe e canne (kaya)». | Plausibile (Ise, case rurali). | [F19] [F3] | B, A |
| 8.12 | Scandole di cedro (kokera) | 杮 kokera | IMP | Tavolette spaccate a mano di sugi o sawara, spesse circa 3 mm; soprattutto templi e santuari. | «Scandole di legno (kokera)». | Plausibile (santuario). | [F49] [F48] | B, A |
| 8.13 | Tegole kawara | 瓦 kawara | OK (termine) | EOS cita le tegole per le sale buddhiste, in contrasto con lo shinmei-zukuri. | Nessuna modifica. | Atipico per un santuario: dichiararlo. | [F8] | B |
| 8.14 | Rame nuovo / Rame ossidato | — | — | JAANUS: oggi lo shinmei-zukuri è spesso coperto di lamiera di rame. | — | Plausibile su santuari; su kamidana non verificato. | [F15] | B |
| 8.15 | Carta washi | 和紙 washi | OK | Toya Manabu definisce gli shide come washi piegata. | Nessuna modifica. | Plausibile. | [F34] | C |
| 8.16 | Foglia d'oro | — | — | Nessuna fonte. | — | Fantasia. | — | — |
| 8.17 | Seta porpora (id `murasaki`) | 紫 murasaki | NV | Termine non controllato su una fonte aperta. | — | Plausibile per tende e bordi; non verificato. | — | — |
| 8.18 | Indaco (aizome) | 藍染 aizome | OK | Tintura con l'indaco. | Nessuna modifica. | Fantasia su un kamidana. | [F50] | B |
| 8.19 | Broccato kinran | 金襴 kinran | OK | Tessuto con disegni in filo d'oro. Un produttore di Ise lo indica tra le stoffe della tenda interna. | Nessuna modifica. | Plausibile per tende. | [F51] [F23] | B, D |
| 8.20 | Porcellana bianca | — | OK | Jinja Honchō: i recipienti delle offerte sono di ceramica bianca. | «Ceramica bianca». | Plausibile. | [F1] | A |
| 8.21 | Celadon, Ottone, Ceramica nera | — | — | Nessuna fonte. | — | Fantasia / arredo moderno. | — | — |

## Interpretazioni divergenti

1. **Origine dei santuari dai granai rialzati.** Ise Jingū la presenta come ipotesi per lo shinmei-zukuri [F3]; JAANUS la riferisce al taisha-zukuri e aggiunge che la piccola scala ricorda le abitazioni antiche [F14]. L'Encyclopedia of Shinto non parla di granai e fa risalire gli elementi dello shinmei-zukuri all'architettura del periodo Kofun [F8]. Il testo del gioco la dà come fatto e la estende a tutti i santuari.
2. **Scritta sul Jingū taima.** I Jinjachō di Shimane e Hokkaidō indicano «天照皇大神宮» [F21] [F5b]. La voce dell'Encyclopedia of Shinto dice che con la riforma Meiji la vecchia impronta «Tenshō Kōtai Jingū» fu sostituita dai sigilli del santuario e del sommo sacerdote [F11]: il passo è ambiguo (può riferirsi al sigillo e non alla scritta centrale). Le pagine di Ise Jingū aperte non mostrano il testo. Da chiarire con un'immagine ufficiale.
3. **Gobō-jime e daikon-jime.** Jinjachō di Hokkaidō li cita come due forme senza descriverle [F5c]. Un sito di confronto prodotti li distingue solo per lo spessore complessivo, entrambi con un'estremità grossa e una sottile [F35]. L'Encyclopedia of Shinto non usa questi nomi [F30]. Non c'è una fonte B o superiore che definisca le due forme.
4. **Verso della shimenawa.** Estremità spessa a destra di chi guarda: Encyclopedia of Shinto e Jinjachō di Hokkaidō («nel Kantō e a nord») [F30] [F5c]. A Izumo Ōyashiro il verso è opposto [F32] [F33]. Una divulgatrice segnala l'inversione anche nelle decorazioni della città di Ise [F52]. Il testo del gioco deve dire «di norma».
5. **Volpi di Inari.** Fushimi Inari Taisha: solo messaggere [F28]. L'Encyclopedia of Shinto registra anche forme di culto in cui la volpe è venerata come kami [F27]. Il gioco segue la posizione del santuario: corretto, ma è una delle letture.
6. **Disposizione del sake.** Ise Jingū: terza fila, sake nella seconda [F4]. Jinja Honchō: riso al centro, poi sake, sale, acqua, con schemi su una, due o tre file secondo lo spazio [F1].

## Termini giapponesi

| Termine | Kanji | Significato |
| --- | --- | --- |
| kamidana | 神棚 | mensola domestica dove si custodiscono gli ofuda |
| miyagata | 宮形 | piccolo santuario che contiene gli ofuda |
| tana-ita | 棚板 | la mensola su cui poggia il miyagata |
| hakomiya | 箱宮 | miyagata racchiuso in una cassa |
| takayuka | 高床 | pavimento rialzato |
| issha-zukuri | 一社造 | miyagata con una porta |
| sansha-zukuri | 三社造 | miyagata con tre porte |
| Jingū taima | 神宮大麻 | ofuda di Ise Jingū |
| Tenshō Kōtaijingū | 天照皇大神宮 | dicitura associata al Jingū taima |
| sūkei jinja | 崇敬神社 | santuario venerato per devozione personale |
| ujigami jinja | 氏神神社 | santuario del kami tutelare del luogo in cui si vive |
| shinmei-zukuri | 神明造 | stile di Ise: due falde diritte, ingresso sul lato lungo |
| nagare-zukuri | 流造 | stile con la falda anteriore allungata |
| kasuga-zukuri | 春日造 | stile con ingresso sul timpano e tettoia |
| kirizuma-zukuri | 切妻造 | tetto a due falde |
| kayabuki | 茅葺 | copertura di erbe e canne |
| hiwadabuki | 檜皮葺 | copertura di corteccia di hinoki |
| kokerabuki | 杮葺 | copertura di scandole sottili di legno |
| chigi | 千木 | travi incrociate che sporgono oltre il colmo |
| katsuogi | 鰹木 (anche 堅魚木, 勝男木) | tronchetti posati di traverso sul colmo |
| shinkyō | 神鏡 | specchio sacro davanti al miyagata |
| misu | 御簾 | stuoia fine di bambù con bordo di stoffa |
| tochō (tobari da verificare) | 戸帳 | tenda di stoffa davanti all'interno del santuario |
| kifuda | 木札 | tavoletta di legno; ofuda di legno |
| gohei | 御幣 | asta con strisce di carta a zigzag; un tipo di heihaku |
| gobō-jime | 牛蒡注連 | shimenawa con un'estremità più spessa |
| daikon-jime | 大根注連 | altra forma di shimenawa (non usata nel gioco) |
| sakaki | 榊 | *Cleyera japonica*, sempreverde rituale |
| shinsen | 神饌 | offerte di cibo e bevande |
| omiki | 御神酒 | sake offerto al kami |
| heishi | 瓶子 | bottiglietta per il sake |
| hiraka | 平瓮 | piattino per riso e sale |
| suiki | 水器 | recipiente per l'acqua |
| tōrō | 燈籠 / 灯籠 | lanterna |
| kumo | 雲 | «nuvola», carattere scritto su un foglio sopra il kamidana |
| Inari Ōkami | 稲荷大神 | il kami venerato a Fushimi Inari Taisha |

Da proporre al Fact Checker per `redazione/glossario.json`: kamidana, miyagata, Jingū taima, sūkei jinja, shinkyō, gohei, sakaki, shinsen, tōrō. Già presenti: ofuda, ujigami, shimenawa, shide, komainu, torii, honden, shinshi.

## Collegamenti col sito

- Pagina dei rituali: offerte (shinsen), purificazione, preghiera con due inchini, due battiti, un inchino (anche Ise Jingū la indica davanti al kamidana [F4]).
- Dossier `rituali-arricchimento.md` (shinsen, tamagushi, ōnusa) e `hatsumode.md` (ofuda, restituzione di fine anno).
- Schede dei santuari: Ise Jingū, Izumo Ōyashiro, Fushimi Inari Taisha, Kasuga Taisha.
- Schede dei kami: Amaterasu, Inari.

## Spunti per social e video

- «Destra o sinistra?»: la disposizione dei tre ofuda vista da chi guarda [F2] [F4].
- La shimenawa di Izumo che parte dal lato opposto, con la spiegazione del santuario [F32].
- Il foglio 雲 sopra il kamidana negli appartamenti [F5].
- Perché il tetto di Ise è diritto e quello di Kamo si allunga in avanti [F3] [F8].
- Le volpi non sono Inari [F28].
Immagini: solo schermate del gioco (registrate come `ai`), mai fotografie di kamidana altrui senza autorizzazione.

## Punti aperti

1. **maku-ita (幕板)**: nessuna fonte aperta. Serve almeno una fonte d'uso commerciale consultabile.
2. **tobari / tochō (戸帳)**: lettura e forma «aperta ai lati» non confermate; la pagina Kotobank 戸帳 aperta riporta solo il senso «registro di famiglia».
3. **Hakomiya con vetro** e la motivazione «polvere o poco spazio»: non documentate.
4. **Candele** sul kamidana: non nominate dalle fonti aperte.
5. **Komainu, torii e coppia di volpi sul kamidana**: uso commerciale diffuso ma senza fonte aperta.
6. **Gohei dentro il miyagata** al posto dell'ofuda: nessuna fonte.
7. **Significato di 雲** («sopra c'è solo il cielo»): la fonte istituzionale attesta l'uso, non la spiegazione. Il foglio va sopra il miyagata o sul soffitto: nel modello è sulla parete di fondo, in alto.
8. **Corda spessa al centro**: nome giapponese (鼓胴型, 大黒締め) non confermato da fonte B o superiore; legame con Izumo documentato solo per il verso.
9. **Testo esatto del Jingū taima** e posizione dei sigilli: serve un'immagine ufficiale (vedi divergenza 2).
10. **Dicitura reale degli ofuda di Fushimi Inari**: non verificata.
11. **«La forma più comune nelle case»** (struttura classica): nessun dato.
12. **Legni dei kamidana** (keyaki, kiri, sugi) e rame sui tetti dei kamidana: solo plausibilità; nessuna fonte aperta.
13. **murasaki (紫)**: termine non controllato su una fonte.
14. Pagine non raggiungibili oggi: Jinjachō di Tokyo (domande su shimenawa e culto domestico, pagina «お神札・神棚について»), Jinjachō di Kyoto, Jinjachō di Aichi, opuscolo PDF di Jinja Honchō «暮らしの中の神棚» (2022), due articoli di osusume.mynavi.jp. Potrebbero chiudere i punti 1–8.
15. Le pagine sono state lette attraverso uno strumento che ne restituisce un riassunto: le brevi espressioni giapponesi riportate vanno ricontrollate sull'originale dal Fact Checker.
16. Per istruzione dell'incarico questo dossier è l'unico file scritto: le fonti nuove **non** sono ancora in `redazione/fonti.json` (vedi elenco sotto, contrassegnate «nuova»).

## Fonti

Consultate il 2026-12-17. «già in archivio» = presente in `redazione/fonti.json`; «nuova» = da aggiungere.

- [F1] Jinja Honchō, *神棚* (おまつりする), senza data, https://www.jinjahoncho.or.jp/omatsuri/kamidana/ — Attendibilità A. Nuova.
- [F2] Jinja Honchō, *お神札のまつり方*, senza data, https://www.jinjahoncho.or.jp/omatsuri/ofuda/ — A. Nuova.
- [F3] Ise Jingū, *社殿の建築*, senza data, https://www.isejingu.or.jp/about/architecture/ — A. Nuova.
- [F4] Ise Jingū, *お神札（神宮大麻）の祀り方*, senza data, https://www.isejingu.or.jp/about/jingutaima/ofuda_howto.html — A. Nuova.
- [F4b] Ise Jingū, *神宮大麻と神宮暦*, senza data, https://www.isejingu.or.jp/about/jingutaima/ — A. Nuova.
- [F5] Hokkaidō Jinjachō, *Q01 神棚はどのような所にお祀りしたらいいですか*, senza data, https://hokkaidojinjacho.jp/ritual-dwelling/qa-01/ — A. Nuova.
- [F5b] Hokkaidō Jinjachō, *Q03 神札の納め方*, senza data, https://hokkaidojinjacho.jp/ritual-dwelling/qa-03/ — A. Nuova.
- [F5c] Hokkaidō Jinjachō, *Q08 お正月を迎えるための準備*, senza data, https://hokkaidojinjacho.jp/ritual-dwelling/qa-08/ — A. Nuova.
- [F6] Hokkaidō Jinjachō, *Q04 神棚をまつるにはどのようなものが必要ですか*, senza data, https://hokkaidojinjacho.jp/ritual-dwelling/qa-04/ — A. Nuova.
- [F7] Okada Yoshiyuki, *Kamidana*, Encyclopedia of Shinto, Kokugakuin University, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9666 — B. Nuova.
- [F8] Kokugakuin University, *§ History and Typology of Shrine Architecture*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9696 — B. Nuova. Autore non rilevato.
- [F9] Nakayama Kaoru, *Katsuogi, Chigi*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9688 — B. Nuova.
- [F10] Mori Mizue, *Honden*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9694 — B. Nuova. Non parla di veranda, scale o granai.
- [F11] Nakanishi Masayuki, *Jingū taima*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9634 — B. Già in archivio (`eos-jingu-taima`).
- [F12] Okada Yoshiyuki, *Kagami*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9667 — B. Nuova.
- [F13] Okada Yoshiyuki, *Shinsatsu, Mamorifuda*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9633 — B. Già in archivio (`eos-shinsatsu-mamorifuda`).
- [F14] JAANUS (Japanese Architecture and Art Net Users System), *taisha-zukuri 大社造*, https://www.aisf.or.jp/~jaanus/deta/t/taishazukuri.htm (stessa voce: https://projects.mcah.columbia.edu/jaanus/node/861) — B. Nuova.
- [F15] JAANUS, *shinmei-zukuri 神明造*, https://www.aisf.or.jp/~jaanus/deta/s/shinmeizukuri.htm — B. Nuova.
- [F16] JAANUS, *nagare-zukuri 流造*, https://projects.mcah.columbia.edu/jaanus/node/5310 — B. Nuova.
- [F17] vedi [F14].
- [F17b] JAANUS, *kasuga-zukuri 春日造*, https://www.aisf.or.jp/~jaanus/deta/k/kasugazukuri.htm — B. Nuova.
- [F18] JAANUS, *kirizuma-zukuri 切妻造*, https://www.aisf.or.jp/~jaanus/deta/k/kirizumazukuri.htm — B. Nuova.
- [F19] JAANUS, *kayabuki 茅葺*, https://www.aisf.or.jp/~jaanus/deta/k/kayabuki.htm — B. Nuova.
- [F20] Ōsaka-fu Jinjachō, *家庭のまつり*, senza data, https://www.osaka-jinjacho.jp/katei_matsuri/index.html — A. Nuova.
- [F21] Shimane-ken Jinjachō, *神棚の祀り方*, senza data, https://www.shimane-jinjacho.or.jp/shinto/kamidana.html — A. Nuova.
- [F23] Miyachū (宮忠, produttore di kamidana, Ise), *高床式神明造* (scheda PDF dei nomi delle parti), senza data, https://www.ise-miyachu.co.jp/kamidana-meisyou.pdf — D (fonte commerciale: solo come uso commerciale). Nuova.
- [F24] Kotobank, *御簾* (Digital Daijisen, Nihon Kokugo Daijiten, Sekai Daihyakka, Nipponica, Britannica), https://kotobank.jp/word/御簾 — B. Nuova.
- [F25] Kotobank, *木札* (Digital Daijisen, Nihon Kokugo Daijiten), https://kotobank.jp/word/木札 — B. Nuova. Non riporta il senso di «ofuda di legno».
- [F26] Redazione di Waraku web (Shōgakukan), articolo sul kamidana, 2026-09-28 (data letta sulla pagina; titolo non rilevato), https://intojapanwaraku.com/culture/314409/ — C. Nuova.
- [F27] Nogami Takahiro, *Inari Shinkō*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9027 — B. Già in archivio (`eos-inari-shinko`).
- [F28] Fushimi Inari Taisha, *よくあるご質問*, https://inari.jp/about/faq/ — A. Già in archivio (`inari-faq`).
- [F29] Motosawa Masashi, *Gohei*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9612 — B. Nuova.
- [F30] Motosawa Masashi, *Shimenawa*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9616 — B. Nuova.
- [F31] Inoue Nobutaka, *Shide*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9643 — B. Nuova. Grafia abituale 垂; 四手 è la variante già nel glossario.
- [F32] Izumo Ōyashiro, *なぜ出雲大社の注連縄は左右が逆に張られているのですか？*, senza data, https://izumooyashiro.or.jp/archives/faq/7902 — A. Nuova.
- [F33] Japan Tourism Agency, banca dati testi multilingue, *Kaguraden (Sacred Dance Hall)* (Izumo Ōyashiro, FY2021), https://www.mlit.go.jp/tagengo-db/en/R3-00183.html — A. Nuova (testo affine a `jta-izumo-kaguraden`, R3-00184, non riaperto oggi).
- [F34] Toya Manabu, *神社に行こう！ 神社空間を読み解く④注連縄*, nippon.com, 2016-06-07, https://www.nippon.com/ja/views/b05204/ — C. Nuova.
- [F35] mybest, pagina di confronto delle shimenawa, aggiornata 2026-12-13, https://my-best.com/2719 — D. Nuova. Solo indizio.
- [F36] Inoue Nobutaka, *Sakaki*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9610 — B. Nuova.
- [F37] Mori Mizue, *Tōrō*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9674 — B. Nuova.
- [F38] Nakayama Kaoru, *Komainu*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9928 — B. Nuova.
- [F39] Mori Mizue, *Torii*, Encyclopedia of Shinto, https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9635 — B. Nuova.
- [F40] Jinja Honchō, *氏神さまと崇敬神社*, senza data, https://www.jinjahoncho.or.jp/shinto/sukeijinja/ — A. Nuova.
- [F41] Kotobank, *檜*, https://kotobank.jp/word/檜 — B. Nuova.
- [F42] Kotobank, *杉*, https://kotobank.jp/word/杉 — B. Nuova. Famiglia indicata in modo diverso dai dizionari (Cupressaceae / Taxodiaceae).
- [F43] Kotobank, *欅*, https://kotobank.jp/word/欅 — B. Nuova.
- [F44] Kotobank, *桐*, https://kotobank.jp/word/桐 — B. Nuova.
- [F45] Kotobank, *焼杉*, https://kotobank.jp/word/焼杉 — B. Nuova.
- [F46] Kotobank, *胡粉*, https://kotobank.jp/word/胡粉 — B. Nuova.
- [F47] Kotobank, *檜皮葺* (Nihon Kokugo Daijiten, Yamakawa, Ōbunsha), https://kotobank.jp/word/檜皮葺 — B. Nuova.
- [F48] Agenzia per gli Affari Culturali, Bunka Isan Online, *檜皮葺・柿葺*, https://online.bunka.go.jp/heritages/detail/160318 — A. Nuova.
- [F49] Kotobank, *杮葺* (Yamakawa Nihonshi Shōjiten), https://kotobank.jp/word/杮葺 — B. Nuova.
- [F50] Kotobank, *藍染*, https://kotobank.jp/word/藍染 — B. Nuova.
- [F51] Kotobank, *金襴*, https://kotobank.jp/word/金襴 — B. Nuova.
- [F52] Miura Yasuko, articolo sulle decorazioni di Capodanno, All About, aggiornato 2025-12-04 (titolo non rilevato), https://allabout.co.jp/gm/gc/434219 — C. Nuova.

Fonti consultate che non contengono le informazioni cercate (non usate come prova): Jinja Honchō, *よくあるご質問* (https://www.jinjahoncho.or.jp/faq/: niente su 雲, verso della shimenawa, volpi); Ise Jingū, *内宮の授与品* (https://www.isejingu.or.jp/visit/amulet/naiku.html: non riporta il testo del taima); Kotobank, *戸帳* (https://kotobank.jp/word/戸帳: solo «registro di famiglia»); Izumo Ōyashiro, *よくあるご質問* (https://izumooyashiro.or.jp/faq: niente sul kamidana); pagina del negozio Miyachū su Rakuten (solo catalogo).

Riepilogo per attendibilità (fonti usate come prova, 54 in tutto): A 16 · B 33 · C 3 · D 2. La numerazione salta [F22]; [F17] rimanda a [F14].
