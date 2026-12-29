# Story 063 · Rapports Jenkins · NO GO

Audit UI du 27 décembre 2026 à 21 h 49, cycle 001, première édition. Aucune intégration. La reprise unique est consommée et la [seconde relecture](../../cycles/001/suivi.md) est défavorable.

- Cause stable : ci.junit.cross-document-loss
- Cause stable : ci.jenkins.interruption-attribution
- Cause stable : ci.python.missing-failure-detail
- Cause stable : ci.jenkins.missing-qualification

## Candidat et mandat

Racine ., branche story/063. Base fournie, merge-base et HEAD identiques à 0178e4379410b3e75679900dbd180ee581db6d3c. Aucune modification indexée. État de travail révision 3, 15 empreintes CI sur 15 identiques à build/inputs-3.json (SHA-256 du fichier 3878778b089f3558924c2ca641d677e0f3e4431f404c16917f15f8e42c67decb). Candidat non figé, preuves locales seulement.

Vague 1, lecture de git status --short --untracked-files=all et des différences contre HEAD et base. Neuf fichiers suivis sous ci (broker.py, Jenkinsfile, deux Dockerfile, prepare.py, step.sh, verify.gradle, test_build.py, test_cluster.py). Six nouveaux (report.py, test_report.py, reports.groovy, report_test.groovy, Coverage.java et collect.cjs). Documents de préparation, conception, qualité, cycle et tâche 001 préexistants. Pas de changement applicatif étranger détecté.

## Matrice métier et couverture

[Critères dans leur ordre](../../story.md), tous obligatoires pour la tâche 001. Les numéros suivants désignent les suites proposées. Vagues 2 et 3, preuves rapides et lacunes.

| Critère | Attendu et risque | Preuve et observation | Suite |
|---|---|---|---|
| C1 | Historique, SHA demandé et testé, relance, métadonnées sans tests | Jenkinsfile 12–16 et report_test.groovy 31–45,84, simulation seule. test_real_cluster non joué | 005 |
| C2 | Ordre, motif, durée, commande, origine du rejeu | CheckSummary.create et test_build.py 511–547 divergent sur une commande jamais soumise. Motif fast-forward simulé | 003,005 |
| C3 | Totaux fiables par module, durée et détail de chaque erreur Java, web, E2E et autres suites publiées | test_report.py couvre zéro, absence et titres E2E. duplicates.log perd un échec. Sonde Python, deux incidents et un diagnostic générique | 002,004,005 |
| C4 | Écarts sur référence compatible, zéro distinct de l’absence | report_test.groovy 30–58,88–122 distingue phases, branches et profils en mémoire. Mesures du runner réel inconnues | 005 |
| C5 | Résultats partiels, droits, rétention, neutralisation | Contrôle d’identité et échappement simulés. Rapport incomplet mal signalé pour Python. Accès direct et rétention réels non vérifiés | 002–005 |
| C6 | Verdict #027 invariant et consultation autonome | test_publication_failure_does_not_change_admission_or_manifest réussi dans normal-temp.log. Pas de dépendance visible au cockpit ou à SonarQube. Qualification complète absente | 005 |

## Conception et risques

SOLID, le collecteur isolé fournit des documents au modèle Python puis au rendu Groovy. Pas de hiérarchie substituable modifiée. Les consommateurs utilisent une projection versionnée distincte du manifeste. L’extension à Python laisse le contrat de détail incomplet (B03). DRY, la règle de priorité des résultats dans junit ne s’applique pas au second niveau de regroupement (B01). KISS, déduire une interruption de la première pièce absente confond plusieurs états (B02). YAGNI, aucune infrastructure supplémentaire spéculative relevée. Aucun cycle d’import observé sur le chemin broker → report → runner. Code, tests et commentaires modifiés en anglais.

Sécurité et robustesse, doctype rejeté, accès Item.READ, CSP et filtrage des identités présents. Éprouver le refus sur deux jobs et les archives. Performance, documents plafonnés à 512, projection à 512 Kio et attente bornée à 30 reprises. La recherche de référence parcourt les builds précédents. Surveiller la durée sur historique long, exploration facultative sans seuil inventé.

## Vague 4, diagnostics et exécution

Politique errors-v1 du [plan](../../cycles/001/plan.json). Depuis la racine sur la révision 3 sous Windows x64, dossier de preuves build/increment063/. Les journaux sans code explicite restent identifiés comme tels. Pas de reprise de comparaison en attente.

| Outil, périmètre et méthode | Code | Erreurs / avertissements | Preuve et limite |
|---|---|---|---|
| Python 3.13.7, python -B -m unittest discover -s ci -t . -p "test*report*.py" | non inscrit | 0 / inconnus au dernier passage | normal-temp.log, 10/10 en 0,320 s. report.log et retry.log en échec avant reprise, accès temporaire refusé |
| JDK 25.0.5.1, java -cp "$lib/*" groovy.ui.GroovyMain ci/jenkins/report_test.groovy, Gradle 9.9.4 | non inscrit | inconnus | groovy.log, deux groupes réussis avec objets simulés, sans classes Jenkins |
| Node 24.22.1, node --check ci/runner/collect.cjs | 0 | 0 / 0 | syntaxe seule, sortie vide |
| JaCoCo 0.8.13 et Coverage.java | inconnu | inconnus | jacoco.log, empreintes agent et core conformes au Dockerfile, Coverage.class présent sans rapport complet |
| Sonde GroovyMain -e avec store et summarize, puis python -B sur projection quick | 0 et 0 | sans objet | B02 et B03 reproduits, premier appel GroovyMain avec tiret non accepté, code 1 |
| git diff --check et python -B tools/workflow.py --missions docs/stories/063/cycles/001/missions.json | 0 et 0 | 0 / 0 | diff suivi et déclarations uniquement |
| javac, Checkstyle, TypeScript, ESLint, verifyModules, packaging et intégration du runner | non lancés | inconnus | absence de comparaison et de résultats complets. Contrôles quick de ci/runner/step.sh à qualifier dans la pile réservée |
| JetBrains Project_Default | non lancé | inconnus, faibles compris | recommandé, hors blocages |

IAFlow 0.4.0, doctor, capabilities et plan test confirment la liaison locale, 18 extensions modifiées, aucune manquante. Les 32 tests de compatibilité du [reçu initial](../../cycles/001/recu-initial.md) concernent un état antérieur. Aucune extrapolation. Vague 5 exclue en audit.

## UI et exigences non fonctionnelles

[Protocole](../../non-fonctionnel.md), [spécification](../../../../specification/exigences-non-fonctionnelles.md) et [qualité](../../qualite.md). Vérifications essentielles bloquées après avis défavorable, sans réservation de pile jetable. Aucun navigateur utilisé, aucune capture, trace ou mesure axe du candidat. La suite cockpit validate-ui.ps1 seule ne couvre pas Jenkins. Pas de certification WCAG.

| NFR de la tâche 001 | Critère et oracle | Observation et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 NFR-E-001 NFR-E-007 | C1–3, Playwright Chromium 1280 et 320 px, pointeur puis Tab et Entrée, historique → Build checks → diagnostic → retour, ordre, focus et noms accessibles | Bloquant V01, HTML seul, CheckPage.render |
| NFR-A-004 NFR-A-005 NFR-A-011 | C2–5, erreur, interruption, pièce expirée et métadonnées, annonce textuelle, contraste ≥ 4,5:1 et aucune nouvelle violation axe, analyser les cas incomplets | Bloquant V01, texte simulé sans mesure ni preuve d’annonce |
| NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-006 | C5, deux jobs isolés, refus sur page et JSON, aucun marqueur dans journaux ou réponses | test_report.py filtre le témoin, test_build.py 391–412 non exécuté, séparation non démontrée |
| NFR-R-001 NFR-R-002 NFR-R-004 NFR-R-005 | C2–5, interruption, rejeu unique, indisponibilité explicite et reprise | B01–B03, expiration simulée, reprise réelle absente |
| NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | C1–6, compilation sans nouvelle erreur, conception, frontières et régressions | Revue ci-dessus, verifyModules et comparaison manquants, ajouter les témoins B01–B03 |
| NFR-C-006 NFR-C-007 NFR-C-008 | C3–6, identité SHA et tentative, substitution rejetée, diagnostic après nettoyage | Groovy rejette la pièce étrangère. Manifestes et conservation réels à confirmer |
| NFR-C-010 NFR-C-011 | C5–6, ni accès croisé ni résidu | Inventaires et isolation non observés, V01 |

Les règles NFR-W-001 à 005 et 007 à 009 encadrent ce rapprochement et la réutilisation des preuves. W7 reste incomplet. Pas de saisie, de mutation métier, de modification de la passerelle, de l’ordonnanceur ou des quotas de branche et de cluster. Les contrôles associés n’ajoutent aucun parcours propre à ce diff. Suivi après intégration réservé à #059.

## Avis et gouvernance

Vague 6, traçabilité locale défavorable faute de candidat qualifié. Registre [missions](../../cycles/001/missions.json) valide, auteur dev063, reprise fix063 et relectures review063 puis second063 distinctes. Audit063 en contexte neuf à partir de 21 h 46, plafond de 12 min, modèle et coût non mesurés. Quatre places occupées lors de la répartition. Passes locales séquentielles selon les profils, planification comprise. Aucune autocertification. Le parent coordonne les avis indépendants qa_trace, qa_governance et qa_synthese. Aucun service lancé, aucun changement produit, Git ou historique. Seuls ce dossier et les tâches proposées sont écrits.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | À corriger | story_realisation | Aucun | Conserver les échecs entre documents JUnit |
| [B02](B02.md) | P1 | À corriger | story_realisation | Aucun | Distinguer interruption effective et étape jamais démarrée |
| [B03](B03.md) | P1 | À corriger | story_realisation | Aucun | Donner un diagnostic expurgé par échec Python |
| [V01](V01.md) | P1 | Contrôle bloqué | story_realisation | [B01](B01.md), [B02](B02.md), [B03](B03.md) | Qualifier le parcours Jenkins sur le candidat figé |

## Planification

Contrôle préalable, quatre constats sans attribution, prochain numéro 002. Créations B01 → 002, B02 → 003, B03 → 004, V01 → 005. Aucun réemploi de tâche corrective. La tâche 001 porte la réalisation générale et reste intacte, sans répétition de son implémentation. Première correction planifiable 002. Les trois corrections sont indépendantes, à sérialiser sur les fichiers communs. La qualification 005 attend les trois et une revue favorable. Aucun mandat d’exécution conféré. Le plan du cycle 001 reste historique.

Après nouvelle autorisation seulement, reprise ciblée possible avec `$validation-workflow-fr story 063 UI avec corrections fiche docs/stories/063/validation/2026-12-27-2149-0178e43/B01.md`.

## Contrôle de publication

Fin à 21 h 51, environ cinq minutes. Le premier contrôle du plan a refusé le profil qa_correction comme auteur de tâche. Les quatre attributions ont été harmonisées avec story_realisation, profil généraliste autorisé par cycle.py pour le code CI hors spécialités. Relectures distinctes selon les fiches. Contrôle strict de conversion et python -B tools/workflow.py --story 063 réussis, codes 0. Prochain numéro libre 006. Correspondance NFR manuelle requise pour cette story ancienne. Ces résultats portent sur le dossier et le plan uniquement.
## Avis indépendants de fin de cycle

- trace0178 confirme les 15 empreintes produit sur la base 0178e43 et la présence des 25 exigences du protocole. La révision locale 3 reste sans réservation de suite complète.
- govern0178 confirme le périmètre des écritures. Les liens de relecture ont été ajoutés aux registres vérifiés. Les passes locales partagent le contexte de validation. Les durées et coûts individuels ne sont pas attestés.
- synth0178 confirme le NO GO. Les contrôles stricts portent sur le dossier. Les parcours réels manquants et les erreurs bloquantes restent ouverts.

increment063 confirme les 10 tests Python et les groupes Groovy. Le cas entre suites reste démontré dans build/increment063/duplicates.log. Les 32 tests antérieurs à la correction ne qualifient pas cette révision. Deux incidents Python sont regroupés et l’interruption reste mal attribuée.
