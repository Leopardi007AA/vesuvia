# -*- coding: utf-8 -*-
"""Esegue le celle 17 e 18 del notebook comune VesuVIA_quaderno.ipynb.

Cella 17: definizione di simula(). Cella 18: verifica_simulatore() -> salva verifica.csv
nella cartella VesuVIA (qui: ./VesuVIA/, come in Colab su Drive).
"""
import os, sys, math, random
sys.path.insert(0, "/home/ubuntu/VesuVIA_C")
from collections import deque
import numpy as np, pandas as pd

SEME = 2027
CARTELLA = "/home/ubuntu/VesuVIA_C/VesuVIA"
os.makedirs(CARTELLA, exist_ok=True)

def salva(tabella, nome):
    tabella.to_csv(os.path.join(CARTELLA, nome), index=False)

ns = dict(np=np, pd=pd, math=math, random=random, deque=deque, SEME=SEME, salva=salva)
# cella 3 (classe Rete + tratto), cella 17 (simula), cella 18 (verifica)
for f in ["cell_3.py", "cell_22.py", "cell_23.py"]:
    src = open(f"/home/ubuntu/VesuVIA_C/{f}").read()
    if f == "cell_23.py":
        src = src.replace("VERIFICA = verifica_simulatore()", "VERIFICA = verifica_simulatore()  # esecuzione cella 18")
    exec(src, ns)

tab = ns["VERIFICA"]
print("\nverifica.csv salvato in", os.path.join(CARTELLA, "verifica.csv"))
print(open(os.path.join(CARTELLA, "verifica.csv")).read())
assert tab["errore_pct"].abs().max() < 1.5
print("OK: errore massimo %.3f%% < 1,5%%" % tab["errore_pct"].abs().max())
