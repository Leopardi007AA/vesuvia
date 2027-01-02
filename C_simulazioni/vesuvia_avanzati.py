# -*- coding: utf-8 -*-
"""VesuVIA ruolo C: celle 23-27 sulla rete schematica (dichiarata).

23 disciplina: quota che segue VesuVIA-P (cadenzato) vs resto in ressa sul piano.
24 picco: ressa con picco piu' rapido/lento; punto in cui il piano non basta piu'.
25 Braess: chiudere un arco migliora T95? (delta negativo = si fa prima chiudendo)
26 strade critiche: archi il cui uso oltre capacita' allunga l'orizzonte; inf = senza alternativa.
27 Monte Carlo: 30 prove, auto/capacita'/picco perturbati; mediana e intervallo 5-95%.
"""
import os, sys, math, time
sys.path.insert(0, "/home/ubuntu/VesuVIA_C")
import numpy as np
import pandas as pd
from vesuvia_core import (simula, limite, partenze_uniformi, partenze_ressa,
                          costruisci_piano, assegna_ottimizzato, scala_orari, PICCO)
from rete_schematica import rete_schematica, DOMANDA, CANCELLI, PIANO_UFFICIALE, FAI_DA_TE

OUT = "/home/ubuntu/VesuVIA_C"
rete = rete_schematica()
domanda = dict(DOMANDA)
cancelli = list(CANCELLI)
piano_ufficiale = dict(PIANO_UFFICIALE)
TOT = sum(domanda.values())

lim_fisico = limite(rete, domanda, cancelli=cancelli)
lim_piano = limite(rete, domanda, assegnazione=piano_ufficiale)
print("limiti:", lim_fisico["portata_veh_h"], lim_piano["portata_veh_h"])

perc_piano = {o: rete.percorso(o, g) for o, g in piano_ufficiale.items()}
perc_ott_piano, _ = assegna_ottimizzato(rete, domanda, piano_ufficiale)
perc_ott_libero, _ = assegna_ottimizzato(rete, domanda, {o: cancelli for o in domanda})

def cadenzato(rete, domanda, portata):
    ressa = partenze_ressa(domanda, PICCO)
    ritmo = portata / 10.0
    orari, t, pos = {}, 0.0, {o: 0 for o in domanda}
    attivi = [o for o in domanda if ressa[o]]
    while any(pos[o] < len(ressa[o]) for o in attivi):
        for o in attivi:
            if pos[o] < len(ressa[o]):
                orari.setdefault(o, []).append(t); pos[o] += 1; t += 1.0 / ritmo
    return orari

cad_piano = cadenzato(rete, domanda, lim_piano["portata_veh_h"])

# ---- C5 / cella 23: disciplina ----
print("\n--- Cella 23: disciplina ---")
righe23 = []
for quota in [0.0, 0.25, 0.5, 0.75, 1.0]:
    parte_p = scala_orari(cad_piano, quota)
    parte_r = scala_orari(partenze_ressa(domanda, PICCO), 1.0 - quota)
    piano = []
    piano += costruisci_piano(rete, parte_p, perc_ott_piano)
    piano += costruisci_piano(rete, parte_r, perc_piano)
    r = simula(rete, piano)
    righe23.append(dict(quota_disciplinata=quota, T95_h=round(r["T95"], 2),
                        T100_h=round(r["T100"], 2), ritardo_h=round(r["ritardo_h"], 1)))
    print(righe23[-1])
pd.DataFrame(righe23).to_csv(os.path.join(OUT, "cella23_disciplina.csv"), index=False)

# ---- C5 / cella 24: picco ----
print("\n--- Cella 24: picco ---")
righe24 = []
for picco in [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0]:
    orari = partenze_ressa(domanda, picco)
    piano = costruisci_piano(rete, orari, perc_piano)
    r = simula(rete, piano)
    righe24.append(dict(picco_h=picco, T95_h=round(r["T95"], 2), T100_h=round(r["T100"], 2),
                        ritardo_h=round(r["ritardo_h"], 1), forzati=r["forzati"]))
    print(righe24[-1])
pd.DataFrame(righe24).to_csv(os.path.join(OUT, "cella24_picco.csv"), index=False)

# ---- C6 / cella 25: Braess ----
print("\n--- Cella 25: paradosso di Braess (chiusure) ---")
piano_base = costruisci_piano(rete, partenze_ressa(domanda, PICCO), perc_piano)
base = simula(rete, piano_base)
print("base T95", round(base["T95"], 2), "T100", round(base["T100"], 2))
righe25 = []
for e, a in enumerate(rete.archi):
    r2 = simula(rete.chiudi([e]), piano_base)
    righe25.append(dict(tratto=e, nome=a["nome"], T95_h=round(r2["T95"], 2),
                        delta_T95_min=round((r2["T95"] - base["T95"]) * 60, 1),
                        T100_h=round(r2["T100"], 2)))
tab25 = pd.DataFrame(righe25).sort_values("delta_T95_min")
print(tab25.head(8).to_string(index=False))
tab25.to_csv(os.path.join(OUT, "cella25_braess.csv"), index=False)

# ricontrollo con navigatori se c'e' un candidato
cand = tab25[tab25["delta_T95_min"] < -1]
print("candidati Braess:", len(cand))
if len(cand):
    e = int(cand.iloc[0]["tratto"])
    # navigatori base vs navigatori con arco chiuso (percorsi ricalcolati con costo)
    from vesuvia_core import percorso_migliore
    def perc_nav(r):
        flussi = np.zeros(len(r.archi)); perc = {}
        for o in sorted(domanda, key=lambda x: -domanda[x]):
            migliore, mc = None, None
            for g in cancelli:
                p = percorso_migliore(r, o, g, flussi)
                if p is None: continue
                c = sum(r.tf[i] for i in r.archi_del_percorso(p))
                if mc is None or c < mc: migliore, mc = p, c
            perc[o] = migliore
            if migliore:
                for i in r.archi_del_percorso(migliore): flussi[i] += domanda[o]
        return perc
    ressa = partenze_ressa(domanda, PICCO)
    rn = simula(rete, costruisci_piano(rete, ressa, perc_nav(rete)))
    rete_chiusa = rete.chiudi([e])
    rc = simula(rete_chiusa, costruisci_piano(rete_chiusa, ressa, perc_nav(rete_chiusa)))
    print(f"navigatori: aperto T95={rn['T95']:.2f} chiuso({e}) T95={rc['T95']:.2f}")

# ---- C7 / cella 26: strade critiche ----
print("\n--- Cella 26: strade critiche ---")
# per ogni arco: orizzonte del limite piano se l'arco viene chiuso (cap=0)
righe26 = []
for e, a in enumerate(rete.archi):
    rc = rete.chiudi([e])
    lim = limite(rc, domanda, assegnazione=piano_ufficiale)
    righe26.append(dict(tratto=e, nome=a["nome"], cap=a["cap"],
                        orizzonte_chiuso_h=lim["orizzonte_h"],
                        portata_veh_h=lim["portata_veh_h"]))
tab26 = pd.DataFrame(righe26).sort_values("orizzonte_chiuso_h", ascending=False)
print(tab26.head(10).to_string(index=False))
tab26.to_csv(os.path.join(OUT, "cella26_strade_critiche.csv"), index=False)

# ---- C7 / cella 27: Monte Carlo ----
print("\n--- Cella 27: Monte Carlo (30 prove) ---")
rng = np.random.default_rng(20270102)
def sim_scenario1(rete_, domanda_, picco_):
    perc = {o: rete_.percorso(o, g) for o, g in piano_ufficiale.items()}
    orari = partenze_ressa(domanda_, picco_)
    return simula(rete_, costruisci_piano(rete_, orari, perc))["T95"]

righe27 = []
for k in range(30):
    fattori = rng.uniform(0.8, 1.2, size=len(rete.archi))
    rete_k = rete.scala_capacita(fattori)
    domanda_k = {o: int(round(n * rng.uniform(0.85, 1.15))) for o, n in domanda.items()}
    picco_k = float(rng.uniform(1.0, 2.0))
    t95 = sim_scenario1(rete_k, domanda_k, picco_k)
    righe27.append(dict(prova=k + 1, T95_h=round(t95, 2), picco_h=round(picco_k, 2),
                        auto_tot=sum(domanda_k.values())))
    print(righe27[-1])
tab27 = pd.DataFrame(righe27)
tab27.to_csv(os.path.join(OUT, "cella27_montecarlo.csv"), index=False)
print("Monte Carlo T95: mediana %.2f h, intervallo 5-95%% [%.2f, %.2f] h" % (
    tab27["T95_h"].median(), tab27["T95_h"].quantile(0.05), tab27["T95_h"].quantile(0.95)))
print("COMPLETATO")
