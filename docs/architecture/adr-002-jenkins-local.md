# ADR 002 — Cluster Jenkins indépendant pour la CI locale

Décision du 22 décembre 2026 pour les stories [025](../stories/025-done/story.md) à [029](../stories/029/story.md). Mise en œuvre en cours. Les preuves du moteur Python restent historiques.

## Décision

Installer Jenkins LTS dans un projet Docker Compose dédié, nommé par défaut `iacockpit-ci`. Sa définition sous `ci/` ne charge aucun fichier Compose du cockpit. Le contrôleur conserve sa configuration, sa file et ses builds dans son propre volume. Il possède zéro exécuteur. Chaque agent dispose d’un seul exécuteur, d’un espace de travail et d’un réseau privé vers le contrôleur. Aucun réseau ni volume externe ou partagé avec le cockpit, les bases personnelles ou les environnements de recette. Un troisième réseau, réservé au contrôleur, permet la publication de son interface et de son API sur la boucle locale ainsi que ses accès sortants. Voir le [guide d’installation](../../ci/README.md). Les agents se connectent depuis leurs réseaux internes.

Cette séparation est logique. Les conteneurs partagent le moteur et les ressources du poste. La panne du moteur arrête la CI. Aucun montage du socket Docker, du dossier personnel ou du dépôt de travail dans les agents. Aucun mode privilégié. Ne jamais donner au code candidat les identifiants Jenkins, le contexte de connexion de l’agent ou l’accès au déploiement. À partir de #026, isoler le travail non fiable dans un environnement jetable derrière un exécuteur de confiance. Le cluster #025 se limite aux métadonnées.

## Flux de confiance

1. Un adaptateur local lit les pointes des branches explicitement admises d’un clone Git ordinaire. Il n’exécute aucun fichier de ce clone. Il associe un alias de dépôt à un chemin canonique privé. Aucune entrée Web publique. Une pointe remplacée entre deux lectures peut échapper à la détection.
2. Transmettre à un job autorisé la version du contrat, l’alias, la référence complète, le SHA immuable, l’identifiant de tentative et le parent éventuel. Le pipeline versionné provient de la configuration de confiance. Le Jenkinsfile du candidat ne peut pas le remplacer. Refuser les entrées invalides avant allocation d’un agent.
3. Une admission automatique par triplet dépôt, référence et SHA. Depuis le pipeline 027, la référence et le SHA de la cible complètent cette identité lorsqu’une cible est configurée. Une nouvelle cible déclenche alors une nouvelle vérification à source inchangée. Conserver un registre d’admission distinct de la file Jenkins. Réconcilier file et historique avant toute nouvelle émission après réponse incertaine. Signaler les cas indéterminés. Une relance manuelle réautorise la référence, conserve le SHA et crée un enfant distinct. Le registre ne planifie pas les exécutions.
4. Jenkins contrôle la concurrence, le délai, les résultats et les rapports. #026 construit, #027 décide sur preuves, #028 promeut le paquet exact dans un espace de test distinct et #029 exerce la reprise. Un défaut de preuve bloque la promotion. Une expiration reste visible même après perte d’un agent.

## Alternatives et conséquences

Le prototype Python et SQLite v3 évitait un service Java permanent. Son ordonnanceur devait aussi gérer les conteneurs survivants et les courses à l’arrêt. Jenkins apporte le suivi des étapes et des builds, au prix d’une JVM supplémentaire, de deux agents et de la maintenance des plugins. Une instance dans le Compose applicatif couplerait leurs cycles de vie. Un cluster Kubernetes dédié imposerait une administration supplémentaire pour deux agents locaux. Le choix Compose ne fournit ni haute disponibilité ni séparation physique.

Arrêter l’ancien observateur, inventorier les tentatives en attente, sauvegarder et conserver la base v3 hors du dépôt. Ne jamais importer un succès de sonde comme succès de build. Toute reprise historique est explicite et tracée. Ne jamais activer deux observateurs simultanément. Pour revenir en arrière, suspendre les admissions, arrêter la pile CI sans supprimer son volume et conserver les preuves. Une restauration du prototype exige de réévaluer les blocages du cycle 002 de #025.

Références techniques — [Docker](https://www.jenkins.io/doc/book/installing/docker/), [isolation du contrôleur](https://www.jenkins.io/doc/book/security/controller-isolation/), [Pipeline](https://www.jenkins.io/doc/book/pipeline/syntax/), [API distante](https://www.jenkins.io/doc/book/using/remote-access-api/).
