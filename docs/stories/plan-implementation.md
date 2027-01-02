# Plan d’implémentation des stories

## Fiabilisation des preuves de promotion

La clôture de [#086](086-done/story.md) est préparée dans sa PR après #073. La mise en service du [parcours automatique](../guides/attestation-automatique.md) exige un émetteur habilité. Le déplacement des pièces ne débloque aucune dépendance avant intégration.

La [PR n° 80](https://github.com/bouquetf/iacockpit/pull/80) a intégré [#073](073-done/story.md) après #027 et #071. Le [bilan](073-done/cycles/001/bilan.md) conserve les réserves facultatives et la [matrice](073-done/non-fonctionnel.md) détaille les contrôles de concurrence et de saturation.

Les stories #001, #025, #030, #056, [#057](057-done/story.md) et [#066](066-done/story.md) sont intégrées dans `master`. Le catalogue conserve les liens vers leurs dossiers `-done`. La [tâche facultative 014](025-done/story/task-014.md) de #025 reste ouverte. La [spécification produit](../specification/specification.md) s’applique à la suite du backlog.

La [PR n° 7](https://github.com/bouquetf/iacockpit/pull/7) a intégré [#026](026-done/story.md) et [#031](031-done/story.md). La [PR nº 27](https://github.com/bouquetf/iacockpit/pull/27) a intégré [#027](027-done/story.md). La [PR nº 31](https://github.com/bouquetf/iacockpit/pull/31) a intégré [#032](032-done/story.md). La [PR nº 37](https://github.com/bouquetf/iacockpit/pull/37) a intégré [#033](033-done/story.md). La [PR nº 40](https://github.com/bouquetf/iacockpit/pull/40) a intégré [#034](034-done/story.md). La [PR nº 49](https://github.com/bouquetf/iacockpit/pull/49) a intégré [#028](028-done/story.md). La [PR nº 54](https://github.com/bouquetf/iacockpit/pull/54) a intégré [#062](062-done/story.md). La [PR nº 57](https://github.com/bouquetf/iacockpit/pull/57) a intégré [#035](035-done/story.md). La [PR n° 63](https://github.com/bouquetf/iacockpit/pull/63) a intégré [#070](070-done/story.md). La [PR nº 65](https://github.com/bouquetf/iacockpit/pull/65) a intégré [#039](039-done/story.md). Les PR [67](https://github.com/bouquetf/iacockpit/pull/67), [68](https://github.com/bouquetf/iacockpit/pull/68) et [69](https://github.com/bouquetf/iacockpit/pull/69) ont intégré [#071](071-done/story.md). Le [bilan de recette](071-done/cycles/004/bilan.md) conserve les deux réserves facultatives. La [PR n° 72](https://github.com/bouquetf/iacockpit/pull/72) a intégré [#058](058-done/story.md). Le [bilan des inspections](058-done/cycles/007/bilan.md) détaille les vérifications à faire avant utilisation sur les sources du projet. La [PR n° 76](https://github.com/bouquetf/iacockpit/pull/76) a intégré [#063](063-done/story.md). Le [complément de recette](063-done/cycles/004/requalification.md) précise les contrôles et les limites des rapports Jenkins.

La [PR n° 78](https://github.com/bouquetf/iacockpit/pull/78) a intégré [#040](040-done/story.md). Le [bilan du cycle 002](040-done/cycles/002/bilan.md) détaille les validations et les [limites connues](040-done/limites.md).

## Ordre d’implémentation recommandé

Les fiches conservent leurs identifiants. Les vagues indiquent des priorités, les flèches un ordre de réalisation dans une même vague. Seuls les prérequis du catalogue conditionnent le démarrage. Les jalons sont des objectifs d’usage, sans date de livraison ni publication automatique.

| Vague | Livraison et qualité | Agents IA | Plateforme et métier | Résultat à essayer |
| --- | --- | --- | --- | --- |
| 1 | Terminée | | | **V0.1** — Retrouver ses projets et actions, interroger un modèle local hors ligne et consulter les contrôles du candidat. |
| 2 | Terminée | | | **V0.2** — Ouvrir la version de test d’une branche, suivre les écarts du projet et repérer les décisions attendues. |
| 3 | #077, #029, #059 → #072, [#064 terminée](064-done/story.md) | [#036 terminée](036-done/story.md) | [#040 terminée](040-done/story.md) | Après les rapports de #063 et les analyses de #059, réunir les deux pipelines dans Jenkins. La restauration des premières données a été vérifiée sur des données synthétiques. Les brouillons prennent en charge les relations métier. |
| 4 | #065, #060, #061 | #037 | #041 → #042 | **V0.3** — Installer explicitement une version stable en local. Publier un modèle et manipuler ses objets par API. |
| 5 | #067 et vérifier les parcours sur le paquet testé | #038 | #045 | **V0.4** — Faire relire une proposition par un second agent et, séparément, saisir des données dans un formulaire généré. |
| 6 | #068 et vérifier le parcours complet en TEST | #043 | #046, #047 | **V0.5** — Décrire des candidatures et leurs entretiens, corriger la proposition, publier, saisir et filtrer les fiches. |
| 7 | #069 et éprouver les migrations sur copie | #044 | #002, #048 | Faire évoluer les données, reprendre la revue et appliquer des décisions groupées. |
| 8 | #003 après #049 | | #049 | Reprendre les engagements existants et restaurer l’ensemble du modèle personnel sur une installation vierge. |
| 9 | Recette intégrée | | #050 | **V1.0** — Vérifier un domaine inédit et une revue personnelle complète, y compris hors ligne. |
| 10 | Suivi continu | #051 → #052 → #053 → #054 | #005 → #006 | **V1.1** — Exploiter les documents avec leurs sources et déléguer une comparaison suivie depuis sa notification. |
| 11 | | #024, #004, #008 | #007, #023, #021, #010 → #011 | Reprendre un projet, utiliser la voix, simuler, parcourir le wiki et préparer calendrier, secrets et travail logiciel. |
| 12 | | #013 si compatible, #016, #017 | #009, #012 | Réagir aux événements, livrer un binaire et étendre les outils et harnais. |
| 13 | | #018, #019 si activée | #014 → #015 | Éprouver les connecteurs, la délégation A2A et les sorties Web autorisées. |
| Extensions | | #022 après #021 | #020 après #006 et un export réel, #055 après #015, #023 et #004 | Autoriser chaque modèle distant, importer explicitement le Space et vérifier la révocation avant un second poste. |

## Du développement à l’usage personnel

| Espace | Déclenchement | Données et décision |
| --- | --- | --- |
| DEV | Travail isolé par story, contrôles locaux #056 à #058, planification #066 et inspections #060 | Données techniques. Une PR par story. |
| TEST | #025 détecte la révision, #026 construit, #027 vérifie le candidat, #028 déploie automatiquement le même paquet après succès complet. #070 sépare les pipelines de branche et de master. #071 les a réunis sur le Jenkins permanent. #029 assure reprise et nettoyage. | Données synthétiques par branche. Consulter URL, SHA et rapports, essayer le parcours puis décider de la fusion. |
| PERSONNEL | [#064](064-done/story.md) vérifie la récupération. [#065](065/story.md) installe localement un paquet validé du SHA intégré de `master` sur décision distincte. | Données réelles persistantes hors de portée de Jenkins et de TEST. Vérifier la sauvegarde avant mise à jour et préparer le retour arrière. |

Avant fusion, suivre la [validation Jenkins](../guides/workflow.md#validation-jenkins-avant-fusion) sur la révision exacte et attendre une approbation humaine fraîche. Un changement de candidat impose une nouvelle validation et une nouvelle décision. Après intégration, si le SHA diffère, vérifier le nouveau build avant toute promotion personnelle. #003 étend la restauration de #064 aux modèles publiés, profils, historiques et contextes après #049.

## Stories développables en parallèle

- **Validation locale** — La [PR nº 25](https://github.com/bouquetf/iacockpit/pull/25) a intégré le [planificateur local de #066](066-done/story.md). Avec #060, intégrer les décisions du planificateur aux inspections manuelles de [#058](058-done/story.md).

- **CI/CD** — Les pipelines de #070 sont en service sur le Jenkins permanent depuis #071. Préparer le nettoyage récurrent de #029. Pour #059, compléter les rapports Jenkins de #063 par l’historique SonarQube sans bloquer le déploiement. Différer #061, déjà admissible, après stabilisation de #029. Sérialiser les modifications communes du Jenkinsfile et de Compose. Garder les contrôles en vigueur pendant la migration des scripts.
- **Usage personnel** — La [PR nº 97](https://github.com/bouquetf/iacockpit/pull/97) a intégré [#064](064-done/story.md). Conserver les [limites de la sauvegarde](064-done/limites.md) et attendre #029 pour #065. Tester les pannes sur données synthétiques sans connecter Jenkins au poste personnel.
- **Projets et agents** — Le service de [#036](036-done/story.md) conserve les consignes lues par tentative. #037 le raccordera aux sessions réelles. La publication du modèle (#041) peut commencer depuis l’intégration de #040.
- **Premier outil métier** — #043 réunit #038 et #041. #045 peut avancer dès #042 sur un modèle publié d’essai, puis #046 et #047 en parallèle. Valider ensemble #043, #045 et #046 avant de présenter le parcours conversationnel complet. #044 attend #042 et #043.
- **Intégration** — Isoler les worktrees, ports, bases et volumes. Réserver les numéros de migrations et coordonner OpenAPI et le client généré. Rejouer les contrôles sur la base actualisée. Après le MVP, les connaissances et la délégation peuvent avancer séparément.

## Convergence de Jenkins

Suivre la [spécification CI](../specification/ci-cd-locale.md#convergence-du-jenkins-permanent) et les [obligations transversales](../specification/exigences-non-fonctionnelles.md). Vérifier le SHA publié sur une installation de confiance avec les pipelines qualifiés par #071. Ne jamais accepter une sonde comme preuve de construction.

| Fiche | Portée directe et preuves attendues |
| --- | --- |
| #070 | S1, S2, S4, S6, R2, R3, C2, C3, C6, C7, C8, C10. Comparer refus et admissions, intervalles, SHA, rapports et empreintes sur deux branches isolées et master. |
| #071 | S1, S2, S4, S6, R1 à R5, C6, C7, C8, C11. Vérifier la configuration chargée, les trois builds, la restauration, les refus de retrait et les inventaires. Rejouer indirectement C2, C3 et C10 de #070 après bascule. |
| #029 | S2, S4, S6, R1 à R5, C8, C10, C11. Comparer les inventaires et preuves après interruption, expiration et double nettoyage. |
| #063 | S1, S2, C6, C8. Relire les diagnostics par branche après échec et nettoyage. Vérifier indirectement C7 sans modifier le verdict. |
| Ensemble | Q1, Q6, Q9. Contrôler compilation, typage et lint, consigner la revue de conception et les tests de régression ou leurs limites. |

Recommandations distinctes pour #070 et #071 — relever la détection hors arrêt (C1, moins de 60 s), la durée avec reprises (C4, 30 min maximum), les ressources par runner (C5, 4 CPU, 8 Gio de mémoire, 10 Gio temporaires) et la lisibilité à 80 et 120 colonnes (C9). Ce lot ne modifie ni l'interface ni la passerelle du cockpit. L'isolation entre dépôts relève de #067 à #069.

### Tableau de bord Jenkins

Préparer les scénarios de PR de [#072](072/story.md) en parallèle de #029 et #059. Intégrer la vue après #059 en réutilisant les rapports de #063 sur le contrôleur de #071. Coordonner la rétention avec #029 et les extensions avec #061.

| Portée de #072 | Obligations des [décisions transversales](../specification/exigences-non-fonctionnelles.md) et preuves |
| --- | --- |
| Directe | A1 à A5, A7, A11, E1, E6, E7 sur les parcours ajoutés. S1, S2, S6 sur les accès et rapports. R1 à R5, C6, C8 sur la corrélation, la reprise et la relecture. Voir les tests T1 à T4. |
| Indirecte | C2, C3, C7, C10, C11 et S4 sur les pipelines existants (T3). Q1, Q6, Q7, Q9 sur les extensions et tests (T5). W1 à W5 et W7 à W9 restent communs à la validation du lot. |

La consultation seule ne comporte aucun enregistrement de formulaire (E5), accès à la passerelle du cockpit (S7) ou nouveau périmètre multi-projets (S3, #067 à #069). Relever séparément les recommandations C1, C4, C5 et C9 de la convergence. Aucun nouveau seuil de qualification.

## Couverture de la CI multi-projets

Après le MVP, prévoir #067 en vague 5, #068 en vague 6 puis #069 en vague 7. Le catalogue précède les profils, puis la recette croisée s’appuie sur la reprise de #029. Ce lot peut avancer en parallèle des parcours métier. Préserver les rapports de #063 et coordonner les changements Jenkins avec #061. Conserver le socle dans ce dépôt pour ce premier usage partagé.

Les [obligations](../specification/exigences-non-fonctionnelles.md) sont vérifiées par les essais des fiches et les contrôles communs suivants.

| Portée directe | Exigences et preuves |
|---|---|
| #067 | S1, S2, S4, S6 et R1 à R5. Comparer catalogue, admissions et traces avant et après refus, conflit et redémarrage sur clones synthétiques. |
| #068 | S2, S6, C6 à C8 et C10. Comparer les manifestes, les verdicts et les rapports des deux profils isolés. Q7 impose de vérifier les dépendances interdites et les cycles entre socle et profils. |
| #069 | S1 à S4, S6, R1, R2, R4, R5, C2, C3, C6, C8, C10 et C11. Vérifier les refus et traces de relance, les identités des preuves, les intervalles et les inventaires après reprise. |
| #067 à #069 | Q1, Q6 et Q9. Comparer compilation, typage et lint sans nouvelle erreur, consigner la revue SOLID, DRY, KISS et YAGNI et reproduire chaque défaut corrigé par un test ou justifier la limite. |

Portée indirecte — Les règles W du [workflow de validation](../specification/exigences-non-fonctionnelles.md#workflow-de-validation) continuent de régir les cycles. Le lot ne modifie ni ce workflow, ni l’interface produit (A, E), ni la passerelle du cockpit (S7). Les profils externes ne changent pas les obligations de validation d’IA Cockpit.

Recommandations sans blocage — Suivre Q2 à Q5 pour les avertissements et inspections. Mesurer la détection hors arrêt (C1, moins de 60 s), le temps cumulé avec reprises (C4, 30 min), les ressources par runner (C5, 4 CPU, 8 Gio de mémoire et 10 Gio temporaires) et la lisibilité à 80 et 120 colonnes (C9).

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
| [#003](003/story.md) | Préserver et restaurer les données locales | #002, #049, #064 | Critères de la fiche |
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
| [#026](026-done/story.md) | Vérifier le code et les contrats sur une copie propre | #025, #030 | Critères de la fiche |
| [#027](027-done/story.md) | Décider sur des preuves complètes liées au candidat | #026, #031 | Critères de la fiche |
| [#028](028-done/story.md) | Déployer automatiquement le livrable validé en test | #027 | Critères de la fiche |
| [#029](029/story.md) | Reprendre et nettoyer les essais de CI/CD locale | #028 | Critères de la fiche |
| [#030](030-done/story.md) | Construire le serveur depuis un projet Gradle multi-modules | #001 | Critères de la fiche |
| [#031](031-done/story.md) | Partager les contrôles d’accès et de révision | #030 | GW-01, GW-02, CONC-01 |
| [#032](032-done/story.md) | Retrouver ses espaces de travail indépendamment des actions | #031 | UC-06 |
| [#033](033-done/story.md) | Préserver les actions existantes pendant la transition | #031 | Critères de la fiche |
| [#034](034-done/story.md) | Dialoguer avec un modèle local sans sortie implicite | #031 | GPU-01, LOCAL-02 |
| [#035](035-done/story.md) | Choisir des profils de projet et d’agents versionnés | #032 | Critères de la fiche |
| [#036](036-done/story.md) | Retrouver les consignes réellement utilisées | #035 | SKL-01 |
| [#037](037/story.md) | Suivre une session interactive isolée | #034, #036 | SKL-01 en session locale, du lancement à la reprise (S3, S7, R4) |
| [#038](038/story.md) | Faire coopérer deux agents avant ma décision | #037 | Critères de la fiche |
| [#039](039-done/story.md) | Décrire les types de mon domaine | #031, #032 | MOD-01 |
| [#040](040-done/story.md) | Définir les relations et leurs cardinalités | #039 | MOD-01 |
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
| [#057](057-done/story.md) | Réutiliser les contrôles et mesurer le coût de validation | #056 | Critères de la fiche |
| [#058](058-done/story.md) | Préparer les worktrees et inspecter avec Qodana avant commit | #056 | Critères de la fiche |
| [#059](059/story.md) | Suivre la qualité de la branche principale avec SonarQube | #027 | Critères de la fiche |
| [#060](060/story.md) | Réduire les validations répétées entre cycles | #057, #058, #066 | Intégration des inspections |
| [#061](061/story.md) | Migrer les scripts Python de CI/CD vers des plugins Jenkins | #026 | Critères de la fiche |
| [#062](062-done/story.md) | Suivre en direct les stories et le projet | #032 | Critères de la fiche |
| [#063](063-done/story.md) | Consulter les tests et les métriques de chaque build dans Jenkins | #027, #070 | Critères de la fiche |
| [#064](064-done/story.md) | Sauvegarder et restaurer le socle de données | #028 | Restauration isolée avant mise à jour |
| [#065](065/story.md) | Promouvoir une version stable vers mon instance personnelle | #029, #064 | Décision locale et retour arrière |
| [#066](066-done/story.md) | Choisir les contrôles avant de relancer un cycle | #057 | Ordonnancement local et mesures |
| [#067](067/story.md) | Enregistrer plusieurs dépôts sur le même Jenkins | #027, #070 | [CI multi-projets](#couverture-de-la-ci-multi-projets) |
| [#068](068/story.md) | Construire un dépôt avec son propre profil de CI | #067 | [CI multi-projets](#couverture-de-la-ci-multi-projets) |
| [#069](069/story.md) | Relancer et nettoyer les builds sans affecter les autres projets | #029, #068 | [CI multi-projets](#couverture-de-la-ci-multi-projets) |
| [#070](070-done/story.md) | Valider les branches et master dans deux pipelines Jenkins | #028 | [Convergence](#convergence-de-jenkins) |
| [#071](071-done/story.md) | Migrer vers un seul Jenkins permanent et vérifier les builds réels | #070 | [Convergence](#convergence-de-jenkins) |
| [#072](072/story.md) | Suivre les PR, les builds et la qualité dans Jenkins | #063, #059, #071 | [Tableau de bord](#tableau-de-bord-jenkins) |
| [#073](073-done/story.md) | Vérifier les mesures avant promotion | #027, #071 | [Preuves de promotion](#fiabilisation-des-preuves-de-promotion) |
| [#074](074/story.md) | Sauvegarder une instance locale personnalisée | #064 | Port local configurable après #064, sans bloquer #065 |
| [#086](086-done/story.md) | Solliciter automatiquement l’attestation indépendante | #073 | Service habilité requis pour les nouvelles PR soumises à attestation |
| [#077](077/story.md) | Mettre à jour IAFlow vers la version 0.10.0 | Aucun | [Guide du workflow](../guides/workflow.md) |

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
    S029["029 · Reprendre et nettoyer les essais de CI/CD locale"]
    S036["036 · Consignes réellement utilisées (terminée)"]
    S037["037 · Suivre une session interactive isolée"]
    S038["038 · Faire coopérer deux agents avant ma décision"]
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
    S059["059 · Suivre la qualité de la branche principale avec SonarQube"]
    S060["060 · Réduire les validations répétées entre cycles"]
    S061["061 · Migrer les scripts Python de CI/CD vers des plugins Jenkins"]
    S064["064 · Sauvegarde et restauration du socle (terminée)"]
    S065["065 · Promouvoir une version stable vers mon instance personnelle"]
    S067["067 · Enregistrer les dépôts"]
    S068["068 · Construire par profil"]
    S069["069 · Exploiter les builds simultanés"]
    S072["072 · Suivre les PR, les builds et la qualité dans Jenkins"]
    S063["063 · Rapports Jenkins (terminée)"] --> S072
    S059 --> S072
    S071["071 · Jenkins permanent (terminée)"] --> S072
    S067 --> S068
    S068 --> S069
    S029 --> S069
    S029 --> S065
    S064 --> S065
    S077["077 · Mettre à jour IAFlow vers la version 0.10.0"]
    S064 --> S074["074 · Sauvegarder une instance locale personnalisée"]
    S073["073 · Preuves de promotion (terminée)"] --> S086["086 · Attestation automatique des PR (clôture préparée)"]
    S064 --> S003
    S046 --> S002
    S038 --> S002
    S002 --> S003
    S049 --> S003
    S053 --> S004
    S049 --> S004
    S003 --> S005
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
    S021 --> S022
    S049 --> S023
    S003 --> S023
    S053 --> S024
    S002 --> S024
    S036 --> S037
    S037 --> S038
    S041 --> S042
    S038 --> S043
    S041 --> S043
    S042 --> S044
    S043 --> S044
    S042 --> S045
    S045 --> S046
    S045 --> S047
    S046 --> S048
    S047 --> S048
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
