# 051 — Révision If-Match

Sur a9341fc avec changements locaux. Mission patch (fix_backend), contrôle inc51 (qa_increment), relecture r51 (qa_robustesse). Le test paramétré ActionResourceTest couvre aussi le projet. Il contrôle la révision 12, la représentation, les liens et le nombre d’audits. Les opérations de projet, d’action et de lien passent par le même analyseur dans core/IfMatch.java appelé depuis ProjectResource et ActionResource.

| Commande Java 21 | Code | Résultat |
| --- | --- | --- |
| `gradlew.bat test --tests '*ActionResourceTest.modificationRequiresIfMatch'` avant correction | 1 | Quatre échecs. Deux 200 et deux 204 au lieu de 400. |
| `gradlew.bat test --tests '*ResourceTest'` | 0 | 42 tests action et 22 projet. Les formes non valides sont refusées sans mutation. |
| `gradlew.bat build --warning-mode all` | 0 | Build en 70 s, 8 tâches exécutées, 10 à jour. Checkstyle principal et tests réussis. Notification externe de partage de classes OpenJDK. |

Preuves locales dans `build/validation/m29-010` et `build/validation/build010.log`. Avis favorable ciblé des deux relectures. Vérifier le profil IntelliJ avant clôture. Les valeurs numériques simples ou entourées d’une paire de guillemets restent acceptées.
