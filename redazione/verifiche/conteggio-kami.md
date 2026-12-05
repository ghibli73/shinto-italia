# Conteggio dei kami: verifica della discrepanza 136 / 124

Analisi in sola lettura del repository, eseguita dal subagente kami-miti il 2026-12-05.

## 1. Esito: il numero corretto è 136, il problema sta nell'estrattore

- `kami.html` contiene **136** `<article>`: **124** con `class="kcard"` e **12** con `class="kcard featured"`.
- `tools/estrai_dati.py`, funzione `estrai_kami()`, usa la regex
  `r'<article class="kcard"(.*?)</article>'`, che richiede la classe esatta `kcard`
  e quindi **salta le 12 schede `kcard featured`**. Ecco perché `redazione/dati/kami.json` ne ha 124.
- Il JS della pagina (`grid.querySelectorAll('.kcard')`) conta tutte e 136 le schede, e la stessa
  pagina contiene due array dati, `window.CARTE` e `var LIST` (banda "cinque kami" e omikuji),
  con **136 voci ciascuno**. I nomi coincidono uno per uno con gli `<h3>` delle schede: nessuna
  voce manca e nessuna è in più.
- Categorie: 25 `data-cat` distinti, che corrispondono a "25 macro-aree" nella hero e ai 26 pulsanti filtro ("tutti" più 25).

Le 12 schede escluse da kami.json sono proprio i kami principali:
Amaterasu, Tsukuyomi, Izanagi, Izanami, Susanoo, Raijin, Konohanasakuya-hime, Inari, Hachiman,
Ōkuninushi, Tenjin, Ebisu (righe 647, 658, 669, 680, 724, 746, 790, 801, 922, 988, 1076, 1175).

**Effetto collaterale importante:** la procedura anti-duplicati (skill `scheda-kami`, passo 1, e
le istruzioni di kami-miti) cerca in kami.json. Oggi, cercando "Amaterasu" o "Inari" in quel file,
non si trova nulla. Si rischia quindi di creare un doppione proprio dei kami più noti.

## 2. Cronologia (clone poco profondo: 8 commit, `is-shallow = true`)

- `46ea89f` "Add files via upload" (8 nov 2026): kami.html arriva già con 136 `<article class="kcard...">`,
  le 12 `featured` e il testo "136" nella meta description, nella hero e nell'omikuji.
- `1218dcf` "Redazione AI: ...": aggiunge `og:description` con "136" e crea `tools/estrai_dati.py`.
  È lì che nasce la regex troppo rigida.
Il "136" non è mai stato un errore: era corretto fin dall'upload. La storia precedente all'upload non è disponibile.

## 3. Tutte le occorrenze di un conteggio dei kami (escluse index_old.html e leggende-2.html)

| File | Riga | Testo attuale |
|---|---|---|
| kami.html | 7 | `<meta name="description" content="Compendio di 136 kami shintoisti: domini, santuari, approfondimenti e omikuji per estrarre il kami del giorno.">` |
| kami.html | 12 | `<meta property="og:description" content="Compendio di 136 kami shintoisti: ...">` (stesso testo) |
| kami.html | 559 | `<span><b>136</b> voci</span><span><b>25</b> macro-aree</span>` |
| kami.html | 589 | `Tocca il fudo: uno dei 136 kami dell'elenco viene scelto a caso.` |
| kami.html | ~2284 | `#count`, contatore dinamico (`n + ' kami'`): corretto per costruzione |
| index.html | 1377 | `<div class="stat"><b data-a="136">0</b><span>Kami</span></div>` (contatore animato) |
| index.html | 1516 | `<p>136 kami con ricerca e filtri per macro-area, schede di approfondimento e omikuji del giorno.</p>` |
| index.html | 1603 | `<span class="stat-chip"><b>136</b> kami schedati</span>` |

In nessuna pagina compare "124". Le altre occorrenze di 136 e 124 sono coordinate SVG o ID
(leggende, viaggio, yokai, manga, templi, calendario) e non c'entrano. In oltremare.html:575 "i kami"
compare senza numero.

`kamiList` in index.html (riga 2358) ha **8 voci**: Amaterasu, Susanoo, Izanagi, Izanami, Inari,
Ōkuninushi, Konohanasakuya-hime, Hachiman. È un'anteprima: il testo (riga 1574, "Qui una piccola
anteprima") non indica numeri, quindi non c'è incoerenza. Tutti e 8 i kami hanno una scheda in
kami.html, con nomi in forma diversa (es. "Amaterasu-Ōmikami" in home, "Amaterasu (Dea del Sole)" nelle schede).

## 4. Correzioni proposte

### 4a. Correzione necessaria: tools/estrai_dati.py (compito del subagente `sviluppo`)
Riga attuale (in `estrai_kami`):
    schede = re.findall(r'<article class="kcard"(.*?)</article>', pagina, re.S)
Riga nuova:
    schede = re.findall(r'<article class="kcard(?: [^"]*)?"(.*?)</article>', pagina, re.S)
Dopo la modifica, `python3 tools/estrai_dati.py` dovrebbe stampare `kami: 136 schede`.
Gli altri `primo()` lavorano sul contenuto della scheda e non dipendono dalla classe.
Il campo "featured" si può aggiungere se serve, ma non è indispensabile.
Facoltativo: in `tools/controlla_sito.py`, un controllo che confronti il numero di `<article class="kcard...">` con i "136"
scritti nelle pagine, così una scheda aggiunta in futuro non lascia numeri vecchi.

### 4b. Pagine: nessuna correzione numerica necessaria
Il numero 136 è esatto. **Non** va cambiato in 124: sarebbe un errore.

### 4c. Correzione di precisione, facoltativa (da approvare dal proprietario)
Delle 136 voci, **16 sono schede di santuari** (categoria "Santuari principali": Ise Naikū e Gekū,
Izumo Taisha, Fushimi Inari, Kashima, Katori, Sumiyoshi, Nishinomiya, Ōyamazumi, Munakata,
Itsukushima, Suwa, Kirishima, Dazaifu, Ōmiwa, Atsuta). Altre voci sono concetti e non singoli kami:
Aramitama/Nigimitama (aspetti dello spirito), Ujigami, Ubusunagami, Tatarigami, Yakuyoke no kami
(categorie), Kitsune (messaggera di Inari, non kami: è un caso di sovrapposizione Kami/Yōkai),
oltre a gruppi come Kasuga (Quartetto), Kumano (Sanzan), Munakata Sanjojin, Sumiyoshi Sanjin.
Per questo "136 kami" è impreciso e "136 voci" (già usato nella hero) è il termine corretto.
Proposta coerente con la regola 2 di CLAUDE.md:

- kami.html:7 e :12
  prima: `Compendio di 136 kami shintoisti: domini, santuari, approfondimenti e omikuji per estrarre il kami del giorno.`
  dopo:  `Compendio di 136 voci sui kami shintoisti: domini, santuari, approfondimenti e omikuji per estrarre il kami del giorno.`
- kami.html:589
  prima: `Tocca il fudo: uno dei 136 kami dell'elenco viene scelto a caso.`
  dopo:  `Tocca il fudo: una delle 136 voci dell'elenco viene scelta a caso.`
- index.html:1516
  prima: `136 kami con ricerca e filtri per macro-area, ...`
  dopo:  `136 voci sui kami con ricerca e filtri per macro-area, ...`
- index.html:1603
  prima: `<b>136</b> kami schedati`
  dopo:  `<b>136</b> voci sui kami`
- index.html:1377 (`data-a="136"`, etichetta "Kami"): si può lasciare. Se si vuole coerenza: `<span>Voci sui kami</span>`. Il layout va verificato.
- kami.html:559 "136 voci": già corretto.

**Numero esatto o formula senza numero?**
- Meta e og:description: meglio il numero esatto. Sono statiche, compaiono nelle anteprime social
  e un numero preciso è informativo. Il rischio di disallineamento si gestisce con il controllo
  automatico proposto in 4a.
- Testo dell'omikuji (kami.html:589): conviene la formula senza numero, per esempio
  "Tocca il fudo: una voce dell'elenco viene scelta a caso." Il numero lì non aggiunge nulla
  e dovrebbe essere aggiornato a mano a ogni nuova scheda.
- Home (1377, 1603): il numero ha senso come statistica. Con il controllo automatico resta allineato.

## 5. Duplicati sospetti (nessuna rimozione proposta)

Nessun duplicato con nome identico. Ci sono però sovrapposizioni.

**A. Stesso kami in due schede da "kami":**
- Takamimusubi: r.702 "Takamimusubi (Legame Alto)", Creazione / Origini, e r.1989 "Takami‑Musubi (Fortuna agricola)", Fertilità / Prosperità.
- Ōyamatsumi: r.779 "Ōyamatsumi (Montagne e Mare)" e r.966 "Ōyamatsumi (Armi votive)". C'è anche il santuario a r.1758.
- Tamayori-hime: r.1406 "Tamayori‑hime (Madre e oracoli)" e r.2066 "Tamayori (Maternità locale)".
  Da notare che nei miti esistono più figure chiamate Tamayori: la madre di Jinmu (Kojiki/Nihon Shoki) e la Tamayori del mito di Kamo (Yamashiro Fudoki, frammento). Prima di considerarle un doppione va verificato a quale si riferisca ciascuna scheda.
- Takemikazuchi e Futsunushi: schede singole (r.933, r.944), scheda di coppia (r.977) e schede dei santuari Kashima (r.1714) e Katori (r.1725).

**B. Stesso kami sotto un altro nome o alias (da verificare con `verifica`):**
- Kagutsuchi (r.735) e Homusubi (r.1571). Homusubi è un nome alternativo di Kagutsuchi in una variante del Nihon Shoki. Il Kojiki usa Hi-no-yagihayao / Hi-no-kagabiko / Hi-no-kagutsuchi.
- Ōkuninushi (r.988) e Ōkunitama (r.1659). Il Nihon Shoki elenca Ōkunitama tra i nomi di Ōkuninushi, ma esiste anche un culto distinto di Ōkunitama come spirito del territorio. Daikokuten (r.1186) è l'identificazione sincretica con Ōkuninushi.
- Inari (r.801) e Ukanomitama (r.823). Ukanomitama è la divinità principale di Fushimi Inari.
- Ebisu (r.1175) e Kotoshironushi (r.1010). Ebisu viene identificato, secondo la tradizione del santuario, con Kotoshironushi o con Hiruko.
- Ichikishima-hime (r.1043) e Benzaiten (r.1197): identificazione sincretica.
- Ōmononushi (r.999) e Omono‑nushi‑wake (r.1846).
- Kumano: "Kumano (Sanzan)" (r.1483), poi le tre schede Hayatama (r.1923), Ketsumiko (r.1934) e Musubi‑no‑Kami (r.1945).
- Munakata Sanjojin (r.1032) e le tre dee singole: Ichikishima (r.1043), Tagorihime (r.1054), Tagitsuhime (r.1065).
- Divinità delle strade: Sarutahiko (r.1109), Dōsojin (r.1285), Sae/Sai‑no‑kami (r.1296), Chimata‑no‑kami (r.1307), Yachimata‑hiko/hime (r.1890). Nella tradizione popolare sono spesso identificate tra loro.
- Focolare: Kōjin (r.1582) e Kamado‑gami (r.1593).
- Mare: Ōwatatsumi/Ryūjin (r.1318) e Umi‑no‑kami (r.1560).
- Comunità: Ujigami (r.1604) e Ubusunagami (r.1615). Sono categorie distinte in origine, ma nell'uso moderno spesso si confondono.
- Toyouke (r.812) e Ogetsu‑hime/Uke‑Mochi (r.834). Ōgetsuhime compare nel Kojiki, Ukemochi nel Nihon Shoki. Le identificazioni con Toyouke sono successive.

**C. Kami con scheda propria e scheda del santuario (16 casi, voluti ma da sapere):**
Amaterasu e Naikū, Toyouke e Gekū, Ōkuninushi e Izumo, Inari e Fushimi, Takemikazuchi e Kashima, Futsunushi e Katori,
Sumiyoshi Sanjin e Sumiyoshi Taisha, Ebisu e Nishinomiya, Ōyamatsumi e Ōyamazumi Jinja, Munakata e Munakata Taisha,
Tenjin e Dazaifu, Ōmononushi e Ōmiwa, Ninigi e Kirishima. Suwa Taisha (Takeminakata) è l'unica voce per Takeminakata,
che non ha una scheda propria. Moriya (r.2088) è collegato a Suwa.

## 6. Differenze tra elenchi
- Schede kcard (136), `CARTE` (136) e `LIST` (136) in kami.html: identici, nessuna differenza.
- kami.json (124): mancano le 12 `featured` elencate al punto 1. Non contiene voci estranee.
- kamiList in index.html (8): tutti presenti in kami.html, con nomi in forma diversa. Nessun kami della home manca nelle schede.
