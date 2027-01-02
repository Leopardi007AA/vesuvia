# VesuVIA — Parte del ruolo C: Simulatore, scenari, errori e limiti

*Bozza per la relazione (max 10 pagine di testo). I numeri seguenti sono sulla rete schematica dichiarata in `rete_schematica.py`, in attesa della rete reale di A e B (celle 1-16). Vanno sostituiti rieseguendo `vesuvia_scenari.py` e `vesuvia_avanzati.py` quando arrivano `rete.graphml` e `coordinate.csv`: i file si rigenerano da soli.*

## Il simulatore

Il simulatore fa correre le auto sulla rete stradale. Ogni strada è una coda.

Ogni arco ha tre numeri. Il primo è il tempo a strada libera. Il secondo è la capacità in auto/ora. Il terzo è lo spazio, cioè quante auto ferme ci stanno in fila a 7 metri l'una.

Le auto viaggiano in plotoni da 10. Il passo di tempo è 5 secondi.

Se la strada dopo è piena, la coda si allunga all'indietro. È il rigurgito.

Se la testa di una coda è bloccata per più di 15 minuti, il simulatore la fa passare comunque. Queste auto si contano come "forzati". La regola serve a evitare stalli circolari, in cui due code si bloccano a vicenda per sempre.

Nessuna auto esce prima del tempo a strada libera.

### Le partenze

Nello scenario "piano rispettato" le partenze sono distribuite in modo uniforme su 48 ore.

Nella "ressa" le partenze seguono una curva di Rayleigh con picco a 1,5 ore. Dopo 1,5 ore è partito il 39% delle auto. Dopo 3 ore è partito l'86%. Dopo 4,5 ore è partito il 99%.

### Le misure

T95 è l'ora in cui è fuori il 95% delle auto. T100 è l'ora dell'ultima auto. Il ritardo è la somma delle ore perse in coda da tutte le auto.

## Le verifiche

Ho verificato il simulatore su casi in cui la risposta si calcola a mano.

Il test principale ha due strade parallele da 1800 e 900 auto/ora. Le auto sono 2700. La teoria dice 1,03 ore. La simulazione dà 1,02 ore. L'errore è −0,9%.

Ho aggiunto altri quattro casi. Una strada sola da 1800 auto/ora. Due strade libere in serie. Due strade in serie con capacità diverse. Partenze uniformi su 48 ore.

Tutti i casi stanno sotto l'errore dell'1,5%. La scritta è "✔ Verifica superata".

| Caso | Teoria (h) | Simulazione (h) | Errore |
| --- | --- | --- | --- |
| Due strade parallele 1800 + 900 auto/ora | 1,028 | 1,018 | −0,9% |
| Una strada da 1800 auto/ora, 1800 auto | 1,175 | 1,176 | +0,1% |
| Due strade libere in serie, 10 auto | 3,500 | 3,503 | +0,1% |
| Serie 1800 + 900 auto/ora, 900 auto | 4,500 | 4,506 | +0,1% |
| Partenze uniformi su 48 h, 1800 auto | 49,750 | 49,622 | −0,3% |

## I limiti

Il limite fisico è il tempo più basso che qualsiasi programma di partenze può raggiungere. Con la rete schematica vale 3,8 ore. La portata massima è 11.267 auto/ora.

Il limite con le destinazioni del piano vale 4,7 ore. La portata è 9.000 auto/ora.

Nessuno scenario simulato può battere questi limiti. Se lo facesse, il simulatore avrebbe un errore.

## Gli scenari

| Scenario | T95 (h) | T100 (h) | Ritardo (h-auto) | Forzati |
| --- | --- | --- | --- | --- |
| 1 Piano rispettato | 45,8 | 48,2 | 409 | 0 |
| 2 Strade del piano, ressa | 8,9 | 10,1 | 69.118 | 0 |
| 3 Fai da te | 8,9 | 10,1 | 69.118 | 0 |
| 4 Navigatori, ressa | 6,9 | 9,3 | 37.051 | 0 |
| 5 VesuVIA-P | 9,3 | 11,0 | 39.589 | 0 |
| 6 VesuVIA-L | 9,5 | 11,0 | 71.467 | 0 |

Lo scenario 1 finisce a 48,2 ore. È vicino alle 48 ore del piano ufficiale.

Nella ressa le auto finiscono prima. Il T100 è 10,1 ore contro 48,2 ore. Il prezzo è il ritardo. Gli automobilisti perdono 69.118 ore-auto in coda, contro 409 ore-auto del piano rispettato.

I navigatori migliorano la ressa. Il T95 scende da 8,9 a 6,9 ore. Il ritardo quasi si dimezza.

VesuVIA-P non è il più veloce in questa rete schematica. Il suo vantaggio è il ritardo, molto più basso della ressa a parità di partenze disordinate. Il confronto onesto va fatto con la rete reale.

## Disciplina e picco

Se una quota della popolazione segue VesuVIA-P e il resto parte in ressa, il T95 migliora fino a metà quota. Con il 50% di disciplina il T95 è 5,6 ore. Con lo 0% è 8,9 ore.

Con il 100% di disciplina il T95 torna a 9,3 ore. Le partenze cadenzate allungano la coda di chi parte dopo. Il beneficio è soprattutto sul ritardo, che scende da 69.118 a 39.589 ore-auto.

Nel test del picco ho cambiato la rapidità della ressa. Con picco a 0,5 ore il ritardo è 112.312 ore-auto. Con picco a 6 ore il ritardo è 444 ore-auto, ma il T100 sale a 23,5 ore.

## Paradosso di Braess

Ho chiuso una strada alla volta e ho rieseguito lo scenario 2. Nessuna chiusura migliora il T95.

Il delta più piccolo è 0,0 minuti. Non c'è nessun candidato con delta negativo.

Il risultato negativo va scritto. In questa rete schematica il paradosso non compare.

L'esempio classico resta utile per il colloquio. Quattromila auto da S a F. Due strade S-A-F e S-B-F. Senza scorciatoie ognuno impiega 65 minuti. Con la scorciatoia A-B a 0 minuti tutti impiegano 80 minuti. Una strada in più peggiora tutti.

## Strade critiche

Ho chiuso ogni arco e ho ricalcolato il limite con le destinazioni del piano.

Due archi danno orizzonte infinito. Sono 2→G2 e 6→G3. Senza quei tratti, per qualcuno non esiste alternativa verso il proprio cancello. La lista va passata a B per il controllo su Street View.

Gli archi 1→G1, 3→G3 e 4→G3 allungano molto l'orizzonte. Sono i colli di bottiglia della rete schematica.

## Incertezza

Ho fatto 30 prove cambiando a caso auto, capacità e picco.

Il T95 ha mediana 9,1 ore. L'intervallo 5–95% va da 8,0 a 11,1 ore.

In tutte le prove la ressa resta molto più veloce del piano rispettato in T100. Il ritardo resta molto più alto.

## Errori e limiti

Le auto viaggiano in plotoni da 10. Il comportamento è semplificato.

Non ci sono incidenti. Non ci sono pedoni. Non ci sono bus.

Le capacità sono stimate. La regola dei 15 minuti può nascondere stalli veri.

I numeri di questa bozza sono sulla rete schematica. Vanno rifatti sulla rete reale di A e B prima della consegna.

Il livello di allerta del Vesuvio è verde. Questo studio non è un allarme. È uno stress test di pianificazione.
