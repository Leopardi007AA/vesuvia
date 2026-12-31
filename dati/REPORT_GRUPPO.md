# VesuVIA — aggiornamento per il gruppo

**Data:** 31 dicembre 2026
**Esito:** verifiche online e test mirati completati; il notebook è pronto per ulteriori prove, ma non è ancora possibile dichiarare validata la simulazione end-to-end.

## Cosa è stato completato

- Le fonti ufficiali regionali confermano **21 cancelli nominali G01–G21**. G06 è diviso in due accessi direzionali (Nord/Sud), quindi la scheda ha **22 righe**: non è una discrepanza.
- È stata rivista la scheda `raccolta_coordinate_B.csv`, aggiungendo uno stato e una motivazione per ogni riga. I punti non dimostrati non vengono spacciati per coordinate verificate.
- La geografia dell’enclave di Pomigliano è stata corretta nel notebook: viene selezionata la sola componente separata che contiene il punto OSM di Masseria Cutinelli e sottratta dalle origini di Sant’Anastasia, evitando doppio conteggio. La geometria è OSM, non catastale.
- Sono stati registrati **10 itinerari Google Maps** per auto, con partenza futura impostata a lunedì 4 gennaio 2027 alle 03:00 Europe/Rome, tempi, intervalli, distanze, alternative e link riproducibili in `confronto_tempi.csv`. Sono stime previsionali, non misure sul campo; alcuni endpoint autostradali vengono risolti da Maps come indirizzi vicini.
- Il notebook è stato corretto per la componente enclave, le origini duplicate, CSV parziali, intervalli e assenza di candidati. I test automatici mirati sono passati nel virtualenv temporaneo.

## Cosa non è ancora verificato

- **Cancelli:** nessuno dei 22 accessi direzionali ha una coordinata di rampa convalidata. La DGR fornisce nome, arteria, direzione e comune, ma la tavola non fornisce coordinate puntuali; i nodi OSM omonimi non bastano. G11–G15 e G18 sono corridoi riconoscibili ma provvisori; le altre righe sono non risolte.
- **Uscite:** TANG ha riscontro per il nodo/asse dello svincolo Corso Malta (**40.8689872, 14.2687865**), non per la singola rampa. A3N, A3S, A30S, A1 e A16O restano candidati. A30N e A16E non sono risolte; NOLA è ambigua. A3S, A30S, A1 e A16O sono risolte da Google Maps a indirizzi o nodi che non provano l’endpoint di corsia richiesto.
- **Punti di controllo:** tutte le 11 coordinate restano vuote. Per rendere i tempi riproducibili serve una progressiva chilometrica o una regola esplicita per scegliere il punto campione sulla carreggiata; alcune descrizioni (“ultimo tratto”, raccordo SS268, exSS162dir Est) sono ambigue.
- **Campo:** nessuna rampa o posizione di controllo è stata verificata sul posto.
- **Simulazione:** il test mirato è verde, ma il notebook non è stato eseguito integralmente perché le coordinate mancanti non consentono di costruire input geografici validati.

## Attività richieste al gruppo

1. Ottenere dall’ente/gestore o da documentazione tecnica a scala adeguata il punto esatto e il senso di ciascun cancello, in particolare imbocco/rampa e non il centro del comune o il nodo generico dello svincolo.
2. Decidere e documentare la progressiva o la regola di campionamento dei punti di controllo; chiarire i segmenti e i sensi ambigui. Verificare che i punti cadano sulla carreggiata corretta.
3. Fare un controllo sul campo o una doppia verifica indipendente delle coordinate candidate e di TANG; aggiornare lo stato in scheda soltanto dopo il riscontro.
4. Dopo aver completato gli input, rieseguire il notebook dall’inizio in Colab e controllare gli output geografici, i risultati e gli eventuali errori. Conservare il log dell’esecuzione.
5. Confrontare e riconciliare i notebook Colab già presenti su Drive (`VesuVIA_quaderno.ipynb` e `Copia di VesuVIA_A`), che non sono stati sovrascritti in questa revisione.

## Fonti essenziali

- Regione Campania, DGR 8/2017, [Allegato 2 — elenco dei cancelli](https://burc.regione.campania.it/eBurcWeb/directServlet?DOCUMENT_ID=102509&ATTACH_ID=151919), [Allegato 3 — tavola cartografica](https://burc.regione.campania.it/eBurcWeb/directServlet?DOCUMENT_ID=102509&ATTACH_ID=151920), [Allegato 4 — analisi trasportistica](https://burc.regione.campania.it/eBurcWeb/directServlet?DOCUMENT_ID=102509&ATTACH_ID=151921).
- Dipartimento della Protezione Civile, [Piano nazionale Vesuvio](https://rischi.protezionecivile.gov.it/en/pagina-base/piano-nazionale-di-protezione-civile-il-rischio-vulcanico-al-vesuvio/).
- Google Maps, modalità auto, [itinerari](https://www.google.com/maps/) e [guida alla partenza programmata](https://support.google.com/maps/answer/144339?hl=it). I tempi sono stime future.
- OpenStreetMap, usato come riscontro cartografico secondario; le geometrie non sostituiscono verifica catastale, autorizzativa o sul posto.

Il dettaglio riga-per-riga e le note metodologiche sono in `dati/FONTI.md` e nelle colonne `stato_verifica`/`nota_verifica` della scheda coordinate.
