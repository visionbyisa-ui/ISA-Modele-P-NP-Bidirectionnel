import time
from collections import deque

# ==============================================================================
# PROJET : ISA - Integrative System Adapted
# AUTEURE : Isabelle Savary (visionbyisa@gmail.com | +1 514-991-4979)
# OBJET : Banc d'essai comparatif — Rencontre bidirectionnelle jalonnée (P↓ = NP↑)
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. MOTEUR GÉNÉRIQUE : RENCONTRE BIDIRECTIONNELLE PAR REPÈRES (P↓ = NP↑)
# ------------------------------------------------------------------------------
def resoudre_bidirectionnel_reperes(etat_initial, etat_cible, regles_avant, regles_arriere, fonction_repere):
    """
    Exécute une recherche bidirectionnelle guidée par des repères d'état (invariants).
    Dès que le front descendant (P↓) et le front montant (NP↑) atteignent un repère
    commun, la jonction est établie en temps réduit.
    """
    debut = time.perf_counter()
    front_P = {etat_initial: [etat_initial]}      # Descente constructive P↓
    front_NP = {etat_cible: [etat_cible]}         # Remontée déductive NP↑
    reperes_P = {fonction_repere(etat_initial): etat_initial}
    reperes_NP = {fonction_repere(etat_cible): etat_cible}
    etats_explores = 0

    while front_P and front_NP:
        # Étape P↓ (Descente depuis l'état initial)
        nouveau_P = {}
        for etat, chemin in front_P.items():
            for voisin in regles_avant(etat):
                etats_explores += 1
                rep = fonction_repere(voisin)
                if rep in reperes_NP:  # COLLISION P↓ == NP↑ !
                    jonction = reperes_NP[rep]
                    chemin_complet = chemin + list(reversed(front_NP[jonction]))
                    return chemin_complet, etats_explores, time.perf_counter() - debut
                if voisin not in front_P and rep not in reperes_P:
                    nouveau_P[voisin] = chemin + [voisin]
                    reperes_P[rep] = voisin
        front_P = nouveau_P

        # Étape NP↑ (Remontée depuis la solution cible)
        nouveau_NP = {}
        for etat, chemin in front_NP.items():
            for precedent in regles_arriere(etat):
                etats_explores += 1
                rep = fonction_repere(precedent)
                if rep in reperes_P:   # COLLISION NP↑ == P↓ !
                    jonction = reperes_P[rep]
                    chemin_complet = front_P[jonction] + list(reversed(chemin))
                    return chemin_complet, etats_explores, time.perf_counter() - debut
                if precedent not in front_NP and rep not in reperes_NP:
                    nouveau_NP[precedent] = chemin + [precedent]
                    reperes_NP[rep] = precedent
        front_NP = nouveau_NP

    return None, etats_explores, time.perf_counter() - debut


# ------------------------------------------------------------------------------
# 2. TÉMOIN COMPARATIF : RECHERCHE UNIDIRECTIONNELLE CLASSIQUE (SANS REPÈRES)
# ------------------------------------------------------------------------------
def resoudre_classique_unidirectionnel(etat_initial, etat_cible, regles_avant):
    """
    Recherche en largeur (BFS) classique unidirectionnelle servant de référence.
    """
    debut = time.perf_counter()
    file = deque([(etat_initial, [etat_initial])])
    visites = {etat_initial}
    etats_explores = 0

    while file:
        etat, chemin = file.popleft()
        for voisin in regles_avant(etat):
            etats_explores += 1
            if voisin == etat_cible:
                return chemin + [voisin], etats_explores, time.perf_counter() - debut
            if voisin not in visites:
                visites.add(voisin)
                file.append((voisin, chemin + [voisin]))

    return None, etats_explores, time.perf_counter() - debut


# ------------------------------------------------------------------------------
# 3. EXÉCUTION DES BANC D'ESSAI (SCÉNARIO 1 : SAT BINAIRE | SCÉNARIO 2 : TSP)
# ------------------------------------------------------------------------------
if __name__ == "__main__":
    print("==========================================================================")
    print("BANC D'ESSAI : MODÈLE P↓ = NP↑ PAR REPÈRES D'ÉTAT (ISA)")
    print("==========================================================================\n")

    # --- SCÉNARIO 1 : SYSTÈME BINAIRE COUPLÉ (TYPE SAT / INTERRUPTEURS) ---
    N = 12  # Taille du système (2^12 = 4 096 états ; augmenter à 16 ou 18 pour tester l'échelle)
    dep_1 = tuple([0] * N)
    obj_1 = tuple([(i % 2) for i in range(N)])  # Cible alternée (0, 1, 0, 1...)

    def trans_binaire(e):
        return [tuple(e[:i] + (1 - e[i],) + e[i+1:]) for i in range(len(e))]

    _, exp_c1, t_c1 = resoudre_classique_unidirectionnel(dep_1, obj_1, trans_binaire)
    chemin_1, exp_r1, t_r1 = resoudre_bidirectionnel_reperes(
        dep_1, obj_1, trans_binaire, trans_binaire, lambda x: x
    )

    print(f"[SCÉNARIO 1] Système binaire couplé / SAT (N={N} variables, Espace = {2**N} états)")
    print(f"  - Recherche Classique (unidirectionnelle) : {exp_c1} états explorés ({t_c1*1000:.2f} ms)")
    print(f"  - Modèle P↓ = NP↑ (avec repères)          : {exp_r1} états explorés ({t_r1*1000:.2f} ms)")
    print(f"  -> Gain de réduction d'espace             : Facteur x{exp_c1 / max(1, exp_r1):.1f}")
    print(f"  -> Longueur du chemin solution            : {len(chemin_1) - 1} étapes\n")

    # --- SCÉNARIO 2 : ROUTAGE / VOYAGEUR DE COMMERCE (TSP 8 ÉTAPES = 40 320 ÉTATS) ---
    dep_2 = (0, 1, 2, 3, 4, 5, 6, 7)
    obj_2 = (7, 5, 3, 1, 6, 4, 2, 0)  # Tournée cible optimisée

    def trans_routage(perm):
        # Inversion de segment (mouvement 2-opt classique en routage TSP)
        voisins = []
        for i in range(len(perm)):
            for j in range(i + 2, len(perm) + 1):
                voisins.append(perm[:i] + tuple(reversed(perm[i:j])) + perm[j:])
        return voisins

    _, exp_c2, t_c2 = resoudre_classique_unidirectionnel(dep_2, obj_2, trans_routage)
    chemin_2, exp_r2, t_r2 = resoudre_bidirectionnel_reperes(
        dep_2, obj_2, trans_routage, trans_routage, lambda x: x
    )

    print(f"[SCÉNARIO 2] Routage / TSP 8 villes (Espace = 8! = 40 320 permutations)")
    print(f"  - Recherche Classique (unidirectionnelle) : {exp_c2} états explorés ({t_c2*1000:.2f} ms)")
    print(f"  - Modèle P↓ = NP↑ (avec repères)          : {exp_r2} états explorés ({t_r2*1000:.2f} ms)")
    print(f"  -> Gain de réduction d'espace             : Facteur x{exp_c2 / max(1, exp_r2):.1f}")
    print(f"  -> Longueur du chemin solution            : {len(chemin_2) - 1} étapes\n")
