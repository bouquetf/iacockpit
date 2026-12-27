# 008 — Préparation et vérification d’une équivalence d’inspection

Le 26 décembre dès 00 h 26, base 97325e7bd8df14c89da8e64073d6458e58071605, branche story/027-evidence. Le [constat D01](../../validation/2026-12-26-0014-97325e7/D01.md) distingue les attentes d’un témoin de celles du produit. Le retrait bilatéral du cycle 008 passait inaperçu sans attendu indépendant. La voie d’équivalence de la story exige une décision externe sur les preuves réelles. Elle ne s’obtient pas par comptage des fins.

## Changement

a8 fix_outillage a ajouté tools/inspection_inputs.py, tools/inspection_equivalence.py et tools/test_inspection_equivalence.py et complété le [guide](../../../../guides/workflow.md#préparer-et-vérifier-une-équivalence-dinspection-jetbrains). a8b a repris la comparaison, les tests et le guide. Empreintes SHA-256 abrégées des quatre fichiers finaux dans cet ordre, b9372d73d457b4d5, 70b5df42178bbea9, 201f2a3b333192d2, d7242a33c8194bdb. Préservation des travaux antérieurs et du profil IDE, aucun changement de la décision de promotion. Code et tests anglais.

Depuis la racine de confiance, python -B -m tools.inspection_equivalence prepare --target <sha> --directory <dossier privé>. Prépare une décision sans verdict, rapprochant l’inventaire réel des deux côtés et les pièces de complément. Les chevauchements, chemins étrangers, preuves absentes ou remplacées et incohérences de profil sont refusés. Les rapports doivent conserver chaque occurrence. La correspondance des niveaux Grazie nécessite une justification explicite. Après revue indépendante, verify avec les mêmes arguments, --approved <empreinte reçue séparément> et --output <répertoire neuf> vérifie à nouveau les entrées. Ajouter --combined pour un candidat combiné propre. Codes de vérification 0 sans régression, 1 avec régression, 2 si dossier non utilisable. Le reçu lie les sorties et la décision. Le contrôle ne prouve pas l’identité de l’émetteur du condensat ni la fidélité des déclarations aux rapports bruts. Le canal indépendant et la revue restent nécessaires.

## Contrôles du coordinateur

Python 3.13.7. Dépôts privés jetables, aucun service partagé. Première passe ciblée, une assertion erronée sur 37 car le lecteur CI vérifie aussi la commande. Correction et reprise 37 tests verts en 124,333 s puis 63 en 148,004 s. i8 qa_increment et r8 qa_statique ont identifié le traitement différent des déplacements modifiés. Reproduction Git par le coordinateur sur un renommage et une ligne ajoutée. Alerte stable localement, BLOCKED en CI. Reprise ciblée unique a8b. Les classements détaillés doivent désormais concorder lorsque les deux lecteurs diffèrent sur les déplacements.

- PYTHONPATH incluant tools pour les imports des anciennes suites, `python -B -m unittest tools.test_inspection_equivalence tools.test_diagnostics tools.test_validation_summary`, 41 tests en 130,486 s.
- Sans ajout au chemin Python, `python -B -m unittest discover -s tools`, 67 tests en 120,396 s. `python -I -B -m unittest discover -s tools -p test_inspection_equivalence.py`, 17 tests en 39,581 s. Les trois suites se recouvrent.
- `python -B -m unittest ci.test_ci.MonitorTest ci.test_broker.PromotionTests`, 39 tests en 22,452 s avant la reprise de l’adaptateur. Registre SQLite et lecteur CI inchangés. Aucun signal SQL historique reclassé.
- Codes 0 pour les suites finales, tools/workflow.py et git diff --check. Vérification distincte des espaces des nouveaux fichiers non suivis. Avertissements de fins de ligne sur ci/evidence.py et ci/test_build.py préexistants.

## Essai du brouillon réel avant audit

À 00 h 47, référence 07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347 et candidat 7b6681553604494fc2589fb9055be67aec3904c056449209e7b769825d55774e. Instantanés stables durant la mesure, invalidés par les documents suivants. Aucun rapport IDE ancien réattribué. Sur chaque côté, analyse XML de huit fichiers, cohérence des dépendances du verrou npm avec le manifeste et syntaxe des six scripts Kotlin via PSI 2.4.10 et du fichier Java par JavacTask.parse sous JDK 25.0.5.1, sans exécuter le contenu. Aucun défaut syntaxique et détection des témoins invalides (XML mal formé ou mauvaise racine, nom npm divergent, deux erreurs Kotlin et une Java). 1672 ms puis 1135 ms pour les contrôles complémentaires. Ces contrôles ne prouvent ni le typage ni l’équivalence de Project Default.

Préparation code 0, 460 puis 498 attendus au relevé, 444 puis 482 sans pièce et 16 de chaque côté avec complément syntaxique volontairement incomplet. Vérification sans approbation code 2, aucune sortie de qualification. Ne pas convertir ces compléments en attestations. La tâche d’outillage est distincte de la clôture de D01.
