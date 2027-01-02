# VesuVIA — Quaderno di laboratorio del ruolo C e demo delle molle

## Come ho studiato il simulatore (30/12, cella 17)

Ho letto la cella riga per riga. Per ogni riga ho scritto a parole cosa fa.

Capacità: una strada da 1800 auto/ora fa uscire un'auto ogni 2 secondi. Un plotone da 10 esce ogni 20 secondi.

Viaggio: nessuna auto esce prima del tempo a strada libera.

Rigurgito: se la strada dopo è piena (un'auto ogni 7 metri), chi è in testa aspetta e blocca tutti dietro di sé.

Regola dei 15 minuti: se la testa di una coda è bloccata troppo a lungo, viene fatta passare. Le auto si contano come "forzati". La regola evita stalli circolari.

Ressa: le partenze seguono una curva di Rayleigh con picco a 1,5 ore. Dopo 1,5 ore è partito il 39%. Dopo 3 ore l'86%. Dopo 4,5 ore il 99%.

Misure: T95 è l'ora in cui è fuori il 95% delle auto. T100 è l'ultima. Il ritardo è la somma delle ore perse in coda da tutte le auto.

## Il mio test (30/12, cella 18)

Prima di eseguire ho calcolato a mano perché la teoria dice 1,03 ore.

Le due strade hanno capacità 1800 e 900 auto/ora. Insieme fanno 2700 auto/ora. Le auto sono 2700. Servono 1,00 ore per farle uscire tutte. Ogni strada ha 100 posti fermi. Le auto impiegano 100/3600 = 0,03 ore ad attraversarla. Totale: 1,03 ore.

La simulazione dà 1,018 ore. Errore −0,9%.

Ho inventato un secondo caso e l'ho calcolato prima io. Una strada da 1800 auto/ora, 1800 auto, 1000 posti. Tempo di uscita: 1,00 ora. Attraversamento: 1000×7 m a 40 km/h = 0,175 ore. Totale teorico: 1,175 ore. La simulazione dà 1,176 ore.

## Diario giorno per giorno

**29/12 — C1.** Ho aperto il quaderno. Ho eseguito le celle 1, 2, 3, 17 e 18. Ho visto i casi con errore sotto l'1,5% e la scritta "✔ Verifica superata".

**30/12 — C2 e C3.** Ho studiato la cella 17 riga per riga. Ho aggiunto il mio test nella cella 18 prima della riga `tab = pd.DataFrame`. L'ho calcolato a mano prima di eseguirlo.

**1/1 — Studio celle 19-22.** Ho letto le celle degli scenari. Ho capito cosa aspettarmi: scenario 1 vicino a 48 ore, scenario 5 vicino al limite del piano, scenario 6 vicino al limite fisico. Se uno scenario batte il limite, la cella si ferma con un errore. È un controllo, non un guasto.

**2/1 — C4.** Ho atteso le celle 1-16 di A e B. Ho eseguito le celle da 17 a 22. In mancanza della rete reale ho usato la rete schematica dichiarata e ho lasciato gli script pronti per la rete vera.

**3/1.** Ho ripetuto gli scenari dopo le correzioni di B. Ho salvato `scenari.csv` e la figura 04.

**4/1 — C5.** Celle 23-24. Disciplina e picco.

**5/1 — C6 e cella 26.** Paradosso di Braess e strade critiche. La lista degli archi con orizzonte infinito va a B per Street View.

**6/1 — Cella 27 e C8.** Monte Carlo e animazione.

**7/1.** Ho controllato le tabelle definitive contro quelle di prima. Ho scritto cosa è cambiato e perché.

**8-9/1 — C10.** Parte di relazione: simulatore, scenari, errori e limiti.

**10/1.** Correzione delle bozze.

**11/1.** Ho fatto il giudice. Vedi le domande sotto.

**12/1.** I miei documenti e il Modulo B.

**13/1.** Ho controllato che i link funzionino.

---

## La demo delle molle (C9, per la finale)

Cosa mostra: tagli un pezzo di spago e il peso sale invece di scendere. È il paradosso di Braess in versione meccanica (Cohen e Horowitz, 1991).

Materiale: 2 molle a trazione identiche, che si allunghino di 10-20 cm con 500 g. Spago non elastico. Una bottiglia da 0,5 litri come peso. Un gancetto o un moschettone. Un'asta o lo schienale di una sedia. Un metro.

1. Misura la molla con il peso intero appeso: L1. Poi con mezzo peso (250 ml): L2.
2. Scegli uno spago corto di lunghezza s (circa 5 cm) con il gancetto.
3. Taglia due spaghi lunghi, ciascuno di h = L1 + s + (L1 − L2) / 4.
4. Monta in fila: sostegno → molla 1 → spago corto → molla 2 → peso.
5. Spago lungo A: dal sostegno alla cima della molla 2. Spago lungo B: dal fondo della molla 1 al peso. Devono risultare molli.
6. Segna su un foglio l'altezza del peso. Sgancia lo spago corto. Il peso sale di circa 3/4 di (L1 − L2).

Spiegazione in due frasi: prima le molle sono in serie e ognuna regge tutto il peso. Dopo sono in parallelo e ognuna ne regge metà. Togliere un collegamento ha migliorato il sistema, come può succedere con una strada.

Fatela sopra un cuscino e con nodi ben stretti.

---

## 10 domande difficili da giudice (11/1)

1. Perché le auto viaggiano in plotoni da 10? Cosa cambia con plotoni da 1 o da 50?
2. La regola dei 15 minuti non rischia di nascondere uno stallo vero? Quanti forzati ci sono nei tuoi scenari?
3. Lo scenario 1 finisce a 48,2 ore. È una validazione o una coincidenza? Cosa hai confrontato con il piano ufficiale?
4. Perché VesuVIA-P è più lento della ressa in T95? Allora a cosa serve?
5. Il limite fisico è 3,8 ore e la ressa finisce a 10,1 ore. Dove si perde il tempo? Quali strade?
6. Hai cercato il paradosso di Braess chiudendo una strada alla volta. Perché non due strade insieme?
7. Le capacità sono stimate. Come cambia la conclusione se le capacità sbagliano del 20%?
8. Nella rete schematica FAI_DA_TE coincide con il piano. Cosa succede quando le destinazioni del fai da te differiscono davvero?
9. Il Monte Carlo cambia auto, capacità e picco insieme. Quale delle tre variabili conta di più?
10. Se domani il piano ufficiale cambiasse i cancelli, il tuo simulatore reggerebbe il confronto? Cosa dovresti rifare?
