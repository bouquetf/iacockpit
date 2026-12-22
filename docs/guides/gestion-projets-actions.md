# Gestion des Projets et des Actions

Ce guide décrit comment créer, consulter et organiser des projets et des actions dans IA Cockpit.

Pour un premier essai, suivez le [parcours utilisateur](../functional/001.md). Les [nouveautés](../../CHANGELOG.md) présentent les changements par story.

## Projets

Si la lecture échoue, utilisez **Tab** pour atteindre **Retry loading projects** (liste) ou **Retry loading project details** (fiche), puis appuyez sur **Entrée**. La relance ne sauvegarde rien. Une panne temporaire pendant l’actualisation de la fiche conserve vos brouillons. En cas de refus d’accès à la fiche, son contenu et ses formulaires disparaissent. **Project not found** indique une fiche introuvable.

Un projet est un conteneur pour organiser vos actions. Il possède un cycle de vie propre.

### Cycle de Vie des Projets

Un projet passe par les statuts suivants :
1.  **INCUBATION** : Statut initial à la création.
2.  **ACTIVE** : Le projet est en cours.
3.  **PAUSED** : Le projet est suspendu temporairement.
4.  **CLOSED** : Le projet est terminé (statut terminal).

#### Transitions autorisées
- `INCUBATION -> ACTIVE` ou `CLOSED`
- `ACTIVE -> PAUSED` ou `CLOSED`
- `PAUSED -> ACTIVE` ou `CLOSED`

## Actions

Une action est une ressource stable représentant une tâche à accomplir. Elle peut être rattachée à un projet principal et liée à plusieurs projets secondaires.

Un même projet ne peut pas avoir les deux rôles. Ajouter le projet principal comme lien secondaire ou désigner par `PATCH` un projet déjà lié comme principal renvoie `409`. Le refus conserve les liens, le projet principal et la révision, sans ajouter d’événement d’audit. Pour promouvoir un projet lié, retirez d’abord son lien secondaire, puis utilisez le nouvel `ETag` dans `If-Match` pour modifier `primaryProjectId`. Ces deux commandes sont distinctes. Un transfert vers un projet sans lien renvoie `200` et conserve l’UUID de l’action.

### Cycle de Vie des Actions

Une action possède un état (`state`) indépendant de sa planification :
1.  **OPEN** : Statut initial.
2.  **IN_PROGRESS** : Action en cours de réalisation.
3.  **COMPLETED** : Action terminée (terminal).
4.  **CANCELLED** : Action annulée (terminal).

#### Transitions autorisées
- `OPEN -> IN_PROGRESS`, `COMPLETED` ou `CANCELLED`
- `IN_PROGRESS -> OPEN`, `COMPLETED` ou `CANCELLED`

### Planification

Une action peut avoir une planification facultative (date, fuseau horaire, précision). La modification de la planification n'altère jamais l'état (`state`) de l'action, et inversement.

## Utilisation de l'API

Tous les points d'entrée sont sous `/api/v1`.

### Commandes Communes
- **Idempotence** : Toutes les écritures (`POST`, `PATCH`, `DELETE`) exigent un header `Idempotency-Key`.
- La clé, le nom du projet (`name`) et le titre de l’action (`title`) acceptent chacun jusqu’à 255 caractères. L’API refuse notamment une valeur vide ou composée uniquement d’espaces ordinaires (U+0020). Le nom ou le titre est obligatoire à la création. En PATCH, un champ omis ou `null` conserve sa valeur.
- L’API accepte à la création d’un projet un nom réduit à une espace insécable (U+00A0). L’interface refuse ce nom et affiche l’UUID des projets concernés dans la liste. [Renommez le projet avant d’enregistrer une modification](../functional/001.md#si-un-projet-apparaît-sous-son-identifiant). Aucun renommage automatique n’est effectué.
- En POST et PATCH, les champs facultatifs `schedule.timeZone`, `schedule.precision` et `schedule.state` acceptent chacun jusqu’à 50 caractères. L’état de planification est indépendant de l’état de l’action. Un PATCH sans `schedule` conserve la planification.
- Une saisie qui enfreint ces règles renvoie **400 Bad Request** sans écriture métier, réservation de clé ni audit de succès. Après correction du corps, vous pouvez réutiliser la clé valide. Ces limites de clé s’appliquent aussi à l’ajout et au retrait de liens.
- **Concurrence** : Les modifications (`PATCH`, `POST` de lien, `DELETE` de lien) exigent le header `If-Match` contenant la révision de la ressource (ETag).
- **Audit** : Chaque mutation réussie est enregistrée de manière atomique.

### Actions
- **POST `/api/v1/actions`** : Créer une action.
- **GET `/api/v1/actions/{id}`** : Consulter une action.
- **GET `/api/v1/projects`** : Lister ses projets.
- **PATCH `/api/v1/actions/{id}`** : Modifier une action (titre, description, état, planification).
- **POST `/api/v1/actions/{id}/project-links`** : Ajouter un lien vers un projet secondaire.
- **DELETE `/api/v1/actions/{id}/project-links/{projectId}`** : Supprimer un lien secondaire.

### Projets
- **POST `/api/v1/projects`** : Créer un projet.
- **GET `/api/v1/projects/{id}`** : Consulter un projet.
- **PATCH `/api/v1/projects/{id}`** : Modifier un projet.
- **GET `/api/v1/projects/{projectId}/actions`** : Lister les actions d'un projet. Utilisez `?includeLinked=true` pour inclure les actions liées (secondaires).

### Coût de la liste des actions d’un projet

La passerelle vérifie le droit `read` de l’acteur identifié par le serveur sur `project` pour la liste et le détail des projets, sur `action` pour le détail d’une action et sur les deux pour les actions d’un projet. Un droit manquant entraîne un `403` sans données métier, même pour le propriétaire. Avec ces droits, une ressource absente ou appartenant à un autre acteur donne `404` en consultation individuelle. Les listes ne contiennent que les ressources de l’acteur.

Pour les actions d’un projet, la première requête vérifie le projet. Un projet absent ou étranger entraîne un `404` après cette seule lecture. La seconde requête charge les actions de l’acteur et leur planification éventuelle. Avec `includeLinked=true`, une clause `EXISTS` vérifie les liens par UUID. Chaque action apparaît une seule fois et conserve son projet principal. Les actions principales précèdent les actions secondaires. Aucun tri supplémentaire n’est garanti dans chaque groupe.

Le test `ActionResourceTest.projectActionReadsStayBounded` mesure les instructions SQL préparées par Hibernate sur PostgreSQL isolé. Chaque GET utilise un nouveau contexte de persistance, avec une action principale et des actions secondaires distinctes. Les insertions sont exclues du décompte.

| Liens secondaires | Avant, sans liens inclus | Avant, avec liens inclus | Après, dans les deux cas |
|---:|---:|---:|---:|
| 1 | 3 | 6 | 2 |
| 10 | 3 | 24 | 2 |
| 100 | 3 | 204 | 2 |

Le nombre de requêtes reste constant. Le volume de données renvoyé dépend du nombre d’actions.

## Interface Utilisateur Locale

L'application iaCockpit fournit une interface React/TypeScript accessible sur `http://localhost:8080`.

### Parcours d'interface

1.  **Liste des Projets** : L'écran principal affiche la liste des projets créés. Un formulaire en bas de liste permet de créer un nouveau projet.
2.  **Détail du Projet** : En cliquant sur un projet, vous accédez à ses détails (Nom, ID, Statut) et à la liste des actions qui lui sont rattachées.
3.  **Gestion des Actions** :
    *   **Création** : Utilisez le formulaire en bas de la page de détail d'un projet pour créer une nouvelle action. Elle sera automatiquement liée à ce projet.
    *   **Modification** : Cliquez sur "Edit" à côté d'une action pour modifier son titre ou son état.
        Au clavier, activez « Edit » avec Entrée. Depuis « Edit Action », appuyez sur Tab pour atteindre « Action Title », puis sur Ctrl+A pour remplacer le titre. Validez avec Entrée. Une action COMPLETED ou CANCELLED conserve son état.
        Si la liste s’actualise, cliquer de nouveau sur « Edit » pour la même action conserve la saisie et la révision de départ. Si une autre personne a enregistré des changements, « Save Action » signale le conflit et vous laisse choisir comment reprendre.
    *   **Liens secondaires** : Dans le formulaire d’édition, ouvrez « Link to another project ». La liste exclut le projet affiché et le projet principal de l’action. Si aucune cible ne reste, « Cancel » ferme le panneau et conserve votre saisie. Après confirmation d’un lien, la même action apparaît aussi dans le projet choisi.

### Modifier un projet

Sélectionnez le projet puis activez « Edit Project ». Le curseur arrive dans « Name ». Saisissez un nom non vide de 255 caractères maximum. Utilisez Tab pour modifier la description et choisir un statut autorisé. Un projet CLOSED ne peut plus changer de statut.

« Cancel Project Edit » abandonne la saisie sans envoi et conserve le brouillon d’action. « Save Project » enregistre les champs modifiés. Attendez « Project saved. » avant de vérifier le nom dans la liste. L’identifiant reste le même.

En cas de refus, le formulaire conserve la saisie. Si la révision a changé, comparez les valeurs du serveur à votre brouillon. Copiez les modifications à conserver, annulez et rouvrez le formulaire pour les appliquer à la dernière version. Si la lecture a échoué, rechargez la page après avoir copié vos modifications.

### Changer d’action ou ajouter un lien avec un brouillon

Si vous activez « Edit » sur une autre action, annulez la confirmation pour garder votre brouillon ou confirmez son abandon pour ouvrir l’autre action. Cette protection couvre aussi une création en cours et le choix d’un projet cible.

Si une autre session transfère l’action vers la cible choisie, « Confirm Link » signale un conflit 412. Après relecture, la sélection est vide. Le projet affiché et le nouveau projet principal sont exclus. Vous pouvez choisir l’ancien projet principal si vous consultez l’action depuis un projet secondaire. Pour revenir au brouillon sans enregistrer, activez « Cancel » dans le panneau de liaison. Le focus revient sur « Link to another project ». Rouvrez le panneau et choisissez une cible avant de confirmer à nouveau.

Si la liste des projets devient indisponible, le choix reste mémorisé et protégé, même si vous avez laissé le titre et le statut intacts. Les cibles sont masquées et la liaison est suspendue. Utilisez « Retry loading projects » dans la liste des projets. La cible redevient sélectionnée uniquement si elle figure encore parmi les choix autorisés. Sinon, choisissez une autre cible.

« Confirm Link » ajoute uniquement le lien. Si le titre ou le statut a changé, annulez pour conserver votre saisie et le projet choisi, ou confirmez pour abandonner vos modifications une fois le lien créé. Pour les enregistrer, annulez la confirmation et utilisez « Save Action » avant de reprendre la liaison. Pendant la requête, les champs et les boutons « Edit » sont désactivés. En cas d’échec, votre saisie reste disponible.

Réciproquement, « Save Action » ne crée pas de lien. Si une cible est sélectionnée, le formulaire demande confirmation avant de la perdre. Refuser conserve les deux saisies et n’envoie aucune requête de modification. Accepter enregistre le titre et l’état. La sélection est abandonnée après succès.

Si la réponse au PATCH se perd après l’enregistrement, réessayez dans le même formulaire sans modifier le titre ni l’état. Pour une même action, une même révision et un même contenu, le formulaire réutilise la clé d’idempotence. Le serveur renvoie le résultat initial sans nouvelle révision ni seconde entrée d’audit. Une commande différente ou un enregistrement confirmé entraîne l’utilisation d’une nouvelle clé à la tentative suivante.

### Changer de projet avec un brouillon

Si vous avez modifié le titre, le statut ou la cible d’un lien, l’application vous demande de confirmer le changement de projet. Annulez pour rester sur le projet actuel et conserver votre saisie. Si vous confirmez, le brouillon est abandonné. Le nouveau projet s’ouvre sur un formulaire de création vide. Au retour, cliquez sur « Edit » pour retrouver la version enregistrée de l’action.

Une demande d’enregistrement déjà envoyée continue dans le projet d’origine. Sa réponse ne modifie pas le formulaire du nouveau projet.

### Lire la fiche sur un écran étroit

Quand la place manque, les noms, titres et UUID se répartissent sur plusieurs lignes. Le bouton « Edit » peut passer sous le titre et l’identifiant de l’action.

Le parcours automatisé ouvre un projet avec une action liée à 320, 390, 768 et 1440 px. À chaque largeur, il vérifie la lecture sans défilement horizontal et l’accès à « Edit » avec la police racine à 100 % puis à 200 %. Pour contrôler séparément le zoom du navigateur, rétablissez la police à 100 %, passez le zoom à 200 % et ouvrez l’action avec « Edit ».

### Lier une action au clavier

Avec deux projets Alpha et Beta, ouvrez Alpha avec Tab puis Entrée. Rejoignez le bouton d’édition de l’action et appuyez sur Entrée. Depuis le titre « Edit Action », parcourez le titre, le statut et « Save Action » avec Tab, puis activez « Link to another project ». Vérifiez que le contour du focus reste visible à 320 px.

- Depuis « Link to Another Project », Tab rejoint « Select Target Project ». Choisissez Beta avec la flèche bas. Tab rejoint « Confirm Link », puis « Cancel ». Maj+Tab revient à la confirmation.
- Activez « Cancel » dans la sélection pour revenir au bouton de liaison. Maj+Tab rejoint alors « Save Action ».
- Après confirmation réussie, le focus rejoint « Create New Action ». Tab mène à « Action Title » et Maj+Tab depuis ce champ revient au dernier bouton d’édition.
- En cas de refus HTTP 403, le focus rejoint l’alerte de permission. La sélection reste ouverte sur Beta. Tab permet de reparcourir le formulaire et de revenir à la sélection.

Avec un lecteur d’écran, vérifiez les noms des deux régions, le libellé et la valeur du sélecteur, le retour au bouton ou au titre et la lecture complète du refus sans répétition. Les tests axe ne vérifient ni les annonces vocales ni l’ordre réel des déplacements au clavier.

### Gestion des Conflits et Erreurs

*   **Idempotence** : Le client génère automatiquement une `Idempotency-Key` unique pour chaque requête de modification.
*   **Concurrence (Optimistic Locking)** : Le client envoie la version actuelle de la ressource via le header `If-Match`.
*   **Conflit 412 sur une action** — Si une autre session a enregistré une modification, le formulaire conserve votre brouillon. Comparez son titre et son état aux valeurs confirmées dans l’alerte. Si la lecture échoue, utilisez **Retry loading current action** pour relire l’action sans envoyer le brouillon.
*   **Action terminée ou annulée** — Vous pouvez encore renommer une action `COMPLETED` ou `CANCELLED`. Le champ **Status** reste verrouillé. Si une autre session a clôturé l’action, l’alerte signale tout choix devenu impossible et le formulaire conserve le titre saisi.
*   **Reprise de l’édition** — Vérifiez le titre et l’état affichés, puis choisissez **Save draft over current version** pour les enregistrer. Cette commande utilise la révision affichée et une nouvelle clé d’idempotence. Une nouvelle modification concurrente provoque un nouveau conflit. Aucun renvoi automatique n’a lieu. **Cancel** abandonne le brouillon.
*   **États d'attente** : Pendant l'enregistrement, un état "Saving..." est affiché et le bouton est désactivé. Le succès n'est confirmé qu'après la réponse positive de l'API.

### Développement et Génération

Pour contrôler le frontend dans une copie propre, ouvrez PowerShell à la racine du dépôt avec Node.js 22.20 ou 24. Le backend peut rester arrêté.

```powershell
npm.cmd --prefix web ci
npm.cmd --prefix web run lint
npm.cmd --prefix web run check
```

`npm ci` recrée `web/node_modules` à partir du verrou, y compris les dépendances de développement. Le lint utilise ESLint local et échoue dès le premier avertissement. Il analyse notamment les sources et tests TypeScript et React (`.ts`, `.tsx`). Les sorties de compilation (`dist/`), les rapports Playwright (`playwright-report/`, `test-results/`) et le client OpenAPI (`src/generated/`) sont exclus du lint. Le contrôle TypeScript inclut le client. Pour le modifier, corrigez le contrat puis régénérez le client.

Quarkus publie le contrat sur `/q/openapi?format=json`. Pour régénérer le client, suivez la procédure isolée ci-dessous. Le navigateur utilise les chemins relatifs `/api/v1/…` grâce à `basePath: ''` dans `web/src/api.ts`.

*   **Lancement local (DooD/Compose)** :
    1.  `.\gradlew.bat build` (compile le backend et le frontend)
    2.  `docker compose up --build`
    3.  Accès sur `http://localhost:8080`

### Vérifier les dépendances web

Utilisez Node 22.20.0 comme dans le Dockerfile, ou Node 24 (contrôlé avec 24.22.1). Depuis la racine d’une copie de travail isolée, lancez les commandes suivantes.

```powershell
npm.cmd --prefix web ci
npm.cmd --prefix web audit --json
npm.cmd --prefix web audit --omit=dev --json
npm.cmd --prefix web ls --all
npm.cmd --prefix web test
```

Le 20 décembre 2026, le verrou initial signalait sept paquets, dont deux avec `--omit=dev`. Les deux rapports contenaient des avis (code 1). Une erreur de registre ou un rapport incomplet empêche de conclure. Après correction, les deux audits indiquent zéro alerte (code 0). Ce résultat dépend du registre et de la date.

Quarkus livre les fichiers statiques de `web/dist`. Le test `dependencies.test.ts` compile en mémoire et contrôle les modules inclus. Les cartes de sources examinées avant et après correction montrent React, React DOM, Scheduler et TanStack Query.

| Chemin initial | Avis GHSA et conditions | Traitement |
|---|---|---|
| react-router-dom → react-router 6.30.6 | Redirections via liens ou navigation (wrjc-x8rr-h8h6) et redirect (7m2v-44vx-v55w), hydratation SSR (337j-9hxr-rhxg), traitement des chemins (x8j4-g9rr-8j87). Aucun import ni module livré. | Retrait des deux paquets. |
| Vite 5.4.21, également via vite-node 1.6.1 | Le script dev démarre le serveur. Les avis concernent les cartes de sources (4w7w-66w2-5vf9), les restrictions de fichiers (rq7h-c2jc-7f22, fx2h-pf6j-xcff), les middlewares personnalisés (9jrq-w75r-8gcw) et le [serveur exposé au réseau](https://github.com/advisories/GHSA-p4f5-76q4-ffq7). Le dépôt ne configure ni écoute publique ni middleware personnalisé. | Vite 7.3.8, retrait de vite-node. Garder le serveur local, notamment à cause du proxy vers l’API. |
| Vite → launch-editor | Ouverture dans un éditeur, chemins réseau Windows (v6wh-96g9-6wx3), échappement sous Windows (698v-4r3x-3vcv), arguments de l’éditeur (r825-w8mm-5pxw), vérification de fichier sous Windows (587h-7wmj-h5pm). | Corrigés avec Vite. |
| Vite → esbuild 0.21.5 | Lecture interorigine sur le serveur propre à esbuild (67mh-4wv8-2f99). Aucun appel à son serveur dans les scripts. | esbuild 0.28.2 via Vite. |
| Vitest 1.6.1 | [Serveur UI en écoute](https://github.com/advisories/GHSA-5xrq-8626-4rwp). Les scripts de test et de surveillance ne demandent pas l’UI. | Vitest 4.1.12. |
| Vitest → Tinypool 0.8.4 | Les tests utilisent des workers. Les avis supposent une pollution de prototype touchant les options des workers (5gmw-xhrv-c9v3) ou de run (85c8-ppgw-ccpr). Aucune entrée externe identifiée sur ces options. | Tinypool retiré avec la mise à jour de Vitest. Exécuter uniquement des tests de confiance. |

### Dépannage

Si les données ne semblent pas à jour, l'interface recharge automatiquement les projections après chaque succès confirmé. En cas de panne réseau, l'erreur est affichée et la saisie est conservée.

## Journal des modifications d'action

Chaque PATCH qui modifie une action ajoute dans la même transaction une ligne `UPDATE` dans `audit_log`, avec l'acteur, la date et la ressource `action/<UUID>`. Un refus, un conflit, un rejeu, une annulation de transaction ou une commande sans effet ne laisse aucune nouvelle ligne de succès.

Pour les nouvelles modifications, `details` contient un objet JSON limité aux champs modifiés. Les valeurs `before` et `after` sont des chaînes ou `null` pour le titre (`title`), l'état (`state`), le projet principal (`primaryProjectId`) et les champs de l'échéance (`schedule.localDate`, `schedule.timeZone`, `schedule.precision`, `schedule.state`). La création d'une échéance est signalée par `schedule.present`. Les anciennes entrées en texte libre restent inchangées.

Le journal indique seulement `"description":{"changed":true}` pour une description modifiée. Les titres restent lisibles en clair, y compris les anciennes valeurs. Évitez les secrets dans les titres et limitez l'accès au journal.

## Droits d'Accès

En mode mono-utilisateur local, chaque ressource appartient à l'acteur `local-admin`.
Les vérifications de droits sont actives : un acteur ne peut voir ou modifier que ses propres ressources. Un lien vers un projet inaccessible ne rend pas l'action visible via ce projet.

Une clé reste unique dans toute la base. Le serveur enregistre l'identifiant de l'acteur fourni par `ActorProvider` lors de la première écriture. Réutilisez la clé uniquement pour rejouer la même commande sous cette identité.

Le serveur vérifie à nouveau les droits sur l'opération et la propriété de la ressource. Pour une action, il vérifie aussi l'accès au projet principal, aux projets secondaires et au projet visé, même après le retrait d'un lien. Un droit refusé donne `403`. Une ressource inaccessible ou une clé appartenant à un autre acteur donne `404` si l'opération est autorisée. Ces refus ne renvoient aucune donnée métier et n'ajoutent aucun audit de succès.

La migration V1.3.0 conserve les anciennes clés. Faute d'identité vérifiable, leur rejeu donne `404` pour un acteur autorisé. Vérifiez l'état enregistré avant d'utiliser une nouvelle clé afin d'éviter un doublon.

## Vérifier le contrat des actions

Pour ajouter un lien avec `POST /api/v1/actions/{id}/project-links`, indiquez l’UUID du projet cible dans le champ obligatoire `projectId`. Si le champ est absent ou vaut `null`, le serveur répond `400` sans créer de lien. Vous pouvez corriger le corps et réutiliser la même clé d’idempotence et la même révision si l’action n’a pas changé.

Sur `/api/v1/actions/{id}`, GET et PATCH renvoient `200` avec une `ActionDTO` JSON et un `ETag`. La création sur `/api/v1/actions` renvoie cette même structure avec `201`, `Location` et `ETag`. Les méthodes du client TypeScript renvoient une `Promise<ActionDTO>`. Les opérations de lien renvoient `204` avec `ETag` sans corps (`Promise<void>`). Utilisez les méthodes suffixées par `Raw` pour accéder aux en-têtes HTTP.

## Vérifier le contrat des projets et les erreurs de saisie

`POST /api/v1/projects` renvoie `201` avec `Location` vers le projet créé et `ETag`. Sur `/api/v1/projects/{id}`, GET et PATCH renvoient `200` avec `ETag`. Les trois corps JSON suivent `ProjectDTO`. Le champ `id` est un UUID et `revision` un entier. Pour modifier la révision 0, recopiez la valeur de l’en-tête, guillemets compris, dans `If-Match: "0"`. Le client renvoie `Promise<ProjectDTO>`. Les variantes `Raw` donnent accès à `raw.headers`.

Un nom ou un titre composé uniquement d’espaces ordinaires (U+0020), une clé invalide ou une transition interdite depuis `CLOSED` ou `COMPLETED` entraîne une réponse `400` de type `application/problem+json`. Voici le corps public `InputProblem` commun aux projets et actions.

```json
{
  "type": "https://iacockpit.jaalon.org/errors/invalid-request",
  "title": "Invalid request",
  "status": 400,
  "detail": "Check the request fields, headers and state transition."
}
```

Le refus ne modifie ni les données ni la révision et ne crée aucun audit de succès. Une clé valide reste disponible pour la commande corrigée. Les droits et le rejeu conservent leurs réponses `403` et `404`. Une clé déjà consommée pour une autre commande donne `409`, une révision périmée `412` et l’absence de `If-Match` sur une modification `428`.

### Transmettre la révision dans le client TypeScript

Sous `/api/v1`, quatre commandes exigent `If-Match`. Utilisez l’ETag du projet pour `PATCH /projects/{id}` et celui de l’action pour `PATCH /actions/{id}`, `POST /actions/{id}/project-links` et `DELETE /actions/{id}/project-links/{projectId}`. Les créations de projets et d’actions restent possibles sans cet en-tête.

Pour migrer un appel TypeScript, ajoutez `ifMatch: string` à la commande. Lisez `raw.headers.get('ETag')` sur la réponse de la méthode `Raw` et conservez les guillemets. Si l’en-tête manque, interrompez la modification et rechargez la ressource. Après un succès, utilisez le nouvel ETag, y compris après un `204` sans corps.

## Régénérer le client depuis le contrat du build

Utilisez le JAR applicatif produit par `quarkusBuild` pour la révision et les changements locaux à vérifier. La régénération ne nécessite ni serveur ni base de données. Le JSON embarqué contient actuellement sept chemins `/api/v1/`, sans les routes `/test/`. Conservez ses octets et l’ordre des réponses JSON. Le générateur ajoute `http://localhost:8080` en l’absence de `servers` et respecte tout serveur explicite. Ainsi, `build/openapi/openapi.json` peut imposer `127.0.0.1` dans `runtime.ts` et les deux guides API. Le navigateur conserve l’origine courante grâce à `basePath: ''`.

Avec JDK 21 et Node, ouvrez PowerShell à la racine de la livraison contenant le JAR et le client à vérifier. Lisez le contrat en mémoire.

```powershell
$schemaUrl = $null
Add-Type -AssemblyName System.IO.Compression.FileSystem
$jar = [IO.Compression.ZipFile]::OpenRead((Resolve-Path 'build/quarkus-app/quarkus/generated-bytecode.jar').Path)
try {
    $entry = $jar.GetEntry('META-INF/quarkus-generated-openapi-doc.JSON')
    if (!$entry -or !$entry.Length) { throw 'Missing OpenAPI document' }
    $buffer = [IO.MemoryStream]::new()
    try {
        $stream = $entry.Open()
        try { $stream.CopyTo($buffer) } finally { $stream.Dispose() }
        if ($buffer.Length -ne $entry.Length) { throw 'Incomplete OpenAPI document' }
        $schemaUrl = 'data:application/json;base64,' + [Convert]::ToBase64String($buffer.ToArray())
    } finally { $buffer.Dispose() }
} finally { $jar.Dispose() }
```

Préparez deux répertoires voisins de la livraison, `../A` et `../B`. Dans chacun, copiez le dossier `web` de la livraison sans `node_modules`, `src/generated`, sorties de build ni rapports. Dans la même session, depuis chaque racine A puis B, installez les dépendances verrouillées. Copiez la configuration à la racine où le lanceur la recherche avec `--prefix web`.

```powershell
if (!$schemaUrl -or $schemaUrl.Length -ge 32767) { throw 'Invalid OPENAPI_URL length for Windows' }
if (Test-Path web/src/generated) { throw 'Use a fresh copy' }
npm.cmd --prefix web ci
if ($LASTEXITCODE) { throw 'Install failed' }
Copy-Item web/openapitools.json . -ErrorAction Stop
$previousUrl = $env:OPENAPI_URL
try {
    $env:OPENAPI_URL = $schemaUrl
    npm.cmd --prefix web run generate:api
    if ($LASTEXITCODE) { throw 'Generation failed' }
    npm.cmd --prefix web run check
    if ($LASTEXITCODE) { throw 'Type check failed' }
    npm.cmd --prefix web run lint
    if ($LASTEXITCODE) { throw 'Lint failed' }
    npm.cmd --prefix web test
    if ($LASTEXITCODE) { throw 'Tests failed' }
    npm.cmd --prefix web run build
    if ($LASTEXITCODE) { throw 'Build failed' }
} finally {
    $env:OPENAPI_URL = $previousUrl
}
```

Conservez les journaux et exigez cinq codes 0 par copie après installation. OpenAPI Generator 7.28.0 avertit que la prise en charge d’OpenAPI 3.1 est en bêta. Signalez cet avertissement même si la génération réussit. Ne filtrez pas le diagnostic et ne rétrogradez pas le contrat.

De retour à la racine de la livraison, comparez les chemins et les empreintes des fichiers, y compris `README.md`. Une différence entre A et B ou avec la livraison impose de rechercher la cause avant diffusion. Ne retouchez jamais les fichiers générés.

```powershell
function Get-ClientManifest($directory) {
    $base = (Resolve-Path $directory -ErrorAction Stop).Path
    Get-ChildItem -LiteralPath $base -File -Recurse -Force -ErrorAction Stop |
        ForEach-Object {
            $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256 -ErrorAction Stop).Hash
            "$($_.FullName.Substring($base.Length + 1)) $hash"
        } | Sort-Object
}
$delivered = @(Get-ClientManifest 'web/src/generated')
$a = @(Get-ClientManifest '../A/web/src/generated')
$b = @(Get-ClientManifest '../B/web/src/generated')
if (!$delivered.Count -or !$a.Count -or !$b.Count) { throw 'Empty client' }
$differences = @(
    Compare-Object $a $b -CaseSensitive
    Compare-Object $delivered $a -CaseSensitive
    Compare-Object $delivered $b -CaseSensitive
)
if ($differences) {
    $differences
    throw 'Generated clients differ'
}
```

## Vérifier les ressources de la version empaquetée

Depuis la racine du dépôt, lancez `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`. Le script démarre Quarkus et une base temporaire dans Docker. Ouvrez le rapport HTML indiqué au démarrage et consultez le test `packaged icons load on first visit and reload`.

Au premier chargement puis après rechargement, vérifiez que chaque icône déclarée dans le HTML répond avec un statut `200` et un type `image/*`. Le lien vers `/cockpit.svg` doit correspondre au fichier `web/public/cockpit.svg`, copié dans `web/dist` lors du build. Aucune requête vers `/vite.svg` ne doit échouer.

## Rejouer une commande

Si la réponse se perd, renvoyez la même méthode, la même cible et les mêmes données avec la clé et, le cas échéant, le `If-Match` d'origine. Après contrôle des droits, le serveur restitue la réponse enregistrée, même après une autre modification ou un redémarrage avec la même base. Deux envois simultanés d'une même commande produisent une seule écriture métier et un seul audit de succès.

Une création restitue `201`, le corps, `Location` et `ETag`. Une modification restitue `200`, le corps et `ETag`. L'ajout ou le retrait d'un lien restitue `204` et `ETag`, sans corps. Pour connaître la révision actuelle, relisez la ressource avec `GET`.

- `409` signale une clé réutilisée pour une méthode, une cible ou un contenu différent. Pour une nouvelle commande, choisissez une nouvelle clé.
- `412` signale une révision périmée pour une nouvelle commande. Si deux sessions modifient simultanément la même révision d’un projet ou d’une action avec des clés distinctes, une seule modification est enregistrée. L’autre session reçoit `412`. Relisez la ressource avant de reprendre vos modifications avec son nouvel `ETag` et une nouvelle clé d’idempotence.
- Lors de la première planification d’une action, si deux sessions envoient des fuseaux horaires différents avec le même `If-Match` et des clés distinctes, seule la planification confirmée par `200` est enregistrée. L’autre session reçoit `412`.
- Si deux sessions ajoutent ou retirent le même lien avec le même `If-Match` et des clés distinctes, une seule reçoit `204`. L’autre reçoit `412`. Vérifiez les liens après actualisation avant de relancer la commande.
- `428` signale l'absence de `If-Match` pour un PATCH ou une modification de lien, même lors d'un rejeu.

Les anciennes clés avec acteur mais sans en-têtes enregistrés restent réservées. Leur rejeu utilise l'ancienne empreinte et le corps conservé. La révision de ce corps peut précéder la validation d'un PATCH. Pour une ancienne création, le serveur reconstruit `Location` depuis l'URL de la requête. Pour un ancien lien, aucun `ETag` historique n'est disponible.
