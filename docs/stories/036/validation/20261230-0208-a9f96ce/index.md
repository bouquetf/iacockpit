# Validation indépendante de la story 036 — GO

Les trois critères et les 23 obligations applicables sont vérifiés. Les 223 tests réussissent sans omission. Les deux réserves de couverture de l’audit précédent sont levées. Aucune fiche ouverte, aucune tâche à créer ou à réutiliser et aucun blocage externe.

30 décembre 2026 CET. Audit v40 du contenu local de story/036. Base, ancêtre commun et HEAD a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec. Candidat figé ebe32fe9c63d6a1215638d20937753f117c058c5b37d53b566fcbfc19a4b76cb, révision 9. Index Git vide, quatre modifications suivies et huit ajouts hors index pour le produit et les tests. S’y ajoutent le changelog, le guide et les pièces de story. Aucun retrait, renommage ou changement étranger, git diff --check propre. Seuls ce dossier et les sorties locales de validation relèvent de cet audit.

## Revalidation

- [001](../../story/task-001-done.md) fournit le service, la lecture Git, le schéma et la migration additive V1.7.0. UpgradedMutationTest:66–100 vérifie les quatre migrations depuis 1.3.0 et le journal JSONB initialement vide.
- [B01](../20261230-0020-a9f96ce/B01.md) et [B02](../20261230-0020-a9f96ce/B02.md) du [premier audit](../20261230-0020-a9f96ce/index.md) restent résolues. Les tâches [002](../../story/task-002-done.md) et [003](../../story/task-003-done.md) prouvent le conflit concurrent et la reprise après rétablissement du dépôt.
- Les deux compléments suggérés par le [deuxième audit](../20261230-0100-a9f96ce/index.md) sont désormais vérifiés. [004](../../story/task-004-done.md) contrôle une demande de 17 avant toute lecture, un manifeste de 17 avant les documents et un succès à 16 avec 19 documents, 21 lectures et reprise identique. [005](../../story/task-005-done.md) isole le mode Git sur un même blob de profile.yaml. Les modes 100644 et 100755 restent sélectionnables et 120000 est rejeté sans masquer les autres profils.

## Critères et preuves

[Story](../../story.md) · [Spécification](../../../../specification/specification.md) lignes 155, 163 et 240 · [SKL-01](../../../../reference/specification-cockpit-local.md) lignes 264–275 et 483 · [Conception](../../cycles/003/conception.md) · [Matrice](../../cycles/003/qualite.md) · [Protocole](../../cycles/003/non-fonctionnel.md) · [Exigences](../../../../specification/exigences-non-fonctionnelles.md)

Les lignes de J renvoient à InstructionJourneyTest, celles de U à InstructionTest. Les tests de parcours utilisent le service CDI de préparation, un dépôt Git nu temporaire et PostgreSQL dans des transactions distinctes. Ils injectent un fournisseur d’identité fictif et un catalogue configuré pour le test, avec le lecteur Git réel. Aucun redémarrage du processus ni lancement d’agent. La comparaison métier de SKL-01 relève du lot 2.

| Critère et tâche | Attendu | Observation et preuve |
|---|---|---|
| CA1 · 001, 005 | Sélectionner par identifiant les règles, le prompt et la procédure au commit approuvé | Les deux étapes retiennent leur agent et leur paquet à A. Un profil ancien sans paquet reste sélectionnable et sa préparation échoue. J:117–150, U:56–66, ProfileTest:80–105 |
| CA2 · 001, 004, 005 | Charger les seuls documents requis et demandés, rejeter les références interdites | Ordre exact au SHA retenu, aucune référence pour la vérification, 16 pour le cas limite. Refus des chemins ambigus, liens, absences, manifestes incompatibles et textes dépassant 16 Kio. J:73–113,128–150,219–227, U:70–172 |
| CA3 · 001–004 | Reprendre la même tentative après modification du dépôt | Déplacement de HEAD pendant la lecture par InstructionRepository:43–48. Après choix de B, deux reprises retrouvent A. Révocation ou panne sans repli. Conflit et restauration contrôlés dans J:128–212,237–292 |

## Matrice non fonctionnelle

Le socle est la tâche 001, les compléments sont indiqués en colonne CA. Les contrôles de pilotage couvrent les cinq tâches. Une passe déterministe sans préchauffage, deux reprises, deux demandes simultanées par scénario de concurrence. Aucune divergence ou fuite admise.

| Exigence | CA | Attendu | Observation et preuve |
|---|---|---|---|
| NFR-S-001 | 1–3 | Droits actuels côté serveur | Refus sans mutation, J:166–186 |
| NFR-S-002 | 2–3 · 003 | Préserver la confidentialité | Marqueur fictif absent des erreurs, du journal et des sorties examinées. J:189–212,219–227,276–292 |
| NFR-S-003 | 2–3 | Isoler les projets | Même tentative et projets distincts, propriétaire changé puis accès refusés. J:139–150,166–172 |
| NFR-S-004 | 3 | Corréler action et résultat | Projet et tentative associés à l’étape, l’agent, la révision et les lectures. InstructionEntry:13–30, J:96–113 |
| NFR-S-006 | 1–3 · 002–005 | Isoler les essais | Dépôt temporaire iac036, PostgreSQL 17 jetable, ports dynamiques et arrêt vérifié |
| NFR-S-007 | 1–3 | Imposer la passerelle | InstructionService:63–95, ProjectService:65–70, refus directs J:166–186 et suites de frontières |
| NFR-R-001 | 2–3 | Atomicité | Échec après une première référence valide, aucune ligne. J:219–227 |
| NFR-R-002 | 3 | Un effet par tentative | Rejeux et préparations identiques concurrentes, une seule nouvelle trace. J:152–164,237–248 |
| NFR-R-003 | 3 · 002 | Éviter les écrasements | B01, barrière et deux listes opposées, un succès et un conflit 409. J:250–283 |
| NFR-R-004 | 3 · 003 | Signaler la panne et permettre la reprise | B02, dépôt retiré de la configuration puis restauré, contexte intégral récupéré. J:189–212 |
| NFR-R-005 | 3 · 003 | Reprise après interruption | Succès après préparation avortée et nouvelle transaction après restauration. J:117–136,189–212 |
| NFR-Q-001 | 1–3 · 002–005 | Aucune erreur nouvelle | Quatre comparaisons favorables ci-dessous |
| NFR-Q-006 | 1–3 · 002–005 | Examiner la conception | Revue v40-4 détaillée ci-dessous |
| NFR-Q-007 | 1–3 | Contrôler les frontières | verifyModules, build.gradle.kts:112–196 et suites de frontières |
| NFR-Q-009 | 1–3 · 002–005 | Non-régression | Deux preuves auparavant absentes et deux compléments préventifs. Aucun défaut produit initial à reproduire |
| NFR-W-001 | 1–3 | Motiver les exclusions | Voir interface et périmètre |
| NFR-W-002 | 1–3 | Relier la source aux preuves | Critères textuels historiques rapprochés manuellement dans ces matrices |
| NFR-W-003 | 1–3 | Arbitrer tout nouveau seuil | Aucun seuil ajouté |
| NFR-W-004 | 1–3 | Séparer les explorations | Latence et IDE hors décision |
| NFR-W-005 | 1–3 | Utiliser les assertions suffisantes | Revue v40-8 des oracles, aucun rejeu manuel |
| NFR-W-007 | 1–3 | Contrôles incrémentaux puis globaux | Reçus et XML ciblés et finaux ci-dessous |
| NFR-W-008 | 1–3 | Réemployer les preuves valides | 259 entrées applicatives, 16 de qualité et 13 de dépendances contrôlées par SHA-256, aucune divergence |
| NFR-W-009 | 1–3 | Consigner les antériorités | [Backlog de préparation](../../preparation/suivi.md), tools/verify_project_profiles.py:112,119 attendait 1.5.0 malgré 1.6.0 en base |

## Conception et interface

v40-4. SRP et ISP, InstructionService:63–116 coordonne trois opérations, InstructionPackage:34–118 valide les documents et GitProfiles:23–65 isole Git. OCP, les paquets évoluent par manifeste dans les deux étapes prévues. LSP, InstructionRepository:42–51 délègue au vrai lecteur. DIP, le service utilise la passerelle, ProjectService et ProfileCatalog avec le lecteur injectable dans workspace. Aucune nouvelle dépendance entre modules. DRY, la limite de 16 est répétée dans InstructionService:67, InstructionPackage:96 et le schéma. Les assertions indépendantes 16/17 de la tâche 004 vérifient maintenant leur cohérence. KISS et YAGNI, copies immuables, rejeu commun, clé composée et aucune infrastructure anticipée.

UI sans objet. Seul le test de parcours appelle le nouveau service CDI. Le catalogue partagé avec la story 035 conserve les profils pris en charge et le refus HTTP 400. Le mode Git lien symbolique est exclu même si le blob contient un manifeste valide. ProfileChoice.tsx:35–51 affiche déjà les rejets dans la liste et l’éditeur. Aucun changement de contrat, route, écran ou état du parcours pris en charge. Aucun mode UI demandé. Familles A et E exclues, sans contrôle navigateur, dimensions, clavier, pointeur, captures, axe ou Playwright. Pas de nouvelle suite Vitest nécessaire. CI et dépendances inchangées, famille C exclue. Aucune certification d’accessibilité ni intrusion.

## Diagnostics

Politique errors-v1 du [plan](../../cycles/003/plan.json). Collecte du coordinateur avant v40 dans build/iac036/diag3, vérifiée sans la relancer. Référence du premier cycle sur copie sans Git build/iac036/base, quatre rapports identiques à ceux de build/iac036/diag. Candidat à la racine. Empreintes de diag3/start.json incluant les documents présents à la collecte, 91bb9fcad3ee05fd85339509732b4c14d7fb317bf88ad5b221d4198f9d43c0ef et c12e850f11f5feaff42f02cb103eb5291cfc1cdf90d9859e28fe64992e7e044a. Depuis la collecte, seuls les registres et comptes rendus évoluent.

| Outil, version et profil abrégé | Couverture référence → candidat | Méthode et preuve sous diag3 | Codes | Erreurs / avertissements sources |
|---|---|---|---|---|
| Javac Temurin 25.0.5.1, Xlint:all, 62d4d8e1 | 97 → 103 | compileJava compileTestJava, javac.json | 0 / 0 | 0 / 0 |
| Checkstyle 10.26.1, caafcf37 | 97 → 103 | checkstyleMain checkstyleTest, checkstyle.json | 0 / 0 | 0 / 0 |
| TypeScript 5.9.3, 462f01f7 | 68 → 68 | npm.cmd run check dans web, typescript.json | 0 / 0 | 0 / 0 |
| ESLint 10.17.0, 786b35f5 | 41 → 41 | npm.cmd run lint dans web, eslint.json | 0 / 0 | 0 / 0 |
| JetBrains facultatif | Non inspecté | Hors plan obligatoire | Sans objet | Inconnus, faibles comprises |

Scripts cycle003/collect3.ps1 candidate et cycle003/report3.py, Gradle 9.9.4 hors ligne avec JDK 25, deux workers, --no-daemon --no-build-cache --rerun-tasks --continue --warning-mode all. 35 tâches exécutées en 57 s. Comparaisons par tools/diagnostics.py et tools/validation_summary.py --target a9f96ce --policy errors-v1, quatre paires reference/candidate, codes 0. diag3/summary.json pass, quatre appels frais, aucune attente, toutes classes vides. Les rapports renseignent une liste vide de diagnostics sources. Les journaux de compilation sont donc vérifiés séparément. 28 avertissements classfile Vert.x de chaque côté et notification JVM d’accès natif, distincts des sources. Aucune promotion.

## Tests et paquet

Commandes depuis la racine, préfixe commun `.\gradlew.bat --offline --no-daemon --max-workers=2`. XML vérifiés dans build/iac036 sous le dossier test de chaque exécution. Aucun échec, erreur ni omission. Les effectifs ciblés sont inclus dans la suite finale.

- [001](../../cycles/001/task-001.md), cb89bf69. run.ps1 fast puis targeted, codes 0 en 75 s et 46 s. iac036-fast-cc6cc0fc, 19 InstructionTest et 13 ProfileTest. iac036-targeted-89df93ae, 1 InstructionJourneyTest, 12 UpgradedMutationTest et 25 ProjectResourceTest.
- Pour les tâches suivantes, cycle2.ps1 fast avec compileJava compileTestJava checkstyleMain checkstyleTest :test --tests '*InstructionTest' --tests '*ProfileTest' --continue --warning-mode all, puis targeted avec :test --tests '*InstructionJourneyTest'. Codes 0.
- [002](../../cycles/002/task-002.md) sur 6087ac9b puis [003](../../cycles/002/task-003.md) sur 8130eba2. 32 tests puis un parcours par incrément. iac036-fast-a352ef94 et iac036-targeted-93c24993 en 27 et 50 s. iac036-fast-c5a9eebd et iac036-targeted-52c4033d en 29 et 51 s.
- [004](../../cycles/003/task-004.md), e661fb90. iac036-fast-d05f78e4 et iac036-targeted-c71bb8fe en 22 et 56 s, 36 tests et deux parcours.
- [005](../../cycles/003/task-005.md), ebe32fe9. iac036-fast-1b1cc074 et iac036-targeted-ab3454fd en 30 et 45 s, 37 tests et deux parcours.
- Révision 9, `python -B tools/validation_plan.py build/iac036/cycle003/demande.json --reserve 9` donne start. `.\build\iac036\cycle2.ps1 final` lance build --no-build-cache --rerun-tasks --continue --warning-mode all. Codes 0. PostgreSQL 17 jetable en mémoire, 1 CPU et 768 Mio, boucle locale et ports dynamiques, Dev Services désactivé. Arrêt confirmé. Le registre conserve la réservation traitée avec stop_required à faux.
- iac036-final-27c94c5e/gradle.log:22,184,190–191,268–269 et test/ confirment 42 tâches exécutées en 144 s et 223 succès sur 28 XML. Dont 23 InstructionTest, 14 ProfileTest, 2 InstructionJourneyTest, 12 UpgradedMutationTest, 25 ProjectResourceTest et 7 tests de frontières GatewayBoundaryTest, ModelDraftBoundaryTest et ProjectActionsBoundaryTest. Six sous-modules sans tests locaux. Huit XML Checkstyle frais, 103 fichiers et aucun diagnostic. Marqueur privé absent des 100 sorties inspectées.
- verifyModules, buildWeb et quarkusBuild exécutés. Lanceur, application et module workspace de build/quarkus-app contrôlés avec migration, schéma et classes attendues. Aucune exécution autonome du paquet. Avertissements de paquets répartis par Quarkus déjà présents au cycle précédent.

## Avis indépendants

- v40-12, traçabilité favorable. Les 23 identifiants de la tâche 001, les compléments des tâches 002–005 et les trois critères sont rapprochés des sources, des assertions et des preuves de la révision 9. Aucune récurrence des deux audits antérieurs.
- v40-13, gouvernance favorable. L’accord B est consigné après le deuxième cycle. Les empreintes avant et après intervention montrent trois fichiers de test attribués à a4 puis deux à a5. Auteurs, relecteurs et contrôleurs distincts, budgets respectés. Les registres ne démontrent pas à eux seuls l’isolation effective, le modèle ou le coût.
- v40-14, synthèse favorable sans réserve. Les preuves nouvelles couvrent les limites 16 et 17 et les trois modes Git. Les contrôles de concurrence et de restauration restent concluants. Aucune erreur nouvelle ni preuve obligatoire manquante.

Le [journal des reçus](suivi.md) et le [registre des missions](missions.json) détaillent les quatorze missions spécialisées en contextes neufs. Aucune substitution et aucune correction. Aucun changement de code, de test, de commentaire ou de Git pendant l’audit. Les changements Java et SQL examinés respectent l’anglais. Les empreintes des tâches 004 et 005 correspondent au plan. Les copies de conception, de qualité et de stratégie du cycle 003 sont identiques aux originaux. Les liens relatifs internes aux copies figées gardent leur point de départ d’origine. Pour les suivre, ouvrir [la conception](../../conception.md), [la stratégie](../../non-fonctionnel.md) et [la matrice](../../qualite.md) à la racine de la story. Le parent actualisera le lien de preuve du guide lors de la revue documentaire.

## Revue humaine et supervision

Maintenir les commits approuvés disponibles dans Git. Pour une préparation maximale, v40-7 estime 28 fichiers, 448 Kio bruts et 57 processus Git séquentiels. Le verrou projet couvre les lectures pendant prepare. Suivre la durée des lectures, l’attente du verrou, le taux de conflits et les indisponibilités sans enregistrer le contenu. Aucun budget de latence fixé. Les mesures de charge et l’inspection IDE restent exploratoires. Aucun nouveau contrôle obligatoire proposé.

Ce verdict est local. Il ne qualifie ni Jenkins, ni une fusion, ni un déploiement.


Contrôle strict de l’index et workflow.py --story 036 réussis. Aucun ordre en attente. La story historique ne déclare pas de correspondance automatique. Rapprochement manuel réalisé et contrôle des 23 identifiants de la tâche 001 et des 28 liens réussi.
