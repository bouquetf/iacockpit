# Story 058 — Audit intégral — NO GO

27 décembre 2026 à 14 h 17, heure locale. [Story](../../story.md), [plan 002](../../cycles/002/plan.json), [contrôles](../../cycles/002/qualite.md), [protocole](../../cycles/002/non-fonctionnel.md), [spécification CI](../../../../specification/ci-cd-locale.md), [NFR](../../../../specification/exigences-non-fonctionnelles.md). Politique errors-v1.

- Cause stable : qodana.offline.qualification-missing
- Cause stable : precommit.index.control-missing
- Cause stable : ci.python.platform-skip

La qualification Qodana reste partielle et le précommit manque. Une nouvelle régression certaine empêcherait la suite Python de satisfaire le contrôle quick. Ce dernier point peut être traité indépendamment. Maintenir les inspections IntelliJ et la désactivation de Qodana. Aucune nouvelle activation ni publication.

## Candidat et comparaison

Racine .worktrees/058, branche story/058, HEAD et git merge-base 0745fbc HEAD identiques, 0745fbc9305d2218b3541423e60d4cad73174a65. La base indicative 9664d2d des décisions recopiées est dépassée. Git diff --cached vide. Git diff et git diff 0745fbc couvrent story-prepare-fr, le guide workflow et les prompts 001 à 003. Git status --short --untracked-files=all ajoute les quatre scripts Python, qodana.yaml, 001 et 004 terminées et les documents des cycles et audits. Aucun changement étranger repéré. Les prompts, reçus et rapports sont distincts du produit.

Les 16 entrées de build/wave2/review.json concordent par SHA-256 avant publication de ce dossier. Le fichier indique frozen=false et proofs vide. Il identifie les octets relus, sans attester à lui seul les entrées au lancement. Les journaux, les reçus du cycle et les dates des scripts étayent le réemploi local. Aucune qualification de livraison. Empreintes du code sous tools/ et de la configuration à la racine.

| Fichier | SHA-256 |
| --- | --- |
| qodana_report.py | b28037966987309c3965c5764eefc8597b5b69467803aeab7fa5c835fbebe0f6 |
| test_qodana_report.py | b51c5d692e552bdaecdc25f9fde4769432fab5c5fe6513a0eeca4508c2b3dfeb |
| workspace_check.py | 4d8a55796f149052e871fd0f49b01b18caf647286327c0ce9088c595c8cb74fd |
| test_workspace_check.py | bdcd5cd77fb643d4ee99ef2e9b531594473be9c4e18f052e5d6c80596f15ebe0 |
| qodana.yaml | 0f031c4743714f7e02d465eb6c886c2e37d6942c5e2c580186f398b45cabb157 |

## Avis métier, couverture et traçabilité

| Critère et tâches | Scénario, risque et attendu | Résultat et preuve |
| --- | --- | --- |
| C1 · 001 | Deux worktrees jetables. Retirer le SDK et modifier le profil, rétablir le SDK puis répéter. Bloquer les écarts et conserver les fichiers privés et locaux | WorkspaceTest dans tools/test_workspace_check.py:66–183, Git réel et sondes simulées. [Reçu 001](../../cycles/001/task-001.md), scripts inchangés. Sonde réelle antérieure code 1 attendu sans déclarations IDE. Diagnostic vérifié, confirmation effective des plugins manuelle. Régression des tests B04. |
| C2 · 002 | Sur témoins par langage, comparer règles et niveaux faibles à Project Default, compléter les écarts, vérifier licence et isolation puis mesurer à froid et à chaud | [Reçu 002](../../cycles/002/task-002.md), [guide](../../../../guides/workflow.md). Six SARIF, accord Community consigné, parité partielle et requêtes DNS bloquées. Configuration JVM déterminante. Autres langages et mesures absents. B02. |
| C3 · 003 | Indexer un défaut et corriger le disque seul. Détecter le défaut contre HEAD, rejeter une mutation en cours, préserver les données et la comparaison story contre cible | Test-Path sur tools/inspect_index.py et tools/test_inspect_index.py donne False pour chacun. Aucun contrôle de bout en bout. B03. |
| C4 · 004, 003 | Réutiliser un rapport valide à entrées constantes, refuser omission, substitution et preuve périmée. Suspendre sur contrôle absent et maintenir une CI indépendante | [Reçu 004](../../cycles/002/task-004.md), tools/qodana_report.py:23–55 et tools/test_qodana_report.py:181–223. Contrat local validé. Délai du commit et réemploi intégré absents B03. La CI indépendante refuserait la suite B04. |

Face au [premier audit](../2026-12-27-1338-7fba426/index.md), [B01](../2026-12-27-1338-7fba426/B01.md) est résolu sur le contrat défini. Les trois variantes à empreinte de rapport recalculée passent du faux accord au refus avec témoin valide accepté. B02 et B03 persistent. B04 concerne un fichier introduit par 001, distinct du réemploi. Le premier audit signalait les omissions complémentaires sans vérifier leur effet sur quick.

## Revue de conception et de régression

- SOLID. workspace_check sépare les sondes du diagnostic. Le convertisseur sépare lecture, normalisation et sortie. SARIF et IDE alimentent le même contrat avec règles de couverture distinctes. Pas de hiérarchie substituable à modifier. Les deux attentes ajoutées à reusable sont explicites, sans changement du format #056. Dépendances dirigées vers ci.review, diagnostics et inspection_inputs, sans import inverse observé.
- DRY. normalize et reusable réutilisent diagnostics.coverage et tool_versions. L’inventaire réel reste sous responsabilité du consommateur. Les tests de portabilité contredisent la règle centrale de complétude, à conserver telle quelle.
- KISS et YAGNI. Validation des manifestes et lien physique de sortie justifiés par les tests de collision et de panne. Aucune nouvelle couche de cache spéculative. Dépendance documentée au système de fichiers. Le contrôle POSIX du démon vérifie les fichiers présents sans tester leurs droits d’exécution, réserve du reçu 001.
- Robustesse et confidentialité. Refus des rapports tronqués, temporisation, écriture interrompue, conflit et reprise testés. Les commandes et rapports IDE supposent une expurgation et une revue indépendantes. Les symboles SARIF sont condensés. Aucun sondage externe par cet audit.
- Performance. Chargement intégral des rapports en mémoire. Surveiller durée, pic mémoire, refus et tentatives réseau. Aucune limite de latence inventée. La mesure exigée par C2 manque.

## Diagnostics et commandes

Depuis la racine sur le candidat local, journaux sous build/wave2/. Sous errors-v1, aucun outil à rapports appariés obligatoires pour ce diff Python, aucune comparaison en attente relancée. Les inspections recommandées Q2–Q5 du code sont distinctes des témoins requis par C2. Versions non indiquées inconnues.

| Outil, méthode et portée | Code | Erreurs / avertissements / faibles | Preuve et statut |
| --- | --- | --- | --- |
| git diff --check sur suivis et lecture des ajouts | 0 | 0 / inconnus / sans objet | Code, commentaires et tests en anglais. |
| Python 3.13.7 -B -W always, compile en mémoire des quatre scripts | 0 | 0 / 0 / sans objet | Syntaxe valide. Pas de lint distinct prévu. |
| python -B tools/workflow.py --story 058 et --missions docs/stories/058/cycles/002/missions.json séparément | 0 et 0 | 0 / ancienne story / sans objet | workflow2.log, status2.log et registre. 22 skills et 39 profils, correspondance NFR manuelle. |
| python -B -m unittest tools.test_qodana_report | 1 puis 0 selon reçu | 3 échecs puis 0 / inconnus / sans objet | a4-before.log et a4-after.log, 8 tests, couverture réduite, étendue ou version modifiée. |
| python -B -m unittest discover -s tools, Windows | 0 | 0 échec / inconnus / sans objet | tools2.log, status2.log, 109 en 264,794 s dont 108 succès et une omission POSIX. Même décompte dans a4-tools.log. |
| python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts | 0 | 0 échec / inconnus / sans objet | loop2.log, status2.log, 16 succès en 1,603 s, également a4-loop.log. |
| Python 3.13.7 Linux, découverte ciblée test_workspace_check | non consigné | 0 échec / inconnus / sans objet | posix.log, 5 succès sur 6 en 0,241 s, jonction Windows ignorée. Aucune exécution Jenkins déduite. |
| python -I -B, unittest.TestLoader().discover('tools') et sonde complete en mémoire | 0 et 0 | 0 erreur de découverte globale / inconnus / sans objet | 109 collectés sous Windows sans exécution. Preuve synthétique acceptée puis refusée avec un skip, B04. |
| Qodana Community 2026.3 Project Default, QDJVM 263.8789 et QDPY 263.9295, JBR 25 | 6 × 0 | 0 / 4 / 2 cumulés | a2-native-start, fault et module (.log), a2-sarif.log et a2-check.log. Six SHA-256 SARIF recalculés conformes. Témoins seulement, B02. |
| IntelliJ IDEA 2026.3.2 IU-263.9005.84 JBR 25, inspect.bat Project Default | 2 × 0 selon suivi | 0 / 7 / 1 cumulés | idea/evidence.json et empreintes a2-clean, fault et module. Aucun export sur les quatre scripts du candidat, compteurs inconnus pour ceux-ci. |

Limite exploratoire distincte. La découverte isolée restreinte par pattern à test_qodana_report.py sous python -I échoue à importer ci à la ligne 14. La découverte complète charge auparavant test_inspection_equivalence.py:17–19 et réussit. La commande ciblée de 004 sans -I passe. Aucun blocage ajouté pour cette invocation facultative.

## Avis non fonctionnel

| Obligations | Critères, tâches et attendu | Observation et limites |
| --- | --- | --- |
| NFR-S-002, NFR-S-004, NFR-S-006 | C1–C4, 001–004. Isoler, tracer et protéger | Assertions sur chemins et marqueur private, sondes sans réseau, reçus expurgés. Aucune publication observée. Requêtes bloquées B02 et précommit absent B03. |
| NFR-R-001, NFR-R-002, NFR-R-003, NFR-R-004, NFR-R-005 | C1–C4, 001–004. Interrompre, reprendre, éviter les écrasements | WorkspaceTest et LocalEvidence vérifient répétition, SDK absent, timeout, disque plein, collision et reprise. Mutation d’index non éprouvée B03. |
| NFR-Q-001, NFR-Q-006, NFR-Q-007, NFR-Q-009 | C1–C4, 001–004. Compilation, conception, frontières et non-régression | Compilation, imports et revue ci-dessus. Avant/après de 004 démontré. Régression de portabilité à couvrir par 005. |
| NFR-C-006, NFR-C-007, NFR-C-008 | C2–C4 et suite C1. 001–005. Rattacher, conserver et refuser les preuves invalides | Empreintes et journaux relus, contrat 004 vérifié. Qualification, intégration et suite CI incomplètes B02–B04. |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004, NFR-W-005 | C1–C4, 001–004. Limiter les obligations et réutiliser les assertions suffisantes | Matrice manuelle, sources et exclusions explicites. Le refus des omissions figure dans le contrat CI existant. |
| NFR-W-007, NFR-W-008, NFR-W-009 | C1–C4, 001–005. Cibler puis vérifier les suites et la fraîcheur | Reçus et journaux rapprochés. B04 introduit par la story. 003 non exécutée. Aucun défaut antérieur extérieur démontré. |

UI, navigation et accessibilité A/E sans objet. Aucun consommateur visuel, contrat HTTP, droit ou donnée affichée touché. Aucun navigateur, Playwright ou axe. Java applicatif, Gradle, Checkstyle, web, packaging et migrations hors diff d’outillage. S1, S3 et S7 sans serveur modifié. C2, C3, C10 et C11 du référentiel visent l’orchestration et les ressources du cluster inchangées.

## Gouvernance et synthèse

[Registre](../../cycles/002/missions.json) valide. Auteurs a4 et a2 successifs, relecteurs r4 et r2 distincts, [suivi](../../cycles/002/suivi.md). Incident d’inventaire déclaré dans a2-summary.log, deux binaires lancés accidentellement dans un conteneur sans montage ni réseau, arrêté et retrait confirmé selon le journal. Aucune publication rapportée. Le registre ne prouve pas l’isolation technique. Modèle et coût non communiqués.

Audit v2 dans un contexte neuf. Capacité de délégation saturée, passes successives locales selon les TOML de qa_perimetre, qa_metier, qa_regression, qa_architecture, qa_robustesse, qa_securite, qa_performance, qa_couverture, qa_statique, qa_execution, qa_nonfunctional, qa_trace, qa_governance, qa_synthese et qa_planification. Ces avis ne sont pas indépendants entre eux. Relecture indépendante à reprendre par le parent. Vague 5 exclue. Les deux critères incomplets et la régression CI interdisent le GO.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B02](B02.md) | P1 | Contrôle bloqué | fix_outillage | — | Qualifier les moteurs en environnement isolé |
| [B04](B04.md) | P1 | À corriger | fix_outillage | — | Exécuter tous les tests de portabilité sans omission |
| [B03](B03.md) | P1 | Contrôle bloqué | story_realisation | [B02](B02.md) | Vérifier l’index et le réemploi intégré |

## Conversion et reprise proposée

- B02 → 002 réemployée après 001. Qualification suspendue jusqu’à solution isolée et nouveau mandat.
- B03 → 003 réemployée après 002 et 004. 004 terminée, 002 encore ouverte. Les prompts conservent leurs liens vers les fiches initiales, complétées ici.
- B04 → 005 créée après 001 terminée. Première tâche techniquement disponible, hors plan figé 002. Intégrer le nouveau prompt au suivi avant toute reprise. Aucun doublon ou changement des tâches antérieures.

Depuis la racine, python -B .agents/skills/validation-tasks-fr/scripts/controle.py appliqué à cet index a annoncé 005 et B04 sans attribution, code 0. Après rédaction, --strict donne 0, ordre structurel 002 003 005, prochain numéro 006. Cet ordre ne tient pas compte de la suspension externe de 002. Contrôles workflow de story et de registre à 0, liens vérifiés et git diff --check à 0. Le contrôle final de Git distingue les quatre pièces de cette édition et la tâche 005 des travaux préexistants. Aucun changement de source, de test, de branche ou d’index Git.

Commande de reprise indicative après autorisation, sans exécution dans cet audit.

`$validation-workflow-fr story 058 base 0745fbc avec corrections fiche docs/stories/058/validation/2026-12-27-1417-0745fbc/B04.md`