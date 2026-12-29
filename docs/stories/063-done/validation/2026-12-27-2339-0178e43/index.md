# Story 063 — Rapports Jenkins — NO GO

Audit UI du 27 décembre 2026 à 23 h 39, [cycle 002](../../cycles/002/suivi.md). Deux scénarios Jenkins sur trois passent. Le témoin positif reste sans mesure web et interrompt la qualification. Aucun correctif, aucune nouvelle exécution des suites ni décision de promotion dans cette passe.

- Cause stable : ci.web.coverage-missing-positive-witness
- Cause stable : ci.jenkins.missing-qualification

## Candidat

., story/063, base commune et HEAD 0178e4379410b3e75679900dbd180ee581db6d3c. Révision locale 11, empreinte dc0fa5c3d3c6d93974ea1ba8a144dcd9e797aef2d2d9d6b5b8a85ae8df7c2c6c. map063 confirme les 17 empreintes CI. Git status détaillé et diff contre HEAD, rien d’indexé, 11 fichiers suivis modifiés (broker, isolation, python_checks, deux Dockerfile, Jenkinsfile, prepare, step, verify.gradle et tests build/cluster), six ajouts sous ci (report.py, test_report.py, reports.groovy, report_test.groovy, Coverage.java et collect.cjs). Documents de préparation, cycles, tâches et audits distincts. Avertissements Git de conversion LF/CRLF. La mention de 028 dans le [plan](../../cycles/002/plan.json) est étrangère à cet audit.

## Critères et couverture

[Story](../../story.md) et [qualité](../../qualite.md). Tâche 001 pour tous les critères, 005 pour la qualification. criteria063 et verify635 défavorables à la clôture.

| Critère | Attendu et risque | Observation, preuve et suite |
|---|---|---|
| C1 | Historique, branche, SHA, tentative, relance et métadonnées | test_real_cluster passe, historique et absence de tests visibles. Relance comparable non atteinte, ci/test_build.py:517-519, V01 |
| C2 | Ordre, commandes, durées, motifs, origine du rejeu | Interruption entre étapes vérifiée. Rejeu par avance rapide non atteint ligne 525, V01. Réserve de concurrence ci-dessous |
| C3 | Totaux par suite, durées, erreurs, ignorés et diagnostic | Régressions 002 et 004 couvertes, modèle Java/web/E2E testé. Accès au test en échec après arrêt des agents non atteint lignes 526-532, V01 |
| C4 | Mesures et écarts fiables, anomalies disponibles, absence ou zéro distincts | Première référence absente comme attendu, Java 60,05 %, web indisponible sur témoin positif ligne 516, B04. Comparaisons et changement de profil bloqués, V01 |
| C5 | Résultats partiels, conservation, droits et neutralisation | Interruption et absence de contenu actif sur les vues essayées. Refus directs sur deux jobs et expiration non établis lignes 533 et suivantes, V01 |
| C6 | Décision #027 intacte, consultation autonome | Premier manifeste PASS sans cockpit ni SonarQube. Modèle distinct, vérification après échec incomplète, V01. Suivi après intégration hors cible #059 |

### Revue de conception et des risques

SOLID, le runner collecte, ci/report.py interprète et Jenkins présente une projection distincte du manifeste. Pas de hiérarchie substituable touchée. Le contrat de mesure optionnelle permet une indisponibilité mais masque la cause en cas d’exception dans collect.cjs:73-78. DRY, retain_worst centralise la priorité des résultats. KISS, le marqueur de démarrage et le document sont lus séparément dans ci/jenkins/Jenkinsfile:72-92. Si les deux arrivent entre les lectures, la boucle peut sortir avant récupération du marqueur. UNKNOWN possible, risque C2 non reproduit à caractériser dans V01. YAGNI, aucune infrastructure supplémentaire relevée. Pas de dépendance applicative inversée identifiée. Changements de code, tests et commentaires en anglais sur les extraits revus.

Sécurité et robustesse, lecture de fichiers ordinaires bornée et données traitées comme non fiables, droits directs à démontrer. Performance, lecture V8 limitée à 96 Mio, processus Node à 256 Mio de tas et sortie à 12 Mio. Aucun dépassement démontré. Surveiller les volumes et la durée de collecte sans exposer de données. Le [reçu 005](../../cycles/002/task-005.md) décrit une sonde Windows distincte, sans conclusion sur Linux.

### Exécution et diagnostics

Preuves existantes depuis la racine, JDK Temurin 25.0.5.1. Détails et conditions dans le [suivi](../../cycles/002/suivi.md). Aucune relance des services ou suites dans cette reprise.

| Commande ou scénario | Résultat et code | Preuve locale |
|---|---|---|
| python -B -m unittest discover -s ci -t . -p "test*report*.py" | 17/17 en 1,093 s, 0 | build/reprise/retry005/report-final.log et codes-final.log |
| node --check ci/runner/collect.cjs, GroovyMain ci/jenkins/report_test.groovy, workflow, syntaxe et diff | 0 chacun, deux groupes Groovy simulés | build/reprise/retry005/{node,groovy,workflow,codes-final}.log |
| Lanceur isolé build/next063/probe.py, ClusterTests.test_real_cluster | 1/1 en 33,495 s, 0 | build/next063/final-metadata.log |
| Même lanceur, BuildTests.test_cancelled_between_stages puis test_build_checks_history | 1/2 en 406,792 s, 1, arrêt du second à la ligne 516 | build/next063/final-build.log privé, ne pas diffuser le HTML |
| errors-v1 | pass, 4/4 paires, 0 en attente, full=false, promotion=false | build/reprise/8bbe5e09d359/lf/summary.json, relevé antérieur aux missions, voir actualisation ci-dessous |

Les six étapes du premier témoin et son manifeste réussissent. La suite intégrale du candidat reste suspendue. Les compteurs de diagnostics manquants ne valent pas zéro. Inspection JetBrains non attestée, recommandée. Aucun contrôle du cockpit seul ne qualifie ce parcours Jenkins.

## UI et matrice non fonctionnelle

[Protocole](../../non-fonctionnel.md) et [spécification](../../../../specification/exigences-non-fonctionnelles.md). Chromium Playwright 320 × 800 et 1280 × 800, pointeur et clavier Tab, Maj+Tab, Échap et Entrée selon la cible. Historique du job → build → Build checks → Back to build. ci/test_cluster.py:32-145 et journaux ci-dessus. Les mesures axe concernent le parcours clavier. La sonde antérieure matrix3.log sur métadonnées seules ne qualifie pas les autres états.

| Obligations | Critères, tâches et oracle | Observé et limites |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | C1-3, 001/005, liens nommés, focus et retour aux deux largeurs | Métadonnées et interruption vérifiées, test en échec et Diagnostic JSON bloqués, P1 V01 |
| NFR-A-004 NFR-A-005 NFR-A-011 | C2-5, 001/005, texte d’état, contraste ≥ 4,5:1 et aucune nouvelle violation | Assertions satisfaites sur les deux états, zéro violation axe. Les résultats indéterminés ne sont pas consignés par measure. Échec et expiration à vérifier, sans certification WCAG |
| NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-006 | C5, 001/004/005, deux lecteurs, refus et secret témoin absent | Pile jetable et tests synthétiques, filtrage 004. Contrôle croisé et journaux après échec non démontrés |
| NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 | C2-5, 001/002/003/005/006, interruption cohérente, rejeu unique, absence lisible et reprise | Interruption et tentative suivante passent, doublons couverts. Réserve C2, B04 et référence après relance non vérifiée |
| NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | C1-6, 001 à 006, diagnostics, conception, frontières et régressions | Revue et comparaisons ci-dessus, essais de modules ciblés en 003. Suite générale manquante, régression B04 à couvrir |
| NFR-C-006 NFR-C-007 NFR-C-008 | C3-6, 001 à 006, candidat exact, rejet de substitution, conservation | 17 empreintes, manifeste du témoin et relecture hors ligne 002. Conservation réelle après échec et refus de substitution à confirmer |
| NFR-C-010 NFR-C-011 | C5-6, 001/005, isolation et absence de résidus | build/reprise/before-* et after-* identiques pour conteneurs, volumes et réseaux selon suivi. Accès croisés non entièrement exercés |

## Rapprochement et planification

[Édition précédente](../2026-12-27-2149-0178e43/index.md). Les reçus [002](../../cycles/002/task-002.md), [003](../../cycles/002/task-003.md) et [004](../../cycles/002/task-004.md) établissent les corrections de B01 (doublons interdocuments), B02 (attribution entre étapes) et B03 (diagnostics Python) avec tests rouges puis verts. Aucune régression de ces causes établie. V01 reste ouverte.

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B04](B04.md) | P0 | À corriger | story_realisation | Aucun | Mesurer la couverture web du témoin positif |
| [V01](V01.md) | P1 | Contrôle bloqué | story_realisation | 002, 003, 004 validées | Finir la qualification Jenkins |

B04 → 006, création ciblée, première correction disponible. V01 → 005, réemploi sans modification des dépendances ni du prompt antérieur. Préparation indépendante, qualification finale après rétablissement du témoin. 001 reste ouverte et porte la story complète. Aucun nouveau cycle ni exécution autorisée par cet index.

Sur mandat ultérieur uniquement, `$validation-workflow-fr story 063 UI avec corrections fiche docs/stories/063/validation/2026-12-27-2339-0178e43/B04.md`.

## Contrôle de conversion

Le contrôle préalable a trouvé V01 attribuée à 005 et B04 sans attribution. Après création de 006, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/063/validation/2026-12-27-2339-0178e43/index.md --strict` et `python -B tools/workflow.py --story 063` passent, codes 0. Ordre 006 puis 005, prochain numéro 007. Les profils story_realisation, qa_regression et qa_accessibilite existent. Le contrôle automatique indique une story ancienne sans correspondance NFR, revue manuelle dans la matrice. Aucun changement de contrat API. Cette validation documentaire ne lève aucun blocage produit.
## Avis de clôture

- **Traçabilité.** trace063final confirme les 17 empreintes CI du lancement, la correspondance des quatre documents figés, les liens de cette édition et la couverture documentaire des 25 NFR. L’échec à la ligne 516 est établi. La course C2 reste une hypothèse.
- **Gouvernance.** governance063final confirme les trois registres, les relectures distinctes, le périmètre CI et les inventaires Docker. Après interruption, la mission audit063 a repris dans la session resume063 sur le même dossier. Les sessions de reprise map063 et criteria063 ont recommencé les deux lectures du [registre](missions.json). Les résultats de la première tentative interrompue ne sont pas comptés. Les identifiants de session de reprise n’étaient pas distingués dans ce registre. Les trois contrôles finaux ont leurs propres identifiants dans build/reprise/closure-reviews.json. Coûts et durée cumulée inconnus.
- **Diagnostics.** Le relevé local build/reprise/closing-summary.json indique l’empreinte actualisée et le dossier contenant les quatre comparaisons errors-v1 et la provenance des résultats réutilisés. Il ne valide ni le parcours Jenkins restant ni une promotion.
- **Synthèse.** synthese063final confirme le NO GO sur B04 et V01. Le tableau demandé lors de cette revue figure ci-dessous. Les tâches 002 à 004 restent terminées. La correction 006 précède la reprise de 005 puis la conclusion de 001.

### Diagnostics par outil

Les deux valeurs indiquent la référence 0178e43 puis le candidat. Les temps de javac et Checkstyle correspondent à la même invocation Gradle et ne se cumulent pas.

| Outil | Version | Fichiers couverts | Erreurs | Avertissements | Nouveaux | Aggravés | Inchangés | Améliorés | Résolus | Durée en ms | Résultat |
|---|---|---|---|---|---|---|---|---|---|---|---|
| javac | 25 | 76 → 76 | 0 → 0 | 0 → 0 | 0 | 0 | 0 | 0 | 0 | 72628 → 45900 | PASS |
| Checkstyle | 10.26.1 | 76 → 76 | 0 → 0 | 0 → 0 | 0 | 0 | 0 | 0 | 0 | 72628 → 45900 | PASS |
| TypeScript | 5.9.3 | 45 → 45 | 0 → 0 | 0 → 0 | 0 | 0 | 0 | 0 | 0 | 3430 → 2978 | PASS |
| ESLint | 10.17.0 | 34 → 34 | 0 → 0 | 0 → 0 | 0 | 0 | 0 | 0 | 0 | 5537 → 4815 | PASS |

Les quatre fichiers JSON de référence figurent dans build/reprise/master de l’espace principal. Le champ source de build/reprise/closing-summary.json désigne les quatre exports candidats et reuse.json. Les sources couvertes et les configurations normalisées concordent. Les fichiers CI Python et Groovy sont hors de cette comparaison. Aucun résultat IDE n’est déduit de ces compteurs.
