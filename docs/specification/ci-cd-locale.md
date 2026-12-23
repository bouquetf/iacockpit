# CI/CD locale d’IA Cockpit

## Besoin et périmètre

Le développeur veut un retour automatique sur chaque révision soumise. Le relecteur doit retrouver la version testée, les preuves et une application consultable. Le mainteneur doit pouvoir relancer, diagnostiquer ou supprimer une instance sans toucher aux données de travail. Cette infrastructure appartient au dépôt IA Cockpit. Son démarrage et son arrêt sont indépendants du produit.

**Décision confirmée** — service local et déploiement automatique en environnement de test après succès des contrôles requis. Aucune mise en production, fusion, publication externe ou connexion au cockpit personnel. Les agents métier des stories 010 à 012 pourront consommer les preuves plus tard. Le service fonctionne avant leur réalisation.

## Parcours et architecture retenue

1. Installer [le cluster Jenkins LTS indépendant](../architecture/adr-002-jenkins-local.md) avec son propre projet Docker Compose, un contrôleur persistant sans exécuteur et deux agents mono-exécuteurs. Réseaux internes et volumes dédiés. Seul le contrôleur publie son interface et son API sur la boucle locale. Le cockpit et les instances de test ont leur propre cycle de vie. Versionner la configuration, les images, les plugins et le pipeline de confiance.
2. Sur changement de référence autorisée, mettre en file le dépôt, la référence et le SHA immuable. Par défaut, observer périodiquement les références locales configurées en lecture seule. Pas de webhook entrant public. Une relance explicite crée une tentative liée, sans perdre les résultats précédents. Dédupliquer les événements concurrents et reprendre la file après redémarrage. L’adaptateur Git authentifié transmet les métadonnées à Jenkins, unique ordonnanceur. Identifier chaque demande avant envoi et retrouver la tentative en file ou dans les builds après une réponse perdue. Sans certitude, signaler le blocage et ne pas doubler le lancement.
3. Extraire une copie propre de la révision. Conserver identifiant de tentative, base et version des règles. Tester aussi le résultat de fusion candidat lorsque la cible est connue. Étiqueter distinctement les deux SHA. Un conflit bloque le candidat. Le pipeline Jenkins de confiance impose ces vérifications même si la branche propose son propre Jenkinsfile.
4. Exécuter le plan de contrôles du dépôt. Commencer par structure du workflow, compilation, typage et lint. Enchaîner tests Java avec PostgreSQL isolé, tests web, contrat OpenAPI en copie, packaging, puis parcours Playwright, accessibilité et budgets non fonctionnels applicables. Collecter les rapports même en échec. Contrôler l’inspection IDE via un exécuteur compatible ou une preuve équivalente explicitement validée pour le même SHA. Une preuve obligatoire absente bloque la promotion.
5. Conserver le livrable testé par empreinte. Déployer automatiquement ce même livrable après succès dans un espace de test par branche. Utiliser une base jetable, des données synthétiques, des volumes et ports dédiés et une adresse locale uniquement. Vérifier santé, parcours minimal et identité de version avant bascule. En échec conserver la dernière version saine et signaler la tentative en échec. Une exécution ancienne ne peut supplanter une révision plus récente. Le déploiement utilise un mécanisme dédié hors des agents de compilation et du cluster CI.
6. Rendre accessibles état, lien local, durée, commit, rapports expurgés, empreinte et historique. Libérer les environnements expirés sans perdre la synthèse. Une relance et un nettoyage ciblé doivent être possibles sans IDE.

## Contraintes vérifiables

- Les définitions, versions, exemples sans secrets et procédures de reprise vivent dans le dépôt. Exécution sans service CI hébergé obligatoire. Distinguer acquisition initiale des dépendances et exécution courante. Documenter les téléchargements requis.
- Séparer code soumis et orchestration de confiance. Restreindre les références admissibles, ne pas exposer les clés du poste, le socket Docker hôte brut ou les répertoires personnels au code testé. Rejeter une révision non approuvée avant exécution. Contrôler les permissions des rapports.
- Cibles à vérifier dès #025 sur Jenkins — détection en moins de 60 secondes hors arrêt, une exécution active par branche, deux au total et délai cumulé de 30 minutes par tentative, reprises incluses. En #029, expiration des instances inactives après 24 h et rétention des synthèses 14 jours. Paramètres ajustables avec trace des changements.
- Recette finale sur deux branches différentes, avec redémarrage, livraison simultanée, révision obsolète, test rouge, échec de santé, reprise et nettoyage. Aucun changement de la base développeur ni bascule vers une version invalide. Arrêter et recréer le seul projet Compose CI et vérifier que les autres projets restent intacts. Rejouer perte de réponse, perte d’agent, dépassement du délai et arrêt concurrent au démarrage.

## Découpage

Voir le [plan commun](../stories/plan-implementation.md) et les stories 025 à 029. Le premier incrément observable est une tentative automatique liée à un SHA. Le MVP demandé inclut le déploiement en test de #028 et les contrôles d’exploitation du service de #029. La livraison du produit aux utilisateurs reste distincte.
