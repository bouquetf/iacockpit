# Plan d’implémentation des stories

Les stories #001, #025, #030 et #056 sont intégrées dans `master`. Le catalogue conserve les liens vers leurs dossiers `-done`. La [tâche facultative 014](025-done/story/task-014.md) de #025 reste ouverte. La [spécification produit](../specification/specification.md) s’applique à la suite du backlog.

La [PR n° 7](https://github.com/bouquetf/iacockpit/pull/7) a intégré [#026](026/story.md) et [#031](031-done/story.md) dans `master`. L’archivage de #026 reste à confirmer. La prochaine priorité est [#027](027/story.md) pour vérifier les preuves du candidat avant intégration. #032 et #033 peuvent également démarrer.

## Ordre d’implémentation recommandé

Les vagues indiquent un ordre de travail. Les prérequis obligatoires figurent dans les fiches et le graphe. Les 63 fiches sont numérotées en continu dans leur ordre d’origine. Un lot optionnel exige une décision d’activation.

| Vague | Stories à engager | Résultat et justification |
| --- | --- | --- |
| 3 | #027, #032 et #033 | Prouver la conformité du candidat et supprimer les dépendances circulaires entre projets et actions. |
| 4 | #028, #034 et #039 | Déployer le paquet validé en test. Démontrer séparément un dialogue local et la définition d’un type inédit. |
| 5 | #029, #035 et #040 | Prouver la reprise sur deux branches. Choisir les profils et vérifier les relations d’un premier domaine. |
| 6 | #036 → #037 → #038 en parallèle de #041 → #042 | Tester le passage de relais entre agents et la manipulation d’instances par API avant de les réunir. |
| 7 | #043 → #044 et #045 puis #046 et #047 | Démontrer la proposition vérifiée sur un exemple réel puis sa migration. Après le formulaire, avancer sur listes et transitions en parallèle. |
| 8 | #002 et #048, puis #049 | Restaurer le contexte, composer des décisions et reprendre les données historiques sur une copie peuplée. |
| 9 | #003 → #050 | Restaurer les données avant la recette du MVP. Exiger un domaine inédit et une revue personnelle complète. |
| 10 | #051 → #052 → #053, puis #054 et #024 | Lot 2. Déléguer, rouvrir le résultat et piloter le travail. La reprise guidée peut avancer avec le graphe. |
| 11 | #004, #005 → #006 → #007, #008, #023, #021 et #010 → #011 | Lots 3 à 7. Après le socle de délégation, privilégier la voix, les preuves, la simulation ou le parcours logiciel selon l’usage. Préparer calendrier et portefeuille avant les événements externes. |
| 12 | #009, #012, #013 si compatible, #016 et #017 | Les événements réutilisent le worker. Le build intégré et le pilote ACP partagent le contrat de worktree. Les façades MCP et le second harnais réutilisent les profils et le transfert. |
| 13 | #014 → #015, #018, #019 si activée | Lot 8. Valider chaque connecteur séparément, vérifier la reprise A2A et contrôler les sorties Web. |
| Extensions | #020 après les connaissances et un export réel, #022 après le dialogue local et le portefeuille, #055 après #015, #023 et #004 | L’import Markdown reste explicite. Autoriser séparément chaque modèle distant. Avant le second poste, éprouver partage sélectif et révocation. |

### Chantier qualité en parallèle des premières vagues

| Quand | Stories | Résultat attendu |
| --- | --- | --- |
| Dès maintenant | [#057](057/story.md) et [#058](058/story.md) | Mesurer puis réduire le coût des validations en parallèle de la préparation des worktrees et du contrôle Qodana avant commit. #057 possède la réutilisation des preuves et #058 le producteur de rapports. Mesurer séparément le délai ajouté au commit. |
| Après #027, en parallèle de #028 | [#059](059/story.md) | Suivre dans SonarQube les révisions intégrées. Isoler cette étape du déploiement de test et coordonner les modifications du pipeline Jenkins avec #028. |
| Après #057, #058 | [#060](060/story.md) | Optimiser les contrôles intermédiaires de #057 et les inspections de #058 en conservant une validation finale complète. |
| Après #026 | [#061](061/story.md) | Remplacer progressivement les responsabilités des scripts Python de ci/ par des plugins Jenkins maintenus ou développés pour le projet. |
| Après #032 | [#062](062/story.md) | Afficher dans le cockpit les écarts entre le plan initial et les progrès réels du projet et de chaque story. |
| Après #027, en parallèle de #059 | [#063](063/story.md) | Présenter les tests et métriques de chaque build dans Jenkins à partir des preuves du candidat. Coordonner la publication avec #061. |

Ce chantier ne retarde pas le MVP CI/CD. Jusqu’à l’activation de chaque évolution, conserver les contrôles en vigueur. Jenkins vérifie le candidat combiné même si le contrôle local est vert. Le suivi historique reste hors du chemin de promotion.

## Stories développables en parallèle

- **Construction et CI/CD**. Le [cluster Jenkins](../architecture/adr-002-jenkins-local.md), son propre Compose, le pipeline de confiance et l’adaptateur Git sous `ci/` sont en place. #026 utilise la commande Gradle racine. #031 fournit les règles de dépendance que #027 contrôle. Les environnements de recette de #028 restent séparés de la CI.
- **Modules**. #032 et #033 consomment le contrat projet arrêté dans #031. Réserver la composition des routes au serveur. Tester ensemble le projet vide et l’action partagée avant intégration.
- **Produit**. #034 et #039 peuvent avancer indépendamment. #043 réunit #038 et #041. #045 peut utiliser des modèles de test publiés pendant la réalisation de #043. #046 et #047 partagent le contrat de formulaire sans dépendre l’une de l’autre.
- **Après le MVP**. #004, #008 et #010 peuvent progresser indépendamment après leurs prérequis. Rejouer la recette vocale documentaire quand #004 et #006 sont disponibles. La planification peut anticiper un chantier indépendant sans supprimer un contrôle obligatoire.

## Décisions communes

- Garder un monolithe modulaire Gradle au lot 1. Le serveur Quarkus assemble les modules et sert le client React construit par npm. Introduire les modules à leur premier usage. Le worker devient un exécutable distinct en #052. Les services Python gardent leurs dépendances propres.
- Sur le poste mono-utilisateur, vérifier projet, acteur, droits et révision dans la passerelle. Les agents accèdent aux ressources autorisées via les adaptateurs. Auditer les opérations et tester concurrence, rejeu, refus et indisponibilité. Les modèles publiés restent utilisables sans inférence.
- Pour chaque story, rattacher preuves et rapports au SHA testé. Utiliser JUnit et Quarkus Test, PostgreSQL isolé pour les migrations, Vitest pour le client et Playwright avec axe pour les parcours concernés. Documenter les usages et limites dans le guide de la story à sa livraison.
- Le MVP de [CI/CD locale](../specification/ci-cd-locale.md) s’achève avec #029. #027 exige les contrôles applicables sur le candidat combiné, même si les tests ciblés passent. #028 installe exactement le paquet contrôlé dans une instance locale isolée par branche. Aucun accès aux données personnelles, aucune fusion, publication externe ou mise en production automatique. #010 à #012 peuvent réutiliser les preuves ultérieurement.
- Les objets et règles du pilotage personnel sont des configurations de recette du moteur générique. Pour #050, choisir un domaine inconnu des développeurs lors de la recette et vérifier le parcours sans reconstruction. Les étapes de recette détaillées de la [référence](../reference/specification-cockpit-local.md#exigences-et-critères-de-recette) restent applicables.

## Remplacement des fiches retirées

| Ancien besoin | Reprise du besoin et de la recette |
| --- | --- |
| Revue du jour | #046 fournit les listes et la revue, #002 la position persistante et #049 le modèle personnel. |
| Attentes et résultats | #047 couvre les états et les résultats, #049 la vue En attente et #009 le signal automatique ultérieur. |
| Report et réordonnancement | #048 porte les règles temporelles et la correction groupée, #049 et #050 la recette du report et du rejeu. |
| Regroupement d’actions | #048 traite la fusion sans duplication et la provenance, #049 vérifie le regroupement sur les données reprises. |
| Comparaison déléguée | #034 à #038 apportent les profils et le dialogue. #051 à #053 livrent la file, le worker, la comparaison et sa notification. #054 couvre les branches parallèles. |

## Catalogue et traçabilité

Les références indiquent les contributions au scénario, y compris les contrôles partiels. Une couverture documentaire ne vaut pas preuve de validation.

| Story | Objet | Prérequis directs | Références de recette |
| --- | --- | --- | --- |
| [#001](001-done/story.md) | Créer et retrouver projets et actions | Aucun | UC-06 |
| [#002](002/story.md) | Changer de projet et reprendre son contexte | #046, #038 | CTX-01, UI-01 |
| [#003](003/story.md) | Préserver et restaurer les données locales | #002, #049 | Critères de la fiche |
| [#004](004/story.md) | Continuer une revue entre la voix et l’écran | #053, #049 | VOX-01, LOCAL-01 |
| [#005](005/story.md) | Indexer des sources locales et retrouver leurs preuves | #003, #034 | GW-02, UI-01, SRC-01, KB-03, SRCH-01, GPU-01 |
| [#006](006/story.md) | Consigner des connaissances avec leur provenance | #005, #042 | LOCAL-01, UC-07, UC-08, UC-12, KB-01, KB-02, KB-03, NAV-01 |
| [#007](007/story.md) | Parcourir et rechercher le wiki de connaissances | #006 | WIKI-01, WIKI-02 |
| [#008](008/story.md) | Simuler les impacts d’un changement de planning | #053, #049 | UC-04, VIE-01 |
| [#009](009/story.md) | Déclencher une préparation à partir d’un événement | #023, #053, #021 | UC-09, UC-10, UC-13, VIE-02, REC-01 |
| [#010](010/story.md) | Suivre un workflow logiciel versionné | #054 | AGT-02, PROF-01, PROF-02, AGT-01 |
| [#011](011/story.md) | Isoler les tâches Git et ouvrir leur worktree | #010, #003 | REC-01, DEV-01, DEV-03 |
| [#012](012/story.md) | Intégrer et publier un binaire vérifié | #011, #010, #003 | DEV-02 |
| [#013](013/story.md) | Piloter une session de développement via ACP si compatible | #010, #011 | ACP-01 |
| [#014](014/story.md) | Indexer un partage NAS autorisé | #005, #021, #016, #004 | GW-01, SRC-01, SRC-02, LOCAL-01, LOCAL-02 |
| [#015](015/story.md) | Rechercher des documents Google Drive autorisés | #014, #021 | SRC-01, SRC-02 |
| [#016](016/story.md) | Découvrir un outil autorisé par son usage | #010, #021 | MCP-01, MCP-02, GW-02 |
| [#017](017/story.md) | Changer de harnais en conservant le dossier de transfert | #010, #011, #021 | AGT-01, DEV-01 |
| [#018](018/story.md) | Déléguer une revue d’architecture via A2A | #010, #016, #021 | A2A-01 |
| [#019](019/story.md) | Effectuer une recherche Web explicitement autorisée | #005, #006, #016, #021 | WEB-01 |
| [#020](020/story.md) | Importer un export Markdown du Space | #003, #006, #044 | Critères de la fiche |
| [#021](021/story.md) | Gérer les secrets d’intégration dans un portefeuille local | #003 | Critères de la fiche |
| [#022](022/story.md) | Utiliser un modèle distant sur autorisation explicite | #034, #021 | Critères de la fiche |
| [#023](023/story.md) | Gérer calendrier, rappels et récurrences locaux | #049, #003 | UC-09, UC-10, UC-13 |
| [#024](024/story.md) | Choisir une prochaine action pour reprendre un projet | #053, #002 | UC-11 |
| [#025](025-done/story.md) | Déclencher une vérification locale par révision | #001 | Critères de la fiche |
| [#026](026/story.md) | Vérifier le code et les contrats sur une copie propre | #025, #030 | Critères de la fiche |
| [#027](027/story.md) | Décider sur des preuves complètes liées au candidat | #026, #031 | Critères de la fiche |
| [#028](028/story.md) | Déployer automatiquement le livrable validé en test | #027 | Critères de la fiche |
| [#029](029/story.md) | Reprendre et nettoyer les essais de CI/CD locale | #028 | Critères de la fiche |
| [#030](030-done/story.md) | Construire le serveur depuis un projet Gradle multi-modules | #001 | Critères de la fiche |
| [#031](031-done/story.md) | Partager les contrôles d’accès et de révision | #030 | GW-01, GW-02, CONC-01 |
| [#032](032/story.md) | Retrouver ses espaces de travail indépendamment des actions | #031 | UC-06 |
| [#033](033/story.md) | Préserver les actions existantes pendant la transition | #031 | Critères de la fiche |
| [#034](034/story.md) | Dialoguer avec un modèle local sans sortie implicite | #031 | GPU-01, LOCAL-02 |
| [#035](035/story.md) | Choisir des profils de projet et d’agents versionnés | #032 | Critères de la fiche |
| [#036](036/story.md) | Retrouver les consignes réellement utilisées | #035 | SKL-01 |
| [#037](037/story.md) | Suivre une session interactive isolée | #034, #036 | Critères de la fiche |
| [#038](038/story.md) | Faire coopérer deux agents avant ma décision | #037 | Critères de la fiche |
| [#039](039/story.md) | Décrire les types de mon domaine | #031, #032 | MOD-01 |
| [#040](040/story.md) | Définir les relations et leurs cardinalités | #039 | MOD-01 |
| [#041](041/story.md) | Publier une définition approuvée | #040 | MOD-01, CONC-01 |
| [#042](042/story.md) | Manipuler des objets selon le modèle publié | #041 | MOD-01 |
| [#043](043/story.md) | Transformer une conversation en modèle vérifié | #038, #041 | MOD-01 |
| [#044](044/story.md) | Faire évoluer un modèle peuplé sans perte | #042, #043 | MOD-02 |
| [#045](045/story.md) | Saisir des données dans des formulaires générés | #027, #042 | MOD-01 |
| [#046](046/story.md) | Explorer des listes et reprendre une revue | #045 | UC-01, UC-02 |
| [#047](047/story.md) | Configurer les états et les suites d’une décision | #045 | UC-03 |
| [#048](048/story.md) | Appliquer des commandes composées à des objets liés | #046, #047 | UC-04, UC-05 |
| [#049](049/story.md) | Reprendre les actions existantes dans le modèle de pilotage | #033, #044, #048 | UC-02, UC-03, UC-04, UC-01, UC-05 |
| [#050](050/story.md) | Valider la plateforme sur un domaine inédit et sur mes engagements | #002, #003, #049 | MOD-01, MOD-02 |
| [#051](051/story.md) | Confier une tâche durable et retrouver son état | #003, #038 | CONC-02, REC-01 |
| [#052](052/story.md) | Exécuter une comparaison dans un worker isolé | #051 | GW-02, SKL-01, GPU-01 |
| [#053](053/story.md) | Revenir à une comparaison depuis sa notification | #052, #002 | CTX-01, EVT-01, UI-01, UI-02, UC-13 |
| [#054](054/story.md) | Inspecter et reprendre un workflow à plusieurs branches | #053 | Critères de la fiche |
| [#055](055/story.md) | Partager des données sélectionnées entre deux postes | #015, #023, #004 | ACL-01 |
| [#056](056-done/story.md) | Distinguer les régressions de la dette existante | #001 | Critères de la fiche |
| [#057](057/story.md) | Réutiliser les contrôles et mesurer le coût de validation | #056 | Critères de la fiche |
| [#058](058/story.md) | Préparer les worktrees et inspecter avec Qodana avant commit | #056 | Critères de la fiche |
| [#059](059/story.md) | Suivre la qualité de la branche principale avec SonarQube | #027 | Critères de la fiche |
| [#060](060/story.md) | Réduire les validations répétées entre cycles | #057, #058 | Critères de la fiche |
| [#061](061/story.md) | Migrer les scripts Python de CI/CD vers des plugins Jenkins | #026 | Critères de la fiche |
| [#062](062/story.md) | Suivre en direct les stories et le projet | #032 | Critères de la fiche |
| [#063](063/story.md) | Consulter les tests et les métriques de chaque build dans Jenkins | #027 | Critères de la fiche |

## Diagramme de dépendances

```mermaid
flowchart LR
    S002["002 · Changer de projet et reprendre son contexte"]
    S003["003 · Préserver et restaurer les données locales"]
    S004["004 · Continuer une revue entre la voix et l’écran"]
    S005["005 · Indexer des sources locales et retrouver leurs preuves"]
    S006["006 · Consigner des connaissances avec leur provenance"]
    S007["007 · Parcourir et rechercher le wiki de connaissances"]
    S008["008 · Simuler les impacts d’un changement de planning"]
    S009["009 · Déclencher une préparation à partir d’un événement"]
    S010["010 · Suivre un workflow logiciel versionné"]
    S011["011 · Isoler les tâches Git et ouvrir leur worktree"]
    S012["012 · Intégrer et publier un binaire vérifié"]
    S013["013 · Piloter une session de développement via ACP si compatible"]
    S014["014 · Indexer un partage NAS autorisé"]
    S015["015 · Rechercher des documents Google Drive autorisés"]
    S016["016 · Découvrir un outil autorisé par son usage"]
    S017["017 · Changer de harnais en conservant le dossier de transfert"]
    S018["018 · Déléguer une revue d’architecture via A2A"]
    S019["019 · Effectuer une recherche Web explicitement autorisée"]
    S020["020 · Importer un export Markdown du Space"]
    S021["021 · Gérer les secrets d’intégration dans un portefeuille local"]
    S022["022 · Utiliser un modèle distant sur autorisation explicite"]
    S023["023 · Gérer calendrier, rappels et récurrences locaux"]
    S024["024 · Choisir une prochaine action pour reprendre un projet"]
    S026["026 · Vérifier le code et les contrats sur une copie propre"]
    S027["027 · Décider sur des preuves complètes liées au candidat"]
    S028["028 · Déployer automatiquement le livrable validé en test"]
    S029["029 · Reprendre et nettoyer les essais de CI/CD locale"]
    S032["032 · Retrouver ses espaces de travail indépendamment des actions"]
    S033["033 · Préserver les actions existantes pendant la transition"]
    S034["034 · Dialoguer avec un modèle local sans sortie implicite"]
    S035["035 · Choisir des profils de projet et d’agents versionnés"]
    S036["036 · Retrouver les consignes réellement utilisées"]
    S037["037 · Suivre une session interactive isolée"]
    S038["038 · Faire coopérer deux agents avant ma décision"]
    S039["039 · Décrire les types de mon domaine"]
    S040["040 · Définir les relations et leurs cardinalités"]
    S041["041 · Publier une définition approuvée"]
    S042["042 · Manipuler des objets selon le modèle publié"]
    S043["043 · Transformer une conversation en modèle vérifié"]
    S044["044 · Faire évoluer un modèle peuplé sans perte"]
    S045["045 · Saisir des données dans des formulaires générés"]
    S046["046 · Explorer des listes et reprendre une revue"]
    S047["047 · Configurer les états et les suites d’une décision"]
    S048["048 · Appliquer des commandes composées à des objets liés"]
    S049["049 · Reprendre les actions existantes dans le modèle de pilotage"]
    S050["050 · Valider la plateforme sur un domaine inédit et sur mes engagements"]
    S051["051 · Confier une tâche durable et retrouver son état"]
    S052["052 · Exécuter une comparaison dans un worker isolé"]
    S053["053 · Revenir à une comparaison depuis sa notification"]
    S054["054 · Inspecter et reprendre un workflow à plusieurs branches"]
    S055["055 · Partager des données sélectionnées entre deux postes"]
    S057["057 · Réutiliser les contrôles et mesurer le coût de validation"]
    S058["058 · Préparer les worktrees et inspecter avec Qodana avant commit"]
    S059["059 · Suivre la qualité de la branche principale avec SonarQube"]
    S060["060 · Réduire les validations répétées entre cycles"]
    S061["061 · Migrer les scripts Python de CI/CD vers des plugins Jenkins"]
    S062["062 · Suivre en direct les stories et le projet"]
    S063["063 · Consulter les tests et les métriques de chaque build dans Jenkins"]
    S027 --> S063
    S027 --> S059
    S057 --> S060
    S058 --> S060
    S026 --> S061
    S032 --> S062
    S046 --> S002
    S038 --> S002
    S002 --> S003
    S049 --> S003
    S053 --> S004
    S049 --> S004
    S003 --> S005
    S034 --> S005
    S005 --> S006
    S042 --> S006
    S006 --> S007
    S053 --> S008
    S049 --> S008
    S023 --> S009
    S053 --> S009
    S021 --> S009
    S054 --> S010
    S010 --> S011
    S003 --> S011
    S011 --> S012
    S010 --> S012
    S003 --> S012
    S010 --> S013
    S011 --> S013
    S005 --> S014
    S021 --> S014
    S016 --> S014
    S004 --> S014
    S014 --> S015
    S021 --> S015
    S010 --> S016
    S021 --> S016
    S010 --> S017
    S011 --> S017
    S021 --> S017
    S010 --> S018
    S016 --> S018
    S021 --> S018
    S005 --> S019
    S006 --> S019
    S016 --> S019
    S021 --> S019
    S003 --> S020
    S006 --> S020
    S044 --> S020
    S003 --> S021
    S034 --> S022
    S021 --> S022
    S049 --> S023
    S003 --> S023
    S053 --> S024
    S002 --> S024
    S026 --> S027
    S027 --> S028
    S028 --> S029
    S032 --> S035
    S035 --> S036
    S034 --> S037
    S036 --> S037
    S037 --> S038
    S032 --> S039
    S039 --> S040
    S040 --> S041
    S041 --> S042
    S038 --> S043
    S041 --> S043
    S042 --> S044
    S043 --> S044
    S027 --> S045
    S042 --> S045
    S045 --> S046
    S045 --> S047
    S046 --> S048
    S047 --> S048
    S033 --> S049
    S044 --> S049
    S048 --> S049
    S002 --> S050
    S003 --> S050
    S049 --> S050
    S003 --> S051
    S038 --> S051
    S051 --> S052
    S052 --> S053
    S002 --> S053
    S053 --> S054
    S015 --> S055
    S023 --> S055
    S004 --> S055
```
