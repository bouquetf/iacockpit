# Story 066 — NO GO

Le retour à un candidat remplacé est désormais protégé. La comparaison JetBrains reste indispensable et indisponible. Aucune régression IDE déduite. Attendre une paire vérifiable sans relancer les mêmes contrôles.

- Cause stable : validation.inspection.missing-comparison
- Blocage externe : oui

Audit indépendant du [cycle 002](../../cycles/002/plan.json) commencé le 25 décembre 2026 à 23 h 57, heure de Paris. [Story](../../story.md), [conception](../../conception.md), [cadrage](../../qualite.md), [suivi](../../cycles/002/suivi.md), [audit initial](../2026-12-25-2321-edca17d/index.md). Racine ., branche story/066-validation, base, ancêtre commun et HEAD edca17d8fe9391722547fd3491e795f0182eb00e.

## Périmètre et critères

`git merge-base edca17d HEAD`, `git diff --cached`, `git diff`, `git diff edca17d` et `git status --short --untracked-files=all` confirment un index Git vide, trois consignes modifiées et 32 fichiers non suivis avant audit. Parmi eux, 28 pièces de story, le [guide](../../../../guides/validation-locale.md) et les trois scripts tools/validation_plan.py (P), tools/validation_reservations.py (R) et tools/test_validation_plan.py (T). Aucune suppression, aucun renommage, aucun changement étranger détecté. Les empreintes SHA-256 des trois scripts concordent avec le [reçu de contrôle](../../cycles/002/task-002.md).

| Critère | Résultat sur les scénarios vérifiés | Preuves |
|---|---|---|
| C1 | Risque vide ou inconnu, neuf contrôles. Prérequis manquant signalé et travail indépendant visible. | P180–207, T47–76 |
| C2 | Suivi seul, réemploi applicatif. Changement mixte ou incertitude, invalidation des preuves concernées. | P52–86 et 186–205, T77–101 |
| C3 | Relecture et contrôles rapides avant intégration, gel avant finale. Refus des rapports partiels et des révisions périmées, partage et reprise confirmée. | P209–223, R65–97, T102–130 et 218–342 |
| C4 | Récurrence interséries suspendue, nouveaux faits soumis au budget et aux accords. | P89–107 et 209–214, T131–148 |
| C5 | Union des intervalles, attente incluse, inconnues conservées et sources séparées. | P110–165, T149–170 et 195–207 |
| C6 | Un auteur par espace prescrit, plan invoqué en préparation, après correction et à la reprise. Aucune exécution de contrôle ni décision de promotion par la CLI. | .agents/skills/story-quality-fr/SKILL.md L12 et 21, story-task-fr/SKILL.md L15, story-loop-fr/references/reprise.md L3, P238–261, T171–194 et 343–354 |

[B01](../2026-12-25-2321-edca17d/B01.md), cause validation.reservation.lost-stop, résolu selon les preuves du [reçu 001](../../cycles/002/task-001.md). Quatre échecs avant correction sur vingt tests. Désormais, R conserve chaque arrêt en attente lors des changements de budget, de commande et des remplacements successifs. Le retour à A impose une confirmation. Une révision obsolète laisse les octets intacts.

## Exécution et limites

Réemploi du reçu 001 sur le candidat figé sous Windows, Python 3.13.7 à la racine. Droits élevés lors des tests antérieurs sur répertoires temporaires après refus Windows. Aucune nouvelle suite, élévation ou inspection dans cet audit.

| Commande | Code | Résultat |
|---|---|---|
| `python -B -m unittest discover -s tools -p test_validation_plan.py` | 0 | 22 en 6,449 s puis 7,421 s, inclus dans tools |
| `python -B -m unittest discover -s tools` | 0 | 72 en 108,784 s |
| `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` | 0 | 16 en 1,013 s |
| `python -B -m unittest discover -s .agents/skills/story-docs/scripts` | 0 | 4 en 1,303 s |
| `python -B tools/workflow.py --story 066` | 0 | Structure validée |
| `git diff --check` | 0 | Avis LF/CRLF sur les trois consignes, hors non suivis |

92 tests déclarés dans les suites générales. UI non applicable. Aucun parcours, écran, API, droit, contrat web, stockage applicatif ou module Java touché. Aucun packaging applicatif, Gradle, Checkstyle, npm, navigateur ou service partagé requis par le cadrage.

[Protocole non fonctionnel](../../non-fonctionnel.md)

| Seuil | Observation | Décision |
|---|---|---|
| N1, réservation unique, aucun réemploi indu ni promotion | Trois séries sur données fictives, neuf retours refusés sans mutation. Neuf paires concurrentes de processus après arrêt simulé donnent un start et un refus, puis join à la nouvelle révision. | Conforme sur Windows, aucun test POSIX ni arrêt réel de finale |
| N2, aucune relance sans progrès | Récurrence en pause, risque inconnu couvert intégralement, refus des entrées incertaines ou réemploi bloqué. | Conforme sur les cas testés |
| N3, zéro écart sur horloge simulée | Union 12 ms dont attente 4 ms. Trois paires sans préchauffage, appels simulés 6 → 3. Calcul observé en ms 0,3157 → 0,5987 / 0,2791 → 0,4690 / 0,2764 → 0,4478. | Conforme, dispersion exploratoire sans seuil de latence ni extrapolation Jenkins |

## Conception, robustesse et sécurité

Le calcul P168–223, la CLI P238–261 et la persistance R35–97 ont des responsabilités distinctes (SRP). RISKS et SCOPES permettent d’étendre les familles (OCP). Les verrous Windows et POSIX partagent un contrat de contexte (LSP). R lit seulement candidate et final_ready (ISP). Le calcul dépend du contrat de preuve #057 et ignore les fichiers d’état (DIP). Les tests utilisent les mêmes tables et snapshot, les trois consignes invoquent la même CLI (DRY). L’état atomique local représente les arrêts sans service supplémentaire (KISS et YAGNI).

La demande reste en JSON v1. L’état interne v1 en révision 1 est repris puis migré à la prochaine écriture. Un historique v1 ultérieur est refusé sans mutation, code 2, car un arrêt peut avoir été perdu. Rapprocher les rapports avant reprise dans un espace isolé (guide L97, T317–342). Le schéma strict et les sorties filtrées ne remplacent ni un worktree privé ni un producteur de confiance. Le coordinateur doit confirmer l’arrêt réel et synchroniser chaque transition. Aucun changement de droit, dépendance ou réseau.

Compléments facultatifs proposés par les relecteurs, simuler un échec du remplacement atomique et une réponse perdue après écriture, puis vérifier respectivement la conservation de l’état précédent et join au rejeu. Vérifier la confidentialité des erreurs d’arguments traitées par argparse avant le bloc d’erreur générique.

## Diagnostics obligatoires

Politique `regressions-v1`. Revue ciblée du [reçu 002](../../cycles/002/task-002.md) et des avis i2 et r2. Référence edca17d, empreinte 267bf594345a045e92248f126b1f853485d4cf34e33591c655cc65a8fdd24795. Candidat edca17d et changements locaux, empreinte 94bded657d52482a0883b683f3bf5b6e953f9cb8fcc98ddce36a19431c7817e0. Empreintes stables avant et après le prévol, antérieures au reçu et au présent dossier. Les renouveler sur les états exacts à inspecter.

| Outil et profil | Méthode et périmètre | Code | Erreurs / avertissements / faibles | new / worsened / unchanged / improved / resolved | Statut |
|---|---|---|---|---|---|
| JetBrains IU-263.9005.84 installé, JBR 25.0.5.1, Project_Default.xml versionné mais activation inconnue | list_directory_tree sur tools sous deux syntaxes, 17 fichiers du dépôt principal. P, R et T absents, consommateurs non couverts. | API sans code CLI, comparaison 2 | inconnus / inconnus / inconnus | inconnus / inconnus / inconnus / inconnus / inconnus | pending, I01 |

Profil SHA-256 592FA944950D89BF356CE9DF767FF8F9904F1E8289EF9FC641016CCFB9EFC931. Plugins sur disque et JDK 25 déclaré. Racine active incorrecte, indexation, SDK et JVM Gradle non attestés. Instance utilisateur ouverte et aucun export isolé. Commandes antérieures depuis la racine, sans nouvelle tentative.

- `python -B tools/diagnostics.py --target edca17d --snapshot` avant et après, code 0.
- `python -B tools/diagnostics.py --target edca17d ../reference.json ../candidate.json` code 2, pending.
- `python -B tools/validation_summary.py --target edca17d --reports ../reference.json ../candidate.json` code 2, wait. Une paire manquante. Jeton du reçu 63d739f62148796391ad697f6a451c56dd445f2215877b060e63b8650ff1d419 lié à cette tentative. Revoir la fraîcheur avant toute reprise.

Contrôle complémentaire de qa_statique, CPython 3.13.7 et compilation en mémoire sur P, R et T, succès sans diagnostic émis. Aucune classification comparative pour cette compilation. Relecture conforme à la consigne d’anglais dans le code, les tests et les commentaires. Les suites ne dénombrent pas séparément cache et tests ignorés dans le reçu. La CLI s’exécute depuis le dépôt sans paquet autonome vérifié.

## Supervision et limites complémentaires

La revue performance estime jusqu’à neuf calculs de manifeste. Le coût mémoire suit la demande et les arrêts non expirés. Les tris des intervalles et des arrêts sont en O(n log n). Le temps local augmente avec le réemploi dans les trois paires mesurées. Suivre la taille de l’état, le p95 d’attente du verrou et les refus sans journaliser les contenus. Le code 2 regroupe plusieurs causes, le verrou POSIX peut attendre indéfiniment et un arrêt brutal laisser un temporaire. Ces observations restent exploratoires.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [I01](I01.md) | P0 | contrôle bloqué | fix_outillage | Aucune | Attester la couverture JetBrains sur le candidat stabilisé |

La dépendance historique B01 est satisfaite. Une personne habilitée doit fournir un environnement isolé et attester les deux copies. Reprise avec le jeton si applicable, revue indépendante puis accord explicite avant tout nouveau cycle. Aucune promotion.

## Déroulement des revues

[Registre](../../cycles/002/missions.json) du cycle 002. Coordinateur v2, missions v2- suivies du nom du rôle sans qa_. Contextes neufs sans historique, deux places, cinq minutes maximum par lecteur. Heures locales approximatives à cheval sur les 25 et 26 décembre. Modèles et coûts non relevés. Outils de lecture Git et PowerShell sur les pièces locales. Aucun spécialiste ne modifie de fichier. L’écriture du coordinateur est limitée au registre et à ce dossier. Première déclaration rejetée pour un tableau imbriqué, structure rétablie et contrôlée avant tout lancement.

| Vague | Profils | Avis |
|---|---|---|
| 1, 23 h 57–58 | qa_perimetre et qa_metier | Sept fichiers produit et critères C1 à C6 confirmés |
| 2, 23 h 58–00 h 01 | qa_architecture, qa_regression, qa_robustesse, qa_securite, qa_performance | B01 vérifié, aucun nouveau blocage identifié sur les pièces examinées |
| 3, 00 h 01 | qa_couverture | Oracles T47–359, aucune méthode ignorée ou dépendance d’ordre repérée. Threads en suite, processus hors suite. Consignes contrôlées textuellement. |
| 4, 00 h 01–03 | qa_statique, qa_execution et qa_nonfunctional | Compilation en mémoire, revue des reçus et des seuils. N1–N3 conformes sur les scénarios définis, I01 toujours bloqué |
| 5 | Sans objet | Audit sans correction |
| 6, 00 h 03–05 | qa_trace, qa_governance, qa_synthese | Fraîcheur des preuves, mandats et arbitrage indépendant |

qa_trace confirme la concordance des scripts et du profil, le progrès sur B01 et la persistance de la cause I01 depuis 001. La collecte à venir exigera de nouvelles empreintes globales. qa_governance relève l’accord dans [la transmission](../../cycles/001/transmis.md) et la séparation des auteurs et relecteurs. Aucun dépassement de mandat établi sur pièces. Isolation effective et chronologie des contrôles du registre déclaratives. Le coordinateur a vérifié la stabilité des sept fichiers produit et des deux prompts par SHA-256, ainsi que le registre par `python -B tools/workflow.py --missions docs/stories/066/cycles/002/missions.json`, code 0 avant verdict.

qa_synthese recommande NO GO pour I01 seul. Verdict confirmé par v2. Les preuves Windows de B01 ne couvrent pas les diagnostics JetBrains.

## Conversion et contrôle strict

Le 26 décembre à 00 h 05, qa_planification confirme le réemploi sans modification. B01 → 001 terminée avant audit. I01 → 002, P0, après 001, fix_outillage puis qa_statique. Le prompt conserve ses liens historiques. Suivre la [fiche actualisée](I01.md) pour la fraîcheur et le jeton. Seule 002 est disponible dans le graphe. Elle reste suspendue à la collecte externe. Aucune création, aucun renommage, aucun exemple HTTP applicable à la CLI.

- `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/066/validation/2026-12-26-0005-edca17d/index.md` puis même commande avec `--strict`, codes 0. I01 affecté à 002, prochain numéro libre 003.
- `python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 066`, code 0. Ordre 002, profils et empreinte inchangés.
- `python -B tools/workflow.py --missions docs/stories/066/cycles/002/missions.json --story 066`, code 0. Liens locaux vérifiés. Aucune nouvelle boucle ni correction.