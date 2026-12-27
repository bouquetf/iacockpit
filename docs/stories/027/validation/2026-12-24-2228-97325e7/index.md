# Story 027 — Validation du 24 décembre 2026 — NO GO

[Story](../../story.md) · [Plan figé](../../cycles/001/plan.json) · [Qualité](../../qualite.md) · [Seuils](../../non-fonctionnel.md) · [Mesures](../../cycles/001/task-002.md) · [Missions](../../cycles/001/missions.json)

Le contrôle de construction sait tester une combinaison et détecter des substitutions de rapports. Une interruption laisse un fichier temporaire. La décision de promotion, les contrôles du paquet et les comparaisons exigées restent incomplets. Ne pas promouvoir.

## Périmètre et état

Audit unique en lecture du produit, premier dossier, sans correction. Worktree `.worktrees/027`, branche `story/027-evidence`. Base demandée, ancêtre commun et HEAD identiques, `97325e7bd8df14c89da8e64073d6458e58071605`. Index Git vide. `git diff` et `git diff 97325e7` concordent, 14 fichiers ci/ avec +1014 et −126 lignes. Empreinte de contrôle du diff transmis par PowerShell à git hash-object avant audit `6f51bc5dc7520b59584b847cc061acfd36222d44`. Hors Git avant audit, 18 documents de cadrage, préparation, tâches et cycle sous docs/stories/027. Aucun fichier étranger repéré.

- source.py, registry.py et client.py figent la cible, étendent la déduplication et migrent SQLite v4 vers v5.
- jenkins/init.groovy, Jenkinsfile, broker.py, isolation.py et snapshot.py coordonnent une ou deux séries sous protocole 027. Drainer puis sauvegarder avant toute migration, mettre à niveau les composants ensemble selon ci/README.md:156.
- evidence.py et README.md définissent le manifeste v3. test_broker.py, test_build.py, test_ci.py et test_python_checks.py couvrent le changement. Aucune modification du client web, du contrat REST ou des droits applicatifs.

## Critères et couverture

| Critère | Action et résultat attendu | Observation et limites |
|---|---|---|
| C1 | Échanger un rapport vert entre builds, même après recalcul du digest, doit bloquer | ci/test_broker.py:1135 et ci/evidence.py:367–379 lient le contexte. Décision terminale de promotion absente. |
| C2 | Tester les deux entrées figées, refuser conflit et incompatibilité | ci/snapshot.py:151–189, ci/test_broker.py:462–602, ci/test_build.py:888–945. Conflit bloqué, réutilisation en avance rapide et deux passages en divergence. Reprise incomplète N1. |
| C3 | Associer parcours, axe, mesures et inspection au paquet | ci/runner/probe.py:12 se termine à package. Aucun rapport N3 lié au paquet. |
| C4 | Détecter rapport remplacé ou périmé | ci/evidence.py:344–459, ci/test_broker.py:581,1104,1135 contrôlent commande, durée, identité et empreinte. Les pointes actuelles restent hors consultation historique. |
| C5 | Relire échec puis correction sans fuite, distinguer exemption motivée | ci/test_broker.py:1156–1177 et ci/evidence.py:542–565 couvrent FAIL/PASS, pas l’exemption. |
| C6 | Refuser cycle, dépendance interdite, accès direct et inspection périmée | ci/evidence.py:28–38 et ci/test_broker.py:292 couvrent des tâches Gradle. La présence de verifyModules ne prouve pas tous les refus ni les inspections. |
| C7 | Sans hook ni verdict SonarQube, refuser une alerte introduite par combinaison | ci/evidence.py:41–48 et ci/runner/probe.py:12 ne rattachent aucune comparaison complète à la cible. |

## Preuves de construction et mesures

Depuis la racine imposée, le [reçu 002](../../cycles/001/task-002.md) consigne `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks`, code 0, 104 tests en 2 438,289 s sous Python 3.13.7 avec Jenkins jetable. Réutilisation sur instruction, sans relance. Les 91 puis 93 tests de 001 sont historiques. Le reçu 002 documente une campagne sur des candidats synthétiques, sans attestation du SHA de livraison ni empreinte globale exhaustive de la suite. Les contrôles de construction de ces candidats ne certifient pas la story entière.

| Seuil | Résultat et dispersion | Conclusion |
|---|---|---|
| N1 | Sonde 002 code 1, après deux reprises BLOCKED mais combined/java.json.pending subsiste. Voir ci/evidence.py:512–540. | Échec, aucun faux succès observé. |
| N2 | Quatre refus et témoin de déplacement seul exigés sur la combinaison | Non démontré. |
| N3 | Playwright 1.66.1, axe 4.14.1 et clavier sur paquet isolé | Bloqué. |
| N4 | Trois demandes, deux branches, reprise. Admissions 154, 144, 77 ms (<60 s). Durées 245477, 124862, 122697 ms (<1800000). Pic deux, aucun chevauchement par branche. Vérification exploratoire 100, 72, 65 ms. | Seuils observés sur une série de 247,7 s. Deux copies froides indépendantes non attestées. |

Le protocole prévoit 4 CPU, 8 Gio et 10 Gio temporaires par runner. Les mesures citées ne démontrent ni les deux séries complètes ni toutes les conditions de nettoyage. Surveiller files, durées par phase, résidus et corrélation tentative/build après reprise.


## Conception et risques

La séparation admission SQLite, préparation Git isolée et vérification hors ligne répond aux axes SRP, DIP et ISP (ci/registry.py:33–42, snapshot.py:98–110, evidence.py:414–462). Les conversions d’archives v3 en v1/v2 testent la substituabilité (ci/test_broker.py:1331–1348). Compléter par un historique migré réel. Le rejet du protocole 026 par le courtier est prévu après drainage. Formaliser la clé de déduplication étendue dans l’ADR 002 conformément à [la conception](../../conception.md).

La règle de référence dupliquée diverge entre Python et Jenkins (B02, DRY). La répétition des six noms d’étapes dans le Jenkinsfile:22–26 complique une extension (OCP/KISS). Dériver la série préfixée lors de la modification correspondante est une amélioration facultative. Aucune abstraction spéculative relevée (YAGNI). La vérification renvoie des chemins relatifs au dossier du passage sélectionné. Exiger une résolution explicite du paquet combiné lors de la décision (B05).

La réconciliation par étape peut doubler le coût de consultation avec deux passages (ci/broker.py:177, ci/client.py:79,106–135). Estimation pour deux jobs, hors observateur, 18 puis 36 GET. L’historique complet et la migration d’index sous verrou appellent une surveillance des délais et de la mémoire, sans dépassement mesuré. Les mesures à 100 et 10 000 builds sont exploratoires, hors critères. Le motif d’une archive directement modifiée sur l’hôte relève de R01 à confirmer, sans exposition observée en fonctionnement normal.


## Interface et confidentialité

Aucun écran, flux REST ni jeu de données web modifié. La consultation est une CLI. Essai isolé en mémoire depuis la racine avec `python -B -`, lecture JSON simulée d’un initial_manifest 027 sans cible, build 1, étape java sans rapport, motif SYNTHETIC_MARKER. La fonction summary réelle affiche le marqueur à 80 et 120 colonnes avec BLOCKED. L’assertion de masquage sort avec le code 1. Le scénario suppose une modification directe du stockage hôte, hors fonctionnement normal. Aucun secret réel utilisé.

C3/N3 reste obligatoire sur le paquet exact. Le script web/scripts/validate-ui.ps1:14–19 reconstruit l’application locale. Il n’a pas été lancé, la validation d’un changement visuel du produit est non applicable et ce rebuild ne qualifie pas le paquet combiné de la CI. Aucun navigateur piloté, aucune trace, capture, results.json ni html/index.html liés au paquet. Aucun constat de conformité WCAG.

| Écran, état | Navigateur et saisie prévus | Étapes et résultat attendu | Observation |
|---|---|---|---|
| Projets et actions, édition et succès | Chromium, 1280 et 390 px, pointeur | Choisir A, modifier, annuler, enregistrer par double clic, passer à B puis A, actualiser. Aucun doublon, contexte et persistance corrects. | Bloqué, preuve essentielle absente |
| Liens, conflits, indisponibilité, reprise | Chromium, clavier depuis le chargement, Tab, Maj+Tab, Entrée, Échap | Vérifier ordre et retour du focus, annonces, conservation du brouillon, nouvelle tentative, axe et résultats incomplets. Contrôler contraste, zoom 200 % et redistribution à 320 px. | Bloqué, preuve essentielle absente, lecteur d’écran à vérifier |

Distinguer les états vides simulés des parcours sur stockage réel. Archiver les rapports expurgés du même build avec SHA, digest et comparaison à la référence.


## Diagnostics et qualité statique

Politique `regressions-v1` du cycle 001. Depuis la racine à 22 h 23, `python -B tools/diagnostics.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --snapshot`, code 0. Référence 97325e7, SHA-256 `07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347`. Même HEAD + travail local, SHA-256 `af2851e60f91b5e5a1c20bdcf92d465dd231ded3ae3cdfc256f726f618e5869d` avant édition du dossier. Les documents non suivis comptent pour le snapshot. Relever à nouveau les deux empreintes après stabilisation avant toute comparaison.

Dans chaque ligne ci-dessous, les trois compteurs sont erreurs / avertissements / faibles. Les cinq classes sont new / worsened / unchanged / improved / resolved. Chaque « ? » signifie inconnu. Les versions du runner sont des valeurs prévues, sans attestation de comparabilité. Les étapes décrites dans ci/runner/step.sh:33–35 portent sur les projets synthétiques. Aucune modification directe Java ou web. Aucune paire exhaustive disponible pour le candidat local.

| Outil ou profil | Méthode et périmètre, révision locale ci-dessus | Code | Compteurs | Classes | État |
|---|---|---|---|---|---|
| JDK 25, Gradle 9.9.4 | compileJava et compileTestJava | ? | ?/?/? | ?/?/?/?/? | Pas de comparaison |
| Checkstyle 10.26.1 | checkstyleMain et checkstyleTest, XML | ? | ?/?/? | ?/?/?/?/? | Pas de comparaison |
| TypeScript, version non attestée | npm run check, web | ? | ?/?/? | ?/?/?/?/? | Pas de comparaison |
| ESLint, version non attestée | npm run lint, web, seuil zéro | ? | ?/?/? | ?/?/?/?/? | Pas de comparaison |
| JetBrains Project Default, version non attestée | Inspect Code, scripts, sources et tests CI | ? | ?/?/? | ?/?/?/?/? | Export et couverture manquants |

Revue qa_statique. Python 3.13.7 `-B -Walways` et compile() en mémoire sur les 11 Python modifiés, code 0, zéro erreur ou alerte observée sur cette vérification syntaxique. Classement comparatif inconnu. Code, commentaires et tests ajoutés en anglais, aucun message de commit. `git diff --check 97325e7 -- ci` code 0, quatre notifications Git sur les fins de ligne LF/CRLF, extérieures aux diagnostics applicatifs.

Le connecteur JetBrains get_file_problems avec avertissements renvoie la racine principale malgré le chemin projet indiqué. Avec le chemin explicite du worktree, la sonde ci/broker.py:53 signale la table SQL attempts non résolue et une alerte faible sur id. Ni ancienneté, ni causalité, ni exhaustivité établies. SDK déclaré temurin-25, empreinte du profil Project Default `592FA944950D89BF356CE9DF767FF8F9904F1E8289EF9FC641016CCFB9EFC931`. IDE ouvert, plugins, indexation et profil actif non confirmés. Comparaison en attente après revue ciblée, aucun classement imputé. Pas de synthèse comparée exécutable sans paires réelles. D01 limite la reprise à la collecte ou à la revue. Aucun diagnostic non classé transformé en correction.


## Traçabilité des missions

Reçu v1, 24 décembre, heure locale, début 22 h 18. Même révision et critères C1–C7, N1–N4. Modèles et coût non exposés. Identifiants dans le [registre](../../cycles/001/missions.json), v1 suivi du rôle sans qa_, v1b pour les reprises UI. Contextes neufs, sauf reprises des deux mêmes spécialistes sur leurs parcours. Deux relecteurs simultanés au plus auprès de v1. Plages arrondies englobant les lots et non durées facturées. Aucun relecteur n’a modifié le produit.

| Période | Rôles qa_ | Mandat, outils et résultat |
|---|---|---|
| 22 h 18–22 h 20 | perimetre, metier | Git et lecture, carte et critères ci-dessus |
| 22 h 19–22 h 22 | regression, architecture, robustesse, securite, performance, accessibilite, navigation | Lecture du diff, des tests et des mesures. N1, divergences de contrats, scénarios N3 et échantillon N4 |
| 22 h 22–22 h 24 | couverture | Assertions, cas négatifs et limites des doubles de tests |
| 22 h 23–22 h 27 | statique, execution, nonfunctional, navigation et accessibilite en reprise | Git, Python, IDE et reçus. N2 et N3 bloqués. Aucune campagne relancée |
| 22 h 26–22 h 29 | trace, governance, synthese | Lecture croisée, Python et Git, avis ci-dessous |

Aucune vague de correction. Seul le coordinateur écrit registre et dossier. La conversion après verdict est limitée aux prompts ouverts. `python -B tools/workflow.py --missions docs/stories/027/cycles/001/missions.json` valide les déclarations, sans garantir l’isolation effective.

Les dates des 14 fichiers CI, au plus tard 21 h 36, sont cohérentes avec le reçu 002. Cache et nombre d’ignorés inconnus. Les deux tests ci/test_cluster.py:176,230 sont hors commande. Les soumissions simulées (ci/test_ci.py:241–286) et paquets identiques simulés (ci/test_broker.py:439) appellent des essais distincts de références invalides et de résolution du bon paquet.

- qa_trace recommande NO GO. Premier cycle, aucun antécédent comparable. La sonde de motif est reproduite en R01. Aucune dérive applicative observée.
- qa_governance recommande NO GO, sans dépassement de mandat établi. Les reçus [001](../../cycles/001/task-001.md) et [002](../../cycles/001/task-002.md) attribuent les suites de plus de 37 minutes au coordinateur du cycle. Ces durées concernent le service Jenkins et les commandes de test, hors des missions déléguées limitées à 15 minutes. Concurrence et droits effectifs passés non vérifiables à partir des seules déclarations.
- qa_synthese confirme NO GO et le blocage externe, en accord avec la matrice. Revue humaine attendue des références admises, des règles de promotion et de la comparabilité des preuves.

## Fiches ouvertes

- Blocage externe : oui
- Cause stable : ci.archive.pending-residue
- Cause stable : ci.admission.target-ref
- Cause stable : ci.package.acceptance-missing
- Cause stable : ci.policy.combined-missing
- Cause stable : ci.promotion.decision-missing
- Cause stable : ci.inspection.reports-unavailable

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P0 | à corriger | story_realisation | Aucun | Éliminer les résidus après interruption |
| [B02](B02.md) | P1 | à corriger | story_realisation | Aucun | Aligner la validation de la cible Jenkins |
| [B03](B03.md) | P0 | à corriger | story_realisation | [B01](B01.md), [B02](B02.md) | Contrôler le paquet isolé et ses budgets |
| [B04](B04.md) | P0 | à corriger | story_realisation | [B01](B01.md), [B02](B02.md) | Contrôler les frontières et la politique active |
| [B05](B05.md) | P0 | à corriger | story_realisation | [B03](B03.md), [B04](B04.md) | Décider sur les preuves du même build |
| [R01](R01.md) | P2 | à confirmer | story_realisation | [B01](B01.md), [B02](B02.md) | Vérifier la restitution des motifs bloqués |
| [D01](D01.md) | P0 | contrôle bloqué | fix_outillage | [B05](B05.md) | Collecter les comparaisons complètes de la révision |

Les responsabilités CI conservent le profil de réalisation des tâches 002 et 003, autorisé par le planificateur du dépôt pour cette spécialité. La collecte D01 relève de fix_outillage. R01 demande une confirmation du périmètre de confiance, sans conclure à une régression après clôture de 001. Chaque correction éventuelle reste soumise à un nouveau mandat et à une relecture indépendante. La reprise de 002 a déjà été consommée. Aucune nouvelle exécution automatique.

## Conversion des fiches

- 002 réemployée pour B01 et B02, après 001 terminée. Responsable story_realisation, relecture qa_robustesse.
- 003 réemployée pour B03, B04, B05 et R01, après 002. Responsable story_realisation, relecture qa_nonfunctional. Vérifier B03 et B04 avant B05.
- 004 créée pour D01, après 003, collecte des preuves de l’état final uniquement. Responsable fix_outillage, relecture qa_statique.

Le premier numéro disponible dans l’ordre des dépendances est 002. Le blocage externe reste actif. Aucun constat résolu et aucune tâche exécutée. Le contrôle initial de validation-tasks-fr proposait 004, code 0. Le contrôle strict et la commande `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 027` confirment les affectations et l’ordre 002, 003, 004, code 0. Aucune API ajoutée, aucun exemple HTTP requis.

De 22 h 28 à 22 h 30, v1planification a uniquement modifié les prompts 002, 003 et créé 004. Contrôle du diff final identique au relevé initial pour les 14 fichiers CI, index Git vide et tâche 001 terminée inchangée. Mission v1 de 22 h 18 à 22 h 31. Aucun commit ni publication.
