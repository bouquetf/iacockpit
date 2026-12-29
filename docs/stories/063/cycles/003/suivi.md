# Reprise de la story 063

Caracteriser puis corriger la couverture web du temoin Linux. Accord après le [bilan précédent](../002/bilan.md). Branche story/063 sur 0178e43, modifications préservées dans leur espace. Inventaire initial build/suite3/initial.txt. Tâche active 006 puis qualification 005 et 001. Pas de publication.

## Contrôles du 28 décembre 2026

Le [registre](missions.json) associe fix063 à fix063c3 et review063 à rev63c3. Les sources et consignes de build/inputs-12.json sur 0178e43 identifient le candidat. La revue indépendante de 006 est favorable à l’essai isolé. La vérification de la story signale une ancienne présentation des NFR, contrôlées dans les tâches. Les relevés privés du cycle se trouvent sous build/suite3. Les comparaisons errors-v1 des quatre paires passent sans régression avant le bilan.

## Reprise du 28 décembre

Le processus de validation a été interrompu après le succès des métadonnées et de l'annulation, pendant la quatrième tentative du scénario historique. Arrêt confirmé, aucune réservation globale active. Les deux conteneurs portant le couple propriétaire et tentative du journal et le projet Compose du port 51501 ont été retirés. Aucun service personnel touché. Plan 003 inchangé et inventaire initial conservé.

À 1 h 41, reprise du seul test ci.test_build.BuildTests.test_build_checks_history avec python -B -u build/suite3/recovery/probe.py build sur un nouveau projet. Même image 481233d00c75 et fichiers de build/inputs-12.json contrôlés. Les traces restent sous build/suite3/candidate et recovery. Les 18 tests de rapports passent en 0,782 s après levée du refus temporaire du bac à sable. Le contrôle Node et le workflow passent. Tâches 006, 001 et 005 en attente de la preuve commune et des avis indépendants.


## Résultats de la qualification isolée

Les trois tests sont ceux de la [consigne 005](../../story/task-005-done.md). Le harnais local utilise unittest, un sous-réseau dédié et un runner identifié par son contenu. Le candidat a été vérifié avant et après. Métadonnées en 85,326 s, sortie 0. Le scénario d'annulation est marqué ok après deux tentatives de 12,6 et 368,7 s. La commande initiale a été interrompue au scénario suivant, sans code global. Le 28 décembre à 1 h 52, l'historique termine avec code 0 en 665,955 s sur un nouveau projet. Les trois inventaires before et after dans build/suite3 concordent. Les deux images temporaires nommées dans les owner.txt ont été retirées après archivage des identifiants. Verrou désactivé.

Les avis reprise006 (qa_increment) et reprise005 (qa_accessibilite) sont favorables. Pour la tâche 006, fix063c3 a modifié ci/runner/step.sh et ci/test_report.py. rev63c3 a autorisé l'essai. Pour 001 et 005, la reprise ne change aucune source. Les missions enregistrées incluent des réservations inutilisées. Modèles, coûts et durées individuelles non relevés.

| Exigences | Résultat et preuve |
|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | Accès au rapport, liens et retour attendus. Douze parcours Playwright réussis à 320 et 1280 px dans candidate et recovery. |
| NFR-A-004 NFR-A-005 NFR-A-011 | Contraste attendu 4,5 pour 1, observé 8,89. Six mesures axe sans violation. Annonces réelles, masquage et zoom manuel non vérifiés. |
| NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-006 | Cloisonnement attendu. Deux lecteurs et refus croisés vérifiés dans test_build_checks_history. Filtrage couvert par les tests de rapports. |
| NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 | Reprise et états distincts attendus. Annulation, référence après relance, absence et zéro contrôlés par les trois scénarios et les 18 tests de rapports. |
| NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | Régression attendue absente. Contrôles Node, workflow, Groovy et Python réussis. Ancienne correspondance NFR de la story revue manuellement. |
| NFR-C-006 NFR-C-007 NFR-C-008 | Concordance et conservation attendues. 17 fichiers vérifiés, interrogation après arrêt des agents et verdict FAIL conservé après expiration dans history.log et ci/test_build.py. |
| NFR-C-010 NFR-C-011 | Isolation et nettoyage attendus. Inventaires identiques des conteneurs, volumes et réseaux. |

Reçus en préparation avant renommage des consignes et audit indépendant. Dernier index antérieur de 23 h 39. Pas de publication.


## Audit et limites de gouvernance

L'audit complet confié à storyvalidation063 concerne la story entière. La portée story-063-005 du registre initial désigne la qualification partagée, sans refléter toute l'étendue de l'audit et de la synthèse. La portée story-063-003 de reprise003 désigne le cycle et non une intervention sur la tâche 003. Les avis n'ont entraîné aucune écriture produit. L'audit comprend des passes locales, sans indépendance entre toutes les spécialités. Les coûts, appels et durées individuelles ne sont pas vérifiables.

La synthèse qasynthese063 et la revue de gouvernance reprise003 confirment le NO GO. Diagnostics après renommage dans build/reprise/1f2df2378804/lf, quatre paires sans régression sur les sources couvertes. Le périmètre exclut les scripts CI et le collecteur Java. Le [nouvel index](../../validation/2026-12-28-0157-0178e43/index.md) conserve les limites. Aucun changement de guide ou de journal.


qatrace063 confirme les 17 fichiers, les quatre documents figés et les six consignes du candidat. Les avis indépendants de trace, de gouvernance et de synthèse complètent les passes locales du rapport initial. La qualification globale reste ouverte depuis les deux premiers cycles. La reprise du témoin apporte une preuve nouvelle. Les tâches 007 et 008 précèdent 009. Aucune reprise sans nouvelle décision.
