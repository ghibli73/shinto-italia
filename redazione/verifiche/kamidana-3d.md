---
slug: kamidana-3d
materiale: kamidana.html (pull request #35, bozza) — introduzione, «Che cosa stai guardando», oggetti MATS e MODS, funzioni ofuda / buildInner / buildExt; dossier redazione/dossier/kamidana-3d.md
data: 2026-12-17
esito: approvato
esito_prima_verifica: da correggere
---

# Verifica: gioco «Costruisci il tuo kamidana» (testi di kamidana.html)

> **Aggiornamento:** la seconda verifica dello stesso giorno (in fondo al verbale) dà esito **approvato**: le 24 stringhe obbligatorie e le 4 facoltative sono state applicate come da tabella.

**Sintesi dell'esito (prima verifica).** Il nucleo rituale del gioco è confermato dalle fonti riaperte, tutte di livello A o B: disposizione dei tre ofuda (centro Ise, destra di chi guarda ujigami, sinistra santuario di devozione), ordine degli ofuda sovrapposti, schema riso / sale / acqua, dicitura 天照皇大神宮, volpi come messaggere, nagare-zukuri stile più comune, verso della shimenawa e caso di Izumo. Il codice dispone ofuda e offerte nel verso giusto. Nessuna fonte è inventata e nessun contenuto è culturalmente scorretto: **non c'è motivo di bloccare**.

Restano però **24 stringhe da cambiare** (tabella finale) prima che la pagina possa passare a `Da approvare`: affermazioni date come fatto e che sono ipotesi (granai), traduzioni imprecise (paglia, cedro, lacca, porcellana), termini giapponesi non provati (maku-ita, tobari, «corda di Izumo»), una spiegazione non documentata (significato di 雲) e un paragrafo «Che cosa stai guardando» che oggi non dichiara le parti di fantasia. Altre 4 modifiche sono facoltative.

**Metodo e limiti.** Riaperte oggi 27 pagine delle 54 fonti del dossier (elenco in fondo), scelte fra quelle che reggono i fatti centrali. Anche il mio strumento di lettura restituisce estratti e non la pagina grezza: ho chiesto ogni volta la copia testuale delle frasi giapponesi, e le citazioni fra 「」 qui sotto sono quelle restituite come testuali. Le pagine di Jinja Honchō [F1], di Fushimi Inari [F28] e alcune voci dell'Encyclopedia of Shinto e di JAANUS sono state servite da copia archiviata (date fra ottobre e dicembre 2026). Dove una frase del dossier non è stata ritrovata, è scritto nella sezione «Citazioni non ritrovate».

## Tabella di verifica

Numerazione del dossier fra parentesi. Esiti: corretta / errata / non verificabile / da qualificare.

| # | Affermazione | Esito | Fonte di controllo | Correzione proposta |
| --- | --- | --- | --- | --- |
| 1 | (1.1) «Il kamidana è la mensola dei kami, il piccolo santuario di casa.» | corretta | [F1] 「厳密にはお神札をお祀りする「棚」のことを「神棚」、お神札を納める「お宮を模した入れ物」を「宮形」と言います」; la stessa pagina ammette che il miyagata «è chiamato anche kamidana». [F7] EOS: «A household Shinto altar» | Nessuna obbligatoria. Facoltativa: vedi tabella finale (intro). |
| 2 | (1.3) «Forme, nomi e disposizione seguono gli usi più diffusi» | da qualificare | [F5c] 「神社神道は本来氏神信仰ですから神社や地域により違いがあります」 | Vero per ofuda e offerte, non per materiali e alcuni oggetti. Riscrivere il paragrafo: tabella finale, `info.p`. |
| 3 | (1.4) Modelli generati con Blender e AI, ricostruzioni stilizzate | corretta | Regola 8 di CLAUDE.md | — |
| 4 | (2.1) Classica: «…(tana-ita): la forma più comune nelle case» | non verificabile («più comune») | [F6] conferma 宮形【みやがた】 e 棚板【たないた】; nessun dato sulla diffusione | Togliere il superlativo: `struct.classica.d`. |
| 5 | (2.3) «…come gli antichi granai da cui derivano i santuari» | da qualificare | [F3] 「高床式の穀倉の形式から宮殿形式に発展したものと考えられ」 (ipotesi, solo per lo stile di Ise); [F14] JAANUS: taisha-zukuri «is believed to have been derived from the raised floor grain storehouses»; [F8] EOS: né «granary» né «raised floor» compaiono, lo shinmei-zukuri è ricondotto all'architettura dal periodo Kofun | È un'**interpretazione**, e non riguarda «i santuari» in generale: `struct.rialzata.d`. |
| 6 | (2.4) «fascia frontale (maku-ita)» | non verificabile | Assente in [F1], [F6], [F23]. Una ricerca mostra 幕板 solo in titoli di schede di vendita (「神棚板用幕板セット」), non aperte: indizio di uso commerciale, non prova di che cosa designi | Togliere il termine giapponese: `struct.cornice.d`. |
| 7 | (2.5) «Hakomiya: … teca con vetro, adatto dove c'è polvere o poco spazio» | da qualificare | [F6] 「最近では、コンパクトな箱宮【はこみや】も数多く出ています」: solo «compatto» e «oggi molto diffuso». Vetro e polvere assenti (il vetro compare solo in titoli commerciali, non aperti) | `struct.teca.d`: il vetro attribuito al modello, via la polvere. |
| 8 | (3.1) Shinmei-zukuri: due falde diritte, chigi, katsuogi, come a Ise | corretta | [F3] 「萱葺の屋根の上には鰹木が置かれていること」, 「千木は屋根の搏風が伸びた形状」, 「檜の素木造り」; [F8] linea del tetto senza curvatura; [F15] «forked finials», «billets katsuogi» | — |
| 9 | (3.2) Nagare-zukuri: falda anteriore allungata; «lo stile più diffuso nei santuari» | corretta | [F8] EOS: lo stile più comune, in tutto il paese (resa in parafrasi dallo strumento); [F16] «widely used», «not confined to any particular region» | — |
| 10 | (3.3) Kirizuma: due falde semplici, senza ornamenti | corretta | [F15] chiama il tetto dello shinmei «simple gable type (kirizuma yane)»: «senza ornamenti» è scelta del modello | Facoltativa (tabella finale). |
| 11 | (3.4) «Kayabuki: tetto … di paglia …, come nei santuari più antichi e nelle case di campagna» | da qualificare | [F19] JAANUS: letteralmente copertura di miscanto; *kaya* copre erbe, canne e paglia; legata alle case rurali (minka), con alcuni edifici di santuari e templi. [F3] Ise: 「屋根は萱葺」. «Santuari più antichi»: nessuna fonte | `roof.kayabuki.n`, `roof.kayabuki.d`, `MATS.kaya.n`. |
| 12 | (3.5) Kasuga-zukuri … «come a Nara» | corretta | [F8] EOS: secondo stile per diffusione, concentrato nell'area di Nara e nel Kinki | Facoltativa (tabella finale). |
| 13 | (4.1, 5.3) Issha-zukuri: una porta, ofuda uno dietro l'altro (codice: Ise davanti, ujigami, poi sūkei) | corretta | [F2] 「一社造りの宮形の場合は、神宮大麻を1番手前に、その後ろに氏神さま、その後ろに崇敬する神社のお神札を重ねてお納めします」; [F4] 「御扉が一つの神棚は手前が神宮大麻、その奥に氏神さま…の順に重ねます」 | — |
| 14 | (4.2) Sansha-zukuri: tre porte, una per ofuda | corretta | [F2] 「三社造りの宮形では、中央に…神宮大麻を、向かって右に地元の氏神さまのお神札を、向かって左に崇敬している神社のお神札を」 | — |
| 15 | (4.3) «padiglione principale (honden)» | da qualificare (glossario) | Glossario: honden = «santuario principale». [F15] «raised several steps above ground level and is surrounded by a railed veranda» | `front.scala.d`. |
| 16 | (5.1) «Un solo ofuda: il Jingū taima del santuario di Ise» | corretta | [F4], [F2]; [F11] EOS: nome *Jingū taima* dalla riforma del 1871–72 | Facoltativa (tabella finale). |
| 17 | (5.2) «a destra il santuario locale (ujigami), a sinistra…» | da qualificare | [F2] (sopra), [F4] 「中央に神宮大麻、向かって右に氏神さま、左にその他の崇敬神社」, [F5b], [F21]. Codice: ujigami a x positivo = destra di chi guarda. Coerente | Dire «di chi guarda»: `inner.tre.d`. |
| 18 | (5.4) «Shinkyō: lo specchio sacro posto davanti all'ofuda» | da qualificare | [F1] 「宮形の前に置く神鏡」: davanti al **miyagata**. [F6] 御神鏡【ごしんきょう】 fra gli oggetti necessari. Nel modello lo specchio è nell'apertura | `inner.specchio.d`: uso documentato + posizione del modello dichiarata. |
| 19 | (5.5) Misu: tendina di bambù | corretta | [F6] 御簾【みす】 fra gli elementi facoltativi; [F23] 内陣御簾 | — |
| 20 | (5.6) «Kifuda: l'ofuda inciso su una tavoletta di legno» | da qualificare | [F13] EOS: «may be made of wood, paper, or metal and bear a written or printed inscription». «Inciso» assente. *Kifuda* nel senso di ofuda di legno: solo fonte C, non riaperta | `inner.kifuda.d`. |
| 21 | (5.7) Inari «kami del riso e della prosperità. Si accompagna alle volpi e al torii rosso» | da qualificare | [F27] EOS: «intimately related to rice and grain cultivation», «commercial prosperity»; [F28] 「「稲荷大神様」のお使い(眷族)はきつねとされています」; il vermiglio 「古代の宮殿や神社仏閣に多く用いられています」 (non esclusivo di Inari) | Dire che le volpi sono messaggere: `inner.inari.d`. |
| 22 | (5.8) «Gohei … segno della presenza del kami» | da qualificare | [F29] EOS: in origine offerta (mitegura); poste nel santuario come offerte, usate come *mishōtai*, come ornamento o per purificare | `inner.gohei.d`. Il gohei al posto dell'ofuda nel miyagata non è documentato: va dichiarato in `info.p`. |
| 23 | (5.9) «Tobari: le tende di seta aperte ai lati» | non verificabile | [F23] (D): 内陣戸帳 con lettura **ないじんとちょう** (tochō). Kotobank 戸帳: solo こちょう «registro di famiglia». «Tobari», «seta» e «aperte ai lati» senza fonte. [F6] cita solo 幕【まく】 | Togliere il termine: `inner.tobari.n`, `inner.tobari.d`. |
| 24 | (6.1) Shimenawa con shide | corretta | [F1] 「その内側が神聖・清浄な状態であることを示すもの」; [F30] EOS: torsione a sinistra, shide; [F5c] 「紙垂は一般的には四枚垂らします」 | — |
| 25 | (6.2) «La gobō-jime è più spessa a destra» | da qualificare | [F5c] 「関東以北では太い方を向かって右にするのが一般的です」 e 「張り方も全国各地によって違います」; [F30] EOS: «the thick end to the right», senza punto di vista. Kotobank 牛蒡注連 (Daijisen): 「ごぼうのように細長く、堅くくくった注連縄」: nessun dizionario dice che ha un'estremità più grossa | `ext.d`: «di norma», «di chi guarda», forma attribuita al modello. |
| 26 | (6.3) «Corda di Izumo … [più spessa] al centro» | non verificabile (nome e forma) | [F32] Izumo Ōyashiro: a Izumo 「向かって左方を上位、右方を下位」, cioè la corda parte da sinistra, al contrario dell'uso comune; **nessun cenno allo spessore**. [F33] JTA: nel Kaguraden estremità sinistre tozze, destre affusolate | Rinominare senza Izumo: `ext.izumo.n`, `ext.d`. Non accolgo «ricorda le grandi corde di Izumo»: nessuna fonte riaperta descrive quelle corde come spesse al centro. |
| 27 | (6.4) Sakaki ai lati | corretta | [F1] 「榊は常に緑を保つ常緑樹で古くから御神前へのお供えに使われてきました」; [F6] 榊立 | — |
| 28 | (6.5) Riso, sale, acqua (modello: riso al centro dietro, sale a destra di chi guarda, acqua a sinistra) | corretta | [F4] 「神棚側の中央にお米を置き、向かって右にお塩、左にお水を並べて、2列に配置します」; [F1] 「米、塩、水を基本として、可能であれば酒なども」 | — |
| 29 | (6.6) Sake in due heishi | corretta (posizione: variante) | [F1] 「酒は瓶子(へいし)という白色陶製の祭器具」; [F4] 「お酒も供える例は、2列目にお酒を並べて、3列に配置します」 | Nessun testo. Nota per lo sviluppo, facoltativa: per seguire lo schema di Ise gli heishi vanno nella fila di mezzo. |
| 30 | (6.7) Lanterne | corretta | [F6] 「燈籠【とうろう(電気式)】」; [F1] 神灯 | — |
| 31 | (6.8) Candele | **corretta** (il dossier le dava non verificate) | [F6] 「結燈台【むすびとうだい(ローソク立)】或いは燈籠【とうろう(電気式)】」: il portacandele è fra gli oggetti necessari | Nessuna. Il punto aperto 4 del dossier si chiude. |
| 32 | (6.9) Volpi di Inari | corretta, da qualificare nel paragrafo finale | [F28] (riga 21). [F27] EOS registra anche santuari in cui gli spiriti-volpe sono venerati («Myōbusha (or Byakkosha) where fox spirits are worshipped»). Coppia di volpi sul kamidana: nessuna fonte | Dichiarare in `info.p`. |
| 33 | (6.10, 6.11) Komainu e torii sul kamidana | non verificabile (sul kamidana) | Assenti in [F1], [F6], [F7], [F21] | Dichiarare in `info.p` come elementi dei santuari portati in miniatura. |
| 34 | (6.12) «Il carattere 雲 … indica che sopra c'è soltanto il cielo» | da qualificare | [F5] 「どうしても上の階が気になる場合、神棚の宮形の上に「雲」「天」「空」などと墨書して貼ることもあります」: uso facoltativo; **nessuna spiegazione del significato** | `ext.d`: descrivere l'uso, togliere la spiegazione. |
| 35 | (7.1) 天照皇大神宮 sul Jingū taima | corretta | [F21] 「中央　神宮大麻(天照皇大神宮)」; [F5b] 「中央に伊勢大麻(天照皇大神宮)」. [F11] EOS parla della sostituzione della vecchia iscrizione *Tenshō Kōtai Jingū* con l'impronta dei sigilli: passo ambiguo, non contraddice due fonti A attuali. [F2] e [F4] non riportano la dicitura | Nessuna. Resta utile un'immagine ufficiale del taima. |
| 36 | (7.2, 7.3, 7.5) 氏神神社 e 崇敬神社 sugli ofuda (anche sul kifuda) | da qualificare | [F40] 「氏神神社とは、自らが居住する地域の氏神さまをお祀りする神社」, 「崇敬神社とは…個人の特別な信仰等により崇敬される神社」: nomi di categoria | Tenere come segnaposto e dichiararlo in `info.p`. |
| 37 | (7.4) 稲荷大神 | corretta | [F28]: la stringa compare (「稲荷大神様」). Dicitura reale degli ofuda di Fushimi non verificata: la pagina non parla di ofuda | Nessuna; coperta dalla dichiarazione di `info.p` (ofuda stilizzati). |
| 38 | (8.2) «Sugi (cedro)» | da qualificare | Kotobank 杉 [F42]: *Cryptomeria japonica* (non è un *Cedrus*) | `MATS.sugi.n`, `MATS.yakisugi.n`. |
| 39 | (8.7) «Lacca vermiglio» | da qualificare | [F28] 朱色 come colore; nessuna fonte parla di lacca | `MATS.vermiglio.n`. |
| 40 | (8.10) «Corteccia di cipresso (hiwada)» | da qualificare | [F15] «cypress bark»; 檜皮 = corteccia di hinoki ([F47], [F48] non riaperte) | `MATS.hiwada.n`. |
| 41 | (8.12) «Scandole di cedro (kokera)» | da qualificare | [F15] «Japanese cedar shingles» (= sugi); [F49] non riaperta | `MATS.kokera.n`. |
| 42 | (8.20) «Porcellana bianca» | da qualificare | [F1] 「白色陶製の祭器具」: ceramica bianca | `MATS.porcellana.n`. |
| 43 | (8.x) Hinoki, keyaki, kiri, gofun, kawara, washi, aizome, kinran, rame | non riaperte (campione) | Solo [F3] 檜 e [F15] rame («now usually overlaid with copper sheeting») | Nessuna modifica ai nomi. |
| 44 | (8.x) Noce, lacca nera, foglia d'oro, celadon, ottone, ceramica nera, yakisugi, gofun, indaco, tegole su un kamidana | non verificabile | Nessuna fonte | Dichiarare in `info.p`. |

## Decisioni sulle correzioni consigliate dal dossier

| Correzione | Decisione | Nota |
| --- | --- | --- |
| takayuka (2.3) | accolta con modifica | «Si ritiene», come scrive Ise Jingū; niente «ipotesi diffusa» (la diffusione non è provata). |
| kayabuki (3.4, 8.11) | accolta con modifica | Cambia anche il nome della forma (`Paglia` → `Kayabuki`). |
| tre ofuda (5.2) | accolta | — |
| shinkyō (5.4) | accolta con modifica | Il modello lo mette nell'apertura: il testo lo dice. |
| kifuda (5.6) | accolta con modifica | «iscrizione scritta o stampata» (EOS), con il senso letterale del termine. |
| gohei (5.8) | accolta con modifica | Tre usi, come nell'EOS. |
| gobō-jime (6.2) | accolta con modifica | La forma «più spessa a un'estremità» attribuita al modello: i dizionari non la definiscono così. |
| «corda di Izumo» (6.3) | accolta con modifica | Nuovo nome accolto; il rimando a Izumo nella descrizione è **respinto**. |
| 雲 (6.12) | accolta con modifica | Solo l'uso; la spiegazione «pensato come cielo» è **respinta** (nessuna fonte, nemmeno come credenza popolare). |
| segnaposto 氏神神社 / 崇敬神社 (7.2–7.5) | accolta | Nel paragrafo finale. |
| «Che cosa stai guardando» (1.3) | accolta con modifica | Testo completo nella tabella finale. |
| struttura classica (2.1) | accolta con modifica | Anche «tradizionale» è senza fonte: formulazione solo descrittiva. |
| hakomiya (2.5) | accolta con modifica | Il vetro è «qui», nel modello. |
| scalinata / honden (4.3) | accolta con modifica | — |
| materiali (8.2, 8.6, 8.7, 8.10, 8.11, 8.12, 8.20) | accolte; 8.7 con modifica | «Vermiglio» senza «(shu)»: la lettura non è stata controllata su una fonte. |
| heishi nella fila di mezzo (6.6) | rinviata allo sviluppo | Riguarda il modello, non i testi; non è un errore. |

## Punti aperti: formulazione prudente

| Punto | Decisione | Come si pubblica |
| --- | --- | --- |
| maku-ita | si toglie il termine | `struct.cornice.d` senza parola giapponese. Si potrà rimettere con una fonte che mostri che cosa indica 幕板 su un kamidana. |
| tobari / tochō | si toglie il termine | `inner.tobari.n` = «Tende», descrizione senza «seta» e con la forma dichiarata scelta del gioco. «Tochō» è attestato solo da un produttore (D) e per la tenda interna, non per tende aperte ai lati. |
| candele | chiuso | Il portacandele (ローソク立) è nell'elenco di Hokkaidō Jinjachō [F6]. Il nome resta. |
| komainu, torii | dichiarare | `info.p`: «elementi dei santuari portati qui in miniatura». Nessun testo che li presenti come arredo consueto del kamidana. |
| volpi sul kamidana | dichiarare | Come sopra, più «messaggere di Inari» in `info.p` e in `inner.inari.d`. |
| gohei nel miyagata | dichiarare | `info.p`: «il gohei al posto dell'ofuda» fra le soluzioni di disegno. |
| sake ai lati del riso | nessun testo | Non affermare nulla sulla posizione. Facoltativo spostare gli heishi nella fila di mezzo. |
| materiali di fantasia | dichiarare | `info.p`: «scelte estetiche, non usi documentati». Non scrivere «non si usano mai»: anche questo non è provato. |
| hakomiya con vetro | attribuire al modello | «qui con il fronte in vetro». |
| significato di 雲 | togliere | Resta l'uso, documentato. |
| testo esatto del taima; ofuda di Fushimi | nessuna modifica | Ofuda dichiarati stilizzati in `info.p`. Nessuna rimozione richiesta. |

Nessun elemento va rimosso dal gioco.

## Citazioni non ritrovate sull'originale

1. **«Tutte le fonti precisano 向かって右 / 左»** (5.2). La coppia completa c'è solo in Jinja Honchō [F2]. Ise Jingū [F4] e Hokkaidō [F5b] scrivono 「向かって右に…、左に…」; Shimane [F21] scrive 「向右」 e 「向左」. Il senso è lo stesso; la citazione è esatta solo per [F2].
2. **一社造 / 三社造 attribuiti anche a Ise, Shimane e Hokkaidō** (4.1, 4.2). Ritrovati solo in [F2], nella grafia 一社造り / 三社造り. Ise scrive 「御扉が一つ / 三つの神棚」, Hokkaidō 「扉が一つ / 三つ以上」.
3. **«神宮大麻» in Hokkaidō Q03** (7.1). La pagina [F5b] scrive 「伊勢大麻【いせたいま】(天照皇大神宮)」, non 神宮大麻.
4. **茅 per Ise** (3.4). [F3] scrive 萱葺 (萱), non 茅.
5. **«高床式神明造» di Miyachū** (2.3). Lo strumento ha restituito come titolo della scheda 「神明造り」 con la nota 「穀物蔵から発達した」; la stringa 高床式神明造 non è stata confermata. Anche kinran, donsu e aya come stoffe della tenda non sono stati ritrovati.
6. **«Nessuna fonte nomina le candele»** (6.8). Smentito da [F6] (riga 31).
7. **Jinja Honchō [F1]: sakaki «ai due lati», «acqua cambiata ogni giorno», schemi delle offerte «su una, due o tre file secondo lo spazio»** (6.4, 6.5, divergenza 6). Non presenti nei passi restituiti; possono essere nella pagina, ma non li ho visti.
8. **鼓胴型, 大黒締め** (punto aperto 8): [F35] non riaperta; fonte D, non usata.
9. **«Gobō-jime = shimenawa con un'estremità più spessa»** (tabella dei termini). Né [F5c] né i dizionari lo dicono.
10. **«Katsuogi» anche 堅魚木, 勝男木** (tabella dei termini): non controllato; [F3] scrive 鰹木, [F23] 鰹魚木.

Non riaperte e quindi non confermate da me: [F4b], [F9], [F10], [F12], [F17b], [F18], [F20], [F24]–[F26], [F31], [F34]–[F39], [F41], [F43]–[F52].

## Termini e traslitterazioni

- Macron corretti nei testi visibili: Jingū, Shinkyō, gobō-jime. «Izumo», «Ise», «Inari», «Nara» senza macron: giusto.
- Gli id interni `tobari`, `izumo`, `toro` non sono visibili: possono restare.
- «honden»: usare «santuario principale» (glossario).
- «shimenawa»: il glossario non fissa il genere; nei testi approvati è femminile («la gobō-jime», «la corda»). Proporre di fissarlo nel glossario.
- «shide»: il glossario ha 四手; Hokkaidō Jinjachō scrive 紙垂. Proporre di registrare la variante.
- Aggiunte proposte a `redazione/glossario.json`: kamidana (神棚), miyagata (宮形), tana-ita (棚板), hakomiya (箱宮), Jingū taima (神宮大麻), sūkei jinja (崇敬神社), shinkyō (神鏡), misu (御簾), gohei (御幣), sakaki (榊), heishi (瓶子), tōrō (燈籠), issha-zukuri / sansha-zukuri (一社造り / 三社造り), shinmei-zukuri, nagare-zukuri, kasuga-zukuri, kayabuki (萱葺 / 茅葺), takayuka (高床), gobō-jime (牛蒡注連).
- Da **non** inserire finché manca una fonte: maku-ita, tobari / tochō, kifuda nel senso di ofuda.

## Conformità alle regole del progetto

- **Santuario ≠ tempio**: nessun «tempio» nei testi del gioco (la parola compare solo nel menu, per il nome storico della pagina). Conforme.
- **Kami ≠ yōkai**: non pertinente; nessuna confusione.
- **Volpi**: mai presentate come kami; con `inner.inari.d` corretto diventano esplicitamente messaggere. La posizione è quella di Fushimi Inari Taisha; l'EOS registra anche culti degli spiriti-volpe: è una delle letture, e il testo non la assolutizza.
- **Regola 1 (niente dati inventati)**: violata in forma lieve da «la forma più comune», «santuari più antichi», «adatto dove c'è polvere», «indica che sopra c'è soltanto il cielo», «maku-ita», «tobari», «corda di Izumo». Tutte corrette nella tabella finale.
- **Regola 2 (etichette)**: l'origine dai granai passa da fatto a interpretazione («si ritiene»). Usi rituali presentati come «di norma», con le varianti regionali.
- **Regola 3 (stereotipi, banalizzazioni)**: il tono è rispettoso. Rischio residuo: un gioco che permette di comporre un altare con oggetti di fantasia può far credere che tutto sia uso reale; il nuovo `info.p` lo evita. Nessuno stereotipo sul Giappone.
- **Regola 8 (immagini AI)**: i modelli sono dichiarati generati con AI. In `redazione/grafica/registro.json` ci sono voci per kamidana; non ne ho controllato tipo e completezza: lo verifichi l'orchestratore.

## Testo attuale → testo approvato

I testi sono scritti in chiaro: nel JavaScript gli apostrofi vanno resi con `\'`, come nel file attuale.

### Obbligatorie (24)

| # | Id | Testo attuale | Testo approvato |
| --- | --- | --- | --- |
| 1 | `info.p` (paragrafo sotto «Che cosa stai guardando») | I modelli 3D sono originali di Shinto in Italia: sono stati generati con Blender insieme a un'intelligenza artificiale e sono ricostruzioni stilizzate, non la copia di un kamidana preciso. Forme, nomi e disposizione seguono gli usi più diffusi; nelle case e nei santuari reali le varianti sono molte. | I modelli 3D sono originali di Shinto in Italia: sono stati generati con Blender insieme a un'intelligenza artificiale e sono ricostruzioni stilizzate, non la copia di un kamidana preciso. La disposizione degli ofuda e delle offerte di riso, sale e acqua segue le indicazioni di Jinja Honchō e di Ise Jingū; le usanze, però, cambiano da zona a zona e da santuario a santuario. Il resto è in parte gioco: molti materiali (lacche, foglia d'oro, tegole, legno bruciato, celadon e altri) sono scelte estetiche, non usi documentati per un kamidana di casa; komainu, torii e volpi, messaggere di Inari, sono elementi dei santuari portati qui in miniatura; il gohei al posto dell'ofuda, le tende e le forme «slanciata» e «moderna» sono soluzioni di disegno. Anche gli ofuda sono stilizzati: su quelli laterali si leggono 氏神神社 (santuario dell'ujigami) e 崇敬神社 (santuario di devozione), che sono nomi di categoria e non di santuari reali. |
| 2 | `struct.classica.d` | Miyagata su mensola (tana-ita): la forma più comune nelle case. | Miyagata su mensola (tana-ita): il piccolo santuario che ospita gli ofuda, posato sulla sua mensola. |
| 3 | `struct.rialzata.d` | Pavimento rialzato su pilastri (takayuka), come gli antichi granai da cui derivano i santuari. | Pavimento rialzato su pilastri (takayuka). Si ritiene che lo stile di Ise derivi dagli antichi granai rialzati. |
| 4 | `struct.cornice.d` | Mensola con tettuccio e fascia frontale (maku-ita) che incorniciano il santuario dall'alto. | Mensola con tettuccio e fascia frontale che incorniciano il santuario dall'alto. |
| 5 | `struct.teca.d` | Hakomiya: il santuario chiuso in una teca con vetro, adatto dove c'è polvere o poco spazio. | Hakomiya: il santuario racchiuso in una cassa, una forma compatta oggi molto diffusa; qui con il fronte in vetro. |
| 6 | `roof.kayabuki.n` | Paglia | Kayabuki |
| 7 | `roof.kayabuki.d` | Kayabuki: tetto spesso di paglia con colmo rinforzato, come nei santuari più antichi e nelle case di campagna. | Kayabuki: tetto spesso di erbe e canne (kaya), come quello di Ise Jingū e delle case di campagna. |
| 8 | `front.scala.d` | Veranda e scalinata, come il padiglione principale (honden) di un santuario in miniatura. | Veranda e scalinata, come in un honden, il santuario principale, in miniatura. |
| 9 | `inner.tre.d` | Tre ofuda: al centro Ise, a destra il santuario locale (ujigami), a sinistra un santuario a cui si è devoti. | Tre ofuda: al centro Ise, a destra di chi guarda il santuario locale (ujigami), a sinistra un santuario a cui si è devoti (sūkei jinja). |
| 10 | `inner.specchio.d` | Shinkyō: lo specchio sacro posto davanti all'ofuda. | Shinkyō: lo specchio sacro. Di norma si pone davanti al miyagata; qui è nell'apertura, davanti all'ofuda. |
| 11 | `inner.kifuda.d` | Kifuda: l'ofuda inciso su una tavoletta di legno invece che su carta. | Kifuda («tavoletta di legno»): un ofuda di legno invece che di carta, con l'iscrizione scritta o stampata. |
| 12 | `inner.inari.d` | Ofuda di Inari, kami del riso e della prosperità. Si accompagna alle volpi e al torii rosso. | Ofuda di Inari Ōkami, kami legato al riso e alla prosperità. Nei suoi santuari si incontrano le volpi, sue messaggere, e i torii vermigli. |
| 13 | `inner.gohei.d` | Gohei: l'asta con le strisce di carta a zigzag, segno della presenza del kami. | Gohei: l'asta con le strisce di carta a zigzag. Nata come offerta al kami, è usata anche come oggetto in cui il kami risiede e per purificare. |
| 14 | `inner.tobari.n` | Tende tobari | Tende |
| 15 | `inner.tobari.d` | Tobari: le tende di seta aperte ai lati, davanti all'ofuda. | Tende di stoffa aperte ai lati, davanti all'ofuda: qui la forma è una scelta del gioco. |
| 16 | `ext.izumo.n` | Corda di Izumo | Corda spessa al centro |
| 17 | `ext.d` | Tocca per aggiungere o togliere; delle tre corde (shimenawa) ne resta una. La gobō-jime è più spessa a destra, quella di Izumo al centro. Il carattere 雲 (nuvola) sopra il kamidana indica che sopra c'è soltanto il cielo. | Tocca per aggiungere o togliere; delle tre corde (shimenawa) ne resta una. La gobō-jime qui ha un'estremità più spessa: di norma va a destra di chi guarda, ma l'uso cambia da zona a zona. La terza corda è spessa al centro. Se sopra il kamidana c'è un altro piano, a volte si attacca sopra il santuario un foglio con il carattere 雲 (kumo, «nuvola»). |
| 18 | `MATS.sugi.n` | Sugi (cedro) | Sugi (criptomeria) |
| 19 | `MATS.yakisugi.n` | Yakisugi (cedro bruciato) | Yakisugi (sugi carbonizzato) |
| 20 | `MATS.vermiglio.n` | Lacca vermiglio | Vermiglio |
| 21 | `MATS.hiwada.n` | Corteccia di cipresso (hiwada) | Corteccia di hinoki (hiwada) |
| 22 | `MATS.kaya.n` | Paglia (kaya) | Erbe e canne (kaya) |
| 23 | `MATS.kokera.n` | Scandole di cedro (kokera) | Scandole di legno (kokera) |
| 24 | `MATS.porcellana.n` | Porcellana bianca | Ceramica bianca |

### Facoltative (4)

| # | Id | Testo attuale | Testo approvato |
| --- | --- | --- | --- |
| F1 | `intro.p` (paragrafo sotto l'H1, prima frase) | Il kamidana è la mensola dei kami, il piccolo santuario di casa. | Il kamidana è la mensola dei kami, l'altare shintoista di casa; il piccolo santuario che ospita gli ofuda si chiama miyagata. |
| F2 | `roof.kirizuma.d` | Kirizuma: due falde semplici e spesse, senza ornamenti sul colmo. | Kirizuma: il tetto a due falde più semplice; qui senza ornamenti sul colmo. |
| F3 | `roof.kasuga.d` | Kasuga-zukuri: il timpano guarda in avanti e una tettoia ripara l'ingresso, come a Nara. | Kasuga-zukuri: il timpano guarda in avanti e una tettoia ripara l'ingresso, come a Kasuga Taisha, a Nara. |
| F4 | `inner.ofuda.d` | Un solo ofuda: il Jingū taima del santuario di Ise. | Un solo ofuda: il Jingū taima di Ise Jingū. |

Le altre stringhe (`struct.slanciata`, `roof.shinmei`, `roof.nagare`, `roof.piano`, `front.issha`, `front.sansha`, `front.moderno`, `inner.misu`, i nomi degli oggetti, gli altri materiali e le quattro scritte sugli ofuda) restano come sono.

## Fonti riaperte il 2026-12-17

[F1] https://www.jinjahoncho.or.jp/omatsuri/kamidana/ (copia archiviata) · [F2] https://www.jinjahoncho.or.jp/omatsuri/ofuda/ · [F3] https://www.isejingu.or.jp/about/architecture/ · [F4] https://www.isejingu.or.jp/about/jingutaima/ofuda_howto.html · [F5] https://hokkaidojinjacho.jp/ritual-dwelling/qa-01/ · [F5b] https://hokkaidojinjacho.jp/ritual-dwelling/qa-03/ · [F5c] https://hokkaidojinjacho.jp/ritual-dwelling/qa-08/ · [F6] https://hokkaidojinjacho.jp/ritual-dwelling/qa-04/ · [F7] https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9666 · [F8] https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9696 · [F11] https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9634 · [F13] https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9633 · [F14] https://www.aisf.or.jp/~jaanus/deta/t/taishazukuri.htm · [F15] https://www.aisf.or.jp/~jaanus/deta/s/shinmeizukuri.htm · [F16] https://projects.mcah.columbia.edu/jaanus/node/5310 · [F19] https://www.aisf.or.jp/~jaanus/deta/k/kayabuki.htm · [F21] https://www.shimane-jinjacho.or.jp/shinto/kamidana.html · [F23] https://www.ise-miyachu.co.jp/kamidana-meisyou.pdf · [F27] https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9027 · [F28] https://inari.jp/about/faq/ (copia archiviata) · [F29] https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9612 · [F30] https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9616 · [F32] https://izumooyashiro.or.jp/archives/faq/7902 · [F33] https://www.mlit.go.jp/tagengo-db/en/R3-00183.html · [F40] https://www.jinjahoncho.or.jp/shinto/sukeijinja/ · [F42] https://kotobank.jp/word/杉 · Kotobank 戸帳 https://kotobank.jp/word/戸帳

Fonte nuova, da aggiungere a `redazione/fonti.json` (B): Kotobank, *牛蒡注連* (Digital Daijisen; Seisen-ban Nihon Kokugo Daijiten), https://kotobank.jp/word/牛蒡注連

## Per sbloccare

Non applicabile: l'esito della prima verifica era `da correggere`, non `bloccato`.

## Seconda verifica (2026-12-17)

**Esito complessivo aggiornato: `approvato`.**

Metodo: riletto `kamidana.html` (righe 236–357: paragrafo sotto l'H1, paragrafo «Che cosa stai guardando», oggetti `MATS` e `MODS`) e confrontata ogni stringa, parola per parola, con la colonna «Testo approvato». Poi cercati nel file i testi vecchi. Non ho eseguito la pagina in un browser: il controllo riguarda il testo sorgente.

| # | Id | Esito |
| --- | --- | --- |
| 1 | `info.p` | conforme |
| 2 | `struct.classica.d` | conforme |
| 3 | `struct.rialzata.d` | conforme |
| 4 | `struct.cornice.d` | conforme |
| 5 | `struct.teca.d` | conforme |
| 6 | `roof.kayabuki.n` | conforme |
| 7 | `roof.kayabuki.d` | conforme |
| 8 | `front.scala.d` | conforme |
| 9 | `inner.tre.d` | conforme |
| 10 | `inner.specchio.d` | conforme |
| 11 | `inner.kifuda.d` | conforme |
| 12 | `inner.inari.d` | conforme |
| 13 | `inner.gohei.d` | conforme |
| 14 | `inner.tobari.n` | conforme |
| 15 | `inner.tobari.d` | conforme |
| 16 | `ext.izumo.n` | conforme |
| 17 | `ext.d` | conforme |
| 18 | `MATS.sugi.n` | conforme |
| 19 | `MATS.yakisugi.n` | conforme |
| 20 | `MATS.vermiglio.n` | conforme |
| 21 | `MATS.hiwada.n` | conforme |
| 22 | `MATS.kaya.n` | conforme |
| 23 | `MATS.kokera.n` | conforme |
| 24 | `MATS.porcellana.n` | conforme |
| F1 | `intro.p` | conforme |
| F2 | `roof.kirizuma.d` | conforme |
| F3 | `roof.kasuga.d` | conforme |
| F4 | `inner.ofuda.d` | conforme |

**Testi vecchi.** Nessuna occorrenza residua di: «Paglia», «cedro», «maku-ita», «Corda di Izumo», «soltanto il cielo», «padiglione», «Lacca vermiglio», «Porcellana», «cipresso», «inciso», «più comune», «polvere», «santuari più antichi», «segno della presenza», «torii rosso». La parola `tobari` resta solo come identificativo interno (righe 348, 583, 622), non visibile al lettore: ammesso, come già indicato in «Termini e traslitterazioni».

**Apostrofi.** Nelle stringhe JavaScript sono resi con `\'`; nei due paragrafi HTML sono apostrofi semplici. Corretto.

**Stringhe non toccate.** Le voci che dovevano restare invariate (`struct.slanciata`, `roof.shinmei`, `roof.nagare`, `roof.piano`, `front.issha`, `front.sansha`, `front.moderno`, `inner.misu`, nomi degli oggetti, altri materiali) sono invariate nelle righe rilette. Le scritte sugli ofuda in `buildInner` non sono state rilette in questa seconda verifica; la ricerca dei testi vecchi non segnala modifiche in quella zona.

**Restano aperti, senza effetto sull'esito:**
- la posizione dei due heishi del sake (facoltativa, riguarda il modello);
- le aggiunte al glossario e a `fonti.json`;
- il controllo delle voci su kamidana in `redazione/grafica/registro.json`, a cura dell'orchestratore;
- le fonti non riaperte e le citazioni non ritrovate elencate sopra, che riguardano il dossier e non i testi pubblicati.
