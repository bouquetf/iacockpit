# Reprise de la story 063

État précédent et modifications locales préservés. Seules les tâches du plan sont autorisées. Aucun engagement de livraison. [Préparation](../../preparation/missions.json).

- [Tâche 002](task-002.md) validée.

La mission a633 inclut ci/jenkins/Jenkinsfile pour distinguer la preuve du démarrage effectif de la description écrite avant soumission. Aucun changement de décision #027.

La mission a633 puis retry633 vérifient le démarrage effectif via ci/isolation.py et le script de confiance ci/runner/step.sh. La première preuve du client Docker seul a été jugée insuffisante par r633.

- [Tâche 003](task-003.md) validée.

- [Tâche 004](task-004.md) validée.

## Qualification isolée

La première sonde isolée de 005 sur la révision 10 a échoué à l’étape history. Les diagnostics privés build/next063/key.log, matrix.log et logout.log ont révélé un menu du compte actif. Entrée sur le lien du build entraînait une déconnexion au clavier, alors que le pointeur fonctionnait. Après la revue r635 et la reprise retry635, la navigation part de l’historique du job, ferme le menu par Échap et vérifie le focus. build/next063/matrix3.log montre quatre passages sur un vrai build limité aux métadonnées, contraste minimal de 8,89 pour 1 et deux contrôles axe sans violation. Ce résultat ne vaut pas validation des autres types de build.

Le candidat b2423efe de la révision 10 a été remplacé par dc0fa5c3d3c6d93974ea1ba8a144dcd9e797aef2d2d9d6b5b8a85ae8df7c2c6c en révision 11. check635 a confirmé les deux empreintes et autorisé la qualification ciblée. Le coordinateur a vérifié les plages 10.232.204.0/24 et les images, réservé les réseaux isolés et conservé les inventaires dans build/reprise. L’image préparée avec les dépendances épinglées du projet est sha256:947c55089e307aa240fffb2dba4bca781ca34f66be549a55a0ac40296db3f204. Le lanceur privé build/next063/probe.py utilise les tests réels en imposant les plages disponibles et l’image réservée. Aucune intervention sur les services personnels ni décision de promotion. La mention de #028 dans l’objectif commun du plan ne s’applique pas à cet espace.

Les trois scénarios ont été lancés par le coordinateur après avis indépendant. build/next063/final-metadata.log code 0 en 33,495 s. final-build.log code 1 pour deux scénarios en 406,792 s. Le test d’interruption passe avec une tentative suivante, puis le premier build de l’historique réussit les six étapes et le manifeste. La page affiche 60,05 pour la couverture Java et une valeur indisponible pour le web. L’assertion de ci/test_build.py ligne 516 échoue. Les comparaisons ultérieures, la navigation vers l’échec, les droits croisés et l’expiration ne sont pas démontrés. Ne pas diffuser les journaux bruts qui peuvent inclure des pages HTML.

L’étiquette temporaire a été retirée après vérification de son empreinte. Les inventaires avant et après de build/reprise correspondent, zéro différence pour les conteneurs, volumes et réseaux. La qualification générale reste suspendue. La mission exec635 réservée n’a pas été utilisée, le coordinateur a exécuté directement ces essais ciblés.

- [Tâche 005](task-005.md) ouverte.
