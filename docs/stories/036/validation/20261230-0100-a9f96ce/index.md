# Validation indépendante de la story 036 — GO avec réserves

Les trois critères et les 23 obligations applicables sont vérifiés. Les deux blocages du premier audit sont levés. Les 217 tests réussissent, sans omission. La réserve facultative concerne des vérifications supplémentaires de maintenance. Aucune fiche ouverte.

30 décembre 2026 CET. Branche story/036, base, ancêtre commun et HEAD a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec. Candidat local gelé 8130eba2c6646203ae81d421095516e80db866f9e5c8c8e48cfa2ff94e9ea66f. Audit indépendant des tâches [001](../../story/task-001-done.md), [002](../../story/task-002-done.md) et [003](../../story/task-003-done.md). Index Git vide, trois modifications suivies et huit nouveaux fichiers produit et tests. Aucun autre changement produit, retrait ou renommage. Documentation de préparation, de cycle et de validation distincte. Fichiers hors index inclus dans l’analyse. Aucun correctif, ajout de test ou changement côté Git pendant l’audit.

## Revalidation

Les deux preuves qui manquaient dans le [premier audit](../20261230-0020-a9f96ce/index.md) du candidat cb89bf69 sont désormais présentes. Aucun défaut produit n’avait été démontré. Les deux tâches ont étendu le test de parcours. Elles n’ont pas changé le service. Les lignes ci-dessous se rapportent aux classes du [dossier de revue](avis.md), J pour InstructionJourneyTest et U pour InstructionTest.

- [B01](../20261230-0020-a9f96ce/B01.md), tâche 002, résolue. Deux demandes concurrentes divergentes, un gagnant et un conflit 409, une seule nouvelle trace. L’ordre, les documents et la révision du gagnant sont conservés à la reprise. J:180–242.
- [B02](../20261230-0020-a9f96ce/B02.md), tâche 003, résolue. Pendant l’indisponibilité, erreur expurgée et trace inchangée. Après restauration, le contexte est identique et toutes les lectures sont à A malgré HEAD en B. J:124–162.

## Critères et preuves

[Story 036](../../story.md) · [Spécification](../../../../specification/specification.md) lignes 155,163,240 · [Référence SKL-01](../../../../reference/specification-cockpit-local.md) lignes 264–275,483 · [Matrice](../../cycles/002/qualite.md) · [Stratégie](../../cycles/002/non-fonctionnel.md) · [Exigences](../../../../specification/exigences-non-fonctionnelles.md)

| Critère et tâche | Attendu | Observation et preuve |
|---|---|---|
| CA1 · 001 | Choisir le paquet au SHA approuvé pour chaque étape | Les deux agents obtiennent leurs règles, leur prompt et leur procédure au SHA A. Le profil ancien reste sélectionnable, seule la préparation sans paquet échoue. J:71–100, U:54–73 |
| CA2 · 001 | Limiter la lecture aux fichiers demandés et autorisés | Lectures dans l’ordre exact, deux références puis aucune pour l’autre étape. Liens, absences, chemins ambigus, manifestes incompatibles et dépassement des 16 Kio refusés. J:78–100,169–178, U:54–124 |
| CA3 et SKL-01 lot 1 · 001–003 | Reprendre la même tentative après changement du dépôt | InstructionRepository:40–48 déplace HEAD en cours de lecture. Après sélection de B, deux reprises redonnent A dans des transactions distinctes, sans duplication. J:78–113,124–162,180–242 et preuves B01 et B02 |

Le parcours de bout en bout couvre le service CDI de préparation, Git bare temporaire et PostgreSQL. Le test substitue l’acteur et injecte le catalogue configuré avec le lecteur Git réel. Il ne redémarre pas le processus. Aucun raccordement à la session agent, prévu en #037. La comparaison métier relève du lot 2.

## Exigences non fonctionnelles

Tâche 001 pour le socle, compléments indiqués en colonne CA. Les contrôles de workflow W1 à W8 couvrent aussi les tâches 002 et 003. Une passe sans préchauffage, deux reprises, deux demandes simultanées par scénario de concurrence. Aucune divergence ni fuite admise.

| Exigence | CA | Attendu | Observé et preuve |
|---|---|---|---|
| NFR-S-001 | 1–3 | Contrôler les droits serveur | Refus et nombre de lignes inchangé, J:117–136 |
| NFR-S-002 | 2–3 · 003 | Préserver la confidentialité | Marqueur absent des erreurs, du journal et des rapports contrôlés, J:139–162,169–178,227–242 |
| NFR-S-003 | 2–3 | Isoler les projets | Même tentative, projets séparés, accès refusé après changement de propriétaire. J:91–100,117–122 |
| NFR-S-004 | 3 | Corréler action et résultat | Projet et tentative associés à l’étape, l’agent, la révision et les lectures. InstructionEntry:13–30, J:78–100 |
| NFR-S-006 | 1–3 · 002–003 | Environnement synthétique | Dépôt iac036 temporaire, PostgreSQL jetable, ports dynamiques, arrêt contrôlé |
| NFR-S-007 | 1–3 | Imposer la passerelle | InstructionService:63–95 et ProjectService:65–70. Refus directs J:117–136, contrôles de frontières |
| NFR-R-001 | 2–3 | Aucun état partiel | Échec intermédiaire après une référence valide, zéro ligne. J:169–178 |
| NFR-R-002 | 3 | Un effet par tentative | Rejeux et concurrence identique, une seule trace par clé. J:102–113,180–198 |
| NFR-R-003 | 3 · 002 | Conflit concurrent explicite | B01, départs sous barrière, un succès, un 409 et aucune réécriture. J:200–242 |
| NFR-R-004 | 3 · 003 | Signaler la panne et permettre la reprise | B02, dépôt retiré de la configuration puis restauré, contexte récupéré. J:139–162 |
| NFR-R-005 | 3 · 003 | Reprendre après interruption | Succès après préparation avortée et reprise après rétablissement. J:71–100,139–162,169–178 |
| NFR-Q-001 | 1–3 · 002–003 | Zéro nouvelle erreur | Quatre comparaisons favorables ci-dessous |
| NFR-Q-006 | 1–3 · 002–003 | Examiner la conception | Revue v24 détaillée dans les avis |
| NFR-Q-007 | 1–3 | Vérifier les frontières | verifyModules, build.gradle.kts:112–196 et suites de frontières |
| NFR-Q-009 | 3 · 002–003 | Régression automatisée | Ajout des deux oracles absents lors du premier audit, sans panne produit initiale |
| NFR-W-001 | 1–3 | Justifier le périmètre | Exclusions motivées ci-dessous |
| NFR-W-002 | 1–3 | Relier la source aux preuves | Critères textuels de la story et matrices rapprochés manuellement |
| NFR-W-003 | 1–3 | Arbitrer tout nouveau seuil | Aucune nouvelle exigence |
| NFR-W-004 | 1–3 | Séparer les explorations | Latence et IDE hors décision |
| NFR-W-005 | 1–3 | Exploiter les assertions | Vérification des oracles par v28 sans répétition manuelle |
| NFR-W-007 | 1–3 · 002–003 | Incréments puis suite complète | Rapports ciblés et finaux ci-dessous |
| NFR-W-008 | 1–3 · 002–003 | Réemployer les preuves valides | 259 entrées applicatives et 16 de qualité contrôlées par SHA-256, aucune divergence |
| NFR-W-009 | 1–3 | Reporter les antériorités | [Backlog de préparation](../../preparation/suivi.md), tools/verify_project_profiles.py:112,119 attendait 1.5.0 avant même V1.6.0 |

## Conception et UI

SOLID. La transaction et le rejeu sont séparés de la résolution. Les manifestes permettent de faire évoluer les contenus. Le lecteur de test respecte le contrat Git. Les trois opérations applicatives ne retournent pas d’entités persistantes. Aucune nouvelle dépendance entre modules. DRY. La borne 16 est répétée dans deux classes et le schéma. KISS et YAGNI. Journal immuable, clé composite, aucune infrastructure de session anticipée. Voir [v24 et les autres avis](avis.md).

UI non applicable. La préparation ne possède ni route ni consommateur graphique. Le contrat de sélection de #035 reste identique pour les profils supportés. Le contrôle Git accepte les fichiers réguliers, y compris exécutables. Un lien symbolique dont le texte serait un manifeste complet serait désormais rejeté. Les profils indisponibles utilisent déjà le signal rejected et le message de ProfileChoice.tsx:35–51. Aucun nouvel état visible ni parcours concerné. Sans objet pour les écrans, navigateurs, dimensions, clavier, pointeur, captures, axe et Playwright. Familles A et E exclues pour cette raison. Aucun changement de CI ni de dépendance, famille C hors périmètre. Aucun test d’intrusion, aucune certification d’accessibilité. Pas de nouvelle suite Vitest requise.

## Diagnostics

Politique errors-v1 du [plan](../../cycles/002/plan.json). Rapports privés sous build/iac036. Les instantanés de diagnostic couvrent aussi les documents présents à la collecte. Empreintes de diag2/start.json à la même révision Git, référence 91bb9fcad3ee05fd85339509732b4c14d7fb317bf88ad5b221d4198f9d43c0ef et candidat 16ce11608d531f5925951dfd730e9267e30e554ff888707abe2df991ae851891. Seuls les comptes rendus évoluent après collecte. Vérification des listes couvertes, classes et profils. La référence du cycle 001 provient de la copie sans Git build/iac036/base. Candidat du cycle 002 à la racine. npm dans web de chaque côté.

| Outil, profil abrégé | Couverture référence → candidat | Méthode et preuve sous diag2 | Codes | Erreurs / avertissements sources |
|---|---|---|---|---|
| Javac Temurin 25.0.5.1, Xlint:all, 62d4d8e1 | 97 → 103 | compileJava compileTestJava, javac.json | 0 / 0 | 0 / 0 |
| Checkstyle 10.26.1, caafcf37 | 97 → 103 | checkstyleMain checkstyleTest, checkstyle.json | 0 / 0 | 0 / 0 |
| TypeScript 5.9.3, 462f01f7 | 68 → 68 | npm.cmd run check, typescript.json | 0 / 0 | 0 / 0 |
| ESLint 10.17.0, 786b35f5 | 41 → 41 | npm.cmd run lint, eslint.json | 0 / 0 | 0 / 0 |
| JetBrains facultatif | Non inspecté | Hors mandat | Sans objet | Inconnus, faibles comprises |

collect2.ps1 candidate, Gradle 9.9.4 hors ligne, sans daemon ni cache de résultats, deux workers, --rerun-tasks --continue --warning-mode all, 35 tâches exécutées en 62 s. report2.py, tools/diagnostics.py et tools/validation_summary.py --target a9f96ce --policy errors-v1 avec les quatre paires de rapports. Codes 0, diag2/summary.json pass, quatre comparaisons fraîches, aucune attente, toutes classes vides. Les rapports de comparaison ne comptent pas eux-mêmes les messages du compilateur. Revue directe v29, 28 avertissements classfile Vert.x 4.5.36 identiques de chaque côté, notification JVM d’accès natif séparée. Aucune erreur source.

## Tests et paquet

Commandes depuis la racine, préfixe commun `.\gradlew.bat --offline --no-daemon --max-workers=2`. XML vérifiés sous build/iac036 dans le sous-dossier test de chaque exécution. Aucun échec, erreur ou omission. Les effectifs ciblés sont inclus dans la suite finale.

- [001](../../cycles/001/task-001.md), historique sur cb89bf69. run.ps1 fast puis targeted, codes 0 en 75 s et 46 s. iac036-fast-cc6cc0fc, 19 InstructionTest et 13 ProfileTest. iac036-targeted-89df93ae, 1 InstructionJourneyTest, 12 UpgradedMutationTest et 25 ProjectResourceTest.
- [002](../../cycles/002/task-002.md) sur 6087ac9b puis [003](../../cycles/002/task-003.md) sur 8130eba2. cycle2.ps1 fast avec compileJava compileTestJava checkstyleMain checkstyleTest :test --tests '*InstructionTest' --tests '*ProfileTest' --continue --warning-mode all, puis targeted avec :test --tests '*InstructionJourneyTest'. Codes 0, 32 tests puis un parcours pour chaque incrément. iac036-fast-a352ef94 et iac036-targeted-93c24993 en 27 et 50 s. iac036-fast-c5a9eebd et iac036-targeted-52c4033d en 29 et 51 s.
- Candidat final 8130eba2. `python -B tools/validation_plan.py build/iac036/demande.json --reserve 6` donne start, code 0. `.\build\iac036\cycle2.ps1 final` lance build --no-build-cache --rerun-tasks --continue --warning-mode all. Code 0, 153 s, 42 tâches exécutées. PostgreSQL 17 jetable en mémoire sur boucle locale et ports dynamiques, Dev Services désactivé. Arrêt confirmé. iac036-final-e11d203b/gradle.log:22,184,190–191,268–269 et test/ confirment 217 tests dans 28 XML dont InstructionJourneyTest, les 12 UpgradedMutationTest, les 25 ProjectResourceTest et les 7 tests de frontières GatewayBoundaryTest, ModelDraftBoundaryTest et ProjectActionsBoundaryTest. Six sous-modules sans tests locaux. Huit XML Checkstyle frais sur 103 fichiers, aucun diagnostic. Pas de marqueur sensible synthétique dans les 135 sorties examinées.
- verifyModules, buildWeb et quarkusBuild exécutés. Paquet build/quarkus-app contrôlé avec lanceur, migration V1.7.0, classes de préparation et schéma des instructions. Signalements de paquets répartis par Quarkus dans gradle.log:161–187, déjà présents au premier cycle. Les notifications JVM et les avertissements de dépendances sont distincts des erreurs source.

## Verdict et suivi

- v32, traçabilité favorable. Les 23 obligations sont rapprochées des critères, des tâches et des preuves dans la matrice. Les nouvelles assertions du parcours existant expliquent la levée de B01 et B02 à nombre de tests inchangé.
- v33, gouvernance favorable. Les auteurs et les relecteurs sont distincts et les mandats respectés dans les pièces examinées. Deux cycles avec accord de reprise. Coûts et modèles non exposés. Le registre ne mesure pas l’isolation effective.
- v34, synthèse favorable avec réserves facultatives. La limite de 16 références est aujourd’hui cohérente. Des tests à 16 et 17 références et sur les modes de profile.yaml faciliteraient la maintenance. Aucun écart actuel, risque à confirmer ou contrôle obligatoire en attente.

[Reçus](avis.md) · [Registre](missions.json) · [Journal](suivi.md). Quatorze missions spécialisées en contextes séparés, sans substitution. La vague de correction est hors mandat. Aucun nouveau constat à convertir, aucune tâche créée ni réutilisée. Aucun blocage externe.

À la revue humaine, vérifier que les révisions approuvées restent disponibles dans Git. En exploitation, surveiller la durée des lectures et l’attente du verrou projet, les conflits et les indisponibilités sans enregistrer le contenu. Aucun seuil de latence fixé. En cas de blocage du test concurrent, examiner la durée de fermeture du pool. Le verdict porte sur le candidat local. Aucune qualification Jenkins, décision de fusion ou autorisation de déploiement.

Contrôle strict de l’index et workflow.py --story 036 réussis. Aucun ordre de tâche en attente. Les 23 identifiants de la tâche 001 sont présents dans la matrice. La story historique ne fournit pas de correspondance automatique, vérification manuelle effectuée.
