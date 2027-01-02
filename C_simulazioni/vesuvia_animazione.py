# -*- coding: utf-8 -*-
"""VesuVIA ruolo C - C8: animazione (cella 30) e grafici celle 23-24.

Due pannelli: sinistra = fai da te (ressa), destra = VesuVIA-P (cadenzato).
Il colore dell'arco indica l'occupazione (verde->rosso = strada piena).
Output: animazione.gif, fotogrammi.png (stessa ora, due scenari), grafici csv-png.
"""
import os, sys
sys.path.insert(0, "/home/ubuntu/VesuVIA_C")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from PIL import Image
from vesuvia_core import simula, limite, partenze_ressa, costruisci_piano, assegna_ottimizzato, PICCO
from rete_schematica import rete_schematica, DOMANDA, CANCELLI, PIANO_UFFICIALE, FAI_DA_TE

OUT = "/home/ubuntu/VesuVIA_C"
rete = rete_schematica()
domanda = dict(DOMANDA)
cancelli = list(CANCELLI)
lim_piano = limite(rete, domanda, assegnazione=PIANO_UFFICIALE)

perc_fai = {o: rete.percorso(o, g) for o, g in FAI_DA_TE.items()}
perc_ott_piano, _ = assegna_ottimizzato(rete, domanda, PIANO_UFFICIALE)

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

cad = cadenzato(rete, domanda, lim_piano["portata_veh_h"])
ressa = partenze_ressa(domanda, PICCO)

piano_fai = costruisci_piano(rete, ressa, perc_fai)
piano_p = costruisci_piano(rete, cad, perc_ott_piano)

r_fai = simula(rete, piano_fai, registra=True, campione_h=0.25)
r_p = simula(rete, piano_p, registra=True, campione_h=0.25)
print("fai da te T95", round(r_fai["T95"], 2), " VesuVIA-P T95", round(r_p["T95"], 2))

def disegna_pannello(ax, occ, titolo):
    segs, colori = [], []
    cmap = plt.get_cmap("RdYlGn_r")
    for e, a in enumerate(rete.archi):
        p0, p1 = rete.pos[a["u"]], rete.pos[a["v"]]
        segs.append([p0, p1])
        colori.append(cmap(min(1.0, occ[e])))
    lc = LineCollection(segs, colors=colori, linewidths=3)
    ax.add_collection(lc)
    xs = [p[0] for p in rete.pos.values()]; ys = [p[1] for p in rete.pos.values()]
    ax.scatter(xs, ys, s=28, color="black", zorder=3)
    for n, (x, y) in rete.pos.items():
        ax.text(x, y + 0.35, str(n), fontsize=7, ha="center")
    ax.set_xlim(-10.5, 10.5); ax.set_ylim(-10, 5.5)
    ax.set_title(titolo, fontsize=10); ax.set_aspect("equal"); ax.axis("off")

def occupazione_a(storia, t):
    occ = [0.0] * len(rete.archi)
    for tt, o in storia:
        if tt <= t:
            occ = o
        else:
            break
    return occ

# GIF
frames = []
TMAX = max(r_fai["T95"], r_p["T95"])
tempi = np.arange(0, TMAX + 0.01, 0.25)
for t in tempi:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    disegna_pannello(axes[0], occupazione_a(r_fai["storia"], t), f"Fai da te (ressa) — t = {t:.1f} h")
    disegna_pannello(axes[1], occupazione_a(r_p["storia"], t), f"VesuVIA-P (cadenzato) — t = {t:.1f} h")
    fig.suptitle("VesuVIA: occupazione delle strade (verde = libera, rosso = piena)", fontsize=11)
    fig.tight_layout()
    p = "/tmp/_frame.png"
    fig.savefig(p, dpi=90)
    plt.close(fig)
    frames.append(Image.open(p).convert("RGB").copy())
frames[0].save(os.path.join(OUT, "animazione.gif"), save_all=True, append_images=frames[1:], duration=180, loop=0)
print("animazione.gif:", len(frames), "fotogrammi")

# fotogrammi comparativi alla stessa ora (metà del T95 del fai da te)
t_foto = round(r_fai["T95"] / 2 * 4) / 4
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
disegna_pannello(axes[0], occupazione_a(r_fai["storia"], t_foto), f"Fai da te — t = {t_foto:.1f} h")
disegna_pannello(axes[1], occupazione_a(r_p["storia"], t_foto), f"VesuVIA-P — t = {t_foto:.1f} h")
fig.suptitle(f"Stessa ora ({t_foto:.1f} h): a sinistra la ressa, a destra le partenze cadenzate", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fotogrammi_confronto.png"), dpi=200)
plt.close(fig)

# grafici celle 23 e 24
c23 = pd.read_csv(os.path.join(OUT, "cella23_disciplina.csv"))
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.plot(c23["quota_disciplinata"] * 100, c23["T95_h"], "o-", color="#2563eb", label="T95")
ax.plot(c23["quota_disciplinata"] * 100, c23["T100_h"], "s--", color="#f59e0b", label="T100")
ax.set_xlabel("quota che segue VesuVIA-P (%)"); ax.set_ylabel("ore")
ax.set_title("Cella 23 — Disciplina: T95/T100 in funzione della quota disciplinata")
ax.legend(); ax.grid(alpha=0.3); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "grafico_cella23_disciplina.png"), dpi=200); plt.close(fig)

c24 = pd.read_csv(os.path.join(OUT, "cella24_picco.csv"))
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.plot(c24["picco_h"], c24["T95_h"], "o-", color="#2563eb", label="T95")
ax.plot(c24["picco_h"], c24["T100_h"], "s--", color="#f59e0b", label="T100")
ax.axvline(1.5, color="gray", ls=":", lw=1)
ax.text(1.55, ax.get_ylim()[1] * 0.95, "picco di riferimento 1,5 h", fontsize=8, color="gray")
ax.set_xlabel("picco delle partenze (ore)"); ax.set_ylabel("ore")
ax.set_title("Cella 24 — Picco: ressa più rapida o più lenta (strade del piano)")
ax.legend(); ax.grid(alpha=0.3); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "grafico_cella24_picco.png"), dpi=200); plt.close(fig)
print("grafici salvati")
