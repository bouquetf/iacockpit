# Story #025 : Importer un export Markdown du Space

**Lot :** Extension ultérieure, après les fondations de connaissances du lot 4

## Description

En tant qu’utilisateur, je veux importer le Space existant à partir de son export ChatGPT en Markdown afin de retrouver localement ses contenus utiles sans les ressaisir un à un.

## Critères d'acceptation

- [ ] Je peux sélectionner un ou plusieurs fichiers `.md` provenant d’un export du Space ; l’import conserve les originaux et leurs noms, provenance et empreintes.
- [ ] Avant écriture, le cockpit présente un aperçu des fichiers reconnus, éléments extraits ou proposés, liens et contenus non interprétés, ainsi que les conflits et doublons détectés.
- [ ] L’import n’exige pas de connaître à l’avance une structure Markdown non documentée ; les éléments non reconnus restent consultables comme source et ne sont ni supprimés ni convertis silencieusement.
- [ ] Les contenus importés deviennent des sources locales versionnées ; toute conversion en projets, actions, faits ou décisions est présentée comme proposition et nécessite confirmation explicite.
- [ ] Une validation applique une seule fois les éléments choisis ; rejouer le même export ne crée pas de doublons et un export modifié est présenté comme une nouvelle révision à rapprocher.
- [ ] Les conflits avec des données existantes sont affichés avant application ; aucune synchronisation continue ou écriture vers ChatGPT n’est impliquée.
- [ ] Les droits locaux et les contextes personnel/professionnel s’appliquent aux sources, éléments dérivés, index et liens importés.

## Tests automatisés

- Test unitaire : inventaire Markdown, empreintes, doublons et rapport d’éléments non reconnus.
- Test d’intégration : prévisualisation, validation partielle, rejeu idempotent et rapprochement d’une nouvelle révision.
- Test E2E : importer un export de test, conserver les sources inconnues, confirmer un élément proposé et vérifier qu’un deuxième import ne crée pas de doublon.

## Documentation

- Documenter les sources d’export acceptées, le processus d’aperçu/validation, les limites d’interprétation et la procédure de reprise.
- Référence : [spécification du cockpit](../../specification/specification.md), hypothèses résiduelles sur l’amorçage manuel et décisions ultérieures d’import ; [architecture de référence](../../reference/specification-cockpit-local.md), version 8 et décision ouverte sur la reprise du Space.

## Valeur utilisateur

Les contenus existants du Space peuvent alimenter le cockpit local de manière réversible et vérifiable, sans présumer du schéma de l’export ni remplacer les décisions déjà confirmées.

## Dépendances

- Stories #007, #010 et #011 — persistance, sources documentaires et connaissances avec provenance.
- Le format réel de l’export Markdown sera un échantillon de validation à fournir avant d’implémenter les règles d’extraction ; aucun format précis n’est présupposé ici.