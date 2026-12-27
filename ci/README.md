# Suivi local de révisions (#025)

## Cluster Jenkins de confiance

Depuis la racine d'un clone de confiance distinct du candidat, utiliser Docker Compose v2 ou ultérieur sur moteur Linux local et Python 3.13. Arrêter l'ancien observateur et sauvegarder sa base v3 hors du dépôt avant toute bascule ([ADR 002](../docs/architecture/adr-002-jenkins-local.md)). Ne jamais faire tourner deux observateurs.

```powershell
docker compose -f ci/compose.yaml config -q
docker compose -f ci/compose.yaml up -d --build
$env:CI_HOME = Join-Path $env:USERPROFILE ".iacockpit-ci"
python ci/jenkins/credentials.py "$env:CI_HOME"
docker compose -f ci/compose.yaml ps
```

Le projet autonome `iacockpit-ci` télécharge les images par empreinte et les [plugins verrouillés](jenkins/plugins.txt), dépendances incluses. Le contrôleur LTS 2.580.3 et ses deux agents utilisent Java 25. Seul le contrôleur publie un port, sur [127.0.0.1:18080](http://127.0.0.1:18080/) par défaut. Régler `CI_PORT` avant démarrage pour choisir un autre port libre. Les deux réseaux internes relient chacun un agent au contrôleur par WebSocket. Le pont supplémentaire `ui`, réservé au contrôleur, permet la publication de ce port et les sorties réseau du contrôleur.

Exporter les identifiants une fois après création du volume, vers un nouveau dossier privé hors des clones (ACL du compte sous Windows ou mode 700 sous Linux). Si l’export échoue après création du dossier, choisir un autre dossier privé neuf avant de réessayer et protéger aussi le premier. Sous Linux, choisir par exemple `export CI_HOME="$HOME/.iacockpit-ci"`. Pour l'interface, utiliser le compte `operator` et le contenu du fichier `admin.password`. Réserver `adapter.token` au compte `adapter` pour la lecture et le déclenchement des jobs. Ne jamais placer ces valeurs dans une commande ou un journal. Les secrets restent aussi dans le volume du contrôleur. Protéger l'accès au moteur Docker et aux sauvegardes. Chaque agent reçoit uniquement sa clé sur un volume dédié en lecture seule. Les espaces de travail et les caches sont distincts.

Le contrôleur conserve la file et l'historique avec zéro exécuteur. Chaque agent possède un exécuteur. Le [script d'initialisation](jenkins/init.groovy) installe le [Pipeline](jenkins/Jenkinsfile) par branche depuis l'image du contrôleur, sans checkout du candidat. Une seule exécution simultanée par job. Le délai de 1 800 s commence après validation et couvre l'attente de l'agent. Le temps en file avant démarrage du Pipeline reste distinct. Pour les essais jetables, `CI_TIMEOUT` réduit ce délai et `CI_HOLD` fixe une pause sur l'agent en secondes (0 par défaut). Ces réglages proviennent du projet Compose de confiance. En mode explicite `CI_MODE=metadata`, la réussite atteste uniquement la prise en charge des métadonnées. Par défaut, suivre aussi la section « Construction Jenkins de la story 026 » avant toute admission.

### Contrat de soumission v1

[jobs.json](jenkins/jobs.json) associe chaque alias puis chaque ref complète à son job. Chaque nom doit être unique et contenir de 1 à 64 caractères ASCII parmi les lettres, chiffres, tirets et traits de soulignement (`[a-zA-Z0-9_-]{1,64}`). L’observateur et le courtier vérifient les noms avant d’ouvrir le registre. Jenkins valide toute la liste avant de modifier les jobs. En cas de message `Invalid job name`, corriger la configuration de confiance avant toute admission. Aucun nom n’est tronqué.

Pour migrer un nom incompatible, suspendre les admissions avec l’ancienne installation, vider la file en laissant les builds se terminer et réconcilier les tentatives avec `status`. Sauvegarder le dossier privé et les volumes. Choisir un nom inédit pour la même ref dans `jobs.json`, puis reconstruire hors activité avec `docker compose -f ci/compose.yaml up -d --build`. Conserver les volumes, les jetons, le registre v4, le chemin du dépôt, l’alias et le port. Vérifier les journaux du contrôleur et l’historique avant de redémarrer le courtier en mode build puis l’observateur.

Les jobs retirés sont désactivés. Ne jamais réaffecter un nom de job à une autre branche. Les anciennes tentatives conservent leur nom et leur SHA. Un changement de nom ne rejoue pas un SHA déjà admis et empêche `retry` sur les tentatives de l’ancien job. Soumettre une nouvelle révision pour démarrer sous le nouveau nom.

Envoyer un formulaire `application/x-www-form-urlencoded` en POST sur `/job/{job}/buildWithParameters`, avec authentification HTTP Basic de l'adaptateur sur boucle locale.

| Champ | Valeur |
|---|---|
| VERSION | `1` |
| REPOSITORY | `iacockpit` |
| REF | Par exemple `refs/heads/main` pour le job `main` |
| SHA | SHA Git complet non nul de 40 ou 64 caractères hexadécimaux minuscules |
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

Utiliser Python 3.13 avec SQLite depuis le clone de confiance. Copier [example.json](example.json) dans le dossier privé contenant `adapter.token`. Adapter `repository` au chemin du clone candidat, absolu ou relatif au JSON. Choisir un `alias` et un sous-ensemble `refs` de [jobs.json](jenkins/jobs.json), ainsi que le `port` du contrôleur local. Ne pas changer le chemin canonique, le port ou l’alias pour un registre existant. Utiliser un seul registre par installation et un seul observateur.

```powershell
Copy-Item ci/example.json "$env:CI_HOME/monitor.json"
# Edit monitor.json before starting the observer.
python -m ci --config "$env:CI_HOME/monitor.json" watch
```

Dans un autre terminal de confiance, avec le même `CI_HOME`, consulter les tentatives, relancer explicitement un SHA via son identifiant ou demander l’arrêt de l’observation.

```powershell
python -m ci --config "$env:CI_HOME/monitor.json" status
python -m ci --config "$env:CI_HOME/monitor.json" retry <id>
python -m ci --config "$env:CI_HOME/monitor.json" stop
```

Remplacer `<id>` par la valeur de `id` affichée par `status`. Une relance réautorise la branche et crée un enfant avec le même SHA, même si la branche a avancé. Elle ne modifie pas le parent. Pour un seul passage, utiliser `scan` à la place de `watch`.

### Portée de l'arrêt

Chaque commande lit le compteur d'arrêts à l'ouverture du registre, avant la prise du verrou de `watch`. Quand `stop` renvoie 0, aucune commande ayant lu l'ancien compteur ne peut encore émettre de nouveau POST, même pendant le démarrage. L'arrêt fonctionne aussi quand le clone ou Jenkins est indisponible. Il ne concerne que ce registre. Une commande qui ouvre le registre après l'incrément, même lancée plus tôt dans un autre terminal, peut soumettre à nouveau. Attendre la sortie de l'observateur avant de modifier la configuration, conserver une trace datée et relancer explicitement `watch`.

L'arrêt peut attendre l'écriture d'un POST sur la connexion locale. La connexion et l'attente de la réponse se font hors transaction. Si `stop` échoue, l'arrêt n'est pas confirmé. Réessayer. Les requêtes déjà envoyées peuvent encore entrer en file ou démarrer dans Jenkins après l'arrêt. Les builds en cours continuent.

Si `stop` interrompt `retry` avant la réservation, la commande affiche `Retry cancelled before reservation by stop. No child attempt created.` sur la sortie d’erreur et renvoie le code 1. Aucun enfant n’est créé et aucune demande de relance n’est envoyée. Pour relancer le SHA initial, répéter `retry <id>` avec l’identifiant du parent.

Si l'adaptateur constate l'arrêt après réservation et avant envoi, la tentative passe à l'état final `stopped`. La commande `retry` affiche alors `stopped` et l’identifiant de l’enfant. Un nouveau passage ne la rejoue pas. Utiliser `retry <id>` pour créer un enfant. Une interruption brutale peut laisser la réservation `unknown`, à vérifier avant toute relance.

### Lecture du registre et de Git

- L’adaptateur lit les références libres et compactées d’un clone ordinaire avec un vrai dossier `.git`. Il ignore les hooks, la configuration et le Jenkinsfile du candidat. Utiliser des chemins stables contrôlés et des branches locales directes ASCII. Les worktrees liés, reftable, tags et remotes sont hors périmètre. Aucun contrôle d’existence de l’objet Git ni parcours des ancêtres. Une pointe remplacée entre deux passages peut échapper au suivi. Le pas est de 2 s par défaut, réglable de 1 à 30 s.
- Les branches hors liste sont ignorées. Une référence autorisée illisible ou symbolique est signalée sans masquer les autres. Une valeur libre invalide masque sa valeur compactée. `scan` renvoie 1 en cas d’erreur. `watch` poursuit l’observation.
- Le registre local `admissions.sqlite3` réserve l’identifiant avant envoi et déduplique chaque triplet alias, ref et SHA automatique. Protéger ce fichier, son verrou et les sauvegardes. Aucun import de la base v3 `monitor.sqlite3`. Inventorier et conserver séparément son historique avant bascule. Les pointes visibles au premier passage sur le nouveau registre sont de nouvelles admissions. Pour revenir en arrière, suspendre les admissions, arrêter la pile sans supprimer ses volumes et suivre l’ADR 002, notamment pour les anciennes sondes survivantes.
- `status` affiche une ligne JSON par tentative, du plus ancien au plus récent. Les dates Unix `detected` et `admitted` indiquent la réservation et la première confirmation locale. Les états sont `stopped`, `rejected`, `queued`, `running`, `finished` avec résultat Jenkins, et `unknown`. Le lien local `url` mène à la file puis au build. Un résultat `ABORTED` peut signaler une expiration. Vérifier la console du build pour la cause.
- Après une réponse perdue ou un arrêt entre réservation et envoi, `status`, `watch` et `scan` comparent les paramètres complets de la file et des builds. Une absence de preuve reste `unknown`, sans réémission automatique. Si Jenkins est inaccessible, `status` signale l’échec avec le dernier état connu. Rétablir l’accès, vérifier la file, les builds et les identifiants avant toute relance manuelle. Le coût de consultation augmente avec l’historique.

## Mesure CI-1

```powershell
python -m compileall -q ci
python -m unittest discover -s ci -v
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

Dans les manifestes de version 2, un succès exige dans `quick.json` une preuve `python` avec image, versions Python et Git, codes de sortie, durées mesurées par le courtier et compteurs par suite. Chaque suite doit exécuter tous les tests découverts, au moins un, sans erreur, échec, omission ou résultat inattendu. Les sorties brutes restent exclues. Ces compteurs dépendent des tests soumis et ne prouvent pas à eux seuls leur exhaustivité fonctionnelle. Les archives de version 1 restent lisibles sans attester cette étape Python.

La révision approuvée est conservée par le tag `ci/026-runner-source` en dehors de la chaîne linéaire de master. Inclure ce tag lors du transfert et vérifier son SHA avant la préparation. La préparation seule exige Internet. Le contexte contient une liste fermée de fichiers du runner et l'archive Git de `bf0c614a43cf9d8b1c3c0b2c534544659f72f712`, explicitement approuvée. Aucun fichier non suivi de l'application, cache du poste ou identifiant n'est envoyé. Le Dockerfile fixe les images par digest et vérifie le script racine, le JAR du wrapper (empreinte publiée pour 7.5.1), ses propriétés et la distribution Gradle 9.9.4. Le test unitaire ActionStateTest amorce les dépendances de test. L'empreinte agrégée vérifie noms et contenus de tous les artefacts Gradle acquis. npm utilise les intégrités du package-lock. Le JAR OpenAPI Generator 7.28.0 vient de Maven Central avec SHA-256 imposé. L'image finale contient les outils et caches, sans le projet de préparation.

Les images officielles Docker fournissent Eclipse Temurin 25 (GPLv2 avec exception Classpath), Node 22.20.0 (MIT), npm 10.9.3 (Artistic-2.0) et PostgreSQL 17 (PostgreSQL License). Gradle, Quarkus et OpenAPI Generator sont sous Apache-2.0, Checkstyle sous LGPL-2.1. Les dépendances transitives gardent leurs propres licences. Aucun service payant supplémentaire requis. Prévoir environ 1,8 Go pour le runner, plus PostgreSQL, les couches de préparation et le cache Docker. Par tentative, limiter le runner à 4 CPU, 8 Gio de RAM, 512 processus et 10 Gio de tmpfs (comptés dans la RAM), la base à 1 CPU et 1 Gio. La sonde prend environ deux minutes après acquisition.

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

## Construction Jenkins de la story 026

### Installation

Préparer le runner et conserver son identifiant `sha256:` complet après revue. Utiliser uniquement le moteur Docker Linux local de confiance. Ne donner les droits moteur ni à Jenkins ni aux agents. Le courtier utilise Git (GPLv2), Docker CLI (Apache-2.0) et la bibliothèque standard de Python 3.13 (PSF), sans paquet Python ni plugin Jenkins supplémentaire. La première installation du cluster et du runner télécharge les images, plugins et dépendances. Les constructions courantes restent hors ligne. Prévoir les ressources de deux runners et deux bases simultanés, plus Jenkins et l’espace des archives.

Pour une nouvelle installation, suivre « Cluster Jenkins de confiance » puis préparer `monitor.json` comme dans « Observation locale et reprise ». Pour mettre à niveau une installation 025, suspendre les admissions, attendre la fin de la file et des builds, sauvegarder le dossier privé et les volumes, reconstruire le cluster depuis les fichiers de confiance actualisés. Conserver le registre v4, les jetons et les volumes. Le mode par défaut est `CI_MODE=build`. Démarrer le courtier **avant** l’observateur. Remplacer la valeur d’exemple par l’empreinte approuvée lors de la préparation.

```powershell
$env:CI_RUNNER_IMAGE = "sha256:<approved-image-id>"
python -B -m ci.broker --config "$env:CI_HOME/monitor.json" --project iacockpit-ci --image "$env:CI_RUNNER_IMAGE"
```

Dans un autre terminal de confiance, lancer `watch`, `scan` ou `retry` comme ci-dessus. Le courtier prend un verrou distinct de celui de l’observateur. Il dessert une boîte par agent et ne soumet aucun job. Il recoupe les paramètres v1, la tentative en cours, le lien et le numéro du build, la description de l’étape produite par Jenkins et le canal de l’agent. Il refuse les messages âgés de 60 s ou plus, les étapes hors séquence et les tentatives déjà réservées sur disque. Le délai Jenkins inclut attente d’agent, transfert et collecte. Sans courtier, la construction échoue ou expire.

Le dépôt doit conserver ses objets Git dans un magasin ordinaire local sans alternates, lien ou jonction. Le courtier vérifie les objets du commit par empreinte avec un Git temporaire sans configuration candidate. Il ignore les attributs de transformation et les fichiers non suivis. Il limite les objets lus à 64 Mio par copie, 16 Mio par objet, 10 000 entrées et 250 000 fichiers de métadonnées du magasin. Il refuse notamment sous-modules, liens, collisions de casse, chemins ambigus, noms hors alphabet ASCII autorisé et répertoires de sortie. Les objets envoyés sont les octets Git originaux, y compris les archives suivies, jamais extraites sur le poste. Une dépendance absente oblige à revoir l’image, sans accès réseau de secours.

### Résultats et reprise

```powershell
python -B -m ci --config "$env:CI_HOME/monitor.json" status
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --width 80 <id>
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --width 120 <id>
```

Le JSON de `status` conserve le résultat Jenkins et le lien. La seconde commande lit le dernier état connu hors ligne, vérifie les empreintes des fichiers présents dans le manifeste et rend le verdict sans couleur. Code 0 uniquement pour les six étapes réussies, le paquet contrôlé et le succès Jenkins correspondant. Code 1 pour un échec, un blocage, un dossier absent ou une preuve altérée. Un succès de métadonnées 025 seul n’autorise aucune livraison.

Chaque dossier privé `builds/<id>` contient `manifest.json` v1, les rapports JSON des étapes effectuées, et en fin de parcours `package.tar`. Le SHA annoncé, le SHA extrait et l’empreinte de l’inventaire sérialisé permettent de comparer deux copies. Les dates internes des paquets peuvent différer. Utiliser uniquement les octets vérifiés de la tentative concernée. Ne jamais extraire le paquet sur le poste. Protéger ces archives au même niveau que le clone et le registre. Aucun déploiement ni purge automatique.

Les durées en millisecondes incluent préparation et collecte. Les rapports indiquent notamment tâches Gradle, code de retour, échec du consommateur, contrôles Flyway, Vitest et contrat. Les sorties brutes restent non fiables et ne sont pas publiées. Le courtier limite chaque journal à 4 Mio, les en-têtes JUnit à 1 Mio et le paquet à 128 Mio. Un contrôle obligatoire absent ou en erreur, un avertissement obligatoire, un test ignoré détecté ou une interruption bloque la suite. Les avertissements d’analyse statique sont comptés sans bloquer la qualification. Les erreurs de compilation, typage ou lint restent bloquantes. Les avertissements Vitest, dont ceux de React sur `act`, bloquent même si tous les tests passent. Les notifications JVM et générateur sont comptées séparément. Les sorties du code soumis dans son propre processus ne constituent pas une attestation contre un candidat falsifiant ses tests.

La consultation et la reprise exigent un manifeste et des rapports JSON réguliers sans lien de 64 Kio maximum chacun. Elles vérifient la tentative, la référence, la tentative parente, le SHA, le job et le numéro Jenkins auprès du registre. Pour chaque rapport, elles contrôlent l’empreinte, l’étape, le statut, le motif et la durée. Si une archive incohérente empêche le démarrage du courtier, conserver les fichiers et le registre pour diagnostic et restaurer une sauvegarde cohérente avant reprise.

Suspendre les admissions avec `stop` avant tout arrêt planifié, puis drainer la file et les agents. Arrêter le courtier par Ctrl+C. Après interruption, rétablir le moteur et la pile, puis relancer le même courtier avec le même dossier privé. Il réconcilie les ressources par étiquette de propriétaire sous verrou exclusif, retire les conteneurs et ponts de ses tentatives interrompues et marque les étapes restantes bloquées. Ne pas effacer `builds/owner` ni copier un même propriétaire sur deux installations actives. En cas de panne moteur, la remise en route du courtier est indispensable au nettoyage. Vérifier `status`, les rapports et la console Jenkins avant toute relance explicite avec `retry <id>`. Une étape ambiguë ne repart jamais automatiquement.

Pour revenir aux métadonnées, suspendre et drainer, arrêter le courtier, définir `$env:CI_MODE = "metadata"`, puis recréer les services avec `docker compose -f ci/compose.yaml up -d --build` sans supprimer de volumes. Les nouvelles descriptions portent alors `METADATA ONLY`. Préserver les preuves, interdire toute promotion. Pour réactiver les constructions, procéder de même avec `CI_MODE=build` et relancer le courtier avant les admissions.

### Sondes jetables

```powershell
python -B -m unittest ci.test_ci ci.test_runner ci.test_broker
python -B -m unittest ci.test_cluster
python -B -m unittest ci.test_build
```

Les tests 025 choisissent explicitement les métadonnées. Les tests de construction utilisent l’image approuvée par identifiant, configurable par `CI_RUNNER_IMAGE`, un dépôt temporaire indépendant et des piles de test sur ports locaux dynamiques. Ils contrôlent les deux copies concurrentes, la topologie, l’intégrité des rapports et paquets, la perte d’agent et les refus sur six révisions synthétiques. Ne jamais les diriger vers un service permanent.

La sonde `ci.runner.probe` exécute les commandes sur le SHA historique `bf0c614` utilisé pour préparer l’image. Son code de sortie ne donne pas le verdict Jenkins. Ce SHA émet des avertissements React et le test Jenkins historique vérifie son rejet à l’étape web. Pour les deux constructions positives et les six témoins dérivés, `ci.test_build` crée uniquement dans son dépôt temporaire des révisions contenant le fichier corrigé `web/tests/components.test.tsx` et un Jenkinsfile témoin. Le courtier construit toujours les octets Git du SHA admis, sans substitution.
