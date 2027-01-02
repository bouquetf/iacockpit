# Déployer le dernier master sur le poste

Le coordinateur déclenche [iaflow-deploy](../../.agents/skills/iaflow-deploy/SKILL.md) après chaque fusion confirmée dans master. Il peut aussi reprendre une intégration passée. Aucun service de surveillance ne tourne en arrière-plan. Cette procédure vise le projet Compose local `iacockpit` sur http://127.0.0.1:8080. Elle reste distincte de la file TEST #028 et de l’installation stable #065.

## Résoudre les conventions locales

Le [manifeste](../../.iaflow/project.yaml) associe les capacités aux procédures du dépôt. Utiliser une version d’IAFlow incluant `configure`. Pour compiler localement sous Windows depuis la racine du cockpit, exécuter `go -C ../iaflow build -o ../iacockpit/build/iaflow-local.exe .`. Remplacer alors `iaflow` dans les exemples par `.\build\iaflow-local.exe`. Pour le script Python, définir explicitement `$env:IAFLOW_CLI = (Resolve-Path .\build\iaflow-local.exe).Path` dans cette session. Sans cette variable, il recherche `iaflow` dans le PATH. Il refuse un plan absent, désactivé ou incompatible. Utiliser uniquement un binaire de confiance.

```powershell
iaflow doctor
iaflow capabilities
iaflow plan deploy
```

Le plan doit désigner [project-deploy](../../.agents/skills/project-deploy/SKILL.md), master et la cible locale. Si le déclencheur devient manuel, attendre une demande spécifique. En cas d’incident, consulter `iaflow plan rollback` et le [skill de reprise](../../.agents/skills/project-rollback/SKILL.md). Une configuration incorrecte ou désactivée interdit la mise en service.

## Préparer la décision

1. Déclarer la mission dans le registre du cycle avec le rôle `iaflow_deployer`, un identifiant unique, le SHA et la cible dans `scope`, `paths: []` et un budget en minutes. Vérifier le registre avec `python -B tools/workflow.py --missions CHEMIN`. Réserver les opérations Git au parent. Sans délégation disponible, signaler la reprise par le coordinateur.
2. Pour une [revue documentaire confirmée](workflow.md#validation-jenkins-avant-fusion) sans promotion, conserver les deux SHA, le diff, la revue et les preuves Jenkins. Vérifier l’identité des entrées de construction, le reçu précédent, l’image réellement servie, sa disponibilité et les sondes locales. Si tout concorde, documenter le maintien de la version servie et s’arrêter ici. En cas d’écart, conserver le blocage et préparer la reprise avec la dernière version validée ou une qualification complète. Ne pas remplacer un reçu manquant d’une tentative antérieure.

   Pour une promotion, avant la fermeture de Jenkins, [générer `promotion.txt` avec `--promotion-only`](../../ci/README.md#approbation-et-conservation) et conserver hors worktree le dossier privé de la tentative retenue. Il doit contenir `result.json`, `draft.json`, la sortie complète `promotion.txt` de la vérification #027, la copie hôte `observations/<tentative>.json` et le sous-dossier de tentative avec `manifest.json` et `package.tar`. Garder les objets Git testés accessibles. Exiger une provenance de confiance et rapprocher l’empreinte de revue de l’accord humain enregistré. Les contrôles locaux de cohérence ne prouvent pas seuls la provenance.

   Vérifier les [relevés et leur rejeu hors ligne](../../ci/README.md#relevés-de-concurrence-et-de-saturation). Une même paire de tentatives simultanées du candidat et du témoin doit couvrir `runner`, `app` et `browser`. Si les relevés manquent, même pour une clôture documentaire à arbre identique, suspendre la promotion et conserver les originaux. Obtenir un accord distinct pour une nouvelle tentative avec témoin sur la même installation, puis refaire la revue et l’export.
3. Depuis la racine de confiance, vérifier le parent et l’arbre intégrés, la cible GitHub, le contexte Docker local, le JRE Temurin 25 épinglé, le port 8080, la configuration Compose de master et la base saine sur le volume existant. Examiner les migrations Flyway et la compatibilité de l’image précédente. Refuser toute perte, changement de configuration non prévu ou absence de solution de reprise. Le mode plan ne modifie aucun service.

```powershell
python -B tools/deploy_local.py DOSSIER_PRIVE SHA_MASTER
```

Comparer le reçu précédent, l’image réellement active, ses labels, la santé HTTP et les entrées de construction. Si une clôture ne change que la documentation et que la version correspondante fonctionne déjà, conserver son SHA réel et justifier le saut avec le diff et les sondes. En cas de doute, refaire le plan. Si le service est arrêté, proposer la dernière version validée, même après une clôture.

## Mettre en service

Présenter le SHA complet, l’empreinte du paquet, la cible locale, la courte interruption, la sauvegarde et les risques de migration. Attendre l’accord humain distinct pour ces valeurs. À défaut, indiquer « en attente ». Si master change, abandonner cet accord. Utiliser uniquement le paquet approuvé.

```powershell
python -B tools/deploy_local.py DOSSIER_PRIVE SHA_MASTER --apply-local EMPREINTE_PAQUET
```

Le script vérifie le plan JSON de la capacité avant toute opération et le compare à nouveau sous verrou et après sauvegarde. Il sérialise les interventions dans `~/.iacockpit/local` et prépare une image Java 25 à partir du paquet sans recompiler. Il vérifie les sources installées, les montages de la configuration Compose résolue et les migrations du paquet. Avant la capture, le script vérifie que l’application est sur un seul réseau et que la base sélectionnée y est la seule à porter le nom ou l’alias `db`. Dans le conteneur applicatif, `getent ahosts db` doit renvoyer uniquement l’adresse IPv4 de cette base. En cas de doute, vérifiez les alias et les réseaux avec Docker avant de recommencer. Une source inconnue, un changement de catalogue ou une restauration incomplète bloque le remplacement. Une ancienne copie vérifiée ne permet pas de passer outre.

Seul un premier démarrage sans `app` sur base vierge dispense de la capture. Si Compose désigne un volume nommé pour le catalogue, le script vérifie son existence sans le créer ni le modifier. Il accepte un volume absent ou un volume existant avec le pilote `local` sans options. Tout autre stockage sur ce volume ou toute impossibilité de vérifier son état bloque le remplacement. Le reçu indique `empty-first-start` lorsque la dispense est accordée.

Même au premier démarrage, le contrôle couvre uniquement la base PostgreSQL `iacockpit` du service `db` et le catalogue en lecture seule sous `/catalog`. Il vérifie les variables et commandes de lancement ainsi que les JAR de l’application et des modules `org.jaalon` dans `quarkus-app/lib/main`. Le paquet doit déclarer un seul `application.properties` au format `clé=valeur` et les huit migrations attendues de 1.0.0 à 1.7.0 dans `db/migration`. Un autre emplacement Flyway, une source supplémentaire, une configuration inconnue, un doublon ou une somme différente bloque la mise à jour. Faire vérifier la couverture de récupération avant de proposer un paquet qui modifie ces déclarations.

Après vérification de la nouvelle copie, le script revérifie les identités avant de remplacer uniquement `app` avec Compose. Il vérifie l'image, la santé, la page d'accueil et la pointe distante. Conserver le reçu horodaté et compléter le bilan avec une vérification fonctionnelle des fonctionnalités livrées, par exemple ouvrir **Projects** puis **Local chat** sans envoyer de données privées.

## Sauvegarder et vérifier une installation locale

Utiliser Python 3.13 ou supérieur, un contexte Docker local de confiance et l'image `postgres:17` déjà disponible sur le poste. Prévoir de la place pour les générations conservées, trois lectures du catalogue et un volume de restauration. Fermer les éditeurs du catalogue et suspendre toute maintenance de la base. Depuis la racine du dépôt de confiance, lancer la commande suivante pour une copie indépendante du déploiement.

```powershell
python -B tools/recovery.py backup
```

Le verrou `~/.iacockpit/local/deploy.lock` est commun aux deux commandes de récupération et à la mise en service. Les écritures applicatives peuvent attendre ou échouer pendant la capture. Les verrous PostgreSQL en mode `SHARE` couvrent les huit tables métier et l'historique Flyway pendant le dump et la lecture du catalogue. Le script contrôle la même transaction, les données, la séquence d'audit et la concordance des trois inventaires de fichiers. Le catalogue est monté en lecture seule dans `app`. Les contrôles détectent les écarts observés entre lectures, sans verrouiller les écritures externes de l'hôte.

Pour une installation existante, laisser le service `app` du projet Compose `iacockpit` en marche avec son image d’origine. Lancer la sauvegarde avant toute reconstruction ou mise à jour. Docker doit pouvoir inspecter cette image par son identifiant complet `sha256`. Le point d’entrée doit correspondre à celui du conteneur.

- Avec la [construction depuis les sources](../functional/030.md), conserver le point d’entrée du `Dockerfile` racine, sans les deux labels de promotion. Le champ `application` du manifeste indique `source` égal à `compose` et `image` contient l’identifiant immuable. Cet identifiant ne prouve ni une révision Git ni une promotion.
- Avec une image issue du paquet promu, conserver le point d’entrée Java et les labels `org.opencontainers.image.revision` et `io.iacockpit.package`, identiques sur l’image et le conteneur. Le manifeste conserve `revision`, `package` et `image`.

Si l’image est introuvable ou les identités incohérentes, la sauvegarde échoue et le déploiement s’arrête avant remplacement. Conserver les volumes et le conteneur. Vérifier le contexte Docker, retrouver l’image exacte et relancer la sauvegarde. Ne pas ajouter de labels à la main.

La copie couvre la base `iacockpit` de PostgreSQL 17, l’historique complet des migrations jusqu’à 1.6.0 ou 1.7.0 et le contenu autonome de `/catalog`, répertoire Git inclus. Une copie 1.6.0 reste restaurable avant la mise à jour. En 1.7.0, la sauvegarde verrouille aussi le journal des consignes et vérifie son contenu après restauration et redémarrage. Un écart entre les tables et les migrations bloque la copie. Les liens, les arbres de travail Git avec historique externe et les types de fichiers spéciaux sont refusés. Les images, rôles du cluster, variables d'environnement, journaux et instances Jenkins ou TEST restent hors copie. Les fichiers et les lignes de la base restent confidentiels, y compris les informations que vous y avez placées.

Attendre `Verified generation` et un code de sortie nul. Une instance vierge sans réseau ni port publié a alors relu le dump et les fichiers. Le script compare les empreintes des lignes, des identifiants, des liens, des profils, des historiques et des fichiers avant et après redémarrage, puis retire cette instance et son volume. La référence `~/.iacockpit/recovery/verified.json` désigne la génération validée. Son sous-dossier contient `postgres.dump`, `catalog.tar` et `manifest.json` avec la date UTC, la version applicative, le schéma, les inventaires, exclusions et empreintes SHA-256.

Conserver la référence et son sous-dossier ensemble, sous les droits exclusifs de votre compte, hors du dépôt, des volumes, des montages Docker et des espaces [Jenkins et TEST](../specification/ci-cd-locale.md). Ne jamais les joindre à un rapport. Les copies locales sont en clair. Prévoir une seconde copie sur support chiffré de confiance. Les empreintes détectent les altérations accidentelles. Elles ne prouvent pas la provenance. L'administrateur du poste et l'opérateur du démon Docker restent de confiance.

## Reprendre sur un poste vierge

1. Installer les mêmes prérequis, avec une image PostgreSQL 17 compatible, et disposer des scripts de confiance. L'installation source et ses volumes sont inutiles.
2. Créer un dossier privé vide puis y transférer uniquement `verified.json` et le sous-dossier qu'il désigne. Sur Windows, copier les fichiers en héritant des droits du dossier de destination. Sur Unix, réserver les dossiers au mode `0700` et les fichiers au mode `0600`. La première commande ci-dessous est réservée à une destination neuve.

```powershell
python -B -c "from pathlib import Path; (Path.home()/'.iacockpit'/'recovery').mkdir(mode=0o700,parents=True)"
```

3. Après transfert, exécuter la restauration. Le script refuse les pièces manquantes, les empreintes modifiées et les formats incompatibles. Il crée une nouvelle cible à chaque exécution.

```powershell
python -B tools/recovery.py restore
```

4. Attendre `Restored generation` et relever l'identifiant complet du conteneur. Le volume nommé `iac064-…` contient la base et le répertoire `/catalog` reste dans le conteneur. L'instance isolée accepte les connexions locales sans mot de passe. Ne jamais lui ajouter de réseau ni publier de port. Pour un contrôle sans afficher de données métier, remplacer `CONTAINER_ID` par l'identifiant obtenu.

```powershell
docker exec CONTAINER_ID psql -U iacockpit -d iacockpit -c "SELECT count(*) FROM action_project_links"
docker exec CONTAINER_ID test -d /catalog
```

La commande conserve la cible récupérée sans remplacer l'application ni ses volumes. La bascule personnelle complète relève de la story #065. Pour abandonner volontairement une cible isolée, conserver la copie vérifiée, confirmer l’identité de la paire et obtenir un accord de suppression distinct.

### Reprendre après une interruption

Noter l’identifiant affiché au démarrage de `backup` ou `restore` et le diagnostic. Le conteneur et son volume portent le nom `iac064-<identifiant>` et le label `io.iacockpit.recovery` de même valeur. Un second label `io.iacockpit.recovery.attempt` identifie cet essai indépendamment du nom. En cas de perte de réponse, le script vérifie à nouveau les ressources et leurs rattachements. Il retire le conteneur puis le volume de l’essai interrompu si leur propriété est certaine. Une génération inachevée n’autorise aucune mise à jour.

Si le diagnostic indique `Cleanup unconfirmed`, conserver le nom et la valeur `attempt` affichés, puis rétablir l’accès au même Docker local. Le script ne reprend pas le nettoyage d’un ancien essai lors d’une nouvelle exécution.

1. Confirmer la fin de l’opération et vérifier le verrou, l’espace disponible et la dernière copie vérifiée. Conserver cette copie intacte.
2. Vérifier le nom exact, les deux labels et l’identifiant complet du conteneur s’il existe. Vérifier qu’il est isolé et que son seul montage est le volume attendu sur `/var/lib/postgresql/data`. Vérifier que le volume est local, sans options et sans autre utilisateur, y compris parmi les conteneurs arrêtés.
3. En cas de doute, conserver les ressources. Ne jamais retirer une restauration réussie lors de cette reprise. Après accord explicite de suppression, retirer uniquement le conteneur identifié de l’essai échoué, puis contrôler à nouveau les labels et l’absence de rattachement avant de retirer son volume. Si seul le volume subsiste, appliquer les mêmes contrôles.
4. Relancer la commande avec une nouvelle cible. Si le processus a été arrêté brutalement sans diagnostic exploitable, préserver toute ressource dont la propriété reste incertaine.

## Incident et reprise

En cas d’échec, indiquer le dernier état observé, le reçu disponible et l’image précédente. Vérifier les conteneurs et journaux sans divulguer de secrets. Si le verrou persiste, confirmer qu’aucun opérateur ne travaille avant toute intervention. Ne jamais purger les volumes. Pour revenir en arrière, obtenir un accord de reprise distinct, confirmer que le schéma reste compatible et utiliser la configuration Compose précédente avec son image exacte, uniquement sur `app`. Vérifier à nouveau identité, santé et parcours. Si les données doivent être restaurées, arrêter la procédure et préparer séparément une restauration contrôlée sur une copie.
