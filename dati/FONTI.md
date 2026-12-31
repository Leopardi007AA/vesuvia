# Fonti e stato dei dati VesuVIA

Verifica dei materiali aggiornata il 31 dicembre 2026. Il CSV comunale contiene dati aggiornati per i 22 comuni interi; le tre righe parziali restano vuote. Sono stati raccolti dieci tempi Google Maps e annotate le coordinate candidate, ma le rampe e i punti di controllo non sono validati sul campo né costituiscono input geografici definitivi.

## Fonti ufficiali dei dati comunali

- **Residenti:** ISTAT, *Popolazione residente per età, sesso e stato civile al 1° gennaio 2025*. Portale: [demo.istat.it](https://demo.istat.it/app/?l=it&a=2025&i=POS); archivio comunale: [POSAS_2025_it_Comuni.zip](https://demo.istat.it/data/posas/POSAS_2025_it_Comuni.zip). Per ogni comune è stata usata la riga con codice età `999` e la colonna `Totale`.
- **Autovetture:** ACI, *Autoritratto 2025 — parco veicolare*, foglio `45 Comune categoria`, colonna `AUTOVETTURE` (dato al 31/12/2025). [Pagina Autoritratto](https://aci.gov.it/attivita-e-progetti/studi-e-ricerche/autoritratto/); [archivio ACI 2025](https://aci.gov.it/app/uploads/2026/06/Autoritratto2025_Parco_veicolare.zip).
- **Perimetro e righe parziali:** struttura dei 25 record e distinzione fra comuni interi e parziali basate sui materiali di progetto e sulla [D.G.R. Campania n. 8 del 17/01/2017](https://www.protezionecivile.gov.it/static/6771cbe662a1a3928f24be526c5b9b1f/delibera_giunta_campania_8_17gennaio2017.pdf).

## Controlli effettuati

- I valori di `residenti` e `auto` per tutti i 22 comuni valorizzati in `dati_aggiornati.csv` coincidono con le corrispondenti righe ISTAT e ACI ufficiali.
- L'abbinamento ACI è stato controllato anche per provincia: Scafati è in provincia di Salerno; gli altri 21 comuni interi del dataset sono in provincia di Napoli.
- Le righe Napoli (parziale), Nola (Piazzolla) e Pomigliano (enclave) sono lasciate vuote: non vanno interpretate come zero né sostituite automaticamente con il totale comunale.
- La somma dei 22 comuni interi non è il totale della zona rossa: i confini dello studio comprendono anche porzioni di comuni.

## Materiali di lavoro ancora incompleti

- `raccolta_coordinate_B.csv` contiene 22 righe direzionali di gate, 9 uscite e 11 punti di controllo. Le fonti ufficiali elencano 21 cancelli nominali: G06 è rappresentato da due righe direzionali, quindi non c'è una discrepanza. La scheda ora riporta stato e nota per ogni riga; lat/lon dei gate e dei controlli restano vuote. Le coordinate delle uscite che hanno un riscontro cartografico sono esplicitamente marcate come candidate, mentre TANG è confermata solo come nodo/asse Corso Malta, non come singola rampa.
- `confronto_tempi.csv` contiene dieci confronti Google Maps, con coordinate origine/destinazione, stime, intervalli, distanze, alternative, data/ora, fuso, URL e fonte. La partenza impostata è lunedì 4 gennaio 2027 alle 03:00 Europe/Rome (02:00 UTC): si tratta di previsioni future, non di misure sul campo. Alcuni endpoint autostradali vengono risolti da Maps come indirizzi vicini.
- Il file Drive `coordinate.csv` contiene solo un'intestazione ed è stato escluso dalla sincronizzazione.
- `rete.graphml` non è stato copiato: è un file grande e rigenerabile dal notebook/da OpenStreetMap.

## Cancelli, uscite e punti di controllo

La fonte primaria è la [D.G.R. Campania n. 8/2017](https://protezionecivile-geniocivile.regione.campania.it/pianificazione-di-emergenza-per-il-rischio-vulcanico-zona-rossa-vesuvio-approvazione-delle-aree-di-incontro-per-il-trasporto-assistito-e-dei-relativi-cancelli-di-accesso-alla-viabilita-di-allontanamento-principale), in particolare [Allegato 2 — elenco dei cancelli](https://burc.regione.campania.it/eBurcWeb/directServlet?DOCUMENT_ID=102509&ATTACH_ID=151919), [Allegato 3 — tavola cartografica](https://burc.regione.campania.it/eBurcWeb/directServlet?DOCUMENT_ID=102509&ATTACH_ID=151920) e [Allegato 4 — analisi trasportistica ACaMIR](https://burc.regione.campania.it/eBurcWeb/directServlet?DOCUMENT_ID=102509&ATTACH_ID=151921). Il [Piano nazionale DPC per il Vesuvio](https://rischi.protezionecivile.gov.it/en/pagina-base/piano-nazionale-di-protezione-civile-il-rischio-vulcanico-al-vesuvio/) e l’avviso del Comune di Pomigliano che identifica Masseria Cutinelli sono usati per contestualizzare l’enclave.

La verifica delle fonti conferma 21 cancelli nominali G01–G21. G06, “Torre A. Nord”, ha due direzioni, perciò la scheda contiene 22 accessi direzionali. Nessuno dei 22 punti d’accesso ha coordinate puntuali convalidate: gli allegati ufficiali indicano codice/nome, arteria, direzione e comuni, ma la tavola non riporta coordinate di rampe. I nodi OSM omonimi sono solo riscontri secondari e non provano quale rampa sia il gate. G11–G15 e G18 sono classificati PROVVISORI; gli altri accessi sono NON RISOLTI. Coordinate lasciate vuote.

Per le nove uscite, A3N, A3S, A30S, A1 e A16O sono CANDIDATI cartografici, non rampe confermate. TANG (40.8689872, 14.2687865) è supportata come nodo/asse dello svincolo Corso Malta dal rapporto ACaMIR e da OSM, ma non è stata identificata la singola rampa d’ingresso. A30N e A16E sono NON RISOLTE; NOLA è AMBIGUA. La scheda distingue questi stati e non marca nessuna rampa come verificata.

Per gli 11 punti di controllo, tutte le coordinate restano vuote. Otto descrizioni identificano un corridoio ma mancano progressiva o regola per scegliere il punto di misura; tre sono anche ambigue quanto a senso/segmento: SS268 raccordo, exSS162 raccordo “ultimo tratto” ed exSS162dir Est. OSM è stato consultato tramite un estratto di nodi `motorway_junction` aggiornato al 31/12/2026 11:42:31 UTC; non contiene geometrie di carreggiata o punti di campionamento.

## Enclave di Pomigliano e collaudo notebook

Il notebook seleziona, nella relazione OSM del Comune di Pomigliano (R40865), la componente separata che contiene il punto OSM di Cutinelli (40.8908434, 14.3932324). La componente misura circa l’1,62% dell’area geometrica della relazione ed è l’unica componente staccata sotto il 20% che contiene il punto. Viene sottratta anche alle origini di Sant’Anastasia per evitare conteggi duplicati. La geometria deriva da OSM e non sostituisce una delimitazione catastale o amministrativa certificata.

I test mirati sono stati eseguiti nel virtualenv temporaneo `/tmp/vesuvia-venv` e hanno superato parsing JSON/nbformat e sintassi Python, controllo delle dieci righe/intervalli del CSV tempi, selezione della componente enclave, assenza di origini duplicate in un fixture, gestione di CSV parziali/intervalli/tempi zero/colonne mancanti e caso senza candidati. La simulazione end-to-end non è stata eseguita perché mancano coordinate geografiche puntuali validate.

## Limiti interpretativi

I conteggi di residenti e veicoli sono dati comunali aggregati, non misure precise della popolazione o del parco veicolare entro il perimetro evacuabile; i veicoli registrati non sono necessariamente tutti disponibili per l'evacuazione. Restano da verificare le assunzioni e i punti tecnici del notebook descritti nel README prima di presentare qualsiasi simulazione come risultato valido.
