# Story 035 — Audit UI du 27 décembre 2026 à 21 h 49 — NO GO

**Le démarrage Quarkus échoue avant le contrôle des droits et du rejeu.** L’application en conteneur quitte également avant la vérification Flyway. Sa cause reste inconnue. Aucune des trois exigences n’est entièrement démontrée.

- Cause stable : project.profile.hibernate-json-startup
- Cause stable : project.profile.isolated-app-exit
- Cause stable : project.profile.ui-evidence
- Cause stable : project.profile.diagnostics-evidence

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | À corriger | fix_backend | Aucun | Rétablir le démarrage Hibernate avec le profil JSON |
| [B02](B02.md) | P1 | Contrôle bloqué | fix_outillage | [B01](B01.md) | Qualifier les migrations et le redémarrage en pile isolée |
| [UI01](UI01.md) | P1 | Contrôle bloqué | fix_accessibilite | [B02](B02.md) | Prouver l’usage au clavier et les erreurs des deux formulaires |
| [Q01](Q01.md) | P1 | Contrôle bloqué | fix_outillage | [UI01](UI01.md) | Établir la comparaison errors-v1 du candidat figé |

## Cible et méthode

., story/035. HEAD, base fournie et base commune 0178e4379410b3e75679900dbd180ee581db6d3c. Premier audit. Index Git vide de modifications. git diff depuis cette base et HEAD donne 26 fichiers de contenu, 326 ajouts et 11 retraits. git status --short --untracked-files=all inclut aussi le bruit LF/CRLF du client généré et 33 nouveaux fichiers dont 13 documents de préparation et de cycle. git diff --check passe (0). Les 46 fichiers applicatifs suivis ou nouveaux concordent en SHA-256 avec build/inputs-3.json, inventaire non figé. Dockerfile autorisé au [registre](../../cycles/001/missions.json). Aucun changement étranger de contenu identifié.

Audit unique en lecture du produit. Quatre places occupées, passes séquentielles de périmètre, métier, régression, conception, robustesse, sécurité, performance, navigation, accessibilité, couverture, statique, exécution sur preuves, NFR et planification. Aucune correction, relance de service ou suite complète réservée. Avis indépendants qa_trace, qa_governance et qa_synthese à joindre par le parent via les missions trace0178, govern0178 et synth0178. Cette conclusion locale ne les remplace pas.

## Couverture de la tâche 001

Sources [story](../../story.md), [conception](../../conception.md), [spécification](../../../../specification/specification.md), [référence](../../../../reference/specification-cockpit-local.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md) et [exigences](../../../../specification/exigences-non-fonctionnelles.md). C1 à C3 suivent l’ordre des critères. Correspondance manuelle, story ancienne dépourvue de ligne NFR.

| Critère | Risque et attendu | Test et résultat |
|---|---|---|
| C1 | Conserver le SHA exact du profil et les responsabilités à la création et à la reprise, y compris sans catalogue | Profile.test.tsx vérifie les choix simulés. profile-restart.mjs write/read bloqué, association après reprise non prouvée |
| C2 | Filtrer deux projets et valider les deux agents, étapes, revue, décision et compatibilités | ProfileManifest et profile.schema.json imposent les champs et deux rôles distincts. ProfileTest ciblé vert, résolution Git réelle bloquée |
| C3 | Refuser sans effet, rendre le changement explicite, éviter doublon et écrasement | Profile.test.tsx confirme le brouillon et le refus sans confirmation en simulation. ProjectResourceTest en échec au démarrage. Moteur témoin et audit non vérifiés |

### Matrice non fonctionnelle du même candidat et de la tâche 001

| Identifiants | Critère et oracle | Observation et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 | C1 C3 clavier intégral, ordre, retour visible, rôles et noms | Libellés et case dans ProfileChoice et ProjectEditor. Arbre et ordre non mesurés UI01 |
| NFR-A-004 NFR-A-005 NFR-A-011 | C1 C3 erreur textuelle associée, contraste ≥ 4,5:1, zéro nouvelle violation | role alert testé sur création simulée. Mesures et rapports axe absents UI01 |
| NFR-E-001 NFR-E-007 | C1 C3 ordinateur et Playwright | App arrêtée avant browser(write) B02 |
| NFR-E-005 NFR-E-006 NFR-R-004 | C3 préserver la saisie, expliquer et reprendre, signaler attente et compter un envoi | Deux simulations vertes, isPending visible dans les deux composants. Réponse lente réelle non observée UI01 |
| NFR-S-001 NFR-S-003 NFR-S-007 | C1 C2 C3 autoriser, refuser le tiers et imposer la passerelle | ProjectService.profiles appelle collection puis getProject si ciblé. Test des droits bloqué B01, second propriétaire B02 |
| NFR-S-002 NFR-S-004 | C3 zéro marqueur exposé et journaliser un seul effet | AuditService appelé à la mutation, snapshot et check_logs non atteints B01 B02 |
| NFR-S-006 | Tous, données synthétiques isolées | verify_project_profiles.py génère deux UUID et un projet Compose dédié, docker.log confirme base saine puis retrait. Pas de preuve des étapes suivantes |
| NFR-R-001 NFR-R-005 | C1 C2 état cohérent après interruption et reprise | V1.5.0 additive nullable, relecture après recréation non atteinte B02 |
| NFR-R-002 NFR-R-003 | C3 rejeu unique et conflit 412 | ConcurrentPatchAssertions.race et rejeu non atteints B01 |
| NFR-Q-001 NFR-Q-007 | Tous, aucune erreur nouvelle, aucun cycle ni dépendance interdite | Contrôles rapides partiels, aucune nouvelle arête intermodule dans workspace/build.gradle.kts. Comparaison et détection complète à prouver Q01 |
| NFR-Q-006 NFR-Q-009 | Tous, revue et test par correction automatisable | Revue ci-dessous. Le test d’intégration reproduit le blocage B01, contre-épreuve absente |

CI/CD et workers NFR-C et NFR-W hors périmètre, aucun ordonnancement, déploiement ou worker modifié. Aucun agent lancé par le parcours prévu. Performance recommandée, 16 révisions maximum et deux processus Git par révision, 16 Kio par manifeste, latence cumulée à surveiller, sans budget imposé ni mesure.

## Conception et contrat

SOLID — GitProfiles lit le dépôt, ProfileManifest analyse le YAML et ProfileCatalog filtre. Extension par manifeste dans les constantes MVP du schéma. ProjectReferences reste inchangée pour les consommateurs existants, sans nouvelle substitution. Le service dépend du catalogue injecté. Le type métier persistant introduit une dépendance au formateur Hibernate défaillant B01.
DRY — le serveur décide de la compatibilité. La confirmation React complète la validation. Le libellé humain fixe correspond à decision=human-approval. KISS et YAGNI — instantané unique, sélection facultative, aucune infrastructure d’exécution ajoutée. Surveiller la représentation historique toString des requêtes avec keepsPreMigrationCommandFingerprints.
Contrat — GET /api/v1/projects/profiles, projectId facultatif, profileRevision optionnelle en création et PATCH, profile en lecture. Correspondance statique du client généré, aucune régénération en audit. Code, commentaires et tests examinés en anglais. Git local en lecture seule et SHA limités, YAML borné et schéma local, aucune garantie dynamique de confidentialité avant B02.

## Exécution et diagnostics

[Reçu initial](../../cycles/001/recu-initial.md) et [suivi](../../cycles/001/suivi.md). Toutes les commandes partent de la racine. Journaux sous build/increment035. Plan errors-v1, même état local sauf mention initiale. Les codes rapides proviennent des reçus. Nombres d’avertissements inconnus sauf mention. Rapports comparatifs absents, aucune classification ni code pending observé.

| Outil et portée | Commande ou méthode | Code et erreurs | Preuve |
|---|---|---|---|
| Temurin 25.0.5.1, Gradle 9.9.4, compilation et Checkstyle principal multi-module | .\gradlew.bat --offline --max-workers=2 -x installWeb checkstyleMain test --tests "*Profile*" | 0 rapporté, 0 erreur bloquante, 35 s | version.log et fix-gradle.log, tâches en cache. checkstyleTest déclaré initialement, non attesté sur la reprise |
| TypeScript 5.9.3 web | npm.cmd --prefix web run check | 0 rapporté, 0 erreur visible | fix-check.log |
| ESLint 10.17.0 web | npm.cmd --prefix web run lint | 0 rapporté, 0 erreur visible | fix-lint.log après correction des cinq no-undef |
| IntelliJ | recommandé, non mesuré | code, erreurs et avertissements faibles inconnus | aucun export |
| JUnit et Vitest | commande Gradle ci-dessus et npm.cmd --prefix web test -- Profile | 13 JUnit selon suivi, 2 Vitest verts en 6,41 s | XML ciblé remplacé. fix-profile.log échoue spawn EPERM puis fix-vitest.log passe. 57 autres tests web au reçu initial seulement |
| Quarkus | QUARKUS_HTTP_TEST_PORT=0 puis .\gradlew.bat --offline -x installWeb --max-workers=2 test --tests '*ProjectResourceTest.workflowSelectionUsesProjectPermissionsAndAtomicReplay' | 1, un échec sur un, zéro ignoré, 3,346 s | quarkus.log et XML B01 |
| Compose | python -B tools/verify_project_profiles.py sur réseau jetable réservé | 1, db healthy puis app exited (1), durée inconnue | docker.log B02 |

Avertissements de chargement natif Gradle et de packages répartis signalés, sans les assimiler à des erreurs nouvelles. Ni build complet, ni suite web entière, ni validate-ui.ps1 attestés. Comparaison javac, Checkstyle, TypeScript et ESLint attendue sur candidat figé Q01. Aucune livraison documentaire avant validation.

## Navigation et accessibilité

Chromium prévu à 320 × 900 et 1280 × 900, aucun rendu réel. Preuve indispensable selon le protocole et la story. Tous les parcours suivants sont bloqués, gravité bloquante par manque de preuve, sans anomalie visuelle confirmée.

| Écran et saisie | Étapes et résultat attendu | Observation |
|---|---|---|
| Création, clavier et pointeur | Choisir le premier SHA, lire les rôles, créer une fois | profile-restart.mjs:63–76 non atteint |
| Édition, clavier et pointeur | Choisir la seconde version, confirmer, sauvegarder et retrouver le focus | lignes 78–86 non atteintes |
| Refus et reprise | Refuser une version incompatible, garder la saisie, relire la seconde version sans catalogue après redémarrage | simulation partielle et phase read bloquée |

Aucune trace, capture ni analyse axe disponible pour ces états. Zoom 200 %, tactile et autres moteurs exploratoires. Surveiller les échecs de démarrage, les délais de catalogue et les rejets sans exposer de manifeste. Relecture humaine des preuves de migration et de la fidélité des rôles requise avant décision.

## Conversion et reprise

Contrôle initial sans conflit, premier numéro libre 002. Créations P1 B01 → 002, B02 → 003 après 002, UI01 → 004 après 003, Q01 → 005 après 004. Première correction disponible 002. La tâche 001 demeure ouverte et inchangée. Aucun réemploi de numéro, aucune clôture. Les vérifications réutilisent les preuves valides de 001 et se limitent aux lacunes. La collecte finale doit suivre toute modification de test. Aucune nouvelle API à illustrer.

Contrôles depuis la racine, code 0 pour les deux. Le contrôle strict confirme les quatre affectations et l’ordre 002 à 005, prochain numéro 006. Le workflow vérifie 26 skills et 40 profils, avec correspondance NFR manuelle.

```powershell
python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/035/validation/2026-12-27-2149-0178e43/index.md --strict; python -B tools/workflow.py --story 035
```

Reprise possible uniquement sur nouveau mandat, non lancée — `$validation-workflow-fr story 035 UI avec corrections fiche docs/stories/035/validation/2026-12-27-2149-0178e43/B01.md`.
## Avis indépendants de fin de cycle

- trace0178 confirme les 46 empreintes produit sur la base 0178e43 et la présence des 25 exigences du protocole. La révision locale 3 reste sans réservation de suite complète.
- govern0178 confirme le périmètre des écritures. Les liens de relecture ont été ajoutés aux registres vérifiés. Les passes locales partagent le contexte de validation. Les durées et coûts individuels ne sont pas attestés.
- synth0178 confirme le NO GO. Les contrôles stricts portent sur le dossier. Les parcours réels manquants et les erreurs bloquantes restent ouverts.

Après remplacement du XML initial par le contrôle d’intégration, le coordinateur a rejoué .\gradlew.bat --offline --max-workers=2 -I build/increment035/unit.gradle -x installWeb test --tests '*Profile*' avec chemins de rapports distincts. Code 0, 13 réussites, aucun ignoré ni échec dans build/increment035/unit-verified/xml/TEST-org.jaalon.iacockpit.project.ProfileTest.xml. Le rapport d’échec de ProjectResourceTest est conservé. Le démarrage et le parcours de migration restent bloquants.
