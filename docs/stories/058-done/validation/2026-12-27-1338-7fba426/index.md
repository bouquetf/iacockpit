# Story 058 — Audit intégral — NO GO

27 décembre 2026, 13 h 38, heure locale. [Story](../../story.md), [plan 001](../../cycles/001/plan.json), [contrôles](../../qualite.md), [protocole](../../non-fonctionnel.md), [CI locale](../../../../specification/ci-cd-locale.md), [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md). Première édition. Politique errors-v1.

- Cause stable : qodana.reuse.inconsistent-report
- Cause stable : qodana.offline.qualification-missing
- Cause stable : precommit.index.control-missing
- Qualification externe suspendue. La vérification locale B01 reste possible indépendamment.

Le réemploi accepte un rapport dont la portée ou la version a changé. La qualification réelle requiert une solution de démarrage isolé. Le précommit reste suspendu. Garder IntelliJ actif et Qodana désactivé. Aucun hook à activer.

## Candidat et avis de périmètre

Worktree .worktrees/058, branche story/058, HEAD et base commune 7fba4269527ac24a3320c2a5803f69e3cb930b2f, confirmés par git merge-base 7fba426 HEAD. La base indicative 9664d2d des documents préparatoires est dépassée. Git diff --cached vide. Git diff et git diff 7fba426 identiques. Git status --short --untracked-files=all inclut les quatre scripts Python et qodana.yaml hors index. Le diagnostic complète story-prepare-fr, le convertisseur complète le guide workflow et consomme le contrat #056. Les pièces du cycle 001 et le renommage intact du prompt 001 sont administratifs. Aucun changement étranger repéré.

SHA-256 locaux à la revue, dans tools/ sauf configuration. Les journaux sont postérieurs aux scripts, rattachés par les reçus du cycle, sans attestation indépendante de ces empreintes au lancement.

| Entrée | SHA-256 |
| --- | --- |
| qodana_report.py | c1cf799109da4a071e337386b1b86793f21d069c5299151581ca8723904fb2f3 |
| test_qodana_report.py | f197335bae188e5f2956b2b3b1be641a523ad7839f634c4102a4b41a1d7bf175 |
| workspace_check.py | 4d8a55796f149052e871fd0f49b01b18caf647286327c0ce9088c595c8cb74fd |
| test_workspace_check.py | bdcd5cd77fb643d4ee99ef2e9b531594473be9c4e18f052e5d6c80596f15ebe0 |
| qodana.yaml | 0f031c4743714f7e02d465eb6c886c2e37d6942c5e2c580186f398b45cabb157 |

## Matrice métier, couverture et traçabilité

| Critère et tâche | Risque, essai et résultat attendu | Observation et preuve |
| --- | --- | --- |
| C1 · 001 | Deux espaces, profil modifié et SDK retiré puis rétabli. Refuser les écarts, préserver les données, réussir sur l’espace sain à chaque reprise | Diagnostic validé sur jeux isolés, confirmations IDE réelles en attente. tools/test_workspace_check.py:140–183, [reçu 001](../../cycles/001/task-001.md). Sonde Gradle réelle code 1 attendu sans déclarations IDE. |
| C2 · 002 | Sur témoins sains puis défectueux comparer par langage les règles et niveaux faibles à Project Default, compléter les écarts et mesurer à froid et à chaud | Conversion simulée seulement, tools/test_qodana_report.py:77–145. [Reçu 002](../../cycles/001/task-002.md) et [guide](../../../../guides/workflow.md). Aucun SARIF réel. B02. |
| C3 · 003 | Index partiel fautif, disque corrigé, puis mutation de l’index. Conserver le défaut, refuser le résultat périmé, préserver le poste et les deux bases | tools/inspect_index.py et son test absents. Aucune preuve du contrôle HEAD ou de son articulation à la cible. B03. |
| C4 · 002 et 003 | Même demande et rapport complet réutilisables. Changement de couverture ou version refusé, contrôle absent en attente, CI indépendante | tools/qodana_report.py:23–42 accepte deux incohérences reproduites. Aucun essai de bout en bout ou coût du commit. B01 et B03. |

## Analyse de conception, de régression et de robustesse

- SOLID. Le diagnostic sépare les sondes de leur restitution. Les lecteurs SARIF et IDE alimentent une normalisation commune. Pas de hiérarchie à substituer. Le contrat de réemploi manque des attentes externes indispensables à la comparaison, B01. Dépendances orientées vers ci.review et tools.diagnostics sans nouvelle boucle constatée.
- DRY. normalize calcule la couverture depuis diagnostics.coverage, reusable reprend celle du rapport. Utiliser une même référence indépendante pour les deux. Aucun changement des formats consommés par #056.
- KISS et YAGNI. Les validations de manifeste et la publication par lien physique servent les essais de panne et de collision. Aucune abstraction anticipée à retirer. Limite de portabilité du système de fichiers documentée. Réserve POSIX du reçu 001 sur le droit d’exécuter les binaires du démon.
- Sécurité et performance. Données locales, contrôles d’empreintes, nom adjacent et symboles SARIF condensés. La vérification humaine de l’inventaire et de l’expurgation des commandes reste nécessaire. Lecture intégrale des rapports en mémoire, coût dépendant du volume, sans seuil spécifié. Surveiller durée, mémoire, refus et sorties réseau lors d’une future qualification autorisée.

## Diagnostics et exécution depuis la racine

Candidat local ci-dessus. Versions inconnues si non précisées. Aucun rapport obligatoire de comparaison statique par paire pour ce diff Python selon le plan. Aucune reprise de comparaison ni de moteur. Les inspections recommandées Q2 à Q5 restent distinctes de la qualification exigée par C2.

| Outil, méthode, portée | Code | Erreurs / avertissements / faibles | Résultat et preuve |
| --- | --- | --- | --- |
| git diff --check, suivis | 0 | 0 / inconnus / sans objet | Conforme. Code, commentaires et tests ajoutés en anglais à la lecture. |
| Python 3.13.7 -B -W always, compile en mémoire des quatre scripts | 0 | 0 / 0 / sans objet | Syntaxe valide. Aucun lint Python distinct retenu. |
| python -B tools/workflow.py --story 058 et --missions docs/stories/058/cycles/001/missions.json séparément | 0 et 0 | 0 / correspondance manuelle / sans objet | 22 skills et 39 profils, registre valide. Story ancienne. |
| python -B -m unittest discover -s tools | 0 selon reçu | 0 échec / inconnus / sans objet | build/tools-qodana-final.log, 109 dont 108 réussis et 1 ignoré POSIX sous Windows. Portabilité Linux ciblée au reçu 001. |
| python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts | 0 selon reçu | 0 échec / inconnus / sans objet | build/loop-qodana-final.log, 16 réussis. |
| Python 3.13.7, caractérisation LocalEvidence | 0 | 2 incohérences acceptées / inconnus / sans objet | B01, après refus d’accès temporaire sous sandbox, exécution locale autorisée. |
| Qodana Python et JVM Community 2026.3, Project Default, JBR 25, témoins isolés | 137 initial puis 1 et 1 | inconnus / inconnus / inconnus | build/058/qualification-aad88f32/runs.txt et retry.txt. Trois tentatives de découverte des versions par moteur avant échec. Aucun scan. Transcription PowerShell de context.txt imprécise selon s2. |
| IntelliJ Project Default sur les fichiers ajoutés et témoins | inconnu | inconnus / inconnus / inconnus | Aucun export comparable. Q4 recommandé. Comparaison réelle non démontrée pour C2. |

## Avis non fonctionnel

| Source | Critère, tâches et attendu | Résultat ou limite |
| --- | --- | --- |
| NFR-S-002, NFR-S-004, NFR-S-006 | C1–C4, 001–003. Isoler, diagnostiquer et ne pas divulguer | Assertions private et chemins, essais réseau coupé, reçus expurgés. Aucune publication observée. Preuves réelles et traces du précommit manquantes B02–B03. |
| NFR-R-001, NFR-R-002, NFR-R-003, NFR-R-004, NFR-R-005 | C1–C4, 001–003. Répétition, refus, interruption, reprise sans écrasement | WorkspaceTest et LocalEvidence couvrent SDK absent, temporisation, disque plein, collision et nouvelle tentative. Mutation de l’index non éprouvée B03. |
| NFR-Q-001, NFR-Q-006, NFR-Q-007, NFR-Q-009 | C1–C4, 001–003. Syntaxe, conception, dépendances et tests de régression | Contrôles ci-dessus, imports réussis, corrections du cycle testées. Régression à couvrir B01. |
| NFR-C-006, NFR-C-007, NFR-C-008 | C2–C4, 002–003. Rattacher et conserver les preuves, refuser les résultats incohérents | Traces d’échec relues, preuve locale insuffisante B01–B03. Aucune autorisation de promotion locale. |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004, NFR-W-005 | Ensemble 001–003. Traçabilité, périmètre et proportionnalité | Matrice manuelle. Aucune exigence ajoutée. Coût mesuré requis par C2, seuil exploratoire uniquement. |
| NFR-W-007, NFR-W-008, NFR-W-009 | Ensemble 001–003. Couverture, fraîcheur et origine | Reçus et journaux réutilisés avec limites ci-dessus. 003 non exécutée. Aucun défaut antérieur extérieur démontré. |

UI, navigation et accessibilité A/E sans objet. Aucun consommateur visuel, API, donnée affichée ou droit modifié. Pas de navigateur, Playwright ou axe. Java, Checkstyle, web, packaging et migrations exclus car seuls les outils Python et leurs procédures changent. S1, S3 et S7 hors serveur. C2, C3, C10 et C11 du référentiel concernent les exécutions CI et le nettoyage du cluster inchangés. Aucun budget de performance bloquant ajouté.

## Gouvernance et synthèse

[Registre](../../cycles/001/missions.json) valide. Une reprise par tâche 001 et 002. Les trois empreintes de prompts correspondent au plan. Audit story_validation, contexte neuf distinct des auteurs. Capacité saturée, passes locales successives selon qa_perimetre et qa_metier, qa_regression, qa_architecture, qa_robustesse, qa_securite, qa_performance, qa_couverture, qa_statique, qa_execution, qa_nonfunctional, qa_trace, qa_governance, qa_synthese et qa_planification. Ces avis ne valent pas relectures indépendantes entre eux. Relecture indépendante à reprendre par le parent. Vague 5 exclue. Aucun changement du produit, des tests ou de Git. Les limites de qualification et le défaut confirmé imposent NO GO.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B01](B01.md) | P1 | À corriger | fix_outillage | — | Refuser un rapport incompatible avec la demande |
| [B02](B02.md) | P1 | Contrôle bloqué | fix_outillage | — | Qualifier les deux moteurs hors réseau |
| [B03](B03.md) | P1 | Contrôle bloqué | story_realisation | [B01](B01.md) et [B02](B02.md) | Garantir le contrôle de l’index et le réemploi |

## Conversion et reprise proposée

- B01 → 004 créée, après 001 terminée. Première tâche techniquement disponible sur les données synthétiques, hors exécution dans cet audit. Vérifier le mandat et le plan avant toute reprise.
- B02 → 002 réemployée, après 001. Qualification suspendue après l’unique reprise. Aucun nouvel essai sans changement de prérequis. Sérialiser avec 004 sur les fichiers communs.
- B03 → 003 réemployée, après 002 et 004. Le prompt gelé mentionne uniquement 002. Conserver cette dépendance supplémentaire dans le prochain plan autorisé. Aucun doublon, aucune fermeture.

Contrôle initial avec python -B .agents/skills/validation-tasks-fr/scripts/controle.py sur cet index, code 0, prochain numéro 004. Après rédaction, même contrôle avec --strict, **code 1, Unassigned: B02, B03**. B01 reconnue sur 004. Les prompts 002 et 003 ne portent pas la ligne Constats et emploient un tiret long dans le titre des tests verts. Leurs empreintes sont gelées, toute modification est exclue du mandat. Conversion automatique incomplète. Prévoir à la prochaine préparation autorisée les métadonnées des tâches existantes, les liens, le titre compatible et la dépendance 004 de 003. Le contrôle workflow --story 058 reste à 0 avec vérification NFR manuelle. Cet échec de traçabilité est distinct du verdict produit.

Reprise éventuelle de B01 après autorisation explicite uniquement, hors de ce cycle et après résolution du conflit de planification.

`$validation-workflow-fr story 058 base 7fba426 avec corrections fiche docs/stories/058/validation/2026-12-27-1338-7fba426/B01.md`

Contrôle Git final. Seuls les quatre documents de cette édition et la tâche 004 ont été ajoutés par l’audit. Aucun changement de branche ou de fichier produit.