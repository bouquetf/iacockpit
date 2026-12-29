# Story 058 - NO GO

Le 29 décembre 2026 à partir de 18 h 19 (Paris), [cycle 006](../../cycles/006/plan.json), politique errors-v1. [Story](../../story.md) · [Contrôles](../../qualite.md) · [Protocole](../../non-fonctionnel.md) · [Spécification CI](../../../../specification/ci-cd-locale.md) · [NFR](../../../../specification/exigences-non-fonctionnelles.md).

- Cause stable : qodana.offline.qualification-missing
- Cause stable : precommit.index.control-missing
- Blocage externe : oui

Les [mesures](../../cycles/006/measurements.json) et le [reçu](../../cycles/006/task-002.md) montrent un progrès depuis les cycles [004](../2026-12-29-1726-0275a2f/index.md) et [005](../2026-12-29-1753-0275a2f/index.md). Après initialisation, les huit inspections Java démarrent au premier essai. Les effectifs de sept exports concordent. Un doublon suspend la qualification. La couverture complète par langage et la chaîne réelle de précommit restent à démontrer. L'autorisation porte sur les témoins synthétiques isolés, y compris les tentatives bloquées consignées. Elle ne couvre aucune activation sur le dépôt.

## Candidat

Worktree .worktrees/058, branche story/058, HEAD et base commune avec master 8da62e5c14d3d8f4fb594a3a889e08fc0ff38be4. Index vide. Cinq modifications suivies (préparation, guide, qualité, tâches 002 et 003) et 001 renommée sans changement de contenu (objet c8226323). Hors index, six scripts Python, qodana.yaml, tâches terminées 001, 004 et 005, dossiers de cycles et de validation. Aucun changement étranger repéré. Les deux fichiers Python de 002 présentent les empreintes SHA-256 abrégées e036d6aefb51 et 1e3bb2005c49 à la revue. Les reçus ne certifient pas ces octets indépendamment.

## Critères et tests

| Critère et tâches | Attendu et risque | Observation |
| --- | --- | --- |
| C1 · 001, 005 | Reprise après absence de SDK, conservation des fichiers | tools/test_workspace_check.py:171-255, deux espaces Git et sondes simulées. Tests rejoués dans la suite complète. [Poste Windows 005](../../cycles/005/task-002.md) non revérifié, JVM Gradle IDE implicite et cinq plugins sans attestation. |
| C2 · 002 | Comparaison par règle, langage et gravité, compléments, licence et coût | tools/qodana_report.py:136-174 et tools/test_qodana_report.py:47-90,142-235. Les erreurs connues avant Done. et les décomptes divergents sont rejetés. Couverture et comparaison incomplètes, B02. |
| C3 · 003 | Défaut indexé corrigé seulement sur disque, refus sur dérive de HEAD ou index | tools/test_inspect_index.py:165,222-294 et [prototype](../../cycles/004/task-003.md). Complément IDE simulé, aucun nouveau parcours intégré, B03. |
| C4 · 004, 003 | Réemploi exact, refus sur omission, CI indépendante | tools/test_inspect_index.py:179-221,263-294 et tools/test_qodana_report.py:338. Inventaire attendu indépendant. Chaîne CI et coût réel non qualifiés, B03. |

B01 et B04 conservent leurs tests sans régression signalée. Les vérifications natives Linux restent historiques.

## Conception et risques

SRP et ISP, sondes locales, normalisation et commande séparées. OCP, LSP et DIP, l'interface plan/inspect permet la substitution des moteurs dans les limites du contrat d'inventaire (tools/inspect_index.py:139-185). DRY, réemploi du classement #056 inchangé (lignes 198-212). KISS et YAGNI, aucune abstraction superflue identifiée. Le remplacement atomique du cache et la revérification de l'index protègent le rejeu. Le contrôle par effectifs ne tranche pas le cas de deux doublons identiques partagés, voir B02. À explorer sans en faire des obligations nouvelles, la réaction à un message d'arrêt inconnu suivi de Done., le refus conservateur après renommage avec modification et le défaut de remplacement du cache.

Le chargement simultané du flux Git et des contenus peut représenter environ deux fois le volume des blobs uniques, estimation hors surcoûts (tools/inspect_index.py:73-90). Même à chaud, deux appels plan subsistent. Suivre durée, mémoire, réemplois et expirations par étape, sans chemins ni contenu. Conserver le cache privé et retirer la racine absolue du plan avant tout partage.

## Diagnostics et commandes

Depuis la racine du candidat, [suites du parent](../../cycles/006/suivi.md) reprises sans relance. Aucun couple de rapports statiques obligatoires à recomparer sous errors-v1 pour ces outils Python. Inspection IDE générale recommandée distincte de C2. Les alertes des témoins ne sont pas des diagnostics du code livré.

| Méthode et périmètre | Code | Erreurs / avertissements / faibles | Preuve et limites |
| --- | --- | --- | --- |
| Git diff --check et revue linguistique | 0 | 0 / inconnus / sans objet | Parent, code et tests anglais, guide français |
| Python 3.13.7 -B -Walways, compile en mémoire | 0 | 0 / 0 / sans objet | Six scripts, qa_statique |
| python -B -m unittest discover -s tools puis -s .agents/skills/story-loop-fr/scripts | 0 et 0 | 0 échec / inconnus / sans objet | 165 en 183,660 s, dont les 18 du convertisseur (0,331 s en ciblé), et 16 en 0,896 s. Version et omissions non attestées par le suivi |
| IDE get_file_problems errorsOnly=false | sans objet | inconnus | Parent, liste vide pour les deux Python de 002, projet principal connecté. Correspondance exacte au worktree, plugins et profil non établis |
| QDJVM 263.8789 et QDPY 263.9295, Project Default | quatre codes 0 | 0 / 7 / 1 | [Mesures 006](../../cycles/006/measurements.json), Java 3 puis 4, Python 0 puis 1 faible. Quatre résolutions liées à l'offre d'essai bloquées |
| IntelliJ en image JVM, Temurin Linux 25.0.5.1, Project Default, warmup puis inspect | huit couples 0 et 0 | 0 / 29 / 0 | Sept correspondances et un rejet sur la référence de la paire 1. Deux inspections initiales avec requêtes bloquées, six sans marqueur identifié après désactivation des mises à jour. Pas de preuve d'absence de tentative |
| [Historique 004](../../cycles/004/measurements.json), mêmes images | 24 à 0 | 0 / 42 / 6 | JVM 19 597–23 867 ms, Python 10 676–12 350 ms, pic conteneur 2 379 411 456 octets. Durées 006 non qualifiées, contention Jenkins |

## Matrice non fonctionnelle

| Source | Critères, tâches et attendu | Observation et limites |
| --- | --- | --- |
| NFR-S-002, NFR-S-004, NFR-S-006 | C1-C4, 001-003. Isolation, traçabilité, protection | tools/test_inspect_index.py:151 et tools/test_qodana_report.py:159,310 contrôlent les sorties. Réseau none déclaré. Le parent signale zéro volume sdk058- et zéro conteneur des images concernées. Aucun journal privé relu. Confinement à revoir avant toute activation |
| NFR-R-001, NFR-R-002, NFR-R-003, NFR-R-004, NFR-R-005 | C1-C4, 001-005. Préservation, rejeu, conflits et reprise | Deux espaces et cache ci-dessus, conflits de création et reprise tools/test_qodana_report.py:266-337. Contrôle intégré B03 en attente |
| NFR-Q-001, NFR-Q-006, NFR-Q-007, NFR-Q-009 | C1-C4, 001-005. Compiler, revoir, éviter les cycles, tester les corrections | Revue et suites ci-dessus. Dépendances vers diagnostics, inspection_inputs et ci.review sans retour repéré. Pas de reproduction indépendante avant correction |
| NFR-C-006, NFR-C-007, NFR-C-008 | C2-C4, 002-004. Rattacher, rejeter omission ou substitution, conserver les rapports | Base, profil, images et exports identifiés dans les mesures 006. Rejet constaté sur un doublon. Couverture réelle et circuit intégré manquants B02/B03 |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004, NFR-W-005 | C1-C4, 001-005. Relier règles, décisions et exclusions | Présentes matrices, autorisation limitée aux témoins et décisions du cycle 006 |
| NFR-W-007, NFR-W-008, NFR-W-009 | C1-C4, 001-005. Suites, fraîcheur et antériorité | Suites 006 rapportées par le parent. Pas de régression antérieure étrangère établie, preuves des cycles précédents séparées |

UI, navigation et accessibilité sans objet. Aucun écran, contrat HTTP, droit ou donnée applicative touché. Aucun parcours navigateur, migration, packaging, Checkstyle ou build Java/web requis. S1, S3, S7 concernent le serveur et C2, C3, C10, C11 du référentiel concernent le cluster inchangé. Pas de build de confiance.

## Gouvernance et synthèse

[Registre du cycle](../../cycles/006/missions.json) et [missions QA](missions.json). Mission colda58 sur le candidat local, sessions individuelles sans historique en lecture seule. Modèles et coûts non communiqués. Le coordinateur écrit uniquement ces quatre pièces. Contrôles de registre avant lancement par lot. Aucune commande réseau ni relance des suites.

- 18 h 19–20, qa_perimetre et qa_metier. Carte et critères C1-C4 ci-dessus.
- 18 h 20–22, qa_architecture, qa_robustesse, qa_securite, qa_regression et qa_performance. Réserve sur la multiplicité, pas de rupture #056 identifiée. Limites de confidentialité et de mesure ci-dessus.
- 18 h 22, qa_couverture. Vérifier deux répétitions partagées, le renommage avec défaut inédit et la reprise après interruption. Propositions intégrées aux scénarios B02 et B03.
- 18 h 22–24, qa_statique, qa_execution et qa_nonfunctional. Compilation seule, reçus expurgés des 181 tests. Cache et omissions non vérifiables. Les témoins 006 ne prouvent ni les trois paires à froid et à chaud, ni C1, C3 ou C4. Vague 5 exclue.
- 18 h 24, qa_trace confirme la matrice NFR 005 et la persistance des causes de 004 et 005 malgré les progrès sur le SDK. qa_governance confirme la séparation auteur/relecteur et la tentative 1 après autorisation. Aucun dépassement établi. Attribution des fichiers non suivis, contexte et coût invérifiables sur les seules pièces. Compléter le reçu parent avec durées et fichiers effectivement modifiés.
- 18 h 25, qa_synthese recommande NO GO. Avis retenu. Revoir humainement le doublon, la couverture et le confinement. Les avertissements et la couverture IDE facultative ne motivent pas le blocage. Aucun changement Git imprévu relevé.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B02](B02.md) | P1 | Contrôle bloqué | fix_outillage | - | Qualifier les moteurs hors réseau |
| [B03](B03.md) | P1 | Contrôle bloqué | story_realisation | [B02](B02.md) | Valider le contrôle intégré avec l'adaptateur complet |

## Conversion

B02 → 002 après 001 terminée. B03 → 003 après 002 et 004, cette dernière terminée. Première tâche structurelle [002](../../story/task-002-done.md), sous réserve du cadre autorisé. Aucune exécution pendant cet audit.

Reprise indicative après levée du blocage et autorisation explicite.

`$validation-workflow-fr story 058 base master avec corrections fiche docs/stories/058/validation/2026-12-29-1819-8da62e5/B02.md`

À 18 h 25, qa_planification confirme le réemploi des deux tâches ouvertes sans création ni modification. Les prompts citent encore le 27 décembre. Joindre les fiches courantes et leurs scénarios à la reprise. Contrôles simple et strict à 0, ordre 002 puis 003, prochain numéro 006. Liens vérifiés. Workflow story 058 et git diff --check à 0 selon le parent. Registres vérifiés localement. Six minutes environ pour les quinze missions déléguées et la coordination. Seuls index.md, B02.md, B03.md et missions.json ont été ajoutés dans cette édition.
