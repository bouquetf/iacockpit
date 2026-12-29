# 002 · Vérification des installations Java 25

Le projet demande temurin-25. Sur Windows, la table IntelliJ IDEA 2026.3 référence l’installation Temurin 25.0.5.1 de l’IDE. JAVA_HOME utilise le JDK Temurin 25 de Scoop. La lecture de la table réelle et un second essai avec une table synthétique pointant vers la jonction Scoop réelle réussissent. Aucune modification des installations, de la table personnelle ou des préférences locales.

La sonde avec --ide-jdk-table et --probe-gradle confirme le SDK déclaré, JAVA_HOME, le lanceur et le démon Gradle 25, les réglages du projet et les dépendances web. Elle retourne 1 car la JVM Gradle de l’IDE est implicite et les cinq plugins ne sont pas attestés sur ce worktree.

La revue a reproduit une bascule de current de 25 vers 21 pendant la lecture. Le contrôle utilise désormais la cible résolue, refuse une bascule et traite une boucle de liens comme une indisponibilité. Les dix tests ciblés passent après correction.

Les témoins isolés du cycle 004 utilisent l’image JVM du [relevé](../004/measurements.json). Le JDK de l’image locale eclipse-temurin:25-jdk, identifiant sha256:a3004be8af9de358fb952d3535a3c3475d16d32430b9dff29f91a6fb8f9c8677, est copié dans un volume jetable, monté en lecture seule puis retiré. Java et javac indiquent 25.0.5.1. La compilation du témoin avec --release 25 réussit. La table Linux temporaire contient les racines renvoyées par java --list-modules. Les premiers essais avec SDK hérité ou explicite échouent à l’inspection, code 1, temurin-25 introuvable. Aucun rapport validé sur ces essais. Réseau none, aucune publication.

## Contre-épreuve après initialisation

Dans deux conteneurs neufs avec SDK hérité, un par état, javac --release 25 compile le témoin. Après le premier refus temurin-25 not found, une seconde invocation identique de la commande inspect, dans le même environnement, écrit ses XML dans un autre dossier. Les deux secondes invocations réussissent, code 0 et Done sans message de SDK invalide. Les [empreintes et occurrences](java.json) portent exclusivement sur ces deux succès. Les sept alertes désignent src/Example.java et correspondent aux règles, nombres et gravités des témoins du cycle 004. Les journaux signalent toujours des tentatives bloquées vers buildserver.labs.intellij.net et download.jetbrains.com. Le premier démarrage reste défaillant et aucune généralisation à des sources réelles ou à d’autres langages n’est autorisée.
