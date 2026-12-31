# VesuVIA
**Stress test del piano di allontanamento del Vesuvio** · progetto per "I giovani e le scienze 2027" (FAST)

> Studio scolastico di ricerca. Non sostituisce il piano ufficiale di protezione civile.

## Domanda
Il piano prevede 375.442 auto e 48 ore per partire. Cosa succede se le partenze non sono distribuite, se il tempo è meno o se una strada si blocca?

## Cosa contiene
- `quaderno/VesuVIA_quaderno.ipynb`: limiti matematici (programmazione lineare), simulatore a code, scenari, strade critiche, mappa e animazione
- `dati/`: fonti e file compilati dalla squadra
- `risultati/` e `figure/`: esiti delle esecuzioni
- `quaderno_di_laboratorio.md`: il diario del lavoro

## Come si esegue
1. Apri il quaderno con Google Colab.
2. Compila le coordinate (cella 5).
3. Esegui le celle in ordine. Seme casuale: 2027.

## Squadra
A: [nome] · B: [nome] · C: [nome] · Docente di riferimento: [nome]

## Uso dell'intelligenza artificiale
L'idea del progetto, il piano di lavoro e il codice di partenza sono stati preparati con un assistente di IA (Claude, Anthropic). Contributi della squadra: [scrivere solo ciò che è stato davvero fatto].

## English summary
A school research project that stress-tests the official Vesuvius evacuation plan with lower bounds from linear programming and a queue-based traffic simulator. It does not replace the official plan.

## Licenze
Codice: MIT. Dati stradali: © OpenStreetMap contributors (ODbL). Dati del piano: Regione Campania, D.G.R. n. 8/2017.

## Stato dei materiali (31 dicembre 2026)
I 22 comuni interi nel file `dati/dati_aggiornati.csv` sono stati verificati con i dati ufficiali ISTAT 2025 e ACI 2025. Napoli (parziale), Nola/Piazzolla e Pomigliano (enclave) restano vuoti; il totale dei comuni interi non rappresenta il totale della zona rossa. Metodo e avvertenze sono in `dati/FONTI.md`.

Le fonti ufficiali elencano 21 cancelli nominali G01–G21. G06 compare in due direzioni, quindi la scheda di localizzazione contiene 22 accessi direzionali. La distinzione è ora esplicitata nei materiali.

Il notebook ricerca l’enclave di Pomigliano come la componente separata della geometria comunale che contiene Cutinelli, nel territorio di Sant’Anastasia. La sottrae anche dalle origini di Sant’Anastasia per evitare di contare due volte gli stessi nodi. Il perimetro proviene da OpenStreetMap e non sostituisce una verifica catastale.

`dati/confronto_tempi.csv` contiene dieci confronti Google Maps, con coordinate riproducibili, stime a intervallo, alternative e data/ora di partenza. Sono previsioni future per lunedì 4 gennaio 2027 alle 03:00 CET, non misure sul campo. Alcuni endpoint autostradali restano candidati o ambigui; Maps può risolverli come indirizzi locali vicini.

`dati/raccolta_coordinate_B.csv` riporta ora stato e nota per ogni gate, uscita e controllo. I cancelli e i controlli senza punto puntuale validato hanno lat/lon vuote; le uscite candidate sono esplicitamente marcate. TANG è supportata come nodo/asse Corso Malta, non come singola rampa verificata. Il report per il gruppo è in `dati/REPORT_GRUPPO.md`.

I test automatici mirati su struttura del notebook, geometria Cutinelli, duplicazione delle origini, CSV parziali/intervalli e caso senza candidati sono passati in un virtualenv temporaneo. L’esecuzione completa della simulazione resta subordinata alla convalida geografica.

Il notebook pulito del repository non è stato sostituito dalle copie Colab già presenti. Prima di presentare risultati, il gruppo deve completare le verifiche geografiche e poi eseguire il quaderno in Colab con tutti i punti effettivi.
