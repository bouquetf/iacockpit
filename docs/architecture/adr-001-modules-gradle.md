# ADR 001 — Organiser IA Cockpit en modules Gradle

**21 décembre 2026 · Proposition pour la transition après la story #001**

## Contexte

Le serveur sert le client React et l’API depuis une application Quarkus. Le projet Gradle actuel ne déclare qu’un projet racine. Les routes de projet appellent le service des actions, qui utilise à son tour le service des projets. Extraire ces packages tels quels introduirait un cycle.

La [cible](../specification/specification.md#architecture-cible-et-choix-techniques) impose la prise en charge de domaines inconnus à la compilation. Un projet vide doit rester utilisable en l’absence du modèle de pilotage personnel.

## Décision proposée

Garder une application Quarkus et PostgreSQL au lot 1. Utiliser un build Gradle multi-projets avec des bibliothèques Java à dépendances explicites. Le serveur assemble les implémentations et les routes transversales. Le client conserve npm et Vite. Les modules sont introduits lors de leur premier usage.

| Frontière | Responsabilité | Règle vérifiable |
| --- | --- | --- |
| Fondations | Identité, révision et types de contrat communs | Aucune dépendance vers un domaine ou une application. |
| Passerelle | Autorisation, résolution des ressources et contrôles de concurrence | Les accès aux ressources passent par les contrats de la passerelle. Seuls les adaptateurs mandatés ont accès aux cibles. |
| Espaces de travail | Cycle de vie des projets et contrat de référence | Aucun import du domaine Action. Le contrat permet de vérifier un rattachement sans exposer l’entité de persistance. |
| Actions historiques | Compatibilité des usages de #001 avant migration | Consomme le contrat projet. Le serveur assemble la restitution des actions d’un projet. |
| Modélisation | Définitions, versions, relations, instances et migrations | Aucun nom de type métier imposé. Les vues lisent la version publiée. |
| Orchestration | Profils, décisions, étapes et tentatives | Le harnais reçoit les seules entrées autorisées. Le worker devient un exécutable distinct au lot 2. |

Les limites de compilation complètent l’isolation des processus et des réseaux. Le worker ne reçoit aucun accès direct à la base métier ni au moteur d’inférence. Le service de CI/CD fonctionne même lorsque le cockpit est arrêté.

## Alternatives examinées

Un module unique avec des règles de packages réduit le coût initial mais laisse les dépendances disponibles pendant la compilation. Des services indépendants pour chaque domaine imposeraient dès le premier lot des déploiements et des reprises entre processus pour les écritures aujourd’hui transactionnelles. Le découpage progressif conserve ces transactions et réserve les processus distincts aux traitements qui demandent une isolation.

## Mise en œuvre et retour arrière

1. Après validation de #001, mener [la coordination locale](../stories/025-done/story.md) et [le build multi-modules](../stories/030-done/story.md) en parallèle. Préserver la commande racine, le contrat OpenAPI, les migrations et le démarrage Compose.
2. Introduire [les contrats communs](../stories/031-done/story.md), puis extraire [les projets](../stories/032-done/story.md) et [les actions](../stories/033-done/story.md). Vérifier sur copie peuplée les identifiants, les états, les liens et le rejeu.
3. Vérifier les modules et leurs consommateurs dans [le build isolé](../stories/026-done/story.md). Faire échouer [le contrôle du candidat](../stories/027-done/story.md) en présence d’un cycle ou d’une dépendance interdite. Déployer en test le paquet vérifié par empreinte.
4. Tant que les schémas sont inchangés, revenir au dernier paquet compatible en cas de régression. Pour [la migration des actions](../stories/049/story.md), contrôler la sauvegarde, les liens et les volumes avant bascule. En cas d’échec conserver la version active. Vérifier [la restauration](../stories/003/story.md) puis [la recette sur un domaine inédit](../stories/050/story.md).

La [PR de la story initiale](../stories/001-done/story.md) conserve son périmètre actuel. Cette décision relève du cadrage suivant.
