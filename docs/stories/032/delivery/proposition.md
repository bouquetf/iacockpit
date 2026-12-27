# [#032] Decouple project management from actions

Extraire workspace et infrastructure et assembler les lectures des actions dans le serveur. Conserver les UUID, révisions, droits et rattachements lors du renommage et de la reprise du projet. Aucun changement de schéma ni de client généré.

## État du candidat

[Cycle 001](../cycles/001/bilan.md) et [audit](../validation/2026-12-27-1321-7fba426/index.md) sur la base 7fba426. 143 Java, 80 web, 44 Chromium, six contrôles axe et quatre comparaisons errors-v1. Réserve sur les six sondes Jenkins historiques, à distinguer du contrôle du SHA de la PR. [Guide](../../../functional/032.md) et [journal](../../../../CHANGELOG.md). Branche story/032, base et cible master 0745fbc9305d2218b3541423e60d4cad73174a65. Seul le verrou du workflow a changé en amont.

## Vérification conjointe locale

Simulation non publiée dans build/pair3233. Conserver infrastructure de #032 et la composition des lectures côté serveur. Ajouter legacy-actions et les deux contraintes de graphe, les marqueurs CI intermédiaires et combinés, ainsi que les deux entrées du journal. Les deux extractions restent des PR distinctes, #032 en premier. Rejouer le delta de #033 sur la cible effective.

Java 25, Gradle 9.9.4. verifyModules, quarkusBuild, checkstyleMain et checkstyleTest réussis en 112 s. 145 tests Java sans échec ni omission en 83 s. Trois tests ModuleReportTests ont réussi après conservation du diagnostic intermédiaire. Les 45 parcours Chromium passent en 46,2 s avec un sous-réseau dédié. Journaux locaux pair-pack.log, pair-test.log et pair-ui.log. Surveiller les dépréciations Gradle et les paquets répartis entre modules.

## Conditions avant fusion

Aucun commit propre, aucune preuve sur tête publiée. Préserver les originaux locaux et exclure chemins personnels, traces brutes et données privées des pièces partagées. Revalider sur copie propre la révision retenue et sa cible avec les diagnostics --combined --target <SHA-cible> --policy errors-v1 et les contrôles complets. Vérifier linéarité, SHA distant, Jenkins de confiance SUCCESS et promotion PASS avec preuves complètes. Attendre la décision humaine sur ce SHA et l’autorisation distincte de suppression des branches. Aucun automatisme de fusion.

Après intégration vérifier historique linéaire et parcours couverts, clôturer séparément et contrôler le nettoyage. En cas de régression proposer une PR inverse ciblée en préservant les dépendances partagées.

## Proposition de commit

```
refactor(workspace): separate project management from actions

Refs: 032
```

## Revalidation locale séparée sur 0745fbc

Les commandes suivantes ont toutes renvoyé 0 dans le worktree de #032. Journaux gradle.log, web.log, ci.log et revalidation.log sous build/wave2.

- `gradlew.bat verifyModules quarkusBuild test --rerun-tasks --no-build-cache --max-workers=2` a validé 143 tests Java sans erreur ni omission en 194 s de build.
- `npm.cmd --prefix web test` a validé 80 tests dans neuf fichiers.
- `python -B -m unittest ci.test_build.ModuleReportTests` a validé les trois contrôles des diagnostics.

## Réserve réseau réexaminée

Les six vérifications historiques bloquées au cycle 001 ont toutes réussi le 27 décembre 2026 après affectation explicite de plages réseau distinctes aux piles jetables. Le lanceur local build/wave2/lanes.py ajoute les sous-réseaux Compose et Docker et conserve les assertions. Avec la racine du worktree dans PYTHONPATH, `python -B build/wave2/lanes.py BuildTests` renvoie 0 en 2 883,852 s. Voir build/wave2/jenkins.log. Deux annulations, détection de défauts, isolation, perte et reprise d’un agent et redémarrage de l’observateur vérifiés. Aucune ressource résiduelle trouvée sous les identifiants de test.

La réserve de capacité réseau est levée sur cette installation avec ces plages. Les tests emploient TRUST bf0c614 et des révisions synthétiques. Le verdict antérieur est conservé. La preuve de livraison du SHA distant reste à obtenir.
