# Tâche 002 terminée — B01 B02

28 décembre de 16 h 37 à 16 h 54, 17 minutes, story/070 HEAD 9a7b13e, candidat f1108687e2e3519c81682037127cf0cba9ef1d1ec5904ff5ea712865855c131c. Auteur story_realisation a722 jusqu’à 16 h 44, relectures qa_robustesse r722 et qa_increment i722 favorables avant intégration à 16 h 46. Contextes distincts, pas de substitution. Modèles et coûts non exposés. Changements limités à ci/jenkins/Jenkinsfile, ci/broker.py, ci/test_ci.py, ci/test_cluster.py et ci/test_broker.py. Anglais vérifié.

Le contrôleur date la réservation et la sortie effective du timeout avec la même horloge y compris sur interruption. Plus de calcul par timestamp + durée. Le courtier sépare motif fermé et empreinte. Les deux jobs indiquent le motif textuel avant arrêt. Une tentative sans marqueur peut rester indéterminée. Un rapport hors limite de 64 Kio conserve la cause exacte hors ligne mais peut générer un repli générique en console selon r722. À documenter et caractériser lors de la qualification.

Preuves sous build/070/c2. Tests avant et après et commandes exactes dans a722/commands.txt et journaux red.log (code 1) puis final.log (14 réussites, code 0). Rejeu indépendant i722 sur méthodes antérieures en mémoire puis candidat. Plan synchronisé, python -B build/070/c2/check.py r722 fast ci.test_broker, code 0, 130 réussites en 67,645 s et 153 liens. Empreinte relue avant phase ciblée. Piles Docker isolées avec surcharge locale des sous-réseaux comme au cycle 001. Exécutions distinctes sans cumul.

- python -B -m unittest ci.test_sync ci.test_ci ci.test_cluster — 56/56 en 342,936 s, code 0, 002.log.
- python -B -m unittest ci.test_broker — 83/83 en 43,037 s, code 0, 002broker.log.
- python -B tools/workflow.py --story 070 et git diff --check — codes 0, cartographie NFR manuelle. Aucune nouvelle erreur statique constatée, inspection IDE non mesurée.

NFR-C-002 et 003 — pic attendu et observé de deux, branches simultanées et relance sérialisée avec master. Après perte d’agent, trois arrêts concordants et relance de 15 086 ms entre 15 000 et 25 000 ms exclus à droite, rejet de 14 999 et 25 000 ms.
NFR-C-006 et 007 — refus avant allocation, contrôles du rejeu et redémarrage, mauvaise réponse refusée, promotion à vérifier séparément en 003.
NFR-C-008 — conflit et indisponibilité distingués, lecture hors ligne sans secret sur Jenkins et courtier réels, runner simulé.
NFR-C-010 et 011 — séparation des réseaux et volumes contrôlée sur cluster, inventaires initial.txt et after002.txt identiques, 16 éléments préexistants. Pas de déploiement.

Destination story/task-002-done.md après vérification de l’empreinte. Aucun exemple associé.
