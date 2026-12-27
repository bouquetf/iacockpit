# D01 — revue automatique des originaux du cycle 005

Périmètre historique du [reçu 005](../005/task-004.md), avant 007. Coordinateur et d6 en lecture seule sur les sources, Python 3.13.7 standard, résultats auxiliaires privés. Les 1630 et 1735 objets des inventaires sont conformes aux empreintes individuelles des copies. Ces mesures n’attestent pas le candidat actuel.

## Chemins et indexation

L’analyse des journaux des deux racines retire uniquement le préfixe commun …/ après normalisation des séparateurs. Les 1607 et 1712 chemins complets relevés appartiennent aux inventaires respectifs. Le rapprochement avec le filtre de ci/review.py donne 444/460 et 467/483. Les mêmes seize chemins n’ont ni trace explicite Analyzing code in ni résultat XML localisé.

- Sous .idea, db-forest-config.xml, gradle.xml, inspectionProfiles/Project_Default.xml, jpa.xml, misc.xml, sqlDataSources.xml, sqldialects.xml et vcs.xml sont des configurations. Leur usage par l’IDE ne démontre pas une inspection.
- gradle/cycle.init.gradle.kts et gradle/invalid-conventions.init.gradle.kts ont chacun une mention par nom. Sous .agents/skills/solid-review/scripts et ia/skills/solid-review/scripts, duplicated-method-bodies.kts et solid-structure.kts ont deux mentions par nom, ambiguës entre les deux répertoires. Le traitement de scripts hors modules ne suffit pas.
- Aucune mention de web/package-lock.json (verrou généré, cause non établie) ni de web/tests/OutageAuthorizationService.java (source hors module, copiée par validate-ui.ps1 dans une image).

Preuve nouvelle dans les deux dossiers indexing-diagnostic. Chaque série de diagnostic-*.json contient neuf activités Scanning et six DumbIndexing, toutes avec updatingEnd et isCancelled faux. Les lignes idea.log de chargement des plugins intégrés puis personnalisés coïncident après retrait du préfixe de log (préfixes SHA-256 e8bf93c7510fe94b et 1ecf8a98c21538d5). Cela établit la fin des activités enregistrées sans garantir l’inspection de chaque fichier. Pour la suite, instrumenter sur copie isolée le parcours Inspect Code avec un relevé de fin par chemin et règle, y compris les motifs de non-applicabilité et l’état des index au lancement. Vérifier la concordance avec le profil et les modules. Un simple inventaire des fichiers chargés ou une liste de problèmes vide ne prouve pas une couverture complète.

## XML et règles

Inventaires privés inventory006-ref.json et inventory006-can.json, chemin, ligne, décalage, règle, niveau, attribut et appartenance au périmètre, sans description brute. Tous documents compris, 1220 entrées et 30 règles puis 1427 et 36. SHA-256 respectifs e8fee0336b54d328fa553088ec2c1289a6c8a0b8ee4a78354fbc30f8604bf271 et 82bdd2343715604edd8c8e0002b6660392e0a63aff9145e7f503c233037370ca.

Dans le périmètre, 21 puis 20 GRAMMAR_ERROR et une STYLE_SUGGESTION de chaque côté (docs/workflow-dev.html ligne 18). Les déclarations GrazieInspection et GrazieStyle de grazie.jar, META-INF/plugin.xml, confirment ces niveaux natifs. Project Default ne les redéfinit pas. Aucune correspondance validée avec weak, warning ou error. Conserver les niveaux et la décision en attente.

### Typage et affectations

PyTypeCheckerInspection passe de 22 à 30 avertissements. Vérification des arguments sur la copie historique.

- ci/qualify_probe.py 186, BuildTests hérite de TestCase et fournit wait_batch et assert_clean. En 192, 219 et 251, Registry fournit config.state de type Path à review_window.
- ci/test_build.py 1064 et 1066, Registry fournit history et reconcile. En 1067, le Broker retourné possède root.
- ci/test_cluster.py 253, l’objet rendu par __enter__ fournit request. L’empreinte de plusieurs appels à result est identique. Le rapprochement des lignes de code identifie le nouvel appel à la ligne 253, le compteur seul ne permet pas de le distinguer de la ligne 293.

PyUnboundLocalVariableInspection passe de 1 à 8 avertissements.

- ci/evidence.py 385, definition est affectée en 366 sous le même test de version, inchangée.
- ci/promotion.py 137 et 140, snapshots et report sont affectés pour le manifeste retenu, parcouru par identité parmi les deux phases après contrôle.
- ci/qualification_metrics.py 168, 171 et 172, la phase initiale obligatoire fournit digest et report avant sortie de boucle, le cas sans rapport est testé. Les exceptions interrompent cette lecture.
- ci/test_broker.py 523, record provient de la boucle non vide sur une ou deux phases. Le continue en 521 concerne la boucle interne.

Aucun chemin fautif établi par lecture. Les quinze signalements restent comptabilisés.

## Vérification SQLite

SQLite 3.50.4 en mémoire, deux bases indépendantes. Extraction par ast des chaînes SQL des copies, paramètres fictifs. Création v4 depuis la référence, insertion d’une ligne, vérification des lectures de ci/registry.py 28 et 47 puis migration 76–78, 80–85. Retour v4 avec les requêtes de ci/test_ci.py 254–258 puis, sur la seconde base, ci/test_broker.py 2195–2199. Deux séquences 4 → 5 → 4 réussies. PRAGMA user_version, table_info, index_list, index_info, sqlite_master et integrity_check vérifiés aux trois étapes.

- attempts en v4 contient id, repo, ref, sha, parent, job, detected, admitted, status, url, result. v5 ajoute pipeline, target_ref et target_sha, avec valeurs 026 et deux chaînes vides sur la ligne migrée. control conserve path, alias, port et stops.
- L’index unique partiel automatic porte sur repo, ref et sha, puis après suppression et recréation sur ces trois clés plus target_ref et target_sha. Le prédicat parent IS NULL est conservé aux trois étapes.

Les douze erreurs supplémentaires du XML ont été émises avec le dialecte PostgreSQL du projet, .idea/sqldialects.xml et modèle Flyway de .idea/sqlDataSources.xml. Les instructions concernées s’exécutent sous SQLite dans ce témoin. La divergence de modèle reste à traiter sans exclure ni reclasser de signal. Aucune nouvelle inspection, modification de profil ou validation humaine.
