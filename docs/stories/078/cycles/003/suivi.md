# Réorientation après la tentative 4e4f6526

Le 2 janvier 2027, le choix B demande de corriger les dérives de tâches terminées relevées sur la PR #102. La décision sur la couverture est close. La promotion de `5b399bb` reste bloquée. Aucun changement de droit de fusion, de retrait ou de déploiement.

Arbre dédié propre avant préparation. Le cycle 003 couvre la tâche 003 et au plus une reprise ciblée. Appliquer la [matrice](../../non-fonctionnel.md) et la politique errors-v1 sur la base `7eb046a`. Exiger le refus des trois dérives sans plan suivant, la reprise sur vraie création, zéro erreur supplémentaire et une validation indépendante. Aucun impact UI. Ne pas modifier les deux premiers cycles.

À 11 h 46, les tests et la relecture couvrent aussi l’ajout direct d’une tâche terminée. Clôture de 003 après contrôle de l’empreinte puis audit sur le diff complet.

Après contrôle strict de l’index `20270102-114715-5b399bb`, le bilan rend RENDRE_AVEC_RESERVES. La seule réserve concerne la couverture facultative de l’IDE. Vérification story-docs effectuée. Le changement de procédure et de CLI n’affecte aucun parcours de l’application. Le [guide de développement](../../../../guides/workflow.md#quand-demander-une-décision) est actualisé. Le guide fonctionnel et le changelog applicatif restent inchangés. La racine du plan a été normalisée en `.` après clôture.

Pendant la validation, master a avancé à `4406f0e`. L’audit reste rattaché à sa base d’origine. Rejouer les changements sur la nouvelle cible et vérifier à nouveau périmètre, empreintes, tests, qualification et lecture avant toute intégration.

b783 (story_bilan, 11 h 50 à 11 h 51) a rapproché le plan, les empreintes, le reçu et les trois avis en lecture seule. La synthèse concorde avec le résultat. Transmission effectuée avant la revue de livraison.

p783 (story_release, 11 h 51 à 11 h 52) a contrôlé en lecture seule les 14 fichiers indexés, la compilation, les fins de ligne et les preuves. Avis favorable au commit local. La clôture de #036 doit être conservée au rejeu.
