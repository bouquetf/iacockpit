# Cycle 001

Base de travail `4406f0edffcdc851df7b02df3bf63981b093ad1e`, branche
`story/080-automatic-resumption`. Aucun changement préexistant dans ce
worktree. Préserver les travaux des autres sessions dans la racine principale.

- Les missions de préparation m0 à m3 ont vérifié le périmètre, le contrat
  et les critères de [qualité](../../qualite.md). Voir la [conception](../../conception.md).
- Le rappel à distance n’a pas accès au dépôt local. Le coordinateur porte
  le lanceur sur le poste, séparément de la logique de réservation de m4.
- L’essai IAFlow 0.10 dans un dépôt jetable confirme que `phase.changed`
  avec `resume.ready` conserve la causalité et lève l’attente externe.
- Le contrôle réel en lecture seule distingue `external_pending` pour 075
  et `dependency_missing` pour 079. Aucune réservation réelle à cette étape.
- JAVA_HOME est en version 25. IDE, Gradle et Web hors périmètre de la
  modification Python, plugins non vérifiés. Aucun lancement Jenkins.
- Relecture après correction et [reçu de la tâche](task-001.md). Les 41 tests
  ciblés passent. Le lanceur privé est actif, le premier relevé confirme les
  deux attentes. Le rappel distant existant évite les reprises concurrentes.
  Les sources des autres stories restent dans leurs espaces respectifs.
- L’audit a démontré qu’une décision peut survenir pendant la dernière
  lecture Git. Arrêt du lanceur demandé par le parent via `STOP`. Aucune
  réservation effective. Attendre la correction et sa validation avant
  toute remise en service.
- Arrêt du processus vérifié après le délai de veille. Aucune base
  de réservation créée sur le poste. Le contrôle strict confirme la
  correspondance B01 vers 002. Le cockpit affiche le verdict NO GO et la
  question `080-002-scope`. [Bilan du cycle](bilan.md).
- [Transmission et réponse](transmis.md) enregistrées au début de la reprise.
