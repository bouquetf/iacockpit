# Story 040 — GO avec réserves

30 décembre 2026, heure de Paris. Première validation du [brouillon de relations](../../story.md) sur `story/040`, cycle 001, [tâche 001](../../story/task-001-done.md) et [exemple](../../story/task-001-examples-done.http). Base, ancêtre commun et HEAD `a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec`. Audit en lecture seule sur le produit.

## Décision

Les trois critères et les 23 exigences applicables sont couverts. Aucun défaut bloquant, aucune anomalie avérée, aucun contrôle indispensable manquant. Les réserves sont facultatives et de faible gravité.

- Le parcours HTTP importe les types du client généré. Un test dédié aux convertisseurs TypeScript des formats 039 et 040 compléterait la vérification actuelle du typage et de la reproductibilité.
- La suite vérifie le rejeu identique en série et le conflit de deux charges distinctes en parallèle. Deux POST identiques simultanés avec comptage SQL de l’effet unique étendraient la couverture.
- L’inspection IDE reste facultative. La recette porte sur le même candidat source que la finale, sans preuve d’identité binaire entre les deux constructions.

Ces compléments ne correspondent à aucune correction identifiée dans le périmètre de la story. Aucune fiche ouverte, aucune tâche créée ou réemployée. Conversion et contrôle strict des fiches sans objet.

## Périmètre et preuves

La [conception](../../conception.md) couvre la déclaration des liens dans le brouillon de [MOD-01](../../../../specification/specification.md), conformément à la [référence](../../../../reference/specification-cockpit-local.md). La proposition par des agents, la publication, les objets actifs et leurs vues appartiennent à d’autres étapes.

- Index Git vide. 13 fichiers suivis avec diff effectif, 8 nouveaux fichiers produit et 14 documents de préparation, de tâche et de cycle avant cet index. Les 67 autres fichiers signalés par Git sous `web/src/generated` ne présentent aucun diff de contenu après normalisation des fins de ligne. Aucune suppression ni modification étrangère identifiée.
- Dans `modeling`, les records et le validateur portent le nouveau contrat. Le service existant persiste le document JSONB. Routes, modules, droits, tables et dépendances inchangés. Deux classes de test Java complétées, un parcours Playwright API ajouté, 14 fichiers du client et de sa documentation générés avec changement de contenu.
- [Plan](../../cycles/001/plan.json), [reçu et commandes](../../cycles/001/task-001.md), [suivi horodaté](../../cycles/001/suivi.md), [matrice](../../qualite.md), [protocole](../../non-fonctionnel.md). Candidat avant renommage des deux pièces de tâche `834f08e0c7d28712ebeceaadfd95d7f5ba8e8613bf0aa137982fb9248f122ed9`. Empreinte applicative `5f4d9203c6273d7f703438cd408534ca0e3c4624647cceef75af7b793a56112c`. Le suivi de 00 h 23 confirme 437 entrées applicatives et 190 de qualité inchangées. Les six entrées de suivi correspondent après renommage. Ce candidat local ne qualifie aucun commit de livraison.
- Ci-dessous les rapports sont relatifs à `build/iac040/`. Les classes de test se trouvent dans `src/test/java/org/jaalon/iacockpit/modeling/` et les sources métier sous `modeling/src/main/java/org/jaalon/iacockpit/modeling/`.

## Matrice métier et couverture

| Critère de 001 | Risque et attendu | Observation et preuve |
|---|---|---|
| C1 | Une candidature peut référencer deux entretiens. Types locaux, bornes inclusives et cibles distinctes par source. | Les noms sont résolus vers les UUID du document. Zéro cible et plafond omis acceptés. Doublons, mauvais types et bornes invalides refusés. ModelDraft.java 39–48, ModelDraftValidationTest.java 31–99, quick1/xml. |
| C2 | Refuser une cible inaccessible comme une cible inconnue, sans écriture ni divulgation. Indiquer une contradiction de bornes. | Deux projets, droit retiré sur le second. Même 400 indexé sans écho, état SQL inchangé. Droits revérifiés au rejeu. Erreur sur max si inférieur au minimum. ModelDraftResourceTest.java 246–315, ModelDraftValidationTest.java 67–75, target1/xml. |
| C3 | Identifier l’exemple en faute, permettre sa correction, restituer la relation et les exemples. | Deux cibles pour max 1 donnent 400 sur `relations[0].examples[0].targets` avec le motif. À 2 et même clé, 201 avec Location et ETag. GET 200, JSONB et rejeu identiques. À 3, conflit 409. À 1, refus 400 avant rejeu. ModelDraftResourceTest.java 108–148, web/tests/e2e/model-relations.test.ts 27–52, runtime1/results.json. |

### Interface

Aucun consommateur de ModelDraft ni de la route model-drafts trouvé dans `web/src` hors génération. Aucun état visuel, saisie ou message d’écran modifié. Les revues navigation et accessibilité, navigateurs, dimensions 1280, 1440 et 412 px, clavier, pointeur, focus, axe et captures sont donc sans objet pour NFR-A et E1, E5, E6. Le test Playwright utilise le client HTTP sur paquet isolé et vérifie C3. Il ne valide aucun rendu.

## Contrôles sur le candidat

Windows, JDK 25.0.5.1, Gradle 9.9.4 depuis la racine avec `--no-daemon --offline --max-workers=2 --no-build-cache -x installWeb` après installation des dépendances. Node 24.22.1 depuis `web/`. Données fictives, ports dynamiques locaux, PostgreSQL 17 éphémère, une base à la fois, sans préchauffage. Chaque phase fonctionnelle exécutée une fois sur les entrées retenues, sans relance durant l’audit.

| Phase et commande | Code | Résultat et rapport |
|---|---|---|
| Rapide, compilation et Checkstyle main/test, verifyModules, quarkusBuild, test ciblé avec --rerun-tasks | 0 | 41 tâches exécutées, 22 Validation et 2 Boundary réussis. quick1/gradle.log et quick1/xml. |
| Client, génération OpenAPI 7.28.0 sur copie isolée depuis le schéma embarqué | 0 | 81 fichiers identiques sur 81, web1/comparison.txt. Schéma `b8bb1b2c7d9f0bc15185550ff20e851301681b93e2a77d7e351f57c046e61e73`. |
| Intégration, test ModelDraftResourceTest et DefaultGatewayTest | 0 | 11 et 22 réussis, 5 tâches exécutées et 22 à jour. target1/gradle.log et target1/xml. |
| Playwright 1.66.1, model-relations.test.ts, un worker | 0 | 1 attendu et réussi en 1,22 s, 0 ignoré, instable ou inattendu. runtime1/results.json. |
| Finale réservée en révision 4, --rerun-tasks build | 0 | 41 tâches exécutées dont buildWeb, verifyModules et quarkusBuild. 217 tests dans 26 suites, aucun échec ni omission. final1/gradle.log et final1/xml. |
| Finale web, npm.cmd test, Vitest 4.1.12 | 0 | 99 réussis dans 13 fichiers, webfinal/vitest.log. |

Les tests ciblés sont inclus dans la finale Java. Les six erreurs initiales des fixtures ont été corrigées avant gel. Le client a été régénéré depuis le JAR après constat d’une adresse différente dans le premier schéma. Les résultats portent sur la dernière version.

Le paquet rapide a servi à la recette HTTP avant reconstruction finale sur les mêmes entrées. Le schéma est identique. L’identité binaire des deux paquets n’est pas établie. Pour une promotion, rattacher les preuves au paquet exact.

## Diagnostics et conception

`errors-v1` selon le plan, HEAD a9f96ce pour les deux états. La référence isolée porte l’empreinte `91bb9fcad3ee05fd85339509732b4c14d7fb317bf88ad5b221d4198f9d43c0ef`. Le snapshot local incluant le suivi au moment du contrôle porte `8fb6090e4caeac2c49c8f4ce018213008b497c30689ee90890d629a35683985b`. La comparaison via `tools/validation_summary.py --policy errors-v1` a rendu 0, pass et continue, quatre paires complètes sans attente. Voir quick1/snapshot.json, quick1/summary.json et quick1/{outil}-{reference,candidate}.json. Les compteurs de source sont identiques sur les deux états.

| Outil, préfixe du profil | Portée et méthode | Code | Erreurs | Avertissements | Statut |
|---|---|---|---|---|---|
| javac 25.0.5.1, 16cee632 | Java, compileJava et compileTestJava | 0 | 0 | 0 | Conforme |
| Checkstyle 10.26.1, c3a1a52a | checkstyleMain et checkstyleTest, 8 XML et 98 fichiers | 0 | 0 | 0 | Conforme |
| TypeScript 5.9.3, 9c6b43bc | npm.cmd run check, sources et tests dont client | 0 | 0 | 0 | Conforme |
| ESLint 10.17.0, 73501071 | npm.cmd run lint, hors client généré selon réglage existant | 0 | 0 | 0 | Conforme |
| IntelliJ | Inspection recommandée, aucune session lancée | — | inconnu | inconnu, faibles inclus | Non mesuré |

Les 28 avertissements de classes Vert.x figurent déjà dans la référence. Les notifications JVM, paquets répartis de Quarkus, prise en charge bêta d’OpenAPI 3.1 et couleur de console relèvent des dépendances ou de l’environnement. Voir final1/gradle.log et web1/generation.log. Aucun affaiblissement d’assertion constaté. Le code, les tests et les commentaires modifiés sont en anglais.

- SOLID. ModelDraftValidation 34–85 valide le document avant conversion. ModelDraft 39–48 résout en mémoire les identifiants. Le champ facultatif étend le contrat sans modifier le service ni la transaction. Aucune nouvelle implémentation interchangeable. Les consommateurs historiques conservent le format sans relations. Les règles métier restent indépendantes de la persistance.
- DRY. Le serveur porte seul la règle. Les options et les cibles partagent checkLabels. Validation et résolution utilisent toutes deux strip et CASE_INSENSITIVE_ORDER. Si la comparaison évolue, maintenir leur cohérence, déjà testée sur la casse et les espaces.
- KISS et YAGNI. Des méthodes ciblées, des collections locales et un record d’exemple suffisent. Aucun état partagé, schéma SQL ou service supplémentaire.

## Traçabilité non fonctionnelle

[Référentiel](../../../../specification/exigences-non-fonctionnelles.md). Les lignes se rapportent à 001. Les identifiants groupés renvoient au même scénario ou à la même famille de preuves.

| Exigences | Critère et attendu | Résultat et preuve |
|---|---|---|
| NFR-E-007 | C1, C3, automatiser le scénario essentiel | Correction et relecture vérifiées par Playwright, runtime1. |
| NFR-S-001, NFR-S-003, NFR-S-007 | C2, contrôler les droits, isoler les projets, passer par la passerelle | Accès et rejeu recontrôlés, refus sans mutation, projet et brouillon filtrés. ModelDraftService 46–75, Resource 246–315, Boundary et DefaultGateway, final1/xml. |
| NFR-S-002, NFR-S-004 | C2, protéger les journaux et tracer la création | Marqueur synthétique absent des sorties vérifiées, détails sans exemple, trace et événement associés à la création. Resource 145–148, 204–211, 226–242 et reçu. |
| NFR-S-006 | C1–C3, isoler les données et ressources | Projets fictifs et base jetable iac040. Inventaire final filtré vide au suivi de 00 h 23. |
| NFR-R-001, NFR-R-004 | C2, C3, état cohérent après échec et reprise explicite | Interruption simulée, 503 sans effet puis 201. Resource 329–346, final1/xml. |
| NFR-R-002, NFR-R-003 | C3, effet unique et conflit détecté | Rejeu inchangé, deux charges concurrentes distinctes donnent 201 et 409, gagnant relu. Ancienne empreinte préservée. Resource 108–148, 166–217, 349–366. |
| NFR-Q-001, NFR-Q-007 | C1–C3, absence d’erreur nouvelle et respect des frontières | Quatre comparaisons vertes, verifyModules et Boundary réussis, quick1 et final1. |
| NFR-Q-006, NFR-Q-009 | C1–C3, conception et non-régression | Revue ci-dessus, nouveaux tests de refus et conservation du format 039. Aucune correction produit après relecture. |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004 | C1–C3, périmètre justifié et exigences traçables | MOD-01, tâche, protocole et matrices rapprochés. Aucune exigence ajoutée. Explorations ci-dessous. |
| NFR-W-005, NFR-W-007, NFR-W-008, NFR-W-009 | C1–C3, preuves ciblées puis finale, contrôle des versions et antériorités | Assertions relues, finale unique, empreintes au suivi. Aucun défaut antérieur démontré à reporter. |

Pas de changement des mécanismes de restauration (R5), de CI ou de promotion. Les droits retirés et la panne sont simulés dans les intégrations avec persistance réelle. Pas de timeout réseau réel. Pas de seuil de latence ou de charge prescrit, ni de modification du verrouillage. La mesure de performance, la dispersion et l’analyse complémentaire de dépendances inchangées restent exploratoires. Aucune qualification de retour arrière vers un ancien lecteur.

## Avis indépendants et supervision

[Registre](../../cycles/001/missions.json) vérifié avant chaque lancement et avant verdict avec `python -B tools/workflow.py --missions docs/stories/040/cycles/001/missions.json`. Sessions locales préfixées `audit-001-`, profils TOML transmis à des agents génériques distincts en contexte vierge, deux lecteurs simultanés au plus. Aucune écriture des lecteurs, aucune sous-délégation supplémentaire. Lectures PowerShell des sources, rapports, documents et Git. Modèles individuels et coûts non exposés. Heures arrondies, moins de deux minutes par lecteur.

| Heure de début | Mission | Résultat |
|---|---|---|
| 00 h 23 | qa_perimetre, qa_metier | Périmètre cohérent et C1–C3 favorables. |
| 00 h 24 | qa_regression, qa_architecture | Compatibilité 039 et architecture favorables. La normalisation des noms reste à faire évoluer de concert. |
| 00 h 25 | qa_securite, qa_robustesse | Droits et non-divulgation favorables, sans sonde ni interruption. Reprise et conflit vérifiés. |
| 00 h 26 | qa_couverture | Aucun manque obligatoire. |
| 00 h 27 | qa_statique, qa_execution | Comparaisons et rapports d’exécution conformes. |
| 00 h 28 | qa_nonfunctional | Seuils du protocole atteints. |
| 00 h 29 | qa_trace, qa_governance | Les 23 NFR de la tâche sont reliés aux preuves. Aucun cycle antérieur à comparer. Mandats, séparation et budgets respectés d’après les pièces. |
| 00 h 30 | qa_synthese | GO avec réserves facultatives, aucune exigence bloquante en échec. |

Le complément au point de reprise de l’intégration a été enregistré à 00 h 19 après lancement, à la suite d’un échec d’écriture PowerShell. Le point de 00 h 15 identifiait déjà le candidat. La revue de sécurité de l’audit était inscrite avant délégation et son résultat est consigné à 00 h 26. Les registres ne démontrent pas à eux seuls l’isolation technique, les coûts ou l’absence de tout appel externe.

Coordinateur story_validation de 00 h 23 à 00 h 31. Vague 5 exclue en audit. Diff produit et index Git inchangés après les revues. Le coordinateur écrit uniquement cet index. La supervision humaine reste responsable de la livraison. Inclure les nouveaux fichiers et vérifier le diff indexé avant toute proposition d’intégration. Le guide et le changelog relèvent de la phase documentaire après décision confirmée.
