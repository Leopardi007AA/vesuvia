# Fonti e stato dei dati VesuVIA

Verifica dei file Drive completata il 31 dicembre 2026. Il CSV comunale contiene dati aggiornati per i 22 comuni interi; le tre righe parziali restano vuote. Le coordinate e i tempi Google Maps sono invece ancora da raccogliere e verificare: i rispettivi CSV sono solo fogli di lavoro e non costituiscono input pronti né risultati.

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

- `raccolta_coordinate_B.csv` è una bozza Drive con 22 cancelli, 9 uscite e 11 punti di controllo. Tutte le coordinate sono vuote e lo stato è `NO`: non usarla come input eseguibile. Il numero di cancelli (22) non coincide con i 21 dichiarati nella guida; il gruppo deve verificare l'elenco di riferimento e risolvere la discrepanza prima di compilare/importare le coordinate.
- `confronto_tempi.csv` è il template Drive dei 10 tragitti: i campi coordinate e `google_min` non sono compilati; `03:00` è l'orario indicato nel modello, non una misura raccolta. Compilare e documentare le misure manualmente.
- Il file Drive `coordinate.csv` contiene solo un'intestazione ed è stato escluso dalla sincronizzazione.
- `rete.graphml` non è stato copiato: è un file grande e rigenerabile dal notebook/da OpenStreetMap.

## Limiti interpretativi

I conteggi di residenti e veicoli sono dati comunali aggregati, non misure precise della popolazione o del parco veicolare entro il perimetro evacuabile; i veicoli registrati non sono necessariamente tutti disponibili per l'evacuazione. Restano da verificare le assunzioni e i punti tecnici del notebook descritti nel README prima di presentare qualsiasi simulazione come risultato valido.
