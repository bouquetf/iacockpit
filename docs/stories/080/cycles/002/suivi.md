# Cycle 002 de la story 080

Deuxième tentative sur deux, le 2 janvier 2027 sur la branche
`story/080-automatic-resumption` et la base `4406f0edffcdc851df7b02df3bf63981b093ad1e`.
Le [plan](plan.json) reprend uniquement la tâche 002 après la
[réponse du demandeur](../001/transmis.md). Le journal IAFlow contient la
réponse `080-002-answer`, la fin du cycle 001 puis `080-002-start`.
Le premier essai de changement de cycle a été refusé car la session
précédente était encore ouverte. Aucune réécriture du journal.

Les [missions](missions.json) ont été contrôlées avant délégation. La
[conception](../../conception.md) et les [contrôles](../../qualite.md)
restent applicables. Aucune modification du lanceur, des droits ou des
conditions de certification prévue. Le lanceur sur le poste reste arrêté
pendant la correction et la validation.

Avant correction, la sonde du parent avec IAFlow local dans un dépôt
jetable, Git simulé et SQLite réel confirme B01. Une question ajoutée à
la dernière lecture de dépendance déclenche un appel au double de Codex
et une finalisation sur deux passages. Aucun agent réel ni compte distant.
La sonde en mémoire confirme une seule lecture du cockpit et une remise
acceptée à tort. Les deux sondes portent sur le code du cycle 001.

Après gel, les [preuves de 002](task-002.md) confirment 43 tests réussis
et deux avis favorables indépendants. La tâche a été renommée sans
modification du contenu. Seule la destination du lien a été actualisée
dans le bilan précédent. Aucun changement de verdict du cycle 001.

Pendant le cycle, le fichier privé de règles est passé de deux à sept
attentes. La story 081 prépare la couverture des autres sessions.
Conserver son travail et borner la réactivation au mandat confirmé.

Après les avis t2 et g2, le demandeur a choisi « Activer les sept règles
partagées, y compris #029, #060, #065, #076 et #081 ». Cette réponse
étend le périmètre initial de #075 et #079 après validation favorable.
Elle autorise la veille et la reprise de travaux locaux déjà autorisés,
sans accorder de nouveau droit sur ces stories. La configuration partagée
contient désormais aussi #083, hors de ce choix. Maintenir son fichier
`STOP` et vérifier séparément la copie à sept règles d’empreinte SHA-256
`b3f61ad7acbcf6bec0b85ca04a07ec7f30587ad41bb100c2c9a98705b3cd23da`.
Un seul processus actif, aucun second registre à démarrer en parallèle.

## Validation et remise en service

L’[audit indépendant](../../validation/20270102-123033-4406f0e/index.md)
confirme le GO sur les quatre critères et quinze exigences. Les avis t2
et g2 ont été obtenus séparément. v2 a assuré les autres passes en série.
Le contrôle strict donne le code 0, aucune fiche ouverte. Le
[résultat du cycle](resultat.json) est RENDRE, tâche 002 clôturée.

Après GO, le parent a comparé les sept règles à leurs attentes IAFlow
actives et aux entrées communes du plan étendu. Aucune réservation ou
instance concurrente trouvée. Les copies des modules et du plan à sept
règles ont été vérifiées par SHA-256. Le contrôle `check` sur le poste a
retrouvé les sept attentes, sans décision en cours et sans réservation.

Le 2 janvier à 12 h 33 (Paris), démarrage du seul lanceur local sous
`--watch` dans le sous-dossier privé `active-080`. Le premier passage
et le contrôle du processus confirment cinq attentes externes (029,
060, 065, 075 et 076) et deux dépendances absentes (079 sur 075 et
081 sur 080). Aucun appel à Codex ou à Jenkins pour ces travaux, aucune
base de réservation créée. La configuration partagée reste sous `STOP`.
Avant toute migration, arrêter l’instance active et rapprocher son registre.
Pas de démarrage automatique à l’ouverture de session Windows.

Le [guide fonctionnel](../../../../functional/080.md) et les
[nouveautés](../../../../../CHANGELOG.md) sont liés dans les deux sens.
Le contrôle `changelog.py 080` avec `--check` donne le code 0, entrée unique.
La décision de livraison reste distincte du GO et de la reprise locale.
