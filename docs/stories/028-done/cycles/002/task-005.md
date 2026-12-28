# Tâche 005 · Ouverte

Candidat local story/028 sur 0745fbc, cycle 002. Mandats [registre](missions.json), modèle non communiqué.
a5 story_realisation depuis 2026-12-27 14:09:45, délai jusqu’au reçu 280 s (attente incluse).
r5 qa_robustesse depuis 2026-12-27 14:11:26, délai jusqu’au reçu 178 s (attente incluse).

B03, relecture défavorable. Aucune modification de la sonde. python -B -m build.wave2.a5-check et python -B tools/workflow.py --story 028 codes 0. build/wave2/a5-B03.md établit que seule la commande explicite --promotion dans ci/evidence.py inscrit le PASS. Le watcher consomme la file sans produire la décision. Le contrôle de file vide ne prouve aucune activation. La sonde probe4.log réussit avec reçus simulés. Le vrai contrôleur producteur est distinct. Pas de nouvelle tentative sur la seule sonde, le raccordement exige une décision distincte.
Le test du redémarrage BuildTests.test_targeted_builds_after_observer_restart est lancé sur pile jetable par python -B build/wave2/lanes.py BuildTests.test_targeted_builds_after_observer_restart avec sous-réseaux explicites. Le contrôle a5-intervals.py retourne initialement 1 faute de fin du journal. Consulter le suivi pour le résultat final.
C2 C3 C6 C7 C8, NFR-C-002 C-003 C-006 C-007 C-008 C-010 C-011 R-002 R-003 S-006. L’isolation et les refus sont vérifiés séparément. La chaîne complète depuis le reçu indépendant, le rejeu simultané et la survie à l’arrêt du producteur ne sont pas démontrés.

[Prompt](../../story/task-005-done.md)
