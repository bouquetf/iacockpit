# Validation 056 — NO GO

23 décembre 2026. [Story entière](../../story.md), audit sans correction dans .worktrees/056 sur story/056-regressions. Base, cible, ancêtre commun et HEAD 524a1db2bf39d850a0605adcd72f505a7ff08095. [Plan 002](../../cycles/002/plan.json) sous regressions-v1. [Audit 001](../20261223-183414-524a1db/index.md) strict inchangé. Seule l’inspection JetBrains reste bloquante. Pause sans nouvelle boucle.

- Cause stable : inspection.jetbrains.unverified-project
- Blocage externe : oui

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B03](B03.md) | P0 | Contrôle bloqué | fix_outillage | 002 et 003 terminées | Attester les deux inspections |

## Matrice et revue de conception

| Critère | Risque et attendu | Preuve |
| --- | --- | --- |
| C1 | Éviter la mauvaise base, exiger comparabilité | diagnostics.py:57–75,118–126, test_diagnostics.py:67,153,166. Ancêtre local ou premier parent combiné, empreintes et profils contrôlés. Application JetBrains en attente |
| C2 | Distinguer déplacement, doublon faible, hausse et disparition | diagnostics.py:77–102,139–156 et tests lignes 67,83,145. B01 résolu, deux origines R096 refusées dans les deux ordres, reprise après clarification selon [002](../../cycles/002/task-002.md) |
| C3 | Suspendre sans boucle si profil divergent, preuve absente ou ambiguë | test_diagnostics.py:166, test_cycle.py:101. Code 2 constaté, pause avec marqueur et reprise explicite testées séparément |
| C4 | Préserver le plan strict puis activer la nouvelle politique | cycle.py:92–105,134,155,160,202 et test_cycle.py:113–158. B02 résolu, neuf paires refusées sur les deux actions sans écriture. Guides, qa_statique, validation, conversion et livraison alignés |

Collecte Git, lecture et classement séparés. METADATA centralise le contrat extensible. classify dépend de groupes avec compteur vide par défaut, sans dépendance Git ni hiérarchie substituable. read_plan mutualise la règle de reprise et de bilan. Compteurs simples sans infrastructure anticipée. Risque résiduel pour des sources distinctes de similarité égale, à revoir humainement en cas de doute. Test complémentaire facultatif du choix Git sans simulation. Code et tests en anglais hors protocole existant.

## Diagnostics et contrôles

Depuis la racine, Git 2.45.1.windows.1, mode local. Empreinte de référence d6540d0c5feeb895252baa1c35e2b05988385495802866228049f7938218f71b. Candidat f560aa2c0a62c895fea0d7f05dc0235aed97b1b449714117a2081edea02de240 stable avant et après compilation, registre inclus. L’ajout de cet index et de sa fiche change l’empreinte globale. Refaire le relevé pour toute collecte future. Quatre SHA-256 individuels identiques au [reçu 004](../../cycles/002/task-004.md).

| Outil, profil et périmètre | Code | new | worsened | unchanged | improved | resolved |
| --- | --- | --- | --- | --- | --- | --- |
| Python 3.13.7, python -B, compile en mémoire avec warnings always, scripts et tests cycle et diagnostics présents de chaque côté (2 puis 4) | 0, aucune erreur ni alerte des deux côtés | 0 | 0 | 0 | 0 | 0 |
| JetBrains, Project Default attendu, version, profil actif, plugins, SDK et couverture non attestés | Inspection indisponible | ? | ? | ? | ? | ? |

Comptage Python direct sur deux ensembles vides. Aucun export JetBrains actuel après revue, y compris pour les alertes faibles. Avec $d désignant ce dossier, `python -B tools/diagnostics.py --target 524a1db $d/reference.json $d/candidate.json` sur rapports absents retourne 2 pending. Aucun appel IDE.

| Contrôle | Résultat et limites |
| --- | --- |
| git diff --check et python -B tools/workflow.py avec et sans --missions suivi du chemin du registre | 0, aucun problème signalé, 19 skills et 37 profils |
| python -B -m unittest discover -s tools | 0, 11 tests en 17,307 / 16,488 / 15,916 s |
| python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts | 0, 15 tests en 0,659 / 0,755 / 0,673 s |

## Exigences non fonctionnelles

| Exigence | Preuve et limites |
| --- | --- |
| Répétabilité | [Reçu 003](../../cycles/002/task-003.md) réutilisé après contrôle des empreintes. Trois séries synthétiques réussies, sans rejeu, journaux bruts, cache et ignorés non documentés |
| Confidentialité et intégrité | Assertions sans message privé, identifiants hachés, anciens plans intacts. Surveiller les attentes répétées et faux classements par outil |
| Reprise et performance | Profils divergents et pause vérifiés par composants. Délai Git de 60 s par commande. Mémoire liée aux rapports, chemins et plus gros fichier. Durées exploratoires |

UI non applicable. Aucune modification Java, web, HTTP, base ou packaging. Gradle, npm, Playwright et services exclus.

## Mandats et traçabilité

[Registre de validation](missions.json) et [registre du cycle](../../cycles/002/missions.json) contrôlés. Le 23 décembre, audit2 sous Python, Git et PowerShell. Modèles et frais non relevés. Deux places enfants, contextes neufs en lecture seule. Aucune correction, publication ou boucle. Écritures du coordinateur limitées au registre, à la fiche et à cet index.

- 18 h 52–53, v0 périmètre et v1 métier. Index Git vide, neuf modifications suivies, deux nouveaux scripts outils et 39 pièces de story dont le registre de validation. Pas de dérive relevée.
- 18 h 53–54, v2 régression et v3 architecture confirment B01 et B02 en mémoire. Robustesse v4, sécurité v5 et performance v6 examinées localement faute de places, sans indépendance supplémentaire. En cas de modification concurrente, rejeter la collecte sur changement d’empreinte.
- 18 h 54–56, v7 couverture, v8 statique, v9 exécution et v10 non fonctionnel confirment la matrice, les limites des reçus et la nécessité de B03. Pas de vague corrective.
- 18 h 56–57, v11 traçabilité confirme les deux résolutions et la récurrence de B03. v12 gouvernance confirme la séparation auteur et revue sans dépassement observé. Les registres ne démontrent pas l’isolation technique. Empreintes des quatre prompts inchangées.
- 18 h 57, v13 confirme NO GO et la nécessité de vérifier humainement le projet, le profil et l’indexation.

## Conversion

18 h 57–58, v14 confirme B03 → [004](../../story/task-004-done.md) réutilisée sans modification, après 002 et 003 terminées. Aucune création ni duplication. Responsable fix_outillage, relecteur qa_statique. Conserver la vérification stricte initiale et appliquer en complément la comparaison de la fiche actuelle. Aucun contrat HTTP.

Depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/056/validation/20261223-185243-524a1db/index.md` puis avec `--strict` retournent 0, ordre 004, prochain numéro 005. Liens vérifiés. `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 056` retourne 0, ordre et disponibilités théoriques 001 puis 004. [001](../../story/task-001-done.md) demeure suspendue selon le [suivi](../../cycles/002/suivi.md), reprise épuisée. Première action de validation possible après réception des exports uniquement, examen de 004. Aucun lancement.