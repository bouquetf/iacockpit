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

Le contrôleur conserve la file et l'historique avec zéro exécuteur. Chaque agent possède un exécuteur. Le [script d'initialisation](jenkins/init.groovy) installe le [Pipeline](jenkins/Jenkinsfile) par branche depuis l'image du contrôleur, sans checkout du candidat. Une seule exécution simultanée par job. Le délai de 1 800 s commence après validation et couvre l'attente de l'agent. Le temps en file avant démarrage du Pipeline reste distinct. Pour les essais jetables, `CI_TIMEOUT` réduit ce délai et `CI_HOLD` fixe une pause sur l'agent en secondes (0 par défaut). Ces réglages proviennent du projet Compose de confiance. La réussite atteste uniquement la prise en charge des métadonnées.

### Contrat de soumission v1

[jobs.json](jenkins/jobs.json) associe chaque alias puis chaque ref complète à son job. Après modification, vérifier les noms et reconstruire avec `up -d --build` hors activité. Les jobs retirés sont désactivés. Ne jamais réaffecter un nom de job à une autre branche.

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
