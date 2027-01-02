# VesuVIA — Ruolo C: indice dei file in Drive

Cartella Drive: **VesuVIA** (`1hvsaZkrJRqVhDBiRoUH6LS_os_OzDSCD`). Questa cartella `C_simulazioni` contiene la parte del ruolo C (simulatore, scenari, paradosso, demo per lo stand), come da Guida C.

## File in questa cartella

| File | Contenuto |
| --- | --- |
| `relazione_parte_C` (Google Doc) | Parte di relazione C10: simulatore, verifiche, scenari, disciplina, picco, Braess, strade critiche, Monte Carlo, errori e limiti. |
| `quaderno_di_laboratorio_C` (Google Doc) | Studio cella 17, test personale C3, diario giorno per giorno 29/12–13/1, demo delle molle C9, 10 domande da giudice (11/1). |
| `VesuVIA_C_tabelle` (Google Sheet) | Fogli: verifiche, limiti, scenari, cella23_disciplina, cella24_picco, cella25_braess, cella26_strade_critiche, cella27_montecarlo. |
| `verifica_reale.csv` | Cella 18 del quaderno vero eseguita qui: errori −0,37%, −0,34%, −0,68%, 0,00% → ✔ Verifica superata. |
| `limiti_reali.csv` | Limite fisico sulla rete OSM vera con 6 uscite candidate: orizzonte infinito (1 origine approssimata irraggiungibile). Vedi nota sotto. |
| `origini_approssimate.csv` | Come è stata approssimata ogni origine comunale (18/25 risolte, 304.577 auto su 375.442). |
| `figura04_scenari.png` | Grafico dei 6 scenari (rete schematica dichiarata, in attesa dei cancelli validati). |
| `grafico_cella23_disciplina.png` | Cella 23: T95/T100 in funzione della quota che segue VesuVIA-P. |
| `grafico_cella24_picco.png` | Cella 24: ressa con picco più rapido o più lento. |
| `fotogrammi_confronto.png` | Fai da te contro VesuVIA-P alla stessa ora (per la relazione). |
| `animazione.gif` | Animazione per lo stand (cella 30): fai da te a sinistra, VesuVIA-P a destra, rosso = strada piena. |
| `vesuvia_core.py` | Nucleo del simulatore ricostruito dalle specifiche della guida (code, rigurgito, regola dei 15 minuti, Rayleigh, limite LP). |
| `rete_schematica.py` | Rete schematica dichiarata usata finché mancano i cancelli validati. NON sono dati ufficiali. |
| `vesuvia_scenari.py` | Esegue limiti + 6 scenari e salva `scenari.csv`, `limiti.csv`, figura 04. Se trova `dati_reali/rete.graphml` usa la rete vera. |
| `vesuvia_avanzati.py` | Celle 23-27: disciplina, picco, Braess, strade critiche, Monte Carlo. |
| `vesuvia_animazione.py` | Cella 30: GIF, fotogrammi e grafici 23-24. |
| `esegui_reale.py` | Esegue cella 18 reale e limite fisico sulla rete OSM vera di Drive. |
| `scenari.csv`, `limiti.csv`, `cella23_disciplina.csv`, `cella24_picco.csv`, `cella25_braess.csv`, `cella26_strade_critiche.csv`, `cella27_montecarlo.csv`, `verifiche.csv` | Tabelle grezze (rete schematica) — le stesse del Google Sheet. |

## Esiti principali (rete schematica dichiarata)

- Piano rispettato: T95 45,8 h, T100 48,2 h (vicino alle 48 h ufficiali).
- Ressa sulle strade del piano: T95 8,9 h, T100 10,1 h, ritardo 69.118 auto·h.
- Navigatori: T95 6,9 h. VesuVIA-P: T95 9,3 h, ritardo 39.589 auto·h.
- Limiti: fisico 3,8 h (11.267 auto/ora), destinazioni del piano 4,7 h (9.000 auto/ora).
- Disciplina (cella 23): con il 50% che segue VesuVIA-P, T95 = 5,6 h.
- Braess (cella 25): nessun candidato con delta negativo. Risultato negativo scritto.
- Monte Carlo (cella 27): mediana T95 9,1 h, intervallo 5–95% [8,0; 11,1] h.

## Esiti sulla rete vera (Drive)

- **Verifica cella 18 superata** con il simulatore vero del quaderno.
- Rete OSM vera: 7.603 nodi, 14.731 archi. Domanda ufficiale: 375.442 auto (25 comuni).
- Limite fisico con le 6 uscite candidate di B: **infinito**, perché 1 origine approssimata non raggiunge nessuna delle 6 uscite. Non è un risultato del piano: è il segnale che le origini approssimate e le uscite candidate vanno sostituite con quelle validate.

## Blocchi aperti (perché gli scenari ufficiali non sono ancora chiusi)

Da `REPORT_GRUPPO.md` e `raccolta_coordinate_B.csv` di B:

- **Cancelli G01–G21:** nessuna coordinata di rampa validata (22 accessi direzionali con G06 diviso).
- **Uscite:** A3N, A3S, A30S, A1, A16O sono candidate; TANG è confermata come nodo ma non come rampa; A30N e A16E non risolte; NOLA ambigua.
- **Punti di controllo:** 11/11 vuoti.
- **Campo:** nessuna verifica sul posto ancora fatta.

Appena B valida cancelli e uscite, si rieseguono `vesuvia_scenari.py` e `vesuvia_avanzati.py` puntando a `dati_reali/` (oppure le celle 17-30 del quaderno in Colab) e si aggiornano tabelle, figura 04 e relazione. Non cambiare PICCO o parametri per ottenere numeri più belli: le variazioni si studiano nelle celle 24 e 27 e si riportano tutte.

## Avvertenze

Il livello di allerta del Vesuvio è verde. Questo è uno stress test di pianificazione, non un allarme e non sostituisce il piano ufficiale. Sulle mappe: © OpenStreetMap contributors.
