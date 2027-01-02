# Suivi local de révisions (#025)

## Cluster Jenkins de confiance

Depuis la racine d’un clone de confiance distinct du candidat, utiliser Docker Compose v2 ou ultérieur sur moteur Linux local et Python 3.13. Exemple pour une **nouvelle installation dédiée** sur un moteur sans projet `iacockpit-ci`. Pour la qualification jetable, utiliser directement les [sondes](#sondes-de-qualification). L’instance permanente et sa migration relèvent de #071. Avant tout démarrage, choisir un dossier privé neuf hors des clones, protéger aussi son voisin suffixé `.authorizations` et sélectionner un port libre sur la boucle locale.

```powershell
$env:CI_HOME = Join-Path $env:USERPROFILE ".iacockpit-ci"
$env:CI_PORT = python -B -c "from ci.test_cluster import Cluster; print(Cluster().port)"
$env:CI_MODE = "build"
New-Item -ItemType Directory -Path "$env:CI_HOME.authorizations" -ErrorAction Stop
docker compose -f ci/compose.yaml config -q
docker compose -f ci/compose.yaml up -d --build
python -B ci/jenkins/credentials.py "$env:CI_HOME"
docker compose -f ci/compose.yaml ps
```

Le projet autonome `iacockpit-ci` télécharge les images par empreinte et les [plugins verrouillés](jenkins/plugins.txt), dépendances incluses. Le contrôleur LTS 2.580.3 et ses deux agents utilisent Java 25. Seul le contrôleur publie un port, sur [127.0.0.1:18080](http://127.0.0.1:18080/) par défaut. Régler `CI_PORT` avant démarrage pour choisir un autre port libre. Les deux réseaux internes relient chacun un agent au contrôleur par WebSocket. Le pont supplémentaire `ui`, réservé au contrôleur, permet la publication de ce port et les sorties réseau du contrôleur.

Exporter les identifiants une fois après création du volume, vers un nouveau dossier privé hors des clones (ACL du compte sous Windows ou mode 700 sous Linux). Si l’export échoue après création du dossier, choisir un autre dossier privé neuf avant de réessayer et protéger aussi le premier. Sous Linux, choisir par exemple `export CI_HOME="$HOME/.iacockpit-ci"`. Pour l'interface, utiliser le compte `operator` et le contenu du fichier `admin.password`. Réserver `adapter.token` au compte `adapter` pour la lecture et le déclenchement des jobs. Ne jamais placer ces valeurs dans une commande ou un journal. Les secrets restent aussi dans le volume du contrôleur. Protéger l'accès au moteur Docker et aux sauvegardes. Chaque agent reçoit uniquement sa clé sur un volume dédié en lecture seule. Les espaces de travail et les caches sont distincts.

Le contrôleur conserve la file et l’historique sans exécuteur. Chaque agent possède un exécuteur. Le [script d’initialisation](jenkins/init.groovy) réapplique la même [définition de confiance](jenkins/Jenkinsfile) aux deux jobs actifs et désactive les anciens sans effacer leur historique. Le Jenkinsfile du candidat reste inactif. La réservation sérialise chaque branche avant l’agent. Deux branches peuvent progresser ensemble, avec au plus **deux agents occupés**, master compris. Le délai de 1 800 s commence après réservation et couvre l’attente de l’agent. Pour les essais jetables, `CI_TIMEOUT` réduit ce délai et `CI_HOLD` fixe une pause sur l’agent en secondes. `METADATA ONLY` et `BUILD ONLY` ne qualifient aucun paquet.

### Migration vers le Jenkins permanent (#071)

Travailler depuis la révision intégrée et approuvée, distincte du candidat. Pour la PR de transition, utiliser un Jenkins de confiance déjà qualifié pour le build complet du SHA publié. Garder son reçu et attendre l’accord humain de fusion. Aucune sonde, simulation ou exécution issue de la PR ne vaut autorisation.

**Diagnostic en lecture seule.** Sous PowerShell 7, définir `$project` et `$env:CI_HOME` pour une seule installation. Réserver `$private` hors des clones, accessible au seul opérateur. Les exports contiennent des secrets, le dépôt local et des données personnelles. Ne jamais les publier. Toutes les destinations de copie doivent être neuves. Vérifier le code de chaque commande avant de continuer. Un refus (code 2) impose de conserver toutes les ressources.

```powershell
python -B -m ci.migration
python -B -m ci.migration inspect "$env:CI_HOME" $project $resourceDigest |
    Set-Content -Encoding utf8 "$private/initial.json"
```

La première commande relève les identifiants, images, montages, réseaux, ports et empreintes de provenance Compose sur le moteur local. Les ressources étrangères sont pseudonymisées. Comparer les étiquettes, le chemin du fichier Compose, le répertoire de lancement, les images et les volumes aux traces de création avant de retenir le champ `fingerprint` du groupe dans `$resourceDigest`. Le nom ou le port ne suffit jamais. Conserver `iacockpit-ci` et examiner séparément `closure026`, les qualifications `ci025-*` dont #027, et les volumes orphelins (`residue`). Une pile en marche peut encore servir. Une provenance inconnue impose de différer toute opération.

La seconde commande utilise le compte local `operator` pour des GET sans redirection après contrôle de la topologie. Elle lit le script des jobs racine via `config.xml`, la version, les exécuteurs, la file, les builds et les archives. Le registre v4 à v7 est ouvert en lecture seule sans rapprochement. `metadataOnly` identifie les scripts reconnus limités aux métadonnées. `unknown` impose une analyse manuelle. [Les empreintes historiques](jenkins/legacy.json) correspondent aux Jenkinsfile de `bec5aea`, `30a3297` et `04eb99b` pour main, master et review, avec délai 1800 et pause 0, fins de ligne LF. L’initialisation désactive les anciens jobs attribués, garde leurs liens et bloque une collision sur les noms cibles. Elle laisse les autres jobs en place.

**Sauvegarde et répétition.** Geler les lanceurs, suspendre les admissions avec le [mécanisme d’arrêt](#portée-de-larrêt) de la version installée et attendre la fin de l’observateur. Utiliser son `status` uniquement pendant le rapprochement autorisé. Attendre la fin des builds et arrêter le courtier. Refaire `inspect` vers `$private/paused.json` avec zéro observateur, file vide et aucun dossier en attente. Arrêter uniquement les trois services du projet identifié avec son Compose d’origine, sans supprimer les volumes. Conserver le clone de confiance et les images d’origine.

```powershell
python -B -m ci.migration capture "$env:CI_HOME" "$private/paused.json" "$private/export"
python -B -m ci.migration backup "$private/export" "$private/backup"
python -B -m ci.migration restore "$private/backup" "$private/rehearsal" $backupDigest
```

Avant la capture, `inspect` lit les journaux natifs des jobs racine sur le contrôleur identifié avec `docker exec`, `find` et `sha256sum --zero`. Pour chaque build terminé, le champ `logSha256` couvre tous les octets du fichier `log`. Le rendu `consoleText` peut différer. Le contrôle exige un seul `build.xml` et un seul journal par exécution, avec cette empreinte, du contenu avant la ligne finale et le résultat Jenkins attendu. Il refuse les exécutions supplémentaires, les écarts de résultat ou de description et les configurations de jobs modifiées, y compris pour un job étranger. Une rotation des journaux, un format non pris en charge ou une preuve incomplète impose de garder la pile. Après restauration sur volume, refaire `inspect` et vérifier l’égalité avec l’inventaire suspendu, y compris les empreintes et l’état actif ou désactivé de chaque job. Réserver `compare` au contrôle après bascule, car il exige la désactivation des anciens jobs reconnus. Les empreintes ne garantissent pas l'intégrité d'un journal déjà altéré avant la première mesure.

Comparer les trois SHA-256 et garder séparément `$backupDigest` fourni par `backup`. L’export copie le dossier hôte, son voisin d’autorisations et le contenu du volume contrôleur dans `state.tar`. Les caches et espaces de travail ne sont pas inclus. Préserver séparément toute autre preuve unique. Les commandes refusent les liens de l’export hôte et les journaux SQLite actifs. La restauration vérifie les fichiers et l’historique dans un dossier neuf. Elle ne réinjecte rien dans Docker. Répéter la bascule avec des données synthétiques, des volumes et ports distincts, sans réutiliser les identifiants réels ni contacter l’origine publiée.

Pour chaque tentative, `registry.attempts[].verdict` indique le statut du dernier passage vérifié ou `null` en l'absence de manifeste vérifié. Pour un build 027 terminé en `SUCCESS`, la sauvegarde et la simulation exigent un `PASS` final, celui de `combined/` si la combinaison est requise. Une interruption `BLOCKED` reste archivable pour un échec. Une sonde portant la description exacte `METADATA ONLY` reste archivable sans manifeste. Elle ne valide aucun SHA.

Le champ `config` couvre le XML canonique complet du job, commentaires compris. Les guillemets de la déclaration peuvent varier entre HTTP et le disque. Pour les sondes reconnues de `bec5aea`, le contrôle accepte uniquement l’ajout par Jenkins d’une liste vide `<actions/>` avant `keepDependencies`. Toute autre différence bloque la copie. Refaire l’inventaire avec la même version de l’outil avant l’export et conserver les anciens relevés séparément.

Chaque revue TEST inscrite au registre exige son fichier `reviews/<id>.json`, même après échec ou retrait. Le contrôle relit son empreinte et son contexte, le manifeste et le paquet correspondants et vérifie le lien entre revue en file et déploiement. Une pièce manquante ou substituée bloque aussi la simulation. Une tentative historique sans revue ni déploiement reste consultable. Ces vérifications hors ligne ne rejouent aucune décision TEST.

**Bascule et retour arrière.** Sur accord distinct, conserver le nom de projet, le volume `state`, le port et la liaison du registre. Préparer le voisin `.authorizations` s'il manquait. Appliquer le Compose intégré en mode `build` avec le délai et la pause par défaut. Vérifier les deux scripts, les historiques archivés et les jobs étrangers avant de relancer le courtier puis un seul `watch`. En cas d'écart, suspendre de nouveau, garder les piles et exporter l'état en échec séparément. Restaurer la sauvegarde vérifiée vers un autre dossier, contrôler la copie isolée puis, sur autorisation, rétablir les chemins hôte et le volume d'origine avec les images et paramètres antérieurs. Rapprocher toute tentative postérieure avant reprise. Ne jamais écraser l'unique copie.

**Recette et retrait.** Obtenir une branche verte, une branche témoin avec échec Java volontaire et le master intégré, avec TEST actif pour les deux succès. Fournir leurs SHA publiés indépendamment. Conserver un relevé `inspect` au repos dans `before-restart.json`. Recréer le contrôleur seul avec son volume, attendre les agents et un nouveau passage du même observateur à références inchangées. Relever et vérifier le nouveau `fingerprint` avant toute lecture authentifiée.

```powershell
python -B -m ci.migration verify "$env:CI_HOME" iacockpit-ci $newDigest "$private/before-restart.json" $green $red $master |
    Set-Content -Encoding utf8 "$private/receipt.json"
python -B -m ci.migration simulate $qualificationHome $qualification $qualificationDigest $qualificationBackup $qualificationBackupDigest
python -B -m ci.migration rest "$env:CI_HOME" iacockpit-ci $newDigest |
    Set-Content -Encoding utf8 "$private/final.json"
python -B -m ci.migration compare "$private/initial.json" "$private/final.json"
```

Dans `registry`, une revue TEST `WAITING` de la dernière tentative 027 réussie de sa référence place cette tentative dans `pending`. Attendre le rapprochement autorisé avant la capture. La comparaison signale les évolutions du registre, y compris celles des seuls déploiements et revues TEST. Elle refuse la perte ou la substitution d'une autorisation ou d'un candidat déjà enregistré. La sauvegarde, la restauration et la simulation rapprochent chaque tentative terminée de son exécution gérée par URL, job et résultat. Elles exigent les preuves même si le répertoire a disparu avant l'inventaire. Conserver les qualifications sans preuve d’exécution ni marqueur `METADATA ONLY` exact.

Sur `iacockpit-ci` uniquement, la sauvegarde et la restauration reconnaissent aussi les anciennes sondes du job `master` de `bec5aea`. Chaque exécution `SUCCESS` doit contenir dans `build.xml` le script original du job, terminé en mode sandbox sans script auxiliaire, et la description exacte correspondant à la tentative 026 du registre pour `iacockpit` et `refs/heads/master`, parent compris. Les contrôles des journaux restent obligatoires. Cette reconnaissance ne produit aucun verdict `PASS` et n’autorise aucune promotion TEST. Vérifier et suspendre aussi le lanceur historique `watch_local.py` avant l’arrêt, même si `inspect` indique zéro observateur.

`verify` exige une tentative initiale unique par SHA et job, les étapes de console, tests, rapports, empreintes et identités TEST, sans déploiement du rouge. Garder le relevé expurgé avec les URL locales, numéros et SHA. Mesurer séparément la détection sous 60 s et les ressources. La détection des observateurs suppose des commandes directes `python -B -m ci --config` avec chemin absolu et visibilité des processus. Vérifier aussi services, planificateurs et lanceurs externes.

`simulate` concerne uniquement une qualification sauvegardée, redémarrée à l’identique pour lecture, sans observateur ni activité. Il relit l’inventaire et ne retire rien. Après recette réussie, exiger un accord distinct sur les identifiants exacts, revérifier immédiatement l’inactivité et la sauvegarde puis limiter le retrait manuel aux seules ressources attribuées. Différer au moindre écart. Préserver les TEST actives, les autres projets et les données personnelles. `rest` refuse les qualifications et résidus connus. Comparer les inventaires et expliquer chaque différence. Pour les contrôles automatisés, exécuter `python -B -m unittest ci.test_migration` puis, sur piles réservées uniquement, les suites `ci.test_ci ci.test_sync ci.test_cluster ci.test_qualification`.

### Contrat de soumission v1

[jobs.json](jenkins/jobs.json) associe l’alias `iacockpit` à deux rôles. Les noms distincts comportent de 1 à 64 caractères ASCII parmi lettres, chiffres, tirets et traits de soulignement. Une configuration invalide bloque l’installation.

| Référence publiée | Job | Cible |
|---|---|---|
| Branche autorisée, par exemple `refs/heads/story/070` | `iacockpit-branches` | `refs/heads/master` au SHA observé |
| `refs/heads/master` exclusivement | `iacockpit-master` | Aucune |

L’observateur réserve une tentative et publie atomiquement une autorisation datée dans le répertoire voisin `.authorizations`. Seul ce répertoire est monté en lecture seule sur le contrôleur. L’adaptateur envoie le formulaire suivant à `/job/{job}/buildWithParameters` sur boucle locale. Utiliser `scan` ou `watch`. Un POST direct sans autorisation ou une inversion du job et de la référence échoue à `Admission` avant allocation, même après un HTTP 201. Le contrôleur vérifie de nouveau le droit après réservation.

| Champ | Valeur |
|---|---|
| VERSION | `1` |
| REPOSITORY | `iacockpit` |
| REF | Référence réelle autorisée, par exemple `refs/heads/story/070` |
| SHA | SHA Git complet non nul de 40 ou 64 caractères hexadécimaux minuscules |
| TARGET_REF | Référence cible complète ou chaîne vide |
| TARGET_SHA | SHA cible de même format que SHA ou chaîne vide sans cible |
| ATTEMPT | Identifiant stable de 32 caractères hexadécimaux minuscules |
| PARENT | Vide ou identifiant distinct de même format pour une relance |

HTTP 201 et `Location` indiquent la mise en file. Le Pipeline refuse un champ invalide avant allocation d'agent. L'adaptateur reste responsable de la correspondance avec Git, de l'unicité et de la filiation. Après réponse incertaine, consulter `/queue/api/json` et `/job/{job}/api/json?tree=allBuilds[number,url,result,actions[parameters[name,value]]]` par identifiant de tentative avant toute nouvelle émission. Un résultat absent pendant la transition entre file et build reste indéterminé.

### Arrêt et contrôle

```powershell
docker compose -f ci/compose.yaml stop
docker compose -f ci/compose.yaml start
python -m unittest ci.test_cluster -v
```

Conserver les volumes persistants. Le test démarre un projet jetable indépendant sur un port libre, inspecte les montages et les réseaux, soumet un job, recrée les conteneurs et vérifie les refus. Il supprime uniquement sa propre pile avec ses volumes et son image locale. Le moteur, le processeur et la mémoire du poste restent partagés.

## Observation locale et reprise

Depuis le clone de confiance, préparer une configuration privée d’après [example.json](example.json). Conserver le même `CI_HOME` et le même `CI_PORT` dans chaque terminal. La commande `git init` crée un clone de validation vide dédié. Ne jamais y travailler ni monter les données personnelles. Ajuster `origin` à l’URL GitHub approuvée sans identifiants et `refs` à la liste explicite des branches publiées. Pour un essai synthétique, une origine locale absolue distincte est admise. La synchronisation attend des objets Git SHA-1 et l’existence de toutes les références configurées, master compris.

```powershell
$config = Join-Path $env:CI_HOME "monitor.json"
git init --template= -b excluded "$env:CI_HOME/candidate"
$settings = Get-Content -Raw ci/example.json | ConvertFrom-Json
$settings.port = [int]$env:CI_PORT
$settings | ConvertTo-Json | Set-Content -Encoding utf8 $config
```

Vérifier le fichier avant toute admission. Démarrer le [courtier avec navigateur](#qualifier-le-paquet-et-décider-localement) **avant** l’observateur. Après un push ou une mise à jour de PR, `watch` détecte les pointes sans webhook public. Pour un passage ponctuel, employer `scan` à la place de `watch`.

```powershell
python -B -m ci --config "$env:CI_HOME/monitor.json" scan
python -B -m ci --config "$env:CI_HOME/monitor.json" status
```

Le premier scan peut admettre les deux jobs. Comparer `ref`, `sha`, `target_ref` et `target_sha` à la publication, puis noter `id`, `job` et `url`. Attendre `finished` et relire le résultat. Un nouveau scan sans changement ne crée aucun doublon. En cas d’échec, affecter à `$attempt` l’identifiant du parent et choisir la relance explicite. La dernière commande ci-dessous sert uniquement à suspendre les admissions.

```powershell
python -B -m ci --config "$env:CI_HOME/monitor.json" retry $attempt
python -B -m ci --config "$env:CI_HOME/monitor.json" status
python -B -m ci --config "$env:CI_HOME/monitor.json" stop
```

Vérifier que `parent` de la nouvelle tentative vaut `$attempt` et que les deux SHA sont inchangés. Si une pointe publiée a changé, `retry` est refusé avec l’origine synchronisée. Utiliser `scan` pour la nouvelle paire et renouveler la revue. Un ancien job désactivé reste consultable, sa tentative ne peut pas être relancée sous un autre nom.

### Portée de l'arrêt

Chaque commande lit le compteur d'arrêts à l'ouverture du registre, avant la prise du verrou de `watch`. Quand `stop` renvoie 0, aucune commande ayant lu l'ancien compteur ne peut encore émettre de nouveau POST, même pendant le démarrage. L'arrêt fonctionne aussi quand le clone ou Jenkins est indisponible. Il ne concerne que ce registre. Une commande qui ouvre le registre après l'incrément, même lancée plus tôt dans un autre terminal, peut soumettre à nouveau. Attendre la sortie de l'observateur avant de modifier la configuration, conserver une trace datée et relancer explicitement `watch`.

L'arrêt peut attendre l'écriture d'un POST sur la connexion locale. La connexion et l'attente de la réponse se font hors transaction. Si `stop` échoue, l'arrêt n'est pas confirmé. Réessayer. Les requêtes déjà envoyées peuvent encore entrer en file ou démarrer dans Jenkins après l'arrêt. Les builds en cours continuent.

Si `stop` interrompt `retry` avant la réservation, la commande affiche `Retry cancelled before reservation by stop. No child attempt created.` sur la sortie d’erreur et renvoie le code 1. Aucun enfant n’est créé et aucune demande de relance n’est envoyée. Pour relancer le SHA initial, répéter `retry <id>` avec l’identifiant du parent.

Si l'adaptateur constate l'arrêt après réservation et avant envoi, la tentative passe à l'état final `stopped`. La commande `retry` affiche alors `stopped` et l’identifiant de l’enfant. Un nouveau passage ne la rejoue pas. Utiliser `retry <id>` pour créer un enfant. Une interruption brutale peut laisser la réservation `unknown`, à vérifier avant toute relance.

### Lecture du registre et de Git

- L’hôte lit uniquement les pointes autorisées de l’origine configurée et vérifie leur stabilité, l’existence des commits et la cohérence des objets avant publication atomique dans `packed-refs`. Une erreur de synchronisation suspend les admissions. Garder un dépôt ordinaire sans référence libre concurrente, worktree lié ni reftable. La configuration Git du candidat ne fait pas autorité. Le pas est de 2 s par défaut, réglable de 1 à 30 s. Une pointe transitoire entre deux passages peut échapper au suivi.
- Sans `origin`, les fixtures locales lisent les références directes libres et compactées. Une référence autorisée illisible ou symbolique est signalée. Les commits observés sont vérifiés avant soumission.
- Le registre `admissions.sqlite3` déduplique par dépôt, branche, SHA source, cible figée et job. Le chemin canonique, l’origine, l’alias et le port lient l’installation au registre. Ne jamais modifier ces valeurs sur une base en service. Les premières pointes visibles dans un nouveau registre déclenchent de nouvelles admissions. Conserver séparément le registre historique v3 (`monitor.sqlite3`) selon [l’ADR 002](../docs/architecture/adr-002-jenkins-local.md).
- `status` affiche une ligne JSON par tentative, du plus ancien au plus récent. Les dates Unix `detected` et `admitted` indiquent la réservation et la première confirmation locale. Les états sont `stopped`, `rejected`, `queued`, `running`, `finished` avec résultat Jenkins, et `unknown`. Le lien local `url` mène à la file puis au build. Un résultat `ABORTED` peut signaler une expiration. Vérifier la console du build pour la cause.
- Après une réponse perdue ou un arrêt entre réservation et envoi, `status`, `watch` et `scan` comparent les paramètres complets de la file et des builds. Une absence de preuve reste `unknown`, sans réémission automatique. Si Jenkins est inaccessible, `status` signale l’échec avec le dernier état connu. Rétablir l’accès, vérifier la file, les builds et les identifiants avant toute relance manuelle. Le coût de consultation augmente avec l’historique.

## Mesure CI-1

```powershell
python -m compileall -q ci
python -B -m unittest ci.test_ci ci.test_sync ci.test_cluster -v
python -m ci measure
```

Prévoir Git, Docker Linux et les images du cluster. Les essais créent leurs propres projets Compose et dossiers temporaires. La suite teste la perte de réponse, une échéance de 15 s avec deux places occupées et perte d’un agent, puis un redémarrage du contrôleur avec un budget de 30 s. La pause de test utilise le pas Pipeline `sleep` dans le bloc `node`, sans processus système orphelin. Ces essais ne couvrent pas les futurs builds applicatifs.

Le banc affiche le démarrage (construction incluse), les images, un échantillon de CPU et mémoire, l’échauffement puis trois paires de SHA et le nettoyage. La détection inclut la commande Git de publication et va jusqu’à la confirmation de Jenkins. Les intervalles en millisecondes proviennent des messages horodatés du Pipeline dans le bloc agent. Le banc exige huit succès, un pic de deux pour chaque paire, aucun chevauchement par branche ou agent et moins de 60 s de détection. Le délai normal de 1 800 s reste configuré pendant la mesure.

## Runner hors ligne de la story 026

Depuis une installation de confiance du dépôt, avec Git, Python 3.13, Node pour les tests locaux et Docker Linux amd64 avec BuildKit et pont isolé. Ne jamais lancer ces commandes depuis le dépôt candidat. La suite Python crée des piles Jenkins de test sur des ports locaux dynamiques.

```powershell
python -B -m unittest ci.test_runner ci.test_ci ci.test_python_checks ci.test_broker
docker pull python:3.13.7-trixie@sha256:a7f3b1fe09b0845ef2e7b675ea3539062dc286bdc82d17da0caae58b03b67543
python -B -m ci.runner.prepare
python -B -m ci.runner.probe
```

Le courtier commence `quick` par les suites unittest de `tools` et `.agents/skills/story-loop-fr/scripts`. Précharger l’image Python 3.13.7 ci-dessus, avec Git compatible avec `--no-lazy-fetch`. Aucun paquet pip à installer. Le conteneur temporaire reçoit la même archive Git que le runner, sans réseau, sans cache partagé, avec 2 CPU, 1 Gio de RAM, 128 processus et 512 Mio de tmpfs. Le courtier le supprime avant de créer le réseau de construction. La sonde du runner seul ne couvre pas ce contrôle.

Dans les manifestes de versions 2 et 3, un succès exige dans `quick.json` une preuve `python` avec image, versions Python et Git, codes de sortie, durées mesurées par le courtier et compteurs par suite. Chaque suite doit exécuter tous les tests découverts, au moins un, sans erreur, échec, omission ou résultat inattendu. Les sorties brutes restent exclues. Ces compteurs dépendent des tests soumis et ne prouvent pas à eux seuls leur exhaustivité fonctionnelle. Les archives de version 1 restent lisibles sans attester cette étape Python.

La révision approuvée est conservée par le tag `ci/026-runner-source` en dehors de la chaîne linéaire de master. Inclure ce tag lors du transfert et vérifier son SHA avant la préparation. La préparation seule exige Internet. Le contexte contient une liste fermée de fichiers du runner et l'archive Git de `bf0c614a43cf9d8b1c3c0b2c534544659f72f712`, explicitement approuvée. Aucun fichier non suivi de l'application, cache du poste ou identifiant n'est envoyé. Le Dockerfile fixe les images par digest et vérifie le script racine, le JAR du wrapper (empreinte publiée pour 7.5.1), ses propriétés et la distribution Gradle 9.9.4. Le test unitaire ActionStateTest amorce les dépendances de test. L'empreinte agrégée vérifie noms et contenus de tous les artefacts Gradle acquis. npm utilise les intégrités du package-lock. Le JAR OpenAPI Generator 7.28.0 vient de Maven Central avec SHA-256 imposé. L'image finale contient les outils et caches, sans le projet de préparation.

Les images officielles Docker fournissent Eclipse Temurin 25 (GPLv2 avec exception Classpath), Node 22.20.0 (MIT), npm 10.9.3 (Artistic-2.0) et PostgreSQL 17 (PostgreSQL License). Gradle, Quarkus et OpenAPI Generator sont sous Apache-2.0, Checkstyle sous LGPL-2.1. Les dépendances transitives gardent leurs propres licences. Aucun service payant supplémentaire requis. Prévoir environ 1,8 Go pour le runner, plus PostgreSQL, les couches de préparation et le cache Docker. Par tentative, limiter le runner à 4 CPU, 8 Gio de RAM, 512 processus et 10 Gio de tmpfs (comptés dans la RAM), la base à 1 CPU et 1 Gio. La sonde prend environ deux minutes après acquisition.

### Profil courant avec Git (#082)

Les commandes sans `--profile` gardent le témoin historique de #026, son SHA
`bf0c614` et son étiquette. Son inventaire de `web/package.json` diffère de
celui de la révision `4406f0edffcdc851df7b02df3bf63981b093ad1e` utilisée par
la sonde courante. Sur un moteur Linux amd64 de confiance, réserver la
préparation à un seul opérateur et conserver les images déjà étiquetées.
Le témoin `--witness skipped` crée un module `gateway` fictif. Il est réservé
au profil `historical`, car le profil `current` contient déjà ce module.

Le profil `current` nécessite la base locale approuvée
`iacockpit063-release:206cd972706d47309ebfef99ab455840-base` d'identifiant
`sha256:1ed85e7e05d45e1c2aac7a83456f61880c76ea4a55dd49f2188e3266de5c2a13`.
Sur un autre poste, transférer l'archive Docker conservée sur l'hôte de
confiance et contrôler cet identifiant après import. En cas d'absence ou
d'écart, arrêter la préparation. Ne jamais amorcer Gradle ou npm depuis une
PR en attente de revue. Seul le Dockerfile de confiance entre dans le
contexte courant. Le script contrôle la base avant construction et ses
couches dans le résultat. Il vérifie que l'étiquette du profil `current` est
libre avant la construction, puis à nouveau juste avant de l'attribuer.

```powershell
python -B -m unittest ci.test_runner ci.test_broker
docker pull postgres:17@sha256:1b1eb5b6a5814539681da4115da7c68dba070af277f94e0a771b05d3b2ff4b3a
python -B -m ci.runner.prepare --profile current
docker image inspect --format '{{.Id}} {{.Size}}' iacockpit082-runner:4406f0e-git
python -B -m ci.runner.probe --profile current --git-only
python -B -m ci.runner.probe --profile current
```

Arrêter au premier code non nul. Sans cache, APT utilise les index signés de
Debian bookworm pour Git `1:2.39.5-0+deb12u3` (GPLv2) sans recommandations.
Avant l'installation sans téléchargement, le SHA-256 de la liste ordonnée
des archives et de leurs empreintes doit être
`b78f4a1d9cb536719aa960cd3ab1fac6cbf6e1f01c3d11ea7287df7689c0b7ca`.
Consulter `/opt/git-packages.sha256` et les licences propres aux dépendances
dans `/usr/share/doc/<paquet>/copyright`. La couche Git ajoute environ
136 Mio à la base de 2,55 Go. Pour renouveler une version indisponible,
revoir les index signés, les versions, les licences et chaque archive sur un
poste isolé. Faire relire la version et l'empreinte agrégée avant de
reconstruire et qualifier séparément. Conserver les contrôles du wrapper,
des caches et des règles.

La sonde Git s'exécute sous UID 1000 dans un conteneur temporaire sans réseau
ni montage hôte. Elle crée un dépôt nu, écrit un objet par `hash-object -w
--stdin` et compare les octets relus avec `cat-file blob`. Le code 42 du
conteneur signale un Git inutilisable ou une relecture incorrecte. La sonde
complète répète ce contrôle avant PostgreSQL et Gradle. `step.sh` vérifie les
fichiers du SHA testé avec `/opt/controls.sha256` et `/opt/wrapper.sha256`.
En cas d'écart, relever le chemin en échec et revoir la base de confiance.

Conserver hors candidat l'identifiant `sha256:…` affiché par la préparation
et l'identifiant précédent du courtier. Pour la qualification isolée,
utiliser le nouvel identifiant comme `CI_RUNNER_IMAGE` et vérifier les trois
cas du journal de consignes, la suite Java entière et le navigateur sur le
paquet. Après arrêt du runner, relire la tentative avec `ci.evidence` comme
indiqué plus bas. Comparer `tools.image` dans `builds/<id>/manifest.json`
et, le cas échéant, dans `combined/manifest.json`, avec l'identifiant
attendu. Rapprocher le job, le numéro du build, la tentative, les SHA,
les parents et l'empreinte du paquet. Toute preuve absente ou divergente
interdit la bascule.

Une intervention sur le courtier partagé exige une autorisation distincte
et une fenêtre sans build actif. Pour revenir en arrière, contrôler la
présence de l'ancien identifiant avec `docker image inspect`, le rétablir
dans la configuration du courtier et vérifier une nouvelle tentative.
Conserver les anciens rapports, paquets et verdicts. L'image TEST reste
définie séparément dans `test-runtime.json`.

### Interface du courtier

Installer les scripts et l'image depuis la version approuvée. Conserver hors candidat l'identifiant immuable affiché par la préparation. Le tag local `iacockpit026-runner:bf0c614` sert à la sonde. Utiliser l'identifiant approuvé pour le courtier et refuser sa disparition. Les constantes `NETWORK`, `RUNNER`, `POSTGRES`, `DATABASE`, `STAGES` et la fonction `command` de `ci.runner.probe` définissent les options et commandes. Reprendre le modèle de la sonde avec ses propres étiquettes de tentative et le nettoyage du courtier.

1. Créer un pont interne isolé neuf, sans passerelle hôte. Y créer uniquement PostgreSQL 17 sous l'alias `db` et le runner sans privilèges. Ne publier aucun port et ne monter ni socket, ni dossier, ni volume partagé. Les valeurs de connexion sont synthétiques. Le système est en lecture seule sauf espaces temporaires privés. Les téléchargements Gradle et npm sont interdits.
2. Transférer uniquement les fichiers réguliers validés du SHA admis, octets Git bruts sans conversion CRLF, par entrée standard de `tar -xf - -C /tmp/src` après création du répertoire vide. Ne pas utiliser `source()` pour une admission, cette fonction est réservée au cas témoin. Exécuter `node /opt/contract.mjs snapshot` avant tout code soumis et conserver les 64 caractères hexadécimaux hors du runner.
3. Enchaîner par `docker exec` les arguments de `command(stage, snapshot)` sans shell côté poste. Le courtier impose l'ordre, les rapports bornés et les 30 minutes cumulées. Seul un code zéro avec preuves complètes permet de poursuivre. Un échec, un contrôle absent, un délai ou un verdict inconnu bloque les étapes suivantes.

| Étape | Preuve |
|---|---|
| quick | Suites Python, wrapper, intégrité des règles, installWeb, compilation principale et tests, Checkstyle, verifyModules, TypeScript et ESLint |
| java | Suite racine, rapports XML sous `/tmp/src/build/test-results/test`, dont FlywayMigrationTest réussi |
| web | Vitest en mode non interactif |
| contract | Serveur intermédiaire sur loopback, schéma réel, génération dans un dossier vide, normalisation de confiance et comparaison exhaustive du client avec empreinte initiale |
| build | Build complet du wrapper racine et des modules, avec `buildWeb` et `copyWeb` obligatoires même après le serveur intermédiaire |
| package | Démarrage du paquet extrait, santé HTTP et comparaison du HTML servi à la racine et de ses entrées JavaScript et CSS avec `web/dist` (type MIME et contenu), puis empreinte de `/tmp/package.tar` |

Collecter uniquement les sorties régulières autorisées et recalculer la somme du tar avant archivage. Ne jamais extraire ce tar sur le poste. Les chemins et sorties du candidat restent non fiables. Supprimer uniquement les ressources de la tentative, y compris après interruption. Pour une dépendance absente ou un changement du wrapper ou des règles, revoir la référence approuvée, les empreintes et les licences, reconstruire et tester l'image à part, puis enregistrer le nouvel identifiant avant une nouvelle tentative. Ne pas ouvrir le réseau du runner.

Les cinq sondes négatives ci-dessous doivent sortir en erreur. Vérifier respectivement la résolution hors ligne impossible, la compilation du consommateur de `ActorProvider`, la dérive du client avant le build final, le refus de Checkstyle ignoré sur un module Java synthétique et le refus de `buildWeb` ignoré avant le contrôle du paquet. Un module sans sources de test reste admis.

```powershell
python -B -m ci.runner.probe --witness missing
python -B -m ci.runner.probe --witness consumer
python -B -m ci.runner.probe --witness drift
python -B -m ci.runner.probe --witness skipped
python -B -m ci.runner.probe --witness web-skipped
```

## Cible de validation et protocole 027

Avec `origin`, master est toujours synchronisé et sert de cible aux branches autorisées. Le job master vérifie directement la révision intégrée, y compris après rebase ou squash. Ses paramètres cibles restent vides. En mode local sans origine ni master surveillé, le champ facultatif `"target": "refs/heads/master"` active le second passage pour les fixtures.

### Reprise hors ligne

Avant une migration sur pile jetable, suspendre les admissions avec `stop`, attendre la sortie de l’observateur et laisser le courtier vider la file. Réconcilier avec `status` et vérifier toutes les tentatives incertaines avant de couper les services. Préserver ensemble la configuration de confiance, le dossier privé complet, le clone, la base, les autorisations, les archives, les revues et les volumes Jenkins. Protéger les copies et leurs empreintes. Après [contrôle v4](#contrôler-les-archives-avant-migration) si nécessaire, la première ouverture migre le registre v4, v5 ou v6 vers v7. Avant de redémarrer Compose, vérifier le dossier privé voisin `$env:CI_HOME.authorizations`. S’il est absent d’une ancienne installation, le créer selon les [prérequis](#cluster-jenkins-de-confiance). Préserver tout dossier existant avec sa sauvegarde. En cas de refus, arrêter la reprise et vérifier la configuration sans forcer la migration.

Les archives restent consultables hors ligne avec leur ancienne cible. Pour une nouvelle admission de branche, configurer `refs/heads/master` comme cible. En v7, observer deux fois le même couple source et cible ne crée pas de doublon. Si la cible passe de A à B puis revient à A pour la même source, une nouvelle validation et un nouvel accord sont requis. Une relance explicite reste liée à la tentative choisie par son identifiant parent.

Vérifier la version du registre et la file après réouverture. En cas d’échec, conserver séparément les nouvelles preuves et restaurer hors ligne l’ensemble cohérent avec ses anciennes versions avant de réconcilier la file. Ne jamais démarrer deux observateurs.

Si `candidate/.git/packed-refs.lock` subsiste, arrêter aussi les scans ponctuels, les décisions de promotion et toute écriture Git. Identifier le processus propriétaire, vérifier son arrêt et l’absence de poignée ouverte ou d’écriture en cours. Un horodatage ancien ne suffit pas. Si l’origine du verrou reste incertaine, suspendre la reprise. Après sauvegarde, mettre uniquement le verrou confirmé orphelin en quarantaine privée sans écrasement. Ne jamais publier son contenu à la place de `packed-refs`. Recontrôler les pointes, relancer le courtier puis `scan`, vérifier `status` et les empreintes avant de reprendre `watch`.

### Contrôler les archives avant migration

Après drainage et sauvegarde, arrêter tous les accès au registre v4. Avant toute ouverture avec les nouveaux services, exécuter ce contrôle hors ligne en lecture seule.

```powershell
python -B -m ci.registry --config "$env:CI_HOME/monitor.json"
```

Le code 0 confirme que le contrôle initial ne détecte pas de dossier sans manifeste. Il ne valide ni le contenu de tous les rapports ni leur éligibilité. Un fichier SQLite auxiliaire impose de rétablir un arrêt propre de l’ancienne installation. Ne jamais le supprimer pour forcer le contrôle. La migration vérifie de nouveau les dossiers avant toute modification du schéma.

En cas de `Migration blocked: incomplete 026 archive`, laisser les services arrêtés. Rapprocher l’identifiant du registre, du job, de l’URL et du résultat terminal Jenkins. Faire valider l’intervention. Pour un dossier vide ou son seul brouillon ordinaire `manifest.json.pending` de 64 Kio maximum, consigner le chemin et l’empreinte du brouillon éventuel. Déplacer le dossier entier, sans écrasement, dans une zone privée hors de `builds/` sur le même volume. Conserver la sauvegarde et la correspondance avec l’emplacement initial. En cas de lien, de contenu inattendu ou d’incertitude, arrêter et faire examiner l’installation. Ne jamais fabriquer de manifeste ni modifier une ligne du registre.

Répéter le contrôle. Après succès, démarrer le courtier, l’arrêter puis le redémarrer avant de réactiver les admissions. Vérifier la lecture des archives v1/v2 intactes et une nouvelle admission 027. La tentative incomplète demeure sans preuve et aucune archive 026 ne permet une promotion. Avant migration, le retour arrière consiste à replacer le dossier intact à son emplacement libre, services arrêtés. Après migration, restaurer l’ensemble sauvegardé après drainage.

### Contrôler les passages

Dans le registre, lire les champs `target_ref` et `target_sha`. Une nouvelle cible à source inchangée crée une nouvelle tentative de branche et un build master pour le SHA intégré. L’accord précédent reste historique. Une relance liée garde les deux entrées du parent et exige qu’elles soient toujours publiées en mode synchronisé.

Les six étapes commencent sur la source. Une avance rapide de la cible vers la source réutilise ces résultats (`fast-forward`, réponse `REUSED`). Sinon, après succès, Jenkins demande les six étapes `combined-*` sur un nouveau runner dans le même build, avec le même agent et le délai global de 1 800 s. Quand la cible contient déjà la source, le candidat est la cible. En divergence, Git crée dans un dépôt nu temporaire un commit déterministe de parents cible puis source. Aucun checkout, changement de référence ni écriture dans le clone. Utiliser un Git disposant de `merge-tree --write-tree` et conserver l’historique commun. Les objets inaccessibles ou un conflit (`merge conflict`) bloquent la validation.

Les preuves source restent dans `builds/<id>`, celles du second passage dans `builds/<id>/combined/`. Chaque manifeste v3 précise `phase`, `mode`, `targetRef`, `targetSha`, `testedSha`, `tree`, `parents` et l’empreinte des fichiers transmis `sourceSha256`. Le second reprend l’empreinte du premier dans `previousSha256`. Pour chaque rôle, [comparer les SHA et recalculer les empreintes](../docs/guides/workflow.md#déclencher-et-retrouver-les-deux-builds) avant de conserver le paquet. Après squash ou rebase, contrôler une nouvelle tentative master dont `requestedSha` et `testedSha` valent le SHA intégré. Aucun transfert de verdict, aucune fusion automatique. La consultation vérifie les deux séries, le SHA synthétique, les empreintes des rapports et des paquets. Un second passage requis mais absent donne `BLOCKED`, même si le manifeste source affiche `PASS`. La consultation hors ligne décrit le build historique et ne vérifie pas les pointes Git actuelles.

En modes `metadata` et `build`, Jenkins contrôle les paramètres avant d’allouer un agent. Laisser `TARGET_REF` et `TARGET_SHA` vides ensemble ou fournir une branche `refs/heads/…` distincte de la source et un SHA hexadécimal minuscule non nul de même longueur que celui de la source (40 ou 64 caractères). Les segments vides, cachés ou terminés par `.lock`, les doubles points et le point final entraînent `Invalid admission`. Le courtier vérifie ensuite la correspondance avec le registre pour le mode `build`.

Au redémarrage exclusif du courtier ou après confirmation de l’arrêt, le dernier manifeste publié fait foi. Dans chaque passage, le courtier écarte le brouillon du manifeste et les fichiers ordinaires non référencés de l’étape interrompue, même après renommage du rapport. Il préserve les rapports validés et les fichiers étrangers. Il ne valide jamais un paquet resté en attente. Un lien à la place d’un fichier à récupérer bloque la reprise pour diagnostic.

Avant le premier manifeste, le dossier doit être vide ou contenir uniquement `manifest.json.pending`, fichier ordinaire sans lien de 64 Kio maximum. Pour la source, le courtier exige une tentative 027 identifiée dans le registre avec son job et son numéro de build. L’agent et l’image restent à `null` dans ce seul cas, sans rapport ni SHA testé. Dans `combined/`, le courtier vérifie d’abord le succès de la source et la nécessité du second passage. Il conserve les preuves source intactes. Une identité incertaine ou un contenu inattendu bloque la reprise. Après interruption, consulter le résultat `BLOCKED` et le motif `interrupted, retry required`, puis utiliser `retry <id>` pour obtenir un nouveau verdict sur les mêmes entrées.

La sonde `python -B -m unittest ci.test_build.BuildTests.test_targeted_builds_after_observer_restart` utilise Jenkins jetable et l’image du runner préparée. Elle soumet trois révisions sur deux branches, redémarre l’observateur après les deux premières admissions, contrôle les douze étapes de la divergence et les réponses `REUSED` en avance rapide. Elle affiche les délais d’admission, les intervalles Jenkins et le temps de vérification des archives en millisecondes.

## Qualifier le paquet et décider localement

Depuis une copie de confiance revue, préparer le runner de construction, le contrôleur 027 et une image navigateur avec le verrou web de cette copie. L’exemple suppose un contexte Docker de confiance sans secrets. L’acquisition réseau se termine avant la première admission. Garder les identifiants immuables approuvés hors du dépôt candidat. Sur une installation existante, drainer les agents et remplacer ensemble contrôleur et courtier.

```powershell
docker build -f web/Dockerfile.ui -t iacockpit027-browser:trusted .
docker image inspect --format '{{.Id}}' iacockpit027-browser:trusted
$env:CI_BROWSER_IMAGE = "sha256:<approved-browser-image-id>"
$env:CI_RUNNER_IMAGE = "sha256:<approved-runner-image-id>"
python -B -m ci.broker --config "$env:CI_HOME/monitor.json" --project iacockpit-ci --image "$env:CI_RUNNER_IMAGE" --browser "$env:CI_BROWSER_IMAGE"
```

Sans `--browser`, le mode construction historique reste disponible et ne délivre aucun reçu de qualification. Avec cette option, le courtier exige aussi les quatre tests de `GatewayBoundaryTest` à la racine en `java` et en `build`. Sur le passage final, après vérification de `package.tar`, il retire le runner de construction et sa base, puis crée un pont interne isolé neuf. Il transfère les seuls octets du paquet déjà contrôlé, recalcule leur empreinte et démarre Quarkus avec JDK 25 et PostgreSQL 17 vierge. Le navigateur sans privilèges partage la boucle locale de cette application. Aucun port publié, socket Docker ou dossier du poste dans les conteneurs. Les scripts du navigateur viennent de l’installation de confiance et les suites web de l’image approuvée.

Dans `package.json` du passage retenu, ouvrir `browser`. Vérifier l’image, la commande, la durée, le code et `packageSha256`. Les 45 cas Chromium de Playwright 1.66.1 comprennent 3 cas d’accessibilité, 26 d’interface, 10 de flux de travail et 6 parcours clavier et pointeur à 1280, 1440 et 412 pixels CSS. Ils couvrent annulation, double clic, conflit, conservation du brouillon, liens, annonces, focus et persistance après actualisation. Le profil simule la réponse HTTP 503 à la frontière navigateur pour garder le paquet intact. Le test CDI de panne serveur de `validate-ui.ps1` reste distinct. Les listes vides de comparaison visuelle sont simulées, les créations et relectures utilisent le stockage jetable.

Le courtier compare le SHA-256 du titre de chaque cas et sa suite à l’inventaire de confiance dans `ci/runner/browser.py`. Dans les quatre parcours clavier supplémentaires, la touche Tab permet d’atteindre les commandes. Les touches Entrée et les flèches permettent de les activer et de choisir la cible du lien. Le test vérifie le retour du focus sur **Edit Project** après enregistrement, sans le forcer. En cas d’échec, `saveFocus` précise si le bouton avait reçu puis perdu le focus (`lost`) ou si aucun retour n’a été observé et que le focus se trouve sur le corps de la page (`body`) ou ailleurs (`other`).

À 412 px, les deux tests de liaison exigent quatre tabulations depuis le projet sélectionné pour atteindre **Edit Review** ou, si le suivi est disponible, **Story tracking** replié. Dans ce dernier cas, Tab, Maj+Tab et Tab vérifient le passage dans les deux sens entre ces boutons. Après un échec d’enregistrement, les quatre parcours clavier vérifient le retour depuis **Action Title** avec Maj+Tab, via **Story tracking** replié s’il existe, puis **Cancel Project Edit** et **Save Project**.

La lecture des archives accepte les 47 cas et 14 audits antérieurs au test d’action partagée uniquement pour le profil `9b7b9a4ffa3cd225d72e18b5a24344d54a03681d54961e37012b8e50a3e28b20`. Le profil `b43f66fc7cfc85a30e1b8883f4965aa85e6ef007a48d5d0593c62c4744c81acb` conserve ses 48 cas et 15 audits en lecture seule. Toute nouvelle promotion exige le profil courant et l’inventaire complet de 45 cas et 13 audits.

Les 13 audits axe 4.14.1 doivent être présents et sans violation. Chaque `audits[].state` correspond à son cas. Les listes à 412 et 1440 px exigent chacune `empty`, la création clavier exige `details`, la modification au clavier et le rejeu de l’action partagée exigent `shared-action`, le lien clavier à 412 px exige successivement `link`, `refused`, `linked` et les six parcours supplémentaires exigent chacun `release`. Pour chaque résultat incomplet, rapprocher `rules` de l’état, de la suite et de l’identifiant du cas avant la revue manuelle. Les identifiants des règles proviennent du catalogue axe, sans contenu des éléments examinés. Retrouver les titres avec la commande suivante depuis la racine de confiance.

```powershell
python -B -c "import hashlib; from ci.runner.browser import TITLES; [print(hashlib.sha256(title.encode()).hexdigest(), suite, title) for suite, titles in TITLES.items() for title in titles]"
```

La trace expurgée par test fournit l’identifiant haché, la suite, l’index, la ligne, le résultat, la durée, le nombre d’étapes, la taille et l’empreinte de la trace. Les 256 premières catégories d’étapes sont encodées dans `trace` (`E` assertion, `H` hook, `P` API Playwright, `T` étape explicite, `A` pièce jointe, `F` fixture, `X` autre). Les erreurs ne publient que des catégories d’assertions autorisées. Les ZIP, requêtes, messages, captures et DOM bruts restent dans la mémoire temporaire du navigateur. Les échecs de tests conservent leurs compteurs dans le rapport. Une collecte impossible laisse l’étape bloquée. Après succès, Jenkins inscrit `027 qualified <tentative> <sha256-manifeste>` dans la description terminale. Le manifeste combiné référence celui de la source.

Le serveur et Chromium se partagent les plafonds du runner après construction. Le serveur reçoit 2 CPU, 5 Gio de mémoire et 8 Gio temporaires, Chromium 2 CPU, 3 Gio et 2 Gio temporaires. La base conserve son plafond séparé. Pour décider, conserver les scripts navigateur de confiance utilisés pour `profileSha256`, le bloc Gradle `verifyModules`, `GatewayBoundaryTest.java` et le profil d’inspection de la même installation de confiance. Une modification de ces contrôles nécessite une nouvelle revue.

### Revue indépendante

Dans un autre terminal de confiance, choisir la tentative du registre. Garder l’inventaire et les exports privés. Protéger `reviews/` comme le registre et ne jamais y copier un verdict du candidat.

```powershell
python -B -m ci --config "$env:CI_HOME/monitor.json" status
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --width 120 $attempt
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --requirements $attempt | Set-Content -Encoding utf8 "$env:CI_HOME/inspection-inputs.json"
```

La troisième commande vérifie l’identité Git et Jenkins et génère un canevas sans attestation. Sur des copies fidèles et isolées des octets Git, appliquer [la collecte et la comparaison #056](../docs/guides/workflow.md#comparer-les-diagnostics-statiques). Conserver le contexte, les révisions, les empreintes globales et les listes triées de chemins. Produire dans `reviews/<tentative>.json` un export normalisé UTF-8 de 4 Mio maximum, selon ce canevas.

- Pour `reports.reference` (parent cible) et `reports.candidate` (SHA testé), recueillir les diagnostics de javac 25, Checkstyle 10.26.1, TypeScript 5.9.3, ESLint 10.17.0 et, si disponible, JetBrains **Project Default**. En l’absence d’inspection IDE, omettre la clé `jetbrains` des deux inventaires de rapports. Les quatre autres restent requis. Vérifier les versions réellement installées, JDK 25 et Gradle 9.9.4 inclus. Renseigner la version IDE, la commande identique des deux côtés, `durationMs` positif, l’empreinte `profile` SHA-256 minuscule de la configuration et `findings` au format #056. Pour JetBrains, hacher `.idea/inspectionProfiles/Project_Default.xml` de confiance avec fins de ligne LF. Aucune équivalence implicite, aucun résultat SonarQube de substitution. Contrôler chaque liste `covered` contre les chemins réellement analysés avant de renseigner `complete`. Une liste vide d’alertes doit aussi être justifiée par les exports originaux.
- Dans `manual`, le contrôle de confiance, automatisable, confronte chaque champ au plan de validation et au diff réel. Pour `nativeZoom200`, `screenReader` et `focusAndContrast`, inscrire `PASS` ou `FAIL` après observation. Si aucune exigence ni aucun risque essentiel résiduel ne requiert cette manipulation, documenter la justification et les preuves alternatives dans le plan, puis inscrire exactement `No manual check required by the reviewed validation plan`. Ce choix engage le relecteur qui approuve le condensat. Le programme contrôle la valeur et l’intégrité de la revue, sans déterminer les risques à sa place. Une observation requise manquante reste vide et bloque la promotion. Un échec reste un échec.
- Pour `incompleteAxe`, examiner chaque résultat incomplet et inscrire `PASS` ou `FAIL`. Seule leur absence vérifiée dispense de cette revue, avec le motif exact prérempli. Sans cible configurée, seule la référence est exemptée. Avec `errors-v1`, toute erreur du candidat bloque et les avertissements restent informatifs. Pour intégrer sur une cible donnée, configurer cette cible avant admission.
- Pour `measurements`, mesurer `detectionMs` depuis la modification de la référence hors arrêt, avec un objectif indicatif inférieur à 60 000. Conserver les contrôles de nettoyage et de confidentialité qui justifient `residualResources` et `leakedMarkers`, tous deux nuls. Reporter les quatre autres compteurs issus du rejeu ci-dessous.

#### Relevés de concurrence et de saturation

Prévoir la collecte **avant** le build, sur la même installation, avec une branche témoin autorisée et après accord distinct. Couvrir tout le lot, y compris les autres tentatives simultanées. Utiliser une horloge commune en millisecondes Unix, les identités du registre, les marqueurs de début et fin sur les agents et les relevés indépendants de l’hôte. Vérifier les propriétaires, les étiquettes des conteneurs, les réseaux et les contrôles d’isolement de #027. Arrêter à la première saturation. La sonde jetable `--concurrency` illustre les contrôles. Son résumé et le succès Jenkins ne constituent pas les relevés du candidat.

Après vérification du build, le collecteur de confiance rapproche les originaux du gabarit `--requirements`. Il conserve dans `observations/<tentative>.json` à côté de `reviews/` le bloc `observations` seul, en UTF-8, avec les mêmes protections que la revue. Le relecteur vérifie les identités des témoins, leurs builds et les mesures brutes, puis incorpore ce bloc sans modification dans la revue. Ne jamais fabriquer le fichier hôte à partir d’une déclaration du candidat. Conserver séparément les originaux privés. Aucun secret, contenu de marqueur ou chemin local dans ce bloc.

Le [contrat v1](observations.py) exige les champs suivants, sans doublon ni champ supplémentaire. Les nombres sont des entiers positifs ou nuls. Conserver `version` et `contextSha256` préremplis. Cette empreinte couvre tout le contexte vérifié du passage retenu, notamment le paquet, le manifeste, la fenêtre Jenkins et `installationSha256` calculé sur l’hôte à partir de `builds/owner` et de l’identité du registre. Un changement impose une nouvelle revue.

- `attempts` contient pour chaque exécution `attempt` (32 chiffres hexadécimaux minuscules), `ref` complète, `requestedSha`, `job`, `build`, `agent` (`agent1` ou `agent2`), `startMs`, `endMs` et `containers`. Les intervalles incluent le début et excluent la fin. Deux branches distinctes doivent se chevaucher sur deux agents. Les pics attendus sont `maxPerBranch=1` et `maxTotal=2`.
- Pour chaque conteneur, conserver `id` complet (64 chiffres hexadécimaux minuscules), `role` et `samples`. Chaque tentative couvre `runner`, `app` et `browser`. Fournir au moins deux relevés par conteneur, avec `atMs` strictement croissant dans l’intervalle, `memoryBytes` en octets et `tmpKiB` en Kio. Plafonds mémoire et /tmp en Gio respectivement de 8 et 10, 5 et 8, 3 et 2. Chaque relevé atteignant au moins un plafond compte pour une saturation.
- `isolation` couvre `runner`, `app` et `browser` pour une même paire de tentatives candidat et témoin. Deux témoins successifs ne peuvent pas se partager les rôles. Renseigner les identifiants des conteneurs de même rôle `candidate` et `peer`, avec `atMs` compris entre le premier et le dernier relevé de chacun. Consigner les quatre résultats booléens observés. `candidateReadsOwn` et `peerReadsOwn` doivent confirmer la lecture du marqueur propre. Chaque lecture croisée positive dans `candidateReadsPeer` ou `peerReadsCandidate` augmente `crossAccess`, y compris pour les autres témoins.
- `monitoring.host` et `monitoring.engine` contiennent chacun `startMs`, `endMs`, `complete` et `saturationsMs`. Vérifier une surveillance continue de tout le lot avant d’inscrire `true` et la liste des horodatages des saturations, vide uniquement si aucune n’a été constatée. Ajouter chaque événement aux dépassements des conteneurs pour obtenir `saturationEvents`. Les deux compteurs d’incidents doivent être nuls. Les pics entre relevés restent inconnus.

Le [jeu synthétique](test_observations.py) illustre la forme complète et les refus. Exécuter `python -B -m unittest ci.test_observations` hors ligne. Pour recalculer les quatre compteurs avant approbation, définir `$draft` avec le chemin du brouillon privé contenant le bloc collecté, puis lancer depuis la racine de confiance en PowerShell.

```powershell
@'
import json, sys
from pathlib import Path
from ci import observations, review
from tools.diagnostics import unique_object

try:
    with Path(sys.argv[1]).open("rb") as stream:
        raw = stream.read(review.REVIEW_LIMIT + 1)
    if len(raw) > review.REVIEW_LIMIT:
        raise ValueError
    draft = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)
    print(json.dumps(observations.replay(draft["observations"], draft["context"])))
except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, RecursionError):
    sys.exit("Observation replay blocked")
'@ | python -B - "$draft"
```

Le code 0 indique que les compteurs ont été calculés. Vérifier les pics et les incidents avant de reporter ces valeurs dans `measurements`. Ce calcul ne vérifie ni la provenance physique ni la couverture réelle de la collecte. Le stockage hôte et la revue indépendante restent indispensables.

`Missing observations` indique l’absence de relevés. Un lot partiel, incohérent, substitué ou ancien reste également bloqué, même avec des zéros déclarés ou un arbre identique lors d’une clôture documentaire. Conserver les pièces intactes. En cas de retour arrière, suspendre les promotions. Si les relevés manquent, obtenir un accord distinct pour une nouvelle tentative avec témoin, refaire les contrôles puis faire approuver le nouveau dossier. Ne jamais compléter rétroactivement une ancienne attestation.

#### Approbation et conservation

Un service de confiance indépendant du candidat peut vérifier les preuves et fournir le condensat sans revue humaine systématique. Vérifier l'identité, les observations, la couverture et les rapports originaux avant d’approuver le SHA-256 exact de ce fichier. Saisir dans `$approvedDigest` la valeur approuvée reçue séparément. Le stockage hôte et ce canal de revue font partie de la frontière de confiance. La somme protège des substitutions après revue, elle ne garantit pas la véracité d’une déclaration.

Le [profil documentaire confirmé](../docs/guides/workflow.md#validation-jenkins-avant-fusion) sans promotion conserve la revue, les preuves Jenkins et les contrôles du service. Il ne génère ni paquet promu ni reçu de promotion. Un dossier de promotion déjà ouvert conserve ses exigences.

Pour une revue avec promotion avant fusion, utiliser `--promotion-only` pendant que Jenkins, le registre et les références testées sont encore disponibles. Cette option vérifie les mêmes preuves que `--promotion`, sans enregistrer d’approbation TEST ni mettre de déploiement en file. Définir `$archive` avec le chemin absolu du dossier privé existant de cette tentative, hors du worktree et de l’installation jetable.

```powershell
$report = @(python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --promotion-only --review-sha256 $approvedDigest $attempt)
$status = $LASTEXITCODE
$report
if ($status -ne 0 -or $report[-1] -ne 'Promotion PASS') {
    throw 'Promotion check failed or blocked'
}
[IO.File]::WriteAllLines((Join-Path $archive 'promotion.txt'), [string[]]$report)
$observations = Join-Path $archive 'observations'
New-Item -ItemType Directory -Path $observations -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath "$env:CI_HOME/observations/$attempt.json" -Destination $observations -ErrorAction Stop
```

Conserver aussi les octets exacts de la revue approuvée sous `draft.json`, le résultat `result.json` et le dossier de la tentative avec son manifeste et son paquet. Le lecteur de [l’export local](../tools/deploy_local.py) rapproche ces pièces du rapport et rejoue les observations hors ligne. Il ne peut pas retrouver l’installation originale après sa suppression.

La commande reconstitue chaque passage requis, vérifie les pointes locales et, si configurée, l’origine publiée, le résultat terminal, la durée Jenkins et les durées cumulées (objectif de 1 800 000 ms), les contrôles de modules et de passerelle, les rapports et le paquet du bon dossier. La comparaison `errors-v1` classe les occurrences par outil, y compris les alertes faibles, et accepte un déplacement exact unique. Chaque outil compare les déplacements dans son périmètre de fichiers recalculé à partir de Git. Les empreintes couvrent toujours le dépôt entier. Un déplacement ambigu dans ce périmètre exige une revue. Une erreur nouvelle ou aggravée ou un dépassement de concurrence donne `FAIL` (1). Les délais C1 et C4, le zoom et les avertissements sont indicatifs. Aucune attestation vocale requise. Une preuve obligatoire absente, périmée ou incomparable donne `BLOCKED` (2 pour une tentative identifiée). Les archives historiques restent consultables et sont exclues de la promotion. Uniquement `Promotion PASS` (0) valide l’éligibilité locale à cet instant. Seule la variante `--promotion` peut aussi mettre en file une demande lorsque TEST est configuré. Aucune des deux commandes n’autorise la fusion. Recontrôler les pointes avant toute décision humaine.

### Sondes de qualification

Depuis la racine de confiance avec les deux variables d’image, lancer en série dans des installations jetables. La première commande crée une racine synthétique à partir de l’arbre indiqué, puis deux branches divergentes ajoutant chacune une copie distincte de `CONTRIBUTING.md`. Elle rejoue le même couple cible et source avec des bases et réseaux neufs. Elle exige deux passages sous le même numéro de build, les parents dans l’ordre cible puis source, les audits du paquet de `combined/`, la durée cumulée et les deux inventaires d’inspection. Le temps `admissionMs` mesure la mise en file depuis la détection et ne mesure pas le délai de détection depuis une modification de référence. L’absence de preuve de confiance doit laisser la promotion à `BLOCKED`. La deuxième construit trois divergences indépendantes et exige chaque refus attendu en combinaison. Le test unitaire complète les refus avec une alerte faible, une aggravation et un déplacement seul. Ces sondes ne délivrent aucune attestation manuelle.

```powershell
$env:CI_CANDIDATE_SHA = git rev-parse HEAD
python -B -m ci.qualify_probe "$env:CI_CANDIDATE_SHA" --copies 2
python -B -m ci.qualify_probe "$env:CI_CANDIDATE_SHA" --boundaries
python -B -m ci.qualify_probe "$env:CI_CANDIDATE_SHA" --concurrency
python -B -m unittest ci.test_broker.PromotionTests ci.test_runner.BrowserTests
python -B -m unittest ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks
python -B tools/workflow.py
```

La sonde `--concurrency` soumet trois demandes sur deux branches et redémarre l’observateur après les deux premières admissions. Elle contrôle une combinaison et deux avances rapides, chacune avec navigateur. Elle mesure `detectionMs` depuis le début de la mise à jour Git, les intervalles Jenkins, la collecte et les durées cumulées. Elle vérifie les marqueurs sur deux runners simultanés et dans les sorties. Elle échantillonne le CPU, la mémoire et `/tmp` des runners, des serveurs applicatifs et des navigateurs. Elle s’arrête si une mesure atteint le plafond mémoire ou temporaire. Surveiller aussi le moteur et l’hôte pendant toute l’exécution. Ces échantillons ne couvrent ni les pics entre deux relevés ni les bases et ne suffisent pas à certifier l’absence de saturation.

Pour qualifier les deux rôles après réservation du [plan local](../docs/guides/validation-locale.md), utiliser le SHA complet relu de HEAD, le runner approuvé pour cet arbre, l’image navigateur verrouillée et une plage privée `CI_TEST_POOL` en /16 dans 10.0.0.0/8 libre sur l’hôte et le moteur. Exécuter séquentiellement, hors des ports 8080, 15432 et 18080.

```powershell
python -B -m unittest ci.test_qualification
```

La pile jetable rejoue une branche divergente, un test rouge, un conflit, un squash sur master puis une relance avec panne de santé. Enfin, après redémarrage en mode métadonnées, une relance réussie doit rester bloquée à la promotion et préserver les deux instances saines. Les deux jobs produisent leurs propres paquets. Seule l’attestation de revue du jeu synthétique est simulée. Elle ne vaut aucune approbation de livraison. Les dossiers privés `build/070/qualification-<id>/<tentative>` conservent les archives vérifiables, résumés, labels des étapes, résultats Playwright et traces expurgées. Examiner `incomplete-axe.json` avec le rapport du même paquet et documenter les vérifications restantes. Ne pas diffuser les paquets ni les archives.

Objectifs indicatifs de détection sous 60 s, durée cumulée de 30 min, 4 CPU, 8 Gio de RAM et 10 Gio temporaires par runner, lecture à 80 et 120 colonnes. Les plafonds effectifs des conteneurs et le délai Jenkins restent appliqués. La concurrence, l’isolement, les preuves complètes, l’absence de fuite et le nettoyage sont obligatoires.

À 80 ou 120 colonnes, une perte d’agent au dernier contrôle donne par exemple `package BLOCKED 125 ms runner or admission unavailable`. Le diagnostic public exclut le type de l’exception. La sonde vérifie l’empreinte de chaque rapport à sa lecture, affiche les motifs publics et les compteurs navigateur, puis refuse une substitution avec `Invalid archive size or hash`.

### Garder les preuves disponibles pour la revue

Ajouter `--review-seconds 1800` à `--copies 2` ou `--concurrency` dans un terminal privé. Par défaut, la durée est nulle. Le délai de 1 à 1 800 secondes commence après les mesures et ne prolonge aucun budget de build. La sonde indique le répertoire temporaire `CI_HOME` et la tentative du dernier paquet combiné. Seul le mode `--copies` permet aussi de consulter une copie en échec si ses preuves sont lisibles. Avec `--concurrency`, la fenêtre s’ouvre uniquement en cas de succès. Dans un second terminal privé, renseigner `$env:CI_HOME` et `$attempt` avec ces valeurs, puis suivre la [revue indépendante](#revue-indépendante). Préserver les preuves expurgées nécessaires avant la fermeture. Pour terminer plus tôt, créer le fichier vide `end-review` dans ce seul répertoire temporaire. À l’échéance ou à la fermeture anticipée, la sonde démonte la pile et retire les archives temporaires.

La fenêtre maintient Jenkins et les fichiers disponibles. Elle ne relance ni l’application ni un navigateur et ne publie aucun port applicatif. Une vérification humaine exige un environnement graphique isolé approuvé sur les mêmes octets. Appliquer les vérifications du plan issu de la spécification. Pour la story 027, contrôler au clavier et au pointeur le contraste, les messages et le retour du focus après refus ou réussite. Les mesures automatiques suffisantes sont recevables. Le zoom natif est recommandé et aucune attestation au lecteur d’écran n’est requise. Toute preuve obligatoire absente bloque la décision. La fermeture ne vaut jamais approbation.

## Construction Jenkins de la story 026

### Installation

Préparer le runner et conserver son identifiant `sha256:` complet après revue. Utiliser uniquement le moteur Docker Linux local de confiance. Ne donner les droits moteur ni à Jenkins ni aux agents. Le courtier utilise Git (GPLv2), Docker CLI (Apache-2.0) et la bibliothèque standard de Python 3.13 (PSF), sans paquet Python ni plugin Jenkins supplémentaire. La première installation du cluster et du runner télécharge les images, plugins et dépendances. Les constructions courantes restent hors ligne. Prévoir les ressources de deux runners et deux bases simultanés, plus Jenkins et l’espace des archives.

Pour une nouvelle installation, suivre « Cluster Jenkins de confiance » puis préparer `monitor.json` comme dans « Observation locale et reprise ». Pour mettre à niveau une installation 025, suspendre les admissions, attendre la fin de la file et des builds, sauvegarder le dossier privé et les volumes, reconstruire le cluster depuis les fichiers de confiance actualisés. Conserver le registre, les jetons et les volumes. Le mode par défaut est `CI_MODE=build`. Démarrer le courtier **avant** l’observateur. Remplacer la valeur d’exemple par l’empreinte approuvée lors de la préparation.

```powershell
$env:CI_RUNNER_IMAGE = "sha256:<approved-image-id>"
python -B -m ci.broker --config "$env:CI_HOME/monitor.json" --project iacockpit-ci --image "$env:CI_RUNNER_IMAGE"
```

Dans un autre terminal de confiance, lancer `watch`, `scan` ou `retry` comme ci-dessus. Le courtier prend un verrou distinct de celui de l’observateur. Il dessert une boîte par agent et ne soumet aucun job. Il recoupe les paramètres v1, la tentative en cours, le lien et le numéro du build, la description de l’étape produite par Jenkins et le canal de l’agent. Il refuse les messages âgés de 60 s ou plus, les étapes hors séquence et les tentatives déjà réservées sur disque. Le délai Jenkins inclut attente d’agent, transfert et collecte. Sans courtier, la construction échoue ou expire.

Le dépôt doit conserver ses objets Git dans un magasin ordinaire local sans alternates, lien ou jonction. Le courtier vérifie les objets du commit par empreinte avec un Git temporaire sans configuration candidate. Il ignore les attributs de transformation et les fichiers non suivis. Il limite les objets lus à 64 Mio par copie, 16 Mio par objet, 10 000 entrées et 250 000 fichiers de métadonnées du magasin. Il refuse notamment sous-modules, liens, collisions de casse, chemins ambigus, noms hors alphabet ASCII autorisé et répertoires de sortie. Les objets envoyés sont les octets Git originaux, y compris les archives suivies, jamais extraites sur le poste. Une dépendance absente oblige à revoir l’image, sans accès réseau de secours.

### Résultats et reprise

```powershell
python -B -m ci --config "$env:CI_HOME/monitor.json" status
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --width 80 $attempt
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --width 120 $attempt
```

Le JSON de `status` conserve le résultat Jenkins et le lien. La seconde commande lit le dernier état connu hors ligne, vérifie les empreintes des fichiers présents dans le manifeste et rend le verdict sans couleur. Code 0 uniquement pour les six étapes réussies et le paquet contrôlé à chaque passage requis avec le succès Jenkins correspondant. Code 1 pour un échec, un blocage, un dossier absent ou une preuve altérée. Un succès de métadonnées 025 seul n’autorise aucune livraison.

Chaque dossier privé `builds/<id>` contient `manifest.json` v3, les rapports JSON des étapes effectuées, et en fin de parcours `package.tar`. Le SHA annoncé, le SHA extrait et l’empreinte de l’inventaire sérialisé permettent de comparer deux copies. Les dates internes des paquets peuvent différer. Utiliser uniquement les octets vérifiés de la tentative concernée. Ne jamais extraire le paquet sur le poste. Protéger ces archives au même niveau que le clone et le registre. Aucune purge automatique des archives.

Pour les pipelines `026` et `027`, chaque étape du manifeste v3 précise le critère (`criterion`) et la commande prévue (`command`). Les suites Python précèdent le script `quick`. Tant que la préparation n'a pas relevé l'empreinte initiale du client, la commande de l'étape `contract` affiche `<clientSha256>`. Une étape bloquée peut ne jamais avoir démarré.

Dès que l'empreinte est disponible, le manifeste l'enregistre dans `clientSha256` et dans la commande `sh /opt/step.sh contract` comme dernier argument. Le contexte de chaque rapport reprend cette empreinte, ou la valeur nulle si la préparation a échoué avant sa collecte. La relecture exige l'empreinte dès le succès de `quick` et reconstitue la commande du runner pour la comparer au manifeste et au rapport. Les durées en millisecondes doivent être des entiers identiques dans les deux fichiers.

Chaque rapport publié, même en cas d'échec ou d'interruption, reprend ces deux champs et un objet `context`. Il identifie la tentative, le job, le build Jenkins, l'agent, les versions du manifeste et du pipeline, les SHA demandé et testé, les outils et l'image du runner. Le SHA testé peut rester nul si la préparation a été interrompue. La relecture compare le contexte au manifeste et les commandes aux définitions de confiance. Remplacer un rapport par celui d'un autre build et recalculer son empreinte provoque un refus. Ces vérifications supposent que le registre et les archives restent sous le contrôle de l'hôte. Elles ne constituent pas une signature. Les archives v1 et v2 restent consultables selon leurs garanties historiques. Aucune version n'accorde à elle seule une autorisation de promotion.

Les durées en millisecondes incluent préparation et collecte. Les rapports indiquent notamment tâches Gradle, code de retour, échec du consommateur, contrôles Flyway, Vitest et contrat. Les sorties brutes restent non fiables et ne sont pas publiées. Le courtier limite chaque journal à 4 Mio, les en-têtes JUnit à 1 Mio et le paquet à 128 Mio. Un contrôle obligatoire absent ou en erreur, un avertissement obligatoire, un test ignoré détecté ou une interruption bloque la suite. Les avertissements d’analyse statique sont comptés sans bloquer la qualification. Les erreurs de compilation, typage ou lint restent bloquantes. Les avertissements Vitest, dont ceux de React sur `act`, bloquent même si tous les tests passent. Les notifications JVM et générateur sont comptées séparément. Les sorties du code soumis dans son propre processus ne constituent pas une attestation contre un candidat falsifiant ses tests.

La consultation et la reprise exigent un manifeste et des rapports JSON réguliers sans lien de 64 Kio maximum chacun. Elles vérifient la tentative, la référence, la tentative parente, le SHA, le job et le numéro Jenkins auprès du registre. Pour chaque rapport, elles contrôlent l’empreinte, l’étape, le statut, le motif et la durée. Si une archive incohérente empêche le démarrage du courtier, conserver les fichiers et le registre pour diagnostic et restaurer une sauvegarde cohérente avant reprise.

Suspendre les admissions avec `stop` avant tout arrêt planifié, puis drainer la file et les agents. Arrêter le courtier par Ctrl+C. Après interruption, rétablir le moteur et la pile, puis relancer le même courtier avec le même dossier privé. Il réconcilie les ressources par étiquette de propriétaire sous verrou exclusif, retire les conteneurs et ponts de ses tentatives interrompues et marque les étapes restantes bloquées. Ne pas effacer `builds/owner` ni copier un même propriétaire sur deux installations actives. En cas de panne moteur, la remise en route du courtier est indispensable au nettoyage. Vérifier `status`, les rapports et la console Jenkins avant toute relance explicite avec `retry <id>`. Une étape ambiguë ne repart jamais automatiquement.

Pour revenir aux métadonnées, suspendre et drainer, arrêter le courtier, définir `$env:CI_MODE = "metadata"`, puis recréer les services avec `docker compose -f ci/compose.yaml up -d --build` sans supprimer de volumes. Les nouvelles descriptions portent alors `METADATA ONLY`. Préserver les preuves, interdire toute promotion. Pour réactiver les constructions, procéder de même avec `CI_MODE=build` et relancer le courtier avant les admissions.

### Déployer en TEST local

Sur l’hôte de confiance, utiliser un moteur Docker Linux local et une installation privée distincte du clone. Préparer les images du runner JDK 25 approuvé, de PostgreSQL 17 et de Node 22.20.0 indiquées dans `ci/runner/prepare.py` et `ci/deployment_runtime.py`. Aucun téléchargement au lancement. Avant la décision de promotion, enregistrer l’identifiant immuable du runner dans `$env:CI_HOME/test-runtime.json` en UTF-8 sans BOM. Exemple de forme, en remplaçant la valeur par celle obtenue avec `docker image inspect --format '{{.Id}}' "$env:CI_RUNNER_IMAGE"`.

```json
{"image":"sha256:<64 chiffres hexadécimaux>"}
```

Sans fichier, la promotion reste une simple décision. Si les plages Docker automatiques sont épuisées, réserver un /16 libre dans 10.0.0.0/8, puis ajouter par exemple `"pool":"10.238.0.0/16"` à cet objet. Chaque tentative utilise deux /28. Un chevauchement bloque le démarrage sans toucher au réseau existant. Une nouvelle tentative change les sous-réseaux. Lancer dans deux terminaux distincts depuis la racine de confiance, sans doubler un observateur en cours.

```powershell
python -B -m ci --config "$env:CI_HOME/monitor.json" watch
python -B -m ci --config "$env:CI_HOME/monitor.json" dashboard
```

Pour alimenter automatiquement le watcher, configurer le responsable de la [revue indépendante](#revue-indépendante) sur cet hôte privé. Réserver au service de confiance et à l’opérateur les droits d’écriture dans `CI_HOME`. Ne jamais monter ce dossier dans Jenkins, un agent ou le candidat. Depuis la racine de confiance, une fois `reviews/<tentative>.json` déposé, le responsable transmet séparément son SHA-256 approuvé de 64 caractères hexadécimaux minuscules. Ne jamais le déduire du contenu disponible, du manifeste ou d’un succès Jenkins.

```powershell
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --approve-test --review-sha256 $approvedDigest $attempt
```

Le code 0 confirme le dépôt du condensat dans le registre privé `admissions.sqlite3`. Le code 2 signale un refus. Le dépôt ne valide aucune promotion. Il exige une configuration TEST valide et la revue correspondante. Le même condensat est rejouable. Un condensat différent pour la même tentative est refusé, y compris via `--promotion`. Créer une nouvelle tentative si la revue doit changer. L’installation ne fournit ni service d’attestation ni authentification du responsable. Protéger le canal indépendant et le registre comme les archives.

À chaque cycle, le watcher examine au plus la dernière tentative de chaque branche configurée. Après `SUCCESS` et dépôt, il vérifie les preuves #027, la revue, le manifeste et le paquet. Seul `PASS` met en file le paquet vérifié. Le watcher reprend les vérifications temporairement bloquées au cycle suivant. Un échec de revue `FAIL` clôt la demande. La commande manuelle `--promotion` reste disponible pour diagnostiquer la décision et relancer explicitement un démarrage échoué. En l’absence du responsable indépendant, aucun déploiement automatique ne découle du seul résultat Jenkins.

Ouvrir l’adresse locale affichée par `dashboard`. Le port est dynamique, ou fixé avec `dashboard --port 18028` après vérification de sa disponibilité. Le suivi reste lisible hors ligne. Ouvrir **Reports for attempt**, puis **Open TEST** pour la ligne **ACTIVE**. Comparer les SHA demandés et testés, l’identifiant et l’empreinte au bandeau **TEST**. Les rapports résumés sont relus dans les archives privées.

Chaque nouvelle tentative TEST nécessite Docker Compose et apparaît dans Docker Desktop sous un projet `iacockpit028-<registre>-<tentative>` regroupant `db`, `app` et `proxy`. Le suffixe correspond à l’identifiant de la tentative dans le tableau de bord. Le lanceur transmet la configuration à Compose sur l’entrée standard. Utiliser la promotion TEST pour remplacer une instance, car un redémarrage manuel ne recharge pas le paquet en mémoire. Les instances créées avant ce changement restent hors groupe jusqu’à leur remplacement.

Le réseau interne isolé contient l’application et sa base temporaire en mémoire. Seul le proxy publie un port sur 127.0.0.1. Utiliser uniquement des données synthétiques et un profil de navigateur jetable sans secrets. L’arrêt de Jenkins ou du suivi ne supprime pas l’instance. Les données sont perdues au remplacement ou à l’arrêt de la base. En cas de **FAILED**, lire la cause et les rapports, vérifier les images, les réseaux et les pointes, puis rejouer la décision si les preuves restent valides. Une archive endommagée impose une nouvelle tentative. La dernière version saine reste active. Une bascule réussie retire les ressources précédentes sans effacer les rapports. Aucun accord de livraison ou de fusion ne résulte de TEST.

Pour reproduire le contrôle isolé, vérifier que la plage 10.238.0.0/16 est libre et que les images locales `iacockpit027-runner:workflow-9257246`, `jenkins/jenkins:lts-jdk21`, PostgreSQL et Node sont disponibles. Installer Chromium Playwright pour la version verrouillée dans web. Sous JDK 25, exécuter `.\gradlew.bat quarkusBuild` puis `python -B -m ci.probe_deployment`. La sonde réutilise un paquet réel pour deux branches synthétiques. Le registre, le dépôt et le contrôleur sont jetables. Les reçus de qualification sont simulés et ne qualifient aucun SHA réel. La sonde contrôle l’arrêt de son seul Jenkins et retire ses propres ressources.

### Sondes jetables

```powershell
python -B -m unittest ci.test_ci ci.test_runner ci.test_broker
python -B -m unittest ci.test_cluster
python -B -m unittest ci.test_build
```

Pour les deux dernières commandes, prévoir le runner approuvé pour le témoin historique `bf0c614`, distinct de celui de HEAD si ses dépendances diffèrent. Les tests de cluster couvrent les deux rôles et les refus avant allocation, y compris un routage inversé. Les tests de construction utilisent l’image approuvée par identifiant, configurable par `CI_RUNNER_IMAGE`, un dépôt temporaire indépendant et des piles de test sur ports locaux dynamiques. Ils contrôlent les deux copies concurrentes, la topologie, l’intégrité des rapports et paquets, la perte d’agent et les refus sur six révisions synthétiques. Ne jamais les diriger vers un service permanent.

Par défaut, la sonde `ci.runner.probe` exécute les commandes sur le SHA historique `bf0c614` utilisé pour préparer l’image. Son code de sortie ne donne pas le verdict Jenkins. Ce SHA émet des avertissements React et le test Jenkins historique vérifie son rejet à l’étape web. Pour les deux constructions positives et les six témoins dérivés, `ci.test_build` crée uniquement dans son dépôt temporaire des révisions contenant le fichier corrigé `web/tests/components.test.tsx` et un Jenkinsfile témoin. Le courtier construit toujours les octets Git du SHA admis, sans substitution.
