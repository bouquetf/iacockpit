# 086 – Solliciter automatiquement l’attestation indépendante

En tant que responsable de livraison, je veux que le workflow demande directement l’attestation au service habilité et réserve les interventions humaines aux exceptions et aux décisions de livraison.

## Dépendances

La vérification de promotion repose sur [073](../073-done/story.md). L’exploitation exige un service indépendant qualifié et habilité. Une installation d’observation ne satisfait pas ce prérequis.

## Critères d’acceptation

- C1. Pour toute nouvelle PR nécessitant une attestation, précontrôler le service avant qualification. Après succès Jenkins, lui soumettre automatiquement la tentative vérifiée sans saisie d’empreinte.
- C2. Rattacher la demande et le retour à la PR, à l’installation, aux deux révisions, au build, à la tentative et aux preuves exactes. Réconcilier une reprise avec la même demande. Refuser toute réponse périmée, ambiguë, révoquée ou substituée.
- C3. Vérifier la promotion en lecture seule sur le reçu indépendant. Aucun droit TEST, fusion, retrait ou déploiement. Conserver les décisions humaines distinctes. Ne jamais approuver une preuve à partir du candidat ou d’une observation.
- C4. En cas d’indisponibilité, de refus ou d’attente, publier une cause exploitable et la condition de reprise. Ne pas redemander les mêmes décisions. Conserver la voie humaine explicite de secours, les dossiers historiques et les exemptions documentaires vérifiées.

- NFR: NFR-S-002 NFR-S-006 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-009 NFR-C-006 NFR-C-007 NFR-C-010 NFR-W-001 NFR-W-002 NFR-W-005 NFR-W-007 NFR-W-008
