Cycle 004 sur story/062, 0178e43. UI obligatoire. Suivi du cycle 003 et inventaire build/suite4/initial.txt conservés. 006 déjà réalisée, qualification partagée suspendue à 007. Accord utilisateur sur 007 puis qualification complète. Une seule passe complète après revue, sur pile isolée. Budget dans missions.json.

## Candidat de validation

À 1 h 45, fixaccessibilite624 a repris uniquement web/tests/e2e/ui.test.ts. Les traces 003 montrent Story tracking au quatrième Tab. Les contrôles check et lint passent. qaaccessibilite624 et qaincrement624 autorisent la validation mais attendent la preuve réelle de l'aller-retour clavier. Le fichier testé porte l'empreinte 053383a93e7da0d287afe2e2c13ffe991ba7fc1ca5ce5a4841738b2088869ff7. Pas de modification de contrat ou de référence visuelle.

Le plan local a été synchronisé en révision 9 puis 10 après revue. Le précédent XML ciblé a été remplacé par la suite complète du cycle 003. Sa version de 23 h 13 UTC, quatre tests sans omission, est archivée sous build/suite4/xml. Les journaux du cycle 003 sont réutilisés pour le périmètre inchangé du suivi. Le contrôle des diagnostics a refusé la réutilisation web. TypeScript et ESLint ont été exécutés à nouveau sur 53 et 38 fichiers. Les quatre paires errors-v1 passent après cette collecte. Réservation confiée à qaexecution624 sur build/suite4/ready.json pour une suite commune complète, sans autre lancement.


## Validation du 28 décembre 2026

Les commandes npm.cmd --prefix web run check, npm.cmd --prefix web run lint, npm.cmd --prefix web test, .\gradlew.bat --offline --max-workers=2 --no-build-cache --rerun-tasks build et powershell.exe -NoProfile -File build/suite3/ui.ps1 terminent à 0 en 1,97 s, 1,98 s, 6,66 s, 135,07 s et 267,89 s. La copie de web/scripts/validate-ui.ps1 ajoute le réseau isolé de build/next062/lanes.yaml. La réservation unique de la révision 10 et les rapports sont sous build/suite4/full. Début à 1 h 50 et fin à 1 h 57. Pas de modification des références. Le registre comporte des missions réservées. Les durées individuelles non relevées et coûts restent inconnus.

| Exigences | Résultat et preuve |
|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | Clavier et adaptation attendus. ui.log cas 10, 11, 29 et 34 réussis. Tab et Maj+Tab entre suivi et édition, puis action et conflit. |
| NFR-A-004 NFR-A-005 NFR-A-011 | Messages, contraste et absence de violation attendus. Mesures réutilisées sur composant inchangé, contraste minimal 7,79 pour 1 et aucun constat axe sur le panneau dans build/suite3/stream/run3.log. Région live modifiée une fois, lecteur d'écran physique non testé. |
| NFR-S-001 NFR-S-003 NFR-S-007 | Refus avant lecture. Cas 10 et 11, GET 403 après révocation puis 200 sur la liste. Droits simulés. |
| NFR-S-002 NFR-S-006 | Isolement et confidentialité. Marqueur absent des 74 lignes de la sonde 003 et des réponses. Projet Compose temporaire retiré. |
| NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 | Reprise sans doublon attendue. 15 tests Python de build/suite3/target, panne et reprise dans la sonde, fraîcheur observée 4 903 ms sur un essai. |
| NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | Zéro régression obligatoire. Quatre paires sans diagnostic, 38 tâches exécutées dont verifyModules, 160 tests Java, 94 Vitest, 48 Chromium sans omission. Relecture qastatique624 favorable. Inspections IDE non mesurées. |
| NFR-C-006 | Candidat et réservation concordants dans build/suite4/inputs.json et full/reserve.json. Les preuves synthétiques du cycle 003 sont reprises sur le produit inchangé. Seuls les tests clavier ont changé. |


Avis favorable de qanavigation624 sur les cas 10, 11, 29 et 34. Les deux tests de suivi repositionnent le focus avant la liste, les deux tests d'action parcourent réellement les commandes. Temps de mise à jour après dépôt du JSON de 4 838 et 4 833 ms. Quatre packages répartis entre modules signalés par Quarkus. Le rapport Playwright de iac-ui-352f510f6c24 et les empreintes des journaux restent dans build. Renommage des consignes vérifiées avant audit.


## Audit et limites

L'[audit](../../validation/2026-12-28-0202-0178e43/index.md) de storyvalidation624 confirme la perte du verdict de cycle en l'absence de rattachement vérifié à une révision. La protection des preuves doit être maintenue. B05 et V01 levés. Contrôle strict B06 vers 008 et exemple HTTP. Aucun changement de documentation fonctionnelle. Les passes locales partagent le contexte du validateur. qagovernance624 confirme les 29 fichiers applicatifs et les 17 empreintes des journaux, sans dépassement de mandat relevé. Les journaux primaires sont conservés en complément des attestations de ready.py. Gradle a été téléchargé dans la construction UI. Les accords sont consignés au suivi, sans attestation indépendante.


La synthèse indépendante qasynthese624 reproduit B06 sur la même tentative et confirme les 11 documents et les 29 fichiers applicatifs du candidat. Les contrôles javac, Checkstyle, TypeScript et ESLint comptent respectivement 80, 80, 53 et 38 fichiers sans diagnostic. Les notifications JVM relatives à l'accès natif et au partage des classes sont distinctes de ces compteurs. Les effets visuels de B06 restent à vérifier.
