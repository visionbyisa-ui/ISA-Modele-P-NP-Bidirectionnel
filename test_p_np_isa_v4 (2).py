#!/usr/bin/env python3
"""
Protocole Expérimental ISA — Version 4 (Cible Inconnue, Locks Cartésiens & Facteur Humain HEP/U)
Auteure : Isabelle Savary — ISA (Integrative System Adapted)
Contact : visionbyisa@gmail.com | +1 514-991-4979
"""

import time
import itertools
from typing import Dict, List, Tuple

# ==============================================================================
# 1. DÉFINITION DU PROBLÈME NP DE COUVERTURE D'IMPACTS (CIBLE INCONNUE : 5^9)
# ==============================================================================
# 5 Causes possibles (C1..C5) agissant sur 9 Impacts globaux (I1..I9)
# Espace brut sans repère : 5^9 = 1 953 125 combinaisons possibles

CAUSES = [1, 2, 3, 4, 5]
IMPACTS = [1, 2, 3, 4, 5, 6, 7, 8, 9]

# Signatures attendues (Cotation chiffrée des impacts cibles par cause)
# Règle : Un impact requis doit être couvert (1). Un (-1) invalide la branche.
SIGNATURE_ATTENDUE: Dict[int, List[int]] = {
    1: [6, 8, 9],             # Attendu chiffré A = 3 (ex. [1, 0, 0] -> 33% connu)
    2: [],                    # Hors cible
    3: [1, 2, 4, 9],          # Attendu chiffré A = 4
    4: [1, 2, 5, 6, 8, 9],    # Attendu chiffré A = 6
    5: []                     # Hors cible
}

# Matrice terrain observée (1 = Validé, 0 = Non vérifié, -1 = Aucun bénéfice / Négatif)
MATRICE_TERRAIN: Dict[int, Dict[int, int]] = {
    1: {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 1, 7: 0, 8: 0, 9: 0},   # 1/3 = 33% connu
    2: {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0},   # 0% connu
    3: {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: -1},  # -1 sur I9 -> Clé négative immédiate !
    4: {1: 0, 2: 0, 3: 1, 4: 0, 5: 1, 6: 0, 7: 0, 8: 0, 9: 0},   # 1/6 = 16.7% utile
    5: {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0}    # 0% connu
}

# Facteurs humains (HEP : Human Error Probability) et Imprévus (U) par cause
FACTEURS_COGNITIFS: Dict[int, Tuple[float, float]] = {
    1: (0.05, 0.05),  # HEP = 5%, U = 5% (procédure claire)
    2: (0.35, 0.25),  # HEP = 35%, U = 25% (risque élevé)
    3: (0.15, 0.10),  # HEP = 15%, U = 10%
    4: (0.20, 0.15),  # HEP = 20%, U = 15%
    5: (0.40, 0.30)   # HEP = 40%, U = 30%
}


# ==============================================================================
# 2. MOTEUR ISA v4 : RELAIS P↓ <-> NP↑, LOCKS CARTÉSIENS & ÉLAGAGE (-1)
# ==============================================================================
def evaluer_lock_cause(cause: int) -> Tuple[str, float, float]:
    """
    Évalue un Lock cartésien (0 = point de décision) :
    - Calcule le taux de connaissance C = (cases à 1) / Attendu
    - Détecte toute clé négative (-1) qui raye immédiatement la branche
    - Intègre la pénalité HEP + U : Score(P↓) = C / (1 + HEP + U)
    """
    attendus = SIGNATURE_ATTENDUE[cause]
    if not attendus:
        return ("RAYE_HORS_CIBLE", 0.0, 0.0)

    valides = 0
    for imp in attendus:
        etat = MATRICE_TERRAIN[cause][imp]
        if etat == -1:
            # Règle d'élagage immédiat : une descente invalide devient une clé "ne pas aller là"
            return ("RAYE_CLE_NEGATIVE_(-1)", 0.0, 0.0)
        if etat == 1:
            valides += 1

    taux_connaissance = valides / len(attendus)
    hep, u = FACTEURS_COGNITIFS[cause]
    score_p = taux_connaissance / (1.0 + hep + u)
    fiabilite_humaine = 1.0 - (hep + u)

    return ("ACTIF_LOCK", score_p, fiabilite_humaine)


def executer_banc_essai_v4():
    print("=" * 72)
    print("BANC D'ESSAI ISA v4 — CIBLE INCONNUE (5^9) + LOCKS + HEP & IMPRÉVUS")
    print("Auteure : Isabelle Savary — ISA (Integrative System Adapted)")
    print("=" * 72)

    espace_brut = len(CAUSES) ** len(IMPACTS)
    print(f"\n[1] Espace combinatoire brut sans repère (5^9) : {espace_brut:,} chemins")

    t0 = time.perf_counter()
    cles_actives = []
    cles_rayees = []
    etats_explores = 0

    # Étape P↓ : Évaluation des Locks et génération des pistes accessibles
    print("\n[2] Descente P↓ et marquage des Locks (1 / 0 / -1) :")
    for c in CAUSES:
        etats_explores += 1
        statut, score, fiab = evaluer_lock_cause(c)
        attendu_nb = len(SIGNATURE_ATTENDUE[c])
        if statut == "ACTIF_LOCK":
            cles_actives.append((c, score, fiab))
            print(f"  -> Cause {c} : {statut} | Attendu = {attendu_nb} | "
                  f"Score P↓ = {score:.3f} | Fiabilité (1 - HEP - U) = {fiab*100:.0f}%")
        else:
            cles_rayees.append((c, statut))
            print(f"  -> Cause {c} : {statut} (Élagage immédiat -> 0 exploration)")

    # Étape NP↑ : Remontée et vérification sur les seules pistes actives
    print("\n[3] Remontée NP↑ sur les pistes déverrouillées :")
    cles_actives.sort(key=lambda x: x[1], reverse=True)
    for c, score, fiab in cles_actives:
        etats_explores += len(SIGNATURE_ATTENDUE[c])
        print(f"  -> Vérification NP↑ Cause {c} : impacts cibles {SIGNATURE_ATTENDUE[c]} "
              f"(Priorité Score = {score:.3f})")

    dt_ms = (time.perf_counter() - t0) * 1000
    facteur_reduction = espace_brut / max(1, etats_explores)

    print("\n" + "-" * 72)
    print(f"Chemins explorés (ISA v4) : {etats_explores} opérations (vs {espace_brut:,})")
    print(f"Facteur de réduction      : ÷ {facteur_reduction:,.0f}")
    print(f"Temps d'exécution         : {dt_ms:.4f} ms")
    print("-" * 72)


if __name__ == "__main__":
    executer_banc_essai_v4()
