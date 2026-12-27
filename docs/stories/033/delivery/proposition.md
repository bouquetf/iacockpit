# [#033] Isolate legacy actions and preserve shared action history

Isoler legacy-actions. Préserver les actions partagées, les contrôles d’accès et le rejeu sans migration. Vérifier les sept tables après redémarrage et la révocation sur le second projet.

## État du candidat

[Cycle 001](../cycles/001/bilan.md) et [audit](../validation/2026-12-27-1337-7fba426/index.md) sur la base 7fba426. 142 Java, 80 web, 45 Chromium, sept contrôles axe, trois tests CI et quatre comparaisons errors-v1. [Guide](../../../functional/033.md) et [journal](../../../../CHANGELOG.md). Branche story/033, base et cible master 0745fbc9305d2218b3541423e60d4cad73174a65. Seul le verrou du workflow a changé en amont.

## Vérification conjointe locale

Simulation non publiée dans build/pair3233. Conserver infrastructure de #032 et la composition des lectures côté serveur. Ajouter legacy-actions et les deux contraintes de graphe, les marqueurs CI intermédiaires et combinés, ainsi que les deux entrées du journal. Les deux extractions restent des PR distinctes, #032 en premier. Rejouer le delta de #033 sur la cible effective.

Java 25, Gradle 9.9.4. verifyModules, quarkusBuild, checkstyleMain et checkstyleTest réussis en 112 s. 145 tests Java sans échec ni omission en 83 s. Trois tests ModuleReportTests ont réussi après conservation du diagnostic intermédiaire. Les 45 parcours Chromium passent en 46,2 s avec un sous-réseau dédié. Journaux locaux pair-pack.log, pair-test.log et pair-ui.log. Surveiller les dépréciations Gradle et les paquets répartis entre modules.

## Conditions avant fusion

Aucun commit propre, aucune preuve sur tête publiée. Préserver les originaux locaux et exclure chemins personnels, traces brutes et données privées des pièces partagées. Revalider sur copie propre la révision retenue et sa cible avec les diagnostics --combined --target <SHA-cible> --policy errors-v1 et les contrôles complets. Vérifier linéarité, SHA distant, Jenkins de confiance SUCCESS et promotion PASS avec preuves complètes. Attendre la décision humaine sur ce SHA et l’autorisation distincte de suppression des branches. Aucun automatisme de fusion.

Après intégration vérifier historique linéaire et parcours couverts, clôturer séparément et contrôler le nettoyage. En cas de régression proposer une PR inverse ciblée en préservant les dépendances partagées.

## Proposition de commit

```
refactor(domain): isolate legacy actions and preserve shared history

Refs: 033
```

## Revalidation locale séparée sur 0745fbc

Les commandes suivantes ont toutes renvoyé 0 dans le worktree de #033. Journaux gradle.log, web.log, ci.log et revalidation.log sous build/wave2.

- `gradlew.bat verifyModules quarkusBuild test --rerun-tasks --no-build-cache --max-workers=2` a validé 142 tests Java sans erreur ni omission en 152 s de build.
- `npm.cmd --prefix web test` a validé 80 tests dans neuf fichiers.
- `python -B -m unittest ci.test_build.ModuleReportTests` a validé les trois contrôles des diagnostics.

## Préparation du rejeu

Le delta du candidat combiné par rapport à la copie locale de #032 couvre 37 chemins hors métadonnées des cycles. Le contrôle git apply --check du fichier local build/wave2/after-032.patch réussit sur cette copie de #032. Recalculer après intégration si la cible diverge. Les contrôles sont indépendants des preuves à produire sur la tête publiée.
