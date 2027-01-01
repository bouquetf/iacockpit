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

Pour l’exécution complète prévoir JDK 25, le wrapper Gradle fourni, Node 22 avec npm et le fichier de verrouillage web, Docker avec Compose v2 et PowerShell 7 sur les systèmes sans Windows PowerShell. Configurer JAVA_HOME et lancer `npm --prefix web ci` dans chaque worktree neuf. Utiliser `sh gradlew build` sur POSIX ou `.\gradlew.bat build` sur Windows. Sur Windows préférer npm.cmd. Le script UI est `pwsh -NoProfile -File web/scripts/validate-ui.ps1`. Les suites Playwright tournent dans Docker. La CLI Playwright interactive est facultative. Pour les inspections JetBrains requises, fournir un IDE configuré avec le profil du dépôt ou le rapport complet du même contenu inspecté sur un poste compatible. Un outil requis absent reste un blocage visible.

Vérifiez `java -version` et `./gradlew --version` (sous Windows, `.\gradlew.bat --version`). Utilisez un JDK 25 pour `JAVA_HOME`, le SDK du projet IntelliJ et la JVM Gradle. Choisissez le niveau de langage 25 et synchronisez le projet. Gradle sélectionne la chaîne de compilation Java 25 pour la compilation et les tests. Les images de construction et d’exécution utilisent également Java 25.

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

## Politique des nouveaux cycles

Appliquer les [décisions transversales](../specification/exigences-non-fonctionnelles.md). Les nouveaux plans utilisent `errors-v1`. Ajouter `--policy errors-v1` aux commandes de comparaison `tools/diagnostics.py` et `tools/validation_summary.py`. Comparer les outils obligatoires, conserver les avertissements recensés sans bloquer sur leur seule présence. Une erreur nouvelle ou aggravée et une preuve obligatoire manquante restent bloquantes. La revue de conception Q6 reste obligatoire. Les inspections IDE ou équivalentes sont recommandées et se traitent séparément. Les règles plus strictes ci-dessous concernent les anciens plans. Ne pas modifier leurs verdicts.

## Vérifier les diagnostics avant de clôturer une correction

Les tâches de correction et la validation finale utilisent le même niveau d’exigence. Conserver les preuves dans un dossier neuf sous `build/validation/` et résumer les résultats dans le reçu de la tâche. Pour un nouvel audit, terminer la première ligne de l’index par le verdict exact attendu par `cycle.py bilan`.

1. L’agent `fix_outillage` relève la racine, le commit, le diff local, le JDK Gradle, le niveau de langage du projet et le SDK de l’IDE. Vérifier la fin de l’indexation et les plugins Java, Quarkus, Database Tools, JavaScript et Python. Dans **Inspect Code**, choisir le profil **Project Default** du dépôt et contrôler les fichiers modifiés et ajoutés, y compris les scripts, les tests et le client généré. Conserver l’export XML et la liste des chemins couverts. Ne pas lancer un second processus d’inspection sur une instance utilisateur en service.
2. Pour une mesure par le connecteur, appeler `get_file_problems` avec la racine explicite et `errorsOnly=false` pour chaque fichier. Comparer les chemins normalisés, les empreintes des fichiers avant et après lecture et les diagnostics par sévérité, ligne, colonne et message. Rejouer les chemins modifiés pendant la collecte. Une absence de réponse ou un profil non attesté bloque la validation. Compter aussi les avertissements faibles. Garder les alertes des fichiers locaux étrangers dans une rubrique distincte.
3. Vérifier le profil avec une copie temporaire dans un répertoire analysé. Le dictionnaire HTTP reconnaît `Idempotency-Key`. Une faute de frappe doit rester signalée. Le XML Checkstyle utilise la DTD 1.3 fournie avec Checkstyle 10.26.1 dans `com/puppycrawl/tools/checkstyle/configuration_1_3.dtd`. Comparer la copie du dépôt à celle de la distribution lors des mises à jour. Un élément inconnu doit déclencher une erreur. Ne jamais exclure les fichiers à corriger.
4. Si l’export manque, documenter le blocage de la validation. Lors de la planification, distinguer la collecte de preuves des défauts reproductibles indépendamment du profil, comme une promesse ignorée ou une dépendance obsolète. Confier ces corrections sur mandat explicite au spécialiste concerné. Garder les tâches dépendantes ouvertes jusqu’à la vérification de leurs prérequis. Une relecture indépendante par `qa_statique` et une nouvelle inspection sont nécessaires avant clôture.
5. Pour les dépendances, comparer `npm.cmd --prefix web ci` sur deux copies jetables et vérifier le verrou, les dépréciations et les versions Node locales et Docker. Avec npm 11.19, `npm.cmd --prefix web install-scripts ls` liste les scripts sans décision. Examiner chaque script avant de l’autoriser. Le projet refuse le message de financement facultatif du générateur et autorise l’installation du binaire esbuild pour la seule version examinée. Réexaminer ce choix lors de chaque mise à jour. Conserver les résultats du typage, du lint, des tests, du build et de la suite Chromium isolée.

## Comparer les diagnostics statiques

Chaque nouveau `cycle.py debut` inscrit `diagnosticsPolicy` dans le plan. Le bilan reprend cette valeur. Les anciens plans `regressions-v1` conservent leurs règles. Une reprise conserve le plan existant. Sans plan, sans champ ou en mode `strict`, toute erreur ou alerte reste bloquante. Une valeur inconnue ou mal formée bloque la reprise et le bilan, même avec un audit GO. Aucun résultat n’est écrit. Reprendre avec une version du script qui reconnaît la politique du plan. Pour revenir au mode strict sur les cycles futurs, fixer `DIAGNOSTICS_POLICY` à `"strict"` dans `cycle.py`. Ne modifier aucun ancien plan, index ou verdict.

Depuis la racine, désigner la cible locale vérifiée et conserver les rapports hors du dépôt. Exemple pour une cible `master` locale actualisée et deux rapports dans le dossier parent.

```sh
python -B tools/diagnostics.py --target master --snapshot
python -B tools/diagnostics.py --target master ../reference.json ../candidate.json
```

En local, vérifier que `reference.revision` est l’unique ancêtre commun de HEAD et de la cible. Pour une fusion, utiliser un candidat propre et ajouter `--combined` aux deux commandes avec le SHA cible au lieu de `master`. La cible doit être un ancêtre strict du candidat et la plage introduite ne doit contenir aucune fusion, même suivie de commits linéaires. Les empreintes SHA-256 couvrent les chemins et identifiants de blobs de la référence et les octets locaux du candidat, fichiers non suivis non ignorés compris. Les conversions de fins de ligne peuvent donc changer l’empreinte. Les liens symboliques et sous-modules ne sont pas pris en charge.

1. Relever le snapshot avant et après collecte. Analyser la référence dans une copie isolée fidèle au commit et le candidat sur disque. Recommencer si un contenu change. Vérifier séparément les dépendances, entrées ignorées, options et profils. Conserver les attestations de couverture et les rapports originaux en lieu sûr. La CLI vérifie les empreintes et les métadonnées déclarées, la revue atteste la fidélité des exports et de leur normalisation.
2. Pour chaque outil, produire deux fichiers JSON UTF-8 comme ci-dessous. Reporter `revision` et `fingerprint` du côté correspondant. Utiliser des chaînes non vides et identiques pour l’outil, sa version, l’empreinte de sa configuration et la définition du périmètre. Attester `complete` uniquement après analyse complète du même périmètre logique, y compris les fichiers affectés indirectement. Un tableau vide exige la même preuve.
3. Fournir une entrée par occurrence avec chemin Git relatif exact, règle, symbole qualifié, empreinte du contexte stable hors ligne et gravité `weak`, `warning` ou `error`. Ne pas exporter de message brut. Si une identité ou une gravité est incertaine, demander une revue.

```json
{
  "revision": "<commit>",
  "fingerprint": "<sha256>",
  "tool": "lint",
  "version": "1.0",
  "profile": "<configuration-digest>",
  "scope": "all-project-sources",
  "complete": true,
  "findings": [
    {"path":"tools/workflow.py","rule":"unused","symbol":"main","context":"<context-digest>","severity":"weak"}
  ]
}
```

Le rapprochement suit les renommages Git puis les déplacements uniques à contenu identique, y compris les textes passés de LF à CRLF. Si une suppression et un ajout encore sans correspondance portent la même règle, le même symbole et le même contexte, la comparaison renvoie `pending` (code 2), même si la gravité change. Pour un fichier déplacé, modifié et encore non suivi, attendre son indexation dans le flux normal. Vérifier que `git diff -M --name-status <référence> --` indique un renommage (`R`), puis relancer la comparaison avec des empreintes à jour. Si le doute persiste, demander une revue ciblée. À identité égale, consommer les gravités identiques en premier puis les autres par gravité décroissante, une seule fois par occurrence. Conserver dans l’index la politique, les métadonnées vérifiées, les empreintes, les codes et les totaux par classe. La sortie donne le SHA-256 UTF-8 de chaque métadonnée et masque le contexte via un identifiant SHA-256 du tableau JSON Python par défaut `[chemin après renommage, règle, symbole, contexte]`.

- Le code 0 (`pass`) permet de poursuivre. Consigner séparément les diagnostics inchangés (`unchanged`), améliorés (`improved`) et résolus (`resolved`).
- Le code 1 (`regression`) impose **NO GO** et correction des diagnostics nouveaux (`new`) ou aggravés (`worsened`), même faibles.
- Le code 2 (`pending`) ou une preuve ambiguë exige une collecte ou revue ciblée. Si la comparaison reste impossible, rendre **NO GO**, ouvrir une fiche de contrôle bloqué et inscrire hors tableau la ligne exacte `- Blocage externe : oui`. Le bilan produit `PAUSE` même avec tâches ouvertes. Après preuve valide, bilan transmis et reprise explicite, utiliser `cycle.py debut <id> --accord <cycle> --objectif "<objectif choisi>" --nouvelle` puis un nouvel audit.

Poursuivre les contrôles indépendants et exiger compilation, tests, sécurité, architecture et couverture. Le code de comparaison seul ne vaut jamais décision de livraison.

### Préparer et vérifier une équivalence d’inspection JetBrains

Utiliser cette voie uniquement si une revue indépendante peut établir la même couverture que **Project Default** sur les deux contenus. Les exports natifs complets restent utilisables directement. Depuis la racine de confiance avec Python 3.13 et JDK 25, choisir un dossier privé neuf hors dépôt, dont le parent existe. Dans les exemples PowerShell, `$target` désigne le SHA cible. Ajouter `--combined` à **tous** les appels pour un candidat combiné propre. Garder les instantanés avant et après collecte comme indiqué ci-dessus.

```powershell
python -B -m tools.inspection_equivalence prepare --target $target --directory ../inspection
```

Le code 0 de `prepare` signifie uniquement que le brouillon `decision.json` existe. Sans export, chaque chemin est manquant. Pour chaque côté (`reference`, `candidate`), consulter `sides` puis `expected` (inventaire CI), `missingDirect` (hors inspection directe) et `missing` (sans aucune pièce). Le champ `template` fournit le modèle JSON à copier pour chaque pièce. Déplacer le brouillon en lieu sûr hors de ce dossier avant de relancer la même commande avec les pièces. Aucun écrasement automatique.

Le résumé de `prepare` compte séparément, pour chaque côté, les chemins sans pièce (`missing`) et les chemins dont la pièce déclare `complete: false` (`incomplete`). Les deux compteurs doivent être nuls avant vérification.

1. Dans chacun des deux sous-dossiers créés, déposer `direct.json` pour la partie réellement inspectée et un `extra-<id>.json` par complément, avec un identifiant en lettres ASCII, chiffres, tirets ou soulignements. Utiliser les mêmes noms de pièces JSON des deux côtés et une valeur `command` identique pour chaque paire de même nom. Ne garder que ces fichiers et les preuves brutes qu’ils référencent. Renseigner `proof` avec un simple nom de fichier adjacent distinct des noms réservés, par exemple `run-1.zip`, et `proofSha256` avec le SHA-256 hexadécimal minuscule de ses octets. Conserver les originaux privés.
2. Garder les champs préremplis, notamment côté, révision, empreinte, profil et périmètre. Renseigner `version` avec la même version IDE de référence, `command` avec la commande effective et la version de chaque outil utilisé, `durationMs` avec une durée entière positive. Lister les chemins Git exacts dans `covered`, une seule fois par côté sur l’ensemble des pièces. Copier chaque occurrence dans `findings` au format précédent, y compris les doublons. Conserver les niveaux natifs `GRAMMAR_ERROR` pour `GrazieInspection` et `STYLE_SUGGESTION` pour `GrazieStyle`. Attester `complete: true` uniquement pour une pièce complète sur ses chemins. Une simple vérification de syntaxe ne démontre pas l’équivalence.
3. Relancer `prepare`. Faire confronter par le relecteur les deux inventaires, commandes, versions, règles attendues, tentatives et multiplicités aux preuves et aux occurrences exportées. Examiner les doublons signalés dans `duplicates`. Exiger `missing` vide des deux côtés. Dans le nouveau `decision.json`, justifier chaque pièce dans `reasons` sous son côté et son nom de fichier, en expliquant la couverture des chemins et tout doublon. Pour chaque entrée de `levels`, renseigner `severity` (`weak`, `warning` ou `error`) et motiver le classement dans `reason` pour les deux versions. Toute ambiguïté suspend l’approbation.
4. Obtenir par un canal indépendant, hors candidat, le SHA-256 approuvé des octets du dossier de décision final `decision.json`, qui inclut les empreintes des pièces et des preuves. Utiliser cette valeur dans `$approved`. Choisir un répertoire de sortie neuf hors du dépôt et du dossier de décision.

```powershell
python -B -m tools.inspection_equivalence verify --target $target --directory ../inspection --approved $approved --output ../verified
python -B tools/diagnostics.py --target $target ../verified/reference.json ../verified/candidate.json
```

Exécuter la seconde commande seulement après un code 0 ou 1 de `verify`. Les deux rapports conservent les occurrences et cumulent les durées des pièces. Archiver `receipt.json` qui relie leurs empreintes au dossier approuvé. Le code 1 signale une régression, même faible. Le code 2 laisse la comparaison en attente sans produire de rapports. Pour vérifier ce refus, omettre `--approved`. Les tests synthétiques `python -B -m unittest tools.test_inspection_equivalence` couvrent ces trois issues.

La CI reconnaît uniquement les déplacements uniques à contenu identique. Git peut aussi reconnaître un renommage avec modification. Si la CI refuse le rapprochement ou si les deux méthodes classent différemment une occurrence, même à totaux égaux, `verify` retourne 2 sans produire de rapports.

L’outil vérifie les empreintes et les déclarations. La personne indépendante atteste la fidélité des exports aux originaux, la couverture effective et le bien-fondé des correspondances. Un condensat fourni par le candidat ou le succès d’un test synthétique ne constitue aucune approbation. Pour la [revue CI](../../ci/README.md#revue-indépendante), ne reprendre les objets `jetbrains` que si les révisions et empreintes correspondent exactement aux inventaires de la tentative. La revue complète du paquet et son approbation restent obligatoires.

### Sélectionner le JDK 25 dans IntelliJ ou Scoop

Dans **Project Structure > SDKs**, utiliser le JDK Temurin 25 déjà enregistré. Si nécessaire, choisir **Download JDK** pour Temurin 25 ou ajouter le dossier d’une installation Scoop existante avec **Add JDK**. Sur un poste équipé du bucket Java de Scoop, la commande `scoop install temurin25-jdk` installe ce JDK. Une seule installation suffit. L’entrée du projet doit se nommer `temurin-25`. Préserver les entrées utilisées par d’autres projets.

Dans **Project Structure > Project**, vérifier **SDK** et le niveau 25. Dans **Settings > Build, Execution, Deployment > Build Tools > Gradle**, relever la **Gradle JVM** effective. Depuis la racine du worktree de confiance, vérifier le wrapper et la présence de sa distribution en cache avant de lancer la sonde. Exemple PowerShell pour IntelliJ IDEA 2026.3 sous Windows, à adapter à la version ouverte.

```powershell
$table = Join-Path $env:APPDATA 'JetBrains\IntelliJIdea2026.3\options\jdk.table.xml'
python -B tools/workspace_check.py --ide-jdk-table "$table" --probe-gradle
```

Le contrôle lit uniquement les métadonnées de l’installation référencée par l’entrée Java `temurin-25` sous `~/.jdks` ou `$SCOOP/apps/temurin25-jdk/current` (par défaut `~/scoop`). Il vérifie la version dans `release`, la présence de `java` et de `javac` et la stabilité de la cible. Il n’exécute aucun chemin extrait de la table. Pour un autre emplacement, remplacer `--ide-jdk-table` par `--ide-sdk` suivi du chemin absolu vérifié. Ne jamais copier ni versionner la table personnelle.

Lorsque la JVM Gradle est implicite, ajouter `--ide-gradle` suivi du chemin vérifié dans IntelliJ. Une sélection explicite du SDK projet ou de `#JAVA_HOME` permet au mode table de reprendre le contrôle correspondant. Confirmer chaque plugin réellement actif avec `--active-plugin` et son nom. Un code 1 laisse les vérifications manquantes en attente. Le succès de la commande Gradle seule ne prouve pas les réglages de l’IDE.

L’IDE Linux des images d’inspection exige son propre JDK Linux. Ne monter ni les exécutables Windows ni la table personnelle dans ces conteneurs. Voir les [preuves de la reprise SDK](../stories/058-done/cycles/005/task-002.md).

### Qualifier Qodana sur un poste isolé

**En attente de qualification.** Le fichier [qodana.yaml](../../qodana.yaml) désigne le profil **Project Default** du dépôt sans activer de hook. Garder l'inspection IntelliJ sur tout le périmètre. Les tests de conversion ne prouvent aucune équivalence.

JetBrains autorise les [linters Community sans jeton](https://www.jetbrains.com/help/qodana/contributors.html). L'[accord Community](https://www.jetbrains.com/legal/docs/agreements/qodana/community-linters/community-linters.pdf) inclut l'utilisation parmi les modalités d'acceptation. Vérifier au préalable que cet usage est couvert. À défaut, suspendre les scans. Le poste observé le 27 décembre 2026 disposait de 32 processeurs logiques dans Docker, de 62,7 Gio et des deux images locales suivantes. Le contrôle des métadonnées hors réseau a relevé JBR 25.0.5.1. Les mesures du cycle 004 portent uniquement sur les témoins Java et Python.

| Image JetBrains Community 2026.3 | SHA-256 local | Plateforme intégrée |
| --- | --- | --- |
| `qodana-jvm-community` | `68b958e80146950bbd4b45972ac319a74f564a29cb9d46ce016d81e6613ef663` | IntelliJ IDEA 2026.3.1 RC, 263.8789 |
| `qodana-python-community` | `e6c1ac219b96d7a845d8ea0633eed620946cb6bb759d635f33d1c5dcc9be128f` | PyCharm 2026.3 RC, 263.9295 |

L’utilisateur a confirmé son accord pour les essais Community sur ce poste. Le 27 décembre 2026, sur la révision `7fba426`, le premier essai Python sur témoin sain a été interrompu (code 137). Lors des reprises séquentielles à froid avec `--air-gapped`, `--disable-update-checks` et le réseau coupé, chaque moteur a tenté trois fois de joindre `qodana.cloud/api/versions`. Les deux ont quitté avant analyse avec le code 1, sans SARIF ni publication. Les 60 438 ms pour Python et 60 473 ms pour la JVM mesurent le délai avant échec. Les traces locales restent hors Git dans `build/058/qualification-aad88f32`. Aucun export IntelliJ comparable n’est disponible. Maintenir les inspections IntelliJ et laisser Qodana désactivé jusqu’à qualification hors réseau.

Après vérification des conditions, utiliser deux projets jetables hors dépôt, l'un sain et l'autre avec les défauts ci-dessous. Copier uniquement les témoins, leurs dépendances de test, le profil versionné et `qodana.yaml`. Inspecter les mêmes octets dans IntelliJ avec JDK 25 et chaque moteur applicable. Épingler l'image par son empreinte. Imposer `docker run --rm --pull never --network none`, sans jeton, socket, identifiants, publication, service partagé ni montage du dépôt. Monter le projet jetable dans `/data/project`, les résultats privés dans `/data/results` et un cache dédié dans `/data/cache`. Vérifier les journaux et les tentatives de connexion. Toute dépendance manquante ou demande de connexion suspend le contrôle.

| Langage | Témoins sain puis défectueux | Inspection complémentaire obligatoire tant que l'équivalence reste inconnue |
| --- | --- | --- |
| Java, Gradle | variable utilisée puis ignorée, donnée validée puis injectée dans une requête synthétique | IntelliJ Java, Quarkus, Gradle et `JvmTaintAnalysis` (`WARNING`) |
| Python | variable locale lue puis inutilisée | Plugin Python, dont `PyUnusedLocalVariableInspection` |
| TypeScript, JavaScript, HTML et CSS | symbole utilisé puis inutilisé, propriété CSS valide puis inconnue | Plugins web sur toutes les sources, client généré inclus |
| SQL, scripts, configuration et autres fichiers du périmètre #056 | syntaxe valide puis invalide par langage, en-tête `Idempotency-Key` puis en-tête inconnu | Database Tools et plugins applicables, dont `IncorrectHttpHeaderInspection` (`WARNING`) pour les en-têtes |

Relever pour chaque fichier les règles actives, les occurrences, leurs symboles et les niveaux natifs, y compris au moins une occurrence réellement classée `WEAK WARNING` dans IntelliJ. Adapter le témoin si ce niveau manque. Comparer les inventaires complets sur les deux projets. Refaire trois paires séquentielles par moteur et par projet, cache neuf puis cache réutilisé à entrées constantes. Archiver hors Git les versions, empreintes, commandes, codes, millisecondes et pics mémoire. Reporter les mesures en cas de contention Jenkins. Tout écart de règle, de niveau, d'identité ou de couverture requiert un export IntelliJ complémentaire sur les deux côtés.

#### Résultats partiels du 27 décembre 2026 sur `0745fbc`

Les CLI intégrées 2026.3.479 (JVM) et 2026.3.512 (Python) décrivent `--air-gapped` pour les statistiques et `--disable-update-checks` pour les mises à jour. Leur aide ne garantit pas la suppression de la découverte des versions. Les deux images déclarent aussi la commande native `qodana` dans `/opt/idea/product-info.json`. Elle a produit six SARIF sous **Project Default**, plan Community, code 0. Le moteur avertit qu'il ignore la configuration globale et les imports sans `config-dir`. Les témoins utilisent uniquement le profil local.

Pour reproduire cette sonde après résolution des demandes réseau, reprendre l'isolation et les trois montages ci-dessus, avec projet en lecture seule et répertoires neufs. Remplacer le point d'entrée par `--entrypoint /usr/bin/timeout` et passer après l'identifiant local `sha256:…` les arguments `-k 5 80 /opt/idea/bin/idea qodana /data/project /data/results`. Pour Python, remplacer `idea` après `bin/` par `pycharm` et ajouter avant l'image `--env JAVA_TOOL_OPTIONS=-Didea.plugins.path=/opt/idea/custom-plugins`. Conserver aussi les journaux internes avant destruction du conteneur. Le répertoire des résultats seul ne les contenait pas.

IntelliJ IDEA 2026.3.2 (IU-263.9005.84, JBR 25) a inspecté les mêmes octets Java et Python avec la racine déclarée source. Le témoin calcule une variable locale puis la renvoie, ou renvoie zéro pour introduire le défaut. Les durées ci-dessous incluent le démarrage Docker. Ce sont des essais unitaires de démarrage, hors protocole de mesure à froid et à chaud.

| Témoin | IntelliJ Project Default | Qodana Community |
| --- | --- | --- |
| Python | Aucun diagnostic puis `PyUnusedLocalVariableInspection` en `WEAK WARNING` | Même résultat, SARIF `note` converti en `weak` (14 178 puis 12 878 ms) |
| Java sans module explicite côté Qodana | Deux `unused` et un `UnnecessaryLocalVariable`, puis trois `unused` et un `SameReturnValue`, tous en `WARNING` | Aucun diagnostic dans les deux cas (22 566 puis 20 234 ms). Le rapport indique un niveau de langage 27 et aucune racine de SDK. Résultats inutilisables |
| Défaut avec module explicite, source Java dans `src`, SDK et niveau 25 | Même contenu source que le défaut précédent, structure différente | JVM, trois `unused` et un `SameReturnValue` en `WARNING` (24 640 ms, pic de 1 843 191 808 octets). Python, même avertissement faible (13 188 ms, pic de 1 282 428 928 octets) |

**Qualification suspendue.** Les journaux internes du dernier essai montrent des résolutions DNS bloquées pour `www.jetbrains.com` (service de licence), `buildserver.labs.intellij.net` (plugins) et, côté JVM, `download.jetbrains.com`. Le réseau Docker était coupé. Aucune transmission externe ni publication observée. Le code 0 ne garantit donc pas l'absence de demandes réseau. Le cycle 004 consigne les séries autorisées ultérieurement sur témoins isolés. Les preuves locales figurent dans `build/wave2/a2-*` et `build/wave2/idea/evidence.json`. Vérifier les racines source et le SDK effectif avant toute comparaison. Conserver les inspections IntelliJ du tableau, notamment `unused`, `UnnecessaryLocalVariable`, `SameReturnValue` et `PyUnusedLocalVariableInspection` sur les deux versions. Les autres langages et l'inventaire complet des règles restent à qualifier.

#### Couverture observée sur les témoins du cycle 007

Les [relevés par moteur](../stories/058-done/cycles/007/matrix.json) distinguent une analyse sans diagnostic d’un échec. Les images Community ne suffisent pas à confirmer toutes les inspections obligatoires. Garder les inspections complémentaires sur les deux versions. Si une pièce ou une règle manque, laisser la décision en attente.

| Périmètre | Observation et contrôle à conserver |
| --- | --- |
| Java et Gradle | IntelliJ et Qodana JVM observent la variable inutilisée et le retour constant. Les effectifs divergent sur certaines références. Le script Gradle présente des accès non résolus et un avertissement supplémentaire sur l’affectation du témoin défectueux. Vérifier le contexte Gradle, Quarkus et l’analyse de flux dans IntelliJ. |
| Python | PyCharm et Qodana Python retrouvent la variable inutilisée en avertissement faible. Vérifier le plugin Python sur tout le périmètre. |
| HTML, JSON, YAML | Les témoins font apparaître les balises incohérentes et les clés répétées. Le doublon YAML apparaît côté Python. Maintenir les compléments par langage. |
| TypeScript, JavaScript, CSS, SQL, HTTP et shell | Les défauts injectés n’ont produit aucune alerte dédiée. Exiger les exports des plugins applicables, notamment les outils web, Database Tools et le contrôle des en-têtes HTTP. Aucune équivalence déduite pour les scripts ou formats non sondés. |

Lors de ces essais, le nom `temurin-25` nécessite aussi la table du JDK Linux pour le lanceur Qodana JVM. Préparer le SDK et exécuter `warmup` dans le même environnement que pour l’inspection Java ci-dessous, puis appeler `/opt/idea/bin/idea qodana /tmp/probe /data/results` sur la copie jetable. Vérifier que les fichiers d’entrée restent identiques. Les demandes de vérification de l’offre d’essai restent bloquées par le réseau du conteneur. Aucune modification du mécanisme de licence.

#### Stabiliser et mesurer les inspections sur les témoins

Le cycle 007 utilise `-XX:ActiveProcessorCount=1` dans `JAVA_TOOL_OPTIONS` pour chaque processus du témoin ciblé, en plus des options du moteur. Ne pas modifier les options globales de l’IDE. Le doublon natif de l’inspection Java observé avec quatre processeurs visibles ne s’est pas reproduit sur les [24 passages mesurés](../stories/058-done/cycles/007/timings.json). Garder le contrôle de position actif. Cette observation ne garantit pas l’absence de doublon sur un autre projet.

Pour reproduire, utiliser le même profil, un état de référence puis un état avec variable Python ignorée et fermeture HTML incohérente. Garder la source Java inchangée. Par moteur et par état, lancer trois conteneurs neufs successifs avec quatre CPU au maximum, 6 Gio de mémoire et réseau coupé. Dans chaque conteneur, conserver les index entre les deux processus et séparer les sorties. Inclure `warmup` dans le premier temps IntelliJ puis relancer seulement `inspect`. Pour Qodana Python, utiliser deux appels natifs avec les plugins de l’image, sans publication. Contrôler les journaux et les rapports des deux passages.

| Moteur sur témoins, six paires | Médiane à froid | Médiane à chaud |
| --- | ---: | ---: |
| IntelliJ IDEA, inspection complémentaire | 33,705 s | 13,129 s |
| Qodana Python Community | 13,449 s | 13,484 s |

Ces temps excluent le démarrage du conteneur et ne prédisent pas le délai sur le dépôt complet. Le [contrôle anticipé](../stories/058-done/cycles/007/index-verified.json) sur les rapports déjà produits a pris 803 ms à l’import puis 476 ms en réemploi. Il ne faut pas ajouter ces durées au coût du moteur pour estimer un gain garanti.

#### Mesures du 29 décembre 2026 sur `0275a2f`

Une autorisation limitée aux témoins synthétiques a permis de poursuivre malgré les requêtes bloquées. Le [relevé du cycle 004](../stories/058-done/cycles/004/measurements.json) contient 24 rapports validés par le convertisseur, regroupés en trois paires par état et moteur. Chaque paire utilise un conteneur neuf puis relance le processus dans ce même conteneur. Les temps en ms englobent le processus natif, hors démarrage Docker. Le pic mémoire cumulé du conteneur atteint au maximum 2 379 411 456 octets.

| Moteur et état | Froid | Chaud | Résultats par passage |
| --- | --- | --- | --- |
| JVM, variable lue | 23 519 / 22 540 / 22 233 | 19 907 / 19 701 / 19 597 | Deux `unused`, un `UnnecessaryLocalVariable` |
| JVM, variable ignorée | 23 867 / 22 487 / 22 471 | 20 092 / 19 713 / 19 643 | Trois `unused`, un `SameReturnValue` |
| Python, variable lue | 12 350 / 10 741 / 10 781 | 11 398 / 10 680 / 10 831 | Aucun |
| Python, variable ignorée | 10 696 / 10 676 / 10 911 | 10 679 / 10 699 / 10 798 | Un `PyUnusedLocalVariableInspection` faible |

Pour reproduire dans le même périmètre autorisé, utiliser les images locales du tableau, `--pull=never --network=none --cpus=4 --memory=6g --pids-limit=512 --security-opt=no-new-privileges`. Vérifier que seule l’interface de boucle locale existe. Monter uniquement le témoin en lecture seule et sa sortie privée. Avec `--entrypoint /bin/sh`, lancer deux fois la commande native ci-dessus avec délai de 140 s, dans des sorties distinctes `cold` et `warm`, en gardant `-Didea.system.path=/tmp/idea-system` et les plugins Python le cas échéant. Utiliser le module explicite, le profil local et le YAML versionné. Recueillir aussi les fichiers `idea.log` avant la destruction du conteneur.

Les occurrences et gravités concordent avec les exports IDE antérieurs sur les mêmes octets source et profil. Le témoin Java de référence comporte déjà trois avertissements. Le journal IDE signale un JDK mal configuré. Une contre-vérification par `idea inspect` dans l’image JVM s’arrête sur `25 not found`. Le runtime JBR 25 ne suffit donc pas à établir la disponibilité du SDK du projet. Les journaux internes partiels des paires défectueuses confirment les trois domaines bloqués ci-dessus malgré `airGapped: true`. Une valeur `null` signifie que le journal interne manque. Le réseau reste coupé. Maintenir les compléments IntelliJ et la suspension sur projet réel.

#### Contrôler le SDK Linux sur les témoins Java

Le [cycle 005](../stories/058-done/cycles/005/task-002.md) complète les mesures du cycle 004. Dans chaque conteneur neuf sans réseau, monter le JDK Temurin Linux 25 en lecture seule sous `/opt/sdk`. Copier le témoin dans `/tmp/probe`, avec SDK projet `temurin-25` de type `JavaSDK`, niveau `JDK_25` et module héritant du SDK. Générer une table temporaire dans `/tmp/conf/options/jdk.table.xml` avec le même nom et type, `homePath` égal à `/opt/sdk` et une racine de classes `jrt:///opt/sdk!/<module>` par module de `/opt/sdk/bin/java --list-modules` en retirant le suffixe de version. Garder les sorties privées.

Le [cycle 006](../stories/058-done/cycles/006/task-002.md) remplace la relance de l’inspection par une initialisation explicite. Sur ces seuls témoins, dans un conteneur neuf par état, attendre la fin de `warmup` avant l’unique `inspect`. Désactiver les mises à jour des données de compatibilité Gradle et des catalogues de plugins uniquement dans le processus isolé. Conserver les journaux internes des deux étapes. Vérifier les propriétés à chaque changement d’image.

```sh
set -eu
test "$(ls /sys/class/net)" = lo
export JAVA_HOME=/opt/sdk
export JAVA_TOOL_OPTIONS="-XX:ActiveProcessorCount=1 -Dgradle.compatibility.update.interval=0 -Dupdate.source.initialization.enabled=false -Didea.config.path=/tmp/conf -Didea.headless.enable.statistics=false"
cd /tmp/probe
mkdir -p /tmp/conf/options
/opt/sdk/bin/java --list-modules > /tmp/modules.txt
grep -q '^java.base@25' /tmp/modules.txt
{
    echo '<application><component name="ProjectJdkTable"><jdk version="2">'
    echo '<name value="temurin-25"/><type value="JavaSDK"/>'
    echo '<version value="Eclipse Temurin 25"/><homePath value="/opt/sdk"/>'
    echo '<roots><classPath><root type="composite">'
    while IFS=@ read -r module version; do
        printf '<root url="jrt:///opt/sdk!/%s" type="simple"/>\n' "$module"
    done < /tmp/modules.txt
    echo '</root></classPath></roots></jdk></component></application>'
} > /tmp/conf/options/jdk.table.xml
/opt/sdk/bin/javac --release 25 -d /tmp/compiled src/*.java
timeout -k 5 120 /opt/idea/bin/idea warmup --project-dir=/tmp/probe \
    --build=false --configure-project=true --convert-project=false --index-git-log=false \
    > /data/results/warmup.log 2>&1
grep -Fxq 'IDE Warm-up finished.' /data/results/warmup.log
timeout -k 5 120 /opt/idea/bin/idea inspect /tmp/probe \
    /tmp/probe/.idea/inspectionProfiles/Project_Default.xml /data/results/xml -v2 \
    > /data/results/output.log 2>&1
grep -Fxq 'Done.' /data/results/output.log
test -s /data/results/xml/unused.xml
```

Refuser tout échec des commandes. Pour un témoin positif mono-fichier, contrôler d’abord le SARIF intégral avec `sarif`, puis appeler le comparateur avec les octets XML et le document natif associé.

```python
findings = sarif(native, source, covered)
count = check_ide_witness(exports, findings, native=native, path=path, exit_code=exit_code, log=log)
```

Importer les deux fonctions de `tools.qodana_report`. `exports` associe chaque nom de fichier XML à ses octets. `source` identifie le moteur et sa version, `covered` les couples fichier et règle déjà vérifiés. `path` est le chemin Git du témoin et `log` la sortie texte native de l’inspection. Le contrôle exige les mêmes chemins, règles, gravités et positions de départ. La colonne SARIF démarre à un et le décalage XML à zéro. Les positions sont exprimées en unités UTF-16. Un doublon de règle au même emplacement suspend la comparaison, même si les deux rapports le contiennent. Ne jamais le supprimer pour rétablir les comptes. Une absence de diagnostic ne prouve pas la couverture. Voir la [matrice du cycle 007](../stories/058-done/cycles/007/matrix.json).

#### Convertir des preuves privées après revue

Depuis la racine de confiance, préparer pour chaque côté un inventaire JSON UTF-8 privé près de ses fichiers. Le relecteur en vérifie l'exhaustivité, la cohérence des versions, les paramètres, la fidélité aux originaux et la stabilité des identifiants. Il transmet le SHA-256 des octets de chaque inventaire par un canal indépendant. La présence d'une règle au catalogue SARIF ne démontre pas son exécution.

Chaque source doit aussi déclarer sa commande expurgée dans `command`. Dans le rapport IDE, reprendre exactement cette commande et la durée `durationMs` de la source. Utiliser `scope=all-project-sources` pour l’inspection complète même si l’export complémentaire ne restitue que les règles réservées à IntelliJ. Le rapport local conserve ce périmètre et encode dans `command` la liste JSON triée des commandes. Pour le réemploi, calculer le SHA-256 des octets UTF-8 de cette chaîne. La conversion locale ne remplace jamais la revue indépendante de la CI.

Avant de réutiliser une preuve, le consommateur reconstruit la demande depuis l’index actuel et l’inventaire d’outils approuvé, indépendamment du rapport à vérifier. Il passe à `reusable` les arguments nommés `files` (chemins et identifiants Git de l’instantané complet) et `sources` (liste des outils attendus avec `kind`, `engine` et `version`). Pour l’identité, utiliser `diagnostics.fingerprint(files)` dans `inputs` et le SHA-256 des octets UTF-8 de `tool_versions(sources)` dans `tools`. Cette chaîne JSON contient les triplets triés. Le rapport doit reprendre exactement cette chaîne et tous les chemins de `diagnostics.coverage(files, "jetbrains")`. Si une attente manque ou si une vérification échoue, `reusable` renvoie `False`. Relancer le contrôle et maintenir la validation en attente (`pending`) avec revue si le contrôle reste indisponible.

- Reprendre `revision` et `fingerprint` de `diagnostics.py --snapshot`, le SHA-256 du XML du profil ramené à LF dans `profile`, puis `complete` (booléen). Décrire dans `required` toutes les règles par chemin Git du périmètre JetBrains #056, et dans `ideRequired` le sous-ensemble réservé à IntelliJ. Ces objets et chaque `covered` suivent la forme `{"A.java":["JvmTaintAnalysis"]}`.
- Dans la liste `sources`, chaque pièce déclare `file` (nom JSON adjacent), `sha256`, `kind`, `engine`, `version`, `complete`, `exitCode`, `durationMs` et `covered`. Attribuer chaque couple fichier/règle une seule fois. Avec `kind=qodana`, reprendre le nom et la version du pilote du [rapport SARIF 2.1.0](https://www.jetbrains.com/help/qodana/qodana-inspection-output.html). Le convertisseur exige un chemin Git exact, le nom qualifié, `equalIndicator/v1` et le niveau IDE correspondant au niveau SARIF. Il conserve les doublons et transforme `WEAK WARNING`, `WARNING`, `ERROR` en `weak`, `warning`, `error`. Avec `kind=ide`, fournir un rapport #056 expurgé avec `tool` et `engine` valant `jetbrains`, la même révision, empreinte et configuration, et la liste triée des chemins dans le champ `covered` du rapport.

```powershell
python -B -m unittest tools.test_qodana_report
python -B -m tools.qodana_report --target $target --side reference --manifest ../before/inventory.json --approved $beforeHash --output ../reference.json
python -B -m tools.qodana_report --target $target --side candidate --manifest ../after/inventory.json --approved $afterHash --output ../candidate.json
python -B tools/diagnostics.py --target $target ../reference.json ../candidate.json
```

Le code 0 du convertisseur confirme la conversion seule. Le code 2 impose une nouvelle collecte ou une revue. Choisir des sorties neuves sur un système de fichiers acceptant les liens physiques, nécessaires pour créer le rapport complet sans écrasement. Comparer uniquement deux conversions réussies. Ajouter `--combined` aux trois commandes concernées pour un candidat combiné. Ne jamais transmettre les originaux, chemins personnels ou extraits de code dans une synthèse partagée.

### Vérifier manuellement l’index avant commit

L’activation est ponctuelle. Aucun hook partagé n’est installé. Depuis la racine à contrôler, utiliser une copie de confiance des outils, un adaptateur Python externe validé et, facultativement, un dossier privé existant hors dépôt. Aucun adaptateur de production n’est homologué à ce stade. Ne pas utiliser celui des tests pour autoriser un commit.

```powershell
python -I -B "$trusted/tools/inspect_index.py" --policy errors-v1 --runner $adapter --cache $privateCache
```

Omettre `--cache` pour une analyse neuve. Pour désactiver le contrôle local, retirer cet appel de son lanceur personnel. La CI et la comparaison de la story à sa cible restent indépendantes. L’outil lit les objets de HEAD et de l’index, y compris un index alternatif, dans des copies temporaires, sans filtres de checkout. Une correction non indexée reste sans effet. Le code 0 accepte selon la politique, 1 bloque une régression et 2 suspend la décision. Avec `errors-v1`, un avertissement faible seul reste admis. Avec `regressions-v1`, sa première apparition bloque.

L’adaptateur reçoit `plan` avant et après le contrôle, même avec cache. Son entrée JSON contient `policy`, `profile` et, pour `reference` et `candidate`, les champs `revision`, `fingerprint` et `covered`. Renvoyer `jdk` égal à 25, les SHA-256 `dependencies` et `environment` et les deux plans contenant `required`, `ideRequired` et `sources` (kind, engine, version, command, covered). Vérifier réellement la disponibilité des outils. Pendant `inspect`, lire les copies homonymes sans les modifier ni exécuter de code projet, isoler les moteurs et écrire les inventaires et pièces dans `reference-reports` et `candidate-reports`. Retourner les empreintes des deux `inventory.json` sous les clés des côtés après revue indépendante. Le cache et l’adaptateur doivent être protégés contre l’écriture par des tiers. Une empreinte seule ne certifie pas leur provenance.

Sur un index synthétique avec défaut Python corrigé uniquement sur disque, Qodana Python réel et complément IDE simulé, le contrôle strict a bloqué en 23 344 ms. La politique du cycle a accepté en 23 243 ms puis réutilisé la preuve en 721 ms. Ces mesures internes excluent le lancement de Python et ne permettent pas de fixer un budget sur le dépôt complet.

#### Préparer les deux instantanés

Depuis la racine à contrôler, définir `$trusted` comme la racine de confiance et `$snapshots` comme un nouveau chemin absolu dans un dossier privé existant hors dépôt. Les copies contiennent l’ensemble des fichiers suivis. Prévoir de l’espace pour les deux versions. Ne pas les publier.

```powershell
python -I -B "$trusted/tools/inspect_index.py" --prepare $snapshots --policy errors-v1
```

La commande retourne 2 avec `pending` et `prepared-for-review` après création des répertoires `reference` (HEAD) et `candidate` (index), vérification des octets et écriture de `request.json`. Cette étape ne valide aucun commit. Ne pas combiner `--prepare` avec `--runner` ou `--cache`. Après interruption, ignorer toute sortie incomplète et choisir un nouveau chemin.

Pour les témoins autorisés, analyser chaque côté avec les mêmes images, profil et contexte isolé selon les procédures ci-dessus. Monter chaque copie en lecture seule et réserver une sortie privée neuve à chaque moteur. Conserver les dépendances hors des sources et vérifier les empreintes des copies et du contexte avant de constituer les deux inventaires. Relancer la préparation après tout changement de HEAD, de l’index ou de politique. Le traitement des sources réelles reste suspendu tant que les compléments requis ne sont pas attestés.

#### Importer une analyse anticipée

Pour consommer des rapports déjà produits, copier le [script autonome](../../tools/inspection_adapter.py) depuis une révision vérifiée vers un répertoire privé hors dépôt et utiliser cette copie comme `--runner`. Il ne lance pas les moteurs. L’outil qui produit les rapports doit analyser les deux instantanés exacts et respecter le protocole d’isolation. La revue indépendante doit valider les originaux et la couverture avant de rendre l’approbation disponible.

Placer à côté du script deux dossiers `reference-reports` et `candidate-reports` contenant chacun `inventory.json` et ses pièces. Le fichier privé `approval.json` remis par le relecteur contient les champs suivants.

| Champ | Valeur contrôlée |
| --- | --- |
| `request` | Requête exacte de la commande, avec politique, profil, révision, empreintes et chemins des deux côtés |
| `jdk` | Entier 25 |
| `dependencies`, `environment` | SHA-256 du contexte de dépendances et d’exécution approuvé |
| `inventories` | Clés `reference` et `candidate`, chacune avec le SHA-256 des octets de son inventaire |
| `markers` | Trois objets `jdk`, `ide`, `qodana` associant chemins absolus canoniques et SHA-256 |

Inclure `release`, `java` et `javac` du JDK résolu depuis `JAVA_HOME`, les lanceurs des deux moteurs et les composants nécessaires pour identifier leurs versions. Utiliser des fichiers locaux distincts, sans liens. L’adaptateur revérifie les pièces et les marqueurs même avec un cache. Ces empreintes établissent la présence des fichiers approuvés sur disque. Le fonctionnement des moteurs et l’origine des rapports relèvent de la collecte et de la revue. En cas de renommage exact, les règles obligatoires et leur affectation aux moteurs doivent rester identiques sur le nouveau chemin. Si un inventaire manque, change ou ne correspond plus à l’index, le code 2 impose une nouvelle collecte ou une revue. Une revue ne doit jamais être déduite automatiquement des pièces qu’elle doit contrôler.

## Synthèse locale des comparaisons

Sous `regressions-v1`, produire les rapports précédents hors de l’arbre analysé. Depuis la racine, fournir toutes les paires obligatoires dans un ordre stable, avec les mêmes emplacements pendant l’attente.

```sh
python -B tools/validation_summary.py --target master --reports ../reference.json ../candidate.json
```

Répéter `--reports` par outil. Le JSON v1 donne `verdict` (mêmes codes 0, 1 et 2 que ci-dessus), `full`, `promotion` toujours faux, `action` et, en attente, éventuellement `waiting`. Dans `counts`, `required` compte les paires déclarées, `calls` les appels de classification, `reused` les classifications évitées, `pending` les paires en attente, `duration_ns` le temps monotone total et `tokens: null` une mesure indisponible. `regressions` indique l’indice de la paire à partir de zéro, l’identifiant #056 et la gravité. Consulter `reports` pour retrouver les détails expurgés des comparaisons effectuées. Garder les originaux privés.

- `continue` poursuit l’audit selon le verdict. `review` exige une revue. Une régression ou une couverture incomplète bloque la livraison.
- Si la publication locale d’un rapport obligatoire échoue, `review` conserve les régressions connues, sans fournir de lien pour le rapport manquant ni de nouveau jeton. Après réparation, signaler explicitement le rétablissement en relançant la même commande sur les mêmes paires, sans `--waiting` pour cette panne. Écarter aussi tout ancien jeton bloqué par cette panne locale. Aucune relance automatique. Si une véritable attente externe précédait la panne, conserver son jeton pour `--waiting` sur le même candidat. La panne ne consomme pas la reprise.
- `wait` suspend les missions et les cycles. Attendre une notification externe, sans interrogation périodique. Sur le même candidat, ajouter `--waiting <jeton>` à la commande si le jeton existe. Si les fichiers sont inchangés et le bilan local intact, le jeton restitue les rapports expurgés, les régressions et le nombre exact de paires en attente, sans Git ni comparaison. Les compteurs de la notification `calls` et `reused` restent à zéro. Le verdict reste `regression` si une régression est connue, sinon `pending`. Un jeton ne peut jamais établir un succès. Omettre le jeton après toute modification du candidat, de la cible ou du plan.
- Si un rapport déjà publié disparaît, devient illisible ou change pendant l’attente, `review` conserve les liens vérifiés, les régressions et le nombre de paires externes attendues. Rétablir les droits de lecture ou restaurer les octets d’origine depuis une copie fiable. Vérifier que l’empreinte SHA-256 de chaque rapport correspond à son nom sans extension. Relancer explicitement la commande avec le même `--waiting <jeton>` pour confirmer le retour à `wait`. À réception de la preuve externe, la déposer à l’emplacement prévu puis notifier sa réception avec cette même commande.
- `resume` permet une seule reprise explicite. `already-processed` interdit de redéléguer. Le dossier privé `build/validation/comparisons` conserve la décision SQLite par révision, empreinte, paires et preuve. Si une interruption survient après enregistrement et avant réception de la réponse, rapprocher manuellement le bilan des missions avant de reprendre.

La vérification porte sur les entrées, la base Git, les renommages, les dépendances du comparateur, la commande, les versions, l’environnement, le profil et le périmètre. Seul un succès complet et intact est réutilisable. À empreinte Git inchangée, corriger le rapport d’un outil préserve les autres comparaisons. Une nouvelle empreinte globale impose de renouveler toutes les preuves #056 liées à l’ancienne. La synthèse ne lance pas les analyseurs. Ajouter `--full` pour recalculer toutes les paires sans consulter le cache. Vérifier la liste contre le plan. Le build de confiance seul vérifie une fois toute la couverture finale sur le candidat isolé et son résultat prime, même en cas d’échec.

### Mesure reproductible

Avant activation, conserver les neuf lignes de `python -B tools/validation_metrics.py` en UTF-8 dans `build/057/baseline-final.jsonl`. Pour vérifier l’archive, passer ce script à `python -B -` depuis la racine. En l’absence d’archive, il rejoue les séries avec un cache neuf par paire et conserve les 54 lignes. Utiliser un autre nom de fichier pour une nouvelle campagne.

```python
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, 'tools')
import validation_metrics as metrics
from validation_evidence import EvidenceStore

root = Path('build/057')
baseline = [json.loads(line) for line in (root / 'baseline-final.jsonl').read_text(encoding='utf-8-sig').splitlines()]
archive = root / 'paired/measures.json'
order = [(0, False), (0, True), (1, True), (1, False), (2, False), (2, True)]
if not archive.exists():
    rows = []
    for series, cached in order:
        def record(row):
            rows.append(dict(row, series=series, cached=cached))
        if cached:
            with tempfile.TemporaryDirectory() as folder:
                metrics.benchmark(record, lambda pair: EvidenceStore(Path(folder) / str(pair), reference='fixture').check)
        else:
            metrics.benchmark(record)
    archive.parent.mkdir(parents=True, exist_ok=True)
    with archive.open('x', encoding='utf-8') as output:
        json.dump(rows, output, indent=2)
rows = json.loads(archive.read_bytes())
assert len(baseline) == 9 and len(rows) == 54
for i, row in enumerate(rows):
    assert (row['series'], row['cached']) == order[i // 9]
    old = baseline[i % 9]
    assert all(row[k] == old[k] for k in old if k not in ('duration_ns', 'calls', 'rerun', 'reused'))
for phase in metrics.PHASES:
    totals = []
    for cached in (False, True):
        group = [r for r in rows if r['phase'] == phase and r['cached'] == cached]
        assert len(group) == 9
        totals.append([sum(r[k] for r in group) for k in ('duration_ns', 'calls', 'rerun', 'reused')])
    print(phase, totals, totals[1][0] - totals[0][0])
```

Sous Windows AMD64 avec Python 3.13.7, les séries 0 et 2 commencent par le contrôle complet, la série 1 par le cache. Chaque passage enchaîne trois paires de scénarios à froid puis à chaud. Les 27 comparaisons concordent avec la référence initiale. Les temps cumulés en millisecondes incluent la gestion du cache. Les appels comptent les compilations Python, à raison d’une par contrôle rejoué. Les tokens sont indisponibles. Ces durées exploratoires montrent un surcoût à froid et ne mesurent pas la CI.

| Phase | Complet | Cache | Écart | Appels complet → cache | Réemplois |
| --- | ---: | ---: | ---: | ---: | ---: |
| Défaut | 716,0898 | 1 224,0756 | +507,9858 | 18 → 18 | 0 |
| Correction | 655,9635 | 423,4707 | −232,4928 | 18 → 9 | 9 |
| Rejeu | 626,4681 | 32,7617 | −593,7064 | 18 → 0 | 18 |

## Suivre les exigences non fonctionnelles

1. Dans la spécification générale ou thématique, décrire chaque exigence retenue sous un titre unique tel que `### NFR-A11Y-001`. Préciser la source, les parcours concernés, les conditions, le résultat observable et la preuve attendue. Garder les propositions hors de ces titres.
2. Dans les critères d’acceptation de la story puis dans le contexte de chaque tâche, écrire une seule ligne telle que `- NFR: NFR-A11Y-001 NFR-PERF-002` avec les seuls identifiants concernés. Utiliser `- NFR: NONE` en l’absence de critère applicable et expliquer pourquoi à la ligne suivante.
3. Après découpage, lancer `python -B tools/workflow.py --story 001` avec le numéro réel. Le contrôle rapproche les identifiants des titres de spécification, de la story et des tâches ouvertes ou terminées. Une ancienne story sans déclaration reste à examiner manuellement.
4. À la clôture, rapprocher chaque exigence de ses assertions, des résultats et du rapport sur la révision testée. Vérifier aussi les omissions dans la story et les exclusions. La présence d’un identifiant ne démontre pas la conformité.

Par exemple, si la spécification exige que le focus revienne sur la commande de sauvegarde après un refus, la story décrit ce comportement et la tâche teste le refus au clavier. Une trace montrant le focus peut couvrir ce critère. Si la spécification exige aussi une annonce audible, prévoir une vérification qui permette de l’entendre.

## Interruption pour risque cyber

Avant une vérification de sécurité, le parent précise dans le mandat le comportement attendu, la cible autorisée, les limites d’intervention et la preuve nécessaire. Privilégier les tests de régression locaux sur données fictives. Si une preuve établit déjà le défaut sur la même version et dans les mêmes conditions, la transmettre au relecteur sans rejouer le scénario. Elle ne valide pas le correctif. Un test simulé ne remplace pas une intégration obligatoire.

Le tour peut s’interrompre sans message final. **Avant de déléguer ou de lancer le contrôle**, noter dans le `suivi.md` du cycle la tâche, le HEAD, l’empreinte du diff, la mission, les ressources réservées et les rapports attendus. Dès réception d’un résultat, consigner son état et le chemin de la preuve avant de poursuivre. Hors cycle, utiliser le dossier local de validation ou le reçu de tâche. En lecture seule, se limiter à la restitution. Exclure secrets, journaux bruts et données personnelles.

Si Codex signale `cyber_policy` ou un refus équivalent, suspendre l’action et ses dépendances. Ne pas la réessayer automatiquement ni la confier à un autre agent. Si le tour s’est déjà arrêté, appliquer cette règle à la reprise. Distinguer une interruption inexpliquée d’un refus confirmé. Vérifier les missions, processus, réservations, modifications et rapports avant toute nouvelle exécution. Ne jamais déduire un succès ou un arrêt de l’absence de réponse.

Consigner le blocage, les preuves acquises, les contrôles manquants et la prochaine action permise. Poursuivre les travaux indépendants autorisés, par exemple une correction fondée sur une preuve vérifiée. Pour un contrôle manuel, suivre les règles ci-dessous. Ne reprendre l’action suspendue qu’après résolution du blocage et selon les [règles de reprise](../../.agents/skills/story-loop-fr/references/reprise.md). Garder la tâche ouverte si un critère manque. En audit, un contrôle obligatoire indisponible impose **NO GO** et une fiche avec la ligne hors tableau `- Blocage externe : oui`.

### Contrôles de sécurité manuels

Dès la planification, réserver les tests d’intrusion à l’opérateur autorisé. Identifier les autres contrôles de sécurité confiés à cet opérateur et les critères qui acceptent une preuve manuelle. Laisser ces contrôles en attente sans les lancer ni les déléguer. Les tests de régression ordinaires restent automatisés.

Pour chaque contrôle manuel, transmettre le critère, la cible autorisée, la révision exacte et le résultat attendu. Au retour, le relecteur vérifie la date, l’environnement, le SHA et l’empreinte des changements locaux éventuels, le résultat observé et la référence du rapport expurgé. Reporter la décision dans le suivi. Une preuve absente, périmée ou en échec bloque le critère obligatoire. Une preuve manuelle ne remplace ni Jenkins ni une autre automatisation imposée.

## Piloter le workflow

- Pour cadrer une évolution utiliser $specification-fr puis $story-fr. Le [plan](../stories/plan-implementation.md) tient compte des priorités fonctionnelles en plus du graphe.
- Pour préparer un lot sans écrire de branche utiliser $story-orchestrator-fr plan stories 025 030. Préciser ensuite la base intégrée pour une exécution réelle. $story-prepare-fr réserve un worktree, vérifie les capacités, puis prépare conception, risques et tâches.
- $story-loop-fr story 002 traite une story déjà découpée. $story-task-fr isole une tâche. $validation-workflow-fr story 002 base master exécute un audit indépendant si master est la base choisie. Sans base explicite vérifier le périmètre, en particulier les commits déjà réalisés.
- Contrôler conception, stratégie non fonctionnelle et seuils avant le code. Lancer les vérifications courtes avant clôture, puis les suites globales, contrôles IDE, parcours et mesures avant verdict. Faire le bilan après chaque cycle. Présenter la valeur, la conception, les vérifications, les corrections restantes et les limites selon [le modèle de bilan](../../.agents/skills/story-bilan-fr/SKILL.md). Attendre le choix humain entre pause, objectif du prochain cycle et livraison sur GO confirmé. Même CONTINUER exige cet accord. Pour ouvrir le cycle 004 de la story 031 après accord, utiliser par exemple `cycle.py debut 031 --accord 003 --objectif "Vérifier les inspections"`. Une reprise du cycle ouvert conserve son plan. Après deux cycles au maximum ou blocage, seule une demande de reprise motivée ouvre une nouvelle série. Sur GO, mettre à jour le guide et le changelog fonctionnels, puis rendre la main.
- La publication exige un accord. Après chaque fusion dans master, y compris les correctifs et la clôture, suivre [le nettoyage de story](../../.agents/skills/story-cleanup-fr/SKILL.md). Vérifier sur GitHub les intégrations concernées et l’absence de commit de fusion dans master avant et après le retrait des espaces et branches dédiés. Signaler les éléments conservés et les motifs. Aucun déploiement produit automatique. La [CI/CD locale](../specification/ci-cd-locale.md) suit un cycle distinct. Le [cluster Jenkins](../architecture/adr-002-jenkins-local.md) possède son propre Compose. Les commandes du cockpit ne doivent jamais gérer cette pile.

Sans intégration native, ouvrir le SKILL.md de chaque étape et transmettre au client le contenu du profil correspondant dans .codex/agents. Déclarer les limitations de contexte. Respecter la [gouvernance](../architecture/gouvernance-agents.md). Les contrôles Python vérifient les déclarations, sans exécuter les modèles ni créer les permissions système.

## Clôture après fusion

Une story conserve son numéro pendant la validation et la revue. Après confirmation de sa livraison dans `master`, suivre [la clôture](../../.agents/skills/story-delivery-fr/SKILL.md) dans un worktree propre sur la dernière révision intégrée. Par exemple, `python -B tools/complete_stories.py 001` déplace `docs/stories/001/` vers [001-done](../stories/001-done/story.md). Les tâches facultatives restent visibles. Le planificateur considère les prérequis livrés comme satisfaits. Ce changement est indépendant de la suppression du worktree.

## Historique linéaire

Dans chaque nouveau clone de confiance, lancer `python -B tools/linear_history.py`. La configuration Git locale impose les avances rapides pour les fusions et les mises à jour. Le hook versionné refuse aussi les commits de fusion inclus dans les nouvelles révisions de master, story/* et integration/*. L’installation copie le hook depuis .githooks dans le répertoire Git commun à tous les worktrees. Elle refuse de remplacer un hook différent. Après une évolution du hook, comparer les versions et intégrer les modifications locales avant de réinstaller. Le tag workflow/linear-v3 identifie cette version.

Actualiser la cible. Rejouer les commits divergents sur cette base dans une branche de préparation, résoudre les écarts et revalider. Depuis master, vérifier que `git merge-base --is-ancestor HEAD <candidat>` réussit et que `git rev-list --merges HEAD..<candidat>` est vide avant `git merge --ff-only <candidat>`. Vérifier ensuite le SHA et le graphe. Pour les PR, y compris de clôture, utiliser uniquement Rebase and merge ou Squash and merge. Activer la protection d’historique linéaire côté hébergeur pour les autres clients. Aucun push forcé.

La référence historique du runner #026 est conservée séparément sous le tag `ci/026-runner-source`. Pour transférer le dépôt, inclure ce tag et vérifier la présence de l’objet Git approuvé avant de préparer le runner.

## Nettoyage après chaque fusion

Après un rebase ou un squash, les anciens SHA peuvent rester divergents. Comparer chaque source enregistrée, branche de préparation et tête de PR à la plage réellement intégrée avec [le vérificateur en lecture seule](../../tools/verify_integration.py). Le [workflow de nettoyage](../../.agents/skills/story-cleanup-fr/SKILL.md) détaille les contrôles de contenu et les suppressions conditionnées au SHA. Inclure les branches locales, distantes, de suivi et les worktrees dédiés. Conserver les espaces modifiés, les branches actives et les preuves uniques. Signaler chaque retrait différé et son motif.

## Suivi des intégrations en attente

À chaque publication, fin de build et intégration, le coordinateur actualise les références distantes puis exécute `iaflow dashboard sync github`. Vérifier que la PR figure dans le dernier instantané. Si elle manque, consulter directement sa tête et sa cible. Conserver une entrée par PR, y compris pour la clôture documentaire. La fin du cycle local ne clôt pas une PR ouverte.

1. Comparer la tête publiée à la cible courante avec `git rev-list --left-right --count <cible>...<tête>`. Si seule la tête avance, vérifier la qualification. Si les deux avancent, préparer le rejeu linéaire en espace isolé sans réécrire la branche publiée. Si la tête est déjà incluse, vérifier la PR et son contenu avant nettoyage. Un historique incomplet appelle une nouvelle collecte.
2. Afficher la dépendance qui empêche la qualification, par exemple un témoin simultané incomplet. Distinguer une attente technique d’une décision humaine. Dès que la dépendance est levée, réexaminer les PR concernées et relancer les contrôles déjà autorisés. Toute modification du service partagé reste soumise au mandat reçu.
3. Sérialiser les fusions par cible. Après chaque intégration, recalculer la situation des autres PR. Invalider les preuves liées à une ancienne paire cible et tête et redemander l’accord après requalification. Ne jamais activer la fusion automatique GitHub. Les événements du dashboard ne valent pas autorisation.

## Revue parallèle après Jenkins

### Reprendre les livraisons en attente

Avant de rendre la main et après chaque réponse, comparer les worktrees et les
commits locaux avec la cible distante, actualiser la vue des PR avec
`iaflow dashboard sync github` et rapprocher les tentatives Jenkins par paire
source et cible. Signaler une source inaccessible ou une vue périmée.
Un succès contre un master local différent ne valide pas la PR.

Quand il reste des livraisons sans activité ni décision, reprendre la première
action autorisée. Si aucun acteur ne peut produire la preuve attendue, publier
le blocage et demander dans le même tour qui peut fournir la ressource ou si
la livraison doit être différée. Identifier le responsable et le signal de
reprise des attentes externes. Garder les dépendances en attente de leur story.
Vérifier la question dans le tableau régénéré. Ne pas relancer un build
identique pour masquer une attente, ni redemander une revue déjà acceptée.

Séparer les modifications validées des migrations et brouillons. Enregistrer
les lots cohérents par story. Avant de proposer la fermeture d'une PR rejouée,
comparer ses changements et vérifier les pointes distantes. Traiter séparément
la fermeture, la suppression des branches, la fusion et le déploiement.

### Revue en projet individuel

Pour #036 et les revues du runner et du collecteur, le demandeur est le seul
validateur humain. Le coordinateur prépare une vue datée et expurgée des
révisions, de la provenance des outils, des droits et des effets possibles
sur les autres branches. Le vérificateur indépendant confronte cette vue aux
preuves et signale les écarts. Présenter le rapport au demandeur avant toute
intégration, sans exiger un second lecteur humain. Une pièce manquante reste
une limite explicite. Cette règle ne remplace ni les mesures de promotion,
ni un reçu technique indépendant, ni la validation de la révision finale.

### Décider de la couverture avant la promotion

Pour une story, le coordinateur lance automatiquement [iaflow_alignment_verifier](../../.codex/agents/iaflow_alignment_verifier.toml) en lecture seule dans une session vierge, distincte de l’auteur et du producteur des preuves. Il consigne la mission sans droit d’écriture. Si le client n’a pas encore découvert le profil, charger ses instructions dans une session vierge en lecture seule et déclarer la substitution. Sans isolation, garder la vérification ouverte.

Fournir au vérificateur les deux SHA complets, la fiche et ses critères, les exigences applicables de la spécification, les arbitrages, les stories suivantes et les preuves expurgées. Il lit d’abord les exigences et recherche aussi les critères retirés ou affaiblis par le diff. Le coordinateur reprend ses conclusions dans le dossier de revue de PR, sans demander à deux agents la même analyse. Conserver les désaccords et présenter au demandeur ce qui est démontré, partiel, manquant ou hors périmètre. Renouveler les parties affectées si les exigences ou les preuves changent.

Le relecteur indépendant confronte les assertions aux critères de la story, à la spécification et aux décisions acceptées. Pour chaque critère, citer le comportement observable, le test positif et le refus attendu, la preuve exécutée et sa révision. Signaler les cas partiels, absents ou reportés avec leur impact. Nommer la story suivante qui les porte et le contrat qui doit déjà fonctionner. Une tâche déjà terminée ne justifie pas à elle seule une nouvelle campagne.

| Portée réelle du diff cumulé | Complément utile |
|---|---|
| Archivage pur | Comparer les arbres, liens, état du plan et prérequis. Réutiliser les preuves métier inchangées. |
| Comportement | Vérifier le parcours affecté et un refus significatif. |
| Données ou droits | Vérifier intégrité, refus sans effet et reprise sur une cible isolée. |
| Exécution CI | Vérifier la concurrence, la séparation, le nettoyage et les interruptions applicables. |

Cumuler les risques si plusieurs lignes s’appliquent. Un changement de configuration exécutable ou de politique ne relève pas de l’archivage pur. Écarter les doublons en citant la preuve réutilisée et ses limites. Une suite ciblée incluse dans une suite complète ne s’additionne pas à celle-ci. Les contrôles manuels facultatifs peuvent être exclus par le plan revu selon le contrat CI. Les preuves obligatoires, notamment #073 CA4 pour les clôtures, restent exigées.

Après la lecture, utiliser la phase `review.coverage` de la skill `iaflow-review`. Afficher la conclusion, les lacunes, le coût d’une reprise et la recommandation. Sur un ancien client, vérifier la présence de la question dans le suivi puis utiliser la demande liée explicite seulement si nécessaire. Une question déjà ouverte conserve son sens initial. Ne jamais convertir une lettre répondant à une autre question. En cas de redirection, réexaminer les critères concernés. Un changement de révision ou de tentative invalide la décision précédente.

La validation de cette analyse par le demandeur ne vaut ni attestation, ni promotion, ni accord de fusion ou de déploiement. Présenter en même temps les preuves techniques encore nécessaires. Suivre la [procédure d’observation](attestation-independante.md#banc-de-collecte-et-lecture-indépendante) avant de relancer une construction.

Pour chaque revue indépendante autorisée, inscrire `iaflow_pr_reviewer` dans le registre avec un périmètre et une durée, sans chemin d’écriture. Lancer une session distincte de l’auteur en lecture seule et lui confier la [revue de PR générique](../../.agents/skills/iaflow-pr-review/SKILL.md). Indiquer les deux révisions exactes et les contrôles disponibles. Si le profil vient d’être installé et que le client ne le propose pas encore, relancer la découverte des profils ou charger ses instructions dans une nouvelle session en lecture seule.

Le coordinateur vérifie les références et conserve le rapport en français dans `tmp/pr-review/<date>-<cible>/review.md`, avec `explain-diff.md` et les fiches `topics/`. Il met à jour `latest/` après vérification. Il fournit le lien vers la copie datée, présente les constats et demande à l’utilisateur de relire, de demander une correction ou de différer. Si la cible change, conserver ce rapport comme historique et renouveler la lecture. Cette étape consultative ne confère aucune habilitation à signer les preuves.

Le coordinateur applique [iaflow-review](../../.agents/skills/iaflow-review/SKILL.md) à chaque résultat terminal de PR, y compris un échec. Il enregistre `delivery.updated` une seule fois par tentative avec PR, cible, CI, référence des preuves, numéro de build et SHA cible. Conserver l’identifiant de cet événement. Le champ `ci` est omis lors d’une simple mise à jour de la phase ou du déploiement.

1. Inviter immédiatement l’utilisateur à consulter le diff et les preuves, avec les liens PR et Jenkins, la révision, la cible et les risques. En parallèle, lancer les analyses autorisées et la revue indépendante selon la gouvernance. L’invitation ne demande aucun accord de fusion. Signaler toute impossibilité de lancer la revue et proposer les actions possibles.
2. Après démarrage réel, publier `phase.changed` avec `phase=review.started` et l’identifiant CI dans `causationId`. En cas de reprise, rapprocher `iaflow dashboard status --json`, les missions et les résultats existants avant de relancer. Pour une session interrompue, publier `session.resumed` avant la phase. Une collecte terminée ne justifie pas `session.stopped`.
3. Vérifier la concordance des résultats et l’installation de confiance. Pour une tentative simple sur un SHA testé identique au candidat, réunir les pièces dans un nouveau brouillon privé hors dépôt avec `python -B -m tools.review_draft PROPOSITION RELEVE SORTIE --candidate SHA --target CIBLE --attempt TENTATIVE`. La comparaison locale ne valide ni la provenance ni la promotion. Conserver un dossier par tentative. Pour une construction combinée, appliquer directement la [revue CI](../../ci/README.md#revue-indépendante).
4. Publier `report.available` lié au même événement CI par `causationId`. Donner le verdict, une référence expurgée et un résumé des contrôles, réserves, retours humains reçus ou attendus, état local et prochaine action recommandée. Une preuve obligatoire manquante impose NO GO. Si une seule cause bloque plusieurs PR, présenter une décision commune et lier les rapports concernés.
5. Présenter le rapport dans la conversation. Vérifier si le dashboard a déjà créé la question liée au rapport. En son absence, enregistrer `decision.requested` avec les choix réellement ouverts. Ne demander une fusion qu'après les contrôles ci-dessous. Seule la réponse explicite à cette question peut devenir `decision.recorded`. Recontrôler tentative, tête et cible avant action. Tout changement impose de refaire les contrôles concernés et de renouveler la demande.

Le tableau de bord analyse les événements enregistrés et signale les revues à lancer. Le coordinateur exécute les missions. Sans coordinateur actif, une revue à lancer reste visible à la reprise. Une observation humaine, un rapport favorable et une notification ne confèrent aucun droit.

### Attestation indépendante et clôture humaine

Quand l’attestation manque après une CI réussie, appliquer le [protocole de qualification et de remise](attestation-independante.md). Le responsable de la coordination publie le rapport et pose la question dans la conversation au même tour. Pour plusieurs PR concernées, présenter une seule demande de coordination sur la PR prioritaire. Chaque vérification reste propre à une tentative.

Utiliser la phase `review.attestation` de `report.available` pour demander la remise. Après contrôle du reçu indépendant et de la promotion en lecture seule, utiliser `review.finalize` pour demander une décision humaine de clôture de la revue. Vérifier la présence de la question dans `iaflow dashboard status --json`. Si le client ne la crée pas, enregistrer explicitement `decision.requested` en la reliant au rapport. Une réponse de clôture ne permet ni fusion ni déploiement.

## Validation Jenkins avant fusion

Dans **iacockpit-branches**, plusieurs branches partagent le même historique. Repérez la référence complète et le SHA après le numéro de build, puis l’identifiant de tentative après **Admitted**. Pour la branche principale, ouvrez **iacockpit-master**. Une fois le build terminé, le lien **Build checks - java** dans le journal de l’étape Java ouvre directement sa section. Les autres étapes exécutées proposent le même raccourci. Les anciens builds ne sont pas recalculés.

Depuis l’historique du job Jenkins, ouvrez le build de la branche et du SHA demandés, puis **Build checks**. Comparez **Attempt**, **requested SHA** et **Tested SHA**. Dans **Checks in execution order**, suivez par exemple **java - FAIL**. Sous le module et la suite, retrouvez le nom du test, le message et la trace expurgée. **Diagnostic JSON** ouvre la pièce archivée. **Back to build** revient au build.

Dans **Metrics**, les durées sont en millisecondes et le nombre d’échecs inclut les erreurs. La couverture porte sur les sondes des classes Java de production chargées et les fonctions des modules web source chargés. **Static warnings (quick)** concerne le contrôle rapide. **Reference** identifie le dernier build complet comparable de la branche et du profil, pour une autre tentative avec les mêmes phases. **change** donne la différence entre la valeur actuelle et cette référence. Distinguez zéro, **unavailable** et **not comparable**.

**Metadata only** n’atteste aucun test. **Incomplete report** totalise uniquement les résultats disponibles. La synthèse reste consultable après nettoyage de l’agent. Si la rétention des archives a expiré, **Artifact expired or unavailable** remplace le détail. Consultez alors les preuves conservées avec `ci.evidence` comme indiqué ci-dessous. Le [guide de lecture des résultats](../functional/063.md) détaille les mesures et les relances. La consultation ne modifie pas la décision de promotion.

Créer une PR distincte par story. Indiquer clairement son numéro cible dans le titre, par exemple `[#031] Sécuriser les mutations de la passerelle`. Vérifier cette correspondance avant la fusion.

Pour chaque livraison par PR, y compris les clôtures, conserver une séparation entre l’autorisation de publier la branche et celle de fusionner la PR.

1. Après le GO et l’autorisation de publication, créer les commits, pousser la branche et comparer le SHA complet de HEAD à celui de la branche distante avec `git ls-remote origin refs/heads/<branche>`. Relever le SHA cible de master. Préparer la PR sans fusion automatique.
2. Depuis le clone de confiance, suivre le [guide CI](../../ci/README.md#observation-locale-et-reprise). Autoriser le nom publié dans `monitor.json`. L’observateur synchronise l’origine et les pointes dans le clone isolé. Le job `iacockpit-branches` traite la référence réelle avec sa cible master. Le job `iacockpit-master` accepte exclusivement `refs/heads/master` sans cible. Les deux utilisent la définition de confiance, même si le candidat contient un Jenkinsfile. `METADATA ONLY` ou `BUILD ONLY` bloque la livraison.
3. Suivre la demande en file, son exécution et son statut terminal. Pour une installation locale, consulter `python -B -m ci --config "<configuration>" status` puis `python -B -m ci.evidence --config "<configuration>" --width 120 <tentative>` dans l’installation de confiance. Attendre SUCCESS et un manifeste vérifié PASS. Vérifier le SHA demandé contre le SHA publié. Si le test porte sur un commit synthétique, examiner son arbre et ses parents cible puis source. Une intégration linéaire exige ensuite un nouveau contrôle de la révision effectivement proposée. Obtenir aussi le verdict [Promotion PASS](../../ci/README.md#qualifier-le-paquet-et-décider-localement) sur le même build. En cas d’échec, d’annulation, d’expiration ou de preuve manquante, bloquer la fusion, expliquer le problème et conserver les preuves.
4. Conserver les noms et SHA des branches sources avant tout rejeu, la branche publiée et la cible avant fusion. Présenter à l’utilisateur la PR, la cible et sa révision, le SHA publié, le job, le numéro du build, la tentative, le résultat, les réserves et le lien ou le rapport conservé. Demander explicitement l’autorisation de fusionner cette révision et l’accord distinct de retirer les branches distantes dédiées nommées après intégration, puis arrêter. Un GO local ou un accord antérieur à la validation Jenkins ne vaut pas accord de fusion.
5. Seulement après accord, revérifier la tête de PR, la cible, la linéarité et les contrôles du candidat combiné. En cas de changement, suspendre, réactualiser, revalider le candidat et redemander l’accord. Utiliser la protection par SHA de la tête de PR lors de la fusion linéaire, puis vérifier le résultat sur master. Aucun déploiement implicite.

6. Après rebase ou squash, vérifier le SHA intégré publié sur master, puis retrouver **une tentative distincte** de `iacockpit-master`. Exiger `sha = requestedSha = testedSha` au SHA intégré, les parents Git réels, la cible vide, les rapports et l’empreinte du paquet propre à ce build. Un arbre identique au candidat combiné ne transfère aucun verdict. Refaire la revue sur ce paquet avant de le proposer pour un déploiement personnel.

### Déclencher et retrouver les deux builds

Dans un terminal de confiance avec le même `CI_HOME` et le courtier avec navigateur déjà démarré, préférer `watch` pour la surveillance continue. Pour un passage ponctuel en son absence, utiliser les commandes suivantes avant fusion, puis après intégration.

```powershell
$config = Join-Path $env:CI_HOME "monitor.json"
python -B -m ci --config $config scan
python -B -m ci --config $config status
```

Vérifier le job, la référence complète, les deux SHA de la paire avant fusion, le numéro du build dans `url` et `id`. Une inversion du routage doit donner `Invalid admission` sans agent. Pour en faire l’essai sur une pile jetable uniquement, utiliser `python -B -m unittest ci.test_cluster.ClusterTests.test_synchronized_roles_and_lost_acknowledgement`. Si le résultat reste `unknown`, réconcilier la file et le registre avant toute relance.

Pour reprendre après échec, affecter à `$attempt` l’identifiant du parent. Vérifier ensuite le nouvel identifiant et la filiation `parent`. Une pointe modifiée impose un nouveau `scan` et invalide l’accord précédent.

```powershell
python -B -m ci --config $config retry $attempt
python -B -m ci --config $config status
```

Pour chaque tentative retenue, affecter son identifiant à `$attempt`. Comparer les paramètres à `status`, les étapes et motifs à la console puis les empreintes aux preuves relues. La phase `combined` comporte les parents cible puis source en divergence. En avance rapide, la phase source est réutilisée. Pour master, seule la phase source du nouveau build fait foi.

```powershell
python -B -m ci.evidence --config $config --width 120 $attempt
if ($LASTEXITCODE -ne 0) { throw "Unverified evidence" }
$folder = Join-Path $env:CI_HOME "builds/$attempt"
if (Test-Path -LiteralPath "$folder/combined") { $folder = Join-Path $folder "combined" }
$manifest = Get-Content -Raw "$folder/manifest.json" | ConvertFrom-Json
$manifest | Select-Object job,build,attempt,requestedSha,targetSha,testedSha,parents,phase
(Get-FileHash -Algorithm SHA256 "$folder/manifest.json").Hash.ToLowerInvariant()
$package = (Get-FileHash -Algorithm SHA256 "$folder/package.tar").Hash.ToLowerInvariant()
if ($package -cne $manifest.components[0].sha256) { throw "Package digest mismatch" }
$package
```

Comparer l’empreinte du manifeste à `027 qualified <tentative> <empreinte>` dans Jenkins et celle du paquet au `SHA256` du résumé puis à la décision de promotion. Conserver les preuves privées, y compris les refus. La détection sous 60 s, la durée de 30 min, les repères de 4 CPU, 8 Gio de RAM, 10 Gio temporaires et la lisibilité à 80 et 120 colonnes sont des recommandations. Respecter les limites techniques, la concurrence et les contrôles obligatoires.

Avant toute migration, suspendre les admissions, vider ou réconcilier la file et préserver ensemble base, configuration, autorisations, volumes et archives. Suivre la [reprise hors ligne](../../ci/README.md#reprise-hors-ligne) pour restaurer cet ensemble. Ne déplacer un verrou `packed-refs.lock` qu’après identification de son propriétaire et confirmation de son inactivité. La migration permanente relève de #071.
### Distinguer consultation et décision

Avant de migrer un registre v4, effectuer le [contrôle hors ligne des archives](../../ci/README.md#contrôler-les-archives-avant-migration). Une tentative 026 sans premier manifeste exige une intervention explicite et réversible.

Depuis la copie de confiance, utiliser la [procédure du courtier](../../ci/README.md#qualifier-le-paquet-et-décider-localement) avec l’image navigateur approuvée. Le contrôle `package` sert les octets du paquet archivé sur un réseau neuf. Une reconstruction locale par le script UI ne qualifie pas cette archive. Vérifier le SHA-256 du paquet et le passage retenu, notamment `combined/` en divergence.

```powershell
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --width 80 $attempt
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --requirements $attempt | Set-Content -Encoding utf8 "$env:CI_HOME/inspection-inputs.json"
```

Le premier appel lit la tentative, même après échec. Dans le `package.json` du passage retenu, ouvrir `browser.results.cases`. Pour chaque audit incomplet, relever la suite, l’identifiant du cas, l’état `state` et les règles `rules`. Reproduire cet état sur le même paquet et consigner la vérification manuelle selon [la procédure de revue](../../ci/README.md#revue-indépendante). Le deuxième prépare un inventaire privé incomplet. Pour javac, Checkstyle, TypeScript et ESLint, ainsi que pour JetBrains si disponible, recueillir les diagnostics du contenu testé et du parent cible selon la [politique de comparaison](#comparer-les-diagnostics-statiques). Faire contrôler les exports et les mesures par une personne ou un service de confiance indépendant du candidat. Obtenir séparément l’empreinte approuvée du dossier de revue JSON. Une validation locale, un hook ou un historique SonarQube ne remplacent aucun rapport.

Sur l’installation jetable, utiliser [les sondes de qualification](../../ci/README.md#sondes-de-qualification) pour la concurrence avec navigateur. L’option [`--review-seconds`](../../ci/README.md#garder-les-preuves-disponibles-pour-la-revue) laisse le temps de relire le même build dans un second terminal privé. Examiner la trace expurgée et le rapport corrigé avant fermeture. La fenêtre ne fournit pas de bureau interactif. Seules les observations exigées par le plan et non démontrées restent bloquantes. La story 027 accepte les preuves automatiques du paquet pour le focus et le contraste. Le zoom natif est recommandé et le lecteur d’écran n’est pas requis.

Les deux délais partent de l’accusé local d’admission. `queueMs` mesure l’attente jusqu’au démarrage du build Jenkins. `queueToAgentMs` inclut l’attente jusqu’à la prise en charge par l’agent. Si le démarrage précède l’accusé, la mesure correspondante est indisponible.

Avant le build, obtenir un accord distinct pour la [collecte et le rejeu hors ligne](../../ci/README.md#relevés-de-concurrence-et-de-saturation). Sur la même installation, vérifier les trois rôles `runner`, `app` et `browser` avec la même paire de tentatives simultanées du candidat et d’une branche témoin autorisée. Archiver obligatoirement la copie hôte `observations/<tentative>.json` avec le [dossier de promotion](deploiement-local.md#préparer-la-décision). Une clôture documentaire à arbre identique reste soumise à ces contrôles. Si les relevés manquent, conserver les originaux et demander un nouvel accord pour reprendre avec un témoin et refaire la revue.

Après revue indépendante et avant fermeture de Jenkins, exécuter [`--promotion-only` et archiver la sortie complète dans `promotion.txt`](../../ci/README.md#revue-indépendante). Cette commande relit Jenkins, le registre, les références et les preuves sans mettre de déploiement TEST en file. Seul le code 0 avec `Promotion PASS` permet de demander la revue de fusion. `FAIL` signale un contrôle en échec ou une limite dépassée. `BLOCKED` exige une nouvelle collecte ou une vérification des entrées. Après correction, conserver les deux tentatives et consulter chaque identifiant aux largeurs 80 et 120. Seule la commande distincte `--promotion` peut mettre le paquet vérifié en file pour TEST. Vérifier la santé, la version et le bandeau de l’instance active. Un échec conserve la dernière TEST saine. Aucune fusion automatique. Le déploiement personnel nécessite un accord distinct sur la cible, le SHA et l’empreinte.

## Déploiement après intégration

Après chaque fusion dans master, le coordinateur transmet le paquet promu et ses preuves à `iaflow_deployer`. Suivre le [guide de déploiement local](deploiement-local.md). Le bilan distingue fusion, clôture, nettoyage et état réellement servi.

## Capacités propres au cockpit

Les conventions et associations de skills sont définies dans [project.yaml](../../.iaflow/project.yaml).
Consulter `iaflow capabilities`, puis `iaflow plan build`, `iaflow plan test` ou
`iaflow plan deploy` selon le mandat. Les skills de construction, de déploiement
et de reprise appartiennent à ce dépôt. Ne pas les remplacer lors d’une mise à jour
du catalogue. Les commandes de planification ne lancent aucun service.
