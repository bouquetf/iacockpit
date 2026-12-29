# Story 058 — GO avec réserves

Le contrôle manuel sur témoins satisfait les quatre critères. Ce verdict ne valide ni l’activation sur le dépôt réel ni une substitution générale à IntelliJ. Les réserves de livraison sont facultatives.

Le 29 décembre 2026 à partir de 18 h 45 (Paris), [cycle 007](../../cycles/007/plan.json), politique errors-v1. [Story](../../story.md) · [Contrôles](../../qualite.md) · [Protocole](../../non-fonctionnel.md) · [Spécification CI](../../../../specification/ci-cd-locale.md) · [NFR](../../../../specification/exigences-non-fonctionnelles.md) · [Édition précédente](../2026-12-29-1819-8da62e5/index.md).

## Candidat

Worktree .worktrees/058, branche story/058, HEAD et base commune master 8da62e5c14d3d8f4fb594a3a889e08fc0ff38be4. Index vide. Modifications locales de la préparation, du guide, de la qualité et des tâches 002 et 003. 001 renommée sans changement de contenu (objet c8226323 vérifié). Hors index, quatre modules et leurs quatre tests, qodana.yaml, tâches terminées 001, 004 et 005, dossiers de cycles et de validation. Ces fichiers doivent être pris en compte lors de la revue de livraison. Aucun changement étranger repéré. SHA-256 abrégés module/test à la revue, workspace_check 6e7151976c94/a502376a5acd, qodana_report 18c6d57b2d29/ef3de2fa1c04, inspect_index 4d23843e4a96/2fcb79ee4c70, inspection_adapter 647a65f5f976/13249b9f4378. [Empreintes du candidat](../../cycles/007/candidate.json) concordantes.

## Matrice des critères

| Critère et tâches | Attendu et risque | Observation |
| --- | --- | --- |
| C1 · 001, 005 | Reprise après absence de SDK, conservation des fichiers | .agents/skills/story-prepare-fr/SKILL.md:15 et tools/workspace_check.py:149-200 vérifient le checkout et les installations séparément. tools/test_workspace_check.py:171-255 couvre deux espaces Git avec sondes simulées. [Poste 005](../../cycles/005/task-002.md) non revérifié, JVM Gradle implicite et plugins à confirmer sur chaque poste. [B04](../../cycles/003/task-005.md) traité, preuve Linux historique. |
| C2 · 002 | Comparer les règles par langage et gravité, imposer les compléments sur écart | [Reçu 002](../../cycles/007/task-002.md), [matrice](../../cycles/007/matrix.json), [guide](../../../../guides/workflow.md#couverture-observée-sur-les-témoins-du-cycle-007). Avertissement faible Python concordant. Java, sept accords sur huit exports 006, doublon XML natif refusé même si partagé, puis absence de doublon avec un processeur visible. tools/test_qodana_report.py:66-156,243-287 couvre positions, niveaux, omission et substitution de règle réservée à l’IDE. |
| C3 · 003 | Préparer HEAD et index malgré les corrections sur disque, bloquer le défaut, suspendre sur dérive | [Reçu 003](../../cycles/007/task-003.md) et [huit vérifications](../../cycles/007/index-verified.json). XML Java réel et SARIF Python/HTML réel importés sur dépôt jetable. Défaut HTML indexé bloqué en 703 ms, code 1, avec un avertissement et un faible. Dérive code 2. tools/test_inspect_index.py:189-253,295-344,359-388 couvre index alternatif, mutation et reprise. Comparaison story conservée via tools/qodana_report.py:289 et diagnostics. |
| C4 · 003, 004 | Réemploi exact, attente sur panne, CI indépendante | Première décision en 803 ms, réemploi 476 ms, pièce altérée 287 ms code 2, restaurée 537 ms code 0. Interruption 309 ms code 2, reprise 675 ms code 1. tools/test_inspection_adapter.py:67-160 et tools/test_inspect_index.py:245-287,329-393. B01 traité, les attentes indépendantes restent imposées par tools/qodana_report.py:34-57. Aucun hook installé. |

## Comparaison des moteurs et mesures

Les [versions, conditions Community et commandes](../../../../guides/workflow.md#qualifier-qodana-sur-un-poste-isolé) concernent uniquement les témoins synthétiques autorisés. Réseau none. Temurin Linux 25.0.5.1, Project Default 592fa944950d, images Community JVM 68b958e80146 et Python e6c1ac219b96. Les erreurs ci-dessous sont dans les témoins. Aucune classification de régression du produit n’en découle.

| Moteur et mode | Sorties | Erreurs / avertissements / faibles | Preuve |
| --- | --- | --- | --- |
| IntelliJ 263.8789 et PyCharm 263.9295, inspect | 4 × 0 | 4 / 13 / 4 | Matrice 007, références et défauts cumulés |
| Qodana JVM natif 263.8789 | 2 × 1 puis 2 × 0 | inconnus sur échec, puis 1 / 9 / 2 | Table SDK absente puis initialisation explicite |
| Qodana Python natif 263.9295 | 2 × 0 | 3 / 3 / 1 | Matrice 007, vérification d’offre d’essai bloquée |
| IntelliJ, série ciblée | 12 × 0 | 6 / 30 / 0 | [Durées](../../cycles/007/timings.json), 12 737–34 921 ms, médianes froid puis chaud 33 705 et 13 128,5 ms, pic 1 294 680 064 octets |
| Qodana Python, série ciblée | 12 × 0 | 6 / 6 / 6 | 12 474–14 045 ms, médianes 13 449 et 13 484 ms, pic 1 159 127 040 octets |

Trois paires par état et moteur ciblé sur huit fichiers. Quatre CPU au maximum, un processeur visible de la JVM, warmup IntelliJ inclus à froid. Pics cumulatifs par paire. Aucun doublon, aucune contention Jenkins détectée lors des sondes. Aucun gain à chaud établi pour Qodana. Le délai interne de décision exclut lancement Python, collecte et revue. Aucun budget approuvé. Les [mesures 004](../../cycles/004/measurements.json) de Qodana JVM sont historiques. Le parent signale zéro volume SDK ou conteneur des images restant.

## Conception et risques

- S et O. Sondes, normalisation et arbitrage séparés. Le collecteur est remplaçable via plan et inspect (tools/inspect_index.py:111).
- L et I. Les inventaires doivent satisfaire le plan avant normalisation. Interfaces limitées aux deux phases. Les tests de permutation vérifient le refus.
- D. Git et le processus externe relèvent du CLI. La classification reste dans diagnostics et ci.review. Aucun cycle d’import relevé.
- DRY. La relecture a révélé la divergence de validation de JAVA_VERSION pour 25.invalid. Le candidat final aligne tools/inspection_adapter.py:88-89 et workspace_check.py:90-95 en gardant l’adaptateur autonome. La comparaison des renommages réutilise ci.review.moves.
- KISS et YAGNI. Comparaison explicite des coordonnées UTF-16 sans moteur supplémentaire. La lecture de tous les objets Git en mémoire mérite une mesure à plus grande échelle. Suivre pic mémoire, attentes par phase et taux de réemploi.
- Les répertoires privés de l’adaptateur et du cache doivent être protégés contre l’écriture de tiers. Les empreintes vérifient les fichiers et ne certifient pas l’émetteur. Reprendre toute préparation interrompue dans un nouveau dossier. Tester ultérieurement une coupure pendant l’écriture de request.json.

## Exigences non fonctionnelles

| Références | Attendu | Observation et limites |
| --- | --- | --- |
| NFR-S-002, NFR-S-004, NFR-S-006 | C1-C4, 001-003. Isolation, traçabilité, protection | tools/inspection_adapter.py:41-58,131-148 et contrôles sur pièces modifiées. Tentatives bloquées consignées et admises pour ces témoins. Aucune publication rapportée. Droits des répertoires et provenance à vérifier avant emploi réel. |
| NFR-R-001, NFR-R-002, NFR-R-003, NFR-R-004, NFR-R-005 | C1-C4, 001-005. Préservation, concurrence, reprise | Deux espaces et reprise sur indisponibilité ci-dessus. tools/test_qodana_report.py:338-384 vérifie création exclusive et absence de rapport partiel. |
| NFR-Q-001, NFR-Q-006, NFR-Q-007, NFR-Q-009 | C1-C4, 001-005. Compilation, conception, frontières, non-régression | Revue ci-dessus et suites ci-dessous. Tests de doublons et de substitution. Reproduction préalable rapportée par les auteurs. |
| NFR-C-006, NFR-C-007, NFR-C-008 | C2-C4, 002-004. Rattacher, rejeter omission ou substitution, conserver les rapports | Empreintes des entrées dans la matrice. Tests de remplacement de pièces et d’omission de règle. Reçus expurgés conservés. Pas de promotion ni build de confiance. |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004, NFR-W-005 | C1-C4, 001-005. Justifier choix et exclusions | Présentes matrices, autorisation limitée aux témoins et décisions du [suivi](../../cycles/007/suivi.md). |
| NFR-W-007, NFR-W-008, NFR-W-009 | C1-C4, 001-005. Suites, fraîcheur et antériorité | Preuves par état ci-dessous. Aucune régression antérieure hors périmètre établie. |

UI, navigation et accessibilité sans objet. Aucun écran, contrat HTTP, droit ou donnée applicative touché. Aucun parcours navigateur, migration, packaging, Checkstyle ou build Java/web requis. NFR-A et E concernent le produit, S1, S3 et S7 le serveur, C2, C3, C10 et C11 le cluster inchangé.

## Contrôles de la révision finale

| Outil et méthode à la racine | Code | Erreurs / avertissements / faibles | Preuve et portée |
| --- | --- | --- | --- |
| Python 3.13.7 -B -Wall, compile() en mémoire | 0 | 0 / 0 / sans objet | Huit fichiers de candidate.json, qa_statique. Code, commentaires et tests en anglais. |
| python -B -m unittest discover -s tools puis -s .agents/skills/story-loop-fr/scripts | 0 et 0 | 0 échec / inconnus / sans objet | Parent, 184 en 236,710 s et 16 en 0,890 s. Les 183 de la première série sont remplacés. Aucune consultation des journaux privés ou preuve indépendante des omissions. |
| python -B -m unittest tools.test_qodana_report puis trois contrôles ciblés du delta | 0 et 0 | 0 échec / inconnus / sans objet | 23 tests en 0,386 s puis renommage, règles et version JDK selon reçus 002 et 003. |
| IDE get_file_problems errorsOnly=false | sans objet | inconnus | Parent, liste vide sur six Python puis les quatre retouchés. Projet principal, profil et plugins non certifiés sur ce worktree. |
| python -B tools/workflow.py --story 058 et git diff --check | 0 et 0 | aucun échec | Contrôles du parent et du coordinateur. |

La demande de qa_statique de vérifier les rapports complets relève de la livraison globale. Pour cette story Python, aucune paire Java ou web obligatoire à comparer sous errors-v1. Le profil IDE est recommandé pour les scripts. Les essais IDE exigés par C2 figurent séparément dans la matrice. Aucune relance de comparaison en attente.

## Gouvernance et synthèse

[Registre du cycle](../../cycles/007/missions.json) et [missions QA](missions.json). Mission loca58 commencée à 18 h 45, enveloppe portée à 30 minutes. Agents en lecture seule sur le worktree déclaré, modèles et coûts non communiqués. Contrôles de registres par lot. Seuls missions.json et index.md relèvent du coordinateur d’audit. Aucune correction déléguée par l’audit.

- 18 h 45–49. qa_perimetre et qa_metier, puis qa_architecture, qa_robustesse, qa_securite, qa_regression et qa_performance en lots de deux, puis qa_couverture. Contextes sans historique. L’activation réelle reste exclue. Les deux défauts signalés sur le renommage exact et le JDK ont été reproduits puis corrigés séparément sous mandat du parent.
- 18 h 50–52. Relecture des quatre fichiers du delta. Nouveau contexte de périmètre, puis limite de création atteinte à qa_metier. Reprise des sept autres lecteurs chacun dans son rôle. Les pertes de règle et d’obligation IDE sur renommage exact suspendent désormais le verdict avant le cache (tools/inspect_index.py:121-141, tools/test_inspect_index.py:359-367). Les deux réserves de code sont levées. Essais complémentaires facultatifs sur renommage ambigu et déclaration de version contradictoire.
- Dès 18 h 52. Nouveaux contextes qa_statique puis qa_execution et qa_nonfunctional. Reçus et compilation ci-dessus. Vague 5 exclue.
- Dès 18 h 55. qa_governance ne relève aucun dépassement avéré. d7perimetre est le nouveau lecteur. Chaque autre d7 reprend son v7 homonyme (metier, architecture, robustesse, securite, regression, performance, couverture). Les registres sont valides. Durées individuelles, frais, appels externes et isolation effective non certifiés par les déclarations.
- qa_trace confirme la cohérence des 23 identifiants NFR et des huit empreintes. En [005](../2026-12-29-1753-0275a2f/index.md), démarrage Linux incertain au premier passage. En 006, démarrage après initialisation mais divergence native. En 007, positions et doublons contrôlés et mesures répétées. Le prototype 004 repris en 005 et 006 est remplacé par la preuve récente sur pièces réelles. La CI indépendante reste à exécuter au stade de livraison.
- À 18 h 58, qa_synthese recommande GO avec réserves sur témoins uniquement. Avis retenu. Aucun changement imprévu relevé, index Git vide.

## Décision sur les fiches

- [B02](../2026-12-29-1819-8da62e5/B02.md) → 002. Critère C2 démontré sur les témoins. Le doublon natif est localisé et entraîne le refus. Les écarts Java et Gradle, web, données et scripts sont documentés. Les règles réservées à l’IDE ne peuvent pas être remplacées par une source Qodana dans un inventaire approuvé (tools/qodana_report.py:231-258). La comparaison ne conclut à aucune équivalence globale.
- [B03](../2026-12-29-1819-8da62e5/B03.md) → 003 après 002 et 004. Les exports IDE et Qodana sur les mêmes instantanés ont remplacé le complément simulé. Le mode anticipé sépare la collecte et son import. L’approbation d’essai ne vaut pas homologation pour un dépôt réel. Les dérives et interruptions provoquent l’attente.
- Aucune fiche ouverte, aucune nouvelle tâche ni conversion. 002 puis 003 proposées à la clôture par le parent. B01 et B04 sans régression démontrée.

**Réserves facultatives pour la livraison de l’outillage.** Surveiller les volumes, la stabilité des positions et la précision des diagnostics d’interruption. Avant toute activation sur sources réelles, conserver la revue indépendante des règles, des inventaires et des droits locaux. Maintenir les compléments IntelliJ sur les deux côtés, notamment pour le contexte Gradle, les plugins web et les bases de données. Toute pièce obligatoire manquante suspend le contrôle. Aucun essai sur le dépôt réel, aucune installation de hook, aucun lancement de CI ou autorisation de publier.

Contrôles simple et strict de validation-tasks-fr réussis avant clôture, ordre 002 puis 003, prochain numéro 006. Aucune tâche générée. Vérification manuelle des NFR de la story historique. Durée de coordination environ treize minutes.
