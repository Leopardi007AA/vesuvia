# -*- coding: utf-8 -*-
"""
VesuVIA - Ruolo C (simulazioni): nucleo del simulatore.

Implementa le specifiche della Guida C:
- ogni strada e' una coda con capacita' (auto/ora), spazio (auto ferme: 1 ogni 7 m)
  e tempo a strada libera;
- le auto viaggiano in plotoni da 10 (parametro);
- se la strada dopo e' piena, la coda si allunga all'indietro (rigurgito);
- regola dei 15 minuti: se la testa di una coda e' bloccata oltre 15 minuti
  viene fatta passare e contata nei "forzati" (anti-stallo);
- partenze "ressa": curva di Rayleigh con picco (moda) a PICCO ore:
  F(t) = 1 - exp(-(t/PICCO)^2). Con PICCO=1,5: F(1,5)=39%, F(3)=86%, F(4,5)=99%;
- passo temporale dt (secondi), di regola 5 s.

API pensata per il quaderno Colab delle celle 17-30:
  tratto(u, v, cap, slots) -> dizionario arco
  Rete(pos, archi)        -> rete
  simula(rete, piano, ...) -> dict con T95, T100, ritardo_h, forzati, ...
  piano = lista di (ora_partenza, n_auto, percorso) dove percorso e' la tupla
  degli indici di arco, come nelle celle della guida (es. (0.0, 10, [0])).
  Per convertire un percorso in nodi: rete.archi_del_percorso(nodi).
"""
import math
from collections import deque

import numpy as np
import networkx as nx

PLOTONE = 10          # auto per plotone
DT = 5.0              # secondi
PICCO = 1.5           # ore (moda della Rayleigh delle partenze "ressa")
FORZ_MIN = 15.0       # minuti
LUNG_AUTO_M = 7.0     # metri per auto ferma


def tratto(u, v, cap, slots, tf_h=None, nome="", velocita_kmh=40.0, lunghezza_m=None):
    """Arco stradale: cap auto/ora, slots auto ferme, tf_h tempo libero (ore).

    Se tf_h non e' dato, si ricava dagli slots: lunghezza = slots*7 m,
    tempo = lunghezza / velocita'.
    """
    if lunghezza_m is None:
        lunghezza_m = slots * LUNG_AUTO_M
    if tf_h is None:
        tf_h = (lunghezza_m / 1000.0) / velocita_kmh
    return dict(u=u, v=v, cap=float(cap), slots=int(slots), tf=float(tf_h),
                lunghezza_m=float(lunghezza_m), nome=nome)


class Rete:
    """Rete stradale: pos = {nodo: (x, y)} oppure lista di coordinate; archi = lista di tratto()."""

    def __init__(self, pos, archi):
        if isinstance(pos, (list, tuple)):
            pos = {i: tuple(p) for i, p in enumerate(pos)}
        self.pos = dict(pos)
        self.archi = list(archi)
        self.indice = {(a["u"], a["v"]): i for i, a in enumerate(self.archi)}
        self.cap = np.array([a["cap"] for a in self.archi], dtype=float)
        self.slots = np.array([a["slots"] for a in self.archi], dtype=float)
        self.tf = np.array([a["tf"] for a in self.archi], dtype=float)
        g = nx.DiGraph()
        g.add_nodes_from(self.pos.keys())
        for i, a in enumerate(self.archi):
            g.add_edge(a["u"], a["v"], idx=i, tf=a["tf"], cap=a["cap"])
        self.grafo = g

    def __len__(self):
        return len(self.archi)

    def percorso(self, sorgente, destinazione, peso="tf", pesi_extra=None):
        """Cammino minimo (nodi) da sorgente a destinazione. None se non esiste."""
        if sorgente == destinazione:
            return [sorgente]
        try:
            if pesi_extra is None:
                return nx.dijkstra_path(self.grafo, sorgente, destinazione, weight=peso)
            g = self.grafo.copy()
            for (u, v), w in pesi_extra.items():
                if g.has_edge(u, v):
                    g[u][v]["w"] = w
            return nx.dijkstra_path(g, sorgente, destinazione, weight="w")
        except nx.NetworkXNoPath:
            return None

    def archi_del_percorso(self, nodi):
        return tuple(self.indice[(nodi[i], nodi[i + 1])] for i in range(len(nodi) - 1))

    def chiudi(self, idx):
        """Restituisce una copia della rete con gli archi idx (indici) azzerati (cap=0, tf enorme)."""
        archi = []
        for i, a in enumerate(self.archi):
            b = dict(a)
            if i in set(idx):
                b["cap"] = 0.0
                b["tf"] = 1e9
            archi.append(b)
        return Rete(self.pos, archi)

    def scala_capacita(self, fattori):
        """Copia con capacita' moltiplicate per fattori (array per arco)."""
        archi = []
        for i, a in enumerate(self.archi):
            b = dict(a)
            b["cap"] = a["cap"] * float(fattori[i])
            archi.append(b)
        return Rete(self.pos, archi)


def simula(rete, piano, dt=DT, plotone=PLOTONE, forz_min=FORZ_MIN,
           registra=False, campione_h=0.25, t_max_h=600.0, verbose=False):
    """Simula il piano: lista di (t0_ore, n_auto, percorso_nodi).

    Restituisce dict: T95, T100 (ore), ritardo_h (ore perse in coda, tutte le auto),
    forzati (auto fatte passare con la regola dei 15 minuti), arrivate, totale,
    storia (opzionale): lista di (t, frazione_occupazione_per_arco).
    """
    dt_h = dt / 3600.0
    forz_h = forz_min / 60.0
    E = len(rete.archi)
    cap = rete.cap
    slots = rete.slots
    tf = rete.tf

    # --- espandi il piano in plotoni ---
    partenze = []  # (t0, n, archi_tuple, tf_totale)
    totale = 0
    for t0, n, percorso in piano:
        if n <= 0:
            continue
        archi = tuple(percorso)
        ff = float(sum(tf[i] for i in archi))
        rest = int(n)
        while rest > 0:
            k = min(plotone, rest)
            partenze.append((float(t0), k, archi, ff))
            totale += k
            rest -= k
    partenze.sort(key=lambda p: p[0])
    if totale == 0:
        return dict(T95=0.0, T100=0.0, ritardo_h=0.0, forzati=0, arrivate=0, totale=0, storia=[])

    code = [deque() for _ in range(E)]       # plotoni in attesa di entrare sull'arco
    in_transito = [deque() for _ in range(E)]  # (ora_uscita, plotone)
    occ = [0] * E                              # auto sull'arco
    gettoni = [0.0] * E                        # accumulo di capacita' (auto)
    # plotone = [archi, pos, t0, ff, n, libero_da (attesa), in_attesa_da]
    pross = 0
    arrivate = 0
    forzati = 0
    ritardo = 0.0
    t95 = None
    t100 = None
    soglia95 = 0.95 * totale
    storia = []
    prossima_camp = 0.0
    t = 0.0
    n_part = len(partenze)

    while arrivate < totale and t <= t_max_h:
        # 1) partenze da casa
        while pross < n_part and partenze[pross][0] <= t:
            t0, k, archi, ff = partenze[pross]
            pross += 1
            if not archi:
                arrivate += k
                if t95 is None and arrivate >= soglia95:
                    t95 = t
                continue
            pl = [archi, 0, t0, ff, k, t0, t0]
            code[archi[0]].append(pl)
        # 2) uscite dagli archi (liberano spazio a valle)
        for e in range(E):
            dq = in_transito[e]
            while dq and dq[0][0] <= t:
                _, pl = dq.popleft()
                occ[e] -= pl[4]
                pl[1] += 1
                if pl[1] >= len(pl[0]):
                    arrivate += pl[4]
                    attesa = (t - pl[2]) - pl[3]
                    if attesa > 0:
                        ritardo += pl[4] * attesa
                    if t95 is None and arrivate >= soglia95:
                        t95 = t
                else:
                    pl[5] = t
                    pl[6] = t
                    code[pl[0][pl[1]]].append(pl)
        # 3) entrate sugli archi (con capacita' e spazio; rigurgito all'indietro)
        for e in range(E):
            q = code[e]
            if not q:
                continue
            gettoni[e] = min(gettoni[e] + cap[e] * dt_h, 3 * plotone)
            while q:
                pl = q[0]
                k = pl[4]
                spazio_ok = (occ[e] + k) <= slots[e]
                if gettoni[e] >= k and spazio_ok:
                    gettoni[e] -= k
                    q.popleft()
                    occ[e] += k
                    in_transito[e].append((t + tf[e], pl))
                elif not spazio_ok and (t - pl[6]) >= forz_h:
                    # regola dei 15 minuti: testa bloccata troppo a lungo -> passa comunque
                    if gettoni[e] >= k:
                        gettoni[e] -= k
                    else:
                        gettoni[e] = 0.0
                    q.popleft()
                    forzati += k
                    occ[e] += k
                    in_transito[e].append((t + tf[e], pl))
                else:
                    break
        if registra and t >= prossima_camp:
            storia.append((round(t, 4), [occ[e] / slots[e] if slots[e] > 0 else 0.0 for e in range(E)]))
            prossima_camp += campione_h
        t += dt_h
        if verbose and arrivate >= totale:
            break

    if t95 is None:
        t95 = t
    t100 = t if arrivate >= totale else float("nan")
    return dict(T95=float(t95), T100=float(t100), ritardo_h=float(ritardo),
                forzati=int(forzati), arrivate=int(arrivate), totale=int(totale),
                storia=storia)


# ---------------- partenze ----------------

def partenze_uniformi(domanda, T_h, plotone=PLOTONE):
    """Quantili uniformi su [0, T_h] per ogni origine. domanda: {nodo: n_auto}."""
    orari = {}
    for nodo, n in domanda.items():
        m = math.ceil(n / plotone)
        orari[nodo] = [T_h * (i + 0.5) / m for i in range(m)]
    return orari


def partenze_ressa(domanda, picco_h=PICCO, plotone=PLOTONE, rng=None):
    """Partenze secondo Rayleigh con moda = picco_h (quantili deterministici).

    F(t) = 1 - exp(-(t/picco)^2); inversa: t = picco * sqrt(-2 ln(1-u)).
    """
    orari = {}
    for nodo, n in domanda.items():
        m = math.ceil(n / plotone)
        lst = []
        for i in range(m):
            u = (i + 0.5) / m
            lst.append(picco_h * math.sqrt(-2.0 * math.log(1.0 - u)))
        orari[nodo] = lst
    return orari


def costruisci_piano(rete, orari_per_origine, percorsi_per_origine, plotone=PLOTONE):
    """Orari (per plotone) + percorso in nodi per origine -> piano per simula() (archi)."""
    piano = []
    for nodo, orari in orari_per_origine.items():
        percorso = rete.archi_del_percorso(percorsi_per_origine[nodo])
        for t0 in orari:
            piano.append((t0, plotone, percorso))
    piano.sort(key=lambda p: p[0])
    return piano


def scala_orari(orari, frazione):
    """Prende la frazione dei plotoni di un'origine (i primi, in ordine di tempo)."""
    out = {}
    for nodo, lst in orari.items():
        k = int(round(len(lst) * frazione))
        out[nodo] = lst[:k]
    return out


# ---------------- limite fisico (programma lineare) ----------------

def limite(rete, domanda, assegnazione=None, cancelli=None):
    """Massimo ritmo di uscita (auto/ora) e orizzonte minimo (ore) con i percorsi liberi.

    Se `assegnazione` e' data ({origine: cancello}), le destinazioni sono quelle del piano.
    Altrimenti ogni cancello in `cancelli` puo' assorbire quote libere (limite fisico).
    Metodo: max lambda con conservazione del flusso
      deflusso-deflusso... : inflow-outflow = -lambda*domanda (origini),
      = lambda*quota_cancello (destinazioni del piano) oppure var. g_k >= 0 (libere).
      0 <= f_e <= cap_e.
    Ritorna dict(lam, portata_veh_h, orizzonte_h).
    """
    from scipy.optimize import linprog

    E = len(rete.archi)
    nodi = list(rete.pos.keys())
    idx = {n: i for i, n in enumerate(nodi)}
    totale = float(sum(domanda.values()))
    libere = assegnazione is None
    if libere:
        cancelli = list(cancelli)
        ng = len(cancelli)
        nvar = E + 1 + ng
        lam_i = E
        g0 = E + 1
    else:
        quota = {}
        for o, g in assegnazione.items():
            quota[g] = quota.get(g, 0.0) + domanda.get(o, 0.0)
        nvar = E + 1
        lam_i = E
        g0 = None

    # uguaglianze: A_eq x = b_eq(lambda) -> termini in lambda a destra spostati a sinistra
    righe = []
    rhs = []
    # bilancio per nodo: inflow - outflow - (coef lambda) = 0
    A = np.zeros((len(nodi), nvar))
    for e, a in enumerate(rete.archi):
        A[idx[a["v"]], e] += 1.0
        A[idx[a["u"]], e] -= 1.0
    b = np.zeros(len(nodi))
    for o, d in domanda.items():
        A[idx[o], lam_i] += d          # inflow-outflow + lambda*d = 0 -> sorgente
    if libere:
        for k, g in enumerate(cancelli):
            A[idx[g], g0 + k] -= 1.0   # inflow-outflow - g_k = 0
        # somma g_k = lambda * totale
        r = np.zeros(nvar)
        r[g0:g0 + ng] = 1.0
        r[lam_i] = -totale
        A = np.vstack([A, r])
        b = np.append(b, 0.0)
    else:
        for g, q in quota.items():
            A[idx[g], lam_i] -= q      # inflow-outflow - lambda*q = 0
    c = np.zeros(nvar)
    c[lam_i] = -1.0
    bounds = [(0, float(rete.cap[e])) for e in range(E)] + [(0, None)]
    if libere:
        bounds += [(0, None)] * ng
    res = linprog(c, A_eq=A, b_eq=b, bounds=bounds, method="highs")
    if not res.success:
        return dict(lam=0.0, portata_veh_h=0.0, orizzonte_h=float("inf"), ok=False, msg=res.message)
    lam = float(res.x[lam_i])
    return dict(lam=lam, portata_veh_h=lam * totale,
                orizzonte_h=(1.0 / lam if lam > 0 else float("inf")), ok=True, msg="ok")


# ---------------- percorsi ----------------

def percorso_migliore(rete, origine, destinazione, flussi=None, beta=2.0):
    """Cammino che minimizza sum tf * (1 + beta*(f/cap)^2) (funzione di costo tipo BPR semplificata)."""
    if flussi is None:
        return rete.percorso(origine, destinazione, peso="tf")
    pesi = {}
    for e, a in enumerate(rete.archi):
        x = flussi[e] / a["cap"] if a["cap"] > 0 else 0.0
        pesi[(a["u"], a["v"])] = a["tf"] * (1.0 + beta * x * x)
    return rete.percorso(origine, destinazione, pesi_extra=pesi)


def assegna_ottimizzato(rete, domanda, assegnazione_cancelli, iters=12):
    """Percorsi per origine verso il proprio cancello, ottimizzati rispetto ai flussi (MSA-like).

    assegnazione_cancelli: {origine: cancello} oppure {origine: [cancelli ammessi]}
    (in quel caso a ogni iterazione si sceglie il cancello con costo minore).
    Ritorna (percorsi {origine: nodi}, flussi per arco in auto).
    """
    E = len(rete.archi)
    flussi = np.zeros(E)
    percorsi = {}
    for it in range(iters):
        nuovi = {}
        for o in domanda:
            dests = assegnazione_cancelli[o]
            if not isinstance(dests, (list, tuple)):
                dests = [dests]
            migliore, miglior_costo = None, None
            for d in dests:
                p = percorso_migliore(rete, o, d, flussi if it > 0 else None)
                if p is None:
                    continue
                archi = rete.archi_del_percorso(p)
                costo = sum(rete.tf[e] * (1 + 2 * (flussi[e] / rete.cap[e]) ** 2) for e in archi) if it > 0 else sum(rete.tf[e] for e in archi)
                if miglior_costo is None or costo < miglior_costo:
                    migliore, miglior_costo = p, costo
            nuovi[o] = migliore
        # media mobile dei flussi per stabilizzare
        nuovi_flussi = np.zeros(E)
        for o, p in nuovi.items():
            if p is None:
                continue
            for e in rete.archi_del_percorso(p):
                nuovi_flussi[e] += domanda[o]
        flussi = nuovi_flussi if it == 0 else 0.5 * flussi + 0.5 * nuovi_flussi
        percorsi = nuovi
    return percorsi, flussi


def flussi_da_percorsi(rete, domanda, percorsi):
    """percorsi in nodi -> flussi per arco (auto)."""
    f = np.zeros(len(rete.archi))
    for o, p in percorsi.items():
        if p is None:
            continue
        for e in rete.archi_del_percorso(p):
            f[e] += domanda[o]
    return f
