# CI/CD locale d’IA Cockpit

## Besoin et périmètre

Le développeur veut un retour automatique sur chaque révision soumise. Le relecteur doit retrouver la version testée, les preuves et une application consultable. Le mainteneur doit pouvoir relancer, diagnostiquer ou supprimer une instance sans toucher aux données de travail. Cette infrastructure appartient au dépôt IA Cockpit. Son démarrage et son arrêt sont indépendants du produit.

**Décision confirmée** — service local et déploiement automatique en environnement de test après succès des contrôles requis. Aucune mise en production, fusion, publication externe ou connexion au cockpit personnel. Les agents métier des stories 010 à 012 pourront consommer les preuves plus tard. Le service fonctionne avant leur réalisation.

## Parcours et architecture proposée

1. Installer un service de coordination et un exécuteur local isolé à partir d’une définition versionnée. Proposer Docker Compose, avec un adaptateur Git séparé. Comparer les moteurs lors de la conception de #025 selon fonctionnement local, licence, maintenance, ressources, gestion des secrets et compatibilité Windows/Linux. Le choix du moteur reste ouvert.
2. Sur changement de référence autorisée, mettre en file le dépôt, la référence et le SHA immuable. Par défaut, observer périodiquement les références locales configurées en lecture seule. Pas de webhook entrant public. Une relance explicite crée une tentative liée, sans perdre les résultats précédents. Dédupliquer les événements concurrents et reprendre la file après redémarrage.
3. Extraire une copie propre de la révision. Conserver identifiant de tentative, base et version des règles. Tester aussi le résultat de fusion candidat lorsque la cible est connue. Étiqueter distinctement les deux SHA. Un conflit bloque le candidat.
4. Exécuter le plan de contrôles du dépôt. Commencer par structure du workflow, compilation, typage et lint. Enchaîner tests Java avec PostgreSQL isolé, tests web, contrat OpenAPI en copie, packaging, puis parcours Playwright, accessibilité et budgets non fonctionnels applicables. Collecter les rapports même en échec. Contrôler l’inspection IDE via un exécuteur compatible ou une preuve équivalente explicitement validée pour le même SHA. Une preuve obligatoire absente bloque la promotion.
5. Conserver le livrable testé par empreinte. Déployer automatiquement ce même livrable après succès dans un espace de test par branche. Utiliser une base jetable, des données synthétiques, des volumes et ports dédiés et une adresse locale uniquement. Vérifier santé, parcours minimal et identité de version avant bascule. En échec conserver la dernière version saine et signaler la tentative en échec. Une exécution ancienne ne peut supplanter une révision plus récente.
6. Rendre accessibles état, lien local, durée, commit, rapports expurgés, empreinte et historique. Libérer les environnements expirés sans perdre la synthèse. Une relance et un nettoyage ciblé doivent être possibles sans IDE.

## Contraintes vérifiables

- Les définitions, versions, exemples sans secrets et procédures de reprise vivent dans le dépôt. Exécution sans service CI hébergé obligatoire. Distinguer acquisition initiale des dépendances et exécution courante. Documenter les téléchargements requis.
- Séparer code soumis et orchestration de confiance. Restreindre les références admissibles, ne pas exposer les clés du poste, le socket Docker hôte brut ou les répertoires personnels au code testé. Rejeter une révision non approuvée avant exécution. Contrôler les permissions des rapports.
- Propositions initiales à mesurer en #025 sur le poste de référence — détection en moins de 60 secondes hors arrêt, une exécution active par branche, deux en parallèle au maximum, délai de 30 minutes par tentative, expiration des instances inactives après 24 h et rétention des synthèses 14 jours. Paramètres ajustables avec trace des changements.
- Recette finale sur deux branches différentes, avec redémarrage, livraison simultanée, révision obsolète, test rouge, échec de santé, reprise et nettoyage. Aucun changement de la base développeur ni bascule vers une version invalide.

## Découpage

Voir le [plan commun](../stories/plan-implementation.md) et les stories 025 à 029. Le premier incrément observable est une tentative automatique liée à un SHA. Le MVP demandé inclut le déploiement en test de #028 et les contrôles d’exploitation du service de #029. La livraison du produit aux utilisateurs reste distincte.
