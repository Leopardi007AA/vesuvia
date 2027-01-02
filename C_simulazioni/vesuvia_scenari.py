# -*- coding: utf-8 -*-
"""VesuVIA ruolo C: limiti e 6 scenari (celle 19-22).

Su rete schematica dichiarata (rete_schematica.py) finche' A/B non forniscono
rete.graphml + coordinate.csv. Se i file reali esistono, vengono caricati.
Output: scenari.csv, figura 04 (grafico scenari), tabella limiti.
"""
import os, sys, math, time
sys.path.insert(0, "/home/ubuntu/VesuVIA_C")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vesuvia_core import (Rete, tratto, simula, limite, partenze_uniformi,
                          partenze_ressa, costruisci_piano, assegna_ottimizzato,
                          percorso_migliore, flussi_da_percorsi, PICCO)

OUT = "/home/ubuntu/VesuVIA_C"
BASE = os.path.join(OUT, "dati_reali")
if os.path.exists(os.path.join(BASE, "rete.graphml")):
    print("Uso la rete reale di A e B.")
    import networkx as nx
    g = nx.read_graphml(os.path.join(BASE, "rete.graphml"))
    pos = {}
    for n, d in g.nodes(data=True):
        pos[n] = (float(d.get("x", 0)), float(d.get("y", 0)))
    archi = []
    for i, (u, v, d) in enumerate(g.edges(data=True)):
        archi.append(tratto(u, v, float(d.get("cap", 1800)), int(d.get("slots", 500)),
                            tf_h=float(d.get("tf", 0.25)), nome=f"{u}->{v}"))
    rete = Rete(pos, archi)
    coord = pd.read_csv(os.path.join(BASE, "coordinate.csv"))
    domanda = {int(r.nodo): int(r.auto) for r in coord.itertuples()}
    cancelli = [int(c) for c in coord.loc[coord["cancello"] == 1, "nodo"]] if "cancello" in coord else []
    piano_ufficiale = {int(r.nodo): int(r.cancello_nodo) for r in coord.itertuples() if "cancello_nodo" in coord}
else:
    print("Rete reale non trovata: uso la rete schematica dichiarata (rete_schematica.py).")
    from rete_schematica import rete_schematica, DOMANDA, CANCELLI, PIANO_UFFICIALE, FAI_DA_TE
    rete = rete_schematica()
    domanda = dict(DOMANDA)
    cancelli = list(CANCELLI)
    piano_ufficiale = dict(PIANO_UFFICIALE)
    fai_da_te = dict(FAI_DA_TE)

TOT = sum(domanda.values())
print(f"nodi={len(rete.pos)} archi={len(rete)} auto={TOT} cancelli={cancelli}")

t0 = time.time()
lim_fisico = limite(rete, domanda, cancelli=cancelli)
lim_piano = limite(rete, domanda, assegnazione=piano_ufficiale)
print("limite fisico:", lim_fisico)
print("limite piano :", lim_piano)
print("LP in", round(time.time() - t0, 1), "s")

# percorsi
perc_piano = {o: rete.percorso(o, g) for o, g in piano_ufficiale.items()}
perc_fai = {o: rete.percorso(o, g) for o, g in fai_da_te.items()}
perc_ott_piano, _ = assegna_ottimizzato(rete, domanda, piano_ufficiale)
perc_ott_libero, _ = assegna_ottimizzato(rete, domanda, {o: cancelli for o in domanda})

# navigatori: ogni plotone sceglie il percorso migliore dato il carico corrente
# (approssimazione della cella 21: ricalcolo greedy per origine su flussi crescenti)
def percorsi_navigatori(rete, domanda):
    flussi = np.zeros(len(rete.archi))
    perc = {}
    for o in sorted(domanda, key=lambda x: -domanda[x]):
        migliore, mc = None, None
        for g in cancelli:
            p = percorso_migliore(rete, o, g, flussi)
            if p is None:
                continue
            c = sum(rete.tf[e] for e in rete.archi_del_percorso(p))
            if mc is None or c < mc:
                migliore, mc = p, c
        perc[o] = migliore
        if migliore:
            for e in rete.archi_del_percorso(migliore):
                flussi[e] += domanda[o]
    return perc

perc_nav = percorsi_navigatori(rete, domanda)

uni48 = partenze_uniformi(domanda, 48.0)
ressa = partenze_ressa(domanda, PICCO)

def cadenzato(rete, domanda, assegnazione, perc):
    """Partenze cadenzate per avvicinare il limite: plotoni a ritmo costante
    pari alla portata del limite, in sequenza per origine (round-robin)."""
    lim = limite(rete, domanda, assegnazione=assegnazione) if assegnazione else lim_fisico
    portata = lim["portata_veh_h"] if lim["portata_veh_h"] > 0 else TOT / 48.0
    ritmo_plotoni_h = portata / 10.0  # plotoni/ora ammessi
    orari = {}
    # round-robin: un plotone per origine a turno, separati da 1/ritmo
    code = {o: list(ressa[o]) for o in domanda}  # solo conteggio plotoni
    t = 0.0
    attivi = [o for o in domanda if code[o]]
    pos = {o: 0 for o in attivi}
    while any(pos[o] < len(code[o]) for o in attivi):
        for o in attivi:
            if pos[o] < len(code[o]):
                orari.setdefault(o, []).append(t)
                pos[o] += 1
                t += 1.0 / ritmo_plotoni_h
    return orari

cad_piano = cadenzato(rete, domanda, piano_ufficiale, perc_ott_piano)
cad_libero = cadenzato(rete, domanda, None, perc_ott_libero)

SCENARI = [
    ("1 Piano rispettato", perc_piano, uni48),
    ("2 Strade del piano, ressa", perc_piano, ressa),
    ("3 Fai da te", perc_fai, ressa),
    ("4 Navigatori, ressa", perc_nav, ressa),
    ("5 VesuVIA-P", perc_ott_piano, cad_piano),
    ("6 VesuVIA-L", perc_ott_libero, cad_libero),
]

righe = []
for nome, perc, orari in SCENARI:
    piano = costruisci_piano(rete, orari, perc)
    t0 = time.time()
    r = simula(rete, piano)
    righe.append(dict(scenario=nome, T95_h=round(r["T95"], 2), T100_h=round(r["T100"], 2),
                      ritardo_h=round(r["ritardo_h"], 1), forzati=r["forzati"],
                      secondi=round(time.time() - t0, 1)))
    print(righe[-1])

tab = pd.DataFrame(righe)
tab.to_csv(os.path.join(OUT, "scenari.csv"), index=False)
limiti = pd.DataFrame([
    dict(limite="fisico (qualsiasi cancello)", lam=lim_fisico["lam"],
         portata_veh_h=lim_fisico["portata_veh_h"], orizzonte_h=lim_fisico["orizzonte_h"]),
    dict(limite="destinazioni del piano", lam=lim_piano["lam"],
         portata_veh_h=lim_piano["portata_veh_h"], orizzonte_h=lim_piano["orizzonte_h"]),
])
limiti.to_csv(os.path.join(OUT, "limiti.csv"), index=False)
print(limiti.round(3).to_string(index=False))
print(tab.to_string(index=False))

# figura 04: grafico scenari (T95 e T100)
fig, ax = plt.subplots(figsize=(9, 4.2))
x = np.arange(len(tab))
w = 0.38
ax.bar(x - w / 2, tab["T95_h"], w, label="T95 (95% fuori)", color="#2563eb")
ax.bar(x + w / 2, tab["T100_h"], w, label="T100 (ultima auto)", color="#f59e0b")
ax.axhline(48, color="gray", ls="--", lw=1)
ax.text(len(tab) - 0.5, 49.5, "48 h del piano ufficiale", ha="right", fontsize=8, color="gray")
if lim_piano["orizzonte_h"] != float("inf"):
    ax.axhline(lim_piano["orizzonte_h"], color="#dc2626", ls=":", lw=1.2)
    ax.text(0.02, lim_piano["orizzonte_h"] + 1, f"limite piano {lim_piano['orizzonte_h']:.1f} h", fontsize=8, color="#dc2626")
if lim_fisico["orizzonte_h"] != float("inf"):
    ax.axhline(lim_fisico["orizzonte_h"], color="#16a34a", ls=":", lw=1.2)
    ax.text(0.02, lim_fisico["orizzonte_h"] - 3, f"limite fisico {lim_fisico['orizzonte_h']:.1f} h", fontsize=8, color="#16a34a")
ax.set_xticks(x)
ax.set_xticklabels([s.split(" ", 1)[1] if " " in s else s for s in tab["scenario"]], rotation=18, ha="right", fontsize=9)
ax.set_ylabel("ore")
ax.set_title("VesuVIA (rete schematica): i 6 scenari — T95 e T100")
ax.legend(fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "figura04_scenari.png"), dpi=200)
print("salvati scenari.csv, limiti.csv, figura04_scenari.png")
