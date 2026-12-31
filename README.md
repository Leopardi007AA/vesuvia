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

Le coordinate in `dati/raccolta_coordinate_B.csv` sono tutte vuote e non verificate; il file è solo una scheda di raccolta. Contiene 22 cancelli, mentre la guida ne dichiara 21: chiarire l'elenco prima di compilare i punti. `dati/confronto_tempi.csv` è un modello per 10 tragitti, senza coordinate né tempi Google Maps raccolti. Nessuno dei due file è pronto per alimentare o validare una simulazione.

Prima di eseguire e presentare i risultati, completare le coordinate verificate, risolvere la discordanza dei cancelli e controllare le assunzioni/gestione dei dati mancanti nel notebook. In particolare, l'enclave di Pomigliano e alcuni comportamenti del simulatore richiedono revisione; consultare `dati/FONTI.md` e il codice prima di interpretare gli output. Il notebook pulito esistente non è stato sostituito con la copia Colab contenente output.
