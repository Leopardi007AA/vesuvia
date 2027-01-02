# -*- coding: utf-8 -*-
"""Esegue le parti C eseguibili sulla rete OSM vera di Drive.

1) Cella 18 reale (verifica_simulatore) con il simulatore vero del quaderno.
2) Limiti LP sulla rete OSM vera: domanda = auto ufficiali per comune distribuite
   sul nodo comunale piu' vicino (centroide approssimato da coordinate note/
   candidati); uscite = le 6 con coordinata candidata/confermata in
   raccolta_coordinate_B.csv. DICHIARATO: non e' la validazione ufficiale,
   che richiede cancelli G01-G21 e uscite A30N/A16E/NOLA validate da B.
"""
import os, sys, math, random, heapq, ast, time
sys.path.insert(0, "/home/ubuntu/VesuVIA_C")
from collections import deque
import numpy as np, pandas as pd
import networkx as nx
from scipy import sparse
from scipy.optimize import linprog

BASE = "/home/ubuntu/VesuVIA_C/dati_reali_drive"
OUTR = "/home/ubuntu/VesuVIA_C/risultati_reali"
os.makedirs(OUTR, exist_ok=True)
SEME = 2027

# --- classi/funzioni reali estratte dal quaderno (celle 3, 17, 18, 9, 13) ---
src3 = open("/home/ubuntu/VesuVIA_C/cell_3.py").read()
src17 = open("/home/ubuntu/VesuVIA_C/cell_22.py").read()
src18 = open("/home/ubuntu/VesuVIA_C/cell_23.py").read()
src9 = open("/home/ubuntu/VesuVIA_C/cell_11.py").read()
src13 = open("/home/ubuntu/VesuVIA_C/cell_17.py").read()
# la cella 13 contiene un giocattolo eseguito: teniamo solo le funzioni
src13f = src13.split("# Giocattolo")[0]
ns = dict(np=np, pd=pd, math=math, random=random, heapq=heapq, ast=ast,
          deque=deque, sparse=sparse, linprog=linprog, SEME=SEME)
for s in [src3, src9, src13f, src17]:
    exec(s, ns)
Rete = ns["Rete"]; simula = ns["simula"]; tratto = ns["tratto"]
albero_verso = ns["albero_verso"]; percorso_f = ns["percorso"]

def salva(df, nome):
    df.to_csv(os.path.join(OUTR, nome), index=False)
ns["salva"] = salva

print("=== Verifica cella 18 (simulatore reale) ===")
src18s = src18.replace('salva(tab, "verifica.csv")', 'salva(tab, "verifica_reale.csv")')
exec(src18s, ns)
print("VERIFICA_REALE_OK")

print("\n=== Rete OSM vera -> Rete del quaderno ===")
t0 = time.time()
G = nx.read_graphml(os.path.join(BASE, "rete.graphml"))
# riusa rete_da_osm della cella 8
src8 = open("/home/ubuntu/VesuVIA_C/cell_10.py").read()
CAP_CORSIA = {"motorway":1900,"motorway_link":1500,"trunk":1750,"trunk_link":1400,"primary":1400,
 "primary_link":1200,"secondary":1200,"secondary_link":1000,"tertiary":900,"tertiary_link":800,
 "unclassified":600,"unclassified_link":600}
VEL_KMH = {"motorway":110,"motorway_link":60,"trunk":80,"trunk_link":50,"primary":60,"primary_link":40,
 "secondary":50,"secondary_link":40,"tertiary":40,"tertiary_link":30,"unclassified":30}
LUNGHEZZA_AUTO_IN_CODA = 7.0
ns.update(dict(CAP_CORSIA=CAP_CORSIA, VEL_KMH=VEL_KMH, LUNGHEZZA_AUTO_IN_CODA=LUNGHEZZA_AUTO_IN_CODA))
src8b = src8.split("def applica_verifiche")[0]
src8b = "\n".join(l for l in src8b.splitlines() if not l.startswith("rete = rete_da_osm") and not l.startswith("applica_verifiche(rete)"))
exec(src8b, ns)
class _Pt:
    def __init__(self, c): self.coords = c
def _wkt(s):
    import re as _re
    coppie = _re.findall(r"(-?\d+\.\d+)\s+(-?\d+\.\d+)", s)
    return _Pt([(float(a), float(b)) for a, b in coppie]) if coppie else None
for _u, _v, _k, _d in list(G.edges(keys=True, data=True)):
    if "geometry" in _d and isinstance(_d["geometry"], str):
        _d["geometry"] = _wkt(_d["geometry"])
rete = ns["rete_da_osm"](G)
print(f"rete: {rete.n} nodi, {rete.m} archi in {time.time()-t0:.1f}s")

# --- domanda ufficiale per comune (cella 4) ---
src4 = open("/home/ubuntu/VesuVIA_C/cell_5.py").read()
ns2 = dict(np=np, pd=pd)
exec(src4, ns2)
COMUNI = ns2["COMUNI"]
print("comuni:", len(COMUNI), "auto tot:", sum(c["auto"] for c in COMUNI))

# origini approssimate DICHIARATE: centroide comunale da coordinate candidate/note.
# Usiamo i punti di confronto_tempi_template.csv dove disponibili, altrimenti
# il nodo OSM il cui nome contiene il toponimo (fallback dichiarato).
conf = pd.read_csv(os.path.join(BASE, "confronto_tempi_template.csv"), encoding="utf-8-sig")
print("confronto_tempi righe:", len(conf))

def nodo_vicino(rete, lat, lon, ammessi=None):
    cand = np.arange(rete.n) if ammessi is None else np.asarray(ammessi)
    d = ns["distanze_m"](rete.xy[cand], lat, lon)
    i = int(np.argmin(d))
    return int(cand[i]), float(d[i])

# uscite con coordinata candidata/confermata (6 su 9)
racc = pd.read_csv(os.path.join(BASE, "raccolta_coordinate_B.csv"), encoding="utf-8-sig")
uscite_note = {}
for _, r in racc.iterrows():
    if r["tipo"] == "uscita" and pd.notna(r["lat"]) and pd.notna(r["lon"]):
        uscite_note[r["codice"]] = (float(r["lat"]), float(r["lon"]), str(r["stato_verifica"]))
print("uscite con coordinata:", uscite_note)

DIREZIONI = {"N": (0,1), "S": (0,-1), "E": (1,0), "O": (-1,0),
             "NE": (0.71,0.71), "NO": (-0.71,0.71), "SE": (0.71,-0.71), "SO": (-0.71,-0.71)}
USCITE_DIR = {"A3N":"NO","A3S":"SE","A30S":"S","A30N":"N","NOLA":"N","A1":"O","A16O":"O","A16E":"E","TANG":"O"}
def _nodo_di_uscita(rete_, lat, lon, direzione):
    d, verso = rete_.vicinanza(lat, lon)
    vicini = np.where(d <= max(60.0, d.min() + 20))[0]
    e = vicini[np.argmax(verso[vicini] @ np.array(DIREZIONI[direzione]))]
    return int(rete_.v[e]), float(d[e]), rete_.nome[e]
NODO_USCITA = {}
for k, (lat, lon, stato) in uscite_note.items():
    nodo, metri, strada = _nodo_di_uscita(rete, lat, lon, USCITE_DIR[k])
    NODO_USCITA[k] = nodo
    print(f"uscita {k}: nodo {nodo} ({metri:.0f} m da '{strada}') stato={stato}")
print("NODO_USCITA:", NODO_USCITA)

# origini: per ogni comune, nodo piu' vicino al punto noto in confronto_tempi (lat_a/lon_a)
# associato per nome del comune; fallback: centroide dei nodi con nome comune.
domanda_nodi = {}
note_origini = []
for c in COMUNI:
    nome = c["nome"].split(" (")[0]
    riga = conf[conf["nome"].str.contains(nome.split()[0], case=False, na=False)]
    nodo = None; come = ""
    if len(riga):
        nodo, metri = nodo_vicino(rete, float(riga.iloc[0]["lat_a"]), float(riga.iloc[0]["lon_a"]))
        come = f"punto confronto_tempi ({metri:.0f} m)"
    if nodo is None:
        # fallback dichiarato: nome strada/comune piu' frequente vicino al baricentro dei nodi omonimi
        cand = [i for i, nm in enumerate(rete.nome) if nome.lower() in str(nm).lower()]
        if cand:
            nodo = int(rete.u[cand[0]]); come = "fallback nome strada (DA VERIFICARE)"
        else:
            come = "NON RISOLTO"
    note_origini.append(dict(comune=c["nome"], auto=c["auto"], nodo=nodo, come=come))
    if nodo is not None:
        domanda_nodi[nodo] = domanda_nodi.get(nodo, 0.0) + c["auto"]
pd.DataFrame(note_origini).to_csv(os.path.join(OUTR, "origini_approssimate.csv"), index=False)
print("origini risolte:", sum(1 for x in note_origini if x["nodo"] is not None), "/", len(note_origini))
print("auto coperte:", sum(domanda_nodi.values()), "su", sum(c["auto"] for c in COMUNI))

uscite_nodi = sorted(set(v for v in NODO_USCITA.values() if v is not None))
print("uscite nodi:", uscite_nodi)
if domanda_nodi and uscite_nodi:
    print("\n=== Limite fisico sulla rete vera (6 uscite candidate) ===")
    t0 = time.time()
    LP = ns["limite_libero"](rete, domanda_nodi, uscite_nodi)
    distanze = albero_verso(rete, uscite_nodi)[0]
    irraggiungibili = [o for o in domanda_nodi if not math.isfinite(distanze[o])]
    print(f"LP ore={LP['ore']:.3f} lam={LP['lam']:.5f} in {time.time()-t0:.1f}s; origini irraggiungibili: {len(irraggiungibili)}")
    t_viaggio = max(distanze[o] for o in domanda_nodi if math.isfinite(distanze[o])) / 3600
    print(f"viaggio piu' lungo a strada libera: {t_viaggio:.2f} h")
    lim = pd.DataFrame([dict(limite="fisico_rete_vera_6_uscite_candidate", ore_LP=LP["ore"],
                             lam=LP["lam"], viaggio_max_h=t_viaggio,
                             LB=max(LP["ore"], t_viaggio))])
    lim.to_csv(os.path.join(OUTR, "limiti_reali.csv"), index=False)
    print(lim.to_string(index=False))
print("FATTO")
