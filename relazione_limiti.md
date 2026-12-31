# VesuVIA — Limiti inferiori del tempo di allontanamento

## 1. Introduzione

Il piano di allontanamento della zona rossa del Vesuvio riguarda i territori di 25 comuni e combina partenze autonome con il trasporto assistito. La relazione trasportistica regionale del 2016 assume 672.517 residenti e 375.442 autovetture, sulla base rispettivamente di dati ISTAT 2011 e MCTC 2012; contempla 12 ore iniziali per organizzare strutture e servizi, 48 ore per l’allontanamento e 12 ore di margine, entro l’orizzonte complessivo di 72 ore [4, 5]. Questi numeri descrivono le ipotesi del piano, non una misura della domanda oggi presente nella zona rossa.

Questo contributo formalizza il metodo dei limiti inferiori implementato nel quaderno VesuVIA. La domanda è: quale tempo minimo non può essere superato verso il basso, qualunque sia il programma di partenza o la scelta dei percorsi, date le capacità attribuite alla rete? Il risultato è un limite teorico ottimistico: non predice da solo la durata effettiva dell’evacuazione e non sostituisce né la verifica degli input geografici né una simulazione dinamica del traffico.

Il quaderno distingue tre gradi di libertà: (i) percorsi del piano fissati; (ii) destinazioni/cancelli assegnati ma percorsi interni liberamente ottimizzabili; (iii) instradamento completamente libero verso una qualsiasi uscita modellata. Il confronto misura quanto le assegnazioni e i vincoli di instradamento restringano la prestazione teorica. In questa fase sono stati eseguiti i blocchi numerati #1, #2, #3 e #13; non sono stati eseguiti i blocchi geografici e di rete che richiedono coordinate convalidate. Di conseguenza, il risultato numerico riportato qui è quello dell’esempio didattico della cella #13, non una stima del tempo di evacuazione del Vesuvio [6].

## 2. Stato dell’arte

I modelli di evacuazione sono comunemente distinti in approcci macroscopici e microscopici. I primi rappresentano la rete e i flussi aggregati; consentono di ottimizzare l’uso delle capacità e sono adatti a ricavare limiti inferiori, ma non descrivono il comportamento individuale. I secondi simulano persone o veicoli e le loro interazioni, e possono rappresentare code e dinamiche locali, ma in genere non forniscono la stessa garanzia di ottimalità. Hamacher e Tjandra passano in rassegna flussi dinamici, quickest-flow, tempi di percorrenza dipendenti dalla densità e simulazioni microscopiche, sottolineando la complementarità di queste famiglie [1].

Un flusso statico assegna a ogni arco un tasso costante soggetto a capacità e conservazione. Un flusso dinamico aggiunge tassi variabili nel tempo e tempi di transito: l’effetto di una decisione a monte si manifesta più tardi nei nodi a valle. Skutella descrive questa differenza e i modelli di massimo flusso nel tempo, earliest-arrival e quickest flow [2]. Un LP statico può dunque semplificare l’analisi dei limiti, ma omette esplicitamente l’ordine temporale delle partenze, i tempi di percorrenza e l’evoluzione delle code.

Un riferimento diretto per la combinazione di questi strumenti è l’approccio “sandwich” di Hamacher, Heller, Klein, Köster e Ruzika: il limite inferiore è calcolato tramite un quickest flow dinamico, mentre il limite superiore è ottenuto da una simulazione ad automi cellulari; la coerenza tra modello macroscopico e microscopico è verificata con un caso applicativo [3]. Il metodo VesuVIA segue la stessa logica generale di confronto fra un vincolo matematico ottimistico e una simulazione, pur usando qui un LP statico più semplice per il limite teorico e un simulatore a code separato nel quaderno.

Nel caso vesuviano, la relazione ACaMIR costituisce il riferimento operativo per le ipotesi di domanda, gli accessi alla viabilità primaria e i flussi di progetto: riporta 21 cancelli nominali, una ripartizione comunale fra direttrici e capacità stradali considerate congrue per l’analisi [4]. Il piano mira all’allontanamento entro 72 ore, con le 48 ore centrali riservate allo spostamento e fasce di preparazione e margine. Il presente LP non riproduce integralmente quel piano: opera sulla rete e sui parametri definiti nel notebook e va interpretato alla luce delle incertezze documentate per coordinate, capacità e domanda [4–6].

## 3. Metodo per i limiti inferiori

### 3.1 Notazione e teorema

Si rappresenta la viabilità come un grafo diretto \(G=(V,E)\). Per ogni arco \(e\), \(c_e\) è la capacità in auto/ora. Per ogni origine \(i\), \(q_i\) è il numero di auto da evacuare. Le uscite sono nodi di assorbimento. Si assume, per il teorema del quaderno, che tutte le auto considerate partano dall’istante iniziale, che le capacità siano costanti e che un piano fattibile porti tutte le auto a un’uscita entro il tempo \(T\).

Se un piano evacua tutte le auto entro \(T\), si consideri su ciascun arco il flusso totale transitato e lo si divida per \(T\). La media così ottenuta non supera la capacità \(c_e\); dopo aver aggregato nel tempo, conserva il bilancio ai nodi intermedi e trasporta da ogni origine un tasso medio \(q_i/T\) verso le uscite. Ponendo \(\lambda=1/T\), questo è un flusso statico ammissibile che serve simultaneamente \(\lambda q_i\) da ogni origine. Se \(\lambda^*\) è il massimo tasso comune ammissibile, allora \(1/T\leq\lambda^*\), e quindi

\[
T\;\geq\;\frac{1}{\lambda^*}.
\]

La relazione è un limite inferiore: il flusso statico può distribuire i tassi sugli archi senza modellare i tempi di viaggio e la congestione nel tempo. Se il problema statico è infeasible per qualsiasi \(\lambda>0\), il modello indica che, con quella rete e quelle uscite, non esiste un instradamento in grado di servire tutte le origini.

Con percorsi fissati, una seconda disuguaglianza segue direttamente dalla capacità di ogni arco. Se \(L_e\) è il numero totale di auto che devono percorrere l’arco \(e\), servono almeno \(L_e/c_e\) ore per smaltirle; inoltre ogni auto deve completare il proprio tempo di viaggio a strada libera. Ne consegue

\[
T\;\geq\;\max\left\{\max_{e\in E}\frac{L_e}{c_e},\;\max_{p\in\mathcal{P}}\sum_{e\in p}t_e\right\},
\]

dove \(t_e\) è il tempo di percorrenza libera dell’arco e \(\mathcal{P}\) l’insieme dei percorsi usati. Il massimo dei due termini è ancora un limite inferiore, non una garanzia che un programma orario raggiunga quel tempo [1, 2, 6].

### 3.2 Formulazione LP

Per la versione con instradamento libero, si introduce \(x_e\geq 0\), il tasso statico sull’arco \(e\), e \(\lambda\geq 0\), il fattore comune applicato alle domande d’origine. Il problema è

\[
\begin{aligned}
\max\quad & \lambda\\
\text{s.t.}\quad & 0\leq x_e\leq c_e && e\in E,\\
& \text{bilancio di flusso: le origini } i \text{ immettono } \lambda q_i,\\
& \text{i nodi intermedi conservano il flusso e le uscite lo assorbono.}
\end{aligned}
\]

La forma implementata usa una matrice d’incidenza: per ogni nodo, la somma dei flussi uscenti meno quella dei flussi entranti è uguale alla fornitura \(\lambda q_i\) all’origine, meno l’assorbimento assegnato a un nodo d’uscita. Il solver `scipy.optimize.linprog` massimizza \(\lambda\), con vincoli di capacità per arco. Poiché \(q_i\) è in auto e \(c_e\) in auto/ora, \(\lambda\) ha unità \(h^{-1}\) e \(1/\lambda\) è espresso in ore [6].

Nella variante con destinazioni assegnate, la cella #13 costruisce un flusso multi-merce: ciascun gruppo conserva la propria uscita prevista e tutti i flussi condividono la capacità dell’arco. Questa variante restringe l’insieme delle soluzioni rispetto al caso completamente libero e non può migliorare il tempo minimo. Per i percorsi già fissati, il carico su ciascun arco è invece determinato dalla somma delle domande che lo attraversano; il rapporto carico/capacità individua il collo di bottiglia, cui si confronta il tempo di viaggio più lungo [6].

### 3.3 Esempio eseguito e interpretazione

Nella cella #13 il grafo didattico ha due origini, ciascuna con 3.000 auto, e una sola uscita. La domanda complessiva è quindi 6.000 auto. Gli archi verso l’uscita offrono 1.500 e 500 auto/ora, per una capacità aggregata terminale di 2.000 auto/ora; i due archi a monte hanno capacità di 2.000 auto/ora ciascuno. Il taglio di uscita impone quindi \(T\geq 6.000/2.000=3\) ore. Il solver trova \(\lambda^*=1/3\ h^{-1}\), dunque \(1/\lambda^*=3,00\) ore, e l’asserzione automatica della cella passa. La sensibilità stampata è circa 9 minuti risparmiati per ogni incremento di 100 auto/ora su ciascuno dei due archi d’uscita nel punto di soluzione; sugli archi a monte l’incremento marginale è nullo, perché non sono il collo di bottiglia in questo esempio. È una sensibilità locale del LP, non una raccomandazione infrastrutturale [6].

### 3.4 Ambito, verifiche e limiti

Le celle #1–#3 e #13 sono state eseguite nello stesso namespace Python in un ambiente temporaneo. La cella #2 ha rilevato che Google Drive non era collegato e ha usato una cartella locale temporanea; non sono stati caricati né sincronizzati dati geografici. Le celle #1–#3 preparano dipendenze, ambiente e classe della rete; la #13 definisce l’LP e supera il test dell’esempio. Nel notebook sono stati registrati gli output soltanto per queste celle [6].

Non si può trasferire il valore di 3 ore all’evacuazione vesuviana: si tratta di un piccolo esempio artificiale. Per calcolare i limiti sul caso reale occorre eseguire le successive celle di costruzione della rete e della domanda, dopo aver risolto le coordinate dei cancelli, delle uscite e dei punti di controllo. Il riepilogo dei dati di progetto segnala che tali coordinate puntuali non sono ancora convalidate; pertanto né il limite del piano né i due LP sulla rete geografica sono qui presentati come risultati numerici [6, 7].

Anche con input completi, il limite inferiore non rappresenta un tempo operativo atteso. Il modello omette le partenze distribuite, la dinamica delle code, i tempi di transito nel calcolo dell’LP, l’interazione fra code e blocchi, gli incidenti, gli errori nelle capacità e le variazioni della domanda. Tali fenomeni vanno trattati separatamente con analisi di sensibilità e simulazione; il confronto “sandwich” è utile proprio perché un limite ottimistico e una simulazione rispondono a domande diverse [1–3]. I valori di popolazione e auto della relazione regionale sono aggregati e storici, e non equivalgono alla domanda veicolare effettivamente presente nell’area [4, 7].

## Riferimenti

[1] Hamacher, H. W., & Tjandra, S. A. (2001). *Mathematical Modelling of Evacuation Problems: A State of Art*. Berichte des Fraunhofer ITWM, n. 24. [PDF, Fraunhofer ITWM](https://d-nb.info/1027386792/34).

[2] Skutella, M. (2009). An Introduction to Network Flows over Time. In W. Cook, L. Lovász, & J. Vygen (a cura di), *Research Trends in Combinatorial Optimization* (pp. 451–482). Springer, Berlin–Heidelberg. [https://doi.org/10.1007/978-3-540-76796-1_21](https://doi.org/10.1007/978-3-540-76796-1_21).

[3] Hamacher, H., Heller, S., Klein, W., Köster, G., & Ruzika, S. (2011). A Sandwich Approach for Evacuation Time Bounds. In R. Peacock, E. D. Kuligowski, & J. D. Averill (a cura di), *Pedestrian and Evacuation Dynamics* (pp. 503–513). Springer, Boston. [https://doi.org/10.1007/978-1-4419-9725-8_45](https://doi.org/10.1007/978-1-4419-9725-8_45).

[4] Regione Campania / ACaMIR. (2016, dicembre). *Sintesi delle analisi trasportistiche sottese al Piano di Allontanamento della popolazione dalla Zona Rossa dell’area vesuviana*, Allegato 4 alla D.G.R. Campania n. 8 del 17 gennaio 2017. [Documento BURC](https://burc.regione.campania.it/eBurcWeb/directServlet?DOCUMENT_ID=102509&ATTACH_ID=151921).

[5] Dipartimento della Protezione Civile. *Piano nazionale di protezione civile per il rischio vulcanico al Vesuvio*. Pagina istituzionale consultata il 31 dicembre 2026. [Pagina DPC](https://rischi.protezionecivile.gov.it/en/pagina-base/piano-nazionale-di-protezione-civile-il-rischio-vulcanico-al-vesuvio/).

[6] Progetto VesuVIA. *VesuVIA_quaderno.ipynb*, celle numerate #1–#3 e #13–#16, repository di progetto, versione esaminata il 31 dicembre 2026. [Quaderno](quaderno/VesuVIA_quaderno.ipynb).

[7] Progetto VesuVIA. *Fonti e stato dei dati VesuVIA*, `dati/FONTI.md`, aggiornato il 31 dicembre 2026. [Nota fonti e stato dati](dati/FONTI.md).
