# Story 058 — NO GO

Le 29 décembre 2026 à partir de 17 h 53 (Paris), cycle 005, politique errors-v1. [Story](../../story.md) · [Plan](../../cycles/005/plan.json) · [Décision](../../cycles/005/suivi.md) · [Contrôles](../../qualite.md) · [Protocole](../../non-fonctionnel.md) · [Spécification CI](../../../../specification/ci-cd-locale.md) · [Exigences transversales](../../../../specification/exigences-non-fonctionnelles.md).

- Cause stable : qodana.offline.qualification-missing
- Cause stable : precommit.index.control-missing
- Blocage externe : oui

Le [cycle précédent](../2026-12-29-1726-0275a2f/index.md) et le [reçu SDK](../../cycles/005/task-002.md) confirment deux blocages. La sonde Windows reconnaît désormais Temurin IntelliJ et la jonction Scoop. Sous Linux, la compilation du témoin réussit, IntelliJ ne trouve pas temurin-25 au premier passage et réussit au second dans deux conteneurs neufs. Seuls les témoins synthétiques sont autorisés, sans réseau.

## Candidat

Worktree .worktrees/058, branche story/058, HEAD et merge-base master HEAD à 0275a2f0bf7aa7f0bd9c60e13d36b46a8bba9886. Index Git vide. Le diff local depuis cette base touche story-prepare-fr, le guide, la qualité et les tâches 001–003. Le statut détaillé inclut 001 renommée sans changement de contenu, 004 et 005 terminées, cycles et validations, qodana.yaml et six scripts Python non suivis. Aucun changement étranger repéré. Pas de preuve de build de confiance.

## Critères et tests

| Critère et tâches | Attendu et risque | Observation |
| --- | --- | --- |
| C1 · 001, 005 | Reprendre deux espaces sans écrasement après SDK absent puis rétabli | tools/test_workspace_check.py:171–255, Git réel et sondes simulées. Les tests couvrent les deux emplacements, les versions invalides et le changement de cible pendant lecture. Le refus si JVM implicite et plugins sans attestation est attendu. Préparation de ce poste non attestée. |
| C2 · 002 | Comparer les règles par langage et par niveau, obtenir les compléments sans publication | [Reçu](../../cycles/004/task-002.md), [mesures](../../cycles/004/measurements.json), tools/test_qodana_report.py:84–198. [Relevé Java 005](../../cycles/005/java.json) vérifié contre les occurrences Java de 004, 3 puis 4 avertissements selon le témoin. Empreinte brute du profil et image identiques. Java et Python partiels, B02. |
| C3 · 003 | Détecter le défaut indexé corrigé sur disque et suspendre sur dérive | tools/test_inspect_index.py:165,222–294. Index alternatif, modification de HEAD ou de l’index, y compris pendant écriture du cache. [Reçu](../../cycles/004/task-003.md) avec QDPY et complément simulé. B03. |
| C4 · 004, 003 | Réemploi exact, refus sur omission, CI indépendante | tools/test_inspect_index.py:179–221,263–294 et tools/test_qodana_report.py:280. Trois paires simulées, 1 171–1 209 ms puis 844–864 ms. B03 pour la chaîne réelle. |

Les corrections historiques B01 et B04 conservent leurs tests. Aucun élément nouveau ne motive leur réouverture. Les preuves Linux du cycle 003 restent historiques.

## Conception et risques

SRP et ISP, les sondes locales, la normalisation et la commande ont des responsabilités distinctes. OCP, LSP et DIP, le contrat externe plan/inspect permet la substitution des moteurs sous réserve de respecter les inventaires et l’isolation (tools/inspect_index.py:111–159). DRY, la classification et le blocage réutilisent diagnostics #056 inchangé. Le chemin du profil est dupliqué dans workspace_check.py:13 et ci/review.py:18, risque facultatif lors d’un renommage. KISS et YAGNI, aucune complexité superflue avérée ni anticipation sans mesure.

Le cache est remplacé atomiquement et l’index revérifié. Les tests de conversion couvrent conflit, nettoyage et reprise (tools/test_qodana_report.py:208–279). Le moteur externe reste responsable de son confinement. Les rapports et objets Git sont chargés en mémoire. Surveiller volume, pic mémoire, délai, taux de réemploi et échecs par phase sans données privées. Deux appels plan même à chaud, un inspect supplémentaire à froid, plafond de 900 s par appel. Aucun seuil de performance imposé. Vérifier la confidentialité de la commande de l’adaptateur incluse dans le rapport et le cache privé (tools/qodana_report.py:180–182). Aucun secret observé. La substitution de la table entière en cours de lecture et les descendants après timeout restent des pistes exploratoires.

## Diagnostics et commandes

Depuis la racine du candidat, suites et sondes du parent reprises sans relance. Aucun couple de diagnostics requis pour ce diff Python sous errors-v1. Inspection générale recommandée distincte de la comparaison obligatoire C2.

| Méthode et portée | Code | Erreurs / avertissements / faibles | Résultat et limites |
| --- | --- | --- | --- |
| Git 2.45.1.windows.1 diff --check, revue des ajouts | 0 | 0 / inconnus / sans objet | Code, commentaires et tests en anglais, guide en français |
| Python 3.13.7 -B -W always compile en mémoire | 0 | 0 / 0 / sans objet | Six scripts, aucun autre lint Python prescrit |
| Python 3.13.7, python -B -m unittest discover -s tools puis -s .agents/skills/story-loop-fr/scripts | 0 et 0 | 0 échec / inconnus / sans objet | Parent, 160 en 183,110 s et 16 en 0,873 s, build/cycle005. Dix tests SDK rapportés verts. Aucun ignoré signalé, rattachement au diff selon le parent |
| python -B tools/workspace_check.py --probe-gradle --ide-jdk-table avec table locale | 1 | inconnus | JDK 25 IntelliJ et Scoop, lanceur et démon 25, dépendances et réglages valides. JVM Gradle IDE implicite et cinq plugins sans confirmation |
| IDE get_file_problems errorsOnly=false | sans objet | aucun signalement / couverture inconnue | Parent, workspace_check.py et son test. Couverture complète du profil Project Default non attestée |
| Temurin Linux 25.0.5.1, javac --release 25 et inspection IntelliJ isolée | compilation réussie, deux séquences 1 puis 0 | 0 / 7 / 0 au second passage | SDK introuvable au premier passage. Après initialisation, fichiers et sévérités conformes aux mesures 004, tentatives DNS bloquées. Le parent a rejoué le script du guide sur deux nouveaux conteneurs et retrouvé les quatre empreintes XML et les sept occurrences après refus initial |
| Historique 004, QDJVM 263.8789 et QDPY 263.9295, Project Default, témoins isolés | 24 × 0 | 0 / 42 / 6 | Selon JSON expurgé. JVM 19 597–23 867 ms, Python 10 676–12 350 ms, pic conteneur 2 379 411 456 octets. Pas de généralisation au dépôt |
| Historique 004, inspect complémentaire sur témoins, images isolées | PyCharm 2 × 0, IntelliJ 2 × 1 | Python 0 / 0 / 1, Java inconnus | Parent, niveau faible Python confirmé, « 25 not found » en Java. SDK projet non établi |

## Matrice non fonctionnelle

| Source | Attendu | Observation sur le candidat |
| --- | --- | --- |
| NFR-S-002, NFR-S-004, NFR-S-006 | C1–C4, 001–003. Isoler, tracer et protéger | tools/test_inspect_index.py:151–152 vérifie la sortie expurgée. Réseau none déclaré, données de blocage absentes sur 12 lignes. Aucun journal privé relu. Confinement réel à confirmer B02/B03 |
| NFR-R-001, NFR-R-002, NFR-R-003, NFR-R-004, NFR-R-005 | C1–C4, 001–005. Préserver, rejouer, refuser les conflits et permettre la reprise | Deux espaces, conflits de publication, cache tronqué et mutations couverts ci-dessus. Code 2 sur indisponibilité. Chaîne réelle B03 |
| NFR-Q-001, NFR-Q-006, NFR-Q-007, NFR-Q-009 | C1–C4, 001–005. Compiler, revoir, éviter les cycles, tester les corrections | Syntaxe et revue ci-dessus. Dépendances vers diagnostics, inspection_inputs et ci.review sans retour constaté. Tests de dérive et de surcharge ajoutés, preuves avant correction limitées aux reçus |
| NFR-C-006, NFR-C-007, NFR-C-008 | C2–C4, 002–004. Rattacher, rejeter omission ou substitution, conserver les rapports | Mesures et empreintes historiques du cycle 004, complément Java concordant au second passage du cycle 005. Rapports expurgés et reçus conservés, association au candidat complet non établie B02/B03 |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004, NFR-W-005 | C1–C4, 001–005. Relier exigences, décisions et exclusions | Matrice et autorisation limitée ci-dessus. Aucune nouvelle exigence ou mesure exploratoire bloquante |
| NFR-W-007, NFR-W-008, NFR-W-009 | C1–C4, 001–005. Vérifier suites, fraîcheur et antériorité | Résultats ciblés et globaux du cycle 005. Pas de défaut antérieur étranger établi |

UI, navigation et accessibilité sans objet. Aucun écran, contrat HTTP, droit ou donnée applicative touché. Aucun parcours navigateur, migration, packaging, Checkstyle ou build Java/web requis. S1, S3, S7 concernent le serveur et C2, C3, C10, C11 du référentiel concernent le cluster inchangé.

## Gouvernance et synthèse

[Registre du cycle](../../cycles/005/missions.json) et [missions QA](missions.json). Mission sdka58 sur le candidat local, sessions individuelles sans historique en lecture seule, modèles et coûts non communiqués. Le coordinateur écrit uniquement ces quatre pièces. Contrôles de registre avant lancement par lot. Aucune commande réseau, aucun test relancé.

- 17 h 53–54, qa_perimetre et qa_metier. Carte et critères C1–C4 ci-dessus. L’index Git actuel ne comprend pas ces changements.
- 17 h 54–56, qa_architecture, qa_robustesse, qa_securite, qa_regression et qa_performance. Contrat de réemploi plus strict, appelant adapté. Aucune rupture #056 constatée. Limites de confidentialité et de mesure ci-dessus. Le pic mémoire du conteneur est disponible dans measurements.json, le pic du processus sur le dépôt reste inconnu.
- 17 h 56–57, qa_couverture. Confirmer le refus puis la reprise avec une jonction réelle en cours de changement, et l’invalidation du cache sur changement de SDK. Scénarios exploratoires. Les tests actuels simulent le changement de cible.
- 17 h 57–58, qa_statique, qa_execution et qa_nonfunctional. Reçus et résultats du parent. Compilation des scripts sans sortie de diagnostic, couverture IDE partielle. Vague 5 exclue.
  qa_nonfunctional relève que java.json ne prouve pas C1. Cette pièce concerne C2. Les deux espaces, le retrait puis le rétablissement du SDK et les empreintes avant et après figurent dans tools/test_workspace_check.py:230–243, avec sondes simulées. Les trois paires de mesures du cycle 004 ne donnent pas les délais du SDK 005.
- 17 h 58–59, qa_trace confirme B02 et B03 persistantes depuis 003 et 004. Les suites sont rattachées au candidat par le suivi du parent, sans empreinte indépendante. qa_governance confirme la séparation des mandats. Le plan 005, tentative 1 après autorisation, conserve la politique du document qualité 004. Le guide et les reçus ont été complétés par le parent. Pas de changement de code signalé pendant les revues.
- Limite de mandat communiquée au parent. Malgré la consigne de ne pas lire de journaux privés, qa_execution cite les résultats finaux des deux rapports de suites build/cycle005 classés privés dans le suivi. Aucune donnée sensible remontée. Étendue de la consultation non vérifiée. Le verdict s’appuie sur le reçu du parent. Aucun accès supplémentaire demandé.
- 17 h 59, qa_synthese recommande NO GO et une revue humaine de la provenance des sorties. Une citation ne démontre pas à elle seule une lecture de journaux privés. Avis retenu. Les sept niveaux WARNING sont informatifs sous errors-v1. Le blocage produit tient à la couverture et au circuit incomplets. Revoir humainement les exports et le protocole de confinement avant activation.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B02](B02.md) | P1 | Contrôle bloqué | fix_outillage | — | Qualifier les moteurs hors réseau |
| [B03](B03.md) | P1 | Contrôle bloqué | story_realisation | [B02](B02.md) | Valider le contrôle intégré avec l’adaptateur complet |

## Conversion

B02 → 002 après 001 terminée. B03 → 003 après 002 et 004, cette dernière terminée. Réemploi des deux tâches ouvertes sans création ni modification. Les liens historiques restent valides. Première tâche structurelle [002](../../story/task-002-done.md), sous réserve de disposer du SDK et des moteurs requis dans le cadre autorisé. Aucune exécution pendant cet audit.

Reprise indicative après levée du blocage et autorisation explicite.

`$validation-workflow-fr story 058 base master avec corrections fiche docs/stories/058/validation/2026-12-29-1753-0275a2f/B02.md`

À 17 h 59, qa_planification confirme le réemploi et les dépendances. Contrôles simple et --strict à 0, ordre 002 puis 003, prochain numéro 006. Workflow à 0 avec rapprochement NFR manuel pour cette story historique. Liens vérifiés, git diff --check à 0 et index Git vide. Audit d’environ sept minutes sur douze prévues. Joindre les fiches courantes aux prompts historiques lors de la reprise.
