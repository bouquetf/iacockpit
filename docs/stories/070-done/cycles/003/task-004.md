# Tâche 004 — B06, cycle 003

Du 28 décembre 2026 vers 23 h 30 au 29 vers 2 h 18. Branche `story/070`, base `9a7b13e6b45c4e80c31c3ef6788a1855d1164934`. Préparation a734q, revues r734q et i734q, correction a734fix, revues r734fix et i734fix. La coordination a lancé les suites sur Jenkins jetable.

## Reprise

La réservation 34 (copie d80abcca, dossier local `build/070/c3/q004`) a donné 25/26. Le contrôle obligatoire manquant a fait échouer le build comme prévu mais test_defects attendait la tâche Gradle absente du diagnostic. Le témoin gradle-observation.json montre deux formats. Le journal brut initial manque, donc la disparition de la ligne de progression reste une hypothèse. Les autres résultats de cette copie sont écartés du décompte final.

Extension du périmètre consignée au suivi. Dans `ci/evidence.py`, prise en compte du message explicite d’échec Gradle pour la tâche attendue du contrôle rapide manquant. Verdict inchangé. Régression dans `ci/test_broker.py`, trois sous-cas rouges puis 4/4 verts, journaux red et green sous `build/070/c3/a734fix`. Aucun affaiblissement des assertions. Aucun contrat HTTP modifié.

## Candidat et contrôles

Réservation 37, empreinte `a396897cf4258a8b5000767ce3c4d424a0229a026b4eeee129c4c35a5481ccfb`, copie Git locale sans distant `2b2dfa73d2bd22cf291c0a5c4d0bd6677eb96133`. Preuves locales sous `build/070/c3/q004b`. Vérification des 102 fichiers et 265 entrées avant et après les exécutions, avant mise à jour administrative des missions, reçus et prompts. Voir source.json, reserved-input.json et end-check.json. Images figées dans les dépendances du plan, JDK 25, pool 10.233.0.0/16, adaptation réseau locale infra et c2/metrics.

- Préparation 75 tests rapides réussis, contrôle ciblé de synchronisation réussi. Voir fast.log et target.log.
- `python -B build/070/c3/q004b/run.py` a exécuté dans la copie les trois commandes de runs.jsonl avec codes 0. Les cinq sélections cluster de cluster.json et ci.test_build donnent 26/26 en 2 730,224 s, dont test_defects. B09 hors sélection sur décision utilisateur uniquement pour Jenkins local, voir [006](task-006.md).
- `python -B -m unittest -v ci.test_qualification` donne 6/6 en 1 187,518 s. Pour C1 à C6, les preuves des rôles, du routage, des rejets, des relances et de TEST figurent dans cluster.log, qualification.log et qualification-verified.json. Vérification hors ligne de cinq archives dont les cas négatifs. Trois paquets contrôlés avec chacun 48 tests navigateur et 15 audits axe. Branche 297ab5fd, master 685cec99, échec de santé voulu 0c803e1f avec conservation de l’instance saine.
- `python -B -m ci.qualify_probe "$env:CI_CANDIDATE_SHA" --concurrency` sur la copie donne trois PASS et trois intervalles complets. Dans concurrent.log, main et review se chevauchent sur deux agents, puis main repart. Maximum un par branche et deux au total, zéro accès croisé échantillonné, marqueur divulgué ou ressource résiduelle. Inventaires conteneurs avant et après identiques.
- NFR-C-002, 003, 006, 007, 008, 010 et 011 à rapprocher du [protocole](../../non-fonctionnel.md), des preuves ci-dessus, de la réserve 006 et du [parcours clavier](task-007.md). B07 déjà revu au cycle précédent. Contrôles de story, missions et `git diff --check` réussis. Revue statique sans inspection IDE supplémentaire. Ces preuves locales ne valent ni promotion de la branche distante ni migration du Jenkins permanent.

Avis favorable de r734final (qa_execution) après revue indépendante des résultats sur les deux jobs. Approbation TEST simulée.
