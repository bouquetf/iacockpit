# Développer une story IA Cockpit

## Vérifier un nouveau clone

Depuis la racine, utiliser Git et Python 3.11 ou plus récent. Les scripts de planification utilisent uniquement la bibliothèque standard. Selon le système, remplacer python par python3 ou py -3. Sur Windows, Scoop peut fournir les prérequis absents. Aucune installation globale n’est nécessaire pour lire les profils.

```sh
python -B tools/workflow.py --story 001
python -B .agents/skills/story-plan-fr/scripts/plan.py
python -B -m unittest discover -s tools
python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts
python -B -m unittest discover -s .agents/skills/story-docs/scripts
```

La première commande vérifie les skills, profils, liens, règles et graphe, puis le plan de tâches de 001. Sans --story elle accepte les stories encore sans tâches. Une copie neuve ne contient pas les preuves locales de chaque cycle. Ne pas déduire un verdict du nombre de tâches terminées. Les anciens guides de ia/skills sont des archives. La source active est [.agents/skills](../../.agents/skills/README.md).

Pour l’exécution complète prévoir JDK 21, le wrapper Gradle fourni, Node 22 avec npm et le fichier de verrouillage web, Docker avec Compose v2 et PowerShell 7 sur les systèmes sans Windows PowerShell. Configurer JAVA_HOME et lancer `npm --prefix web ci` dans chaque worktree neuf. Utiliser `sh gradlew build` sur POSIX ou `.\gradlew.bat build` sur Windows. Sur Windows préférer npm.cmd. Le script UI est `pwsh -NoProfile -File web/scripts/validate-ui.ps1`. Les suites Playwright tournent dans Docker. La CLI Playwright interactive est facultative. Pour les inspections JetBrains requises, fournir un IDE configuré avec le profil du dépôt ou le rapport complet du même contenu inspecté sur un poste compatible. Un outil requis absent reste un blocage visible.

## Consulter le schéma PostgreSQL depuis IntelliJ

En attendant la base de test, la source locale d’IntelliJ vise temporairement la base **de production** du [déploiement Compose par défaut](../../compose.yaml). Les tests Quarkus et Chromium continuent à utiliser des bases jetables. Ne jamais les diriger vers cette source.

Sur la machine du déploiement, vérifier que le service `db` est déjà actif. Démarrer uniquement le [relais facultatif](../../compose.ide.yaml) depuis la racine.

```sh
docker compose ps db
docker compose -f compose.yaml -f compose.ide.yaml up -d --no-deps ide-postgres
```

Le relais publie `127.0.0.1:15432` vers `db:5432`. Les autres processus de cette machine peuvent aussi atteindre le port. Le relais ne filtre pas les requêtes et PostgreSQL conserve la responsabilité de l’authentification.

Dans **Database → Data Sources and Drivers**, sélectionner **IA Cockpit - Production PostgreSQL (127.0.0.1:15432)** ou créer une source PostgreSQL locale pour la base `iacockpit`. Utiliser cette URL JDBC sans identifiants.

```text
jdbc:postgresql://127.0.0.1:15432/iacockpit?readOnly=true&readOnlyMode=always&options=-c%20default_transaction_read_only%3Don
```

Conserver le mot de passe dans le coffre de l’IDE. Les options JDBC demandent une session en lecture seule. Elles ne restreignent pas les droits du compte sur le serveur. Vérifier **Test Connection**, sélectionner le schéma `public` et synchroniser les métadonnées. Le fichier local `.idea/dataSources.xml` est ignoré par Git. Vérifier dans **Settings → Languages & Frameworks → SQL Dialects** le dialecte PostgreSQL du projet et le dialecte H2 des anciennes ressources de test H2, si elles existent localement.

Un écart entre les entités de la branche et le schéma déployé peut signaler une migration en attente. Comparer les migrations sur une base jetable avant toute décision de déploiement. Ne pas exécuter Flyway depuis une inspection IDE.

Pour fermer l’accès, arrêter uniquement le relais.

```sh
docker compose -f compose.yaml -f compose.ide.yaml stop ide-postgres
```

Lorsque la base de test sera disponible, remplacer l’hôte, le port, la base et le compte dans la source IntelliJ, la renommer et vérifier la cible avant de synchroniser les métadonnées. Arrêter le relais de production et retirer sa configuration devenue inutile.

## Vérifier les diagnostics avant de clôturer une correction

Les tâches de correction et la validation finale utilisent le même niveau d’exigence. Conserver les preuves dans un dossier neuf sous `build/validation/` et résumer les résultats dans le reçu de la tâche. Pour un nouvel audit, terminer la première ligne de l’index par le verdict exact attendu par `cycle.py bilan`.

1. L’agent `fix_outillage` relève la racine, le commit, le diff local, le JDK Gradle, le niveau de langage du projet et le SDK de l’IDE. Vérifier la fin de l’indexation et les plugins Java, Quarkus, Database Tools, JavaScript et Python. Dans **Inspect Code**, choisir le profil **Project Default** du dépôt et contrôler les fichiers modifiés et ajoutés, y compris les scripts, les tests et le client généré. Conserver l’export XML et la liste des chemins couverts. Ne pas lancer un second processus d’inspection sur une instance utilisateur en service.
2. Pour une mesure par le connecteur, appeler `get_file_problems` avec la racine explicite et `errorsOnly=false` pour chaque fichier. Comparer les chemins normalisés, les empreintes des fichiers avant et après lecture et les diagnostics par sévérité, ligne, colonne et message. Rejouer les chemins modifiés pendant la collecte. Une absence de réponse ou un profil non attesté bloque la validation. Compter aussi les avertissements faibles. Garder les alertes des fichiers locaux étrangers dans une rubrique distincte.
3. Vérifier le profil avec une copie temporaire dans un répertoire analysé. Le dictionnaire HTTP reconnaît `Idempotency-Key`. Une faute de frappe doit rester signalée. Le XML Checkstyle utilise la DTD 1.3 fournie avec Checkstyle 10.26.1 dans `com/puppycrawl/tools/checkstyle/configuration_1_3.dtd`. Comparer la copie du dépôt à celle de la distribution lors des mises à jour. Un élément inconnu doit déclencher une erreur. Ne jamais exclure les fichiers à corriger.
4. Si l’export manque, documenter le blocage de la validation. Lors de la planification, distinguer la collecte de preuves des défauts reproductibles indépendamment du profil, comme une promesse ignorée ou une dépendance obsolète. Confier ces corrections sur mandat explicite au spécialiste concerné. Garder les tâches dépendantes ouvertes jusqu’à la vérification de leurs prérequis. Une relecture indépendante par `qa_statique` et une nouvelle inspection sont nécessaires avant clôture.
5. Pour les dépendances, comparer `npm.cmd --prefix web ci` sur deux copies jetables et vérifier le verrou, les dépréciations et les versions Node locales et Docker. Avec npm 11.19, `npm.cmd --prefix web install-scripts ls` liste les scripts sans décision. Examiner chaque script avant de l’autoriser. Le projet refuse le message de financement facultatif du générateur et autorise l’installation du binaire esbuild pour la seule version examinée. Réexaminer ce choix lors de chaque mise à jour. Conserver les résultats du typage, du lint, des tests, du build et de la suite Chromium isolée.

## Piloter le workflow

- Pour cadrer une évolution utiliser $specification-fr puis $story-fr. Le [plan](../stories/plan-implementation.md) tient compte des priorités fonctionnelles en plus du graphe.
- Pour préparer un lot sans écrire de branche utiliser $story-orchestrator-fr plan stories 025 030. Préciser ensuite la base intégrée pour une exécution réelle. $story-prepare-fr réserve un worktree, vérifie les capacités, puis prépare conception, risques et tâches.
- $story-loop-fr story 002 traite une story déjà découpée. $story-task-fr isole une tâche. $validation-workflow-fr story 002 base master exécute un audit indépendant si master est la base choisie. Sans base explicite vérifier le périmètre, en particulier les commits déjà réalisés.
- Contrôler conception, stratégie non fonctionnelle et seuils avant le code. Lancer les vérifications courtes avant clôture, puis les suites globales, contrôles IDE, parcours et mesures avant verdict. Faire le bilan après chaque cycle. Après deux cycles automatiques au maximum ou blocage, seule une demande de reprise motivée ouvre une nouvelle série. Sur GO, mettre à jour le guide et le changelog fonctionnels, puis rendre la main.
- La proposition de PR et le nettoyage sont des opérations distinctes sur demande. Aucun déploiement produit automatique. La [CI/CD locale](../specification/ci-cd-locale.md) est planifiée séparément.

Sans intégration native, ouvrir le SKILL.md de chaque étape et transmettre au client le contenu du profil correspondant dans .codex/agents. Déclarer les limitations de contexte. Respecter la [gouvernance](../architecture/gouvernance-agents.md). Les contrôles Python vérifient les déclarations, sans exécuter les modèles ni créer les permissions système.
