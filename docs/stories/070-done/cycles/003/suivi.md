
21 h 35 — Série autorisée, base 9a7b13e, errors-v1 maintenu. Préserver les travaux et preuves précédentes (inventaire build/070/c3/before.txt). 005 essai 1/2, migration et concurrence. Puis 006, 007, 004 sur paquet corrigé, audit UI complet.


21 h 42 — 005 essai 1, candidat fad761d0ee73fc33ce1a4d2f49413095abf4ce0e112da75eecdf7b189fb877df. Six fichiers ci, diff a735/a735.diff. python -B -m unittest ci.test_ci.MonitorTest ci.test_sync code 0 (50), contrôle rapide r735.log code 0 (51 avec migration v4, 243 liens). r735 reproduit un retour masqué après relance B entre deux scans. Ancien A accepté à la décision, dernière TEST protégée. Ne pas clôturer. Essai 2 ciblé sur la cohérence des relances et le refus de réutiliser l'accord.


21 h 51 — 005 deuxième essai validé après reprise. Voir task-005.md. 006 premier essai, caractérisation sur exécuteurs réellement occupés avant correction éventuelle.


## Reprise du 28/12/2026 à 22 h 33

Pour le reste du cycle, appliquer la [procédure de reprise du workflow](https://github.com/bouquetf/iacockpit/blob/9a1e39702e752164d61ebb7a06ee6b06bfd0e578/docs/guides/workflow.md#interruption-pour-risque-cyber) et les règles de preuve IAFlow fa33bd1. Ces PR restent distinctes de la story. Conserver le plan initial et les seuils. Avant chaque contrôle, noter cible, empreinte, mission, ressources et rapport attendu. Conserver les résultats expurgés au fil de l’eau.

- 006 / B09 en attente après cyber_policy. Les quatre empreintes après correction correspondent à build/070/c3/a736/sha256.json sur la base 9a7b13e6. Le journal r736.log indique 52 tests rapides réussis. Les deux avis statiques autorisent seulement la suite des vérifications. Aucune preuve finale du correctif. Ne pas répéter ni redéléguer l’action refusée.
- Réserver les tests d’intrusion et la vérification sensible de 006 à l’opérateur autorisé. Pour NFR-C-006 et NFR-C-007, joindre date, cible isolée, SHA et empreinte du diff, résultat attendu et observé, référence des chronologies et inventaires expurgés. Le relecteur vérifie la correspondance au candidat. Une preuve manuelle ne remplace aucun test automatisé obligatoire.
- 007 reste indépendante et disponible pour la reprise du travail au clavier. Réconcilier les réservations et recalculer le plan avant exécution. 004 reste dépendante des preuves requises et de la qualification du candidat final. En audit, tout contrôle obligatoire indisponible maintient le NO GO. Aucun renommage ni clôture.
Reprise demandée le 28/12. Workflow 9a1e397 appliqué localement sans fusion. 007 essai 1, mission a737, base 9a7b13e, web intact, preuves build/070/c3/a737. Aucune réservation finale. 006 reste suspendue.

### Bilan intermédiaire après 007

Workflow intégré à master 19305e9 et IAFlow main 14ca8b6. Modifications du workflow appliquées au worktree local, sans réécrire la base ni le plan. Vérifier la réconciliation avec master à la livraison, notamment les largeurs de la story 072. Le PASS de la PR 60 concerne exclusivement le workflow.

007 terminée après revue indépendante. Voir [le reçu](task-007.md). 006 reste ouverte, le rapport de contrôle indépendant après correction n’est pas encore disponible. Canevas local sans verdict dans build/070/c3/manual-B09-template.json. Vérifier la portée et l’empreinte au retour, sans réexécuter le scénario refusé. Ne pas clôturer 006 sans les preuves obligatoires. 004 dépend de 006. Conserver les preuves séparées pour chaque paquet. Aucun GO, publication ou déploiement de la story.

### Décision de périmètre sur B09

L’utilisateur renonce au contrôle après correction de B09 pour l’usage prévu de Jenkins, exclusivement local et sans exposition réseau externe. Cette décision remplace la demande de rapport manuel ci-dessus. Ne plus solliciter ce rapport. Conserver le correctif, les tests et les observations antérieures. Le risque d’attribution après retrait ou expiration pendant l’attente reste non vérifié après correction. Réexaminer cette décision si le périmètre d’accès change.

Pour la qualification 004, distinguer ce cas des autres contrôles de la suite `ci.test_cluster`. Ne pas relancer B09 dans une invocation globale. Rapporter explicitement son exclusion et les résultats des autres contrôles. Cette décision ne vaut ni succès du test, ni dérogation générale aux contrôles d’autorisation, ni GO de la story.

006 clôturée administrativement avec réserve selon [le reçu](task-006.md). 004 reprise sur mandat explicite, correction du focus et de la liaison à inclure dans les paquets. Avant qualification, contrôler la copie synthétique, les images, les sous-réseaux et la réservation. Exclure uniquement test_authorization_after_executor_wait. Conserver les preuves dans build/070/c3/q004.

### 004 — première qualification du cycle 003

Réservation start 34, candidat c33789ad, copie d80abcca. Toutes les commandes ont terminé. 25/26, échec de test_defects dans check_skipped_control, rapport sans tâche en échec malgré le motif obligatoire. 6/6 sur la qualification, trois intervalles complets et mesure concurrente réussie. Pas de GO. Conserver les preuves build/070/c3/q004. B09 exclu sur décision utilisateur. Une reprise ciblée a734fix est autorisée sur ci/evidence.py et ci/test_broker.py pour le diagnostic de la tâche de contrôle Gradle. Aucun changement de verdict ni suppression de test. Nouvelle revue et réservation requises avant qualification.

### 004 — reprise et clôture locale

[Reçu](task-004.md) après correction du diagnostic et avis favorable r734final. Réservation 37, copie 2b2dfa73, 26/26, 6/6, trois intervalles complets et aucun résidu. B09 dispensé localement et non vérifié. Renommage à contenu constant. Lot épuisé, audit v703.

### Audit et documentation

[Audit](../../validation/2026-12-29-0221-9a7b13e/index.md) et contrôle strict réussis. Décision RENDRE_AVEC_RESERVES, voir [réserves](reserves.md). [Guide fonctionnel](../../../../functional/070.md) et [nouveautés](../../../../../CHANGELOG.md) actualisés, liens et entrée unique vérifiés, changelog.py --check réussi. Aucune migration permanente. B09 hors preuve. Rejouer sur la cible actualisée avant livraison. Simulation sur copies, conflits avec origin/master dans ci/README.md, docs/guides/workflow.md et web/tests/e2e/ui.test.ts.
