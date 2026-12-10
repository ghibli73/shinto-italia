---
slug: kami-base
materiale: /home/claude/kami-redesign/dossier-kami-base.md; /home/claude/kami-redesign/kami-classificazione.json
data: 2026-12-10
esito: da correggere
---

# Verifica: Compendio dei kami — dossier di base (136 voci)

Esito complessivo: **da correggere**. Nessuna fonte inventata, nessuna affermazione centrale smentita. Le correzioni sono puntuali e sono elencate sotto. Il dossier è prudente e dichiara bene i propri limiti; le sue cautele sui punti delicati reggono quasi tutte.

Copia corretta dei dati: `/home/claude/kami-redesign/kami-classificazione-verificata.json`.

## Limiti di questa verifica

- **Nessun terminale.** `git fetch` e `git show origin/main:...` non eseguiti. Ho confrontato la copia di lavoro `/home/claude/shinto-italia/redazione/dati/kami.json` (ramo `main` locale) con `/tmp/kami-f1/redazione/dati/kami.json`. `origin/main` resta **non riaperto**.
- **Controllo a campione.** Riaperte 19 pagine EOS, l'Index of Kami (PDF) e 6 fonti esterne. Nel JSON: 65 voci confermate, 21 corrette, 50 non riaperte.
- **Letture tramite strumento automatico.** Le pagine sono lette con uno strumento che riassume e cita: affidabile per il contenuto, meno per la grafia dei singoli caratteri. Il controllo «a vista» sul PDF dei kanji **non è stato possibile nemmeno in questa sessione**: ho una seconda estrazione indipendente, non una lettura a occhio.
- Dove propongo un kanji o un dato che viene dalla mia conoscenza e non da una fonte aperta oggi, è scritto «non verificato in questa sessione». Non va pubblicato così.

## Esito per blocco

| Blocco | Esito | In breve |
| --- | --- | --- |
| 1. Allineamento dell'elenco | approvato con una nota | 136 voci, stesso ordine; una sola differenza (n. 80) |
| 2. Classificazione | da correggere | 2 voci cambiano tipo (88, 89); un'etichetta di tipo da allargare (57, 86); 6 doppioni e 5 «non attestati» confermati |
| 3. Kanji | da correggere | 5 correzioni o integrazioni; 4 kami in evidenza senza kanji da fonte |
| 4. Punti delicati | da correggere | 6 punti su 10 ora hanno una fonte; «uno su tre» resta senza fonte |
| 5. Conteggio | da correggere | 69 / 83 / 94 (era 69 / 81 / 92) |
| Nomi | decisione del proprietario applicata | trattini tenuti, «-hime» unificato, forma EOS in `nome_nelle_fonti`; 5 scelte da confermare |

## Blocco 1 — Allineamento dell'elenco

Confrontati i 136 nomi uno per uno fra le due copie: stesso numero, stesso ordine, stessi nomi, **tranne la voce 80**.

| Voce | Copia `main` locale (usata dal dossier) | Ramo `kami-f1` | Nota |
| --- | --- | --- | --- |
| 80 | Suseri‑hime (Consorte di Ōkuninushi) | Suseri‑bime (Consorte di Ōkuninushi), slug `suseri-bime` | Il ramo più recente ha già la forma che il proprietario ha deciso di tenere. |

La numerazione del dossier vale per entrambe le copie. Resta da confermare con `git show` che `origin/main` coincida con la copia locale.

I 12 kami in evidenza (`in_evidenza: true` in `kami-f1`): 1 Amaterasu, 2 Tsukuyomi, 3 Izanagi, 4 Izanami, 8 Susanoo, 10 Raijin, 14 Konohanasakuya‑hime, 15 Inari, 26 Hachiman, 32 Ōkuninushi, 40 Tenjin, 49 Ebisu.

## Blocco 2 — Classificazione

### Correzioni

| Voce | Dato attuale | Dato corretto | Fonte |
| --- | --- | --- | --- |
| 88 Ujigami | concetto | kami (tipo della religione popolare) | EOS, elenco *Kami in Folk Religion*, pagina 2: «Ujigami» id=9707, nello stesso elenco di Tanokami, Yamanokami, Uminokami, Suijin, Toshigami. `https://d-museum.kokugakuin.ac.jp/eos/search/?contents_type=78&pageID=2` |
| 89 Ubusunagami | concetto | kami (tipo della religione popolare) | stesso elenco: «Ubusunagami» id=9708 |
| 57 Gozu Tennō, 86 Kōjin | «divinità di origine buddhista o cinese» (JSON) | «divinità di origine buddhista, cinese o sincretica» (come già nella tabella del dossier) | EOS *Kōjin* (Yonei Teruyoshi), categoria *Combinatory Kami*: tutelare buddhista, poi il kami popolare del focolare viene legato a Sanbō Kōjin. `.../eos/detail/?id=9640` |
| 81 Funadama | fonte: nessuna | fonte parziale: citato nella descrizione della voce *Gyogyōshin* (id=9982) nell'elenco EOS; voce da aprire | elenco `contents_type=78`, pagina 1 |
| 12 Shinatsuhiko | santuario: non trovato | Kazahinomi no miya (Ise), fra i santuari che venerano Shinatobe e Shinatsuhiko | EOS *Kazenokami* (Suzuki Kentarō), id=9936. Frase da rileggere a vista prima dell'uso. |

**Sulle voci 88 e 89.** Il dossier usa di fatto come criterio per i «tipi della religione popolare» la presenza nell'elenco EOS *Kami in Folk Religion*. Ujigami e Ubusunagami sono in quello stesso elenco, e il sito definisce «titolo generico» anche Yama‑no‑kami e Umi‑no‑kami, che il dossier tiene fra i kami. Le due scelte coerenti sono: (a) tutte e due fra i tipi popolari, come nel JSON verificato; (b) tutte le categorie generiche a glossario, ma allora anche Yama‑no‑kami, Umi‑no‑kami e simili. Decide la redazione; la soluzione mista attuale non ha un criterio.

### Santuari (18): 77, 94–109, 136

Tutte confermate come nomi di santuario: lo dicono i dati stessi del sito. Kami principale ricontrollato per: 97 Fushimi (Ukanomitama, Satahiko, Ōmiyanome no Ōkami: id=9027), 105 Suwa (Takeminakata a Honmiya, Yasakatome a Maemiya: id=8881), 108 Ōmiwa (Ōmononushi: id=9169), 103 Munakata (tre sedi: banca dati JTA, EOS id=9397 e id=9150). Kami **non riaperto** per 99 Katori, 102 Ōyamazumi, 106 Kirishima, 109 Atsuta, 136 Asuka‑niimasu.

Nota su 103: EOS scrive «Hetsumiya» e «Nakatsumiya» in *Munakata Shinkō*, ma «Hetsugū» e «Nakatsugū» nelle voci *Ichikishimahime* e *Tagitsuhime*. Scegliere una forma e annotare l'altra.

### Concetti (7 → 5)

74 Yakuyoke, 111 Aramitama, 112 Nigimitama, 113 Tatarigami: tipo confermato, fonti ancora da aprire. 90 Kitsune: confermato come messaggeri, **con una sfumatura**: EOS *Inari Shinkō* dice anche che a Fushimi esiste un santuario, Myōbusha o Byakkosha, dove si venerano spiriti volpe, e che l'associazione ha di fatto «portato all'esistenza» dei kami volpe. Scrivere «di norma messaggeri; in alcuni casi venerati». 88 e 89: vedi correzioni.

### Doppioni (6)

| Voce | Doppione di | Esito |
| --- | --- | --- |
| 30 Ōyamatsumi (Armi votive) | 13 | confermato: stesso nome e stesso santuario nei dati del sito |
| 31 Takemikazuchi & Futsunushi | 27 e 28 | confermato: abbinamento di due voci esistenti |
| 65 Taki‑tsu‑hime | 39 Tagitsu‑hime | confermato: EOS *Tagitsuhime* (Kadoya Atsushi, id=9150) tratta una sola dea per Kojiki e Nihongi; «Takitsu‑» è solo la lettura del Kojiki nell'Index (riga non riletta). La voce non parla di cascate né di Nachi: quel legame resta senza fonte |
| 85 Homusubi | 9 Kagutsuchi | confermato: EOS *Kagutsuchi* (Kadoya Atsushi, id=9382) dà «Ho musuhi» come altro nome nel Nihongi. «Aspetto benevolo del fuoco in casa» resta senza fonte |
| 123 Takami‑Musubi | 6 | confermato: stesso nome con altra grafia |
| 130 Tamayori | 70 | confermato: uso generico dello stesso nome |

Sovrapposizione da segnalare, non un doppione: 93 Ōkunitama compare in EOS anche come altro nome di Ōkuninushi (32). Non riaperto.

### Non attestati (5): un tentativo in più ciascuno

| Voce | Ricerca aggiuntiva | Esito |
| --- | --- | --- |
| 110 Omono‑nushi‑wake | «Ōmononushiwake», 大物主別 | Solo pagine su Ōmononushi. **Rimozione confermata.** |
| 124 Yashima‑no‑Miko | «Yashima no miko», 八嶋御子, 八島御子 | Solo Yashimajinumi (altro nome, EOS id=9724). **Rimozione confermata.** |
| 129 Michishio‑no‑kami | «Michishio no kami», 満潮神, 道潮神 | Solo pagine su Watatsumi e sui gioielli delle maree. **Rimozione confermata.** |
| 131 Uzumasa | Uzumasa 太秦, kami, seta | Solo pagine sul clan Hata e sui suoi santuari: è un toponimo di Kyōto, non un kami. **Rimozione confermata.** |
| 133 Kadori‑no‑kami | «Kadori no kami», «Kadomori no kami», 門守神 | Nessuna occorrenza del nome. Escono solo zuijin, Kunado e Dōsojin. **Rimozione confermata.** Non propongo un nome sostitutivo: non c'è base. |

### Figure storiche divinizzate (3)

40 Tenjin: confermato (EOS *Shamei Bunpu*, id=9034: Kitano Tenmangū costruito per placare lo spirito di Michizane). 56 Tōshō Daigongen e 58 Taira no Masakado: classificazione non controversa, ma **nessuna fonte aperta** né dal dossier né da me. Serve una fonte prima delle schede.

### Divinità di origine buddhista, cinese o sincretica (8)

50–55 confermati su EOS *Shichifukujin* (id=9974): vedi punto 10 del blocco 4. 86 Kōjin: corretto, vedi sopra. 57 Gozu Tennō: non riaperto.

### Kami individuali: campione

Ricontrollati con una fonte riaperta: 1, 2, 3, 4, 8, 9, 12, 14, 15, 16, 17, 18, 26, 32, 33, 34, 37, 39, 47, 49, 78, 92, 125, 132, 135 (25 voci). Tipo confermato per tutte. Novità:

| Voce | Dato attuale | Dato corretto | Fonte |
| --- | --- | --- | --- |
| 125 Isora | «nessuna traccia», solo un titolo non aperto | Attestato come Azumi no Isora (阿曇磯良), kami del mare antenato degli Azumi; compare nello *Hachiman gudōkun* e in testi di fondazione del culto di Hachiman; venerato a Shikaumi Jinja. Fonte D che cita F. Rambelli, *The Sea and the Sacred in Japan* (2018). Resta fuori dal conteggio stretto finché non si apre una fonte A/B. La descrizione del sito («spirito delle scogliere e delle maree») non corrisponde. | `https://en.wikipedia.org/wiki/Azumi-no-isora` (D) |
| 132 Moriya | «nessuna fonte» | Attestato come Moreya / Moriya (洩矢神), divinità locale di Suwa sconfitta da Takeminakata nel *Suwa Daimyōjin Ekotoba* (1356); antenato mitico della famiglia Moriya, sacerdoti del Kamisha; santuario a Okaya. Fonte D con ampia bibliografia. La descrizione del sito («kami ausiliari del complesso di Suwa») è **errata**: è un solo kami, ed è l'avversario. Fuori dal conteggio stretto finché manca una fonte A/B. | `https://en.wikipedia.org/wiki/Moreya` (D) |
| 127 Hashi‑hime | solo indizio | **non riaperto**. La ricerca mostra che esiste un Hashihime Jinja a Uji; nessuna pagina letta. Sovrapposizione kami / yōkai da trattare esplicitamente (regola 5). | — |
| 135 Iwa‑totsu‑no‑o | solo 磐筒男 (N) | Iwatsutsunoo è attestato anche nel Kojiki: 石筒之男神 (K). L'identificazione con la forma del sito resta un'ipotesi del dossier. | Index of Kami |

## Blocco 3 — Kanji

Seconda estrazione dell'Index of Kami su 18 nomi. Dove le due estrazioni coincidono lo considero confermato «come nell'Index»; non è un controllo a vista.

### Voci segnalate come rovinate

| Voce | Dato attuale | Esito e dato corretto | Fonte |
| --- | --- | --- | --- |
| 3 Izanagi | 伊耶那岐神, 伊邪那岐命 (K) / 伊奘諾神 (N) | Forme K confermate, più 伊耶那岐大御神 (K). **Forma N principale non recuperata**: la riga è uscita «伊奘諾命», mentre la riga parallela di Izanami esce 伊奘冉尊. La forma attesa è 伊奘諾尊 (non verificata in questa sessione). Anche l'alternanza 耶 / 邪 fra le righe K va vista a occhio. **Non pubblicare la forma N senza controllo a vista.** | Index of Kami |
| 29 Sumiyoshi | «un kanji K reso 箇 invece di 筒» | Anche la seconda estrazione dà 底**箇**之男命 (K), con 中**筒**之男命 e 上**筒**之男命 regolari: è probabile che l'errore sia nel PDF. Usare 底筒之男命, coerente con le altre due righe e con la riga 底筒男 (K, N). Forme N confermate: 底筒男命, 中筒男命, 表筒男命. | Index of Kami |
| 38 Tagorihime | K illeggibile / 田霧姫命 (N) | K ancora illeggibile al secondo carattere (たきりびめのみこと). N 田霧姫命 confermato. Nessuna riga «Tagorihime» nell'estrazione: la grafia attesa dell'intestazione è 田心姫 (N), **non verificata in questa sessione**; va presa dal sito di Munakata Taisha. | Index of Kami |
| 47 Ugayafukiaezu | 建鵜葺草葺不合命 (K, «forma parziale») | Non è parziale: è una riga a sé (たけうかやふきあへずのみこと). La forma K completa è 天津日高日子波限建鵜葺草葺不合命 (あまつひこひこなぎさたけうかやふきあへずのみこと). N confermato. L'Index legge «ukaya» nel Kojiki e «ugaya» nel Nihon Shoki. | Index of Kami |
| 78 Ame‑no‑Tajikarao | 天手力男神 (K), lettura dubbia | K confermato con la stessa lettura あめのたじからをのかみ in due estrazioni. La forma N 天手力雄神 non è tornata: non riaperta. | Index of Kami |

### I 12 kami in evidenza

| Voce | Esito |
| --- | --- |
| 1 Amaterasu | confermato: 天照大御神 (K), 天照大神 (K, N), 天照大日孁尊 (N) |
| 2 Tsukuyomi | confermato; da aggiungere 月弓尊 (N, つくゆみのみこと) |
| 3 Izanagi | vedi sopra: forma N da ricontrollare |
| 4 Izanami | confermato: 伊耶那美神, 伊耶那美命 (K) / 伊奘冉尊 (N) |
| 8 Susanoo | confermato; altre righe: 速須佐之男命 (K), 速素戔嗚尊, 武素戔嗚尊, 神素戔嗚尊 (N) |
| 10 Raijin | 雷神: nell'Index è la riga いかづちのかみ (N), cioè il kami del tuono del mito, non la figura popolare. La voce EOS «Raijin» (id=9976) è confermata nell'elenco. Il kanji per la lettura «Raijin» resta senza fonte propria. |
| 14 Konohanasakuya‑hime | confermato: 木花之佐久夜毗売 (K) / 木花開耶姫 (N); anche 木花之開耶姫 (N) |
| 15 Inari | **nessun kanji da fonte.** 稲荷 non verificato in questa sessione: prenderlo dal sito di Fushimi Inari Taisha |
| 26 Hachiman | **nessun kanji da fonte.** 八幡 non verificato in questa sessione: prenderlo dal sito di Usa Jingū |
| 32 Ōkuninushi | confermato: 大国主神 (K, N) |
| 40 Tenjin | **nessun kanji da fonte.** 天神 / 菅原道真 non verificati in questa sessione |
| 49 Ebisu | EOS *Ebisu* dà 戎 fra le grafie; una seconda grafia è uscita illeggibile. Le altre grafie correnti non sono verificate |

### Altri kanji riletti

| Voce | Esito |
| --- | --- |
| 16 Toyouke | confermato come nell'Index: 登由気神 (K, とゆけのかみ), 豊宇気毗売神 (K); in più 豊宇気比売神 (K) |
| 92 Ame‑no‑Hohi | confermato come nell'Index: 天之菩卑命 e 天菩比命 (K), 天穂日命 (N). Molte edizioni del Kojiki scrivono la prima forma con un carattere in più (能): da vedere a occhio |
| 105 Takeminakata | confermato: 建御名方神 (K), たけみなかたのかみ; solo Kojiki |
| 135 Iwatsutsunoo | 石筒之男神 (K), 磐筒男, 磐筒男神, 磐筒男命 (N) |

**Coerenza grafica.** Il dossier scrive quasi sempre 毗 (forma dell'Index) ma 毘 alle voci 73 e 80. Scegliere una forma sola per il sito; 毘 è la forma corrente, 毗 la variante dell'edizione usata dall'Index.

Tutti gli altri kanji: **non riaperti**. Resta valido l'avviso del dossier: controllo a vista prima della pubblicazione.

## Blocco 4 — Punti delicati

| # | Punto | Esito | Fonte di controllo | Correzione o formulazione proposta |
| --- | --- | --- | --- | --- |
| 1 | Takeminakata senza scheda | corretta | EOS *Suwa Shinkō* (Nogami Takahiro), id=8881; Index of Kami | Confermato: fra i 136 nomi compare solo nella voce‑santuario 105. Serve una scheda nuova. Tipo: mito (solo Kojiki) + tradizione del santuario. |
| 2 | Voce 18 da dividere | corretta | EOS *Ōgetsuhime* id=9353 e *Ukemochi* id=9741, entrambe di Nakayama Kaoru | Due voci distinte. Ōgetsuhime: uccisa da Susanoo, solo Kojiki. Ukemochi: uccisa da Tsukuyomi, Nihon Shoki. «Talvolta identificate»: è un'interpretazione, non un dato. Dividere, +1 al conteggio. Autore da aggiungere al dossier. |
| 3 | Tatsuta | corretta, da completare | EOS *Kazenokami* id=9936 | Confermato: kami principali di Tatsuta Jinja sono Amenomihashira e Kuninomihashira; Tatsutahime e Tatsutahiko non compaiono. Unica traccia: Tatsuta‑hime (竜田姫) come dea dell'autunno legata al monte Tatsuta, fonte D (`https://www.japanesewiki.com/Shinto/Tatsuta-hime.html`). La frase del sito «divinità poetiche del vento autunnale» mescola i kami del vento del santuario e la dea letteraria dell'autunno. Resta fuori dal conteggio. In una citazione EOS il primo nome è uscito «Amenohashira»: grafia da vedere a occhio. |
| 4 | Ōmononushi «aspetto di Ōkuninushi» | da qualificare | EOS *Ōmononushi* (Kadoya Atsushi), id=9169 | Confermate entrambe le tesi: per il Nihon Shoki è nome alternativo di Ōkuninushi e sakimitama / kushimitama di Ōnamuchi; per l'autore «con ogni probabilità» era in origine un kami distinto. Formulazione: «Nel Nihon Shoki è presentato come altro nome di Ōkuninushi; secondo gli studiosi in origine era probabilmente un kami distinto». Non scegliere una delle due. |
| 5 | Hachiman e l'imperatore Ōjin | da qualificare | EOS id=8878 (non lo nomina: confermato); banca dati JTA / MLIT, *Usa Jingu Shrine*, `https://www.mlit.go.jp/tagengo-db/en/R3-00230.html` (A) | La fonte pubblica dice: Hachiman è lo spirito divinizzato dell'imperatore Ōjin, «leggendario 15º imperatore», venerato con la madre, l'imperatrice Jingū, e con Hime Ōkami; secondo i registri del santuario apparve nel 571 e il primo edificio è del 725. Etichetta: **tradizione del santuario**, non fatto storico. Formulazione: «identificato dalla tradizione con l'imperatore Ōjin». Resta fra i kami, non fra le figure storiche divinizzate. |
| 6 | Ebisu e Hiruko / Kotoshironushi | corretta, ora con fonte | EOS *Hiruko* (Nishioka Kazuhiko), id=9405; EOS *Shichifukujin* id=9974; EOS *Ebisu* id=9942 | Entrambe le identificazioni hanno fonte B: Hiruko «in epoca successiva» identificato con Ebisu; Ebisu identificato anche con Kotoshironushi. La voce *Ebisu* non nomina nessuno dei due e dice che origine e nome sono incerti (legame con *emishi / ebisu*, «straniero»). Presentare come due identificazioni successive, senza sceglierne una. Il kami venerato a Nishinomiya non è stato verificato. |
| 7 | Benzaiten e Ichikishimahime | corretta, ora con fonte | EOS *Ichikishimahime* (Kadoya Atsushi), id=9397 | Ichikishimahime è stata venerata anche come Benzaiten; a Itsukushima è stata oggetto di correnti sincretiche in età medievale. Etichetta: storia (shinbutsu‑shūgō). Altro nome: Sayoribime (Kojiki). |
| 8 | Konohanasakuyahime e il Fuji | da qualificare | EOS id=8877 (non la nomina: confermato); nippon.com, guida a Fujisan Hongū Sengen Taisha, `https://www.nippon.com/ja/guide-to-japan/gu009003/` (C) | Il kami del santuario è Asama no Ōkami, anticamente Fuji Ōkami; Konohanasakuyahime è venerata insieme «in un secondo tempo». Formulazione: «identificata in seguito con il kami del Fuji», non «dea del Fuji» senza altro. Fonte C: per la scheda serve il sito del santuario. Nessuna data. |
| 9a | Inari «oltre 30.000 santuari» | corretta | EOS *Inari Shinkō* (Nogami Takahiro), id=9027 | Confermato: più di 30.000, e il numero cresce molto contando i piccoli santuari privati. Scrivere «oltre 30.000 (Encyclopedia of Shinto)», non «~30.000». |
| 9b | Inari «un santuario su tre» | non verificabile | EOS id=9027 e id=9034: nessuna proporzione, nessun totale nazionale | **Togliere.** Un indizio contrario, di livello D: una ricerca Kokugakuin del 2007 (Okada Shōji) conta 2.970 santuari di Inari fra quelli registrati presso l'Associazione dei santuari (riferita da `https://en.wikipedia.org/wiki/Inari_shrine`, fonte primaria non aperta). Le due cifre contano cose diverse; una proporzione non si può ricavare. |
| 10 | I Sette Dèi della Fortuna | corretta, con due ritocchi | EOS *Shichifukujin* (Iwai Hiroshi), id=9974 | Vedi tabella sotto. |

### I Sette Dèi della Fortuna (EOS id=9974)

| Divinità | Origine secondo la fonte | Esito |
| --- | --- | --- |
| Ebisu | tutelare di pesca, commercio e agricoltura; identificato con Kotoshironushi | confermato. La frase «il solo di origine giapponese» non è tornata nella rilettura: ricontrollarla prima di usarla alla lettera |
| Daikokuten | in origine un tutelare indiano della cucina, Mahākāla; identificato anche con Ōkuninushi | confermato |
| Bishamonten | in India Vaiśravaṇa, capo dei quattro re celesti | confermato |
| Benzaiten | in origine la dea indiana delle acque, Sarasvatī | confermato |
| Fukurokuju | taoismo cinese, personificazione della stella polare del sud | confermato |
| Jurōjin | taoismo cinese, personificazione della stella polare del sud | confermato. **Ritocco:** il JSON attribuisce la stella polare del sud al solo Fukurokuju; la fonte la dice di entrambi |
| Hotei | dal monaco Chan / Zen Qici (giapp. Kaishi) | confermato. EOS scrive davvero «Hōtei» (due letture concordi): è la grafia della fonte, non un errore dello strumento. «Dinastia Liang posteriore» non riletto |

Formazione del gruppo: periodo Muromachi, confermato. **Ritocco al fatto 10 e alla nota della voce 53:** la fonte dice che Fukurokuju e Jurōjin erano spesso considerati uno solo nella *prima età moderna* (early modern, cioè periodo Edo), non «in età moderna». Sostituti: Kichijōten (in origine Lakṣmī, consorte di Bishamonten) o gli shōjō.

## Blocco 5 — Conteggio finale

| Tipo | Dossier | Dopo la verifica | Variazione |
| --- | --- | --- | --- |
| kami (individuale) | 72 | 72 | — |
| kami (tipo della religione popolare) | 12 | 14 | +88, +89 |
| gruppo di kami | 5 | 5 | — |
| santuario | 18 | 18 | — |
| concetto | 7 | 5 | −88, −89 |
| figura storica divinizzata | 3 | 3 | — |
| divinità di origine buddhista, cinese o sincretica | 8 | 8 | solo l'etichetta |
| doppione | 6 | 6 | — |
| non attestato | 5 | 5 | — |
| **Totale** | **136** | **136** | |

Le tre letture:

1. **Stretta: 69** (72 meno Isora, Hashi‑hime, Moriya). Confermata. Una delle 69 è condizionale: la voce 135 conta solo se «Iwa‑totsu‑no‑o» è davvero Iwatsutsunoo; se l'ipotesi cade, 68.
2. **Con i tipi popolari: 83** (69 + 14). Era 81.
3. **Larga: 94** (83 + 3 + 8). Era 92.

Se la redazione preferisce tenere Ujigami e Ubusunagami a glossario, i numeri tornano 69 / 81 / 92, ma va dichiarato il criterio (vedi blocco 2).

Aggiunte confermate: +1 dividendo la voce 18 (Ukemochi), +1 con la scheda di Takeminakata: **71 / 85 / 96**. Isora e Moriya entrerebbero (+2) solo con una fonte A/B. Hashi‑hime e la coppia di Tatsuta restano sospese.

## Nomi: decisione del proprietario applicata

Decisione riferita dal coordinatore: si tengono i trattini, «-hime» ovunque tranne Suseri‑bime, forma dell'Encyclopedia of Shinto in un campo a parte. Le regole 1 e 2 proposte dal dossier (forma unita senza trattini) sono quindi **superate**. Nel JSON verificato:

- `nome_proposto`: forma del sito con trattino normale (U+002D al posto di U+2011, che rompeva la ricerca), «-hime» unificato, macron corretti.
- `nome_nelle_fonti`: intestazione EOS o, dove indicato, forma dell'Index o del santuario.

Correzioni di nome che **non** sono di stile e restano valide con qualsiasi convenzione: Ōgetsu‑hime (macron), Munakata Sanjoshin, Kamo‑Taketsunumi, Mitsu‑ha‑no‑me, Kumano Fusumi‑no‑Ōkami al posto di «Musubi‑no‑Kami», Ketsumimiko (da confermare col santuario), Kanayago e Awashima senza «-hime» (nessuna fonte lo attesta). Le prime quattro vengono dal dossier e non sono state rilette.

Scelte mie da confermare:

1. Voci 19, 38, 39: il sito scrive Kayanohime, Tagorihime, Tagitsuhime senza trattino. Ho proposto Kayano‑hime, Tagori‑hime, Tagitsu‑hime per uniformità. Se la decisione riguardava solo hime contro bime, tornano alla forma unita.
2. Voci 6, 7: tenuta la forma del sito, Takamimusubi e Kamimusubi; la fonte ha ‑musuhi.
3. Voce 35: tenuta Sukunabikona; EOS ha Sukunahikona.
4. Voci 12, 43, 73: ‑hiko / ‑biko lasciati come sul sito.
5. Voce 44: «Ninigi‑no‑Mikoto» è l'unica scheda col titolo nel nome.

**Un effetto della regola da gestire.** EOS distingue due figure con la sola desinenza: Tamayorihime (di Kamo, voce 70) e Tamayoribime (figlia di Watatsumi, madre di Jinmu). Con «-hime» unificato le due diventano omonime: sul sito vanno distinte in altro modo, per esempio «di Kamo» e «figlia di Watatsumi».

## Fatti del dossier ricontrollati

| # dossier | Esito | Nota |
| --- | --- | --- |
| 4 Ōmononushi | corretta | citazioni concordi |
| 5 Inari, oltre 30.000 | corretta | |
| 6 Fushimi, tre kami | corretta | |
| 7 volpi | corretta, da completare | aggiungere Myōbusha / Byakkosha, dove si venerano spiriti volpe |
| 8 Edo, Inari più numerosi | corretta | nessun totale nazionale: confermato. La fonte attribuisce a Okada Yoneo (1976) l'osservazione sui quattro tipi più diffusi |
| 9 Sette Dèi, origini | corretta | «solo Ebisu giapponese»: frase da rileggere |
| 10 Fukurokuju e Jurōjin | errata nel periodo | «prima età moderna», non «età moderna» |
| 21 Munakata, tre sedi | corretta | EOS usa anche le forme in ‑gū |
| 23 Suwa | corretta | |
| 27 Homusuhi | corretta | |
| 32 Tatsuta | corretta | |
| 33 Hachiman | corretta | EOS non nomina Ōjin; ora c'è una fonte esterna |
| 35 Ebisu, Tōka Ebisu | corretta | 10 gennaio a Nishinomiya: confermato; Imamiya non riletto |
| altri | non riaperti | |

## Termini e traslitterazioni

- Mahākāla: la grafia del dossier è quella giusta; EOS ha un refuso nei segni diacritici.
- Nei dati del sito (non nel dossier) restano: «Fujin» senza macron nella descrizione di Raijin; «Kyoto», «Osaka», «Kyushu», «Shingu» senza macron; «Jimmu» alla voce 47 contro «Jinmu» del dossier; «Ogetsu‑hime» senza macron.
- Aggiunte al glossario proposte dal dossier (ubusunagami, aramitama, nigimitama, saijin, shinshi, honji, haraedo no kami): d'accordo sull'elenco. I kanji non sono stati trovati in nessuna fonte aperta, né dal dossier né da me: **non inserire finché non c'è una fonte per ciascuno**. Aggiungerei: Sanbō Kōjin, Myōbusha, Hime Ōkami, Asama no Ōkami, tutti da documentare.

## Conformità alle regole del progetto

- **Regola 1 (niente invenzioni).** Rispettata dal dossier. Le voci 110, 124, 129, 131, 133 del sito sono nomi senza riscontro: vanno tolte.
- **Regola 2 (etichette).** Da applicare nelle schede: Hachiman–Ōjin e Konohanasakuyahime–Fuji sono tradizione del santuario; Ōgetsuhime e Ukemochi sono mito di due testi diversi; Benzaiten–Ichikishimahime è storia del sincretismo; Tatsuta‑hime è figura letteraria con fonte debole.
- **Regola 4 (santuario / tempio).** Nessun «tempio» improprio nel dossier. Sul sito restano nomi in inglese: «Ise Grand Shrine», «Takachiho Shrine», «Atsuta Shrine», «Nishinomiya Shrine», «Enoshima Shrine», «Ryūgū Shrine».
- **Regola 5 (kami / yōkai).** Hashi‑hime: sovrapposizione da dichiarare. Kitsune: messaggeri, con l'eccezione documentata da EOS.
- **Regola 6 (Hepburn con macron).** Rispettata; i trattini sono una scelta di stile del proprietario, compatibile.
- Refusi già segnalati dal dossier e confermati nei dati: «Contropare» (24, 122), «Scarecrow» (73).

## Cosa serve per arrivare ad «approvato»

1. Applicare al dossier le correzioni dei blocchi 2, 3 e 4 e la decisione sui nomi; confermare le 5 scelte aperte.
2. Controllo a vista sul PDF dell'Index per le voci 3, 29, 38, 92 e per i kanji non riaperti.
3. Kanji da sito ufficiale per Inari, Hachiman, Tenjin, Ebisu, Tagori‑hime.
4. Una fonte A/B per Tōshō Daigongen, Taira no Masakado, Isora, Moriya, Hashi‑hime, Tatsuta‑hime; i siti di Fujisan Hongū Sengen Taisha e di Nishinomiya Jinja per i kami venerati.
5. `git show origin/main:redazione/dati/kami.json` per chiudere il blocco 1.
