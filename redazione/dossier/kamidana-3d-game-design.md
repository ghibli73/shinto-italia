# «Costruisci il tuo kamidana» — documento di game design

Base analizzata: `kamidana.html` (catalogo `MODS`: 5 strutture, 6 tetti, 4 frontali, 8 interni, 12 oggetti, 25 materiali; stato in `localStorage` con chiave `kamidana-v1`; pulsanti Casuale, Centra, Salva foto). Nessuna selezione degli oggetti nel 3D (nessun raycaster), nessun audio.

Nota di metodo: non ho verificato nessun fatto culturale. Tutto ciò che è marcato **[DA VERIFICARE]** va al Fact Checker prima di qualsiasi testo definitivo. Dove non sono sicuro lo dico.

## 1. Diagnosi

- **Obiettivo**: assente. Si può combinare tutto con tutto e non c'è mai un «fatto». Il contatore «Combinazioni possibili» dice quanto è grande il catalogo, non cosa fare.
- **Feedback**: il modello cambia, ma niente dice *che cosa significa* la scelta. Le descrizioni (`d`) sono buone ma stanno sotto, lontane dal 3D, e gli oggetti ne hanno una sola collettiva.
- **Progressione**: tutto disponibile da subito, niente da scoprire.
- **Motivo per tornare**: nessuno. Il salvataggio conserva lo stato, ma non c'è un «dopo».
- **Condivisione**: solo una foto anonima, senza nome, senza cornice e senza modo di riaprire quel kamidana.

In sintesi: oggi è un bel banco di lavoro. Per diventare un gioco gli servono uno scopo di conoscenza (non di punteggio), una raccolta che cresce e qualcosa da mandare a qualcuno.

## 2. Proposte

Impegno: S = fino a 2 giorni, M = 3-6 giorni, L = oltre.

| # | Nome | Cosa fa il giocatore | Perché funziona | Rischio culturale → rimedio | Imp. | Dipendenze |
|---|---|---|---|---|---|---|
| 1 | **Il taccuino dei pezzi** (da «scopri i pezzi», migliorata) | Tocca un elemento nel 3D: si apre la sua scheda e la voce entra nel taccuino («14 su 35»). | Dà senso a ogni tocco, crea raccolta e progressione senza giudicare nessuno. | Schede imprecise o troppo assertive → testi brevi, verificati, con «di solito», «in molte case». | M | Raycaster sul modello; 35 schede da verificare; nessun nuovo modello. |
| 2 | **Le richieste** (da «commissioni», migliorata) | Una persona descrive la propria situazione; il giocatore compone il kamidana e riceve una lettura delle scelte. | Dà un obiettivo e una ragione per usare tutto il catalogo. | Trasformare l'uso in regola giusta/sbagliata → nessun voto: «uso più diffuso» / «variante meno comune», mai «errore». Personaggi sobri, non macchiette. | M | Regole di coerenza tutte da verificare; ritratti opzionali (solo testo va bene). |
| 3 | **Manda il tuo kamidana** (codice nell'URL + foto-ricordo, fuse) | Dà un nome, scarica la foto con cornice, copia un link che riapre lo stesso kamidana. | È l'unica «rete sociale» possibile su un sito statico; porta visite nuove. | Nomi offensivi sotto il marchio del sito → nome solo come testo (`textContent`), 24 caratteri, dicitura «ricostruzione stilizzata» in cornice. | S | Nessuna culturale; cornice grafica dal Creativo. |
| 4 | **Disponi le offerte** (accettata, ma dopo) | Trascina riso, sale, acqua, sake e sakaki sulla mensola; la scheda spiega la disposizione più diffusa. | È il gesto più «giocabile» e il più istruttivo. | È il punto più vicino alla pratica viva → nessun «sbagliato», nessun timer; si mostra *una* disposizione dichiarandola tale. Le varianti locali sono molte. | L | Oggetti oggi fusi in un solo modello (`shinsen`): servono modelli separati; disposizione da verificare. |
| 5 | **Il calendario del kamidana** (stagioni, ridotta) | Nei periodi dell'anno compare una nota: a fine dicembre invita a cambiare corda e ofuda. | Motivo per tornare legato al calendario reale. | Date e usi variano per regione e santuario → poche ricorrenze, solo quelle verificate. | S/M | Testi e date da verificare; usa la data del dispositivo. |
| 6 | **Suoni discreti** (accettata) | Sente legno che si posa, carta, corda. Spenti finché non li attiva. | Rende fisico il montaggio. | La campanella può suonare da «rito finto» → la scarterei: non so se sia pertinente a un kamidana **[DA VERIFICARE]**. Solo suoni di materiali. | S | 4-5 file audio brevi e originali; interruttore «Suoni». |
| 7 | **Kamidana guidato** (nuova) | Tre domande (quanto spazio, quanti ofuda, che gusto) e il gioco propone una base da modificare. | Toglie la pagina bianca al principiante. | Sembrare una consulenza religiosa → dirlo: «è un punto di partenza, non una regola». | S | Mappa risposte→stato; nessuna verifica nuova se usa solo testi già presenti. |
| 8 | **Kamidana ricevuti** (nuova) | Chi apre un link può conservarlo in una piccola galleria locale accanto al proprio. | Chiude il cerchio della condivisione. | Nessuno di rilievo. | S | Richiede la 3. |
| 9 | **Stili a confronto** (nuova) | Due tetti affiancati (es. Shinmei e Nagare) con le differenze evidenziate. | Insegna a guardare l'architettura dei santuari veri. | Attribuzioni di stile a santuari precisi → da verificare. | M | Seconda vista 3D o immagini statiche; testi da verificare. |
| 10 | **Quiz finale** (scartata come proposta autonoma) | — | — | Un voto sulla conoscenza di un culto vivo scivola presto nel «bravo/non bravo». | — | Il suo ruolo lo svolgono meglio le Richieste, che fanno *ragionare* invece di interrogare. |

## 3. Le tre proposte scelte, in dettaglio

Regola comune: su telefono lo spazio è poco, quindi ogni novità vive in un **foglio dal basso** (bottom sheet) che copre il pannello e mai il canvas.

### 3.1 Il taccuino dei pezzi

**Flusso**
1. Schermo base: in alto a destra del canvas un pulsante «Taccuino 0/35».
2. Tocco breve su un elemento del 3D (tocco, non trascinamento: soglia 8 px e 250 ms, per non confliggere con la rotazione): l'elemento si illumina e sale il foglio con la scheda.
3. Alla prima apertura di una voce: bollino «Nuova» e contatore che avanza.
4. Pulsante Taccuino: griglia delle voci; quelle non viste sono sagome grigie con «Da scoprire».

**Stati della voce**: `nascosta` → `vista`. Niente altro.

**Dati**
```json
{
  "taccuino": {
    "roof.shinmei": {
      "titolo": "Tetto shinmei",
      "lettura": "shinmei-zukuri",
      "testo": "Due falde diritte, con i chigi incrociati e i katsuogi sul colmo.",
      "natura": "architettura",
      "verificato": false,
      "link": "templi.html"
    }
  },
  "salvataggio": { "v": 1, "viste": ["roof.shinmei", "ext.sakaki"] }
}
```
Chiave `localStorage`: `kamidana-taccuino-v1`, separata da `kamidana-v1`. Il campo `natura` (architettura, oggetto, offerta, materiale) rispetta la regola editoriale di distinguere i piani. Una voce con `verificato: false` non si pubblica.

**Testi d'interfaccia**
- Pulsante: «Taccuino 14/35»
- Vuoto: «Tocca un pezzo del kamidana per sapere che cos'è.»
- Bollino: «Nuova voce»
- Voce nascosta: «Da scoprire»
- Completo: «Hai aperto tutte le voci. Ora sai dare un nome a ogni pezzo.»
- Piede della scheda: «Ricostruzione stilizzata: nelle case reali le varianti sono molte.»

**Completamento**: tutte le voci `vista`. Nessun premio oltre al messaggio; sblocca il link «Approfondisci nei Rituali».

**Da verificare**: tutte le descrizioni già in pagina, in particolare:
- **[DA VERIFICARE]** shinmei-zukuri «come a Ise»; nagare-zukuri «lo stile più diffuso nei santuari»; kasuga-zukuri «come a Nara».
- **[DA VERIFICARE]** «su pilastri (takayuka), come gli antichi granai da cui derivano i santuari».
- **[DA VERIFICARE]** tre ofuda: centro Ise (Jingū taima), destra ujigami, sinistra santuario a cui si è devoti; con una porta, ofuda uno dietro l'altro (e in quale ordine: non lo so con certezza).
- **[DA VERIFICARE]** gobō-jime «più spessa a destra», corda di Izumo «più spessa al centro».
- **[DA VERIFICARE]** 雲 «indica che sopra c'è soltanto il cielo» (e quando si usa: mi risulta legato alle case con un piano sopra, ma non ne sono sicuro).
- **[DA VERIFICARE]** specchio «posto davanti all'ofuda»; gohei «segno della presenza del kami»; Inari «kami del riso e della prosperità».
- **[DA VERIFICARE]** komainu, torii, lanterne e candele: sono davvero elementi usuali di un kamidana domestico? Non lo so; se non lo sono, la scheda deve dirlo.

### 3.2 Le richieste

**Flusso**
1. Scheda «Richieste» accanto alle altre: elenco di 5 carte con nome, luogo, una riga.
2. Tocco su una carta: foglio con la richiesta completa e «Comincio».
3. Si torna al configuratore; in alto una striscia fissa ricorda la richiesta («Per Aiko · bottega»).
4. «Mostralo ad Aiko»: foglio con la lettura, da una a tre osservazioni.
5. «Tengo così» oppure «Ci ripenso». In entrambi i casi la richiesta risulta conclusa.

**Stati**: `nuova` → `in_corso` → `conclusa`. Nessuno stato «fallita».

**Dati**
```json
{
  "richieste": [{
    "id": "bottega-inari",
    "chi": "Aiko",
    "dove": "una bottega di ceramiche",
    "testo": "Vorrei un kamidana per il negozio. In famiglia siamo devoti a Inari.",
    "osservazioni": [
      { "se": { "inner": ["inari"] },
        "si": "Hai messo l'ofuda di Inari: è quello che Aiko ha chiesto.",
        "no": "Aiko ha parlato di Inari: nella scheda Interno c'è il suo ofuda." },
      { "se": { "ext": ["kitsune"] },
        "si": "Le volpi accompagnano spesso Inari.",
        "no": null }
    ],
    "nota": "Molti negozi in Giappone hanno un kamidana.",
    "verificato": false
  }],
  "salvataggio": { "v": 1, "concluse": ["bottega-inari"], "in_corso": null }
}
```
`se` confronta lo stato corrente con insiemi di id del catalogo; `no: null` significa «non dire nulla» (l'assenza non è un difetto). Chiave: `kamidana-richieste-v1`.

**Richieste iniziali** (tutte da verificare nel merito): appartamento piccolo (teca o moderno); tre ofuda (tre porte); bottega e Inari; laboratorio polveroso (teca); fine anno (corda nuova). Lo spunto «casa nuova» lo sospendo: non so se esista un uso specifico e non voglio inventarlo.

**Testi d'interfaccia**
- Scheda: «Richieste»
- Avvio: «Comincio»
- Striscia: «Per Aiko · bottega» · «Lascia»
- Consegna: «Mostralo ad Aiko»
- Titolo lettura: «Come lo leggerebbe chi lo usa»
- Tono delle osservazioni: «È l'uso più diffuso.» / «È una variante meno comune: si trova, ma più di rado.» / «Qui la tradizione non dà una regola: è gusto tuo.»
- Chiusura: «Tengo così» · «Ci ripenso»
- Fine: «Richiesta conclusa. Nelle case reali decide chi il kamidana lo cura ogni giorno.»

**Completamento**: la richiesta è conclusa quando il giocatore legge la lettura, qualunque sia il risultato.

**Da verificare**
- **[DA VERIFICARE]** hakomiya adatto «dove c'è polvere o poco spazio».
- **[DA VERIFICARE]** tre porte «una per ciascun ofuda».
- **[DA VERIFICARE]** legame fra Inari e attività commerciali; volpi e torii rosso come suoi accompagnamenti; «molti negozi hanno un kamidana».
- **[DA VERIFICARE]** shimenawa e ofuda rinnovati a fine anno.
- **[DA VERIFICARE]** se esistano usi legati a una casa nuova.
- I nomi dei personaggi sono inventati e vanno dichiarati tali.

### 3.3 Manda il tuo kamidana

**Flusso**
1. «Salva foto» diventa «Condividi». Foglio con: campo nome, anteprima con cornice, due pulsanti.
2. «Scarica la foto»: PNG 1080×1350 con kamidana, nome, «shintoinitalia.it» e «Ricostruzione stilizzata».
3. «Copia il link»: usa `navigator.share` se c'è, altrimenti copia negli appunti.
4. Chi apre il link vede il kamidana ricevuto e una striscia: «Tienilo» / «Torna al mio». Il proprio salvataggio non viene mai sovrascritto senza conferma.

**Stati**: `mio` · `ricevuto` (sola visione finché non si sceglie).

**Dati**: il codice sta nel frammento (`#k=`), così non tocca `?debug=1`.
```
kamidana.html#k=1-00-00-10-10-0390&n=Il%20kamidana%20di%20Marta
```
`1` versione; quattro coppie (indice forma, indice materiale, in base 36) per struttura, tetto, frontale, interno; per gli oggetti tre cifre esadecimali (un bit per oggetto, nell'ordine del catalogo) più l'indice del materiale. L'esempio è lo stato predefinito. Vincolo per il programmatore: **il catalogo cresce solo in coda**, altrimenti i vecchi link cambiano significato. Il codice passa dalla funzione `valido()` esistente; se fallisce si carica lo stato locale.
```json
{ "v": 1, "nome": "Il kamidana di Marta", "ricevuti": [{ "k": "1-00-00-10-10-0390", "n": "Da Luca" }] }
```

**Testi d'interfaccia**
- «Condividi»
- «Dagli un nome» (segnaposto: «Il kamidana di…»)
- «Scarica la foto» · «Copia il link»
- «Link copiato. Chi lo apre vedrà questo kamidana.»
- «Hai ricevuto un kamidana.» · «Tienilo» · «Torna al mio»
- «Questo link non è più valido. Ti mostro il tuo.»

**Completamento**: foto scaricata oppure link copiato. Nessuna affermazione culturale nuova.

## 4. Primi 20 secondi e micro-feedback

**Onboarding** (una volta sola, saltabile, senza finestre bloccanti):
- 0-3 s: il kamidana si monta da solo, pezzo per pezzo (struttura, tetto, frontale, interno, oggetti).
- 3-8 s: il modello fa un quarto di giro e torna; compare «Trascina per girarlo».
- 8-14 s: pulsa la scheda «Tetto»; «Cambia un pezzo: tocca qui».
- 14-20 s: dopo il primo cambio, «Tocca un pezzo per sapere che cos'è» e compare il Taccuino.

**Micro-feedback per le azioni esistenti**
- Cambio forma: il pezzo vecchio sale e svanisce, il nuovo scende e si posa (250 ms). Con `prefers-reduced-motion`: dissolvenza.
- Cambio materiale: passaggio di colore dal basso verso l'alto.
- Oggetto aggiunto o tolto: piccola discesa sulla mensola; il contatore «4 su 12» scatta.
- Cambio scheda: la camera si sposta piano verso la zona interessata.
- Casuale: rimontaggio rapido e messaggio «Annulla» per 4 secondi (oggi il proprio lavoro si perde senza rimedio).
- Centra: ritorno morbido della camera.
- Salvataggio: «Salvato su questo dispositivo», discreto, al primo cambio di ogni visita.
- Togliere «Combinazioni possibili»: è un numero da catalogo, non un'informazione per chi gioca.

## 5. Cosa non fare

- **Punteggi, stelle, percentuali di «correttezza»**: misurano una pratica religiosa.
- **Timer e sfide a tempo**: la fretta è il contrario del gesto.
- **Simulare la preghiera** (inchini, battiti di mani come pulsanti): banalizza un atto di culto.
- **«Il tuo kami ti risponde», fortuna, benedizioni in premio**: confonde gioco e fede.
- **Serie giornaliere e notifiche**: la costanza devota non è una meccanica di ritenzione.
- **Oggetti buffi o fuori contesto, kamidana «rotto» o «sbagliato» come gag**.
- **Mascotte volpe parlante**: stereotipo, e mescola Kami e figure di fantasia.
- **Musica «orientale» di sottofondo**: cliché; solo suoni di materiali.
- **Classifiche o gallerie pubbliche**: impossibili senza server e non moderabili.
- **Nomi di santuari reali sugli ofuda creati dal giocatore**.

## 6. Scaletta

**Subito** (nessun modello nuovo, poca verifica): Manda il tuo kamidana (3); micro-feedback e onboarding; «Annulla» sul Casuale; invio al Fact Checker di tutte le descrizioni già pubblicate.

**Poi** (dopo il verbale di verifica): Il taccuino dei pezzi (1); Le richieste (2) con le prime tre; suoni (6); Kamidana guidato (7).

**Più avanti**: Disponi le offerte (4) con modelli separati; Calendario (5); Kamidana ricevuti (8); Stili a confronto (9).
