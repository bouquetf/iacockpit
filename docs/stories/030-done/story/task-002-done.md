# Tâche #002 - Story #030 : Vérifier la couverture de l’inspection JetBrains

## Objectif
Obtenir une inspection complète de l’incrément Gradle local pour les critères C1 à C3 et faire vérifier les preuves avant intégration. Le contrôle reste bloqué tant que la couverture ou les compteurs sont inconnus.

## Contexte
- [Story #030](../story.md), [conception](../conception.md), [qualité](../qualite.md), [protocole](../non-fonctionnel.md).
- [Fiche B01](../validation/2026-12-22-1622-8661456/B01.md) et [index](../validation/2026-12-22-1622-8661456/index.md).
- [Migration Java 25 et analyse de l’export initial](../java25/recu.md). Le contrôle verifyModules est maintenant intégré au script racine. Comparer les sources à la [référence actualisée](../java25/empreintes.json).
- Constats : B01
- Priorité : P0
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Aucune
- La tâche #001 est terminée. Prérequis externe pour cette vérification indépendante du code produit, disposer d’un IDE ou runner qui reconnaît cette copie comme racine de contenu.

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Respecter la gouvernance du dépôt et conserver en anglais code, commentaires, tests, exemples de code et messages de commit. Travailler en lecture seule sur le worktree 030. Ne modifier ni sources, tests, configuration, profil, historique d’audit, état Git ou session utilisateur. Aucune délégation, correction automatique, fermeture d’instance, publication ou commit. Limiter les sorties à un export externe neuf.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| `.idea/inspectionProfiles/Project_Default.xml` | Lire | Vérifier le profil versionné Project Default et son activation. |
| `settings.gradle.kts`, `build.gradle.kts`, `foundation/build.gradle.kts` | Inspecter | Racine iacockpit et bibliothèque :foundation. |
| `foundation/src/main/java/org/jaalon/iacockpit/core/identity/{Actor,ActorProvider}.java` | Inspecter | Vérifier aussi les deux suppressions sous le même chemin sans le préfixe foundation/. |
| `gradle/{cycle.init,invalid-conventions.init}.gradle.kts` | Inspecter | Contrôles de conventions et de cycles. |
| `tools/verify_modules.py`, `Dockerfile`, `compose.yaml`, `.dockerignore` | Inspecter | Documenter la prise en charge par type et toute limite. |

### Signatures / Structures
Conserver pour chaque fichier courant son chemin, son empreinte et la preuve d’analyse dès la ligne 1. Pour chaque diagnostic relever outil, règle, sévérité, fichier, ligne et message. Aucun changement de signature Java ou HTTP.

### Tests à implémenter
Rejouer les contrôles suivants sans ajouter de test produit.

1. Reproduire si le connecteur est disponible les lectures `get_file_problems` avec `projectPath=.worktrees/030`, `errorsOnly=false`, pour `foundation/build.gradle.kts` puis le chemin absolu de `build.gradle.kts`. Les réponses initiales « File not found » et « File is outside project content roots or in an excluded directory » indiquent une absence de preuve. Deux lectures réussies seules restent insuffisantes.
2. Vérifier la racine effective, le SDK 25, les plugins requis, la fin de l’indexation et la concordance avec le disque. Exiger une analyse complète incluant les avertissements faibles. Refuser un rapport vide sans preuve de couverture, un filtre limité aux erreurs, une exclusion inexpliquée ou une autre copie sans les changements locaux.

### Critère de fin - tests verts (obligatoire)
1. Depuis la racine du worktree, exécuter avant et après inspection sous PowerShell et comparer les résultats à l’index et au périmètre ci-dessus.

~~~powershell
git rev-parse --show-toplevel
git rev-parse HEAD
git status --short --untracked-files=all
git diff bd9d74e | git hash-object --stdin
git ls-files --others --exclude-standard -- foundation gradle tools | ForEach-Object { Get-FileHash -LiteralPath $_ }
git diff --exit-code bd9d74e -- .idea/inspectionProfiles/Project_Default.xml
~~~

2. Attendre la base bd9d74e4843a5365c98c94d8c71466f73cd39546 avec cinq fichiers techniques modifiés, deux supprimés et six nouveaux. Comparer les empreintes des fichiers techniques, y compris les non suivis. En cas de divergence, signaler la preuve périmée sans restaurer de fichier.
3. Dans un IDE déjà ouvert sur cette copie, lancer Inspect Code sur le projet entier avec Project Default et exporter les XML hors dépôt. Variante uniquement sur runner Windows dédié sans instance ouverte, avec idea64.exe accessible depuis PowerShell, depuis la même racine.

~~~powershell
Get-Command idea64.exe -ErrorAction Stop
$export = Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $export -ErrorAction Stop
idea64.exe inspect "$PWD" "$PWD\.idea\inspectionProfiles\Project_Default.xml" "$export" -v2
~~~

4. Attendre la fin effective et exiger le code 0 en ligne de commande, la couverture démontrée et zéro diagnostic à chaque sévérité. Ne désactiver aucune règle ni aucun test. Préserver les suites vertes de l’index sur le même état produit. Si un prérequis, un résultat ou une preuve manque, ou si un diagnostic apparaît, restituer le blocage sans correction et laisser la tâche ouverte.
5. Seul le coordinateur peut renommer en `task-002-done.md` après satisfaction des critères et revue indépendante favorable de qa_statique.

### Documentation
Transmettre au relecteur la version de l’IDE, le profil, le SDK, les plugins, les racines, la révision, les empreintes, les commandes, les codes disponibles, la preuve de fin, les XML, les compteurs par sévérité et les limites. Signaler à story-docs l’absence de changement fonctionnel de cette vérification. Différer guide et changelog jusqu’à validation favorable de la story.

### Exemples d’API (si applicable)
Sans objet, aucune route concernée.
