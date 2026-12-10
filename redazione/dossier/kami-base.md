---
slug: kami-base
titolo: Compendio dei kami — classificazione delle 136 voci, nomi, santuari
aggiornato: 2026-12-10
stato_verifica: da verificare
---

# Compendio dei kami: dossier di base

Dati per riga, con note complete: `/home/claude/kami-redesign/kami-classificazione.json`.

## Limiti di questa sessione (da leggere prima)

- **Elenco di partenza.** Non avevo un terminale: `git fetch` e `git show origin/main:redazione/dati/kami.json` non sono stati eseguiti. Ho letto la copia di lavoro `/home/claude/shinto-italia/redazione/dati/kami.json` (HEAD su `main`, 136 voci). Differisce dall'audit almeno alla voce 80: qui «Suseri‑hime», nell'audit «Suseri‑bime». L'ordine e i numeri delle voci vanno riconfrontati con `origin/main`.
- **Kanji.** Vengono quasi tutti da un solo documento, l'*Index of Kami* dell'Encyclopedia of Shinto [IDX], letto con uno strumento automatico di estrazione. Alcune righe sono uscite rovinate (voci 29, 38, 47, 78). Prima di pubblicare un kanji va riaperto il PDF e controllato a vista.
- **Voci EOS «solo elenco».** Per molte voci ho verificato che la voce esiste nell'elenco di categoria di EOS (e quindi la forma del nome), ma non ho aperto la pagina. Nella tabella sono marcate «(el.)».
- **Repository non toccato.** Su indicazione di chi ha assegnato il lavoro non ho modificato nulla in `shinto-italia`: `redazione/fonti.json` e `redazione/stato.json` restano da aggiornare (le 45 fonti sono pronte nel JSON, chiave `fonti_nuove`).

## Sintesi

Delle 136 voci, **72 sono kami individuali con un nome proprio**; di queste 69 hanno una fonte di livello A o B, 3 solo indizi deboli (Isora, Hashihime, Moriya). Altre 12 sono tipi di kami della religione popolare (Dōsojin, Ta no kami, Suijin…), 5 sono gruppi, 18 sono santuari, 7 concetti, 3 figure storiche divinizzate, 8 divinità di origine buddhista o cinese o sincretiche, 6 doppioni. **5 nomi non hanno traccia in nessuna fonte consultata.** Togliendo la voce‑santuario di Suwa sparisce Takeminakata, che non ha una scheda propria. La cifra «circa 30.000 santuari di Inari» ha una fonte (EOS: «oltre 30.000»); «un santuario su tre» no.

## Conteggi

| Tipo | Voci | Numeri |
| --- | --- | --- |
| kami (individuale) | 72 | 1–9, 12–28, 32–35, 37–39, 41–49, 61, 62, 64, 67–70, 72, 73, 75, 76, 78–80, 92, 93, 115–122, 125–127, 132, 134, 135 |
| kami (tipo della religione popolare) | 12 | 10, 11, 59, 60, 63, 71, 81–84, 87, 91 |
| gruppo di kami | 5 | 29, 36, 66, 114, 128 |
| santuario | 18 | 77, 94–109, 136 |
| concetto | 7 | 74, 88, 89, 90, 111, 112, 113 |
| figura storica divinizzata | 3 | 40, 56, 58 |
| divinità di origine buddhista o cinese (o sincretica) | 8 | 50–55, 57, 86 |
| doppione | 6 | 30, 31, 65, 85, 123, 130 |
| non attestato | 5 | 110, 124, 129, 131, 133 |
| **Totale** | **136** | |

**Quanti kami distinti restano.** Tre modi di contare, da scegliere in redazione:

1. Stretto: **69** kami individuali con fonte A/B (72 meno Isora, Hashihime, Moriya).
2. Con i tipi della religione popolare: 69 + 12 = **81**.
3. Largo, «divinità venerate» (anche figure divinizzate e divinità di origine buddhista o cinese, dichiarate come tali): 81 + 3 + 8 = **92**.

Correzioni possibili al conteggio: +1 se la voce 18 si divide in Ōgetsuhime e Ukemochi (due voci distinte in EOS); +1 se si aggiunge Takeminakata; i 5 gruppi contengono kami senza scheda propria (i tre di Sumiyoshi, Yachimatahiko e Yachimatahime, Himegami di Kasuga).

## Fatti

| # | Affermazione | Tipo | Fonte | Att. |
| --- | --- | --- | --- | --- |
| 1 | L'intestazione della voce EOS è Ōnamuchi; la voce lo dice di solito considerato un altro nome di Ōkuninushi, forse in origine un kami della regione di Izumo. | interpretazione accademica | [E9168] | B |
| 2 | Fra gli altri nomi di Ōkuninushi EOS dà Ōnamuji no kami per il Kojiki e Kunitsukuri Ōnamuchi no mikoto per il Nihon Shoki. | storia (testi) | [E9965] | B |
| 3 | Nell'Index il Kojiki scrive 大穴牟遅神 (lettura in -muji), il Nihon Shoki 大己貴神 (lettura in -muchi). | storia (testi) | [IDX] | B |
| 4 | Ōmononushi: nel Nihon Shoki è nome alternativo di Ōkuninushi e spirito di Ōnamuchi; per l'autore della voce in origine era con ogni probabilità un kami distinto. Venerato a Ōmiwa, monte Miwa. | interpretazione accademica | [E9169] | B |
| 5 | I santuari dedicati a Inari sono più di 30.000, senza contare i piccoli santuari privati. | storia (dato moderno) | [E9027] | B |
| 6 | A Fushimi i tre santuari (inferiore, medio, superiore) venerano Ukanomitama no Ōkami, Satahiko no Ōkami, Ōmiyanome no Ōkami. | storia | [E9027] | B |
| 7 | Le volpi sono presentate soprattutto come messaggeri e spiriti; i «kami volpe» nascono da un gioco di parole sul nome Miketsukami. | interpretazione accademica | [E9027] | B |
| 8 | «Si dice» che a Edo i santuari di Inari superassero ogni altro tipo; nessuna graduatoria nazionale con numeri nella voce. | storia | [E9034] | B |
| 9 | Dei Sette Dèi della Fortuna solo Ebisu è di origine giapponese; Daikoku, Bishamonten e Benzaiten sono di origine indiana, Fukurokuju, Jurōjin e Hotei cinese. Il gruppo nasce probabilmente in epoca Muromachi. | interpretazione accademica | [E9974] | B |
| 10 | In età moderna Fukurokuju e Jurōjin erano spesso considerati uno solo; il settimo posto andava a Kichijōten o a Shōjō. | storia | [E9974] | B |
| 11 | Tenjin è lo spirito divinizzato di Sugawara no Michizane (845–903); titolo Tenman Daijizai Tenjin; oltre 10.000 santuari. | storia | [E8880] | B |
| 12 | Gozu Tennō: divinità protettrice di origine indiana fusa con l'Onmyōdō cinese e, in Giappone, con Susanoo; con la separazione Meiji il complesso di Gion diventa Yasaka Jinja. | storia | [E8885] | B |
| 13 | I quattro kami della purificazione dell'Ōharae no norito sono Seoritsuhime, Hayaakitsuhime, Ibukidonushi, Hayasasurahime. | storia (testo rituale) | [E9449] | B |
| 14 | «Kami dei confini» è una categoria (Funado, Kunado, Sae no kami); Yachimatahiko e Yachimatahime compaiono con Kunado nei norito dell'Engishiki; il culto si fonde poi con quello di Jizō. | interpretazione accademica | [E9975] | B |
| 15 | Kamo Taketsunumi è il kami principale di Kamo no Mioya Jinja; sua figlia Tamayorihime è madre di Kamo Wakeikazuchi (Yamashiro no kuni fudoki, frammento). | mito | [E9380] [E9143] | B |
| 16 | «Tamayorihime» è anche nome comune per la sposa di un kami; la madre di Jinmu (Tamayoribime, figlia di Watatsumi) è un'altra figura. | interpretazione accademica | [E9143] [E9144] | B |
| 17 | Yatakarasu: grande corvo mandato dal cielo a guidare Jinmu; lo Shinsen shōjiroku lo identifica con Kamo Taketsunumi; «Yatagarasu» è la forma del Kogo shūi. EOS non parla di tre zampe. | mito | [E9722] | B |
| 18 | Kumano Nachi Taisha: kami principale Kumano Fusumi no Ōkami (熊野夫須美大神), kami del «musubi»; il corvo a tre zampe guidò Jinmu. | tradizione del santuario riferita da ente pubblico | [W2] | A |
| 19 | Kumano Hongū Taisha: kami principale 家津美御子神, lettura data けつみみこのかみ. | tradizione del santuario riferita da ente pubblico | [W1] | A |
| 20 | Kumano Hayatama Taisha: kami principali Kumano Hayatama no Ōkami e Kumano Fusumi no Ōkami. | tradizione del santuario riferita da ente pubblico | [W3] | A |
| 21 | Munakata: Ichikishimahime a Hetsumiya, Tagitsuhime a Nakatsumiya, Tagorihime a Okitsumiya; nome collettivo Munakata Sanjoshin; circa 6.000 santuari. | storia | [E8876] | B |
| 22 | Sumiyoshi: tre kami (Sokotsutsunoo, Nakatsutsunoo, Uwatsutsunoo), collettivo Sumiyoshi no Ōkami; l'imperatrice Jingū è venerata accanto a loro. | storia | [E8882] | B |
| 23 | Suwa Taisha: Takeminakata no kami e Yasakatome no kami; Kamisha (Honmiya, Maemiya) e Shimosha (Harumiya, Akimiya). | storia | [E8881] | B |
| 24 | Hakusan: Shirayamahime no Ōkami è oggi identificata con Kukurihime, venerata con Izanagi e Izanami a Shirayamahime Jinja. | interpretazione | [E8879] | B |
| 25 | Kasuga: vi si venerano gli spiriti divisi dei kami di Kashima, Katori e Hiraoka, kami di clan dei Fujiwara; i cervi sono «servitori divini». | storia | [E8886] | B |
| 26 | Kanayago no kami è la dea centrale del culto dei fabbri; santuario maggiore Kanayago Jinja a Hirose (Shimane). Amenomahitotsu no kami è venerato come kami dei fabbri. | credenza popolare / storia | [E9938] | B |
| 27 | Homusuhi è un altro nome di Kagutsuchi nel Nihon Shoki. | storia (testi) | [E9382] | B |
| 28 | Ama no torifune no kami è un altro nome di Torinoiwakusufune. | storia (testi) | [E9140] | B |
| 29 | Hoori e Yamasachihiko sono altri nomi di Hohodemi (intestazione EOS). | storia (testi) | [E9403] | B |
| 30 | Toyoukehime è il principale oggetto di culto del Gekū di Ise, kami del cibo che serve Amaterasu; accostata a Ukemochi, Ōgetsuhime, Ukanomitama. | storia / interpretazione | [E9137] | B |
| 31 | Awashima: centro del culto Kada Jinja (Wakayama), detto Awashima Myōjin; leggenda della sposa di Sumiyoshi; offerte di bambole. | credenza popolare | [E9031] | B |
| 32 | I kami principali di Tatsuta Jinja sono Amenomihashira no kami e Kuninomihashira no kami; «kami del vento» è una categoria che comprende Shinatsuhiko, Shinatobe e Fūjin. | storia | [E9936] | B |
| 33 | Hachiman: culto nato nel Kyūshū (Usa), titolo di Daibosatsu dal 781. La voce non lo identifica con l'imperatore Ōjin. | storia | [E8878] | B |
| 34 | L'en‑musubi legato a Izumo sembra uno sviluppo della prima età moderna. | interpretazione accademica | [E9030] | B |
| 35 | Ebisu è raffigurato con canna da pesca o orata; Tōka Ebisu il 10 gennaio a Nishinomiya e a Imamiya Ebisu. | credenza popolare | [E9942] | B |

## Blocco 1 e 2 — Tabella per voce

Legenda. **Tipo**: K kami; KP kami, tipo della religione popolare; G gruppo; S santuario; C concetto; H figura storica divinizzata; B divinità di origine buddhista, cinese o sincretica; D doppione; NA non attestato. **Kanji**: (K) Kojiki, (N) Nihon Shoki, da [IDX] salvo altra indicazione. **Lettura**: kana storico come in [IDX] (おほ = ō, を = o). **Fonte**: `E9440` = `https://d-museum.kokugakuin.ac.jp/eos/detail/?id=9440`; «(el.)» = voce vista solo nell'elenco di categoria; IDX, W1–W3 nelle Fonti. «n.t.» = non trovato. **Santuario**: «=» già presente sul sito; scritto per esteso solo se la fonte lo indica.

| n. | Nome attuale | Tipo | Nome proposto | Kanji | Lettura | Santuario | Fonte | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Amaterasu | K | Amaterasu | 天照大御神 (K) / 天照大神 (K, N) | あまてらすおほみかみ | = | E9440 (el.), E9029 | alt.: Amaterasu Ōmikami |
| 2 | Tsukuyomi | K | Tsukuyomi | 月読命 (K) / 月読尊, 月夜見尊 (N) | つくよみのみこと | = | E9136 (el.) | |
| 3 | Izanagi | K | Izanagi | 伊耶那岐神, 伊邪那岐命 (K) / 伊奘諾神 (N) | いざなきのかみ | = | E9385 (el.) | IDX legge Izanaki |
| 4 | Izanami | K | Izanami | 伊耶那美神 (K) / 伊奘冉尊 (N) | いざなみのかみ | n.t. | E9384 (el.) | |
| 5 | Ame‑no‑Minakanushi | K | Amenominakanushi | 天之御中主神 (K) / 天御中主尊 (N) | あめのみなかぬしのかみ | n.t. | E9429 (el.) | |
| 6 | Takamimusubi | K | Takamimusuhi | 高御産巣日神 (K) / 高皇産霊尊 (N) | たかみむすひのかみ | n.t. | E9147 (el.) | fonte: -musuhi; assorbe 123 |
| 7 | Kamimusubi | K | Kamimusuhi | 神産巣日神 (K) / 神皇産霊尊 (N) | かむむすひのかみ | n.t. | E9381 (el.) | fonte: -musuhi |
| 8 | Susanoo | K | Susanoo | 須佐之男命, 建速須佐之男命 (K) / 素戔嗚尊 (N) | すさのをのみこと | = | E9152 (el.) | |
| 9 | Kagutsuchi | K | Kagutsuchi | 迦具土神, 火之迦具土神 (K) / 軻遇突智 (N) | かぐつちのかみ | n.t. | E9382 | alt.: Homusuhi 火産霊 (N); assorbe 85 |
| 10 | Raijin | KP | Raijin | 雷神 (in IDX letto いかづちのかみ) | n.t. | n.t. | E9976 (el.) | lettura «Raijin» non verificata |
| 11 | Fūjin | KP | Fūjin | n.t. | n.t. | n.t. | E9936 | EOS: dentro la categoria «kami del vento» |
| 12 | Shinatsuhiko | K | Shinatsuhiko | 志那都比古神 (K) / 級長津彦命 (N) | しなつひこのかみ | n.t. | E9156 (el.) | alt.: Shinatobe 級長戸辺命 (N) |
| 13 | Ōyamatsumi (Montagne e Mare) | K | Ōyamatsumi | 大山津見神 (K) / 大山祇神 (N) | おほやまつみのかみ | = | E9706 (el.) | assorbe 30 e 102 |
| 14 | Konohanasakuya‑hime | K | Konohanasakuyahime | 木花之佐久夜毗売 (K) / 木花開耶姫 (N) | このはなのさくやびめ (K) / このはなさくやひめ (N) | = | E9642 (el.) | legame col Fuji non in E8877 |
| 15 | Inari | K | Inari | n.t. | n.t. | = | E9027 | oltre 30.000 santuari |
| 16 | Toyouke Ōmikami | K | Toyouke Ōmikami | 豊宇気毗売神, 登由気神 (K) | とようけびめのかみ | = | E9137 | intestazione EOS: Toyoukehime |
| 17 | Ukanomitama | K | Ukanomitama | 宇迦之御魂神 (K) / 倉稲魂命 (N) | うかのみたまのかみ | Fushimi Inari Taisha (santuario inferiore) | E9742 (el.), E9027 | |
| 18 | Ogetsu‑hime / Uke‑Mochi | K | Ōgetsuhime (Ukemochi a parte) | 大宜都比売神, 大気都比売神 (K); Ukemochi n.t. | おほげつひめのかみ | n.t. | E9353 (el.), E9741 (el.) | due voci distinte in EOS |
| 19 | Kayanohime | K | Kayanohime | 鹿屋野比売神 (K) / 草野姫 (N) | かやのひめのかみ | n.t. | E9376 (el.) | |
| 20 | Kukunochi | K | Kukunochi | 久々能智神 (K) / 句句廼馳 (N) | くくのちのかみ | n.t. | E9371 (el.) | |
| 21 | Kanayago‑hime | K | Kanayago no kami | n.t. | n.t. | Kanayago Jinja, Hirose (Shimane) | E9938 | «-hime» non nella fonte |
| 22 | Ame‑no‑Mahitotsu | K | Amenomahitotsu no kami | n.t. | n.t. | Amenomehitotsu Jinja, Nishiwaki (Hyōgo), grafia da ricontrollare | E9938 | non in IDX |
| 23 | Haniyasu‑hime | K | Haniyasuhime | 波迩夜須毗売神 (K) | はにやすびめのかみ | n.t. | E9411 (el.) | IDX legge -bime |
| 24 | Haniyasu‑hiko | K | Haniyasuhiko | 波迩夜須毗古神 (K) | はにやすびこのかみ | n.t. | E9411 (el.) | IDX legge -biko |
| 25 | Ishikori‑dome | K | Ishikoridome | 伊斯許理度売命 (K) / 石凝姥命 (N) | いしこりどめのみこと | n.t. | E9392 (el.) | |
| 26 | Hachiman | K | Hachiman | n.t. | n.t. | = | E8878 | Ōjin non nella pagina letta |
| 27 | Takemikazuchi | K | Takemikazuchi | 建御雷之男神 (K) / 武甕槌神 (N) | たけみかづちのをのかみ (K) | = | E9145 (el.), E8887 | assorbe 31 |
| 28 | Futsunushi | K | Futsunushi | 経津主神 (N) | ふつぬしのかみ | = (non verificato) | E9413 (el.) | |
| 29 | Sumiyoshi Sanjin | G | Sumiyoshi no Ōkami (Sumiyoshi Sanjin) | 底筒之男命, 中筒之男命, 上筒之男命 (K) | そこつつのを… | = | E8882, E9737 (el.) | 3 kami; un kanji da ricontrollare |
| 30 | Ōyamatsumi (Armi votive) | D | → 13 | | | | | stesso kami, stesso santuario |
| 31 | Takemikazuchi & Futsunushi | D | → 27, 28 | | | | | abbinamento di due voci |
| 32 | Ōkuninushi | K | Ōkuninushi | 大国主神 (K, N) | おほくにぬしのかみ | = | E9965, E9030 | alt.: Ōnamuchi 大己貴神 (N) / Ōnamuji 大穴牟遅神 (K) |
| 33 | Ōmononushi | K | Ōmononushi | 大物主神 (N) / 大物主大神 (K, N) | おほものぬしのかみ | = | E9169 | tesi divergenti; assorbe 108 |
| 34 | Kotoshironushi | K | Kotoshironushi | 事代主神 (K, N) / 八重言代主神 (K) | ことしろぬしのかみ | n.t. | E9373 (el.) | |
| 35 | Sukunabikona | K | Sukunahikona | 少名毗古那神 (K) / 少彦名命 (N) | すくなびこなのかみ | n.t. | E9153 (el.) | EOS -hikona, IDX -bikona |
| 36 | Munakata Sanjojin | G | Munakata Sanjoshin | n.t. | n.t. | = | E8876 | «Sanjojin» è un errore di grafia |
| 37 | Ichikishima‑hime | K | Ichikishimahime | 市寸嶋比売命 (K) / 市杵嶋姫命 (N) | いちきしまひめのみこと (K) | Munakata Taisha, Hetsumiya | E9397 (el.), E8876 | Benzaiten: non nelle pagine lette |
| 38 | Tagorihime | K | Tagorihime | (K) illeggibile nell'estrazione / 田霧姫命 (N) | たきりびめのみこと (K) | Munakata Taisha, Okitsumiya | E9149 (el.), E8876 | kanji da ricontrollare |
| 39 | Tagitsuhime | K | Tagitsuhime | 多岐都比売命 (K) / 湍津姫命 (N) | たきつひめのみこと (K) / たぎつひめのみこと (N) | Munakata Taisha, Nakatsumiya | E9150 (el.), E8876 | assorbe 65 |
| 40 | Tenjin (Sugawara no Michizane) | H | Tenjin (Sugawara no Michizane) | n.t. | n.t. | = | E8880 | 845–903 |
| 41 | Omoikane | K | Omoikane | 思金神 (K) / 思兼神 (N) | おもひかねのかみ | n.t. | E9170 (el.) | |
| 42 | Ame‑no‑Uzume | K | Amenouzume | 天宇受売命 (K) / 天鈿女命 (N) | あめのうずめのみこと (K) | = (non verificato) | E9422 (el.) | |
| 43 | Sarutahiko Ōkami | K | Sarutahiko | 猿田毗古神 (K) / 猨田彦大神 (N) | さるたびこのかみ (K) / さるたひこのおほかみ (N) | = (non verificato) | E9158 (el.) | Ōkami fra i nomi alternativi |
| 44 | Ninigi‑no‑Mikoto | K | Ninigi | 天津日子番能迩迩芸命 (K) / 彦火瓊瓊杵尊 (N) | ひこほのににぎのみこと (N) | = (non verificato) | E9355 (el.) | assorbe 106 |
| 45 | Hoori (Yamasachihiko) | K | Hoori | 火遠理命 (K) / 彦火火出見尊 (N) | ほをりのみこと (K) | = (non verificato) | E9403 | intestazione EOS: Hohodemi |
| 46 | Hoderi (Umisachihiko) | K | Hoderi | 火照命, 海佐知毗古 (K) | ほでりのみこと | n.t. | E9739 (el.) | vedi anche E9399, E9398 |
| 47 | Ugayafukiaezu | K | Ugayafukiaezu | 彦波瀲武鸕鷀草葺不合尊 (N); (K) da ricontrollare | ひこなぎさたけうがやふきあへずのみこと (N) | = (non verificato) | E9134 (el.) | |
| 48 | Toyotama‑hime | K | Toyotamahime | 豊玉毗売命 (K) / 豊玉姫 (N) | とよたまびめ (K) / とよたまひめ (N) | n.t. | E9138 (el.) | intestazione EOS: Toyotamabime |
| 49 | Ebisu | K | Ebisu | n.t. | n.t. | = | E9942, E9974 | Hiruko: non nelle pagine lette |
| 50 | Daikokuten | B | Daikokuten | n.t. | n.t. | n.t. | E9974, E9943 (el.) | origine indiana (Mahākāla) |
| 51 | Benzaiten | B | Benzaiten | n.t. | n.t. | = (non verificato) | E9974 | origine indiana (Sarasvatī) |
| 52 | Bishamonten | B | Bishamonten | n.t. | n.t. | n.t. | E9974 | origine indiana (Vaiśravaṇa) |
| 53 | Fukurokuju | B | Fukurokuju | n.t. | n.t. | n.t. | E9974 | origine cinese (taoista) |
| 54 | Jurōjin | B | Jurōjin | n.t. | n.t. | n.t. | E9974 | origine cinese (taoista) |
| 55 | Hotei | B | Hotei | n.t. | n.t. | n.t. | E9974 | origine cinese (monaco Chan); macron da ricontrollare |
| 56 | Tōshō Daigongen | H | Tōshō Daigongen (Tokugawa Ieyasu) | n.t. | n.t. | = (non verificato) | nessuna | nessuna fonte aperta |
| 57 | Gozu Tennō | B | Gozu Tennō | n.t. | n.t. | Yasaka Jinja (già Gion), Kyōto; Tsushima Jinja (Aichi) | E8885, E9933 (el.) | fuso con Susanoo |
| 58 | Taira no Masakado | H | Taira no Masakado | n.t. | n.t. | = (non verificato) | nessuna | nessuna fonte aperta |
| 59 | Dōsojin | KP | Dōsojin | n.t. | n.t. | nessuno | E9983 (el.) | |
| 60 | Sae‑no‑kami / Sai‑no‑kami | KP | Sae no kami | n.t. | n.t. | nessuno | E9975 | categoria; alt.: Funado, Kunado |
| 61 | Chimata‑no‑kami | K | Chimata no kami | 道俣神 (K) | ちまたのかみ | n.t. | E9417 (el.) | |
| 62 | Ōwatatsumi / Ryūjin | K | Watatsumi (Ōwatatsumi) | 大綿津見神 (K) / 海神 (N) | おほわたつみのかみ (K) | n.t. | E9733 (el.) | Ryūjin senza fonte |
| 63 | Suijin | KP | Suijin | n.t. | n.t. | nessuno | E9611 (el.) | |
| 64 | Kuraokami | K | Kuraokami | 闇淤加美神 (K) / 闇龗 (N) | くらおかみのかみ | n.t. | E9367 (el.) | «drago» senza fonte |
| 65 | Taki‑tsu‑hime | D | → 39 | 多岐都比売命 (K) | たきつひめのみこと | | IDX, W2 | forma del Kojiki di Tagitsuhime; Nachi senza fonte |
| 66 | Kasuga (Quartetto) | G | Kami di Kasuga | n.t. | n.t. | = | E8886 | i quattro nomi non nella pagina letta |
| 67 | Ame‑no‑Koyane | K | Amenokoyane | 天児屋命 (K) / 天兒屋命 (N) | あめのこやねのみこと | = (non verificato) | E9430 (el.) | |
| 68 | Kamo‑wake‑ikazuchi | K | Kamo Wakeikazuchi | n.t. | n.t. | = (non verificato) | E9143, E9380 | nessuna voce EOS propria |
| 69 | Kamo‑Taketsunomi | K | Kamo Taketsunumi | n.t. | n.t. | Kamo no Mioya Jinja (Shimogamo) | E9380 | il sito scrive -nomi |
| 70 | Tamayori‑hime | K | Tamayorihime (di Kamo) | n.t. | n.t. | = | E9143 | assorbe 130; diversa dalla madre di Jinmu (E9144) |
| 71 | Koyasu | KP | Koyasugami | n.t. | n.t. | nessuno | E9980 (el.) | |
| 72 | Awashima‑hime | K | Awashima no kami (Awashima Myōjin) | n.t. | n.t. | Kada Jinja (Wakayama) | E9031 | «-hime» non nella fonte |
| 73 | Kuebiko | K | Kuebiko | 久延毘古 (K) | くえびこ | n.t. | E9372 (el.) | |
| 74 | Yakuyoke no kami | C | glossario | n.t. | n.t. | | nessuna | «titolo generico» per il sito stesso |
| 75 | Ōyamakui | K | Ōyamakui | 大山咋神 (K) | おほやまくひのかみ | = (non verificato) | IDX, E8883 | E8883 non lo nomina |
| 76 | Yatagarasu | K | Yatagarasu | 八咫烏 (da W2) | n.t. | = | E9722, W2 | EOS: Yatakarasu; tre zampe solo in W2 |
| 77 | Kumano (Sanzan) | S | Kumano Sanzan | 熊野三山 (da W2) | n.t. | Hongū, Hayatama, Nachi | E8975, W1–W3 | kami: voci 117–119 |
| 78 | Ame‑no‑Tajikarao | K | Amenotajikarao | 天手力男神 (K) / 天手力雄神 (N) | あめのたじからをのかみ (K) | = (non verificato) | E9148 (el.) | intestazione EOS: Tajikarao |
| 79 | Kushinada‑hime | K | Kushinadahime | 櫛名田比売 (K) / 奇稲田姫 (N) | くしなだひめ | = (non verificato) | E9366 (el.) | |
| 80 | Suseri‑hime | K | Suseribime | 須勢理毘売 (K) | すせりびめ | n.t. | E9151 (el.) | solo -bime nelle fonti |
| 81 | Funadama | KP | Funadama | n.t. | n.t. | nessuno | nessuna | non è un'intestazione EOS |
| 82 | Yama‑no‑kami | KP | Yama no kami | n.t. | n.t. | nessuno | E9970 (el.) | |
| 83 | Ta‑no‑kami | KP | Ta no kami | n.t. | n.t. | nessuno | E9973 (el.) | |
| 84 | Umi‑no‑kami | KP | Umi no kami | n.t. | n.t. | nessuno | E9971 (el.) | |
| 85 | Homusubi | D | → 9 | 火産霊 (N) | ほむすひ | | E9382 | altro nome di Kagutsuchi |
| 86 | Kōjin | B | Kōjin | n.t. | n.t. | nessuno | E9640 (el.) | sincretico per categoria EOS; voce non aperta |
| 87 | Kamado‑gami | KP | Kamadogami | n.t. | n.t. | nessuno | E9937 (el.) | |
| 88 | Ujigami | C | glossario | 氏神 (glossario) | n.t. | | E9707 (el.) | già nel glossario |
| 89 | Ubusunagami | C | glossario | n.t. | n.t. | | E9708 (el.) | |
| 90 | Kitsune | C | riga nella scheda di Inari | n.t. | n.t. | | E9027 | messaggeri, non kami |
| 91 | Toshitokujin | KP | Toshigami (Toshitokujin) | 年神 / 歳神 (glossario) | n.t. | nessuno | E9709 (el.) | |
| 92 | Ame‑no‑Hohi | K | Amenohohi | 天之菩卑命 (K) / 天穂日命 (N) | あめのほひのみこと | n.t. | E9434 (el.) | |
| 93 | Ōkunitama | K | Ōkunitama | 大国玉神 (N) | おほくにたまのかみ | = (non verificato) | IDX, E9965 | in EOS anche altro nome di Ōkuninushi: da chiarire |
| 94 | Ise Jingū – Naikū | S | → santuario di 1 | | | kami: Amaterasu Ōmikami | E9029 | |
| 95 | Ise Jingū – Gekū | S | → santuario di 16 | | | kami: Toyouke (Toyoukehime) | E9137 | |
| 96 | Izumo Taisha | S | → santuario di 32 | | | kami: Ōkuninushi | E9030 | |
| 97 | Fushimi Inari Taisha | S | → santuario di 15 | | | kami: Ukanomitama, Satahiko, Ōmiyanome no Ōkami | E9027 | |
| 98 | Kashima Jingū | S | → santuario di 27 | | | kami: Takemikazuchi | E8887 | |
| 99 | Katori Jingū | S | → santuario di 28 | | | kami: non verificato | nessuna | |
| 100 | Sumiyoshi Taisha | S | → santuario di 29 | | | kami: i tre di Sumiyoshi (+ Jingū) | E8882 | |
| 101 | Nishinomiya Shrine | S | → santuario di 49 | | | kami: Ebisu | E9942 | nome in inglese |
| 102 | Ōyamazumi Jinja | S | → santuario di 13 | | | kami: non verificato | nessuna | doppione anche di 30 |
| 103 | Munakata Taisha | S | → santuario di 36–39 | | | kami: le tre di Munakata | E8876 | |
| 104 | Itsukushima Jinja | S | → santuario di 36–39 | | | kami: le tre di Munakata (non nominate) | E9028 | |
| 105 | Suwa Taisha | S | nuova scheda: Takeminakata | 建御名方神 (K) | たけみなかたのかみ | kami: Takeminakata, Yasakatome | E8881, IDX | **Takeminakata non ha scheda** |
| 106 | Kirishima Jingū | S | → santuario di 44 | | | kami: non verificato | nessuna | |
| 107 | Dazaifu Tenmangū | S | → santuario di 40 | | | kami: Tenjin (Michizane) | E8880 | |
| 108 | Ōmiwa Jinja | S | → santuario di 33 | | | kami: Ōmononushi | E9169 | |
| 109 | Atsuta Jingū | S | campo santuario | | | kami principale non nominato nella pagina; spada Kusanagi | E9032 | nessuna scheda kami corrispondente |
| 110 | Omono‑nushi‑wake | NA | togliere | n.t. | n.t. | | nessuna | nessuna traccia |
| 111 | Aramitama | C | glossario | n.t. | n.t. | | nessuna | termine da documentare |
| 112 | Nigimitama | C | glossario | n.t. | n.t. | | nessuna | termine da documentare |
| 113 | Tatarigami | C | glossario (se documentato) | n.t. | n.t. | | nessuna | |
| 114 | Yachimata‑hiko/hime | G | Yachimatahiko e Yachimatahime | n.t. | n.t. | n.t. | E9975 | norito dell'Engishiki; non in IDX |
| 115 | Shirayama‑Hime | K | Shirayamahime | n.t. | n.t. | = (Shirayamahime Jinja) | E8879 | identificata con Kukurihime |
| 116 | Ame‑no‑Torifune | K | Amenotorifune | 天鳥船神, 鳥之石楠船神 (K) | あめのとりふねのかみ | n.t. | E9140 | intestazione EOS: Torinoiwakusufune |
| 117 | Hayatama‑no‑Ōkami | K | Kumano Hayatama no Ōkami | 熊野速玉大神 (W3) | n.t. | = | W3 | |
| 118 | Ketsumiko‑no‑Ōkami | K | Ketsumimiko no kami (da confermare) | 家津美御子神 (W1) | けつみみこのかみ (W1) | = | W1 | il sito scrive «Ketsumiko» |
| 119 | Musubi‑no‑Kami (Kumano Nachi) | K | Kumano Fusumi no Ōkami | 熊野夫須美大神 (W2) | くまのふすみのおおかみ (W2) | = | W2 | «musubi» è la funzione, non il nome |
| 120 | Seoritsu‑hime | K | Seoritsuhime | n.t. | n.t. | n.t. | E9449 | non in IDX |
| 121 | Haya‑akitsu‑hime | K | Hayaakitsuhime | 速秋津比売神 (K) | はやあきつひめのかみ | n.t. | E9409 (el.), E9449 | |
| 122 | Haya‑akitsu‑hiko | K | Hayaakitsuhiko | 速秋津日子神 (K) / 速秋津日命 (N) | はやあきつひこのかみ (K) | n.t. | E9409 (el.) | non è fra i quattro di E9449 |
| 123 | Takami‑Musubi | D | → 6 | | | | | stesso nome |
| 124 | Yashima‑no‑Miko | NA | togliere | n.t. | n.t. | | nessuna | nessuna traccia |
| 125 | Isora | K | Azumi no Isora (da verificare) | n.t. | n.t. | n.t. | nessuna | solo indizio debole non aperto |
| 126 | Mizu‑ha‑no‑me | K | Mitsuhanome | 弥都波能売神 (K) / 罔象女 (N) | みつはのめのかみ | n.t. | E9361 (el.) | fonte: Mitsuha-, non Mizuha- |
| 127 | Hashi‑hime | K | Hashihime (da verificare) | n.t. | n.t. | n.t. | nessuna | solo indizio debole non aperto |
| 128 | Tatsuta‑hime/hiko | G | Tatsutahime e Tatsutahiko (da verificare) | n.t. | n.t. | da correggere: a Tatsuta Jinja i kami principali sono altri | E9936 | nomi non in EOS né in IDX |
| 129 | Michishio‑no‑kami | NA | togliere | n.t. | n.t. | | nessuna | nessuna traccia |
| 130 | Tamayori (Maternità locale) | D | → 70 | | | | E9143 | nome generico |
| 131 | Uzumasa | NA | togliere | n.t. | n.t. | | nessuna | nessun kami con questo nome |
| 132 | Moriya | K | Moriya (da verificare) | n.t. | n.t. | non verificato | nessuna | non in E8881 |
| 133 | Kadori‑no‑kami | NA | togliere | n.t. | n.t. | | nessuna | nessuna traccia |
| 134 | Hitokotonushi | K | Hitokotonushi | 一言主大神 (K) / 一事主神 (N) | ひとことぬしのおほかみ (K) | n.t. | E9404 (el.) | |
| 135 | Iwa‑totsu‑no‑o | K | Iwatsutsunoo (ipotesi) | 磐筒男 (N) | いはつつのを | n.t. | E9386 (el.) | forma del sito non trovata |
| 136 | Asuka Niimasu | S | → templi.html, se documentato | n.t. | | Asuka‑niimasu Jinja; kami n.t. | nessuna | nome di santuario |

### Nomi senza traccia

| Voce | Esito | Dove ho cercato |
| --- | --- | --- |
| 110 Omono‑nushi‑wake | nessuna traccia | elenchi EOS, [IDX], una ricerca web |
| 124 Yashima‑no‑Miko | nessuna traccia (EOS ha Yashimajinumi, altro nome) | elenchi EOS, [IDX], una ricerca web |
| 133 Kadori‑no‑kami | nessuna traccia | elenchi EOS, [IDX], una ricerca web |
| 129 Michishio‑no‑kami | nessuna traccia (non era nell'elenco dell'audit) | elenchi EOS, [IDX], una ricerca web |
| 131 Uzumasa | nessun kami con questo nome (non era nell'elenco dell'audit) | elenchi EOS, [IDX] |
| 65 Taki‑tsu‑hime | attestata, ma è Tagitsuhime nella forma del Kojiki: doppione | [IDX] |
| 136 Asuka Niimasu | è un santuario; kami non trovato | una ricerca web, un tentativo di lettura |
| 135 Iwa‑totsu‑no‑o | forma non trovata; vicino Iwatsutsunoo | elenchi EOS, [IDX] |
| 125 Isora, 127 Hashi‑hime, 132 Moriya | nessuna fonte A/B; per le prime due solo indizi deboli non aperti | elenchi EOS, [IDX], una ricerca web (125, 127) |

## Blocco 2 — Regole proposte per i nomi

**Regola 1, -hime / -bime.** Scrivere sempre **-hime**, attaccato al nome e minuscolo (Toyotamahime, Kushinadahime, Shirayamahime). Unica eccezione **Suseribime**, perché le fonti la danno solo così. Motivo: -hime è la forma del Nihon Shoki (姫) e quella di quasi tutte le intestazioni EOS (Konohanasakuyahime, Ichikishimahime, Tagitsuhime, Ōgetsuhime, Kayanohime, Seoritsuhime); -bime è la lettura del Kojiki (毗売) e va fra i nomi alternativi dove [IDX] la attesta (Toyotamabime, Haniyasubime, Konohana no Sakuyabime). Lo stesso vale per -hiko / -biko. La regola tocca leggende.html se lì si usa Suseri‑bime col trattino.

**Regola 2, trattini.** **Nessun trattino dentro il nome proprio di un kami**: forma unita come nelle intestazioni EOS (Amenouzume, Amenominakanushi, Ishikoridome, Hayaakitsuhime). Titoli e appellativi staccati con spazio e «no»: Sarutahiko no Ōkami, Ta no kami, Yama no kami, Chimata no kami. Il trattino normale (U+002D) resta solo nei termini composti del glossario (shinbutsu‑shūgō, en‑musubi) e, se serve, nei nomi di santuario. Sparisce così il trattino U+2011 che rompe la ricerca. Costo: 49 nomi cambiano forma e le altre pagine che scrivono «Ame-no-Uzume» vanno allineate; se il proprietario preferisce tenere i trattini, la variante minima è il solo cambio U+2011 → U+002D, ma non è la forma della fonte.

**Ōnamuchi / Ōnamuji: usare Ōnamuchi.** È l'intestazione della voce EOS [E9168] e la lettura del Nihon Shoki (大己貴神) in [IDX]. Ōnamuji è la lettura del Kojiki (大穴牟遅神) ed è la forma che EOS dà per il Kojiki fra gli altri nomi di Ōkuninushi [E9965]: va come variante nella scheda di Ōkuninushi, con la sigla del testo. Nota: [IDX] romanizza per esteso Ōanamuchi / Ōanamuji; non la propongo come forma del sito.

**Altre forme da fissare nel glossario.**

| Sul sito | Nelle fonti | Proposta |
| --- | --- | --- |
| Ogetsu‑hime | Ōgetsuhime (EOS, IDX) | Ōgetsuhime |
| Ōyamazumi (nome del santuario) / Ōyamatsumi (kami) | kami: Ōyamatsumi (EOS, IDX); santuario: non verificato | kami Ōyamatsumi; santuario da sito ufficiale |
| Takamimusubi, Kamimusubi | Takamimusuhi, Kamimusuhi (EOS, IDX) | decidere una volta: la fonte ha -musuhi |
| Sukunabikona | Sukunahikona (EOS) / Sukunabikona (IDX) | decidere una volta |
| Kamo‑Taketsunomi | Kamotaketsunumi (EOS) | Kamo Taketsunumi |
| Mizu‑ha‑no‑me | Mitsuhanome (EOS, IDX) | Mitsuhanome |
| Munakata Sanjojin | Munakata Sanjoshin (EOS) | Munakata Sanjoshin |
| Yatagarasu | Yatakarasu (EOS); Yatagarasu (Kogo shūi, citato da EOS) | Yatagarasu, con la variante |
| Ketsumiko‑no‑Ōkami | 家津美御子神 けつみみこのかみ (W1) | da confermare col santuario |
| Musubi‑no‑Kami | Kumano Fusumi no Ōkami (W2) | Kumano Fusumi no Ōkami |
| Awashima‑hime, Kanayago‑hime | Awashima; Kanayago no kami (EOS) | togliere «-hime» |

**Kanji quando Kojiki e Nihon Shoki differiscono.** La tabella li dà entrambi con la sigla. Quale mostrare per primo in scheda è una scelta editoriale: propongo la grafia usata dal santuario principale quando c'è, da verificare sul sito del santuario.

## Blocco 3 — Santuari e numeri di Inari

Santuari indicati con chiarezza dalla fonte per voci che oggi hanno un segnaposto:

| Voce | Santuario | Fonte |
| --- | --- | --- |
| 17 Ukanomitama | Fushimi Inari Taisha, santuario inferiore (Kyōto) | [E9027] |
| 21 Kanayago | Kanayago Jinja, Hirose (Shimane) | [E9938] |
| 22 Amenomahitotsu | santuario omonimo a Nishiwaki (Hyōgo); grafia del nome da ricontrollare | [E9938] |
| 57 Gozu Tennō | Yasaka Jinja, Kyōto (già Gion); Tsushima Jinja (Aichi). Culto storico: oggi vi si venera Susanoo | [E8885] |
| 69 Kamo Taketsunumi | Kamo no Mioya Jinja (Shimogamo), già presente: confermato | [E9380] |
| 72 Awashima | Kada Jinja (Wakayama); il sito scrive «Awashima Jinja» | [E9031] |
| 37–39 le tre di Munakata | Hetsumiya, Okitsumiya, Nakatsumiya di Munakata Taisha | [E8876] |

Per le altre voci col segnaposto le fonti aperte non indicano un santuario: campo vuoto, come prevede la proposta.

**Inari.** «Circa 30.000 santuari»: sostenuto da [E9027], che parla di oltre 30.000 santuari dedicati a Inari e avverte che contando i piccoli santuari privati il numero salirebbe molto. Forma consigliata: «oltre 30.000 (Encyclopedia of Shinto)». «Circa un santuario su tre»: **nessuna fonte trovata**. [E9034] dice solo che i santuari Shinmei, Hachiman, Inari e Tenman sono molto più diffusi degli altri e che «si dice» che a Edo gli Inari fossero i più numerosi. Proposta: togliere la frase finché non c'è una fonte con il totale dei santuari.

## Interpretazioni divergenti

- **Ōmononushi e Ōkuninushi.** Nihon Shoki: nome alternativo e spirito di Ōnamuchi. Autore EOS: in origine molto probabilmente un kami distinto [E9169]. La voce Ōkuninushi li tratta in entrambi i modi [E9965].
- **Hayaakitsuhime.** [E9449] dice che i nomi dei quattro kami della purificazione non sono in Kojiki e Nihon Shoki; [IDX] ha una Hayaakitsuhime del Kojiki. Da chiarire aprendo [E9409].
- **Yatagarasu.** Corvo mandato dal cielo (Kojiki, Nihon Shoki) oppure Kamo Taketsunumi trasformato in corvo (Shinsen shōjiroku), oppure antenato dei capi di Kamo (Kogo shūi) [E9722].
- **Shirayamahime e Kukurihime.** Un tempo si indicava Shirayamahime no Ōkami come kami del santuario; oggi è identificata con Kukurihime [E8879].
- **Tamayorihime.** Nome proprio di più figure e insieme nome comune [E9143].

## Termini giapponesi

| Termine | Kanji | Significato |
| --- | --- | --- |
| saijin | n.t. | kami venerato in un santuario (uso di EOS) |
| shinshi | n.t. | «servitore divino», animale messaggero (EOS, Kasuga) |
| haraedo no kami | n.t. | i kami della purificazione dell'Ōharae no norito |
| honji | n.t. | divinità buddhista «originaria» associata a un kami |
| Kumano Sanzan | 熊野三山 | i tre santuari di Kumano |

I kanji mancanti non sono stati trovati nelle pagine aperte (EOS in inglese non li riporta).

## Collegamenti col sito

- kami.html: tutte le 136 schede; titolo, meta description e og:description col numero.
- leggende.html: forma di Suseribime, Ame‑no‑Uzume e degli altri nomi col trattino; albero genealogico.
- templi.html: le 18 voci‑santuario; nomi in inglese («Shrine») da convertire.
- redazione/glossario.json: aggiungere solo dopo verifica ujigami (c'è già), ubusunagami, aramitama, nigimitama, saijin, shinshi.
- Dossier esistenti: `hatsumode.md` tratta già toshigami / Toshitokujin.

## Spunti per social e video

- «Non sono tutti kami»: i Sette Dèi della Fortuna e le loro origini [E9974].
- «Un nome, tre scritture»: Ōkuninushi, Ōnamuchi, Ōnamuji [E9965] [IDX].
- «Chi abita a Kumano»: Fusumi, Hayatama, Ketsumimiko [W1–W3], da confermare coi santuari.
- Per i blocchi 4 e 5 dell'audit sono già aperte: [E9974] (Sette Dèi), [E9027] (volpi), [E8886] (cervi), [E8880] (bue e susino), [E9942] (orata), [E8883] (scimmie di Sannō).

## Punti aperti

1. Rileggere l'elenco da `origin/main` e confrontarlo con la numerazione usata qui.
2. Ricontrollare a vista su [IDX] tutti i kanji, in particolare le voci 3, 29, 38, 47, 78.
3. Kanji non trovati per 35 voci fra kami, tipi popolari, figure divinizzate e divinità di origine buddhista o cinese (Inari, Hachiman, Ebisu, Tenjin, i sei della Fortuna, Dōsojin, Suijin, Seoritsuhime, Shirayamahime, Kamo Wakeikazuchi, Kamo Taketsunumi, Kanayago, Amenomahitotsu…): EOS in inglese non li dà e [IDX] copre solo Kojiki e Nihon Shoki. Servono i siti ufficiali dei santuari.
4. Letture: sono in kana storico. La lettura in kana moderno va presa da una fonte, non ricavata a mano.
5. Aprire le voci EOS viste solo in elenco (circa 60) per confermare nomi alternativi e santuari.
6. Santuari non verificati: Katori, Kirishima, Ōyamazumi (e lettura del nome), Udo, Togakushi, Tsubaki, Hiyoshi per Ōyamakui, Kasuga per i quattro nomi, Ōkunitama di Fuchū, Nikkō Tōshōgū, Kanda Myōjin, Asuka‑niimasu.
7. Ketsumiko / Ketsumimiko: confrontare col sito di Kumano Hongū Taisha.
8. Hachiman e l'imperatore Ōjin; Ebisu e Hiruko; Benzaiten e Ichikishimahime; Konohanasakuyahime e il Fuji; Ryūjin e Watatsumi: nessuna fonte nelle pagine lette.
9. Isora, Hashihime, Moriya: cercare una fonte A/B o toglierle. Hashihime va valutata anche rispetto alla pagina yōkai.
10. Iwa‑totsu‑no‑o = Iwatsutsunoo è una mia ipotesi, non un dato.
11. Hotei: la lettura automatica di EOS ha dato «Hōtei»; Kamo Taketsunumi è uscito come «Taketsunomi» in una pagina. Sono possibili errori dello strumento: ricontrollare a vista.
12. «Un santuario su tre» per Inari: senza fonte.
13. Aramitama, nigimitama, tatarigami, yakuyoke: nessuna pagina aperta sui termini.
14. Kōjin: tipo assegnato dalla sola categoria EOS.
15. `redazione/fonti.json` e `redazione/stato.json` non aggiornati (vedi Limiti).

## Fonti

Tutte consultate il 2026-12-10. Le voci EOS hanno la forma `https://d-museum.kokugakuin.ac.jp/eos/detail/?id=NNNN`; attendibilità B. Elenco completo con autori e note in `kami-classificazione.json`, chiave `fonti_nuove`.

- [IDX] Kokugakuin University, Institute for Japanese Culture and Classics, *Encyclopedia of Shinto: Index of Kami*, © 1999, http://jmapps.ne.jp/kokugakuin/files/6807/pdf_files/68992.pdf (pagina di accesso: EOS id=8711). B.
- Elenchi di categoria EOS: Kami in Classic Texts (`/eos/search/?contents_type=76`, 166 voci), Kami in Folk Religion (`=78`, 33), Combinatory Kami (`=77`, 12), Concepts of Kami (`=75`, 23), Shrines and Cultic Practices (`=105`, 23). B.
- [E9168] Kadoya Atsushi, *Ōnamuchi*. [E9965] Kadoya Atsushi, Yumiyama Tatsuya, *Ōkuninushi*. [E9169] Kadoya Atsushi, *Ōmononushi*. [E9382] Kadoya Atsushi, *Kagutsuchi*. [E9137] Kadoya Atsushi, *Toyoukehime*.
- [E9380] Mori Mizue, *Kamotaketsunumi*. [E9143] Mori Mizue, *Tamayorihime*. [E9144] Mori Mizue, *Tamayoribime*. [E9140] Mori Mizue, *Torinoiwakusufune*. [E9403] Mori Mizue, *Hohodemi*.
- [E9449] Matsubara Seiji, *Haraedo*. [E9975] Kawamura Kunimitsu, *Sakainokami*. [E9722] Nishioka Kazuhiko, *Yatakarasu*.
- [E9974] Iwai Hiroshi, *Shichifukujin*. [E9942] Iwai Hiroshi, *Ebisu*.
- [E9938] Suzuki Kentarō, *Kajishin*. [E9936] Suzuki Kentarō, *Kazenokami*.
- [E9027] Nogami Takahiro, *Inari Shinkō*. [E8887] *Kashima Shinkō*. [E8876] *Munakata Shinkō*. [E8882] *Sumiyoshi Shinkō*. [E8879] *Hakusan Shinkō*. [E8877] *Fuji/Sengen Shinkō*. [E8881] *Suwa Shinkō* (tutte di Nogami Takahiro).
- [E8878] Satō Masato, *Hachiman Shinkō*. [E8975] *Kumano Shinkō*. [E8886] *Kasuga Shinkō*. [E9028] *Itsukushima Shinkō*. [E8883] *Sannō Shinkō*. [E9031] *Awashima Shinkō* (tutte di Satō Masato).
- [E8885] Yonei Teruyoshi, *Gion/Tsushima Shinkō*. [E8880] Yonei Teruyoshi, *Tenjin Shinkō*.
- [E9032] Nakanishi Masayuki, *Atsuta Shinkō*. [E9029] Nakanishi Masayuki, *Ise Shinkō*. [E9030] Hirai Naofusa, *Izumo Shinkō*. [E9034] Motegi Sadazumi, *Shamei Bunpu*.
- [W1] Prefettura di Wakayama, *熊野本宮大社*, https://www.pref.wakayama.lg.jp/prefg/081300/d00214505.html. A.
- [W2] Prefettura di Wakayama, *熊野那智大社*, https://www.pref.wakayama.lg.jp/prefg/081300/d00214990.html. A.
- [W3] Prefettura di Wakayama, *熊野速玉大社*, https://www.pref.wakayama.lg.jp/prefg/081300/d00214829.html. A.

Aperte ma non usate come fonte: il PDF EOS di confronto dei nomi fra Kojiki e Nihon Shoki (`.../pdf_files/68994.pdf`, solo romanizzazione, circa 280 righe: utile più avanti); *Basic Terms of Shinto*, lettera S (nessun kanji). Risultati di ricerca non aperti (Wikipedia e simili) sono serviti solo come indizio negativo per i nomi dubbi.
