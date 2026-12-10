ISA-Modele-P-NP-Bidirectionnel
Approche de Résolution par Rencontre Bidirectionnelle et Jalons d'État (Modèle P↓ = NP↑)

Auteure : Isabelle Savary — ISA (Integrative System Adapted)
Contact : visionbyisa@gmail.com | +1 514-991-4979

Présentation du protocole

Ce dépôt contient la note technique et le banc d'essai exécutable explorant la réduction de complexité combinatoire par rencontre bidirectionnelle jalonnée (P↓ = NP↑) et collecteur d'exceptions hiérarchique (k + 1 chemins au lieu de \(2^{k}\)).

Contenu du dépôt

• Protocole_Resolution_P_NP_ISA-v3.pdf : Cadre théorique, architecture décisionnelle et protocole expérimental complet.
• test_p_np_isa.py : Script Python prêt à exécuter (sans dépendance externe) comparant la recherche unidirectionnelle classique et le modèle P↓ = NP↑ sur deux scénarios (système binaire couplé de type SAT et routage TSP).

Exécution rapide

bash
python test_p_np_isa.py
Utilisez le code avec précaution.
