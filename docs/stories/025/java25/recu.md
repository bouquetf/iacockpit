# Migration Jenkins vers Java 25

Le 23 décembre 2026 de 00 h 22 à 00 h 31, sur ci/java25 à e98a39c, les missions jenkins25 et reviewci25 ont porté sur ci/compose.yaml, ci/jenkins/Dockerfile et ci/README.md. Les deux images officielles verrouillées par empreinte utilisent Temurin 25.0.5.1. Le contrôleur reste en version 2.580.3 et les plugins sont inchangés.

Sur Docker Linux amd64, les vérifications de version dans le cluster jetable, python -m unittest discover -s ci -v et python -m ci measure ont réussi. 29 tests, 8 admissions, pic de deux, maximum de 1,989 s échauffement inclus. Voir les traces locales build/validation/java25 dans la copie de migration. La revue en lecture seule confirme le diff et les preuves. Le coordinateur a ensuite contrôlé les 21 fichiers CI avec PyCharm et le profil versionné, aucun diagnostic dans le périmètre.

La CI suit les métadonnées des révisions. Les builds applicatifs sont vérifiés séparément. La réserve M03 reste inchangée.
