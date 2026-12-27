# Story #005 : Indexer des sources locales et retrouver leurs preuves

**Lot :** 4

## Description

En tant qu’utilisateur, je veux indexer un dossier documentaire Markdown autorisé et rechercher ses passages afin de retrouver une décision avec sa preuve.

## Critères d'acceptation

- [ ] Je peux autoriser explicitement un dossier local ; l’adaptateur le lit en lecture seule et enregistre l’identité, la révision, l’emplacement ouvrable et les droits de chaque document.
- [ ] L’extraction conserve un repère de passage et la version du document ; un fichier modifié produit une nouvelle révision et un échec d’extraction est signalé, pas interprété comme un document vide.
- [ ] Une recherche plein texte puis sémantique retourne des passages citables avec leur source, révision et emplacement ; les droits sont vérifiés avant de restituer titres, extraits ou résultats.
- [ ] Les embeddings sont calculés par le modèle local via la passerelle ; l’index vectoriel est dérivé et reconstructible depuis les sources autorisées.
- [ ] La panne de l’indexeur ne rend pas les faits structurés inaccessibles ; un calcul tardif sur une ancienne révision ne remplace pas une projection plus récente.
- [ ] Une révocation ou suppression enregistrée retire immédiatement le contenu des résultats servis, même si la reconstruction de l’index est en attente.
- [ ] Indexer par événement après transaction et réconcilier par inventaire périodique. Vérifier version, statut et droits avant de servir un passage. L’index pgvector est reconstructible.
- [ ] En cas de panne de la passerelle, l’indexeur ne peut plus atteindre les originaux. Une panne du runner n’interdit pas la lecture des documents autorisés (GW-02, UI-01).

## Tests automatisés

- Test unitaire : extraction Markdown, repères, révision et comportement sur fichier invalide.
- Test d’intégration : indexation incrémentale, recherche autorisée, retrait immédiat et reconstruction des projections.
- Test E2E : trouver une décision par paraphrase, ouvrir le passage cité puis vérifier son exclusion après révocation.
- Test de régression : reconstruire après changement de modèle, mesurer dimension et présence parmi les cinq premiers résultats sur terme rare et paraphrase.

## Documentation

- Documenter les dossiers autorisés, les formats pris en charge, les états d’indexation et la reconstruction.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), versions 4, SRC-01, KB-03, SRCH-01 et GPU-01.

## Valeur utilisateur

Les réponses documentaires deviennent vérifiables et restent limitées aux sources auxquelles l’utilisateur a accès.

## Dépendances

- [Story #003](../003/story.md) — Préserver et restaurer les données locales.
- [Story #034](../034-done/story.md) — Dialoguer avec un modèle local sans sortie implicite.
