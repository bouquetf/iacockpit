# Validation indépendante de la story 073 — GO avec réserves

**Les quatre critères sont satisfaits pour le rejeu hors ligne.** Les deux défauts relevés avant la reprise sont corrigés et revérifiés. La réserve est facultative (P3). Le test qui atteint trois exécutions simultanées dépasse aussi la limite par branche. Un scénario isolant le pic global renforcerait la détection d’une régression. Ce verdict ne qualifie aucun build ni paquet réel.

30 décembre 2026, audit indépendant v1 de [#073](../../story.md) sur `story/073`. Base, HEAD et ancêtre commun `89fad759fe369b34ad3121edf3e6ff9b9779124c`. Révision locale 5, empreinte qualité `079d6b4478758537a277c89776b4e63ae9c25f48012db567d1842358e21e399b`, politique `errors-v1` du [plan](../../cycles/001/plan.json). Premier index de cette story.

## Périmètre et méthode

[La tâche 001](../../story/task-001-done.md) couvre le rejeu hors ligne, la décision de promotion et la lecture des observations exportées. Le registre de test, les fichiers de preuve et les réponses Jenkins sont simulés. Aucune qualification réelle, approbation, installation, publication ou modification produit pendant l’audit.

Index Git vide. Douze fichiers suivis modifiés, deux nouveaux modules Python non suivis (`ci/observations.py`, `ci/test_observations.py`) et quinze documents de story avant audit. Aucun fichier généré, renommage ou suppression dans le diff. Inclure les deux modules ensemble lors d’une livraison. Les consommateurs indirects sont le gabarit et la décision (`ci/evidence.py:747–749`), la revalidation TEST (`ci/deployment.py:141,158`), la sonde, les fixtures et le lecteur local. Les suites par défaut de `ci/python_checks.py:8` n’incluent pas les tests du contrat CI. Maintenir leur exécution explicite.

## Critères et exigences

Sources [CI locale](../../../../specification/ci-cd-locale.md), [obligations](../../../../specification/exigences-non-fonctionnelles.md), [protocole](../../non-fonctionnel.md), [reçu](../../cycles/001/task-001.md). Toutes les lignes concernent la tâche 001.

| Critère et exigences | Attendu et risque | Observation et preuve du candidat |
| --- | --- | --- |
| CA1 · NFR-C-007 | Distinguer les compteurs sans preuve des mesures partielles ou complètes | Les deux [simulations antérieures](../../cycles/001/avant.md) donnaient PASS. `ci/test_observations.py:82–98` établit le blocage des zéros déclarés pour master 11 et PR 78 build 7, du champ manquant et de l’isolement incomplet. Une collecte complète passe. |
| CA2 · NFR-C-002, NFR-C-003 | Plafonds 1 et 2, libération avant admission au même instant | `ci/observations.py:54–72` trie les événements. Le test des intervalles contigus accepte la jonction et refuse le pic 3. La [sonde complémentaire](../../cycles/001/plafond.md) isole 2/2 refusé contre 1/2 admis. |
| CA2 · NFR-C-010 | Une paire simultanée sur trois rôles, zéro accès croisé ou saturation | `ci/test_observations.py:139–160,198–218` refuse les témoins fragmentés et les lectures croisées. Sur chaque tentative et chaque rôle, seuil moins une unité accepté, seuil atteint refusé. Mémoire en octets et /tmp en Kio, limites en Gio 8/10 runner, 5/8 app, 3/2 browser. Hôte et moteur suivis sur tout le lot. |
| CA3 · NFR-C-006, NFR-S-004 | Relier la décision à la tentative, au build, au paquet et à l’installation | `ci/promotion.py:109–116,151–161,188–211` lie le contexte et relit le registre et l’installation. Tests substitutions, host_binding, terminal_window et shifted_collection. `tools/deploy_local.py:61–80` recoupe rapport, manifeste, revue et pièce hôte. Refus du SHA demandé discordant après recalcul des empreintes. |
| CA3–4 · NFR-S-002, NFR-C-008, NFR-R-004 | Diagnostics consultables sans donnée sensible et reprise sans réécriture | `ci/test_observations.py:82–112` vérifie la discrétion du succès et l’absence du marqueur privé en refus. `ci/README.md:313–371` précise collecte, recalcul, conservation, nouvel accord et nouvelle tentative même en clôture documentaire. Les archives antérieures restent lisibles, sans nouvelle promotion incomplète. |
| CA3–4 · NFR-C-011, NFR-S-006 | Isolement et absence de résidus | Doubles uniquement. Le [reçu](../../cycles/001/task-001.md) trace le nettoyage des dossiers synthétiques après les essais Windows. `ci/observations.py:176–178` conserve le refus des résidus et fuites. Pas de preuve d’inventaire réel attendue de cette revue hors ligne. |
| CA1–4 · NFR-Q-001, NFR-Q-006, NFR-Q-009 | Aucune nouvelle erreur, revue de conception et non-régression | Voir diagnostics et conception. Les reproductions r1 et corrections a2 de la paire et du SHA ont chacune une assertion négative et un cas valide. |
| CA1–4 · NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004 | Périmètre motivé, traçabilité, aucune obligation ajoutée | [Cadrage](../../qualite.md), matrice ci-dessus. IDE recommandé, pas de nouveau seuil de durée. |
| CA1–4 · NFR-W-005, NFR-W-007, NFR-W-008 | Contrôles ciblés et suites applicables sans répétition inutile | Réemploi des preuves sur contenu inchangé, limites et commandes ci-dessous. |
| CA1–4 · NFR-W-009 | Tracer les défauts antérieurs hors périmètre | Voir le point de backlog sur le lecteur personnel. |

## Revue de conception et diagnostics

- **SOLID.** Le contrat et le rejeu sont séparés des accès au stockage et de la décision. Le contexte explicite et la version bornent les extensions. Le retour historique de `terminal` est conservé par défaut. Les doubles et le lecteur utilisent les mêmes interfaces de calcul. Aucune nouvelle dépendance du calcul à un service.
- **DRY.** Le lecteur et la décision appellent `observations.passed`. Les plafonds mémoire et /tmp sont partagés avec la sonde. Le plafond de deux tentatives figure dans le classement et la décision (`ci/observations.py:71,176`). Une constante faciliterait une évolution future, sans écart observé aujourd’hui.
- **KISS et YAGNI.** Un tri suivi de compteurs locaux suffit pour les intervalles. Aucun stockage supplémentaire de l’état du calcul, aucune automatisation du collecteur ni nouvelle abstraction de service.
- **Confidentialité.** L’assertion sur le marqueur couvre l’identité et le refus. L’étendre aux deux refus du contexte et de la pièce hôte renforcerait les tests sans anomalie de divulgation observée.

### Contrôles sur Windows, à la racine

Sauf mention, exécution locale sans cache de résultats, Python 3.13.7. Le détail des commandes et des essais initiaux est dans le [reçu](../../cycles/001/task-001.md). Les tests sont repris selon W8. La dernière version touchée est a2 pour le contrat et l’export, a1 pour la sonde inchangée. Le renommage de la tâche n’affecte pas les suites.

| Outil et profil | Périmètre et méthode | Code | Erreurs / avertissements | Preuve et statut |
| --- | --- | --- | --- | --- |
| Python, errors-v1 | `python -B -`, compile en mémoire et collecte de tous les avertissements | 0 | 0 / 0 dans les deux états | v1f0, 8 fichiers en base, 10 sur le candidat, aucune erreur nouvelle |
| unittest | `python -B -m unittest ci.test_observations` | 0 | 0 / inconnus | 9 réussis, a2 |
| unittest | `python -B -m unittest ci.test_build.QualificationStartTests ci.test_build.QualificationSamplingTests` | 0 | 0 / inconnus | 5 réussis, i1 |
| unittest | `python -B -m unittest ci.test_broker.QualificationTests.test_concurrency_sampling_stops_on_resource_saturation` | 0 | 0 / inconnus | 1 réussi, a1 |
| unittest | `python -I -B -`, découverte de `tools/test_deploy_local.py`, répertoire temporaire sous build/073 | 0 | 0 / inconnus | 13 réussis, a2 après résolution du problème de permissions Windows |
| Git 2.45.1.windows.1 | `git diff --check` et version indexée, HEAD et base identiques | 0 | 0 / 0 | v1, aucun écart d’espacement suivi |
| Workflow | `python -B tools/workflow.py --story 073` et `--missions docs/stories/073/cycles/001/missions.json` | 0 | 0 / 0 | 22 obligations rattachées, mandats valides |
| JetBrains Project Default | Inspection recommandée, non retenue | sans objet | inconnus, faibles inclus | aucune preuve IDE revendiquée |

Revue du diff et des ajouts, code, tests et commentaires en anglais. La comparaison directe par compilation couvre la pile modifiée. Aucune paire de rapports Java ou web à classer sous `errors-v1`. JDK 25 disponible selon le reçu.

Pour A tentatives et N éléments observés, coût estimé du rejeu O(A log A + N), sans requête réseau ajoutée. Limite de 4 Mio pour chaque pièce lue en CI. Aucune mesure de charge. La [sonde](../../cycles/001/plafond.md) et les tests utilisent des jeux synthétiques déterministes, une passe par cas sans préchauffage. Les 60 secondes de détection et 30 minutes cumulées restent indicatives.

## Hors périmètre et backlog W9

1. **Déploiement personnel de master.** Le lecteur impose une cible égale au parent et `targetRef=refs/heads/master` depuis `89fad75:tools/deploy_local.py:68–78` (actuellement lignes 101–111). Une tentative propre à master a une cible vide (`ci/source.py:71–73`, [workflow](../../../../guides/workflow.md#validation-jenkins-avant-fusion)). Le cas positif de `tools/test_deploy_local.py:19–37` porte sur une branche. L’export du build master reste donc inutilisable pour ce lecteur. Traiter séparément la règle de cible Git et vérifier le refus de tout transfert de verdict de branche. Cette limite du déploiement personnel ne change pas la décision locale de promotion.
2. **Lecture du brouillon exporté.** Comme en base, `tools/deploy_local.py:92` lit le fichier entier. Le nouveau contrôle rejette les brouillons au-delà de 4 Mio après lecture. Pour limiter aussi la mémoire à l’entrée, prévoir une lecture bornée et un test sur double surdimensionné. Le lecteur de promotion en amont limite déjà cette lecture.

## UI et limites

Aucun changement d’écran, API applicative, droit, donnée utilisateur, parcours clavier ou pointeur. Navigation, accessibilité, navigateurs, dimensions et captures sans objet. Pas de modification Java, web, migration ou packaging. Gradle, Checkstyle, npm, Playwright et axe hors périmètre. Autres familles écartées selon la [matrice](../../non-fonctionnel.md). Les tests sur dépôts temporaires, services et qualification active ont été lus sans exécution. Le relevé physique des pics entre échantillons, la provenance des pièces, l’identité réelle des témoins, l’exhaustivité du lot et la surveillance continue restent à vérifier à la collecte et lors de la revue indépendante sur l’installation autorisée. Un dossier incomplet exige une nouvelle tentative approuvée. Aucune preuve existante ne doit être complétée rétroactivement.

## Avis indépendants et suites

Les [missions](../../cycles/001/missions.json) et le [suivi](../../cycles/001/suivi.md) conservent les horaires et les résultats des vagues. Chaque profil TOML a été contrôlé avant délégation à un contexte vierge. Aucune correction en vague 5.

- **qa_trace** confirme les 22 exigences et les quatre critères. Utiliser la [matrice originale](../../non-fonctionnel.md). Sa copie figée sous cycles/001, de même SHA-256 `a1d2943ecb8d0c513f7a37dea9cdc8b16bf07c75a144cad154bb14a7457d9524`, conserve trois liens relatifs calculés depuis le dossier de story. Le présent index donne les liens utilisables.
- **qa_governance** confirme le périmètre des treize chemins des auteurs, la séparation des relecteurs et l’unique reprise. Le registre ne mesure ni les coûts ni l’isolation effective. Les écritures de v1 se limitent au présent dossier, au suivi et au registre. L’empreinte des treize chemins avant et après synthèse est `55760d474f1385e51d77d26040b3d64a97a447965217aa42930b99972aa8b4e6` (SHA-256 des lignes UTF-8 chemin, espace, SHA-256 majuscule, triées par chemin et jointes par LF).
- **qa_couverture et qa_nonfunctional** proposent de pérenniser la sonde 2/2 et de distinguer 1/3 dans un test, de simuler le changement d’installation à la dernière relecture et de vérifier le refus d’un incident déclaré dans un export cohérent. Ces pistes renforcent la couverture. Les seuils et les refus sont déjà vérifiables dans les preuves du périmètre. Pour W8, le reçu signale les six tests réutilisés sur fonctions inchangées sans empreinte individuelle par fonction.
- **qa_synthese** recommande un GO avec réserves facultatives. La validation indépendante confirme ce verdict pour le périmètre de la story. Avant une promotion, vérifier les originaux et l’accord sur le dossier exact. La décision d’intégration reste humaine.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |

Aucune anomalie de la story, aucun contrôle obligatoire bloqué ni risque à confirmer. Les suggestions de tests sont facultatives et les deux antériorités relèvent du backlog. Aucune fiche ni tâche corrective créée ou réutilisée.
