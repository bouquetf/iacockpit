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

## Contrôle après Jenkins

Après chaque résultat terminal de livraison, y compris un échec ou une annulation, le coordinateur lance `python -B tools/check_local.py` sur le poste de confiance avant le bilan Jenkins. Répéter après fusion et après mise en service. Ce contrôle en lecture seule compare le dernier reçu, les étiquettes, l’image et la révision servie à master. Il vérifie PostgreSQL, la sonde et l’accueil. Les parcours fonctionnels restent à vérifier séparément.

Pour une clôture strictement documentaire, appliquer la comparaison des entrées décrite avant « Mettre en service ». Si elle justifie de conserver le paquet, consigner le SHA réellement actif, le SHA documentaire et la justification. Le contrôle continue de signaler la différence.

Dans les autres cas, un code non nul impose de signaler l’écart et de garder le déploiement en attente ou bloqué. Si la base est arrêtée, vérifier le propriétaire et le volume existant, puis obtenir l’accord de reprise avant de redémarrer uniquement la base existante avec `docker compose start db`. Attendre sa bonne santé. Pour une application arrêtée ou dépassée, préparer la décision ci-dessous sur le dernier master intégré avec ses preuves. Une PR en attente ou un build en échec ne fournit jamais une version à installer. Conserver les accords de fusion et de mise en service distincts.

La politique Compose `unless-stopped` relance les conteneurs après une interruption de Docker, sauf arrêt volontaire. Elle prend effet à la création des conteneurs. Elle ne met pas à jour l’image. Ne pas recréer la base pour appliquer cette politique pendant une livraison.

## Préparer la décision

1. Déclarer la mission dans le registre du cycle avec le rôle `iaflow_deployer`, un identifiant unique, le SHA et la cible dans `scope`, `paths: []` et un budget en minutes. Vérifier le registre avec `python -B tools/workflow.py --missions CHEMIN`. Réserver les opérations Git au parent. Sans délégation disponible, signaler la reprise par le coordinateur.
2. Avant la fermeture de Jenkins, [générer `promotion.txt` avec `--promotion-only`](../../ci/README.md#approbation-et-conservation) et conserver hors worktree le dossier privé de la tentative retenue. Il doit contenir `result.json`, `draft.json`, la sortie complète `promotion.txt` de la vérification #027, la copie hôte `observations/<tentative>.json` et le sous-dossier de tentative avec `manifest.json` et `package.tar`. Garder les objets Git testés accessibles. Exiger une provenance de confiance et rapprocher l’empreinte de revue de l’accord humain enregistré. Les contrôles locaux de cohérence ne prouvent pas seuls la provenance.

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

Le script vérifie le plan JSON de la capacité avant toute opération et le compare à nouveau sous verrou et après sauvegarde. Le script sérialise les interventions dans `~/.iacockpit/local`, prépare une image Java 25 à partir du paquet sans recompiler, puis sauvegarde PostgreSQL au format personnalisé et vérifie son catalogue. Protéger ce dossier privé et prévoir assez de place. Ce contrôle ne remplace pas un essai de restauration. Le script revérifie les identités avant de remplacer uniquement `app` avec Compose. Il vérifie l’image, la santé, la page d’accueil et la pointe distante. Conserver le reçu horodaté et compléter le bilan avec une vérification fonctionnelle des fonctionnalités livrées, par exemple ouvrir **Projects** puis **Local chat** sans envoyer de données privées.

## Incident et reprise

En cas d’échec, indiquer le dernier état observé, le reçu disponible et l’image précédente. Vérifier les conteneurs et journaux sans divulguer de secrets. Si le verrou persiste, confirmer qu’aucun opérateur ne travaille avant toute intervention. Ne jamais purger les volumes. Pour revenir en arrière, obtenir un accord de reprise distinct, confirmer que le schéma reste compatible et utiliser la configuration Compose précédente avec son image exacte, uniquement sur `app`. Vérifier à nouveau identité, santé et parcours. Si les données doivent être restaurées, arrêter la procédure et préparer séparément une restauration contrôlée sur une copie.
