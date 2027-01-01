---
name: project-deploy
description: Mettre en service le paquet Jenkins promu sur le Docker local d’IA Cockpit.
---

L’agent iaflow_deployer applique le [guide local](../../../docs/guides/deploiement-local.md)
après résolution par IAFlow. Pour une opération documentaire confirmée sans promotion, appliquer la vérification du service existant du guide local. Conserver le SHA réellement servi et justifier chaque contrôle non applicable. Ne pas lancer de déploiement. Pour une promotion, vérifier la provenance du paquet #027 et la cible
master, présenter le plan et attendre l’accord pour le triplet cible, SHA et
empreinte. Conserver la base PostgreSQL existante. Utiliser uniquement
`tools/deploy_local.py` pour la mise en service.

Rendre compte de chaque contrôle déclaré dans le manifeste.

- `promotion` rapproche le SHA, l’arbre, la revue et le paquet promu.
- `database` vérifie la santé, le volume, la sauvegarde et l’identité de la base.
- `image` rapproche l’image en service de celle préparée pour le paquet.
- `readiness` exige la réponse UP de la sonde Quarkus.
- `homepage` exige une page HTML sur le port local 8080.
- `functional` exige de vérifier les parcours livrés dans le navigateur, au minimum
  **Projects** et **Local chat**, sans modifier les données réelles.

Le reçu du script couvre les contrôles techniques. Si une vérification fonctionnelle
manque, signaler la réserve. En cas d’incident, suspendre toute nouvelle opération
et préparer un plan de reprise séparé.
