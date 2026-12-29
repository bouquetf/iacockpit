# Story 058 — NO GO

Audit du 27 décembre 2026 à partir de 16 h 30 (Paris), cycle 003, politique errors-v1. [Story](../../story.md), [plan](../../cycles/003/plan.json), [contrôles](../../cycles/003/qualite.md), [protocole](../../cycles/003/non-fonctionnel.md), [spécification CI](../../../../specification/ci-cd-locale.md) et [référentiel transversal](../../../../specification/exigences-non-fonctionnelles.md).

- Cause stable : qodana.offline.qualification-missing
- Cause stable : precommit.index.control-missing
- Blocage externe : oui

La suite Python ne comporte plus d’omission sous Windows ou Linux. Deux obstacles P1 persistent. La qualification des moteurs sur toutes les règles et la mesure à froid et à chaud restent suspendues. Le contrôle de l’index et le réemploi avant commit manquent. Conserver les inspections IntelliJ et laisser Qodana désactivé.

## Candidat

Depuis .worktrees/058 sur story/058, HEAD et git merge-base 0745fbc HEAD donnent 0745fbc9305d2218b3541423e60d4cad73174a65. La base indicative 9664d2d des décisions antérieures est dépassée. Git diff --cached vide. Git diff et git diff 0745fbc montrent la procédure story-prepare-fr, le guide workflow et les tâches 001 à 003. Git status --short --untracked-files=all ajoute les scripts et la configuration ci-dessous, 001 renommée en tâche terminée, les tâches 004 et 005 terminées, les cycles et les audits. Les documents de suivi sont distincts du produit. Aucun autre changement relevé.

Les 16 SHA-256 de build/wave4/review.json concordent avec les fichiers relus. Les sept fichiers d’implémentation correspondent aussi octet par octet à build/wave4/linux.tar, contrôlé sans extraction sur disque. Le manifeste local porte frozen=false et proofs vide. Ni ce rapprochement ni les journaux ne certifient la révision au lancement d’un build de confiance.

| Fichier | SHA-256 |
| --- | --- |
| .agents/skills/story-prepare-fr/SKILL.md | 04b664c0fe8998ddef21fbbc3868d2d61a7d53139fa08004689a01a60e74adfa |
| docs/guides/workflow.md | 9a51c661cdc3e53957cd809e9a44251777dc23db77186a139fef0933d881acf2 |
| qodana.yaml | 0f031c4743714f7e02d465eb6c886c2e37d6942c5e2c580186f398b45cabb157 |
| tools/qodana_report.py | b28037966987309c3965c5764eefc8597b5b69467803aeab7fa5c835fbebe0f6 |
| tools/test_qodana_report.py | b51c5d692e552bdaecdc25f9fde4769432fab5c5fe6513a0eeca4508c2b3dfeb |
| tools/workspace_check.py | 4d8a55796f149052e871fd0f49b01b18caf647286327c0ce9088c595c8cb74fd |
| tools/test_workspace_check.py | 361685aab309f2b70e0006e89a3883b725377e81a8a7101f28ed7da9b27696ac |

## Métier et couverture

| Critère et tâches | Scénario, risque et résultat attendu | Observation et preuve |
| --- | --- | --- |
| C1 · 001, 005 | Dans deux espaces git, modifier le profil, retirer le SDK, le rétablir et répéter. Bloquer les écarts et préserver fichiers privés et index | Diagnostic couvert par WorkspaceTest et PortabilityTest, tools/test_workspace_check.py:28–201. Git réel, sondes JVM et npm simulées. [Reçu 001](../../cycles/001/task-001.md) sur ancienne base, preuve complémentaire du refus sans confirmation IDE. Plugins à vérifier manuellement. B04 résolu. |
| C2 · 002 | Sur témoins sains puis défectueux comparer les règles et niveaux faibles à Project Default pour chaque langage. Vérifier licence, isolation, couverture complémentaire et coûts | [Guide](../../../../guides/workflow.md), [reçu antérieur](../../cycles/002/task-002.md), six SARIF relus. Écart JVM sans module, parité partielle avec SDK 25. Demandes DNS bloquées et mesures incomplètes, B02. |
| C3 · 003 | Indexer partiellement un défaut, corriger sur disque seul. Détecter le défaut contre HEAD, refuser une mutation de l’index en cours, conserver la comparaison story contre cible | Test-Path tools/inspect_index.py et Test-Path tools/test_inspect_index.py donnent False. Aucun parcours intégré dans le diff, B03. |
| C4 · 004, 003 | Réutiliser uniquement un résultat complet et identique, mesurer le délai, suspendre sur preuve manquante et conserver la CI indépendante | tools/qodana_report.py:33–55 et tools/test_qodana_report.py:181–223 couvrent le contrat local. Délai et réemploi intégré absents, B03. Le refus CI d’une omission reste vérifié. |

Depuis le [premier audit](../2026-12-27-1338-7fba426/index.md), [B01](../2026-12-27-1338-7fba426/B01.md) reste résolu au niveau du contrat. [004](../../cycles/002/task-004.md) montre trois échecs avant correction. Le test actuel accepte l’original, refuse les couvertures réduites et étendues et la substitution de version malgré le recalcul du condensat. Les huit tests passent à nouveau.

Depuis le [deuxième audit](../2026-12-27-1417-0745fbc/index.md), [B04](../2026-12-27-1417-0745fbc/B04.md) est résolu. Une omission sur six avant 005 dans chaque système, puis six succès. Le test utilise une jonction réelle sous Windows et un lien symbolique sous Linux. Il contrôle le wrapper 0644 réel sous Linux et les appels POSIX simulés sous Windows. Les journaux a5-*-mut.log démontrent la détection de quatre altérations par plateforme (parent, mode hors ligne, version 25, chmod). La sonde complete accepte le témoin et refuse toujours une omission. Aucune modification du courtier CI.

## Conception et risques

- SOLID. workspace_check sépare les sondes du diagnostic affiché. Les lecteurs SARIF et IDE alimentent le même contrat avec des validations propres. Leur extension reste localisée à read_source. Aucune hiérarchie substituable modifiée. Les consommateurs de reusable fournissent deux attentes explicites. Les dépendances vont vers diagnostics, inspection_inputs et ci.review sans retour observé.
- DRY. normalize et reusable partagent coverage et tool_versions. Les assertions vérifient le contrat central de complétude sans l’assouplir. La construction indépendante des attentes par 003 reste à vérifier.
- KISS et YAGNI. Les branches par plateforme de PortabilityTest préservent les vérifications natives. Aucun cache anticipé ajouté sans mesure. Le lien physique dans write_report empêche le remplacement et nécessite un système compatible.
- Robustesse et confidentialité. Les tests couvrent reprise après interruption, collision, chemin lié, version incorrecte et marqueur privé. Les symboles SARIF sont condensés. L’expurgation des commandes et des exports IDE demeure une responsabilité du relecteur. Le contrôle des binaires du démon POSIX vérifie leur présence sans examiner les droits d’exécution, limite du reçu 001.
- Performance. La conversion charge les rapports en mémoire. Surveiller durée, mémoire maximale, refus et demandes de connexion. Les mesures de démarrage ne permettent pas d’établir le gain de réemploi. Aucun seuil de latence ajouté.

## Diagnostics et commandes

Racine de la story, candidat local ci-dessus. Journaux sous build/wave4 sauf mention contraire. Résultats réutilisés pour les suites déjà exécutées à contenu constant. Sous errors-v1 aucune paire de rapports statiques obligatoire pour ce diff Python, aucune comparaison en attente relancée. L’inspection recommandée Q2–Q5 des scripts est distincte de C2. Versions absentes des journaux inconnues.

| Outil, méthode et portée | Code | Erreurs / avertissements / faibles | Preuve et statut |
| --- | --- | --- | --- |
| Git 2.45.1.windows.1 diff --check et lecture des ajouts | 0 | 0 / inconnus / sans objet | Code, commentaires et tests en anglais. Procédure et guide français. |
| Python 3.13.7 -B -W always, compile en mémoire des quatre scripts | 0 | 0 / 0 / sans objet | Syntaxe valide. Aucun typage ou lint Python distinct prescrit. |
| python -B tools/workflow.py --story 058 et --missions docs/stories/058/cycles/003/missions.json séparément | 0 et 0 | 0 / story historique / sans objet | a5-win-workflow.log, a5-linux-workflow.log et registre. 22 skills et 39 profils, rapprochement NFR manuel. |
| python -B -m unittest discover -s tools -p test_workspace_check.py -v puis python -B -m unittest ci.test_python_checks | 0 | 0 / inconnus / sans objet | a5-win-after.log et a5-linux-after.log, six et quatre succès chacun. a5-win-before.log et a5-linux-before.log montrent une omission chacun. Sonde complete True puis False, mutations détectées. |
| python -B -m unittest tools.test_qodana_report | 1, 1 puis 0 | 0 final / inconnus / sans objet | a2-offline.log, accès au dossier temporaire refusé puis emplacement interne rejeté. Reprise autorisée hors dépôt, huit succès en 0,506 s. |
| python -B -m unittest discover -s tools et python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts, Windows | 0 et 0 | 0 / inconnus / sans objet | tools-win.log, loop-win.log, exit-win.txt. 109 en 207,820 s et 16 en 1,077 s. Zéro omission. |
| Mêmes suites Python sous Linux, conteneur isolé | codes individuels non consignés | 0 / inconnus / sans objet | linux.log, 109 en 18,780 s et 16 en 0,070 s. Deux OK sans omission. Les mentions NativeCommandError de PowerShell accompagnent les points de progression sur stderr également sous Windows. |
| Qodana Community 2026.3, Project Default, QDJVM 263.8789 et QDPY 263.9295, JBR 25 | 6 × 0 antérieurs, lecture 0 | 0 / 4 / 2 cumulés | build/wave2/a2-private, six empreintes identiques à a2-offline.log, décompte vérifié par sarif sans attester la couverture. Métadonnées Docker, find 1 puis 0 et deux cat à 0 selon a2-offline.log. Aucun scan supplémentaire. |
| IntelliJ IDEA 2026.3.2 IU-263.9005.84 JBR 25 inspect.bat Project Default | 2 × 0 selon cycle 002 | 0 / 7 / 1 cumulés | build/wave2/idea/evidence.json, deux témoins. Aucune mesure disponible sur les quatre scripts actuels, compteurs inconnus. |

## Matrice non fonctionnelle

| Obligations | Critères, tâches et attendu | Résultats sur le candidat |
| --- | --- | --- |
| NFR-S-002, NFR-S-004, NFR-S-006 | C1–C4, 001–005. Protéger les données, tracer et isoler | WorkspaceTest préserve les fichiers privés et exclut le chemin, LocalEvidence exclut le marqueur privé du rapport synthétique. Journaux et suivi disponibles. Demandes DNS bloquées B02. Aucune publication observée. Précommit absent B03. |
| NFR-R-001, NFR-R-002, NFR-R-003, NFR-R-004, NFR-R-005 | C1–C4, 001–005. Préserver l’état après panne, répétition et conflit. Signaler et permettre la reprise | Deux espaces, profil modifié et SDK restauré dans WorkspaceTest. LocalEvidence vérifie timeout, disque plein, collision et reprise sans fichier partiel. Mutation d’index non éprouvée B03. |
| NFR-Q-001, NFR-Q-006, NFR-Q-007, NFR-Q-009 | C1–C4, 001–005. Compiler, revoir conception et frontières, reproduire chaque défaut | Syntaxe, imports et revue ci-dessus. Avant/après de 004 et 005 documentés. Aucune nouvelle frontière applicative. |
| NFR-C-006, NFR-C-007, NFR-C-008 | C1–C4, 001–005. Rattacher, rejeter omission ou substitution, conserver les preuves | Manifeste, archive et journaux relus. Sonde du courtier et contrat local concluants. Aucune certification CI ou du futur index. B02 et B03. |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004, NFR-W-005 | C1–C4, 001–005. Relier les obligations aux sources, justifier les exclusions et accepter les assertions suffisantes | Matrice manuelle ci-dessus, aucune exigence nouvelle. Pas de nouveau seuil de latence ou d’obligation IDE sur les scripts. |
| NFR-W-007, NFR-W-008, NFR-W-009 | C1–C4, 001–005. Cibler, contrôler les suites et la fraîcheur, distinguer les défauts étrangers | Journaux ciblés, suites complètes et empreintes comparés. 003 bloquée, 002 incomplète. Aucun défaut antérieur extérieur avéré à inscrire. |

UI, navigation et accessibilité A/E sans objet. Aucun écran, donnée visible, contrat HTTP ou droit modifié. Aucun parcours navigateur, Playwright ou axe requis. Java applicatif, Gradle de compilation, Checkstyle, web, packaging et migrations hors diff. S1, S3 et S7 concernent les contrôles serveur inchangés. C2, C3, C10 et C11 du référentiel visent l’orchestration et les ressources du cluster non modifiées.

## Gouvernance et synthèse

[Registre](../../cycles/003/missions.json) valide et [suivi](../../cycles/003/suivi.md). Contrôle indépendant de gouvernance g favorable sur le périmètre des missions. L’unique changement produit depuis le précédent audit est tools/test_workspace_check.py, conforme à a5. r5 favorable puis a2 limité à l’étude hors ligne, r2 confirme la suspension. Le registre ne prouve ni l’isolation technique ni les durées effectives. Modèle et coût non communiqués.

Audit v dans un contexte neuf. Capacité partagée, vagues 1–4 réalisées successivement dans ce contexte selon les TOML de qa_perimetre, qa_metier, qa_regression, qa_architecture, qa_robustesse, qa_securite, qa_performance, qa_couverture, qa_statique, qa_execution et qa_nonfunctional. Ces passes ne sont pas indépendantes entre elles. Vague 5 exclue en audit.

Avis indépendant t de traçabilité transmis par le parent. Sept fichiers confirmés, 109 et 16 succès par plateforme, six SARIF historiques. C2 et le parcours intégré C3–C4 demeurent ouverts depuis le cycle 001. Synthèse locale NO GO. Avis indépendants qa_synthese et qa_planification à consigner par le parent dans le suivi avant clôture.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B02](B02.md) | P1 | Contrôle bloqué | fix_outillage | — | Qualifier les moteurs en environnement isolé |
| [B03](B03.md) | P1 | Contrôle bloqué | story_realisation | [B02](B02.md) | Contrôler l’index et le réemploi intégré |

## Conversion et reprise proposée

B02 → 002 réemployée après 001 terminée. B03 → 003 réemployée après 002 et 004, cette dernière terminée. Aucune création ni modification de tâche. Les liens historiques des prompts restent valides. Aucune tâche exécutable immédiatement. [002](../../story/task-002-done.md) sera la première après solution isolée et nouveau mandat.

Commande indicative après levée du blocage et autorisation, sans exécution dans cet audit.

`$validation-workflow-fr story 058 base 0745fbc avec corrections fiche docs/stories/058/validation/2026-12-27-1630-0745fbc/B02.md`

Contrôle de conversion simple puis --strict à 0, ordre structurel 002 003, prochain numéro 006. Workflow story et registre à 0, liens vérifiés et git diff --check à 0. État Git de 52 à 55 entrées avec les trois pièces de cet audit uniquement.
