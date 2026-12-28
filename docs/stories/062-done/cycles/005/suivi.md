Reprise du 28 décembre à 2 h 10, story/062 sur 0178e43. Corriger B06 en 008 et requalifier 001 sur la suite complète UI. Inventaire build/suite5/initial.txt. Préserver les travaux existants. Budget défini par mission, une suite finale sur pile isolée après revue et réservation. Aucun envoi.

## Reproduction et conception

Sur story/062, 001 reste en attente de 008. Le cycle 004 avait montré sur une story ouverte la perte du verdict lorsqu'un SHA CI arrivait pour la même tentative. La reprise autorisée traite séparément le résultat de cycle et l'identité de la révision. Contrat concerté avant les changements Java et UI. Les empreintes intermédiaires backend, contract et inputs ont été synchronisées en révisions 11, 12 et 13 du plan. L'inventaire initial se trouve sous build/suite5.

backend625 a reproduit la perte du verdict. Les tests Python ont ensuite réussi (18). contract625 a régénéré le client depuis le schéma Java en copie isolée après le test rouge du lecteur. Six tests Java verts. interface625 a ajouté les états non rattachés aux deux largeurs, cinq tests Vitest réussis après reproduction. Les commandes et sorties sont sous build/suite5. Pas de modification des seuils. inc625b confirme ces résultats.

robust625 a reproduit une autre incohérence sur la même attribution. Le résultat lu plusieurs fois peut changer entre le verdict et la preuve. L'unique reprise ciblée est confiée à atomic625. Aucune suite complète lancée sur le candidat intermédiaire. Les rapports des quatre outils, collectés en copie isolée sous build/reprise625 à la racine du dépôt, ne sont réutilisables que si tous les fichiers couverts et les configurations concordent.


## Reprise ciblée

Les preuves build/suite5/atomic montrent trois échecs de reproduction puis 21 tests réussis. Chaque plan et résultat est décodé, rapproché de Git et haché à partir d'une seule lecture. La cohérence porte sur chaque fichier. Le temporaire est retiré même si le remplacement échoue. La version précédente est préservée.

Le candidat d868b2a5 de build/suite5/final.json correspond à la révision 14 du plan local. Vérification du 28 décembre à 2 h 29 dans build/suite5/target. Les commandes de la consigne 008 réussissent, Python 21 tests en 1,63 s, Gradle 6 tests ciblés en 18,22 s (5 tâches exécutées, 26 à jour), check en 2,65 s, lint en 2,81 s, Vitest 5 tests en 2,89 s. Les diagnostics sont comparés sur les sources compilées et les configurations identiques. La collecte réelle sur deux projets synthétiques, le témoin CI et la reprise après panne doivent être vérifiés avant le gel. La sonde de build/suite5/stream étend celle du cycle 003 à la vérification du rattachement du verdict.


## Candidat et intégration du 28 décembre

Les missions de [ce registre](missions.json) sont réalisées séparément. inc625b a examiné l’incrément, verify625 la reprise atomique et trace625 le rattachement des preuves. Les 49 fichiers du client concordent avec la génération isolée du contrat, lui-même contrôlé avec l’application construite. La validation porte sur le contenu local d868b2a50f0a37c00e9b5e5461b1a6dee4e7917e7e457ef4207210f1c83702de, 29 fichiers applicatifs recensés dans build/suite5/final.json, base 0178e4379410b3e75679900dbd180ee581db6d3c. Les anciens journaux intermédiaires ne certifient pas ce contenu. static625 confirme quatre comparaisons errors-v1, javac 25 et Checkstyle 76 vers 80 fichiers, TypeScript 45 vers 53, ESLint 34 vers 38. Zéro erreur ou avertissement mesuré. Les configurations normalisées et sources couvertes sont identiques à la collecte, la dernière correction Python est contrôlée séparément. JetBrains non mesuré.

Dans build/suite5, commandes depuis la racine du worktree, PYTHONPATH à la racine. powershell.exe -NoProfile -File build/suite5/stream/live.ps1, code 0 en 174,016 s. Contrôle du collecteur réel suivi de GET depuis Chromium sur pile jetable avec double CDI d’autorisation, deux projets synthétiques et deux stories. Le fichier stream/run.log conserve les mesures. Après le gel, complément isolé en lecture seule du même candidat. La sonde unbound/live.ps1 échoue en 33,55 s car elle interdisait aussi le lien interne légitime. powershell.exe -NoProfile -File build/suite5/keyboard/live.ps1 vérifie exactement cette ancre et le contenu vide, code 0 en 26,74 s. Chaque pile revient à zéro ressource propre.

| Exigences | Résultat attendu et observé | Preuve sous build/suite5 |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 | Accès et retour au clavier, noms et rôles. Tab et Entrée depuis le chargement jusqu’au projet, Story tracking et #001. Maj+Tab et Tab reviennent à la ligne, centre visible aux deux largeurs. Arbre ARIA du panneau enregistré. | keyboard/run.log, stream/run.log |
| NFR-A-004 NFR-R-004 NFR-R-005 | Erreur textuelle et reprise. Après 503 le contenu revient. Après 403 le panneau protégé disparaît et le focus rejoint Tracking unavailable. Une mise à jour DOM du résumé par fusion et largeur. | stream/live.cjs et run.log |
| NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 | Minimum 4,5 et aucune violation. Contraste minimal 7,79. Axe sans violation ni indétermination sur GO lié et verdict non rattaché à 320 et 1280 px. Sur ce dernier, texte de 14 à 28 px sans débordement horizontal. | stream/run.log, keyboard/run.log, web/tests/e2e/Tracking.test.ts |
| NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-006 NFR-S-007 | Passerelle et cloisonnement. 200 puis 403, aucun événement étranger, no-store, marqueur absent des réponses et des 74 lignes applicatives et base, 22 lectures navigateur sans mutation dans la sonde de flux. | stream/run.log, tests Java et pile dédiée |
| NFR-R-001 NFR-R-002 NFR-C-006 | État persistant préservé et rejeu idempotent. Aucun transfert de preuve au SHA inconnu sur double signal. Verdict conservé en 137 ms. Fusion observée en 794 et 295 ms, seuil 6 s. Tentative suivante sans héritage. Péremption à 15 001 ms, retrait du lien à l’expiration. | stream/live.py, stream/run.log, atomic |
| NFR-Q-001 NFR-Q-007 NFR-Q-009 | Compilation, types, lint, frontières et non-régression. Tests Python, Java, Vitest, architecture et quatre comparaisons. Trois échecs de reproduction atomique puis 21 succès. | atomic, target, full, build/validation062 |
| NFR-Q-006 | SOLID sépare la collecte, la lecture autorisée et le rendu. DRY réutilise le libellé et la lecture par fichier. KISS distingue deux verdicts optionnels. YAGNI évite une nouvelle opération ou un stockage parallèle. | tools/tracking.py, TrackingReader, ProjectTracking.tsx |

Les mesures de latence sont ponctuelles avec sondage de 5 s. Aucune conclusion de charge, de restitution vocale physique ou de conformité globale. Le double CDI ne constitue pas un essai du fournisseur d’identité réel. Le grossissement de texte est CSS.

## Suite partagée

exec625, JDK 25.0.5.1, python -B build/suite5/snapshot.py final, puis python -B tools/validation_plan.py build/suite5/ready.json --reserve 15, une seule action start, 27 preuves vérifiées avant et après. Voir full/reserve.json et full/*.status. La copie de la synthèse initiale est summary-at-start.json. Les compléments de suivi ultérieurs sont documentaires.

Le 28 décembre de 2 h 34 à 2 h 39, tous les codes sont 0. npm.cmd --prefix web run check (2,31 s), npm.cmd --prefix web run lint (2,63 s), npm.cmd --prefix web test (95 tests, 8,35 s), .\gradlew.bat --offline build --max-workers=2 --no-build-cache --rerun-tasks --warning-mode all (38 tâches, 162 tests, 21 XML, 122,90 s). Cinq sous-modules sans tests locaux. Avertissements de chargement natif, partage JVM et quatre packages Quarkus répartis. powershell.exe -NoProfile -File build/suite3/ui.ps1, copie de web/scripts/validate-ui.ps1 à réseau isolé, couches Docker réutilisées, 48 sur 48 en 144,15 s sans omission ni instabilité. build/validation/iac-ui-0ed70b792937/results.json et html/index.html. Suivi en 4 818 et 4 827 ms, sous les 6 s. Nettoyage confirmé. access625 avait demandé le complément axe B06, désormais disponible. security625 favorable, avec réserve de portée sur l’absence de deux propriétaires et du fournisseur réel.


read625 confirme la requalification 001 et la correction 008 sur 29 fichiers applicatifs, 17 pièces finales et 21 XML. access625 a revu le complément avec avis favorable. nav625 confirme la navigation sur Alpha et B à 320 px depuis Story tracking jusqu’à Edit Review, retour clavier, réponse 204 et conflit 412. Les cibles tactiles et le lecteur vocal ne sont pas certifiés. Correspondance NFR manuelle pour cette story ancienne. Le parent contrôle les empreintes des consignes du plan et consigne leurs reçus avant renommage sans écrasement. L’exemple de la tâche 008 devient task-008-examples-done.http. La consigne archivée conserve son nom de lien initial.

## Décision et documentation

[Audit](../../validation/2026-12-28-0246-0178e43/index.md) et [résultat](resultat.json) du cycle 005, tentative 1 sur 2. gov625 sans dépassement établi, registre contrôlé par le parent. Durées individuelles et coûts non intégralement connus. synth625 et audit625 confirment GO, sans tâche ouverte. Contrôles de gouvernance, story, diff et conversion stricte réussis. Le [guide](../../../../functional/062.md) et le [journal](../../../../../CHANGELOG.md) distinguent le verdict du cycle de celui de la révision. changelog.py 062 avec le résumé du journal puis --check réussit. Les preuves locales ne couvrent pas la cible après intégration.
