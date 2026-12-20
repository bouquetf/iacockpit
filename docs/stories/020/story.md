# Story #020 : Rechercher des documents Google Drive autorisés

**Lot :** 8

## Description

En tant qu’utilisateur, je veux connecter un périmètre Google Drive autorisé afin de rechercher les documents et ouvrir leurs originaux en respectant les droits de la source.

## Critères d'acceptation

- [ ] La connexion utilise une autorisation explicite, un périmètre minimal et des jetons gérés par le portefeuille ; la révocation de la connexion est possible.
- [ ] L’inventaire respecte pagination et Drives partagés autorisés, conserve identifiant Drive, compte/espace, lien d’ouverture, révision et droits, et exporte les formats Google pris en charge.
- [ ] Le curseur de changements est enregistré après traitement durable des pages ; déplacements, suppressions et pertes d’accès sont réconciliés sans effacer l’historique local.
- [ ] Une perte d’accès invalide les fichiers, extraits, titres, preuves et réponses MCP associés avant toute restitution à cet utilisateur.
- [ ] Si la fraîcheur des droits n’est pas vérifiable, le cockpit signale l’incertitude et masque les contenus qui exigent cette vérification.
- [ ] Le connecteur transmet au service externe uniquement les opérations permises par l’utilisateur ; les réponses sont auditées et leurs issues incertaines vérifiées avant reprise.

## Tests automatisés

- Test unitaire : application des pages et curseurs de changement, et transitions d’accès.
- Test d’intégration : modification, déplacement, suppression, révocation et reprise de curseur avec environnement Drive de test.
- Test E2E : indexer un document, le révoquer dans Drive et vérifier sa disparition du parcours, de la recherche et de MCP.

## Documentation

- Décrire l’autorisation Drive, les périmètres, formats exportés, révocation et limites de fraîcheur.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), version 8, SRC-01 et SRC-02.

## Valeur utilisateur

Les documents Drive peuvent être retrouvés avec leurs liens et leurs droits d’origine, sans faire d’une copie indexée une autorisation permanente.

## Dépendances

- Story #010 — catalogue documentaire et recherche.
- Story #019 — conventions de connecteur et révocation des sources.
- Story #026 — stockage et révocation des jetons.