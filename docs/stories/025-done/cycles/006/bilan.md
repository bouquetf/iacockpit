# Story 025 — Cycle 006 — GO avec réserves

Tentative 2/2, environ 46 minutes du 22 décembre à 23 h 25 au 23 décembre à 00 h 11. Sur story/025-ci à 8661456 avec modifications locales, [audit](../../validation/20261223-0008-8661456/index.md) et [décision](resultat.json) concordent. Les cinq critères obligatoires d’admission des métadonnées dans Jenkins sont couverts. Les cinq constats du [cycle 005](../005/bilan.md) sont levés.

[011](task-011.md) résout B05 et Q02 après une reprise pour couvrir une seconde fenêtre de disparition de la référence Git. [012](task-012.md) résout B06 et préserve le suivi après une réponse de file invalide. [013](task-013.md) résout Q03 et vérifie le budget après redémarrage. [005](task-005.md) résout Q01 sur 21 fichiers sans diagnostic.

29 tests réussis sans saut en 122,120 s. Huit admissions, maximum à chaud de 1,818 s sous 60 s, pic de deux et aucun chevauchement par branche ou agent. Après 12 s d’activité, expiration à 30,579 s. Le budget de 1 800 s est testé en accéléré. Le scénario de recréation ne suit pas le job en file jusqu’à sa fin. L’analyse sémantique Groovy reste non démontrée malgré l’exécution réelle du pipeline. Attendre la sortie de l’observateur après stop. Le build applicatif relève de 026.

Mandats déclarés respectés, contextes distincts. Coûts et isolation technique hors bac non vérifiables. [M03](../../validation/20261223-0008-8661456/M03.md) reste facultative. Une chaîne inconnue peut figer le suivi sur double de test. Vérifier les extensions légitimes avant toute restriction, tâche 014.

[Guide fonctionnel](../../../../functional/025.md) et [nouveautés](../../../../../CHANGELOG.md) actualisés.
