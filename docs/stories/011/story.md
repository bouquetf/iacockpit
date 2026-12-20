# Story #011 : Consigner des connaissances avec leur provenance

**Lot :** 4

## Description

En tant qu’utilisateur, je veux transformer une discussion ou une source autorisée en connaissance traçable afin de réutiliser une décision sans confondre fait confirmé, hypothèse et proposition.

## Critères d'acceptation

- [ ] À ma demande, le système peut présenter les faits, décisions, engagements, hypothèses et questions ouvertes extraits d’un contenu autorisé ; rien n’est validé automatiquement sans mon accord.
- [ ] Une connaissance conserve un identifiant, un statut, une révision, une provenance (source et passage), une date, un périmètre d’accès et ses liens aux projets concernés.
- [ ] Je peux proposer, confirmer, corriger ou retirer une connaissance ; une correction fondée sur une révision périmée signale le conflit et conserve la dernière version validée.
- [ ] Les contradictions restent visibles avec leurs sources jusqu’à leur résolution ; une révocation ou la disparition d’une preuve n’est pas masquée par un résultat d’index ancien.
- [ ] L’interface et les clients MCP autorisés consultent les mêmes objets et révisions via les opérations de la passerelle ; le chargement d’un skill ne confère pas de droits supplémentaires.
- [ ] Une action demandée « à archiver avant clôture » ne peut être marquée achevée qu’après confirmation de l’enregistrement de la fiche.

## Tests automatisés

- Test unitaire : transitions de statut, validation des preuves et maintien des contradictions.
- Test d’intégration : deux corrections concurrentes, idempotence des événements et lecture cohérente via API/MCP.
- Test E2E : confirmer une décision, la retrouver par paraphrase depuis un agent autorisé et ouvrir son passage de preuve.

## Documentation

- Documenter les statuts des connaissances, les opérations de confirmation/correction et les schémas MCP exposés.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), UC-07, UC-08, UC-12, KB-01, KB-02, KB-03 et NAV-01.

## Valeur utilisateur

Une information issue d’une discussion devient une référence réutilisable, vérifiable et corrigible plutôt qu’une assertion opaque du modèle.

## Dépendances

- Story #001 — projets et identifiants stables.
- Story #010 — sources, révisions et preuves documentaires.