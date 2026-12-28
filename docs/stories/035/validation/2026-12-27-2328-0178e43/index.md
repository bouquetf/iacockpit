# Story 035 — Audit UI du 27 décembre 2026 à 23 h 28 — NO GO

**La suite Gradle échoue avant de vérifier les mutations sur base mise à niveau.** Le test arrêté à la ligne 81 attend une seule migration depuis 1.3.0. La sonde réelle confirme 1.4.0 puis 1.5.0. Aucun échec SQL établi.

- Cause stable : gateway.upgraded-mutation.outdated-flyway-expectations

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B03](B03.md) | P1 | À corriger | fix_backend | Aucun | Vérifier les deux migrations et les mutations héritées depuis 1.3.0 |

## Périmètre et avis

Audit de la [story](../../story.md) entière dans ., story/035, base et HEAD 0178e4379410b3e75679900dbd180ee581db6d3c. git diff --cached vide, git diff de 27 fichiers (+357 −11), git status --short --untracked-files=all avec 20 nouveaux fichiers applicatifs et documents locaux. Bruit de fins de lignes du client généré, git diff --check 0. Les 47 SHA-256 applicatifs de build/reprise/ready.json concordent. Candidat figé en révision 9 avant ces documents, 4ced51396d09a1c3b8152e879de30b969f1db30c78e22c0adcaf86a5bf0651af selon build/reprise/full035/reservation.json. Actualiser le suivi et les diagnostics après écriture.

[Plan](../../cycles/002/plan.json), [mandats](../../cycles/002/missions.json) et [suivi](../../cycles/002/suivi.md). Avis gouvernance local favorable pour audit035, registre vérifié par tools/workflow.py --missions (0), aucune écriture produit. La mention 028 du plan commun est exclue par le suivi. Avis de traçabilité local défavorable à la clôture de 001 et 005 pour B03. Quatre places prises. Passes locales successives de périmètre et métier, régression, architecture, robustesse, sécurité, performance, navigation, accessibilité, couverture, statique, exécution et NFR sur preuves, traçabilité, gouvernance, synthèse et planification. Aucune correction ni relance des suites. Relectures distinctes déclarées pour les incréments 002 à 004, dont check354 après retry354. Ces passes locales ne constituent pas des avis indépendants supplémentaires.

## Matrice de couverture

[Conception](../../conception.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [spécification](../../../../specification/specification.md), [référence](../../../../reference/specification-cockpit-local.md) et [NFR](../../../../specification/exigences-non-fonctionnelles.md). Numérotation selon la story. Rattachement manuel des NFR de 001, story sans liste structurée.

| Critère et tâches | Attendu et risque | Preuve et observation |
|---|---|---|
| C1 001 002 003 004 | Choisir à la création et à la reprise sans perdre les rôles ou la révision | profile-restart.mjs write/read, ancien projet sans profil, deuxième SHA, modèle de revue et avis conservés après recréation sans catalogue. Régression des mutations après migration bloquée B03 |
| C2 001 003 | Rejeter le YAML incomplet, filtrer par projet et distinguer deux agents | ProfileTest 13/13, profile.schema.json et ProfileManifest contrôlent étapes, capacités, entrées, sorties, ressources, skills, modèles, harnais et identités distinctes. Sonde Git avec deux versions visibles et exclusion du profil hors portée |
| C3 001 002 004 | Refuser sans effet et confirmer le changement | ProjectResourceTest 25/25, profil refusé en 400, formulaire conservé, confirmation explicite, aucun appel de profil au moteur témoin |

| NFR et tâches en complément de 001 | Critère et attendu | Observation et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 · 004 | C1 C3 noms, ordre, focus, clavier et navigateur | Sonde Chromium ci-dessous et 46 parcours réussis |
| NFR-A-004 NFR-A-005 NFR-A-011 · 004 | C3 erreur textuelle associée, ≥ 4,5:1 et aucune nouvelle violation axe | États refusés mesurés à 4,55 minimum, contrôle complémentaire du champ vide ci-dessous |
| NFR-E-005 NFR-E-006 NFR-R-004 · 004 | C3 signaler attente, reprendre sans perte ni doublon | profile-restart.mjs vérifie désactivation, réactivation, saisie et sélection |
| NFR-S-001 NFR-S-003 NFR-S-007 · 002 003 | C1–C3 limiter par propriétaire et passerelle | ProjectService.profiles et workflowSelectionUsesProjectPermissionsAndAtomicReplay, tiers 404 sans corps, GatewayBoundaryTest 4/4 |
| NFR-S-002 NFR-S-004 NFR-S-006 · 002 003 | C3 données isolées, aucun marqueur privé, audit unique | check_logs et assertions canary-private, deux phases avec un appel témoin chacune. testAudit et pile jetable eef096343208 retirée |
| NFR-R-001 NFR-R-005 · 003 005 | C1 C2 préserver les données sur reprise et migration | Sonde réelle réussie sur base neuve et existante. Historiques action et idempotence du test de mise à niveau non atteints B03 |
| NFR-R-002 NFR-R-003 · 002 005 | C3 rejeu unique et concurrence 412 | ProjectResourceTest et FreshMutationTest 12/12 pour ce dernier. Variante après migration bloquée B03 |
| NFR-Q-001 NFR-Q-007 · 005 | Tous, aucune erreur nouvelle, frontières respectées | Comparaison ci-dessous, ProjectActionsBoundaryTest 1/1 et aucune nouvelle dépendance entre modules relevée |
| NFR-Q-006 NFR-Q-009 · 002–005 | Tous, revue et non-régression | Relectures des incréments et tests ciblés. Build global rouge B03 |

Pas de modification CI/CD ou worker, familles C et W hors périmètre. Surveiller la durée du catalogue local, 16 révisions maximum, deux appels Git par entrée avec délai de 2 s chacun. Aucun budget de latence prescrit ni mesure de charge.

## Conception et diagnostics

SOLID et DRY. GitProfiles isole la lecture, ProfileManifest le schéma et ProfileCatalog injecté la compatibilité. Extension par manifeste dans les bornes du MVP. Aucun changement de substitution pour ProjectReferences. Le serveur décide de la portée, la confirmation React protège la saisie. KISS et YAGNI. Instantané JSON nullable en V1.5.0, aucun moteur ajouté. GET profiles par projectId facultatif, profileRevision facultative en création et PATCH, profile en lecture. Client généré examiné sans régénération. Identifiants, diagnostics et tests examinés en anglais. Le test d’évolution contient deux attentes figées désormais obsolètes.

errors-v1, build/validation/035-final/summary.json, pass, 4 comparaisons, 0 attente, 0 régression, full=false, promotion=false. Même HEAD, empreintes des exports c9f227c2de47b004ec56e7d96cc9c8ca90f1f5cc102a49d361532028a0280d06 puis 1071bdede522d10aac7c3781ebfe935e1d2b070b69828def277ffcd833cff022. Aucun diagnostic dans les huit exports. javac 25 et Checkstyle 10.26.1 couvrent chacun 76 puis 81 fichiers, TypeScript 5.9.3 45 puis 51, ESLint 10.17.0 34 puis 37. Inspections IDE facultatives non mesurées.

## Exécutions du cycle

Depuis la racine, journaux sous build/reprise/. Codes numériques uniquement lorsque conservés.

| Commande ou procédure | Résultat et preuve |
|---|---|
| Gradle ciblé ProfileTest et sélection ProjectResourceTest | Succès 14 cas, 32 s, target.log et suivi |
| npm.cmd --prefix web run check et run lint, test -- Profile | 0 et 0, ciblé 1 puis 0, retry004/codes.log |
| python -B tools/verify_project_profiles.py | Succès, 197 s, retry004/integration.log. Base neuve 1.0.0 à 1.5.0 et existante 1.4.0 puis 1.5.0 |
| build/reprise/ui.ps1 | Chromium 46/46 en 51,4 s, ui.log |
| .\gradlew.bat build avec JDK 25 | 1 en 4 min 1 s, 26 tâches exécutées, 159 résultats dont 158 verts et 1 erreur d’initialisation, 0 ignoré. full035/gradle.log, results.csv, exit.txt et XML. buildWeb atteint, packaging global non validé |
| npm.cmd --prefix web test | 0, 92/92 sur 12 fichiers en 9,86 s, full035/web.log et exit.txt |

### UI

Chromium 320 × 900 et 1280 × 900. Dans les deux formulaires, tabulation, flèches, Entrée et espace parcourent les choix et la confirmation. Refus, retour du focus, maintien du brouillon, sauvegarde et reprise vérifiés, puis confirmation au pointeur séparée. Le défaut de focus initial à 320 est corrigé selon retry004/integration.log. Aucune violation axe rapportée. Le champ edit-description vide reste incomplet pour axe. La première mesure contrast.log échoue faute de ratio retourné. filled.log conserve une règle incomplète à chaque largeur mais le calcul direct des couleurs noir sur blanc donne 21:1 aux deux largeurs. Pas de certification WCAG ni essai manuel avec lecteur d’écran.

## Rapprochement et suite

[Édition précédente](../2026-12-27-2149-0178e43/index.md). B01 → 002 démarrage et rejeu, B02 → 003 migrations et redémarrage, UI01 → 004 focus et refus revalidés. La comparaison de Q01 est démontrée. La tâche 005 reste ouverte pour son exigence de build vert, bloquée par B03 comme 001. Ne pas dupliquer ces tâches. Après correction autorisée, faire relire les assertions et renouveler les contrôles affectés avant toute clôture. Surveiller les échecs de migration et les délais Git. Guide et journal différés.

Reprise éventuelle sur autorisation distincte uniquement, $validation-workflow-fr story 035 UI avec corrections fiche docs/stories/035/validation/2026-12-27-2328-0178e43/B03.md