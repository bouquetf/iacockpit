# Spécification — Cockpit local et agent vocal

## Vue d'ensemble

Le cockpit permet à une personne de piloter ses projets et ses engagements, de quitter un contexte de travail puis de le retrouver avec suffisamment d'informations pour décider de la suite. À terme, elle peut déléguer une tâche, travailler sur un autre projet et revenir au résultat sans perdre son brouillon ni sa position. Le texte, la voix et l'écran donnent accès aux mêmes objets métier et aux mêmes droits.

Cette spécification organise le premier livrable et la trajectoire décrits dans la [spécification d'architecture de référence](../reference/specification-cockpit-local.md), qui conserve le détail des choix, des treize cas d'utilisation et des critères de recette transversaux. Le MVP correspond au **lot 1**, et non à l'ensemble de la cible.

## Objectifs

- Tenir une revue écrite de la journée à partir de projets, d'actions et d'échéances persistants.
- Changer de projet et retrouver son contexte et son brouillon, y compris après un redémarrage.
- Reporter ou clôturer une échéance sans perdre l'identité de l'action ni l'historique de sa planification.
- Poser les fondations locales nécessaires à la délégation, à la voix et aux autres extensions, sans les rendre nécessaires au premier usage.

## Périmètre / Hors-périmètre

### Dans le périmètre du MVP — lot 1

- Interface web locale et stockage persistant ; initialisation manuelle de quelques engagements issus du Space pour deux projets réels, dont Carrière et le cockpit.
- Gestion des projets, de leurs actions et des échéances associées : consultation, création ou saisie manuelle, modification, clôture et report.
- Vues **Aujourd'hui** et **En attente**, avec accès à l'action et au projet associés.
- Passage d'un projet à l'autre et restauration du contexte enregistré : au minimum projet courant, position de travail et brouillon.
- Historique des changements et des reports, identification stable des objets et accès aux ressources par une passerelle logique.
- Fonctionnement du parcours écrit local indépendamment d'un modèle d'IA ou d'un accès Internet.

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

## Acteurs / Utilisateurs

- **Utilisateur principal** : personne qui organise ses projets, passe ses engagements en revue et décide des modifications à appliquer, depuis son poste local.
- **Agent et worker, à partir du lot 2** : le profil sélectionné est exécuté par un worker Quarkus dans les limites du projet et transmet un résultat à l'utilisateur ; ils ne sont pas nécessaires au MVP.
- **Service agent autonome, au lot 8** : service autorisé, d'abord en conteneur pour le pilote de revue d'architecture, appelé via A2A par l'intermédiaire de la passerelle ; il est distinct du worker local.
- **Services et sources externes, ultérieurement** : calendrier, messagerie, dépôts ou sources documentaires, uniquement au travers des connecteurs et droits autorisés.

## Fonctionnalités principales du MVP

### 1. Projets et actions

- Créer ou renseigner manuellement un projet, le retrouver et sélectionner son contexte. Une action possède un identifiant stable, un intitulé, un état et, le cas échéant, un projet principal ; son état reste distinct de celui de ses échéances.
- Saisir ou modifier une action et son échéance, puis consulter le résultat enregistré. Une action peut rester ouverte après le report de son échéance.
- Fermer une action lorsqu'elle est réalisée ou annulée et conserver le résultat ou le motif communiqué. Un résultat partiel peut clore le créneau tout en laissant une suite ouverte ; une action de suivi distincte reste liée à l'action initiale.
- Les données nécessaires aux premiers essais sont saisies manuellement ; aucune connexion au Space n'est présupposée.

### 2. Revue écrite et vues

- **Aujourd'hui** affiche les engagements de la date locale choisie, avec une ligne par échéance, un libellé de statut lisible, le créneau, l'ordre et le contexte d'exécution lorsqu'ils sont connus. Un contexte absent est représenté par un tiret ; une couleur ne remplace pas le libellé.
- **En attente** présente les actions en attente, leur dépendance ou signal attendu et, s'il est renseigné, le moment de relance. La saisie et le suivi sont manuels au lot 1 : aucune écoute automatique n'est promise.
- Depuis une ligne, accéder à l'action et à son projet, enregistrer une décision de revue et constater l'état réellement confirmé. Une erreur laisse visibles les changements confirmés et ceux qui restent à reprendre.
- Conserver la date, le filtre, l'ordre et l'élément courant d'une revue pour pouvoir y revenir après un changement de contexte ou une interruption.

### 3. Report, ordre et temps

- Une action et ses occurrences planifiées sont distinctes. Un report clôt l'occurrence d'origine avec le motif « reportée », crée ou retrouve une seule occurrence ouverte à la cible et relie les deux dans l'historique. Il ne crée pas une nouvelle action.
- Conserver la date locale, le fuseau et la précision fournie : journée, créneau souple tel que « soir », heure ou plage. Ne pas inventer d'heure exacte pour un créneau souple. Le fuseau de référence initial est `Europe/Paris` ; résoudre « aujourd'hui » et « demain » au moment de la demande, indépendamment de la date de la vue consultée.
- Conserver les contraintes d'ordre explicites, par exemple « après » ou « en dernier », sans les confondre avec une heure. Lorsqu'une autre action devient la dernière, libérer ce rang pour la précédente sans modifier son créneau. La dernière correction explicite appliquée à une action identifiable fait foi.
- Permettre le report de plusieurs actions, puis la correction d'une seule sans modifier les décisions déjà confirmées sur les autres. Si une date et un jour exprimés se contredisent, demander une clarification avant d'enregistrer.
- Si le travail est regroupé dans une autre action existante, ajouter uniquement les éléments manquants, clôturer l'entrée d'origine et conserver le lien avec la cible ; distinguer ce regroupement d'un simple report.
- Journaliser l'acteur, la date, l'objet, le changement et, lorsque pertinent, les valeurs avant et après ainsi que le motif. Une commande rejouée à l'identique ne doit pas produire un second report.

### 4. Changement de contexte et reprise

- Mémoriser par projet le brouillon, la position de travail et les éléments de contexte utiles à la reprise. Le sélecteur permet de revenir à un contexte déjà visité.
- En quittant X pour Carrière, puis en revenant à X, restaurer le brouillon et la position enregistrés. Cette restauration reste possible après fermeture du client et redémarrage des services, sans disponibilité d'un modèle.
- Ne pas déplacer le focus d'un projet à un autre sans action de l'utilisateur. La reprise des résultats de comparaison, de la sélection documentaire et des panneaux associés sera étendue au lot 2.

## Modèle métier minimal

| Objet | Responsabilité et données essentielles |
| --- | --- |
| Projet | Identifiant stable, nom, état et contexte de travail ; regroupe les actions concernées. |
| Action | Identifiant stable, intitulé, état, projet principal éventuel et dépendance ou attente éventuelle. |
| Échéance / occurrence | Référence à l'action, date locale, fuseau, précision, créneau ou heure, ordre, contexte d'exécution, état de revue et motif ; liens entre occurrence d'origine et occurrence reportée. |
| Contexte / session de revue | Projet, brouillon, position, date de revue, filtre, ordre et référence à l'élément courant. |
| Événement d'historique | Objet concerné, acteur, date, opération, résultat et motif ou valeurs utiles à la traçabilité. |

Les vues sont des projections des mêmes données enregistrées. Les identifiants survivent aux reports, aux changements de projet et aux redémarrages. Les données structurées font foi pour les états et les échéances ; un éventuel modèle ne décide pas de l'état enregistré.

## Critères d'acceptation du MVP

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
- Toute opération sur une ressource gérée passe par la passerelle logique. Elle vérifie identité, droits et version attendue ; les accès directs des futurs agents aux ressources partagées sont interdits.
- Préserver les données en cas d'écritures concurrentes : une modification fondée sur une révision périmée signale le conflit au lieu d'écraser la révision courante. Prévoir l'idempotence des commandes et la vérification d'un effet externe à l'issue incertaine.
- Prévoir la sauvegarde et un essai de restauration de PostgreSQL, des dépôts et des livrables persistants concernés au fil des lots.
- Afficher uniquement les succès confirmés. Les sources et futurs résultats de recherche héritent de leurs droits ; les contextes personnel et professionnel restent séparés.

## Architecture / Stack (proposé)

### Constat et proposition pour le MVP

Le dépôt contient actuellement une configuration Gradle avec le plugin Java et JUnit, mais aucun code applicatif ni interface identifiés. La référence retient **Java avec Quarkus** pour les services métier et **React/TypeScript** pour l'interface. Au lot 1, Docker Compose démarre deux services : une application Quarkus modulaire qui sert le frontend compilé et l'API HTTP, et PostgreSQL sur volume persistant. L'API publie son contrat OpenAPI ; le client TypeScript est généré à partir de ce contrat. La passerelle est un module obligatoire dès le lot 1 et contrôle les accès métier. Il s'agit de la cible retenue, pas d'une pile déjà implémentée ; la présence de Gradle ne démontre pas que Quarkus est configuré ou que l'application existe.

Le lot 1 démarre avec le parcours écrit, Quarkus, React compilé et servi par Quarkus, PostgreSQL et la passerelle. Docker Model Runner est introduit pour le dialogue au lot 2 et les embeddings au lot 4 ; pgvector, MCP, A2UI et AG-UI arrivent avec les usages des lots concernés. Le worker Quarkus distinct est ajouté au lot 2. Les services de traitement et les connecteurs sont introduits avec les usages correspondants, sans accès direct aux ressources gérées hors passerelle. Les données internes persistent hors du cycle de vie des conteneurs.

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

## Hypothèses résiduelles

- La saisie manuelle des premiers engagements constitue l'amorçage du lot 1 ; elle ne préjuge pas d'une future stratégie d'import du Space.
- La position de travail et le brouillon sont les éléments minimaux de reprise du lot 1 ; la comparaison de documents et ses panneaux relèvent du lot 2.
- Les versions compatibles A2UI/AG-UI, les modèles et les mesures de mémoire et de latence seront choisis et vérifiés aux lots 2 à 4 ; le service et les modalités de reprise A2A seront validés au lot 8. Le matériel du projet connexe ne doit pas être présumé identique.
- Le premier connecteur d'événements, l'IDE et la plateforme de compilation sont à choisir aux lots 6 et 7. Le partage entre postes, les caches hors ligne et les conflits de réplication sont à définir avant le lot 8.