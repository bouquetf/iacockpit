# Tâche #005 - Story #062 : Qualifier le candidat corrigé en environnement isolé

## Objectif
Sur deux projets synthétiques et un lecteur interdit, prouver refus, révocation, absence de marqueur dans réponses et journaux, absence de mutation et de contournement. Rejouer plan modifié, blocage, GO puis fusion, relance, expiration, désordre et reprise, avec preuve du SHA.

## Contexte
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-006 NFR-S-007 NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 NFR-C-006
- [Story #062](../story.md) · C1 à C6 · [Fiche V01](../validation/2026-12-27-2149-0178e43/V01.md)
- Constats : V01
- Dépend de : Tâche #002, Tâche #003, Tâche #004
- Alignement sur [la conception](../conception.md) et [les contrôles](../qualite.md). La tâche 001 demeure ouverte pour le parcours global.

## Prompt
Sur mandat explicite, contrôler la révision et appliquer AGENTS.md et CONTRIBUTING.md. Code, commentaires et tests en anglais. Aucun commit ni publication. Collecter les preuves uniquement après les prérequis, sans correction ni service personnel. La comparaison porte sur la base validée, à reconfirmer avant reprise.

Relecture défavorable, plan local révision 3 non prêt, aucune réservation. Les contrôles ciblés passent. Ni rapports comparés errors-v1 ni build complet ni mesures navigateur sur ce candidat. Le test Playwright écrit le JSON lui-même et ne couvre donc pas la collecte.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/tests/e2e/Tracking.test.ts:7-100, web/scripts/validate-ui.ps1, tools/validation_summary.py | Lire | Qualifier le candidat corrigé en environnement isolé |
| build/validation062/ | Produire | Rapports locaux expurgés |

### Signatures / Structures
`GET /api/v1/projects/{projectId}/tracking, TrackingSnapshot, publish(repo, output, project)`

### Tests à implémenter
Après avis indépendant favorable et réservation autorisée, figer le candidat. Confronter les quatre paires de diagnostics puis les suites, le paquet et la pile isolée au protocole. Inclure une mesure depuis la disponibilité de la preuve en amont du collecteur.

Sur deux projets synthétiques et un lecteur interdit, prouver refus, révocation, absence de marqueur dans réponses et journaux, absence de mutation et de contournement. Rejouer plan modifié, blocage, GO puis fusion, relance, expiration, désordre et reprise, avec preuve du SHA.

À 320 et 1280 px, vérifier clavier, pointeur, focus, noms, erreurs, contraste ≥ 4,5:1 et axe sans violation nouvelle. Examiner les indéterminés. Vérifier annonce unique, aucun doublon, affichage en 6 s au plus et état périmé après 15 s. Conserver les rapports expurgés.

### Critère de fin - tests verts
Depuis la racine avec JDK 25 et les dépendances du projet, suivre [la procédure](../../../guides/workflow.md) et le [protocole](../non-fonctionnel.md). Préparer les paires javac, Checkstyle, TypeScript et ESLint sous build/validation062 avec les suffixes -ref.json et -cand.json. Lancer `python -B tools/validation_summary.py --policy errors-v1 --target 0178e4379410b3e75679900dbd180ee581db6d3c --reports build/validation062/javac-ref.json build/validation062/javac-cand.json --reports build/validation062/checkstyle-ref.json build/validation062/checkstyle-cand.json --reports build/validation062/tsc-ref.json build/validation062/tsc-cand.json --reports build/validation062/eslint-ref.json build/validation062/eslint-cand.json`. Suspendre sur wait, garder le jeton et demander la revue en cas de doute. Après validation et sur mandat d’intégration isolée seulement, faire exécuter en série par qa_execution `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint`, `npm.cmd --prefix web test`, `.\gradlew.bat build` et une seule fois `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`. Zéro erreur, sorties 0, aucune omission. Relier rapports, couverture, vérification des frontières et mesures à la révision.

Faire relire indépendamment. Seul le coordinateur renomme en task-005-done.md après validation, sans désactiver de test.

### Documentation
Consigner les résultats, limites et empreintes au reçu du cycle. Aucun changement d’API. Réserver le guide et le journal à la livraison.
