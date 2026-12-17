---
slug: kamidana-3d-v4-porte
materiale: dicitura proposta per il comando «Porte: Aperte · Chiuse» (scheda «Frontale», gioco «Costruisci il tuo kamidana», versione 4); riga d'interfaccia dello sviluppatore; porte a grata e ferramenta in ottone dei modelli
data: 2026-12-17
esito: da correggere
---

# Verifica: gioco «Costruisci il tuo kamidana», versione 4 — porte del miyagata

**Sintesi.** La dicitura proposta dalla redazione è corretta e resta com'è. Va corretta la riga d'interfaccia: con le ante a grata l'interno non è del tutto nascosto. Basta questa sola correzione, nessun blocco.

**Metodo e limiti.** Ho riaperto oggi [V16] (Ōsaka-fu Jinjachō, https://www.osaka-jinjacho.jp/katei_matsuri/taima_QA.html, copia archiviata del 17 dicembre 2026, sezione Q⑦). Lo strumento ha restituito come testuali le frasi riportate qui sotto. Base: verbale `kamidana-3d-v3-contenuti.md` (riga 3) e dossier `kamidana-3d-v3-contenuti.md` (D8, divergenza 9). Non ho eseguito il modello 3D: il fatto che le ante chiuse siano a grata e lascino intravedere l'ofuda lo prendo dalla descrizione dell'orchestratore. Lo sviluppo deve controllarlo sul modello (F1).

| # | Affermazione | Esito | Fonte di controllo | Correzione proposta |
| --- | --- | --- | --- | --- |
| 1 | «Per il Jinjachō di Osaka le porte del miyagata restano di norma chiuse» | corretta | [V16] 「それにならって、神棚の扉は普段は閉めて下さい。」 | — |
| 2 | «a Capodanno e in occasioni simili si possono aprire» | corretta | [V16] 「お正月などには扉を開けても良いと思います。」 (など = «e simili»; 良いと思います = «si possono», non «si aprono»). Il motivo dato dalla fonte: 「神社では、大事なお祭やお正月の時だけ神殿の扉を開けます。」 | — (il motivo si può omettere: la dicitura non lo contraddice) |
| 3 | «Qui puoi tenerle aperte per vedere l'interno: è una scelta del gioco.» | corretta | dossier, divergenza 9: «Nel gioco le porte sono un fatto di disegno» | — |
| 4 | Attribuzione a una sola fonte | corretta | dossier, divergenza 9: le altre fonti non ne parlano | — («Per il Jinjachō di Osaka» basta e non generalizza) |
| 5 | Lunghezza e forma | conforme | 194 caratteri spazi compresi (limite 220), forma descrittiva | — |
| 6 | Riga d'interfaccia: «Con le porte chiuse l'interno non si vede.» | errata | descrizione del modello v4: ante chiuse a grata, l'ofuda si intravede | «Con le porte chiuse l'interno si intravede appena dalla grata.» |
| 7 | Porte a grata (kōshi) e ferramenta in ottone, senza testo | compatibile | dossier, divergenza 9 (porte = scelta di disegno); verbale v3 | Nessuna dicitura. Nessun testo deve presentarle come forma tipica o documentata: nessuna fonte del dossier ne parla |

## Testi definitivi

- Dicitura: `Per il Jinjachō di Osaka le porte del miyagata restano di norma chiuse; a Capodanno e in occasioni simili si possono aprire. Qui puoi tenerle aperte per vedere l'interno: è una scelta del gioco.`
- Riga d'interfaccia: `Con le porte chiuse l'interno si intravede appena dalla grata.`

## Termini e traslitterazioni

- Jinjachō (神社庁): macron corretto. Per la città scrivo «Osaka», l'esonimo usato nei testi già approvati della v3. «Ōsaka» compare solo nel nome della fonte.
- «miyagata» (宮形) e «kōshi» (格子) non sono nel glossario. Proposta di aggiunta: `{"termine": "miyagata", "kanji": "宮形", "uso": "miyagata", "significato": "piccolo santuario in legno del kamidana che custodisce gli ofuda"}`. Per kōshi l'aggiunta va fatta solo se il termine entra nei testi: oggi non c'è.
- La parola 格子 non compare in [V16].

## Conformità alle regole del progetto

- Santuario/tempio: il testo non usa «tempio». Il motivo della fonte parla di santuari (神社): se un giorno va nel testo, va reso con «santuari».
- Nessuna generalizzazione del tipo «lo Shinto prescrive»: l'uso è attribuito a una fonte precisa, e ciò che è documentato è distinto dalla scelta del gioco.
- Kami/Yōkai, stereotipi, immagini AI: non si applicano a questo materiale.

## Note per lo sviluppo

- **F1** Prima di pubblicare la riga d'interfaccia, controllare sul modello che a porte chiuse l'ofuda si intraveda davvero dalla grata in tutti i miyagata che hanno il comando, compreso il tipo a una porta. Se un modello ha ante piene, per quel modello la riga va cambiata.
