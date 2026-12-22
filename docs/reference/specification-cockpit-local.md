# Cockpit local et agent vocal — Spécification d’architecture

**Statut : spécification de référence.** Le cockpit est une plateforme locale de gestion et d’orchestration de plusieurs agents IA. Dès le lot 1 (MVP), ces agents aident l’utilisateur à définir et à faire évoluer ses données à partir de ses besoins. Le lot 2 ajoute la délégation en arrière-plan avec reprise et le lot 3 la continuité entre voix et écran. Java/Quarkus, Docker Compose, PostgreSQL/pgvector, Docker Model Runner, MCP, A2UI et AG-UI sont les choix retenus pour la cible. La feuille de route indique quand chaque capacité devient nécessaire.

**Du besoin au modèle de données.** L’utilisateur décrit ce qu’il veut suivre. Un agent examine les types existants et propose de les réutiliser, de les compléter ou d’en créer. Un second agent vérifie la proposition sur des exemples fournis par l’utilisateur et signale les incohérences. L’utilisateur peut corriger la proposition avant de la valider. Le cockpit conserve la contribution de chaque agent et la décision prise.

**Ce qui varie selon le besoin.** Le noyau gère les espaces de travail, les agents, leurs tâches d’exécution, les droits et les versions. Chaque modèle métier décrit ses propres types d’objets, propriétés typées, relations et contraintes. Les agents et l’interface utilisent la même version publiée pour consulter et modifier les données. Le cockpit en déduit les formulaires, les listes et les filtres. Un domaine exprimable avec ces capacités doit pouvoir être ajouté sans modifier le code applicatif ni redéployer le cockpit.

**Rôle des exemples.** La revue du jour et les treize cas d’utilisation de l’annexe servent à éprouver ces capacités au fil des lots. Les stories doivent identifier la capacité réutilisable à livrer et le scénario qui la vérifie. Par exemple, « Action » et « Échéance » sont deux types liés du modèle de pilotage personnel. Un projet de recrutement peut définir « Candidature » et « Entretien » sans les transformer en actions.

**Le cockpit doit permettre de quitter un projet pendant qu’un agent travaille, puis d’y revenir avec assez de contexte pour prendre la prochaine décision.** La voix, le texte et l’écran donnent accès aux mêmes projets, documents, actions et résultats. Le modèle adapte leur présentation. Le logiciel conserve leur identité, leur état et les droits associés.

**Du projet à son résultat.** Le profil de projet fixe les règles et les revues. Pour chaque étape, l’orchestrateur sélectionne un profil d’agent versionné et confie la tâche à un worker compatible. Le harnais conduit la session avec les skills et outils autorisés. La passerelle arbitre l’accès aux ressources partagées. Le cockpit conserve la révision des entrées, le livrable et la décision attendue pour permettre la reprise.

| Pour retrouver… | Section |
| --- | --- |
| Les services Docker, le poste natif et le GPU | [Vue globale de l’architecture](#vue-globale-de-larchitecture-proposée) |
| Les technologies à choisir pour chaque brique | [Pile technologique par brique](#pile-technologique-par-brique) |
| Les attentes et déclenchements du quotidien | [Pilotage personnel](#pilotage-personnel--de-la-revue-du-jour-à-la-reprise-sur-événement) |
| Le parcours logiciel, les worktrees et le harnais | [Du brainstorming au binaire](#projet-technique--du-brainstorming-au-binaire) |
| La découverte et l’affectation des agents | [Dépôt d’agents](#dépôt-dagents-et-modes-dexécution) |
| Les sources, la recherche et la concurrence | [Architecture des connaissances](#architecture-de-référence-pour-les-sources-et-la-recherche) |
| Les pages Markdown et leur recherche | [Wiki Markdown de connaissances](#wiki-markdown-de-connaissances) |
| Les livraisons successives et leurs tests | [Ordre de réalisation](#ordre-de-réalisation-recommandé) · [Critères de recette](#exigences-et-critères-de-recette) |

## Deux parcours qui doivent fonctionner ensemble

**Du projet X au plan de carrière.** Je sélectionne deux variantes dans le paragraphe « Authentification » d’une spécification et je demande une comparaison. Le cockpit conserve la version du document, ma sélection, mon brouillon, les panneaux ouverts et le dernier événement vu. Je passe à Carrière. Quand la comparaison arrive, la notification pointe sur le résultat de X et me laisse choisir le moment de revenir. Au retour, le paragraphe et le brouillon sont déjà là. Une carte rappelle ma demande, montre ce qui a changé et ouvre le comparatif sur la décision à prendre. Je peux relancer un travail et repartir. Le sélecteur conserve aussi l’historique des contextes.

**De la revue vocale au travail à l’écran.** Je demande les échéances du jour, puis « où en est la prérevue ? ». L’assistant ouvre le rapport autorisé, puis reprend la revue à la même ligne. Je peux dicter deux reports à demain soir, corriger le second par écrit et voir immédiatement le résultat enregistré. Le tableau visible indique date, créneau, contexte d’exécution, ordre et statut lisible. Une action reportée garde son identité et sa nouvelle occurrence. Le journal conserve le motif. Les règles détaillées, les treize cas d’utilisation et les scénarios de validation sont dans la [spécification de l’espace](https://chatgpt.com/space/page_afa9b207406c8191b298d8d3a501f99f).

## Vue globale de l’architecture proposée

```mermaid
flowchart TB
    subgraph HOST["Session utilisateur sur le poste"]
        UI["Navigateur ou client Tauri · micro et haut-parleurs"]
        N["Service natif · IDE, fenêtres et notifications"]
        WT["Dossier de tâche persistant · worktree pour le code"]
        IDE["IDE de l’utilisateur"]
    end
    subgraph D["Docker Desktop · services locaux"]
        API["Cockpit Quarkus · API, distribution du client React et orchestration"]
        W["Worker Quarkus · affectation et suivi de la tentative"]
        EX["Exécuteur isolé · harnais ou traitement documentaire"]
        GW["Passerelle HTTP et MCP · droits, versions et arbitrage"]
        FM["Façades de découverte et outils MCP locaux"]
        REG["Registre Git · profils de projet, agents et skills"]
        K["Service de connaissances et recherche hybride"]
        DB[("PostgreSQL et pgvector · faits, passages, files et journal")]
        IA["Adaptateur d’inférence mandaté"]
        V["Service vocal · faster-whisper et Piper"]
        F["Connecteur fichiers · racines autorisées"]
        E["Connecteurs optionnels · Drive, Web, modèle distant, calendrier ou messagerie"]
        T["Adaptateur Git et stockage des livrables · lot 7"]
        API <--> GW
        W <--> GW
        GW <--> T
        GW <-->|"A2A · lot 8"| REV["Service autonome de revue · pilote local"]
        GW <--> FM
        GW <--> REG
        GW <--> K
        K <--> DB
        K --> WIKI["Projection wiki · pages Markdown et index de pages"]
        GW <--> DB
        GW <--> IA
        GW <--> V
        W <-->|"Session via CLI, SDK ou ACP"| EX
        EX <-->|"Outils et inférence mandatés"| GW
        GW <--> F
        GW <-.-> E
    end
    IA <-->|"API locale"| DMR["Docker Model Runner · dialogue et embeddings"]
    DMR --> GPU["Calcul sur le poste · GPU compatible ou CPU"]
    UI <-->|"Actions HTTP et flux AG-UI avec surfaces A2UI"| API
    UI <-->|"Flux audio"| API
    GW <-->|"Actions de bureau autorisées"| N
    T -->|"Alloue et résout le chemin"| WT
    EX <-->|"Bind mount limité à cette tâche"| WT
    IDE <-->|"Observation ou édition après prise de main"| WT
    N -->|"Ouvrir"| IDE
    F <--> DISK["Dossiers locaux"]
    F <--> NAS["NAS existant · réseau local"]
    E <-.-> NET["Services distants autorisés · documents, recherche, modèles et événements"]
```

**Déploiement.** Point de départ proposé pour le cockpit : React/TypeScript sur localhost, backend Java/Quarkus en monolithe modulaire, API HTTP, événements SSE et workers indépendants sous Docker Compose. L’UI peut ensuite être embarquée dans Tauri pour les raccourcis globaux ou la barre système. Un petit service authentifié sur l’hôte ouvre un document à la bonne ligne ou émet une notification native. Il devient utile dès qu’une action demande l’accès à la session graphique. Les fichiers montés dans Docker suffisent pour un premier parcours documentaire. Docker Model Runner assure l’inférence locale via son API Docker Desktop. Une mise en veille suspend le calcul local.

**Voix.** Le volet vocal comprend reconnaissance, synthèse, dialogue et interruptions. Pipecat est une piste. La date de la vue, le fuseau Europe/Paris, le filtre et l’identifiant courant permettent de comprendre « ça », « la suivante » ou une autocorrection. Le système vérifie ce qu’il a réellement enregistré ou ouvert avant de l’annoncer. L’observation que le brainstorming vocal facilite certaines tâches peu exigeantes motive aussi un usage mains libres. Le pilotage du bureau et les dialogues pédagogiques du projet d’apprentissage ont leurs propres scénarios. [Fiche de l’assistant vocal](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#16e1557c-189d-4576-814c-c7523c67ada4) · [Retour d’expérience](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#49758931-ab8a-4f7a-b2d3-9f1d6f0b85fe)

### Pile technologique par brique

**Recommandation de mise en œuvre.** Privilégier Java et Quarkus en mode JVM pour les services métier. React/TypeScript porte l’interface et Python les traitements vocaux et documentaires. Le client TypeScript est généré à partir du contrat OpenAPI publié par Quarkus. Le lot 1 comporte deux services Compose, une application Quarkus qui sert le frontend compilé et l’API, et PostgreSQL sur volume persistant. La passerelle est dès ce lot un module obligatoire pour les accès métier. Un processus worker et des adaptateurs isolés s’ajoutent à mesure que le projet acquiert des tâches longues et des accès externes.

| Brique | Choix recommandé | Mise en service et responsabilité |
| --- | --- | --- |
| Cockpit web et état de reprise | React, TypeScript, Vite, TanStack Query | Lot 1. Vite compile le client. Les données métier et le dernier contexte confirmé sont persistés par l’API. |
| API et passerelle | Quarkus REST, Bean Validation, SmallRye OpenAPI | Lot 1. Décrire et valider les entrées, contrôler identité, projet, droits et révision côté serveur. Les connecteurs détiennent leurs propres identifiants. |
| Objets métier, faits et journal | PostgreSQL, JDBC, transactions Quarkus, migrations SQL Flyway | Lot 1. Tables relationnelles pour les objets stables et les liens, JSONB pour les attributs extensibles. Contraintes, transactions et outbox partagent la base. |
| Orchestrateur, file et workers | Machine à états en Java, tables de commandes et d’événements PostgreSQL, worker Quarkus distinct partageant les modules métier de l’API | Lot 1. Orchestration interactive dans Quarkus. Lot 2. File durable et worker distinct avec réclamation transactionnelle du premier travail admissible par ressource, baux, clés d’idempotence et reprises. `SKIP LOCKED` répartit le travail disponible selon le rang et les préconditions métier. |
| UI adaptative et workflow visible | Adaptateur AG-UI sur HTTP/SSE avec Quarkus REST, rendu A2UI dans un catalogue React, React Flow pour le graphe interactif | Carte de comparaison au lot 2, graphe quand plusieurs étapes sont actives. Épingler et tester ensemble les versions du SDK et du catalogue. |
| Modèles de dialogue et d’embeddings | Docker Model Runner, adaptateur Java via Quarkus REST Client pour ses routes de chat et d’embeddings | Dialogue et modélisation au lot 1, vecteurs au lot 4. Choisir les modèles après essais en français et mesure sur le GPU cible. |
| Agents, skills, prompts, règles et découverte | Git, manifestes YAML validés par JSON Schema, Agent Skills en Markdown, SDK Java MCP pour les façades développées ici | Profils et skills de modélisation et de vérification épinglés au lot 1. Utiliser les mêmes modules de registre pour la découverte ultérieure. Exposer les serveurs et façades via Streamable HTTP ou stdio selon le déploiement. |
| Voix | API média du navigateur, WebSocket pour l’audio, service Python FastAPI avec faster-whisper et Piper | Lot 3. Précharger les modèles français. Ajouter Pipecat si le dialogue continu, la gestion des tours et les interruptions le justifient. |
| Sources et extraction | Adaptateur fichiers Java NIO, montages Docker en lecture seule, worker Python avec Docling pour PDF/DOCX et OCR si nécessaire, API Drive pour le cloud | Markdown local au lot 4. Étendre au NAS par SMB/NFS et à Drive avec OAuth et curseur de changements au lot 8. |
| Recherche documentaire et Web | PostgreSQL FTS avec index GIN, pgvector et fusion des rangs en SQL ; SearXNG en option pour le Web | Recherche interne au lot 4. Revalider droits et révision avant restitution. Isoler la sortie Internet dans l’adaptateur Web du lot 8. |
| Wiki Markdown | Générateur déterministe Java, fichiers Markdown UTF-8, react-markdown pour la lecture, index de pages dans PostgreSQL FTS | Lot 4. Publier fichiers, liens entrants et index à la même révision. Ce choix réutilise la recherche et les droits du cockpit. |
| Planning, rappels, écoute et notifications | Calcul métier en Java avec `java.time`, PostgreSQL pour occurrences, abonnements et boîte de réception | Lots 5 et 6. Les simulations s’appuient sur les fuseaux et dépendances. Un worker déclenche les règles sur événements internes, webhook ou interrogation incrémentale. |
| Délégation à un service agent | Adaptateur A2A Java dans la passerelle Quarkus, suivi durable dans PostgreSQL | Lot 8. Piloter une revue d’architecture auprès d’un service en conteneur. Le même contrat permet de référencer un service sur une machine autorisée. |
| Git, exécuteurs, IDE et livraison | CLI Git, worktrees hôtes, bind mounts Docker, images de build par cible, répertoire persistant de livrables | Lot 7. CLI ou SDK du harnais, adaptateur ACP pour un couple compatible. Automatiser les builds avec la chaîne du projet. Conserver le commit et les résultats de tests. |
| Intégration native | Petit service Rust dans la session utilisateur, Tauri si un client desktop est retenu | À la première action native, par exemple ouvrir un worktree dans l’IDE. L’UI web suffit pour les premiers lots. |
| Exploitation et validation | Docker Compose, logs JSON Quarkus corrélés par tâche, JUnit et Quarkus Test pour les règles et l’API et Playwright pour les parcours | Dès le lot 1, vérifier le redémarrage et la restauration (dump PostgreSQL et copie des fichiers persistants). Tester ensuite chaque connecteur avec sa source réelle. |

### Répartition des composants dans Docker Desktop

| Composants | Emplacement proposé | Condition de déploiement |
| --- | --- | --- |
| Serveur de l’UI web, API, orchestrateur, passerelle HTTP/MCP, service de connaissances | Docker Compose | Le navigateur du poste affiche l’UI. Les modules métier peuvent partager un backend. |
| PostgreSQL, pgvector, recherche plein texte, file durable, journal | Un conteneur PostgreSQL avec pgvector et volume persistant | La file et le journal utilisent des tables. Les connexions à la base restent internes aux services mandatés. |
| Workers, extraction documentaire, OCR, indexeur, harnais maison et CLI utilisables sans interface graphique | Conteneurs de calcul | Les profils de projet peuvent partager les workers. Les exécutions utilisant du code de projet disposent d’un espace isolé et passent par la passerelle pour les ressources gérées. |
| Façades de découverte et serveurs MCP locaux | Conteneurs dédiés selon le domaine et les dépendances | Pour deux conteneurs distincts, utiliser MCP sur Streamable HTTP sur le réseau interne. Un serveur stdio peut être lancé comme sous-processus de son adaptateur. |
| Connecteurs disque, NAS, Drive et recherche Web | Conteneurs d’adaptateurs mandatés | Monter seulement les dossiers autorisés, en lecture seule pour l’indexation. Vérifier la visibilité du partage NAS depuis Docker Desktop. Drive et le fournisseur Web sont joints par API. |
| Inférence LLM et embeddings | Docker Model Runner géré par Docker Desktop | L’adaptateur appelle le runner avec un modèle approprié à chaque tâche. |
| Reconnaissance et synthèse vocales | Service vocal sous Compose | CPU par défaut, accès GPU ciblé à tester pour la transcription selon le matériel et le moteur. |
| Client Tauri, navigateur, micro, haut-parleurs, fenêtres IDE et notifications du bureau | Session utilisateur sur l’hôte | Le navigateur ou le client natif capture et restitue l’audio. Le service natif réalise les actions sur le bureau. Un CLI headless compatible peut exécuter des tâches en conteneur indépendamment de la fenêtre de l’IDE. |

**Socle Compose cible.** Démarrer le cockpit, la passerelle avec son module de connaissances et son adaptateur d’inférence, PostgreSQL/pgvector, le worker, la façade MCP, le connecteur fichiers et le service vocal. Activer Docker Model Runner dans Docker Desktop et précharger les références de modèles de dialogue et d’embeddings compatibles (par exemple avec `docker model pull <référence>`). Le runner gère leurs poids. Le service vocal conserve séparément ses modèles de transcription et de synthèse sur volume.

### Accès aux ressources de l’hôte et délégation de l’inférence

Depuis un conteneur sur Docker Desktop, configurer la base d’API de l’adaptateur sur `http://model-runner.docker.internal/engines/v1`. Utiliser `POST /chat/completions` pour le dialogue et `POST /embeddings` pour l’indexation et la recherche, avec la référence complète du modèle adapté. L’accès TCP depuis les processus de l’hôte est facultatif. Les agents appellent uniquement la passerelle. Restreindre les routes sortantes des workers et vérifier qu’ils ne peuvent joindre directement le nom spécial du runner. [API Docker Model Runner](https://docs.docker.com/ai/model-runner/api-reference/)

Le runner choisit un backend compatible avec le poste. Sur Mac Apple Silicon, l’accélération Metal du runner peut servir les conteneurs via HTTP. Sur Windows avec GPU NVIDIA, vérifier le backend WSL2, le pilote et la prise en charge du modèle. La disponibilité du GPU pour un service Compose est une capacité distincte : si faster-whisper bénéficie de CUDA, réserver le périphérique au seul service vocal (réservation Compose avec `capabilities: [gpu]` sur une plateforme compatible). Mesurer latence et mémoire pendant une transcription, une réponse et un lot d’indexation simultanés. Différer les lots si le dialogue devient trop lent. [Accès GPU de Docker Desktop](https://docs.docker.com/desktop/features/gpu/) · [Réservations GPU dans Compose](https://docs.docker.com/compose/how-tos/gpu-support/)

Pour les autres ressources, monter les seuls répertoires nécessaires dans le connecteur fichiers, en lecture seule pour l’indexation. Sous Docker Desktop, un adaptateur peut joindre un service hôte autorisé via `host.docker.internal` si ce service est accessible et authentifié. Le micro et les fenêtres restent accessibles par le client et le service natifs. Les workers fonctionnent sans privilèges étendus ni montage du socket Docker.

**Parcours de référence.** Le navigateur envoie la parole au cockpit. La passerelle fait transcrire l’audio localement. Le harnais demande une recherche, la passerelle fait encoder la question par le modèle d’embeddings local et le service de connaissances sélectionne les passages autorisés. Le modèle de dialogue reçoit les passages avec leurs références. Le service vocal restitue la réponse. L’indexeur utilise le même modèle et la même version d’embeddings que la recherche. Un changement de modèle prépare un nouvel index avant bascule.

**Réseaux et extensions.** Le connecteur documentaire détient les montages des sources indexées, dont le NAS. Pour le parcours logiciel, l’adaptateur Git gère séparément les dépôts et les worktrees. Chaque exécuteur reçoit uniquement l’espace alloué à sa tâche. L’interface est publiée sur localhost. Les workers et les services vocaux utilisent des réseaux internes. L’adaptateur d’inférence dispose de la route locale vers le runner. Le NAS reste accessible sur le LAN. Activer séparément les adaptateurs Drive, Web ou modèle distant selon les besoins et les droits du projet. Seuls les adaptateurs activés disposent de la sortie réseau correspondante. Une panne du modèle local laisse une tâche en attente ou affiche son indisponibilité. Toute utilisation d’un fournisseur distant exige le choix d’un mode autorisé.

### Services retenus et alternatives de migration

| Dépendance envisagée | Ce qui peut tourner dans Docker | Ce qui reste à prévoir |
| --- | --- | --- |
| API d’inférence ou d’embeddings | Docker Model Runner avec des poids compatibles, ou un backend de remplacement explicitement configuré. Le texte peut rester sur le poste, y compris pour l’indexation. | Précharger les modèles sur volume et tester qualité, mémoire, accès GPU et latence. Les modèles propriétaires accessibles uniquement par API restent hébergés chez leur fournisseur. |
| Voix en ligne | Transcription avec faster-whisper, synthèse avec Piper, orchestration avec Pipecat si utile. | Précharger les modèles et les voix. Le navigateur ou le client natif capture le micro et joue la réponse. |
| Outil ou serveur MCP distant | Héberger son implémentation si elle est distribuée et si ses dépendances et sa licence le permettent. | Un serveur MCP local qui délègue à une API SaaS reste dépendant de cette API. Les appels passent par la passerelle. |
| Agent de code | Codex CLI ou un harnais maison peuvent tourner dans un worker isolé. | L’autonomie hors ligne dépend du fournisseur de modèle et des outils configurés. L’intégration aux fenêtres Cursor, Air ou IntelliJ utilise le poste natif. |
| Recherche Web externe | SearXNG peut être auto-hébergé comme métamoteur. Pour un corpus délimité, le cockpit peut indexer les pages collectées et les rechercher localement. | SearXNG consulte des moteurs en amont et requiert Internet pour la recherche publique en direct. Les requêtes hors ligne portent sur les contenus déjà indexés. |
| Google Drive | Nextcloud auto-hébergé peut devenir la source de référence après migration des données. Une copie locale de fichiers Drive peut aussi alimenter un index selon les droits accordés. | Drive, ses documents natifs, identités et règles de partage restent gérés par Google tant que Drive est la source. Une migration exige de vérifier formats, liens et autorisations. |
| NAS et disques | Un service de fichiers tel que Samba peut tourner dans un conteneur et servir un volume persistant. | Monter un NAS existant laisse les originaux sur ce NAS. Rapatrier les originaux exige de les migrer sur un stockage local et d’en assurer les sauvegardes. |
| Bureau, IDE et périphériques | Un navigateur ou un bureau virtuel isolé peut être hébergé pour une tâche autonome. | Pour agir sur les fenêtres déjà ouvertes, le micro ou les notifications de la session utilisateur, conserver le navigateur ou le service natif sur l’hôte. |

**Validation hors ligne proposée.** Après avoir préchargé les modèles, couper l’accès Internet et rejouer le parcours vocal « retrouver une décision → ouvrir le passage cité → lancer une tâche locale ». Vérifier l’absence de repli vers une API distante et distinguer l’accès LAN au NAS de l’accès Internet.

## Pilotage personnel : de la revue du jour à la reprise sur événement

**Parcours.** Pendant la revue du matin, je demande « Qu’est-ce que je peux faire aujourd’hui pour mon projet Carrière ? ». Le cockpit retrouve l’objectif, les actions ouvertes et les créneaux disponibles. Je place « préparer l’entretien » en attente de la confirmation du rendez-vous, puis je passe à un autre projet. À réception de la confirmation, un agent retrouve le dossier, prépare les questions et me signale que le brouillon est prêt. En ouvrant la notification, je retrouve le projet, le message source et la décision à prendre. L’historique conserve ce qui a déclenché cette reprise.

**Vues de pilotage.** « Aujourd’hui » regroupe les rendez-vous fixes, les engagements du jour et les actions réalisables dans le contexte présent. « En attente » affiche pour chaque tâche la dépendance, le signal attendu et, s’il est prévu, le moment de relance. Les vues semaine, mois et trimestre relient actions et jalons aux objectifs. Pour « Que se passe-t-il si je reporte cette préparation à jeudi ? », le cockpit simule le déplacement et montre ses conséquences sur la disponibilité et les dépendances. Les durées inconnues restent visibles. Seule l’acceptation du scénario modifie le planning partagé par les vues voix et écran.

**Abonnements et déclenchement.** Un module de l’orchestrateur associe une règle activable à un projet, une source, une condition et un profil d’agent. Les signaux peuvent provenir d’une occurrence de rappel, d’un changement de calendrier, d’un message attendu ou d’un agent qui termine. Les connecteurs mandatés reçoivent les événements par abonnement quand la source le permet, sinon par vérification périodique avec curseur. L’écoute de notifications du bureau dépend des API et permissions de l’OS. Privilégier l’identifiant durable du message ou du rendez-vous pour retrouver la source et vérifier l’événement. Les entrées et notifications sortantes transitent par la passerelle, dans le périmètre personnel ou professionnel autorisé.

```mermaid
flowchart LR
    S["Calendrier, messagerie, rappel ou fin de tâche"] --> G["Passerelle et journal d’événements"]
    G --> R["Règle du projet et attente en cours"]
    R -->|"Correspondance confirmée"| Q["File durable et agent spécialisé"]
    R -->|"Signal ambigu"| C["Clarification dans le cockpit"]
    Q --> O["Brouillon ou mise à jour autorisée"]
    O --> N["Notification liée au projet et à sa prochaine action"]
```

Le moteur vérifie l’identité de l’événement, la tâche encore ouverte, la condition et les droits avant de planifier l’agent. Une réponse partielle conserve l’attente. Une règle peut autoriser la mise à jour de la tâche ou la préparation d’un brouillon. Une proposition de réorganisation reste identifiable comme telle. Le journal conserve la règle, l’événement, l’exécution et son résultat. La création de l’exécution et la déduplication par source, événement et règle se font dans la même transaction. Une notification produite par une règle porte son origine afin d’éviter qu’elle réactive la même chaîne.

**Disponibilité.** Le worker peut agir quand l’interface est fermée et que Docker tourne. Après la veille ou un arrêt, il relit les changements depuis le dernier curseur disponible, examine les rappels échus et écarte les actions devenues caduques. Si la source ne permet aucun rattrapage, le cockpit indique la période sans couverture. Recevoir un signal pendant l’arrêt du poste exige une source capable de le conserver ou un récepteur toujours allumé. Pour produire aussi le livrable pendant cet arrêt, le worker, ses données autorisées et son moteur d’inférence doivent être disponibles sur une machine active.

## Projet technique : du brainstorming au binaire

L’orchestrateur, les profils d’agents, les tâches durables, la passerelle et le service natif fournissent le socle. Le parcours logiciel demande trois capacités à implémenter : un adaptateur Git qui gère les répertoires de travail persistants, un exécuteur de tests et de compilation avec une chaîne d’outils adaptée à la cible, et un stockage persistant pour les binaires et rapports.

```mermaid
flowchart LR
    Q["Agent de cadrage · questions et réponses"] --> S["Agent de spécification · critères et commit de départ"]
    S --> A["Agent de réalisation · branche et worktree A"]
    S --> B["Agent de tests · branche et worktree B"]
    A --> R["Revue de chaque étape de réalisation · commit identifié"]
    R -->|"Correction demandée"| A
    R -->|"Étape validée"| I["Agent d’intégration · fusion et résolution des conflits"]
    B --> I
    I --> T["Exécuteur · tests et compilation du commit intégré"]
    T --> P["Cockpit · binaire pour la cible, rapport et commit"]
```

Le cadrage peut attendre une réponse humaine puis reprendre au même point. Les décisions utiles et les critères de recette accompagnent la spécification versionnée. Pour une succession d’agents, le cockpit transmet un identifiant d’espace de travail, la branche, le commit de référence, l’objectif de l’étape, les vérifications déjà faites et les questions ouvertes. L’adaptateur résout cet identifiant en chemin utilisable par le prochain exécuteur. Avant de passer le droit d’écriture, il enregistre les changements à transmettre dans un commit de travail ou un point de reprise explicite incluant les fichiers nouveaux utiles. Si l’état reste indéterminé, le cockpit conserve le répertoire et signale la reprise nécessaire.

**Travail parallèle et IDE.** L’adaptateur Git crée une branche et un worktree par tâche concurrente depuis un commit identifié. Les worktrees persistent après l’arrêt des conteneurs. Chaque agent reçoit uniquement son répertoire privé. Les opérations sur les métadonnées Git communes, les branches et la publication passent par l’adaptateur mandaté. Le cockpit affiche étape, agent, branche, commit, changements en cours et dernier test. « Ouvrir dans mon IDE » demande au service natif de résoudre le chemin hôte du worktree choisi. Pour observer une étape en cours, proposer une vue en lecture seule ou un instantané identifié. Pour éditer, l’utilisateur peut reprendre la main après suspension de l’agent ou ouvrir son propre worktree. L’adaptateur gère les différences de chemins entre hôte et conteneur.

**Intégration et livraison.** Fusionner sur un espace d’intégration dédié, puis exécuter les tests sur la révision combinée. En cas de conflit Git ou d’échec des vérifications sur la révision intégrée, le cockpit suspend la livraison. Une incompatibilité logique peut subsister après une fusion propre et demande des tests ou une revue ciblée. Le profil de projet précise la commande de build, les dépendances, la chaîne d’outils et la cible OS/architecture. Un worker Linux produisant un outil Windows doit disposer d’une chaîne de compilation croisée compatible ou déléguer à un exécuteur Windows mandaté. Publier le binaire après succès des vérifications, avec sa cible, le commit exact, le rapport et une empreinte d’intégrité. Le cockpit propose le téléchargement et conserve l’historique des versions. Préparer les images et dépendances en amont pour un build hors ligne.

### Un dossier de tâche visible sur le poste

Pour tout livrable à ouvrir dans une application externe, le cockpit alloue d’abord un dossier sur le disque de l’hôte. Docker le présente au processus d’exécution par un *bind mount*. Par exemple, le dossier Windows `C:\Cockpit\projets\outil-x\worktrees\export-csv` apparaît sous `/travail` dans le conteneur. Un fichier enregistré dans `/travail/src/export.ts` est donc visible à l’IDE dans le même worktree, y compris avant le commit. Pour une tâche documentaire, le dossier peut simplement contenir une spécification Markdown et ses annexes. Les volumes nommés restent adaptés aux données internes comme PostgreSQL.

Le service de lancement prépare le montage à la création du conteneur de tâche. Un worker durable peut coordonner des exécuteurs isolés dont chacun reçoit son dossier. Une tâche suivante peut reprendre ce dossier après libération du droit d’écriture. Le clic « Ouvrir dans mon IDE » transmet l’identifiant d’espace au service natif, qui résout le chemin hôte. Le cockpit conserve cette correspondance indépendamment de la durée de vie du conteneur. L’adaptateur Git gère côté hôte les références de worktree et le dépôt commun ; leur chemin peut être invalide dans le conteneur, où les opérations Git partagées passent par l’adaptateur.

Un montage en lecture seule côté Docker contraint uniquement les processus du conteneur. Une application native qui possède les droits d’écriture conserve la possibilité de modifier les fichiers. Le mode observation à garantie forte ouvre un instantané protégé côté hôte. Pour éditer pendant que l’agent travaille, ouvrir un worktree distinct ; pour reprendre exactement ses modifications en cours, suspendre l’agent, attendre son arrêt des écritures puis transférer la main sur ce worktree.

### Où intervient le harnais ?

L’orchestrateur choisit la tâche et le profil d’agent. Le worker réclame l’exécution. Son adaptateur de harnais démarre une session avec le dossier de tâche, les consignes, les skills et les outils autorisés. Le harnais pilote la boucle de travail : envoyer le contexte au modèle, traiter sa demande d’outil, reprendre avec le résultat, puis rendre le livrable et l’état final. Le modèle peut être servi par Docker Model Runner via la passerelle si le harnais accepte ce fournisseur. L’IDE peut observer les fichiers indépendamment du harnais qui les a écrits.

Deux modes d’intégration sont possibles. En mode automatisé, un harnais disposant d’une CLI ou d’un SDK compatible fonctionne dans l’exécuteur ; l’adaptateur traduit ses événements pour le cockpit. En mode interactif, l’utilisateur ouvre le worktree dans Cursor ou JetBrains Air et y lance l’agent du produit. Le cockpit consigne le passage de main et récupère la révision ou le livrable au retour. Pour promettre un pilotage automatique de ce produit, vérifier sur la version ciblée le lancement programmatique, le choix du dossier et du modèle, la remontée d’état et le confinement des outils. La seule ouverture du dossier permet l’inspection des fichiers.
 
### Option ACP pour piloter une session de développement

L’Agent Client Protocol (ACP) relie un client (éditeur ou adaptateur de worker) à un agent de code dont le harnais implémente le rôle agent, nativement ou via un adaptateur. Pour le lot 7, le worker peut lancer ce processus en stdio, négocier la version et les capacités, puis créer une session dans le worktree alloué (`/travail` côté conteneur). Le client soumet la demande, reçoit les événements observables du tour (messages, plan éventuel, activité des outils) et peut demander son annulation. Une demande de permission est soumise à la politique du projet via la passerelle. Les accès fichiers ou terminal délégués au client restent limités aux capacités accordées.

L’adaptateur rattache la session ACP à la tentative suivie par l’orchestrateur. Le backend traduit les événements utiles en AG-UI pour le cockpit. Le dossier monté reste la source des modifications visibles depuis l’IDE. Reprendre le dialogue depuis un autre client nécessite un mécanisme de reprise compatible et un transfert explicite du contrôle. À défaut, l’IDE ouvre le worktree et le prochain agent reçoit le dossier de transfert versionné. Vérifier séparément le rôle ACP proposé par chaque produit et version (client, agent ou adaptateur), le choix du modèle et la compatibilité des chemins hôte/conteneur. [Sessions ACP](https://agentclientprotocol.com/protocol/v1/session-setup) · [Échanges pendant un tour](https://agentclientprotocol.com/protocol/v1/prompt-turn)

**Contrat de reprise.** Le cockpit conserve l’identifiant métier de l’étape, celui de la tentative, le worktree et la révision de référence. Il associe un identifiant de session du harnais quand celui-ci en fournit un. Lors d’un changement de client, le worker vérifie la capacité de reprise et l’arrêt effectif des écritures avant tout transfert. Une annulation demandée, une fin de processus et une étape validée sont trois événements distincts. Si la session est perdue, l’étape reste reprenable à partir de ses fichiers et de son dernier point de reprise.

## Ce que chaque agent reçoit et transmet

Un projet peut comporter plusieurs contextes. Chaque profil d’agent décrit son rôle, ses consignes, les sources et outils autorisés, la configuration et les formats d’entrée et de sortie. Le relecteur d’une spécification reçoit la version sélectionnée, le glossaire et les décisions acceptées. Il rend des questions rattachées à des passages. Un second agent peut recevoir ces questions et rédiger une révision. Plusieurs profils partagent un modèle chargé en mémoire et s’activent à la demande. Les documents, connaissances, configurations ou résultats communs sont référencés et versionnés. Un résultat de X peut alimenter Carrière si son partage est autorisé.

Le harnais maison utilise un adaptateur de modèle pour appeler Docker Model Runner par la passerelle. Un adaptateur de harnais pilote une exécution dans Codex, un harnais maison ou généré pour le projet, ou une intégration compatible de JetBrains Air ou Cursor. Chaque adaptateur indique ce qu’il sait démarrer, observer, annuler, reprendre et configurer. Vérifier l’API, le SDK ou la CLI de la version visée. Le changement de moteur est fiable entre deux étapes grâce au dossier de transfert qui contient objectif, sources, livrables, décisions et questions ouvertes. La reprise d’un appel en vol dépend du moteur.

Le graphe du workflow montre les dépendances, les branches parallèles, l’étape active, les étapes connues et les points de décision encore ouverts. Un agent peut proposer la suite après lecture d’un résultat. La vue détaillée affiche entrées, harnais, modèle, actions observables, résultats partiels et interventions attendues selon les événements disponibles. Le worker journalise les tentatives et les livrables. Après une panne, il reprend les étapes rejouables et vérifie l’effet d’une action externe incertaine avant de recommencer.

### Profils de conduite par type de projet

À la création d’un projet, choisir un profil versionné dans le dépôt Git, par exemple « développement logiciel », « étude d’architecture » ou « pilotage personnel ». Le profil décrit les étapes, leurs livrables, les rôles, les événements déclencheurs, les conditions de passage et les paramètres modifiables par projet. Le cockpit affiche les règles effectives et conserve leur révision avec chaque exécution. Une migration de profil en cours de projet indique à partir de quelle étape la nouvelle version s’applique.

| Exemple de règle | Entrées et déclenchement | Effet attendu |
| --- | --- | --- |
| Revue de code obligatoire | À chaque soumission d’une étape d’implémentation, un agent relecteur reçoit le diff, le commit de référence, les critères de recette et les résultats des tests. | La revue porte sur le commit soumis. Les tests requis doivent réussir et les constats bloquants être résolus avant de valider l’étape. Une nouvelle révision déclenche une nouvelle revue. |
| Revue d’architecture | Lorsqu’une proposition d’architecture est prête ou qu’une décision structurante change, le relecteur reçoit exigences, diagrammes, hypothèses et contraintes. | Chaque constat indique un scénario concret (panne, concurrence ou montée en charge), sa conséquence, les éléments qui l’étayent et une amélioration avec son compromis. Les suggestions sont consultatives par défaut. Le profil peut réserver une décision explicite à un responsable. |
| Pilotage personnel | À la revue hebdomadaire, un agent examine les échéances et dépendances autorisées. | Il propose un réaménagement. L’accord de l’utilisateur déclenche l’écriture dans le planning. |

**Répartition des responsabilités.** Le skill versionné guide le raisonnement du relecteur. L’orchestrateur déclenche la revue et contrôle les transitions. La passerelle applique les droits et les contraintes de données à chaque appel. Un profil peut restreindre le périmètre hérité de l’espace. Le relecteur lit les livrables et écrit son rapport avec un rôle distinct de l’auteur. Une règle de projet ne peut étendre seule les droits accordés.

**Suivi et reprise.** Le rapport référence l’étape, la révision examinée, les preuves, le verdict et les remarques consultatives. L’orchestrateur déduplique les déclenchements par étape, règle et révision. Une panne du relecteur laisse l’étape en attente. Un désaccord persistant peut être soumis à l’utilisateur avec l’historique des corrections. Le cockpit affiche le motif du blocage et qui peut le résoudre. Les propositions d’étapes futures restent possibles dans les limites du profil actif.

### Dépôt d’agents et modes d’exécution

Le registre local indexe les profils d’agents publiés dans Git. Il peut partager le dépôt et le service MCP des skills. Un manifeste versionné (par exemple `agents/relecteur-code/agent.yaml`, convention du cockpit) décrit le rôle, ses capacités, les schémas d’entrée et de sortie, les skills référencés, les outils nécessaires, les harnais et modèles compatibles ainsi que les prérequis du worker. Les runtimes spécifiques peuvent référencer une image de worker approuvée par son digest. Les données du projet, secrets et sessions sont fournis séparément selon les droits de l’exécution.

1. **Découvrir.** À chaque étape, le profil de conduite peut imposer un agent précis ou demander une capacité comme « revue de code ». Un outil MCP applicatif `chercher_agent` retourne les candidats autorisés, leurs révisions et le motif de compatibilité. Le service filtre d’abord selon le rôle requis, les entrées disponibles, le livrable attendu et la politique du projet (par exemple hors ligne), puis classe les candidats selon l’intention. Un agent épinglé par une règle obligatoire garde la priorité.
2. **Affecter.** L’orchestrateur valide le choix et inscrit la tâche dans la file durable avec la révision Git de l’agent, les versions résolues des skills, le mode d’exécution et les références d’entrée. Pour le mode `worker`, la tâche précise le harnais et le modèle. Pour le mode `a2a`, elle référence le service autorisé et la capacité demandée. La découverte seule ne lance aucun traitement. Si aucun profil ne convient, le cockpit affiche le besoin non couvert. Si le profil convient mais que le worker requis est occupé, la tâche reste en attente.
3. **Exécuter en mode `worker`.** Un worker dont les capacités correspondent réclame la tâche, charge le paquet épinglé via la passerelle et démarre une session isolée du harnais. Il reçoit uniquement le contexte et les droits de l’étape. Un même worker peut héberger successivement plusieurs profils. Le résultat est validé selon le schéma de sortie et rattaché à l’étape, avec l’identité du profil et de la tentative. Une reprise conserve les versions enregistrées.

### Délégation A2A à un agent autonome

En mode `a2a`, le profil du registre désigne un service joignable et la compétence attendue. La passerelle consulte son *Agent Card* pour vérifier la compétence, le protocole et les modalités d’authentification annoncés. Le registre et la politique du projet déterminent les services autorisés et les données transmissibles. Pour le pilote, Docker Compose démarre le service de revue. A2A intervient une fois le service disponible. [Spécification A2A](https://a2a-protocol.org/latest/specification/)

1. **Confier la revue.** L’orchestrateur inscrit dans PostgreSQL le projet, l’étape, la tentative et la révision de la spécification avant l’envoi. La passerelle transmet l’objectif et le document autorisé, puis associe l’identifiant de tâche retourné par le service à la tentative locale. Les lectures complémentaires du wiki passent par les outils MCP avec les droits de l’étape.
2. **Demander une précision.** Le service pilote conserve la tâche pendant l’attente. Le cockpit enregistre la question dans la boîte de réception du projet. Depuis la notification, l’utilisateur retrouve la spécification et répond sur la même tâche. AG-UI relaie la progression et A2UI décrit la vue de question ou de rapport.
3. **Reprendre après coupure.** À la reconnexion, la passerelle consulte la tâche connue. Si la réponse au premier envoi a été perdue avant l’enregistrement de son identifiant, elle rapproche la tentative avec le service lorsque celui-ci le permet. Si le rapprochement est impossible, la tentative passe à « à vérifier » et toute nouvelle soumission automatique est suspendue.
4. **Remettre le rapport.** Le service assure l’exécution de la revue. Le cockpit valide le livrable, le rattache à la révision examinée et déduplique la notification de fin par tentative. L’orchestrateur applique ensuite la règle du projet qui autorise la poursuite du workflow.

**Progression.** Au lot 1, l’orchestrateur de l’application Quarkus enchaîne les deux profils de modélisation et de vérification par identifiant dans une session interactive, via la passerelle. Au lot 2, inscrire l’agent de comparaison dans le dépôt et le sélectionner par identifiant. Activer la découverte par capacité lorsque deux profils réels permettent de tester le choix, par exemple relecture de code et revue d’architecture au lot 7.

### Dépôt de skills, de prompts et de règles

Un dépôt Git local conserve des procédures portables au format ouvert **Agent Skills**. Chaque répertoire de skill contient un `SKILL.md` dont l’en-tête YAML fournit `name` et `description`. Des fichiers de référence, modèles et scripts peuvent l’accompagner. Le registre indexe les métadonnées des révisions approuvées. Le profil de projet précise les skills admissibles. Les règles obligatoires du projet sont résolues dès l’ouverture de l’étape ; la passerelle impose les permissions pour chaque action. Charger une procédure conserve les droits courants. [Spécification Agent Skills](https://agentskills.io/specification)

**Distribution via MCP.** Le registre peut démarrer comme module du serveur MCP existant derrière la passerelle. Il expose les documents par `resources/list` et `resources/read`, et les modèles de prompts paramétrables par `prompts/list` et `prompts/get`. Pour les harnais qui utilisent surtout les tools, exposer deux outils applicatifs découverts via `tools/list` et invoqués via `tools/call` :

- `chercher_skill(intention)` retourne une courte liste de noms, descriptions et références de révision autorisées pour cette étape.
- `lire_skill(référence, fichier?)` retourne le `SKILL.md` de la révision retenue ou une ressource précise de ce paquet. Le harnais ajoute le contenu au contexte de l’étape. Les scripts éventuels passent par une commande d’exécution distincte, en environnement isolé.

Le format du paquet et les primitives MCP sont standardisés. Les noms des deux outils et la politique d’activation appartiennent au cockpit. Un client compatible peut aussi matérialiser le paquet sélectionné dans son espace privé et utiliser son chargeur natif. L’adaptateur déclare ses capacités. Le journal conserve l’identifiant du skill, le commit et les ressources lues pour reprendre une étape avec les mêmes instructions après une mise à jour du dépôt. [Primitives serveur MCP](https://modelcontextprotocol.io/specification/2025-11-25/server)

**Comparaison.** Au lot 2, livrer un skill « comparer deux spécifications » et journaliser sa révision. Ajouter la recherche de skills dès qu’un second profil en a besoin. Une recherche par nom et description suffit pour le premier catalogue.

## Comment le cockpit retrouve sa place

Le modèle choisit dans un catalogue de composants autorisés : document annoté, diff, comparaison, formulaire, question, graphe ou carte de reprise. Le frontend valide la description et garde des repères stables pour la navigation, le focus et les éléments épinglés. La restauration du brouillon et de la sélection fonctionne même si le modèle est occupé. Une action proposée passe par les contrôles du backend. ACP reste une option pour les clients IDE et A2A pour les échanges entre agents. MCP expose les outils derrière la passerelle. [Client d’interfaces agentiques](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#8f5879b5-91ab-4e57-918e-ff64e3afbc37)

### Contrat de l’interface contextuelle : A2UI et AG-UI

**Décision.** Le client React (navigateur ou Tauri) intègre un moteur de rendu A2UI. L’API du cockpit intègre un adaptateur AG-UI qui traduit les événements de l’orchestrateur, quel que soit le harnais de l’agent. Ces deux modules s’intègrent aux services existants. Épingler les versions compatibles des deux protocoles et du catalogue au moment de l’implémentation. [A2UI](https://a2ui.org/) · [AG-UI](https://docs.ag-ui.com/)

1. **Composer la vue.** À partir de l’objectif courant, de la sélection, des événements depuis la dernière visite et des livrables autorisés, l’agent propose une surface A2UI. Chaque composant référence les données de son projet et les actions que le cockpit sait traiter. Le serveur valide schéma, catalogue et droits. Le client associe les composants à ses widgets locaux. Une description incompatible laisse la dernière vue valide disponible.
2. **Acheminer les mises à jour.** L’adaptateur publie par SSE le cycle de vie de l’exécution et ses changements d’état au format AG-UI. Pour cette intégration, un événement personnalisé AG-UI transporte les messages A2UI et leur version. Le cockpit associe chaque mise à jour au contexte, au fil, à l’exécution et à la surface. Une mise à jour reçue en arrière-plan alimente le bon projet sans déplacer le focus de l’utilisateur.
3. **Traiter une interaction.** Un clic sur « retenir la variante B » produit une action A2UI. Le client la transmet par HTTP avec les références de surface, d’objet et de révision. Le backend relaie la commande à la passerelle, qui vérifie les droits courants et la révision attendue avant exécution. Après enregistrement, l’adaptateur renvoie l’état confirmé via AG-UI. À la reconnexion, le client recharge l’état courant et ignore les événements déjà appliqués. La sélection, le brouillon et les panneaux épinglés restent restaurables depuis le contexte persistant.

Le stockage structuré fait foi pour les états, décomptes, échéances, décisions et versions. Les fichiers et dépôts conservent les originaux. Les projets référencent une même connaissance avec sa provenance. Un index vectoriel dérivé alimente la recherche sémantique du RAG et peut être reconstruit depuis ces sources. La recherche, les résumés, les journaux, les pièces jointes et les réponses prononcées héritent du périmètre autorisé. Chaque poste personnel ou professionnel garde sa base. Un créneau peut être partagé comme « indisponible » tandis que le titre, les invités et les notes restent sur le poste professionnel. Synchroniser une donnée et la transmettre à un modèle externe sont deux autorisations distinctes. [Base transversale](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#a54c0b86-d729-45ed-8214-36b574c87c33) · [Stockage local](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#7385f61b-7a98-41aa-87de-32ce6bdf22ba)

## Base de faits et recherche sémantique

**Exemple.** Pendant une recherche, l’utilisateur retient que le projet X doit pouvoir fonctionner hors ligne. Un agent propose de rattacher cette exigence à l’objet « Projet X », avec un lien vers le passage précis de la discussion. Une fois la décision confirmée, un autre agent peut la retrouver en demandant « que doit-on garantir quand la connexion tombe ? ». Le cockpit lui fournit la décision en vigueur et son extrait source. Si l’utilisateur précise ensuite que seule la revue quotidienne doit fonctionner hors ligne, cette correction devient la référence pour les réponses suivantes.

### Objets, faits et preuves

La base modélisée conserve des objets typés (projet, personne, document, décision), leurs propriétés et leurs relations. Chaque assertion associe un sujet, une propriété ou une relation, et une valeur ou un objet cible. Elle porte un identifiant stable, une révision, un statut, une provenance (recherche, document ou message et passage), une date, un auteur humain ou agent, et un périmètre d’accès. Une assertion peut concerner plusieurs projets et être étayée par plusieurs sources. La base distingue une proposition extraite, une hypothèse et un fait ou une décision confirmé. Une contradiction conserve les deux références jusqu’à sa résolution.

Le service de connaissances offre aux utilisateurs et agents les mêmes opérations métier selon leurs droits : proposer, confirmer, corriger, retirer, rechercher et consulter la provenance. Une correction indique la révision lue. Si un autre acteur l’a déjà modifiée, le service renvoie le conflit et la version courante. Une façade MCP peut rendre ces opérations découvrables par intention.

### Synchronisation entre la base modélisée et l’index vectoriel

1. **Enregistrer.** Le service écrit la nouvelle révision du fait et un événement d’indexation dans la même transaction. Une modification de source ou de droits déclenche aussi la mise à jour des entrées dérivées concernées.
2. **Indexer.** Un worker calcule les représentations vectorielles des faits et des passages sources autorisés. Chaque entrée référence son identifiant source, sa révision, le passage et la version du modèle d’embeddings. Le traitement supporte les reprises et les événements en double ou hors ordre. Un retrait invalide les anciennes entrées.
3. **Retrouver.** Une question en langage naturel lance la recherche dans le périmètre autorisé. Le service relit les objets candidats et vérifie leur version, leur statut et les droits en vigueur avant de transmettre les extraits citables au LLM. Les requêtes exactes sur les dates, relations ou états interrogent directement la base structurée.
4. **Corriger depuis une réponse.** Une correction utilisateur ou agent issue du RAG repasse par le service de connaissances. Elle produit une révision qui alimente à son tour l’index. Pendant le délai d’indexation, la consultation directe montre déjà la nouvelle version. Une ancienne version ou une source devenue inaccessible est exclue des résultats.

**Déploiement proposé.** PostgreSQL peut héberger les deux stockages logiques au démarrage : tables d’objets, de relations et d’assertions pour la modélisation, extension pgvector pour la recherche. Le service garde une interface stable si le volume justifie ensuite un moteur vectoriel dédié sous Docker. L’index doit pouvoir être reconstruit, notamment lors d’un changement de modèle d’embeddings.

## Architecture de référence pour les sources et la recherche

### Décision et compromis

Deux bases modifiables indépendamment obligeraient à arbitrer entre deux versions d’une décision après une panne. La séparation utile porte sur les responsabilités. **Le système de fichiers ou Drive fait foi pour le document et ses permissions. PostgreSQL fait foi pour les assertions, leur statut, les liens de preuve et l’historique du cockpit. Les index plein texte et vectoriel sont des projections reconstructibles.** Une discussion ou un fichier devient consultable dès son indexation, même si aucun fait n’en a encore été extrait. Une assertion proposée conserve ce statut jusqu’à sa confirmation selon les règles du projet.

Le service de connaissances offre un point d’accès commun. L’écriture du fait et de son événement dans une transaction suit le patron *transactional outbox*. Une panne du calcul d’embeddings retarde la recherche sémantique, tandis que les faits restent consultables par identifiant. Démarrer avec des tables relationnelles pour les objets et relations utiles, le plein texte PostgreSQL et pgvector. Un moteur de graphe devient pertinent si des parcours complexes mesurés le justifient. Un moteur de recherche séparé se justifie si le corpus, les temps de réponse ou le classement dépassent ce que permet cette première version. [Recherche plein texte PostgreSQL](https://www.postgresql.org/docs/current/textsearch.html) · [pgvector et recherche hybride](https://github.com/pgvector/pgvector#hybrid-search) · [Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html)

La façade de découverte d’outils répond à « avec quel outil agir ? ». La recherche documentaire répond à « quelle source étaye cette réponse ? ». Pour les opérations fréquentes, enregistrer dans le harnais les outils de connaissances exposés par la passerelle MCP économise un aller-retour et rend l’appel prévisible. Garder la façade pour les catalogues volumineux et les outils spécialisés. Les deux chemins invoquent le même service, avec l’identité de l’utilisateur, celle de l’agent et le contexte du projet.

### Passerelle obligatoire pour les échanges avec les systèmes

Toute lecture, écriture, recherche, exécution d’outil ou opération de synchronisation initiée par le cockpit passe par une **passerelle logique commune**. Le cockpit, le canal vocal, les harnais, les façades MCP et les workers d’indexation y soumettent leurs intentions. Les notifications entrantes et les résultats des connecteurs y sont rattachés au système source et à l’opération correspondante. Le journal et la file sont partagés entre les instances de la passerelle. Une instance PostgreSQL héberge les données de coordination et les connaissances dans des schémas distincts.

1. **Identifier l’opération.** La passerelle authentifie l’appelant et détermine les ressources réellement touchées à partir du registre des connecteurs. Une même ressource accessible par un chemin monté et par un outil MCP doit avoir la même clé de coordination. Une opération au périmètre incertain prend un verrou sur le dossier, la collection ou le système concerné. Le type d’accès tient compte des effets réels : lire un message en le marquant comme lu est une écriture.
2. **Arbitrer avant l’accès.** Les lectures d’une version stable peuvent partager un accès. Sur une ressource mutable sans instantané, une écriture attend les lecteurs actifs et les nouvelles lectures attendent sa publication. Une lecture paginée ou un calcul long utilise si possible un instantané identifié. Les écritures incompatibles sont exclusives. Une action fondée sur une lecture antérieure vérifie encore sa version au moment de publier. Les opérations sur plusieurs ressources déclarent toutes leurs clés et les acquièrent dans un ordre stable.
3. **Exécuter et rendre compte.** Seul l’adaptateur mandaté accède à la cible. La passerelle conserve l’identifiant de requête, l’acteur, la ressource, la révision, le résultat et l’état de reprise. Après un délai expiré ou un redémarrage, une écriture à l’issue inconnue garde sa ressource bloquée pour les accès incompatibles jusqu’à vérification. La passerelle peut continuer à servir les autres ressources et les instantanés explicitement identifiés.
4. **Rendre le chemin obligatoire.** Les identifiants Drive, montages NAS, accès aux bases et connexions aux outils restent dans les services mandatés. Les règles réseau et les montages des conteneurs limitent les agents aux entrées de la passerelle et à l’espace alloué à leur tâche (temporaire ou persistant selon le livrable). Un harnais de code travaille sur une copie isolée et soumet son changement pour publication conditionnelle. Un harnais dont les accès directs ne peuvent être confinés ne peut pas opérer sur une ressource gérée. Les appels internes nécessaires à la coordination et au stockage restent encapsulés dans la passerelle et ses services.

**Limite de la garantie.** Une édition manuelle dans Drive ou sur un NAS échappe à l’ordonnanceur du cockpit. Quand la cible le permet, l’adaptateur utilise une écriture conditionnelle atomique ou un verrou natif respecté par les autres auteurs. Si une cible partagée ne fournit aucune de ces garanties, comparer deux versions avant d’écrire laisse une fenêtre de concurrence. Dans ce cas, produire une copie ou une nouvelle version isolée pour rapprochement, ou réserver l’écriture à un unique auteur effectivement imposé par les permissions.

### Concurrence, files de commandes et transactions

**Cas de référence.** Deux agents lisent la révision 7 d’une décision. Le premier la corrige et produit la révision 8. Même si la seconde commande attend son tour, elle a été préparée sur la révision 7. Le service vérifie la révision attendue dans la transaction d’écriture et retourne un conflit avec la révision courante. L’agent peut alors relire la décision et proposer une correction adaptée. L’interface distingue une commande reçue, une modification validée et une réindexation terminée.

| Opération | Garantie proposée |
| --- | --- |
| Lecture, navigation, recherche | Lectures compatibles admises par la passerelle selon la version et les droits. Un calcul d’embedding lent laisse le cockpit disponible. |
| Correction courte d’un fait | Transaction PostgreSQL avec mise à jour conditionnelle sur l’identifiant et la révision attendue. La nouvelle révision, le résultat de la commande et l’événement d’indexation sont validés ensemble. Une clé d’idempotence permet de retrouver le résultat d’une commande rejouée à l’identique. |
| Suite de commandes dont l’ordre compte | File durable dans PostgreSQL, ordonnée par ressource métier, par exemple un document. Attribuer le rang à l’admission sous verrou de la ressource et ne réclamer que sa première commande non résolue. Des workers distincts traitent simultanément des ressources indépendantes. Conserver la révision attendue et revérifier les droits à l’exécution. |
| Règle impliquant plusieurs objets locaux | Modifier les objets dans une même transaction, par exemple pour déplacer une tâche entre deux listes ordonnées. Verrouiller les objets dans un ordre stable ou utiliser une transaction sérialisable avec reprise des conflits de sérialisation. |
| Indexation asynchrone | Consommer les événements après validation de la transaction métier. Publier chaque projection sous condition de version pour qu’un calcul tardif sur la révision 7 ne remplace jamais la révision 8. Les workers peuvent regrouper les versions intermédiaires lorsque seule la dernière projection est utile. |

**Frontière entre systèmes.** Une transaction distribuée à deux phases (2PC) nécessite un coordinateur et le support de la préparation puis de la validation par chaque participant. PostgreSQL et pgvector dans la même base partagent déjà les transactions locales. Google Drive, un partage de fichiers et un outil MCP générique n’offrent aucune garantie commune de participation au 2PC. De plus, un utilisateur peut modifier l’original hors du cockpit. Une file locale ne couvre que ses propres producteurs. Utiliser une précondition de version externe quand le connecteur la prend en charge et documenter la garantie plus faible dans les autres cas.

**Reprise d’un effet externe.** Pour un workflow en plusieurs systèmes, persister les étapes et leurs résultats (approche de type saga). Enregistrer l’intention avant l’appel, utiliser une clé d’idempotence côté cible si disponible et libérer la transaction SQL pendant l’appel distant. Si la réponse se perd après une action, vérifier son résultat auprès de la cible. Tant que l’effet reste incertain, suspendre les commandes qui en dépendent et afficher « à vérifier ». Une compensation est une action métier explicite, applicable si l’effet est réversible. L’expiration du bail d’un worker autorise la reprise du suivi, sans justifier à elle seule une deuxième exécution de l’action.

### Connecteurs et indexation incrémentale

| Source | Accès initial proposé | Détection et reprise |
| --- | --- | --- |
| Disque local | Répertoires explicitement choisis, montés en lecture seule dans le connecteur Docker. Le service natif peut ouvrir l’original sur demande. | Inventaire initial, notifications du système si fiables, puis rapprochement périodique. Identifier les versions par métadonnées et empreinte du contenu. |
| NAS | Monter le partage SMB ou NFS sur un hôte autorisé et exposer au connecteur les racines retenues. Mapper les identités ou restreindre le corpus à un groupe dont tous les membres ont accès. | Scan incrémental et inventaire périodique. Un partage indisponible conserve le dernier inventaire connu. Seul un parcours achevé ou un événement fiable établit une suppression. |
| Google Drive | API Drive avec OAuth et périmètre de lecture adapté. Conserver l’identifiant Drive, le compte ou Drive partagé et le lien d’ouverture. Télécharger les fichiers binaires et exporter les formats Google compatibles. | Capturer le jeton de changements avant l’inventaire initial, puis rejouer les changements. Persister le curseur après traitement durable des pages. Réconcilier aussi déplacements, suppressions et pertes d’accès. |

Les notifications accélèrent l’indexation. L’inventaire périodique répare les événements manqués. Pour Drive, gérer la pagination et les Drives partagés selon le périmètre du connecteur. [Suivre les changements Drive](https://developers.google.com/workspace/drive/api/guides/manage-changes) · [Téléchargement et export](https://developers.google.com/workspace/drive/api/guides/manage-downloads)

Chaque connecteur fournit une identité de source, un identifiant d’objet, une révision, un emplacement ouvrable, les droits et un état de disponibilité. Un déplacement conserve le lien lorsque la source expose une identité stable. Une empreinte identique permet de réutiliser un calcul d’embedding tout en conservant séparément les références et droits de chaque copie.

Le worker extrait le texte des formats pris en charge, par exemple Markdown, PDF et DOCX, signale les échecs ou le besoin d’OCR, puis découpe les documents par sections avec un repère de page ou de paragraphe. Il enregistre le texte, la révision, le repère et les versions de l’extracteur et du modèle d’embeddings. Il prépare les nouveaux passages avant d’activer la révision indexée. Un changement de modèle reconstruit un index distinct avant bascule. Les faits issus d’un passage modifié ou retiré conservent leur historique et passent en réexamen si leur preuve disparaît.

**Accès aux résultats.** Appliquer les permissions au catalogue, aux listes, aux compteurs, aux suggestions, aux extraits et à l’ouverture. Les droits d’un compte d’indexation peuvent dépasser ceux du demandeur. Lorsque la fraîcheur des permissions externes est incertaine, vérifier l’accès auprès de la source sous l’identité appropriée avant restitution. Si cette vérification est indispensable et que le NAS ou Drive est indisponible, signaler la situation et masquer le contenu concerné. Le fonctionnement hors ligne pour une collection exige une politique explicite de copie et de validité des droits.

### Navigation dans le cockpit et contrat commun pour les agents

L’entrée **Connaissances** permet de parcourir les collections par projet, source, dossier, type ou statut. Une fiche document présente sa version, sa disponibilité, ses passages et les faits qui la citent. Une fiche fait présente ses relations, son statut, son historique et ses preuves. Depuis un résultat, l’utilisateur peut ouvrir le passage cité ou l’original à son emplacement. Les liens reposent sur des identifiants stables et les listes sont paginées.

Le cockpit consomme une API HTTP décrite en OpenAPI. Un serveur MCP expose les mêmes opérations à Codex et aux autres harnais compatibles. Les noms ci-dessous sont les conventions du projet. Les clients MCP découvrent les outils avec `tools/list` et leurs schémas, puis les appellent avec `tools/call`. Pour les clients compatibles avec les ressources MCP, le service peut aussi exposer les fiches par URI et `resources/read`. [Spécification MCP](https://modelcontextprotocol.io/specification/) · [OpenAPI](https://spec.openapis.org/oas/latest.html)

| Opération | Résultat pour le cockpit ou l’agent |
| --- | --- |
| `browse_knowledge` | Collections, dossiers, objets ou relations autorisés, avec filtres et curseur de pagination. |
| `search_knowledge` | Passages classés, chacun avec identifiant, révision, titre, extrait, repère précis et lien vers la source. Limites de résultats et de longueur pour maîtriser le contexte du LLM. |
| `read_passage` | Texte du passage cité et contexte voisin sur demande. Si la révision a changé, indiquer l’écart et proposer la version courante. |
| `propose_fact` | Proposition d’assertion structurée avec ses preuves. La confirmation et la correction emploient leurs propres droits. |
| `search_web` | Résultats externes avec titre, URL, extrait et date de consultation, identifiés comme sources Web. |

### Wiki Markdown de connaissances

Depuis « Connaissances → Wiki », l’utilisateur peut ouvrir l’accueil, parcourir un domaine puis un projet, suivre un lien de décision jusqu’à sa preuve et revenir par les pages qui la citent. Par exemple, la fiche « Carrière » renvoie à la décision sur la date d’un entretien. La décision indique son statut, la date de révision et le passage autorisé du message source. Une hypothèse garde son libellé d’hypothèse.

**Fichiers.** Le service de connaissances produit un véritable arbre de fichiers UTF-8 : `index.md`, `projets/<id>.md`, `decisions/<id>.md` et les autres types publiés. Le titre reste lisible dans le document et les liens Markdown relatifs utilisent des identifiants stables, y compris après un renommage. Chaque fiche porte son identifiant et sa révision. Un moteur de rendu déterministe assemble faits, relations, liens entrants et références depuis les données autorisées. Le wiki reste disponible sans inférence. L’action « Corriger » du cockpit modifie la fiche métier par la passerelle, ce qui déclenche sa régénération. Le dossier généré est exclu des racines d’ingestion documentaire pour éviter les doublons.

**Recherche de pages.** La recherche locale propose des titres et alias à la saisie puis cherche dans le texte des pages publiées avec le plein texte PostgreSQL. Les filtres portent sur le projet, le type et le statut. Chaque résultat ouvre la page exacte avec son titre et un extrait. Les correspondances de titre exact sont prioritaires. La recherche hybride existante peut compléter ces résultats par sens. L’index de pages et les liens entrants respectent le même périmètre que les fichiers.

**Actualisation.** Après validation d’une modification, le worker consomme l’événement durable et régénère les fiches touchées, leurs voisines, les sommaires et les entrées de recherche. Il prépare une génération cohérente puis publie son manifeste avec la révision source traitée. Le cockpit sert les pages et résultats de cette même génération, affiche la dernière publication et signale une mise à jour en cours. Un retard du générateur laisse la fiche métier courante accessible. Après une panne, le worker reprend les événements ou reconstruit intégralement la projection.

**Périmètre et accès hors du cockpit.** La publication est isolée par périmètre de droits. À chaque consultation, le service contrôle les droits actuels sur toutes les sources utilisées. Une suppression ou révocation invalide aussitôt les pages, titres, extraits et liens affectés avant leur régénération. Un export sur le disque du poste est possible pour les collections autorisées à la copie locale. Il porte la date et la révision de l’instantané. Les copies déjà téléchargées suivent la politique hors ligne du projet.

### Moteur de recherche pour les LLM

**Corpus interne.** Utiliser une recherche hybride. Le plein texte retrouve précisément un nom de fichier ou un identifiant comme « ATL-26647 ». Les vecteurs retrouvent une formulation voisine comme « reprendre après une coupure ». Lancer les deux recherches dans le périmètre autorisé, fusionner leurs rangs (par exemple avec *Reciprocal Rank Fusion*), dédupliquer les passages et rendre une sélection courte et citable. Le modèle demande ensuite le passage détaillé si nécessaire. Pour une date, un décompte ou le statut courant, interroger les données structurées. Évaluer le classement sur des questions réelles avec passages attendus, en mesurant leur présence parmi les cinq premiers résultats, la précision des citations et le délai de réponse.

**Web externe.** Prévoir un adaptateur vers une API de recherche utilisable par un agent, par exemple Tavily Search, configurable par projet. La passerelle mandate le connecteur pour transmettre uniquement la requête autorisée à sortir du poste. SearXNG auto-hébergé et une API hébergée comme Tavily sont deux options de ce connecteur. L’utilisateur ou l’agent peut demander le Web explicitement. Une recherche interne infructueuse en contexte hors ligne renvoie un résultat vide. Les extraits Web servent à sélectionner les pages à lire. Pour conserver une preuve durable, enregistrer selon les droits la référence, la date et le passage effectivement consulté, puis proposer l’assertion correspondante. [API Tavily Search](https://docs.tavily.com/documentation/api-reference/endpoint/search)

## Découvrir un outil par son usage

Le cockpit doit pouvoir déployer plusieurs **façades de découverte MCP dans des conteneurs dédiés**. Une façade peut, par exemple, référencer les serveurs qui manipulent les documents, une autre ceux du développement. Le profil de l’agent détermine quelles façades son harnais peut interroger. Le modèle peut ainsi demander « quel outil me permet de comparer ces deux révisions ? » sans charger la description de tous les outils dans chaque conversation.

**Contrat proposé.** Chaque façade expose un outil applicatif nommé `chercher_outil`, appelable via la méthode MCP `tools/call`. Le modèle fournit son intention et les entrées dont il dispose. Le harnais associe la demande au contexte authentifié du projet. La façade recherche parmi les outils autorisés de ses serveurs enregistrés, dont elle obtient les descriptions et les schémas avec `tools/list`.

**Exemple de réponse de la façade.** Les noms ci-dessous illustrent le contrat. La cible désigne une cible logique résolue par la passerelle. Le champ `inputSchema` décrit les entrées exigées par l’outil sélectionné et `appel` donne un exemple rempli avec les références de la requête.

```json
{
  "cible": "documents-projet",
  "description": "Comparer deux révisions du même document",
  "inputSchema": {
    "type": "object",
    "properties": {
      "document": { "type": "string" },
      "avant": { "type": "string" },
      "apres": { "type": "string" }
    },
    "required": ["document", "avant", "apres"]
  },
  "appel": {
    "method": "tools/call",
    "params": {
      "name": "comparer_revisions",
      "arguments": { "document": "spec-auth", "avant": "v3", "apres": "v4" }
    }
  }
}
```

La découverte s’arrête à la remise de cette fiche. Si une révision manque, la façade indique le champ à renseigner. Si plusieurs outils répondent au besoin, elle retourne les candidats autorisés et le critère qui permet de choisir. Une recherche sans résultat le signale explicitement. Lorsque le modèle demande ensuite l’exécution, le harnais transmet la demande à la passerelle, qui résout la cible, vérifie droits, arguments et compatibilité des accès, puis délègue à son adaptateur. Si l’outil a changé ou disparu, le harnais demande une nouvelle résolution et rattache l’issue à l’étape du workflow.

## Brancher Codex dans les deux sens

**Codex appelle un outil du poste.** Codex CLI peut lancer un serveur MCP local en stdio, sans port réseau. Dans `~/.codex/config.toml`, une entrée telle que celle-ci permettrait à un script MCP d’exposer `exporter_pdf(document)` avec les droits de son processus. Dans le cockpit, ce script relaie l’appel à la passerelle. Les outils natifs de la CLI travaillent dans la copie isolée allouée au harnais.

```toml
[mcp_servers.bureau]
command = "python3"
args = ["/chemin/absolu/vers/bureau_mcp.py"]
```

**Un outil du poste appelle Codex.** Après installation et authentification (`codex login`), un programme peut passer une requête sur l’entrée standard de `codex exec --skip-git-repo-check --sandbox read-only -` et lire la réponse sur la sortie standard. Depuis le worker Quarkus, un adaptateur Java peut piloter ce même exécutable avec `ProcessBuilder` dans l’environnement du projet. En Python, `subprocess.run` accepte `input`, `capture_output`, `check`, `timeout` et `cwd` pour désigner le projet. Le mode lecture seule permet encore la lecture des fichiers accessibles. Pour conserver un fil TypeScript, utiliser `@openai/codex-sdk`. Pour un appel direct de texte à un modèle distant, l’API Responses utilise une clé et une facturation distincte de l’abonnement ChatGPT. [Codex en mode non interactif](https://developers.openai.com/codex/noninteractive/) · [SDK Codex](https://developers.openai.com/codex/sdk/) · [API Responses](https://platform.openai.com/docs/api-reference/responses)

**Depuis le cloud.** Le localhost du client distant désigne sa propre machine. Pour une app MCP distante compatible avec l’offre utilisée, une possibilité est un point d’accès HTTPS authentifié, relié au service local et limité aux opérations prévues. La faisabilité sur Windows et Android, l’accès depuis le LAN ou à distance, les droits et la révocation sont des pistes à vérifier. Le serveur MCP dynamique configurable pour des API REST et la détection d’une réponse Gmail attendue sont deux extensions déjà documentées. [Outillage du Space](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#951e2325-5a9c-40ec-999b-1dc9d5d952a1) · [Serveur MCP dynamique](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#5254126f-5f0e-4c50-b22f-c32b06f60b7e)

## Ordre de réalisation recommandé

Livrer chaque version sur un poste personnel avec deux projets réels, Carrière et le cockpit lui-même. Dès le premier lot, utiliser des identifiants stables, des données persistantes et une passerelle pour les accès aux ressources. Étendre cette passerelle au fil des connecteurs. Les usages et tests ci-dessous servent à décider si la version est prête à être adoptée.

| Version | Usage livré et périmètre technique | Test de passage |
| --- | --- | --- |
| 1. Modéliser un besoin et retrouver sa place | Deux agents locaux proposent et vérifient un modèle versionné. React affiche les vues issues du modèle publié. Quarkus et PostgreSQL conservent modèles, données et brouillons. Appliquer ce parcours aux engagements saisis depuis le Space, avec les vues Aujourd’hui et En attente. | Réussir MOD-01 et MOD-02 sur un domaine inédit. Pour la revue écrite, reporter une action, changer de projet, redémarrer Compose et retrouver le brouillon, une seule action et sa nouvelle occurrence. |
| 2. Déléguer puis revenir au résultat | Un profil de comparaison inscrit au registre et choisi par identifiant, Docker Model Runner, un skill épinglé, une file durable, un worker Quarkus, une boîte de réception. Introduire AG-UI pour la progression et A2UI pour une seule carte de résultat. | Comparer deux variantes sur X, passer à Carrière, fermer puis rouvrir l’UI et ouvrir la notification et décider depuis le comparatif de X. |
| 3. Faire la revue à la voix | Micro du navigateur, transcription et synthèse locales. Réutiliser les commandes de la version 1. | Dicter un report, interrompre la revue puis corriger au clavier la même tâche. Après préchargement des modèles, rejouer hors Internet. |
| 4. Retrouver la preuve d’une décision | Un dossier Markdown local, un connecteur en lecture seule, faits versionnés, recherche plein texte puis embeddings et pgvector. Exposer recherche et lecture par MCP et publier un premier wiki Markdown avec recherche par titre et contenu. | Retrouver une décision par paraphrase depuis le cockpit et un agent, ouvrir le passage cité, corriger la décision et vérifier la version restituée. |
| 5. Anticiper sa semaine | Simulation de report, créneaux, dépendances et durées connues ou inconnues. | Déplacer une préparation dans une simulation, voir le jalon touché, abandonner ou appliquer le scénario et vérifier le planning. |
| 6. Réagir à un événement | Un connecteur calendrier ou messagerie, une règle sur un identifiant précis, curseur de rattrapage et déduplication. Réutiliser le worker et la boîte de réception du lot 2. | Livrer deux fois une confirmation après une veille et obtenir un seul brouillon. Une réponse ambiguë maintient l’attente. |
| 7. Produire un outil depuis l’IDE | D’abord une chaîne de cadrage, spécification, réalisation et build sur une cible. Puis sélectionner les profils par capacité, monter deux worktrees hôtes dans leurs exécuteurs, intégrer et publier le binaire. Évaluer ACP avec un couple client/agent identifié. | Ouvrir la branche voulue dans l’IDE, résoudre un conflit, tester le commit fusionné puis exécuter son binaire sur le poste cible. |
| 8. Étendre les usages éprouvés | Livrer séparément le NAS puis Drive avec contrôle des droits, la découverte par façade MCP et un second harnais sur un même dossier de transfert. Piloter la revue d’architecture via A2A et valider sa reprise avec le scénario A2A-01. Ajouter la recherche Web par projet si utile. Pour une seconde machine, définir le partage par champ puis la synchronisation sélective. | Pour chaque extension, rejouer un parcours existant. Avant le passage à deux postes, vérifier la convergence hors ligne et l’absence de la note professionnelle dans la recherche personnelle. |
 
Les lots 3, 5 et 7 peuvent avancer indépendamment après le lot 2 selon l’usage dominant. Le parcours technique peut notamment passer juste après la première délégation si le binaire devient la priorité. L’import complet du Space, le client Tauri et la restauration des fenêtres natives pourront être décidés après observation des usages du client web. [Plan du harnais SDLC](https://chatgpt.com/space/page_5e56f5ed1f508191a6bee7f4ccd3bfbe#668f4179-7e63-4fe1-8102-8ee106dc2658)

### Décisions ouvertes et moment de les prendre

- **Lots 1 et 2 — identité et reprise.** Fixer la représentation persistante du contexte, de la tâche, de l’exécution et de la révision du livrable. Définir comment le client recharge l’état confirmé et retrouve le dernier événement vu après une déconnexion. Prévoir une sauvegarde et un essai de restauration de PostgreSQL, des dépôts et des livrables persistants.
- **Lots 1 à 4 — compatibilité et données.** Choisir et tester ensemble les versions du catalogue de composants, d’A2UI et d’AG-UI. Mesurer la mémoire et la latence du dialogue, de la transcription et des embeddings sur le poste cible. La configuration RTX 4090, i9 et 4 To est documentée pour le projet d’apprentissage connexe et reste à confirmer ici.
- **Lots 6 et 7 — intégrations.** Choisir le premier calendrier ou service de messagerie, ses capacités de rattrapage et le contenu visible dans les notifications. Pour le parcours logiciel, choisir l’IDE et la plateforme du binaire. Vérifier les rôles ACP du client et du harnais, la traduction des chemins hôte/conteneur et la possibilité de reprendre une session avec le même agent.
- **Lot 8 — frontières de réplication.** Distinguer la reprise du Space (import initial ou synchronisation continue), la recherche de documents externes et le partage sélectif entre postes. Définir les correspondances d’identifiants, les champs autorisés, la politique de cache hors ligne et le traitement des conflits ou retraits avant toute réplication réelle.


## Exigences et critères de recette

| Réf. | Comportement attendu | Vérification |
| --- | --- | --- |
| MOD-01 | Deux agents coopèrent sur un besoin inédit dès le MVP. | Choisir à la recette un domaine absent des modèles livrés. Faire proposer deux types liés et une propriété obligatoire, puis faire vérifier la proposition par le second agent. Après validation utilisateur, saisir et filtrer des objets liés dans les vues générées. Vérifier le refus d’une saisie incomplète. Aucun changement de code ni redéploiement. |
| MOD-02 | Le modèle évolue sans perte des données existantes. | Ajouter une propriété obligatoire aux objets de MOD-01. Vérifier qu’une migration incomplète laisse la version active intacte. Après correction et validation, retrouver les identifiants, les liens, les valeurs et le nouveau champ dans les vues. Couper l’inférence et vérifier que la consultation et la saisie restent possibles. |
| GPU-01 | Le runtime délègue dialogue et embeddings à Docker Model Runner. | Internet coupé et modèles préchargés, appeler les deux routes depuis l’adaptateur, vérifier la dimension des vecteurs et identifier le backend CPU ou GPU réellement utilisé dans les diagnostics du runner. Vérifier le refus du même accès direct depuis un worker. |
| LOCAL-01 | Le parcours vocal et documentaire fonctionne sans Internet après préparation. | Après les lots voix et connaissances, bloquer Internet et interroger à la voix une décision dans un dossier local. Au lot 8, répéter sur le NAS avec le LAN disponible. Dans les deux cas, ouvrir la citation puis lancer une tâche locale. Vérifier la révision, la réponse audio et l’absence de tentative vers un fournisseur externe. |
| LOCAL-02 | Une perte de service local ou du LAN est visible. | Arrêter l’inférence, vérifier l’état de la tâche et l’absence de repli cloud. Dans un essai distinct, déconnecter le NAS et vérifier que le cockpit garde l’inventaire et respecte les droits de lecture hors ligne. |
| CTX-01 | Le changement de contexte conserve la position et le brouillon. | Quitter X pendant une comparaison, fermer le client, le rouvrir dans Carrière et revenir au passage sélectionné de X. |
| EVT-01 | Le résultat reste rattaché à sa tâche et à sa version du document. | Recevoir la notification dans Carrière, poursuivre le travail, puis ouvrir le comparatif de X depuis la notification. |
| UI-01 | La restauration de la vue fonctionne lorsque le modèle est indisponible. | Couper l’inférence et retrouver le brouillon, les documents locaux autorisés et les éléments épinglés. |
| UI-02 | Une surface A2UI suit le bon contexte via AG-UI et ses actions mettent à jour le workflow. | Lancer une comparaison sur X, passer à Carrière puis recevoir le résultat. Revenir sur X, vérifier le comparatif et le brouillon, choisir B et reconnecter le client. Vérifier une décision enregistrée, le même état confirmé. Pendant l’attente initiale, vérifier que Carrière garde le focus. |
| VOX-01 | Une interruption conserve l’échéance en cours de revue. | Ouvrir un rapport à la voix, reprendre la revue et corriger la même action par écrit. |
| AGT-01 | Deux agents peuvent se transmettre un livrable versionné avec le contexte autorisé. | Changer de harnais entre deux étapes et retrouver les entrées, la version et le résultat dans le suivi. |
| AGT-02 | Une demande sélectionne un profil compatible et seule son affectation lance l’exécution. | Publier un relecteur local et un relecteur distant, demander une revue hors ligne et vérifier que seul le local est proposé. Occuper son worker, modifier le dépôt pendant l’attente, puis libérer le worker. Vérifier la révision exécutée, le commit relu et le rapport rattaché à l’étape. |
| SKL-01 | Une étape charge uniquement la procédure choisie et les références demandées. | Publier deux skills, rechercher une comparaison et vérifier le contexte reçu par l’agent. Mettre à jour le dépôt pendant la comparaison puis reprendre : le journal et les références lues doivent désigner le commit initial. |
| PROF-01 | Une revue obligatoire conditionne la validation de chaque étape concernée. | Soumettre deux fois le même commit, constater une seule revue, demander une correction puis soumettre le nouveau commit. Vérifier que seul un rapport valide sur la nouvelle révision permet de poursuivre. |
| PROF-02 | Une recommandation consultative conserve sa justification sans bloquer la suite. | Soumettre un schéma avec une hypothèse de disponibilité du NAS. Retrouver la conséquence d’une coupure et une alternative dans la revue, puis consigner la décision du responsable. |
| VIE-01 | Une projection reste réversible jusqu’au choix de l’utilisateur. | Simuler un report qui affecte un jalon, vérifier que les vues jour et semaine conservent le plan initial, puis accepter le scénario et vérifier leur convergence. |
| VIE-02 | Une attente déclenche une seule préparation utile. | Recevoir deux fois la confirmation du même rendez-vous après une veille. Vérifier une seule exécution, un brouillon lié au message et une notification ouvrant le bon projet. Rejouer avec un message ambigu et vérifier que l’attente reste ouverte. |
| DEV-01 | Le passage de relais et le travail en parallèle restent inspectables. | Depuis une spécification, lancer deux tâches sur deux worktrees, ouvrir les deux dans l’IDE, redémarrer un worker et vérifier la reprise de son répertoire et de son étape. |
| DEV-03 | Un processus natif peut ouvrir un fichier enregistré par un exécuteur et le retrouver après son remplacement. | Écrire un Markdown non commité dans le dossier monté, l’ouvrir depuis l’IDE par son chemin hôte, puis recréer l’exécuteur avec le même espace. Vérifier le contenu et l’absence d’accès aux worktrees voisins depuis cet exécuteur. |
| A2A-01 | Une revue déléguée reste rattachée à sa tâche et à son projet après reconnexion. | Lancer la revue de X, passer à Carrière et fermer le cockpit. Le rouvrir, répondre à la demande de précision depuis la notification de X, puis retrouver un seul rapport sur la révision soumise. Vérifier côté service qu’une seule revue a démarré. Simuler aussi la perte de la première réponse et vérifier le rapprochement ou l’état « à vérifier ». |
| ACP-01 | Une session de développement compatible est observable et interruptible depuis le cockpit. | Ouvrir une session dans le worktree alloué, observer une modification depuis l’IDE et la progression depuis le cockpit, demander l’annulation puis attendre la fin effective du tour. Vérifier les fichiers conservés et la reprise par session compatible ou par dossier de transfert. |
| DEV-02 | Le livrable correspond à la révision intégrée et à la plateforme annoncée. | Provoquer un conflit, vérifier la suspension de publication, le résoudre, relancer les tests puis télécharger le binaire et exécuter un test fonctionnel sur la cible. |
| ACL-01 | Chaque poste et chaque agent respectent les droits de la source. | Partager un créneau professionnel comme indisponible et vérifier la confidentialité de son titre dans le tableau, la recherche et la réponse orale du poste personnel. |
| REC-01 | Une reprise après panne vérifie un effet externe incertain. | Interrompre un worker après l’action native et avant son accusé de réception, puis vérifier que la reprise évite un doublon. |
| GW-01 | Deux routes vers une ressource partagent la même politique de concurrence. | Pendant une écriture MCP sur un fichier NAS, demander sa lecture via le cockpit et via l’indexeur. Vérifier que chacun reçoit une version complète identifiée ou attend la publication. |
| GW-02 | Une indisponibilité de la passerelle interdit les chemins de secours directs. | Couper la passerelle, demander au harnais et à l’indexeur de lire la source, puis vérifier qu’aucun des deux ne peut l’atteindre directement. |
| CONC-01 | Deux commandes sur une même version préservent la correction validée. | Soumettre deux corrections fondées sur la révision 7. Vérifier qu’une seule produit la révision 8, que l’autre signale un conflit et que le rejeu de la première retourne son résultat initial. |
| CONC-02 | Une file bloquée garde la dépendance locale à la ressource concernée. | Simuler une réponse perdue sur le document A. Vérifier que la commande dépendante attend la résolution et qu’une commande indépendante sur B aboutit. |
| MCP-01 | À partir d’une intention, la façade fournit une cible autorisée, le nom exact de l’outil, son schéma et la forme de l’appel. | Demander la comparaison de v3 et v4. Vérifier que la recherche seule ne lance aucune comparaison, puis exécuter l’appel retourné et retrouver le résultat dans l’étape. |
| MCP-02 | La découverte respecte le périmètre du projet et rend visibles les informations manquantes. | Retirer l’accès au serveur et vérifier que son outil disparaît des candidats et qu’une ancienne fiche ne permet plus l’appel. Avec un accès valide, omettre la seconde révision et vérifier que la façade la demande. |
| KB-01 | Une connaissance issue d’une discussion reste traçable et réutilisable entre agents autorisés. | Confirmer la décision de fonctionnement hors ligne, la retrouver par paraphrase depuis un autre agent et ouvrir le passage qui la justifie. |
| KB-02 | Une correction concurrente ou un événement rejoué préserve la dernière révision validée. | Faire modifier le même fait par deux acteurs, résoudre le conflit et rejouer les événements en ordre inverse. Vérifier la révision citée après indexation. |
| KB-03 | Une suppression ou révocation locale enregistrée prend effet même si l’indexeur est arrêté. | Retirer une source, interroger le RAG avant sa réindexation puis reconstruire l’index. Vérifier que son contenu reste absent des réponses. |
| SRC-01 | Les trois connecteurs alimentent un catalogue versionné. | Indexer un Markdown local, un PDF sur NAS et un document Google. Modifier chacun et vérifier le passage cité. Déconnecter le NAS pendant un inventaire et vérifier qu’aucune suppression massive n’est enregistrée. |
| SRC-02 | Une perte d’accès externe couvre le parcours complet. | Révoquer un partage Drive et vérifier que le fichier, ses extraits et les preuves restreintes disparaissent du parcours et des réponses MCP pour cet utilisateur. |
| WIKI-01 | Le wiki publie une vue navigable et recherchable d’une même révision. | Depuis l’accueil, rejoindre une décision via son projet, puis la retrouver par titre et par un mot de son contenu. Renommer et corriger la décision. Après publication, vérifier que le lien initial ouvre la nouvelle fiche et que recherche et liens entrants sont à jour. |
| WIKI-02 | Une révocation protège aussi les pages dérivées pendant un retard de génération. | Arrêter le générateur, révoquer une preuve et vérifier que son titre, son texte et ses liens ne sont plus servis au lecteur concerné. Reconstruire le wiki puis vérifier la navigation autorisée. |
| NAV-01 | Le cockpit et deux agents retrouvent la même preuve à droits égaux. | Parcourir projet → fait → passage dans l’UI, puis relire son identifiant et sa révision depuis deux clients MCP. |
| SRCH-01 | La recherche interne couvre les termes exacts et les paraphrases. | Chercher un identifiant rare puis paraphraser une décision connue. Vérifier la révision et le passage de référence dans les cinq premiers résultats de chaque recherche. |
| WEB-01 | L’origine des résultats et les sorties réseau sont contrôlables. | Vérifier qu’une requête interne sans résultat en mode hors ligne ne contacte aucun fournisseur, puis exécuter une recherche Web autorisée et ouvrir l’URL citée. |

## Annexe fonctionnelle — Pilotage personnel et stratégique

Les observations datées décrivent le fonctionnement du Space existant. Les treize cas d’utilisation servent de scénarios de recette pour un exemple de modèle métier, celui du pilotage personnel. Les objets et règles de cette annexe s’appliquent à ce modèle uniquement. Le diagramme principal et la feuille de route fixent les choix techniques et l’ordre de livraison.

Ce dossier rassemble la spécification de l’espace de travail personnel, son pilotage par la voix et par une interface agentique, la base de connaissances transversale et l’hébergement local des LLM et des services agentiques. Il couvre aussi la gestion du calendrier, les notifications et les futurs connecteurs externes. Il prolonge l’inventaire des 30 novembre, 1ᵉʳ et 2 décembre 2026 avec les usages relevés les 3 et 4 décembre. La revue quotidienne, les reports ordonnés et le passage d’une recherche à une action liée guident le premier scénario à détailler.

### Périmètre et références

Le système cible doit permettre de retrouver l’état d’un engagement, d’agir sur cet engagement et de capitaliser le résultat depuis le texte, la voix ou une interface. Le cockpit reste le point d’entrée pour les actions et échéances. Les objectifs et le portefeuille décrivent ce que poursuivent les projets. La base conserve les fiches et les sources. Le journal enregistre les résultats et décisions. L’assistant vocal local est un volet du projet commun. Il donne accès aux mêmes actions, échéances, rendez-vous et connaissances que les autres interfaces.

[Accueil du Space](https://chatgpt.com/space/page_6b0af885eb5c8191a98c8dc3e54002cf) · [Cockpit](https://chatgpt.com/space/page_b032da1049148191a5dedf0fdda7edb9) · [Objectifs et projets](https://chatgpt.com/space/page_c1e89955a9008191b59b4a9c00da60a1) · [Guide des commandes](https://chatgpt.com/space/page_f4043945f25c8191a80315660809774e) · [Journal et bilans](https://chatgpt.com/space/page_9b5ce61763c08191939fabfa7cfde054)

[Base de connaissances transversale](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#a54c0b86-d729-45ed-8214-36b574c87c33) · [Assistant vocal local](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#16e1557c-189d-4576-814c-c7523c67ada4) · [Client d’interfaces agentiques](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#8f5879b5-91ab-4e57-918e-ff64e3afbc37) · [Outillage du Space](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#951e2325-5a9c-40ec-999b-1dc9d5d952a1) · [Piste de stockage local](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#7385f61b-7a98-41aa-87de-32ce6bdf22ba)

**Développement logiciel dans la plateforme de pilotage.** Le harnais SDLC apporte les agents qui travaillent sur les dépôts, lancent les tests et produisent des rapports. Le cockpit suit l’action, le projet et son résultat. Par exemple, pendant la revue du jour, demander à la voix « où en est la prérevue ? » doit permettre de retrouver la dernière exécution autorisée, d’ouvrir son rapport à l’écran, puis de reprendre la revue à la même échéance. Chaque poste applique ses règles de visibilité au tableau, au rapport et à la réponse prononcée. [Architecture du module de développement et partage entre postes](https://chatgpt.com/space/page_5e56f5ed1f508191a6bee7f4ccd3bfbe#668f4179-7e63-4fe1-8102-8ee106dc2658)

### Évolution de l’usage les 3 et 4 décembre 2026

L’espace sert désormais à piloter la journée au fil d’une conversation, depuis la revue des échéances jusqu’à la conservation du résultat. Les éléments du 4 décembre accessibles au moment de la mise à jour concernent surtout l’organisation de la journée et la reprise de cette spécification. Les statuts d’exécution s’appuient sur les résultats confirmés.

| Usage observé | Conséquence pour la spécification |
| --- | --- |
| **Consulter un tableau pendant une revue vocale.** L’utilisateur a demandé un tableau visible, avec une ligne par échéance, puis des repères colorés pour distinguer l’état de chacune. Il a signalé qu’il ne voyait rien quand le tableau était seulement annoncé dans la conversation. | Afficher ou fournir un lien direct vers la vue demandée et indiquer la date qu’elle couvre. Conserver un libellé de statut lisible avec chaque couleur. Traiter l’ouverture à l’écran et l’enregistrement de la vue comme deux résultats distincts. [Tableau du jeudi 3 décembre](https://chatgpt.com/space/page_3d3ac0d822cc8191996734e75a1c2a60#7e821c23-446f-451e-88d4-e5dd9dc70216) |
| **Réviser plusieurs engagements d’un même coup, puis affiner.** Un même échange a déplacé des sujets de travail et personnels, fixé la préparation du Show and Tell en première tâche du matin et placé les deux suivis ATL après la présentation. Le soir, Dorico est devenu la dernière tâche et la séance de musique ainsi que les deux tâches de Noël ont été reportées à vendredi soir. | Combiner clôture, création, report et réordonnancement dans une même demande. Préserver les créneaux comme « le soir », les dépendances comme « après le Show and Tell » et les étapes successives comme « finaliser la liste avant de commander ». Une nouvelle dernière tâche libère le rang « dernière » de l’ancienne. [Vue quotidienne](https://chatgpt.com/space/page_6b0af885eb5c8191a98c8dc3e54002cf#e445fa04-3e08-4bb0-bace-600d34380dd6) · [Échéance Dorico](https://chatgpt.com/space/page_b032da1049148191a5dedf0fdda7edb9#c2c1fa71-7403-4044-84e3-8f13c6ec0f61) |
| **Consigner un résultat puis ouvrir un suivi.** La recherche d’un hôtel a été clôturée au moment de la réservation, tandis que la vérification de son activation est restée ouverte. Le partage de la spécification Banking Cloud et sa simplification pour le hackathon ont également été suivis comme deux actions. | Distinguer une action accomplie, une information incertaine et la prochaine vérification. Créer une suite liée et la laisser ouverte jusqu’à son propre résultat. [Suivi Devoxx](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#12030738-71b8-47fe-ac60-635db977c947) · [Version simplifiée pour le hackathon](https://chatgpt.com/space/page_b032da1049148191a5dedf0fdda7edb9#b2f9c204-e9b2-4781-99a7-753a33180f02) |
| **Transformer une recherche ou une réflexion en travail réutilisable.** La recherche sur l’oud a produit une fiche sourcée, puis une échéance de transcription dans Dorico avec des passages concrets. Le retour sur le brainstorming vocal a aussi été archivé et repris dans les notes d’un rendez-vous. | Lier les actions et les préparations de rendez-vous à la fiche source. Donner à une observation personnelle, à une hypothèse et à une information vérifiée des statuts distincts. La clôture d’une recherche à archiver intervient après l’enregistrement de la fiche. Conserver les droits de la source dans les vues et références. [Fiche des morceaux pour l’oud](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#ea550021-5525-4255-b64b-602e5c63b8f0) · [Retour sur le brainstorming vocal](https://chatgpt.com/space/page_0da9a9ee364c81919a14c8e92729c2b9#49758931-ab8a-4f7a-b2d3-9f1d6f0b85fe) |
| **Reprendre après un changement de canal.** Des demandes vocales ont été complétées ensuite par écrit, notamment pour corriger le statut ou la place d’une tâche. Le 4 décembre, la demande de mise à jour de la spécification s’accompagne de la clôture du travail du jour et d’un nouveau créneau. | Lier les corrections à un identifiant d’action stable. Dater « aujourd’hui » et « demain » au moment de la demande, dans le fuseau local, en gardant la date de la vue consultée dans le contexte. Éviter de créer un doublon lorsque la tâche est encore affichée au jour précédent. [Mon cockpit](https://chatgpt.com/space/page_b032da1049148191a5dedf0fdda7edb9#c463cd38-da09-4ba5-a3a0-afc4c4a49552) |

### Modèle métier proposé

Dans cet exemple, le modèle distingue le travail à faire, sa planification et son résultat. Quand une action est reportée d’un jour à l’autre, la revue du jour d’origine peut être clôturée avec un motif de report. L’action reste ouverte au nouveau créneau. Ce principe permet de garder l’historique des décisions et des résultats partiels.

| Concept | Attributs et responsabilités proposés |
| --- | --- |
| Espace de travail | Préférences de langue et de fuseau, conventions temporelles, cockpit, projets, fiches, journal et politique d’accès. |
| Domaine et objectif | Un domaine classe le travail. Un objectif exprime un résultat visé et peut être associé à plusieurs projets. Un projet peut concerner plusieurs domaines. |
| Projet | Intention, état, contacts, actions, jalons, références et liens vers d’autres projets. États observés ou utiles : incubation, actif, en pause, clôturé. Harnais / SDLC et Carrière illustrent des projets liés avec leur propre suivi. |
| Jalon | Résultat ou point de contrôle, avec date cible, critères de passage éventuels et actions contributrices. Le bilan du cycle M1 est un exemple. |
| Action | Identifiant stable, travail à faire, description, projet principal éventuel, relations ou dépendances et état d’exécution. Une action peut être regroupée, menée en tâche de fond ou rattachée à un rendez-vous. Une action de suivi peut rester ouverte après la clôture de l’action qui l’a déclenchée. |
| Échéance ou occurrence planifiée | Action liée, date locale, précision et fuseau, ordre relatif ou dépendance, état de revue et motif de clôture. Un report relie l’occurrence d’origine à sa nouvelle planification. La clôture peut avoir lieu après la date prévue. |
| Rendez-vous et indisponibilité | Intervalles avec heure de début, durée ou heure de fin, personnes et notes éventuelles. Un rendez-vous peut être inclus dans une indisponibilité. Une action peut préparer un rendez-vous ou y être intégrée. |
| Récurrence | Règle, fuseau, date de départ, plage ou heure, exceptions. Chaque occurrence conserve son propre état et peut être reportée ou clôturée individuellement. |
| Contact et rôle | Personne et rôle dans un projet, une action ou un rendez-vous. Distinguer une personne réelle d’un personnage de jeu de rôle. Prévoir alias et validation des corrections d’identité. |
| Connaissance, source et fichier | Fait, observation, hypothèse, idée, ressource ou décision. Chaque entrée peut porter une provenance, une date, un degré de confirmation, une version et des droits d’accès. Un fichier conserve sa référence documentaire. |
| Bilan et décision | Résultat communiqué et choix validé, liés à leur action, leur date et leur contexte. Le bilan peut alimenter une action future, comme le compte rendu musical qui détermine les prochains exercices. |
| Vue et session de revue | Période, fuseau, filtre, regroupement et ordre d’affichage. La session mémorise l’identifiant de l’élément courant et la demande de reprise entre les canaux. Chaque ligne affiche un libellé d’état et renvoie à la référence stable de l’action. |
| Calendrier | Vue de référence des rendez-vous, indisponibilités et échéances planifiées. Les intervalles peuvent coexister lorsqu’un rendez-vous s’inscrit dans une indisponibilité. |
| Rappel et notification | Un rappel porte le déclenchement souhaité. La notification représente le message à délivrer et son état de remise. Le report ou la clôture d’une échéance peut modifier ses rappels. |
| Connecteur externe | Point d’intégration prévu pour un système tiers. Le périmètre documentaire est détaillé dans la section sur les connecteurs. Les droits et opérations des intégrations supplémentaires se définissent lors de leur activation. |

#### Relations et états

- Un projet peut contenir plusieurs actions et jalons. Attribuer une action à un projet principal facilite le regroupement du cockpit. Des liens secondaires permettent de la retrouver dans d’autres contextes.

- Une action peut avoir plusieurs planifications successives. Une échéance ouverte devient clôturée avec un motif distinct, par exemple faite, reportée, regroupée ou annulée. Un résultat partiel peut clore le créneau traité et laisser une suite planifiée.

- Une règle de récurrence génère des occurrences. Les exceptions et la clôture s’appliquent à l’occurrence concernée. L’identité de la série reste stable.

- La relation entre projets et connaissances est plusieurs-à-plusieurs. Les projets référencent la source partagée, avec sa provenance. Les vues jour, semaine, mois et trimestre sont des projections des mêmes échéances.

### Cas d’utilisation UML

Acteur principal : l’utilisateur qui consulte et pilote l’espace. La voix et le texte sont des canaux des mêmes cas d’utilisation. L’ordonnanceur est un acteur secondaire s’il est externe au système. Les systèmes externes auxquels un connecteur donnera accès pourront devenir des acteurs secondaires une fois les intégrations définies. L’assistant appartient au système lorsque le périmètre couvre l’interface conversationnelle.

| Cas d’utilisation | But et résultat attendu |
| --- | --- |
| UC-01 Consulter les échéances ouvertes | Sélectionner une date, une période ou une borne horaire. Afficher un écran ou un tableau accessible, avec un lien stable, une ligne par échéance, un libellé d’état, les créneaux et l’ordre demandé. Le résultat peut inclure le décompte ou les échéances terminées selon le filtre choisi. |
| UC-02 Passer les échéances en revue | Afficher la liste ou avancer une ligne à la fois sur demande. Une demande de contexte conserve l’élément courant. Accepter une série de décisions portant sur des éléments identifiables et afficher le résultat de chaque mise à jour. |
| UC-03 Consigner un résultat | Enregistrer l’action faite, le résultat partiel ou l’annulation. Toute vérification encore nécessaire peut donner lieu à une action de suivi liée et ouverte, comme la confirmation d’une réservation. |
| UC-04 Reporter ou réordonner une échéance | Modifier une date ou une position relative et actualiser les vues. Conserver la précision du créneau et les dépendances entre actions dans une commande groupée. Appliquer la dernière correction explicite à l’élément visé. |
| UC-05 Regrouper des actions | Ajouter les éléments utiles à l’échéance cible, éviter les doublons et clôturer l’entrée d’origine avec une référence vers la cible. Exemples : cycle M1 dans Carrière et formation, visite de Noël dans l’appel aux parents. |
| UC-06 Gérer un projet | Capturer une idée en incubation, rattacher des contacts et références, mettre en pause, reprendre ou clôturer le chantier. |
| UC-07 Consigner ou retrouver une connaissance | Enregistrer un fait, une source, une décision ou une observation dans la fiche de référence. Rendre la fiche accessible depuis une action ou une préparation de rendez-vous. Si l’utilisateur demande d’archiver avant de clôturer, vérifier que la fiche est enregistrée avant de cocher l’action. |
| UC-08 Faire un bilan et préparer la suite | Différencier résultats, intentions et hypothèses, puis préparer une prochaine action à partir des résultats. Le bilan musical est un exemple. |
| UC-09 Gérer le calendrier | Consulter l’agenda, créer ou modifier un rendez-vous ou une indisponibilité, gérer les chevauchements et préparer un rendez-vous en liant les sources utiles dans ses notes. Afficher dans les vues générales les informations nécessaires au calendrier. |
| UC-10 Gérer les rappels et récurrences | Créer ou ajuster un rappel, prévoir des exceptions et éviter de dupliquer une occurrence déjà planifiée. Exemples : musique quotidienne et Dynamics 365 le lundi. |
| UC-11 Reprendre un projet ou choisir une action | Retrouver l’état, les blocages et le résultat attendu. Proposer une seule action réalisable et attendre le choix avant de la lancer, selon le guide existant. |
| UC-12 Consolider une discussion à la demande | Identifier les faits, décisions, engagements, hypothèses et questions ouvertes. Dédupliquer, classer les éléments autorisés et signaler les contradictions. |
| UC-13 Recevoir et retrouver une notification | Être averti d’un rappel prévu et pouvoir retrouver l’échéance ou le rendez-vous concerné. Canaux et préférences de livraison à préciser. |

#### Scénario détaillé de report et de réordonnancement

Précondition : l’échéance est identifiable par son titre, son contexte dans le cockpit ou sa place dans la revue. L’utilisateur indique une date, un créneau ou une contrainte d’ordre. Le système résout la date dans son fuseau, vérifie le projet et l’existence éventuelle d’une échéance cible, enregistre le report, actualise les vues et retourne le nouveau créneau. Si une revue était en cours, il peut reprendre à l’élément suivant.

Si la cible contient déjà une partie du travail, fusionner uniquement ce qui manque. Si jour et date divergent, demander lequel retenir. Une autocorrection comme « 18 h, enfin 19 h » remplace la première valeur. Pour « après » ou « en dernier », enregistrer la contrainte d’ordre entre les éléments concernés. Si une nouvelle opération doit passer en dernier, réordonner le créneau sans déplacer les autres tâches hors de ce créneau.

Postcondition : le créneau initial est clôturé comme reporté, la nouvelle échéance est ouverte une seule fois et l’historique relie les deux.

### Règles fonctionnelles et architecture à préciser

#### Temps et contexte conversationnel

**Trois formes d’échéance à représenter.**

**Contexte d’exécution des échéances.** Prévoir un champ de contexte indépendant du créneau et du statut. Y conserver les conditions exprimées, comme la présence devant l’ordinateur, un lieu ou une action préalable. Afficher ce champ dans une colonne « Contexte » de chaque tableau, avec un tiret quand il est vide. En revue vocale, restituer la condition quand elle indique si l’action peut être traitée sur le moment.

| Forme | Exemples et sens | Données à conserver |
| --- | --- | --- |
| Souple | « Lundi dans la journée » vise la journée de travail. « Lundi » au sens global peut couvrir la journée ou le soir. « Lundi soir » vise le temps après le travail. | Date ou période et créneau souple explicite, sans fabriquer une heure exacte. |
| Heure précise | Un rendez-vous, une réunion ou une action prévue lundi à 14 h. | Date, heure et fuseau. Conserver une durée si elle est donnée. |
| Plage horaire | Une indisponibilité de 11 h à 14 h 30. | Date, heure de début, heure de fin et fuseau. |

Dans l’affichage et les échanges à la voix, restituer la précision donnée. Un créneau souple est une indication de planification. Une indisponibilité sur une plage peut servir à vérifier les chevauchements.

- Représenter les dates locales, les heures exactes, les créneaux comme « au soir » et les périodes telles que « ce week-end ». Conserver le fuseau Europe/Paris et la précision donnée. Lorsque l’utilisateur demande de garder les moments de la journée, conserver « matin », « midi » et « soir ». Le guide actuel prévoit 10 h par défaut pour « matin ». Le traitement de ce défaut pour le tri ou les rappels reste à préciser.

- Pour une borne stricte telle que « avant 19 h », exclure 19 h et les entrées libellées seulement « ce soir » tant que leur placement reste inconnu. Conserver séparément l’ordre dans un créneau et l’heure réelle.

- Mémoriser l’élément courant, la date revue, le filtre et l’ordre. Résoudre « ça », « la suivante » et « pareil pour le train » à partir de ce contexte. Après une interruption ou une demande d’explication, reprendre au même point. Conserver l’identifiant de référence lorsqu’une correction passe de la voix au texte.

- Une correction tardive peut viser une date ou un item précis au sein d’une demande groupée. Conserver les décisions déjà validées sur les autres items. Afficher l’effet réellement enregistré avant de poursuivre.

#### Stockage local et rôle des modèles

- Dès le MVP, les agents proposent la création et l’évolution du modèle de données à partir des besoins exprimés. Avant publication, le cockpit présente les changements, les objets concernés et les règles de migration. L’utilisateur valide la proposition. La passerelle vérifie les droits et la version de départ. Le logiciel contrôle les contraintes et applique la migration aux données locales. La nouvelle version devient active uniquement si tous les contrôles et la migration réussissent. En cas d’échec, la version précédente et ses données restent disponibles. Le journal conserve la décision et le résultat.

- Conserver les documents de référence dans une interface locale que l’assistant peut lire et manipuler. Un dossier ou disque partagé, ou un stockage compatible S3 hébergé localement, font partie des options à comparer. Les fichiers et les données structurées sont les sources de référence.

- L’index vectoriel dérivé fournit la recherche sémantique du RAG. Il doit pouvoir être reconstruit à partir des sources, conserver leurs droits et renvoyer vers leurs références. Les états, échéances et décomptes viennent de requêtes déterministes sur les données structurées.

- Pour l’assistant vocal, documenter la reconnaissance, les interruptions, la reprise, la synthèse vocale et les confirmations. Pour le client d’interfaces agentiques, le LLM peut proposer la présentation d’un écran à la demande à partir des données structurées. La vue renvoie l’identité de chaque action et transmet les commandes au service qui valide et enregistre le changement. Le rendu utilise A2UI et les échanges d’état avec le client utilisent AG-UI. Le lot 7 prévoit un adaptateur ACP optionnel pour les couples client/agent compatibles.

- Pour l’hébergement local des LLM et de la plateforme agentique, documenter les frontières entre le client, le service de voix, le moteur d’inférence, l’orchestrateur, les outils et les stockages. La cible Docker Model Runner et la médiation par la passerelle sont retenues. Les modèles précis, le budget de latence et la compatibilité GPU restent à valider sur le poste. Évaluer les architectures à agent unique et multi-agents selon des usages concrets.

#### Calendrier, notifications et connecteurs

- **Calendrier.** Consulter et gérer les rendez-vous, indisponibilités, échéances et récurrences. Les vues de l’agenda et du cockpit s’appuient sur les mêmes données planifiées. Préciser le traitement des chevauchements, des reports et des fuseaux.

- **Notifications.** Avertir au moment prévu pour une échéance ou un rendez-vous et permettre de retrouver l’élément concerné. Préciser les canaux, les préférences et la gestion des rappels lors d’un report ou d’une clôture.

- **Connecteurs avec des systèmes externes.** Capacité incluse dans le périmètre. Les connecteurs documentaires et la recherche Web sont décrits dans l’architecture de référence. Les autres intégrations restent à définir.

#### Historique, autorisations et fiabilité

- Journaliser les changements avec la source, la date, la cible et, lorsqu’il y a lieu, les valeurs avant et après. Conserver le motif de clôture. Prévoir l’idempotence des commandes, le contrôle des versions lors des écritures concurrentes et une lecture de vérification avant toute nouvelle tentative à l’issue incertaine.

- Attribuer des droits aux sources et aux opérations. La consultation, l’écriture dans l’espace, l’utilisation de fichiers et l’envoi à un tiers correspondent à des autorisations distinctes. Un item « contacter quelqu’un » peut rester une échéance de suivi jusqu’à une demande d’envoi explicite.

- Séparer les contextes personnels et professionnels. Les liens, le moteur de recherche, l’index vectoriel et les interfaces doivent respecter la visibilité des sources. Tester aussi la suppression ou la mise à jour d’une source et de ses dérivés.

- Les vues renvoient à une référence stable et affichent le même état après propagation. Vérifier la mise à jour enregistrée avant d’en annoncer le succès. Lorsque l’utilisateur demande à voir un tableau, fournir son lien ou vérifier que l’écran a effectivement été ouvert. En cas d’échec partiel, indiquer ce qui est confirmé et ce qui reste à reprendre.

### Scénarios de validation

#### Premier scénario à détailler

**Scénario métier de revue quotidienne, livré progressivement aux lots 1, 3 et 4.** Demander « affiche les échéances d’aujourd’hui », ouvrir la vue résultante, reprendre une décision à la voix ou à l’écrit, clôturer une recherche après enregistrement de sa fiche et reporter deux actions liées à demain soir. Le scénario peut servir au prototype d’écran généré et au fil rouge du talk. [Cadrage d’Au-delà du chat](https://chatgpt.com/space/page_b032da1049148191a5dedf0fdda7edb9#6ea69f79-64d9-415e-991a-1815873ede4d).

**Critères d’acceptation provisoires**

1. La vue s’ouvre sur la bonne date en heure de Paris. Elle montre une ligne par échéance, un lien stable, un libellé de statut et le créneau demandé.

2. Le report groupé conserve l’ordre et la précision « au soir ». Le jour d’origine indique le report, le jour cible affiche chaque action une seule fois.

3. Une correction par écrit après une demande vocale modifie l’action existante. Les vues ouvertes et les vues rechargées concordent après enregistrement.

4. Si la fiche n’est pas enregistrée ou si la mise à jour échoue, l’interface affiche l’état confirmé et ce qui reste à reprendre.

#### Autres scénarios de validation

- Rejouer une revue du soir : afficher les échéances ouvertes, en clôturer une, en reporter une autre, en fusionner une troisième, puis relire la liste initiale. Vérifier les dates, les motifs, l’absence de doublons et la cohérence des vues jour, semaine, mois et trimestre.

- Tester une demande à la voix qui combine dates relatives, autocorrections et ordre implicite. Vérifier qu’une interruption ou une demande de contexte ne fait pas avancer le curseur.

- Planifier une séance musicale quotidienne, noter un résultat et préparer l’occurrence suivante à partir du compte rendu. Rejouer le déclenchement le même jour et vérifier qu’il conserve l’occurrence existante.

- Lier une connaissance à deux projets, corriger la fiche, contrôler que les deux références restent cohérentes et que les droits s’appliquent à la source comme aux résultats de recherche.

- Simuler une écriture dont le résultat est incertain. Vérifier l’état avant toute nouvelle tentative et vérifier que ni le cockpit ni la réponse ne déclarent un résultat prématuré.

## Documents de référence

- [Cockpit local et agent vocal — architecture et parcours de reprise](https://chatgpt.com/space/page_dc6106761af481918cf93ca2de0dbedc)
- [Espace de travail et plateforme agentique locale](https://chatgpt.com/space/page_afa9b207406c8191b298d8d3a501f99f)
