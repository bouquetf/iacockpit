# Migration Java 25 et reprise de l’inspection

Le 23 décembre 2026 à partir de 00 h 22, sur story/030-gradle avec incrément local, missions gradle25 et review25 (session review25g), contextes distincts. Base initiale e98a39c, socle Java 25 c944e80 et base commune actualisée bd9d74e. La migration explicite remplace les consignes Java 21 des anciens cycles. Les rapports et tâches terminées conservent leurs conditions d’origine.

## Export reçu

[Relevé initial](inspection1.json) de 22 XML, profil Project Default. Sur le périmètre de l’incrément, trois avertissements faibles AvoidApplyPluginMethod dans build.gradle.kts aux lignes 8, 9 et 36 et un PyShadowingNamesInspection dans tools/verify_modules.py ligne 69. Les neuf signalements TYPO concernent les identifiants iacockpit et isready dans compose.yaml et settings.gradle.kts. Les deux erreurs CSS globales concernent les modèles talk-deck hors périmètre.

Les plugins sont désormais déclarés dans leurs modules, les conventions passent par withPlugin et verifyModules est intégré au script racine. Le script séparé est sauvegardé localement sous build/validation. La variable Python est renommée. Le profil de contrôle est inchangé. Le premier export précède ces corrections. Les [empreintes actualisées](empreintes.json) couvrent les onze fichiers techniques présents et le profil. Deux fichiers Java ont quitté leur chemin initial. Une nouvelle inspection est nécessaire pour conclure la tâche 002.

## Vérifications

- Build Gradle du socle et du candidat sur Temurin 25.0.5.1. Pour chacun, 99 tests sans échec ni omission et 63 classes de version majeure 69. Le socle a été rejoué avec QUARKUS_HTTP_TEST_PORT=0 après conflit de port. Le lanceur Gradle signale l’accès natif de sa dépendance native-platform. Checkstyle ne relève aucun diagnostic dans le candidat.
- verifyModules réussit. Les scripts invalid-conventions.init.gradle.kts et cycle.init.gradle.kts provoquent les refus attendus, codes 1. La vérification TypeScript et ESLint réussit.
- Le coordinateur a actualisé la référence du script vers le dernier socle mono-module Java 25. La commande python -B tools/verify_modules.py build/validation/java25/reference-c944e80 --self-test retourne 0. OpenAPI et huit fichiers sont identiques. Une ressource manquante est détectée. Le répertoire temporaire Windows a requis une exécution hors bac.
- Les deux images Docker ont été construites et leur runtime Temurin 25 vérifié. Sur une pile Compose temporaire, PostgreSQL et l’application multi-module sont sains, la sonde répond UP et la page racine HTTP 200. La pile et son volume de test ont été retirés. Les autres services ont été préservés.
- npm.cmd --prefix web test, 76 succès sur 9 fichiers. powershell.exe -NoProfile -File web/scripts/validate-ui.ps1, 39 parcours Chromium réussis en 28,9 s, code 0, aucune référence visuelle actualisée. Rapport local build/validation/iac-ui-a97b5db9cf50/html/index.html.
