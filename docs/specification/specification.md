# Spécification — IA Cockpit, gestion multi-agents et modélisation dynamique

Appliquer les [exigences non fonctionnelles transversales](exigences-non-fonctionnelles.md) selon le périmètre de chaque fonctionnalité.

## Vue d'ensemble

Une personne qui passe du suivi de ses engagements à celui de ses candidatures doit pouvoir décrire ce qu’elle veut conserver, relier et consulter. Dans le cockpit local, elle pilote deux agents IA qui proposent puis vérifient un modèle de données. Elle décide de sa publication et peut le faire évoluer sans perdre le travail déjà saisi.

Le **MVP correspond au lot 1** de la [spécification de référence](../reference/specification-cockpit-local.md). Sa réussite se mesure sur un domaine choisi lors de la recette et sur la revue quotidienne. Les treize cas d’utilisation de l’annexe illustrent les capacités à éprouver au fil des lots. Ils ne fixent ni le catalogue des objets disponibles ni une liste de treize écrans à développer.

## Objectifs

- Passer d’un besoin exprimé par écrit à des données exploitables sans modifier le code applicatif ni redéployer le cockpit, dans les limites des types et règles pris en charge.
- Permettre à l’utilisateur de distinguer les propositions des agents, les corrections demandées et la version effectivement publiée.
- Conserver les données, les droits et le contexte de travail lors d’une évolution du modèle, d’un changement de projet ou d’un redémarrage.

## Périmètre / Hors-périmètre

### Dans le périmètre du MVP — lot 1

- Un utilisateur sur son poste, plusieurs projets, une session écrite interactive et deux profils d’agents locaux versionnés.
- Création, vérification, correction et publication d’un modèle, puis évolution avec migration des objets existants.
- Formulaires, listes et filtres dérivés du modèle publié. Création, modification et consultation d’objets liés, y compris sans inférence après publication.
- Application au pilotage personnel sur deux projets réels, Carrière et le cockpit. Saisie manuelle de quelques engagements du Space, revue, report et reprise du contexte.

### Hors périmètre du MVP

Ces capacités restent dans la cible et ne sont pas supprimées du projet :

- Comparaison de variantes déléguée à un agent du registre, file durable, worker, boîte de réception et carte de résultat A2UI/AG-UI : lot 2. La délégation à un service autonome via A2A et son suivi durable relèvent du lot 8.
- Reconnaissance et synthèse vocales, interruptions et continuité entre voix et texte : lot 3.
- Indexation documentaire, base de connaissances, recherche sémantique, wiki Markdown et accès MCP aux connaissances : lot 4.
- Simulation de planning et analyse des impacts sur les dépendances et les jalons : lot 5.
- Déclenchement automatique par calendrier ou messagerie et rattrapage après veille : lot 6.
- Chaîne de développement, worktrees, intégration et publication de binaires ; ACP reste une option à évaluer avec un couple client/agent compatible : lot 7.
- Connecteurs NAS et Drive, recherche Web, synchronisation entre postes et autres extensions : lot 8 ou décision ultérieure.
- Import complet ou synchronisation continue du Space, client Tauri et restauration des fenêtres natives : décisions ultérieures.

L’[infrastructure CI/CD locale](ci-cd-locale.md) vérifie le projet et déploie automatiquement les révisions admissibles en test. Sa réalisation est indépendante des fonctionnalités de pilotage logiciel du lot 7. Elle repose sur un [cluster Jenkins LTS dédié sous Docker Compose](../architecture/adr-002-jenkins-local.md) avec un contrôleur sans exécuteur et deux agents, réseaux et volumes propres.

## Acteurs / Utilisateurs

| Acteur | Responsabilité dans le MVP |
| --- | --- |
| Utilisateur | Choisit le projet, décrit le besoin, fournit des exemples, corrige ou refuse une proposition et autorise la publication. |
| Agent de modélisation | Examine le modèle accessible, propose les éléments à réutiliser, à modifier ou à créer et explique les conséquences sur les objets existants. |
| Agent de vérification | Confronte la proposition aux exemples de l’utilisateur et signale les incohérences en indiquant les éléments concernés. |
| Orchestrateur | Exécute les deux profils dans l’ordre, conserve leurs contributions et présente la décision attendue. |
| Passerelle et services du cockpit | Contrôlent les droits, les versions et les contraintes, appliquent les opérations autorisées et restituent leur résultat confirmé. |

## Fonctionnalités principales du MVP

### 1. Décrire un besoin et diriger les deux agents

L’utilisateur choisit un projet et fournit une demande et des exemples. Par exemple, « Je veux suivre mes candidatures et retrouver les entretiens de chacune ». Le premier agent propose les types, les propriétés et le lien entre eux. Le second examine la même révision. Si un exemple mentionne deux entretiens pour une candidature et que le modèle en autorise un seul, il indique la contradiction.

Le cockpit affiche le projet, l’étape en cours, les contributions attribuées à chaque profil et les points à résoudre. L’utilisateur peut demander une correction, faire vérifier la nouvelle révision ou abandonner. Une proposition abandonnée ou une vérification interrompue laisse la version active intacte. Aucune réponse d’agent ne vaut autorisation de publier.

### 2. Définir et publier le modèle

| Élément | Comportement attendu |
| --- | --- |
| Projet et contexte | Délimitent les données accessibles, le modèle utilisé et la position de travail. Une tâche d’exécution d’agent reste distincte d’un objet métier. |
| Type et propriété | Un type nommé regroupe des propriétés typées, facultatives ou obligatoires. Les choix autorisés et les contraintes sont explicites. |
| Relation | Désigne les types source et cible et le nombre de liens autorisés. Le logiciel refuse une cible inconnue, inaccessible ou incompatible. |
| Version | Identifie la définition complète, sa version de départ, les contributions des agents et la décision utilisateur. |
| Objet | Conserve un identifiant stable, son type, ses valeurs, ses liens et sa révision. |

Avant publication, le cockpit expose la définition proposée et les différences avec la version active. L’utilisateur valide une révision précise. Le serveur vérifie les droits, la version de départ, la cohérence des définitions et la validité des données. Une erreur désigne l’élément à corriger. Une proposition devenue obsolète doit être réexaminée avant publication.

### 3. Utiliser les données publiées

Le formulaire présente les propriétés, leurs valeurs admises et les liens accessibles. Une liste permet de filtrer les objets par valeur et de retrouver les objets liés. Les mêmes contrôles s’appliquent aux écritures lancées depuis une vue ou par un agent. Un refus identifie la saisie à corriger sans annoncer de succès. Après rechargement, les vues reflètent les valeurs enregistrées.

### 4. Faire évoluer un modèle déjà utilisé

L’utilisateur décrit le changement souhaité. Les agents présentent les objets concernés, les incompatibilités et les règles de migration proposées. Si un nouveau champ obligatoire manque sur des objets existants, l’utilisateur doit pouvoir fournir les valeurs avant de valider la migration.

La publication de la définition et la migration forment une seule opération. En cas d’échec, les vues, les objets et les liens restent utilisables dans la version précédente. Après correction et nouvelle validation, les vues utilisent la nouvelle définition et les identifiants sont conservés. Le journal permet de retrouver la décision et le résultat de chaque tentative.

### 5. Retrouver sa place

- Mémoriser par projet le brouillon, la position de travail et les éléments de contexte utiles à la reprise. Le sélecteur permet de revenir à un contexte déjà visité.
- En quittant X pour Carrière, puis en revenant à X, restaurer le brouillon et la position enregistrés. Cette restauration reste possible après fermeture du client et redémarrage des services, sans disponibilité d'un modèle.
- Ne pas déplacer le focus d'un projet à un autre sans action de l'utilisateur. La reprise des résultats de comparaison, de la sélection documentaire et des panneaux associés sera étendue au lot 2.

## Application du MVP au pilotage personnel

Les règles suivantes décrivent le comportement attendu pour ce modèle particulier. Le noyau fournit les types, liens, contraintes, vues et opérations nécessaires. Chaque story doit distinguer la capacité réutilisable du scénario qui la vérifie.

### Objets et cycle de vie

- Créer ou renseigner manuellement un projet, le retrouver et sélectionner son contexte. Une action possède un identifiant stable, un intitulé, un état et, le cas échéant, un projet principal ; son état reste distinct de celui de ses échéances.
- Saisir ou modifier une action et son échéance, puis consulter le résultat enregistré. Une action peut rester ouverte après le report de son échéance.
- Fermer une action lorsqu'elle est réalisée ou annulée et conserver le résultat ou le motif communiqué. Un résultat partiel peut clore le créneau tout en laissant une suite ouverte ; une action de suivi distincte reste liée à l'action initiale.
- Les données nécessaires aux premiers essais sont saisies manuellement ; aucune connexion au Space n'est présupposée.

### Revue écrite et vues

- **Aujourd'hui** affiche les engagements de la date locale choisie, avec un lien stable et une ligne par échéance, un libellé de statut lisible, le créneau, l'ordre et le contexte d'exécution lorsqu'ils sont connus. Un contexte absent est représenté par un tiret ; une couleur ne remplace pas le libellé.
- **En attente** présente les actions en attente, leur dépendance ou signal attendu et, s'il est renseigné, le moment de relance. La saisie et le suivi sont manuels au lot 1 : aucune écoute automatique n'est promise.
- Depuis une ligne, accéder à l'action et à son projet, enregistrer une décision de revue et constater l'état réellement confirmé. Une erreur laisse visibles les changements confirmés et ceux qui restent à reprendre.
- Conserver la date, le filtre, l'ordre et l'élément courant d'une revue pour pouvoir y revenir après un changement de contexte ou une interruption.

### Report, ordre et temps

- Une action et ses occurrences planifiées sont distinctes. Un report clôt l'occurrence d'origine avec le motif « reportée », crée ou retrouve une seule occurrence ouverte à la cible et relie les deux dans l'historique. Il ne crée pas une nouvelle action.
- Conserver la date locale, le fuseau et la précision fournie : journée, créneau souple tel que « soir », heure ou plage. Ne pas inventer d'heure exacte pour un créneau souple. Le fuseau de référence initial est `Europe/Paris` ; résoudre « aujourd'hui » et « demain » au moment de la demande, indépendamment de la date de la vue consultée.
- Conserver les contraintes d'ordre explicites, par exemple « après » ou « en dernier », sans les confondre avec une heure. Lorsqu'une autre action devient la dernière, libérer ce rang pour la précédente sans modifier son créneau. La dernière correction explicite appliquée à une action identifiable fait foi.
- Permettre le report de plusieurs actions, puis la correction d'une seule sans modifier les décisions déjà confirmées sur les autres. Si une date et un jour exprimés se contredisent, demander une clarification avant d'enregistrer.
- Si le travail est regroupé dans une autre action existante, ajouter uniquement les éléments manquants, clôturer l'entrée d'origine et conserver le lien avec la cible ; distinguer ce regroupement d'un simple report.
- Journaliser l'acteur, la date, l'objet, le changement et, lorsque pertinent, les valeurs avant et après ainsi que le motif. Une commande rejouée à l'identique ne doit pas produire un second report.

## Critères d'acceptation du MVP

### Recette de la plateforme

Les deux premiers tests reprennent les [critères de référence](../reference/specification-cockpit-local.md#exigences-et-critères-de-recette). La démonstration de la revue quotidienne seule ne suffit pas à valider le MVP.

| Réf. | Scénario et résultat vérifiable |
| --- | --- |
| MOD-01 | Choisir à la recette un domaine absent des modèles livrés. Faire proposer deux types liés avec une propriété obligatoire et vérifier la proposition par le second agent. Après validation, créer, relier et filtrer les objets dans les vues générées. Une saisie incomplète est refusée. Aucun changement de code ni redéploiement. |
| MOD-02 | Sur les objets de MOD-01, ajouter une propriété obligatoire. Provoquer une migration incomplète et constater que la version active et ses données restent intactes. Corriger, valider et retrouver identifiants, valeurs, liens et nouveau champ. Couper l’inférence, consulter les objets et en saisir un autre. |
| Vérification | Introduire une relation incompatible avec un exemple. Retrouver l’objection du second agent, demander une correction puis refuser la proposition. Vérifier les contributions, les révisions et l’absence de changement publié. |
| Droits et concurrence | Tenter une publication sans droit puis soumettre deux évolutions concurrentes de la même version. Seule la première évolution autorisée aboutit. Le refus et le conflit sont visibles et journalisés. |
| Indisponibilité | Interrompre l’inférence pendant la vérification. Le cockpit indique l’étape interrompue, conserve les données publiées et ne contacte aucun fournisseur distant. |

### Recette du pilotage personnel

1. **Revue du jour** : saisir des actions dans deux projets et ouvrir Aujourd'hui à la date locale ; chaque échéance apparaît une fois avec son statut lisible, son créneau, son ordre et son contexte ou un tiret.
2. **Report traçable** : reporter une action ouverte à demain soir. Le jour d'origine indique le report, le jour cible montre une seule occurrence ouverte de la même action, le créneau « soir » est conservé sans heure inventée et l'historique relie les occurrences. Rejouer la même commande ne crée pas de doublon.
3. **Reprise après interruption** : commencer un brouillon dans X, noter la position de revue, passer à Carrière, fermer le client et redémarrer Compose ; au retour dans X, retrouver le brouillon, la position, une seule action et sa nouvelle occurrence.
4. **Attente manuelle** : placer une action en attente avec une dépendance et une relance facultative ; la retrouver dans En attente et accéder au projet associé sans déclencher d'agent.
5. **État confirmé et incident** : en cas d'échec d'enregistrement, afficher ce qui a réellement été sauvegardé et permettre de reprendre sans annoncer une modification non confirmée.
6. **Autonomie locale** : sans Internet et sans modèle disponible, consulter les données locales autorisées, effectuer une revue écrite et restaurer le contexte enregistré.
7. **Correction et concurrence** : reporter plusieurs actions, corriger la cible de l'une d'elles et vérifier que les autres décisions restent enregistrées. Soumettre deux corrections fondées sur la même révision : une seule est appliquée, l'autre signale un conflit et le rejeu de la première retourne son résultat initial.

## Contraintes

- Interface publiée sur `localhost` ; données persistantes au redémarrage des conteneurs et identifiants stables dès le premier lot.
- Appliquer les droits à la consultation et à l'écriture. Les autorisations d'accès à une source, de synchronisation et de transmission à un service externe sont distinctes ; aucune sortie vers un modèle distant ne doit être implicite.
- Toute opération sur une ressource gérée passe par la passerelle logique. Elle vérifie identité, droits et version attendue ; les accès directs des agents aux ressources partagées sont interdits.
- Préserver les données en cas d'écritures concurrentes : une modification fondée sur une révision périmée signale le conflit au lieu d'écraser la révision courante. Prévoir l'idempotence des commandes et la vérification d'un effet externe à l'issue incertaine.
- Prévoir la sauvegarde et un essai de restauration de PostgreSQL, des dépôts et des livrables persistants concernés au fil des lots.
- Afficher uniquement les succès confirmés. Les sources et résultats de recherche héritent de leurs droits ; les contextes personnel et professionnel restent séparés.

## Architecture cible et choix techniques

### Existant et cible du lot 1

Le [build Gradle](../../build.gradle.kts) configure Java, Quarkus REST, Hibernate ORM, PostgreSQL, Flyway et OpenAPI. Le [client web](../../web/package.json) utilise React, TypeScript, Vite et TanStack Query avec génération du client API. Le dépôt possède déjà des ressources dédiées aux projets et aux actions. La cible exige que les opérations de modélisation et de saisie fonctionnent aussi pour un type inconnu à la compilation.

Docker Compose démarre Quarkus, qui sert le client compilé et l’API HTTP, et PostgreSQL sur volume persistant. Le contrat OpenAPI expose des opérations génériques sur les définitions et les objets. Le client TypeScript interprète les définitions publiées sans régénération par domaine. PostgreSQL conserve les définitions versionnées, les objets, les liens et le journal. Les migrations du modèle utilisateur sont distinctes des migrations Flyway du logiciel.

L’orchestrateur Quarkus sélectionne par identifiant les deux profils et leurs skills à révision fixe. La passerelle contrôle les accès et son adaptateur appelle Docker Model Runner pour le dialogue local dès le lot 1. Après préchargement, le parcours fonctionne sans Internet. Sans inférence, les propositions assistées sont indisponibles et les opérations sur les modèles publiés restent utilisables.

### Contrats d’architecture à préserver dès le lot 1

La [vue globale](../reference/specification-cockpit-local.md#vue-globale-de-larchitecture-proposée) décrit la cible. La [pile par composant](../reference/specification-cockpit-local.md#pile-technologique-par-brique) et la trajectoire ci-dessous déterminent quand chaque service devient nécessaire. Une frontière logique peut être un module de Quarkus tant que le lot ne demande pas un processus isolé.

**Profils et exécution.** À la création du projet, choisir un profil de conduite versionné dans Git. Il définit les étapes, les prérequis, les revues obligatoires ou consultatives et les décisions humaines. Pour le MVP, il enchaîne la proposition et la vérification d’un modèle avant la décision de publication. Les deux rôles peuvent partager un modèle local. Leurs profils doivent pouvoir changer de révision sans réécrire l’orchestrateur.

Le registre valide les manifestes YAML par JSON Schema. Chaque profil déclare capacités, schémas d’entrée et de sortie, outils, sources, skills, modèles, harnais et prérequis d’exécution. L’orchestrateur résout les versions Git des profils, règles, prompts et skills Markdown au début de l’étape. Le harnais charge uniquement la procédure retenue et les références demandées. Chaque tentative conserve le contexte autorisé, les versions résolues, les révisions d’entrée, les références lues et le résultat validé contre son schéma. Mettre à jour le dépôt pendant une étape puis la reprendre doit restituer les versions initiales.

**Accès et concurrence.** Quarkus REST valide les entrées avec Bean Validation et publie le contrat SmallRye OpenAPI. La passerelle authentifie l’acteur, résout les alias d’une même ressource vers une identité commune et contrôle projet, opération, droits et révision au moment de l’accès. Ces contrôles s’appliquent aussi aux appels internes, à la voix, aux outils MCP et à l’indexeur. Seul l’adaptateur mandaté détient les identifiants et montages nécessaires. Une panne de la passerelle bloque l’accès. Une lecture obtient une version stable identifiée ou attend la publication. Sur une cible modifiable hors du cockpit, employer une écriture conditionnelle ou un verrou natif quand disponible et signaler les limites de la garantie.

PostgreSQL stocke les identités et relations en tables relationnelles et les attributs extensibles en JSONB. Les données de coordination et de connaissances occupent des schémas distincts. Une transaction valide ensemble révision, résultat de commande et événement durable à publier (outbox). Pour plusieurs objets, acquérir les verrous dans un ordre stable. Une clé d’idempotence restitue le résultat initial au rejeu. Une commande concurrente périmée reçoit un conflit et la version courante. Une projection tardive ne peut remplacer une révision plus récente.

**Déploiement et exploitation.** Docker Desktop héberge les services Compose et gère Docker Model Runner. L’adaptateur Java Quarkus REST Client est seul autorisé à joindre les routes de dialogue puis d’embeddings. Mesurer en français la latence, la mémoire et le backend CPU ou GPU réellement utilisé, y compris sous charge simultanée. Le navigateur, le micro, les haut-parleurs, les fenêtres IDE et les notifications natives restent sur l’hôte. Isoler les réseaux et volumes des services de calcul, sans privilèges étendus ni socket Docker. Autoriser les sorties externes par adaptateur et par projet.

Dès le premier lot, corréler les journaux JSON Quarkus par tâche, étape et tentative dans le périmètre autorisé. Tester les règles et l’API avec JUnit et Quarkus Test, puis les parcours avec Playwright. Restaurer sur une installation vierge la sauvegarde PostgreSQL et les fichiers persistants concernés, y compris les dépôts et livrables. Contrôler les versions, les liens et la reprise du contexte. Étendre cet essai à chaque nouvelle source.

### Capacités à introduire au fil des lots

#### Lot 2 — Délégation durable et interface contextuelle

- L’orchestrateur Java persiste les transitions et la file dans PostgreSQL. L’affectation fixe le profil, le mode, le harnais, le modèle et les entrées. Un worker Quarkus compatible réclame la première commande admissible par ressource sous bail, avec rang attribué à l’admission et `SKIP LOCKED` pour répartir le travail indépendant. Distinguer profil absent, worker occupé et inférence indisponible. Le worker pilote une tentative dans un exécuteur isolé. Le harnais conduit la session avec les seuls outils autorisés.
- Avant un effet externe, enregistrer l’intention et la clé d’idempotence. Après perte de réponse, vérifier l’état cible avant de reprendre. Si l’effet reste incertain, afficher « à vérifier », suspendre les commandes dépendantes et laisser avancer les autres ressources. Conserver les étapes et résultats pour la reprise entre systèmes.
- Persister par contexte la version du document, le passage sélectionné, le brouillon, les panneaux épinglés et le dernier événement vu. La boîte de réception ouvre le résultat dans le projet d’origine. La carte rappelle la demande, les changements et la décision attendue. Un résultat en arrière-plan laisse le focus au projet actif.
- Diffuser la progression AG-UI par HTTP/SSE. Un événement personnalisé transporte la surface A2UI versionnée, corrélée au contexte, au fil et à l’exécution. Valider schéma, catalogue React et droits. Conserver la dernière vue valide si la description est incompatible. Une action HTTP référence surface, objet et révision. Après reconnexion, recharger l’état confirmé et ignorer les doublons. Tester ensemble les versions du SDK et du catalogue.
- Dès que plusieurs étapes sont actives, le graphe React Flow montre dépendances, branches parallèles, agents, état et décisions ouvertes. Suspendre une branche en attente d’une réponse humaine puis recharger le cockpit doit restituer ce point de reprise et la progression des autres branches.

#### Lot 3 — Continuité vocale

Le navigateur transmet l’audio par WebSocket au service Python FastAPI avec faster-whisper et Piper préchargés. Les commandes écrites et vocales partagent identifiants, autorisations, curseur et état confirmé. Interrompre la revue pour consulter un rapport, revenir à la même ligne puis corriger au clavier une seule des deux décisions dictées. Une référence ambiguë demande une précision. Pipecat reste une option pour la gestion des tours de parole.

#### Lot 4 — Connaissances, preuves et recherche

- Une assertion relie un sujet à une propriété ou une relation et à une valeur ou une cible. Conserver identifiant, révision, auteur, date, droits et passages sources. Distinguer proposition, hypothèse, fait et décision confirmés. Proposer, confirmer, corriger ou retirer selon les droits. Conserver les preuves contradictoires jusqu’à résolution. Plusieurs projets autorisés référencent la même fiche.
- Le connecteur Java NIO inventorie les dossiers Markdown choisis, montés en lecture seule. Le catalogue conserve source, objet, version, emplacement, droits et disponibilité. Découper les documents en passages citables. Les événements déclenchent un traitement incrémental après validation, complété par un inventaire périodique. Tracer les échecs d’extraction. Pour PDF et DOCX, utiliser un worker Python avec Docling et OCR si nécessaire.
- Dans **Connaissances**, parcourir projets, collections, dossiers, types et statuts. Partager entre HTTP et MCP les opérations `browse_knowledge`, `search_knowledge`, `read_passage` et `propose_fact`. Paginer et limiter les extraits. Chaque citation ouvre le passage identifié et signale tout changement de version.
- Combiner plein texte PostgreSQL et embeddings Docker Model Runner dans pgvector. Fusionner les classements autorisés et dédupliquer les passages. Tester identifiant rare et paraphrase parmi les cinq premiers résultats. Chaque entrée référence source, révision, passage et version du modèle d’embeddings. Avant de transmettre un extrait au modèle, relire la version, le statut et les droits en vigueur. Toute correction issue d’une réponse repasse par le service de connaissances. Reconstruire l’index depuis les originaux, notamment avant de changer de modèle. Les états, dates et décomptes viennent de requêtes structurées.
- Publier **Connaissances → Wiki** sous forme de fichiers Markdown UTF-8 avec accueil, sommaires, fiches à identifiant stable, preuves et liens entrants. Publier ensemble les pages et la recherche par titre, alias et contenu. Contrôler les droits à la lecture, y compris sur les suggestions, compteurs, extraits, liens et réponses vocales, même si l’indexeur ou le générateur est arrêté. Isoler les publications par périmètre de droits. Réserver les exports datés et révisés aux collections autorisées à la copie locale.

#### Lots 5 et 6 — Simulation et événements

Une simulation isole le scénario du planning enregistré. Afficher les effets sur dépendances et jalons en distinguant les durées inconnues. L’abandon préserve les vues jour et semaine. L’accord applique les changements ensemble après vérification des versions.

Au lot 6, associer une attente à un signal précis et à une règle autorisée. Le connecteur conserve un curseur de rattrapage après veille. Dédupliquer les événements avant de déclencher le worker. Une confirmation produit une préparation liée au message et une notification ouvrant le bon projet. Un signal ambigu conserve l’attente. Tester également une indisponibilité du connecteur et la reprise.

#### Lot 7 — Conduite de projet et livraison logicielle

- Pour une sélection par capacité, `chercher_agent` filtre les candidats selon politique du projet, entrées, sortie, outils et exécution possible avant classement. Un profil imposé reste prioritaire. La découverte ne lance rien. Les revues se dédupliquent par étape, règle et révision. Une revue obligatoire bloque la transition jusqu’à un rapport valide sur la révision soumise. Une recommandation consultative conserve preuves, justification, alternative et décision du responsable.
- Transmettre objectif, décisions, critères, espace de travail, branche, commit, tests et questions ouvertes. L’adaptateur Git crée un worktree hôte persistant par tâche parallèle et arbitre les métadonnées communes. Monter uniquement le répertoire alloué. Avant transfert du droit d’écriture, enregistrer un commit ou un point de reprise incluant les nouveaux fichiers. Préserver tout état incertain. Le service natif résout les chemins hôte et conteneur pour **Ouvrir dans mon IDE**. Observer en lecture seule ou suspendre l’agent avant édition.
- Évaluer ACP sur un couple client et harnais identifié. Vérifier progression, interruption effective, conservation des fichiers et reprise par session compatible ou dossier de transfert. Intégrer dans un espace dédié et tester le commit fusionné. Tout conflit ou test en échec suspend la publication. Construire avec la chaîne et la cible OS/architecture du profil. Conserver le binaire téléchargeable, son empreinte, le commit, le rapport et l’historique.

#### Lot 8 — Extensions sous contrôle des droits

- Ajouter séparément NAS via SMB/NFS puis Drive via OAuth, avec identités, racines autorisées, pagination et curseur de changements. Une déconnexion marque la source indisponible sans supprimer son inventaire. Une révocation connue retire immédiatement les résultats et preuves concernés. Avant réplication, définir partage par champ, caches, conflits et retraits. Vérifier la convergence après reconnexion entre deux bases distinctes.
- Les façades MCP Java utilisent Streamable HTTP entre services ou stdio pour un processus local. Exposer les ressources et les opérations `chercher_skill` et `lire_skill` à la révision retenue. À partir de `tools/list`, `chercher_outil` retourne cible logique autorisée, nom, schéma et exemple d’appel. Indiquer champ manquant, alternatives ou absence de candidat. À l’exécution via `tools/call`, revérifier droits, arguments et compatibilité. Résoudre à nouveau tout outil modifié ou retiré.
- Rejouer le même transfert avec deux harnais. Pour Codex, distinguer l’appel d’un outil local par le client MCP et le pilotage de Codex CLI par un adaptateur isolé du worker. Tester le périmètre des fichiers, le résultat et l’interruption. Un accès depuis le cloud exige une exposition authentifiée et révocable explicitement autorisée.
- Pour A2A, la passerelle vérifie la compétence, le protocole et l’authentification dans l’Agent Card. Elle conserve la correspondance entre tâche locale et tâche distante, la révision soumise, les demandes de précision et les résultats. Persister la tentative avant envoi, reprendre la même tâche après une précision et valider le rapport avant de notifier une seule fois par tentative. Appliquer le scénario de reprise du tableau ci-dessous.
- Si la recherche Web est activée, `search_web` distingue les résultats externes par titre, URL, extrait et date. Seule la requête explicitement autorisée sort du poste. Pour constituer une preuve, conserver la référence datée et le passage réellement consulté selon les droits. Une recherche interne infructueuse ne déclenche aucun appel externe.

### Trajectoire après le MVP

| Lot | Usage et capacités ajoutés | Passage représentatif |
| --- | --- | --- |
| 2 | Comparaison déléguée avec profil et skill versionnés, Docker Model Runner, file durable, worker, boîte de réception ; AG-UI et une carte A2UI. | Lancer sur X, passer à Carrière, rouvrir le client, retrouver le résultat lié à X et décider. |
| 3 | Micro navigateur, transcription et synthèse locales ; commandes métier du lot 1. | Dicter un report puis corriger la même action au clavier ; rejouer hors Internet après préchargement. |
| 4 | Dossier Markdown local, connecteur en lecture seule, faits versionnés, plein texte puis pgvector ; recherche et lecture par MCP ; wiki Markdown navigable avec recherche par titre et contenu. | Retrouver une décision par paraphrase, ouvrir sa preuve, vérifier sa version après correction et retrouver sa fiche dans le wiki. |
| 5 | Simulation de report et conséquences sur créneaux, dépendances, durées connues ou inconnues et jalons. | Abandonner ou accepter la simulation et vérifier le planning. |
| 6 | Un connecteur calendrier ou messagerie, règle ciblée, curseur et déduplication. | Livrer deux fois le même événement après veille et obtenir une seule préparation ; une réponse ambiguë maintient l'attente. |
| 7 | Chaîne de cadrage, spécification, réalisation et build, profils sélectionnés par capacité, espaces de travail hôtes isolés, intégration et binaire ; ACP à évaluer avec un couple client/agent compatible pour piloter une session de développement. | Résoudre un conflit, tester le commit intégré et exécuter le binaire sur la cible annoncée. |
| 8 | NAS puis Drive avec contrôle des droits, façades MCP, second harnais sur un même dossier de transfert et pilote de revue d'architecture via un service autonome A2A. L'adaptateur A2A Java de la passerelle Quarkus suit durablement les tâches dans PostgreSQL ; le service du pilote tourne en conteneur. Le contrat peut aussi référencer un service sur une machine autorisée. | Rejouer les parcours existants et vérifier droits et convergence avant tout partage entre postes. Pour A2A-01, lancer une revue de X, passer à Carrière et fermer le cockpit, puis le rouvrir, répondre depuis la notification de X et retrouver un seul rapport pour la révision soumise ; vérifier qu'une seule revue a démarré. Si la première réponse est perdue, rapprocher la tâche ou la laisser « à vérifier » et suspendre toute nouvelle soumission automatique. |

Les lots 3, 5 et 7 peuvent avancer indépendamment après le lot 2. Le mode A2A du lot 8 délègue à un service agent autonome via la passerelle ; il ne désigne ni l'exécution par un worker local du lot 2, ni ACP, qui concerne au lot 7 le pilotage d'une session de développement compatible. Les protocoles, garanties de concurrence, scénarios complets et critères détaillés restent décrits dans la référence.

## Traçabilité et conditions de livraison

Chaque story indique la capacité réutilisable, le lot, les composants concernés et les références applicables. Reprendre les [vérifications détaillées de la référence](../reference/specification-cockpit-local.md#exigences-et-critères-de-recette) comme critères d’acceptation et rattacher chaque résultat à la révision testée. Les lignes couvrant plusieurs lots distinguent le premier contrôle de l’essai complet. Une option reste conditionnelle à son activation.

| Lots | Exigences | Preuve attendue |
| --- | --- | --- |
| 1 | MOD-01, MOD-02 | Domaine inédit puis migration réussie après un échec sans perte. |
| 1 et 2 | CONC-01, CONC-02 | Une correction gagnante et un rejeu stable dès le lot 1. Au lot 2, bloquer A sans retarder B. |
| 1 puis 4 et 8 | GW-02, GW-01 | Refuser tout contournement, y compris par l’indexeur au lot 4. Au lot 8, arbitrer les routes MCP et NAS vers le même fichier. |
| 1 puis 4 | GPU-01 | Tracer le backend de dialogue, puis la dimension des embeddings hors Internet. Interdire l’accès direct du worker dès son introduction. |
| 1 à 4 puis 8 | LOCAL-02, LOCAL-01 | Signaler la panne sans repli distant. Au lot 4, retrouver une décision à la voix hors Internet, ouvrir sa citation et lancer une tâche locale. Répéter sur le LAN puis déconnecter le NAS. |
| 1 puis 2 | SKL-01 | Retrouver la procédure et les fichiers réellement lus au commit initial après reprise de la comparaison. |
| 1, 2 et 4 | CTX-01, EVT-01, UI-01, UI-02 | Restaurer le brouillon puis la sélection, la notification et une décision unique après reconnexion. Vérifier les documents et panneaux sans inférence. |
| 2 puis 7 | REC-01 | Interrompre entre effet et accusé de réception, puis vérifier l’absence de doublon sur l’action native. |
| 3 | VOX-01 | Retrouver la même échéance après interruption et correction écrite. |
| 4 | KB-01, KB-02, KB-03 | Relire une preuve depuis un autre agent, inverser les événements puis retirer la source avec indexeur arrêté. |
| 4 | WIKI-01, WIKI-02 | Renommer une fiche sans casser ses liens. Révoquer une preuve pendant un retard de publication puis reconstruire. |
| 4 | NAV-01, SRCH-01 | Comparer les références obtenues par le cockpit et deux clients MCP. Mesurer le classement sur terme exact et paraphrase. |
| 5 puis 6 | VIE-01, VIE-02 | Comparer abandon et acceptation du scénario puis rejouer un événement après veille. |
| 7 | AGT-02, PROF-01, PROF-02 | Sélection hors ligne, worker occupé et versions conservées. Rejouer une soumission, corriger le commit et distinguer avis et blocage. |
| 7 | DEV-01, DEV-03, DEV-02 | Vérifier deux worktrees isolés, reprise d’un fichier non commité après remplacement de l’exécuteur et exécution du binaire intégré. |
| 7 si compatible | ACP-01 | Observer et interrompre la session depuis le cockpit, puis reprendre. |
| 8 | AGT-01, A2A-01 | Changer de harnais avec les mêmes entrées. Vérifier séparément la reprise de la revue autonome sans double soumission. |
| 8 | MCP-01, MCP-02 | Découvrir sans exécuter, demander un argument absent et refuser une fiche devenue interdite. |
| 4 puis 8 | SRC-01, SRC-02 | Contrôler les versions sur disque, NAS et Drive, la coupure du NAS et le retrait du partage Drive jusque dans MCP. |
| 8 si activé | WEB-01, ACL-01 | Contrôler les sorties Web. Pour le partage entre postes, masquer titre, invités et notes d’un créneau professionnel jusque dans la réponse orale. |

### Scénarios du modèle de pilotage personnel

Le tableau répartit les [treize cas d’utilisation](../reference/specification-cockpit-local.md#cas-dutilisation-uml) par capacité. Les rattachements que la feuille de route ne date pas explicitement constituent des propositions de planification. Les exemples doivent pouvoir évoluer avec le modèle publié.

| Cas | Lots proposés | Vérification métier |
| --- | --- | --- |
| UC-01 | 1 puis 6 | Filtrer par date, période, état ou borne stricte. « Avant 19 h » exclut 19 h et « ce soir » sans heure connue. Comparer les vues jour, semaine, mois et trimestre. |
| UC-02 | 1 puis 3 | Avancer à la demande, conserver le curseur lors d’une demande de contexte et afficher le résultat de chaque décision groupée. |
| UC-03 | 1 | Clore le créneau sur résultat partiel et conserver une suite ouverte liée. |
| UC-04 | 1 puis 3 | Reporter deux actions liées à demain soir en conservant ordre et précision. Corriger la seconde, puis comparer vues ouvertes et rechargées. |
| UC-05 | 1 | Rejouer une revue du soir avec clôture, report et regroupement. Relire les motifs et le lien vers la cible sans doublon. |
| UC-06 | 1 puis 4 | Passer de l’incubation à la pause, à la reprise puis à la clôture. Retrouver contacts et références autorisés. |
| UC-07 | 4 | Attendre l’enregistrement demandé de la fiche avant clôture. Corriger une connaissance liée à deux projets et vérifier les droits sur chaque parcours. |
| UC-08 | 4 puis 6 | Distinguer résultats, intentions et hypothèses dans le bilan musical. Préparer la séance suivante à partir du compte rendu. |
| UC-09 | 6 | Créer et déplacer un rendez-vous, signaler un chevauchement avec une indisponibilité, lier les notes et vérifier la concordance avec l’agenda. |
| UC-10 | 6 | Définir rappel, récurrence et exception. Rejouer le même jour sans dupliquer l’occurrence. |
| UC-11 | 1 puis 2 | Restaurer le contexte puis présenter blocages et résultat attendu. Proposer une seule prochaine action réalisable et attendre le choix avant exécution. |
| UC-12 | 4 | Sur demande, consolider faits, décisions, engagements, hypothèses et questions ouvertes. Dédupliquer les éléments autorisés et signaler les contradictions. |
| UC-13 | 2 puis 6 | Retrouver le résultat depuis la notification du projet puis ouvrir l’échéance ou le rendez-vous depuis le rappel prévu. |

Pour la recette transversale des lots 1, 3 et 4, ouvrir **Aujourd’hui** en heure de Paris, interrompre la revue vocale, reprendre à l’écrit, archiver une recherche avant sa clôture et reporter deux actions liées. Simuler une écriture incertaine et vérifier l’état enregistré avant tout rejeu ou annonce de réussite.

## Hypothèses résiduelles

- Pour dimensionner les premières stories, les propriétés de base envisagées sont le texte, le nombre, la date, le choix et la référence. Le scénario de revue impose aussi de conserver fuseau, précision temporelle et ordre relatif.
- Pour le premier essai de migration, la saisie des valeurs manquantes avant publication suffit. Un langage général de transformation reste à évaluer selon les besoins rencontrés.
- Le modèle local de dialogue et ses besoins en mémoire sont à vérifier au lot 1. Les versions compatibles A2UI/AG-UI, la voix et les embeddings sont à tester aux lots 2 à 4. Le service A2A et sa reprise seront validés au lot 8.
- Le premier connecteur d'événements, l'IDE et la plateforme de compilation sont à choisir aux lots 6 et 7. Le partage entre postes, les caches hors ligne et les conflits de réplication sont à définir avant le lot 8.
