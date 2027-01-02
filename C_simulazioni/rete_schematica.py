# -*- coding: utf-8 -*-
"""Rete schematica dichiarata per il ruolo C (in attesa della rete reale di A e B).

25 comuni fittizi ridotti a 8 origini, 3 cancelli. Capacita' e lunghezze plausibili,
NON dati ufficiali: serve a verificare simulatore, scenari, paradosso e Monte Carlo.
Quando A/B forniscono rete.graphml + coordinate.csv, vesuvia_scenari.py usa quelli.
"""
import sys
sys.path.insert(0, "/home/ubuntu/VesuVIA_C")
from vesuvia_core import Rete, tratto

# coordinate schematiche (km, griglia arbitraria centrata sul "vulcano")
POS = {
    0: (0.0, 0.0),     # centro (zona rossa)
    1: (-4.0, 2.0),    # comune A
    2: (4.0, 2.0),     # comune B
    3: (-4.0, -3.0),   # comune C
    4: (4.0, -3.0),    # comune D
    5: (-2.0, 4.0),    # comune E
    6: (2.0, -4.5),    # comune F
    7: (0.0, -2.0),    # comune G
    10: (-9.0, 3.0),   # cancello G1 (ovest)
    11: (9.0, 3.0),    # cancello G2 (est)
    12: (0.0, -9.0),   # cancello G3 (sud, autostrada)
}
ORIGINI = [1, 2, 3, 4, 5, 6, 7]
CANCELLI = [10, 11, 12]
DOMANDA = {1: 9000, 2: 8500, 3: 8000, 4: 7500, 5: 4000, 6: 3500, 7: 2000}  # totale 42.500

# (u, v, cap auto/ora, slots auto ferme)  - slots = lunghezza/7m
ARCHI = [
    # verso G1 (ovest)
    tratto(1, 10, 1800, 1400, nome="1->G1"), tratto(5, 10, 1200, 1000, nome="5->G1"),
    tratto(0, 1, 1800, 800, nome="0->1"), tratto(5, 1, 1200, 600, nome="5->1"),
    # verso G2 (est)
    tratto(2, 11, 1800, 1400, nome="2->G2"), tratto(0, 2, 1800, 800, nome="0->2"),
    # verso G3 (sud, autostrada: capacita' alta)
    tratto(3, 12, 2700, 1800, nome="3->G3"), tratto(4, 12, 2700, 1800, nome="4->G3"),
    tratto(6, 12, 1800, 1200, nome="6->G3"), tratto(7, 12, 1800, 900, nome="7->G3"),
    # collegamenti interni (il centro 0 raccoglie il traffico locale)
    tratto(0, 3, 1200, 700, nome="0->3"), tratto(0, 4, 1200, 700, nome="0->4"),
    tratto(0, 7, 900, 500, nome="0->7"), tratto(1, 5, 900, 500, nome="1->5"),
    tratto(3, 7, 900, 500, nome="3->7"), tratto(4, 7, 900, 500, nome="4->7"),
    tratto(7, 6, 900, 500, nome="7->6"), tratto(1, 2, 600, 400, nome="1->2 scorciatoia"),
    tratto(2, 4, 900, 500, nome="2->4"), tratto(5, 2, 900, 500, nome="5->2"),
    # dorsali di ritorno (permettono alternative; simmetria voluta)
    tratto(10, 1, 1200, 800, nome="G1->1"), tratto(11, 2, 1200, 800, nome="G2->2"),
    tratto(12, 6, 1200, 800, nome="G3->6"),
]

# assegnazione "ufficiale" schematica: comune -> cancello del piano
PIANO_UFFICIALE = {1: 10, 2: 11, 3: 12, 4: 12, 5: 10, 6: 12, 7: 12}

# "fai da te": uscita piu' vicina in tempo libero
FAI_DA_TE = {1: 10, 2: 11, 3: 12, 4: 12, 5: 10, 6: 12, 7: 12}


def rete_schematica():
    return Rete(POS, ARCHI)


if __name__ == "__main__":
    r = rete_schematica()
    print("nodi", len(r.pos), "archi", len(r.archi), "domanda tot", sum(DOMANDA.values()))
    for a in r.archi:
        print(a["nome"], "cap", a["cap"], "slots", a["slots"], "tf_min", round(a["tf"] * 60, 1))
