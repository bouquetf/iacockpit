---
name: project-build
description: Construire IA Cockpit avec le wrapper Gradle et Java 25.
---

Depuis la racine du worktree attribué, suivre le [guide de construction](../../../docs/functional/030.md).
Vérifier le JDK 25 du lanceur et du daemon avec `./gradlew --version` ou
`.\gradlew.bat --version`. Vérifier Node, npm et Docker avant le build.
Exécuter `./gradlew build` ou `.\gradlew.bat build`. Rapporter le SHA,
les résultats, le chemin du paquet et les limites. Un build local ne suffit
pas pour la promotion. Ne pas reconstruire un paquet à déployer.
