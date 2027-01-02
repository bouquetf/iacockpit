# Story 082 — Git dans le runner Jenkins — GO avec réserves

Les quatre critères sont étayés pour l’image courante. Sur le profil historique, le refus tardif d’une étiquette déjà présente entraîne une construction évitable. La fiche M01 est facultative. La qualification de l’image reste distincte de celle d’une future révision de livraison.

02 janvier 2027, audit local unique de #082, branche `story/082-runner-git`. Base, HEAD et ancêtre commun `4406f0edffcdc851df7b02df3bf63981b093ad1e`. Index Git vide. Six fichiers suivis modifiés (+319/−24), dont les cinq fichiers CI et le plan des stories. Treize fichiers de story hors Git avant l’audit. Aucune édition précédente ni modification étrangère identifiée. [Conception](../../conception.md) et [politique errors-v1](../../cycles/001/plan.json).

Le candidat local des cinq fichiers CI a pour empreinte `916fb2783cb19a93e1f92c821ae9f4ca4496a3e4351a57f47a1c8c31862fb68a`. Les cinq empreintes brutes concordent avec V, ainsi que l’agrégat SHA-256 du dictionnaire files sérialisé par Python avec clés triées. La recette LF transmise par prepare correspond à `816808d40b946d80d7b72896c52dc996f2502d997fb0c3022d12b73e5255ad8b`. La construction avec cache précède l’ajustement de la garde de l’étiquette. Le script de préparation a évolué, la recette et l’image sont restées identiques.

Jenkins isolé a qualifié les sources master `4406f0e` sur l’image `sha256:96d838377c9924b69a5ef03da5707b823ae2bc1f78a95aebb14a5a8fef3004f9`. Job iacockpit-master n° 1, tentative `00a25cbe1a614b0f9a2a4460fce5c817`, parent `7eb046a2`, arbre `c2cd04be` vérifiés par git show. Manifeste `f84a215d…`, paquet `da7a3e0a…`, identités complètes dans V. Aucun commit #082 qualifié à distance, aucune activation partagée ni décision de promotion.

## Critères et couverture

Les quatre critères proviennent de la [story](../../story.md) et de la [tâche 001](../../story/task-001-done.md). Les lignes de V renvoient aux [mesures du cycle](../../cycles/001/verification.json). R désigne le [reçu](../../cycles/001/task-001.md).

| Critère | Action et risque à couvrir | Observation et preuve |
| --- | --- | --- |
| CA1 | Construire le profil courant à partir de la base approuvée. Refuser provenance non authentifiée, archive modifiée et dérive des contrôles avant usage. | Git Debian 1:2.39.5-0+deb12u3, 25 archives contrôlées, 26 couches conservées plus une. Index non signé refusé (100), archive synthétique refusée, dérive de web/package.json arrêtée avant Gradle (1). V 10–18, 54–74 et R 13–23. ci/runner/Dockerfile:46–67, prepare.py:52–71 et ci/test_runner.py:21–100. |
| CA2 | Créer un dépôt nu, écrire puis relire les mêmes octets. Refuser Git absent ou inexécutable avant la base et Gradle. | UID 1000, réseau none, aucun montage hôte. Sonde 0 sur l’image courante, 42 dans le conteneur témoin. Binaire inexécutable couvert localement. V 40–53, ci/runner/probe.py:32–56,74–83 et ci/test_runner.py:102–146. |
| CA3 | Vérifier les trois usages réels de Git sur le même SHA, sans omission ni masquage d’erreur. | JDK 25 et PostgreSQL 17 isolé. 28 suites Java, 244 tests, aucune erreur, aucun échec ou test omis. Les deux cas InstructionJourneyTest et celui de ProfileTest sont nommés dans V 75–93. R 42–48 relie cet essai distinct au SHA du build. Les verdicts individuels ne figurent pas dans l’extrait Jenkins. ci/runner/step.sh:38–42 et ci/test_broker.py:303,332,753–814. |
| CA4 | Comparer l’image à tools.image, vérifier manifeste et paquet et prévoir le retour sans toucher à l’existant. | L’image préparée concorde avec celle de la tentative, six rapports identifiés, relecture hors ligne aux largeurs 80 et 120. V 93–143, R 42–55, ci/evidence.py:280–297 et ci/README.md:242–258. Étiquettes distinctes et refus sur occupation. Préservation des preuves antérieures rapportée, aucune bascule effectuée. |

## Exigences non fonctionnelles

[Source](../../../../specification/exigences-non-fonctionnelles.md), [contraintes CI](../../../../specification/ci-cd-locale.md#contraintes-vérifiables) et [protocole](../../non-fonctionnel.md). Toutes les lignes concernent la tâche 001.

| Exigences | Critères et attendu | Observation et preuve |
| --- | --- | --- |
| NFR-S-002, NFR-S-004, NFR-S-006 | CA1–2, expurgation, corrélation des actions, données isolées | R 13–26 et V refusal, drift et probe. Six rapports sans marqueur selon R, tests de refus du courtier ci/test_broker.py:753–814. Le [complément en mémoire](suivi.md) vérifie que le marqueur d’une exception simulée reste absent des deux flux. |
| NFR-R-004, NFR-Q-009 | CA2–3, échec visible et test de régression | V probe et cli, R 24–36. Témoin sans Git refusé puis relecture sur image corrigée. Refus du témoin incompatible et de l’étiquette courante occupée. |
| NFR-Q-001, NFR-Q-006 | CA3, aucune nouvelle erreur et revue de conception | V notices et quick, R 28–36. Voir diagnostics et revue ci-dessous. |
| NFR-C-002, NFR-C-003 | CA3–4, pic de un par branche et deux par cluster | ci/test_broker.py:669–690 vérifie les conflits et le pic 1/2. Trois intervalles, deuxième main après libération et pic deux dans la [qualification de #070](../../../070-done/validation/2026-12-29-0221-9a7b13e/index.md), ligne 36. Mécanisme d’admission inchangé, une seule admission dans #082. |
| NFR-C-010, NFR-C-011 | CA3–4, cloisonnement et inventaire sans résidu | Même qualification ligne 39 pour les accès croisés et réseaux isolés inchangés. R 37–41 et V trial.cleanup pour l’essai #082 de 349 s, aucun conteneur, réseau ou volume restant. |
| NFR-C-006, NFR-C-007, NFR-C-008 | CA3–4, identité exacte, omission ou substitution refusée, diagnostic conservé | V jenkins et R 42–55. Refus des preuves manquantes et substituées dans ci/test_broker.py:940–979. Relecture après interruption aux lignes 1181–1186. Identités ci-dessus. |
| NFR-W-001, NFR-W-002, NFR-W-004 | CA1–4, périmètre et obligations issus des spécifications | Matrices du présent audit et [plan de vérification](../../qualite.md). Ni évolution d’API, de droits, de persistance, de frontière applicative ou de parcours UI, ni nouvelle exigence. |
| NFR-W-005, NFR-W-007, NFR-W-008 | CA1–4, contrôles ciblés puis suite complète sans doublon | [Missions du cycle](../../cycles/001/missions.json), R 49–55, V finalTests et comparaison locale des cinq empreintes. Séparation des contrôles de l’image, du code local et du paquet. |

## Exécutions et diagnostics

Commandes à la racine, sauf les scripts npm sous web. Codes inconnus quand seul le statut de l’étape est conservé. Les contrôles du cycle sont réutilisés, sans nouvelle exécution des services.

| Outil, version et cible | Méthode | Résultat et limites |
| --- | --- | --- |
| IAFlow 0.10.0, local | doctor, capabilities, plan test | Liaison validation-workflow-fr active. 21 extensions locales modifiées selon doctor, aucune manquante. Codes individuels non conservés. |
| Git, diff local | merge-base, status, diff avec et sans --cached, diff --check | Base confirmée, index vide, contrôle de whitespace 0 selon R. Avis LF/CRLF sur le plan. |
| Python 3.13.7 local | compile() en mémoire avant et après sur prepare, probe et test_runner | Code 0, aucune erreur ou alerte sur les deux versions. Code et tests en anglais. |
| Python local, candidat des cinq fichiers | python -B -m unittest ci.test_runner ci.test_broker | 111 tests en 82,049 s, code 0, aucune omission signalée. V finalTests. |
| Docker courant, Linux amd64 | python -B -m ci.runner.prepare --profile current puis python -B -m ci.runner.probe --profile current --git-only | 0 et 0 selon R, cache actif. Refus et témoins dans la matrice. Acquisition à froid non observée. |
| Java 25 et Checkstyle 10.26.1, TypeScript 5.9.3 et ESLint 10.17.0, sources master | quick via ci/runner/step.sh:30–36, compileJava, compileTestJava, checkstyleMain, checkstyleTest, verifyModules, npm run check et lint | PASS, aucune erreur bloquante, une alerte statique agrégée, compteurs individuels inconnus. Versions déclarées par ci/review.py. |
| Java, web, contrat, build et paquet, sources master | étapes ci/runner/step.sh et contrôles du courtier | PASS des six étapes en 139,751 s additionnées. 244 Java comptés une seule fois, 101 web, 16 et 268 Python. Une notification JVM et une du générateur de contrat, aucun avertissement React. V notices et durationMs. |
| JetBrains Project_Default | Facultatif sous errors-v1 | Non exécuté, erreurs et avertissements faibles inconnus. |

**Avis statique et arbitrage.** qa_statique signale le manque de rapports par outil sur l’application. La [revue ciblée](suivi.md) constate que tools.diagnostics.coverage ne trouve aucun fichier modifié relevant de javac, Checkstyle, TypeScript ou ESLint. Aucun paramètre de ces outils ne change. Les étapes applicatives qualifient l’image sur les sources identiques de master. Le reçu et le coordinateur du cycle indiquent des compteurs stables. Aucun classement détaillé ni synthèse automatisée par outil revendiqué. La politique errors-v1 traite les avertissements comme informatifs. La preuve Python couvre les scripts effectivement modifiés.

## Conception et risques

SRP et DIP, prepare contrôle le contexte, probe exécute la sonde, le courtier et evidence conservent leurs responsabilités dans l’infrastructure. OCP, LSP et ISP, deux cibles explicites, appels historiques par défaut, mêmes six commandes et refus du témoin incompatible avant Docker. Aucune hiérarchie substituable introduite. DRY, une seule sonde pour les deux modes. KISS et YAGNI, profils et gardes directs, aucune abstraction métier ajoutée. Voir ci/runner/prepare.py:29–71, ci/runner/probe.py:32–83 et ci/isolation.py:198–244.

La dernière ligne de préparation contient désormais le tag avant l’identifiant et la taille. Aucun parseur affecté identifié. La vérification avant attribution n’est pas atomique, maintenir un seul opérateur. Les recommandations de délai, de ressources, d’acquisition à froid et d’analyse de dépendances restent exploratoires. Surveiller la durée cumulée avec reprises, les refus 42 et les résidus. Aucun résidu observé sur l’essai normal. L’hypothèse d’une réponse Docker perdue reste à explorer, sans incident établi.

## Interface

Revues navigation et accessibilité non applicables, aucun changement d’écran, d’état, de données visibles, de contrat HTTP ou de droit. Qualification du paquet existante, 45 cas navigateur réussis sur 45 et 13 audits, zéro violation ou analyse incomplète selon V browser. Navigateur précis, dimensions et saisies inconnus dans cet extrait. Aucun essai manuel ni certification d’accessibilité.

## Synthèse et gouvernance

Une passe en audit. Les profils des vagues 1, 2, 3, 4 et 6 ont travaillé en contextes neufs sans historique. Voir le [registre](missions.json), les [avis et recoupements](suivi.md) et les [missions de réalisation](../../cycles/001/missions.json). Vague 5 exclue, aucune correction. Le registre a été vérifié avant les lancements. Les durées du registre couvrent l’attribution de la mission jusqu’à l’enregistrement du résultat.

- qa_trace confirme les quatre critères et les vingt NFR. Premier cycle, aucun audit antérieur à rapprocher. Les trois cas initialement en échec sur master passent avec l’image corrigée. La réserve de qa_execution sur leur identité est traitée par le [complément CA3](suivi.md) pour l’essai dfde73c5, distinct du build Jenkins. Empreintes des relevés inputs.json `bcc6f43a…` et java.json `e8d4b9c1…`. Les XML individuels ne sont plus disponibles pour une seconde lecture.
- qa_governance constate des auteurs et lecteurs distincts, un cycle, une reprise ciblée et aucun dépassement établi. Le plan de mise en œuvre, pièce de coordination distincte des cinq fichiers confiés à l’auteur, était présent avant cet audit. Les coûts et l’isolation effective des agents ne sont pas attestés. Après un refus de droits Windows lors du nettoyage de la simulation, le coordinateur du cycle a contrôlé le dossier temporaire vide hors dépôt. Test-Path confirme son absence. Aucun résidu.
- La revue humaine devra vérifier l’identité immuable de l’image, la disponibilité de sa base et les prérequis du guide avant toute utilisation. Le verdict local ne permet ni publication, ni bascule, ni déploiement.

qa_synthese recommande un GO avec réserves. Les limites de mesure sont conservées et seule la préparation historique justifie une fiche facultative.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [M01](M01.md) | P3 | À corriger, facultatif | fix_outillage | Aucune | Refuser l’étiquette historique occupée avant le téléchargement et la construction |

Reprise sur mandat explicite uniquement, `$validation-workflow-fr story 082 avec corrections fiche docs/stories/082/validation/2027-01-02-1258-4406f0e/M01.md`.

## Conversion en tâches

M01 → 002, créée par qa_planification, P3 facultative. Première et seule tâche disponible, sans dépendance ni blocage, responsable fix_outillage et relecture qa_statique. Aucun réemploi, aucune tâche lancée. La tâche 001 terminée est conservée.

Le contrôle initial de controle.py a proposé 002. Après création, controle.py --strict confirme M01 → 002, ordre 002 et prochain numéro 003, code 0. tools/workflow.py --story 082 avec le registre valide 27 skills, 42 profils et les 20 exigences, code 0. Liens locaux de l’audit et de la tâche ainsi que les cinq empreintes vérifiés. Les écritures de cette passe se limitent à ce dossier et au prompt 002.
