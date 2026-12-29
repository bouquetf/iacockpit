# Story 071 – NO GO

Le 29 décembre 2026 à 13 h 07, audit de la story entière dans `.worktrees/071`. Un succès peut encore être sauvegardé avec la seule trace d'une interruption. La recette permanente reste suspendue. Conserver les qualifications. Aucun retrait, changement produit, service, relance de matrice, publication ni nouveau cycle par v2.

- Cause stable : ci.migration.incomplete-rehearsal
- Cause stable : ci.migration.permanent-receipt-missing
- Blocage externe : oui

Le blocage externe concerne J04 et l'arbitrage exigé avant toute nouvelle reprise. J03 reste un défaut local vérifiable, précisé par r2.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [J03](J03.md) | P1 | À corriger | story_realisation | Aucun | Refuser un succès sans preuve finale PASS avant sauvegarde et simulation |
| [J04](J04.md) | P1 | Contrôle bloqué | story_realisation | [J03](J03.md) | Établir la recette permanente sous accords distincts |

## Périmètre et fraîcheur

Branche `story/071`, base, base commune et HEAD `7700bd50af7a67611b3de50504ccb72feba6478d`. Candidat local `54c614d2a49647c284bbd4d6aba853fc7eabac45043adeb15d6a2a71eadaccd3` reproduit par t2 avec tools.validation_plan.plan sur tmp/demande.json. Les 22 entrées et trois dépendances concordent. Les deux prompts correspondent au [plan errors-v1](../../cycles/002/plan.json). Candidat distinct du [premier audit](../2026-12-29-122036-7700bd5/index.md).

Vague 1, qa_perimetre et qa_metier. git status --short --untracked-files=all, git diff --cached et git diff depuis HEAD. Index Git sans changement. Guide ci/README.md, ci/jenkins/Dockerfile, ci/jenkins/init.groovy et ci/test_cluster.py modifiés. Sept ajouts CI non suivis, quatre modules migration, ci/test_migration.py, ci/fixtures/metadata.Jenkinsfile et ci/jenkins/legacy.json. Le reste concerne la préparation, les tâches, cycles et validations. Aucun retrait ou renommage. Ce cycle touche six fichiers CI selon le [suivi](../../cycles/002/suivi.md).

Sources de décision, [story](../../story.md), [conception](../../conception.md), [matrice](../../qualite.md), [protocole](../../non-fonctionnel.md), [spécification CI](../../../../specification/ci-cd-locale.md) et [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md). Les lignes de code partent de la racine. Les preuves citées ci-dessous proviennent du [reçu 001](../../cycles/002/task-001.md), de la [suspension 002](../../cycles/002/task-002.md) et du [relevé initial](../../cycles/001/inventaire-initial.md).

## Critères et couverture

Vagues 1 et 3, qa_metier et qa_couverture. Pour chaque ligne, 001 vérifie sur copie et 002 doit confirmer sur site. Les tests de migration sont dans ci/test_migration.py, les scénarios Docker dans ci/test_cluster.py.

| Critère | Condition, action et oracle | Résultat et preuve |
|---|---|---|
| C1 | Lire la file sans rapprochement et comparer les scripts chargés | Test 138-152 et ci/migration.py:33-51, tentative préservée et sonde détectée. Trois lectures anonymes refusées sur site, inventaire logique incomplet |
| C2 | Attribuer par provenance et montages, protéger tout témoin | ci/migration_inventory.py:143-187, tests 153-169 et Cluster:230-277. Deux qualifications successives dont une active. Conserver iacockpit-ci, examiner closure026, ci025-e502c5 et les neuf volumes ci025-83e586. Aucun retrait établi |
| C3 | Répéter sur copies puis qualifier le SHA publié par un tiers de confiance | Cluster:319-422 réussi. Qualification synthétique de HEAD. Aucun build de transition publié démontré |
| C4 | Suspendre, restaurer registre et volume, archiver les trois jobs, préserver les autres | Cluster:277-422, deux restaurations et deux rejeux par restauration, files, autorisations, historiques et témoin comparés. J03 invalide la garantie de complétude. Observateurs simulés pour les qualifications |
| C5 | Vérifier trois builds, deux TEST, refus du rouge et recréation sans doublon | ci/migration_receipt.py:35-134 et tests 377-405,524 et suivantes sur fixtures. Qualification jetable distincte. Aucune URL et aucun reçu de recette réelle admissible |
| C6 | Suspendre sur reprise d'activité ou perte de preuve puis restaurer | Tests 214 et 352, activité ou absence détectées. r2 démontre une substitution acceptée avant inventaire. Simulation uniquement. Retraits différés |
| C7 | Comparer les inventaires et contrôler au repos un seul projet, un contrôleur local sans exécuteur, deux agents mono-exécuteurs | ci/migration_receipt.py:20-33. Effectifs initiaux retrouvés, trois contrôleurs et six agents. 3 conteneurs, 3 réseaux et 7 volumes pour iacockpit-ci, 3, 3 et 9 pour chacune des deux autres piles actives. Convergence non démontrée |

Le [guide CI](../../../../../ci/README.md) lignes 24-73 distingue diagnostic, sauvegarde, retour, bascule et retrait conditionnel. Les commandes n'autorisent aucune intervention.

## Revues de conception et de régression

Vague 2, qa_architecture, qa_regression, qa_robustesse, qa_securite et qa_performance. NFR-Q-006, C1 à C7, 001.

- SOLID. L'inventaire, la sauvegarde et la recette sont isolés derrière les fonctions de ci/migration.py. La comparaison de la preuve au résultat manque dans le contrat de sauvegarde. Les doublures des observateurs permettent de tester le refus d'activité mais ne prouvent pas la détection sur site.
- DRY. La lecture réutilise evidence.verified_passes. Le contrôle PASS de ci/migration_receipt.py:94 ne s'applique pas à tout l'historique. Rapprocher le verdict final et le résultat dans le contrôle commun de sauvegarde et simulation.
- KISS et YAGNI. La simulation sans suppression limite les effets. La branche de reconnaissance des sondes dans ci/migration_backup.py:220-224 doit rester distincte d'un succès complet. Aucun besoin d'abstraction supplémentaire démontré.
- [J01](../2026-12-29-122036-7700bd5/J01.md) corrigé sur copie. Le diagnostic désigne maintenant le champ, les équivalences XML sont vérifiées par q2 et la restauration franchit l'ancien échec. La cause exacte du champ historique n'est pas récupérable.
- [J02](../2026-12-29-122036-7700bd5/J02.md) corrigé sur copie. ci/migration_backup.py:56-80 rapproche revue, contexte, manifeste, paquet et déploiement. Tests 424-480 sur revue retirée, absente ou substituée. r2 confirme les deux corrections. J03 reste ouvert sur l'intégrité, malgré les nouvelles preuves de répétition. J04 récurrent.
- Temps et mémoire. tree_hash relit les fichiers et conserve une entrée par chemin. Coût estimé proportionnel aux octets lus et au nombre de chemins respectivement. Mesurer sur copie la durée et les ressources des captures, surveiller files, refus, dérive des empreintes et doubles admissions. Aucune mesure permanente déduite des essais.

## Diagnostics et exécutions

Vague 4, qa_statique, qa_execution et qa_nonfunctional. Windows, Python 3.13.7 et JDK 25 selon le reçu. Commandes à la racine. Le reçu 001 donne les sélections complètes, adaptations réseau et empreintes. v2 a vérifié par Get-FileHash les trois journaux et leurs fins OK. Aucun cumul entre versions.

| Commande ou contrôle | Code et compteurs | Limite |
|---|---|---|
| python -B -m unittest ci.test_migration | 0 auteur, 18 en 14,748 s après reprise | q2 avec -v, WinError 5, 34 erreurs de gestion des fixtures, code non établi. Reprises hors bac refusées par revue automatique pour Docker puis écritures temporaires. Pas de confirmation indépendante globale |
| python -B ../../tmp/lot071-058-039/cluster.py et test de migration Cluster | 0, 1 en 158,819 s | tmp/restore-a2.log, après reprise |
| Même lanceur, ci.test_ci, ci.test_sync et six autres Cluster | 0, 62 en 543,438 s | tmp/071-regression2.log, périmètre indépendant de la reprise selon reçu |
| python -B -m unittest -v ci.test_qualification | 0, 6 en 1 307,105 s | tmp/qual3.log, navigateur réaligné de 46 à 45 cas, comparaison de 14 fichiers. Références synthétiques |
| q2 compilation Python et graphe local | Réussite rapportée, codes et avertissements non détaillés | NFR-Q-001 et NFR-Q-007, périmètre CI. git diff --check code 0, avertissement LF vers CRLF pour ci/test_cluster.py. Code, commentaires et tests examinés en anglais |
| iaflow doctor, capabilities et plan test | CLI 0.5.2, 20 extensions adaptées, aucune manquante, liaison test active | Inspection JetBrains non produite, niveaux inconnus, recommandée sous errors-v1. Aucun changement Java, web ou consommateur de leur API justifiant Gradle, Checkstyle ou ESLint locaux |
| Plan externe | Exécution, inspection et publication en attente selon suivi | Le packaging du SHA publié reste à établir. Aucune publication dans cet audit |

UI. Aucun parcours produit modifié, ni écran, droit ou donnée visible du cockpit. qa_navigation et qa_accessibilite non applicables. La suite intégrée sert à qualifier le paquet synthétique. Trois passages de 45 cas et 13 contrôles axe chacun, sans violation, omission ni trace manquante selon reçu. Aucun contrôle autonome des dimensions, saisies et navigateurs. La branche 6c54b11d et la combinaison 5785e09f réussissent, cf463864 échoue en Java, combinaison de 8c20b7df bloquée pour conflit, master a56ddf0e rejoué. Dans build/070/qualification-a321c0087e56469d8fb5dd5dc604c24c, accès refusé à t2. Le parent a relu before.json sur HEAD et sept manifestes, quatre PASS et un FAIL source, un PASS et un BLOCKED combinés.

## Matrice NFR

Pour 001 les observations concernent les copies, pour 002 les mesures permanentes restent ouvertes. Les tests renvoient à la matrice ci-dessus et au reçu 001.

| Exigences | Critères et tâches | Attendu, observation et preuve |
|---|---|---|
| NFR-S-001, NFR-S-004 | C1, C4-C6, 001/002 | Autoriser, refuser sans mutation et tracer. Cluster:701 et 870, autorisations restaurées et historique comparé. J03 rompt le rapprochement. Droits sur site inconnus |
| NFR-S-002, NFR-S-006 | C1-C7, 001/002 | Masquer les identifiants, isoler les données. Test 408-422 et réseaux réservés. Aucun balayage exhaustif des journaux attesté |
| NFR-R-001, NFR-R-002, NFR-R-005 | C3-C6, 001/002 | Interrompre, reprendre et rejouer sans doublon. restore-a2.log réussi, J03 laisse un état incohérent possible |
| NFR-R-003, NFR-R-004 | C4, C6, 001/002 | Refuser les conflits et rendre la reprise explicite. Tests 323 et 352, refus de modification et d'activité. Concurrence réelle non vérifiée |
| NFR-C-002, NFR-C-003, NFR-C-010 | C3, C5, C7, 001/002 | Une exécution par branche, deux globales, sans accès croisé. Régressions Cluster sur piles dédiées. Intervalles, pic et isolation réels absents |
| NFR-C-006, NFR-C-007 | C3-C6, 001/002 | Vérifier SHA, parents, job, build et empreintes, refuser les preuves incohérentes. Tests 424 et 524, mais J03 accepte une archive insuffisante. Aucune promotion indue démontrée |
| NFR-C-008, NFR-C-011 | C4-C7, 001/002 | Conserver les rapports, comparer après nettoyage. Relecture hors ligne, effectifs identiques dans les préfixes contrôlés. J03, image conservée et 17 dossiers temporaires signalés par q2, absence de résidus non établie |
| NFR-Q-009 | C3, C4, C6, 001 | Refus sur absence et altération, quatre échecs initiaux sur trois tests ciblés selon reçu. Régression SUCCESS avec BLOCKED manquante, voir J03 |

NFR-S-003 et NFR-S-007 hors périmètre, pas de changement des droits projets ni de la passerelle. Objectifs recommandés de détection sous 60 s, durée par tentative de 30 min et ressources non mesurés ici. Lecture à 80 et 120 colonnes dans les tests 304 et 455. Aucun seuil exploratoire ajouté.

## Synthèse et gouvernance

Vague 5 exclue en audit. Vague 6 sur [registre](../../cycles/002/missions.json). Faute de places, v2 a effectué les passes locales distinctes des vagues 1 à 4, qa_synthese et qa_planification dans le même contexte. Elles ne constituent pas des avis indépendants entre elles. Le parent a mandaté séparément les deux avis suivants.

- qa_trace t2 recommande NO GO. Quatre copies figées et deux empreintes de tâches conformes, candidat reproduit, journaux contrôlés, J03 confirmé par lecture et J04 sans preuve. La qualification synthétique ne couvre pas le candidat publié.
- qa_governance g2 recommande NO GO. Registre valide, a1/r1/q1 et a2/r2/q2 distincts. Aucune violation établie dans les reçus. Déclarations d'audit inscrites avant a2, heures, durées et diff par mission incomplets, isolation réelle et coûts non vérifiables. Cycle 2 sur 2 et unique reprise consommés.
- Décision v2. La preuve requise de conservation peut être incohérente. La recette permanente et les accords manquent. Suspendre toute reprise automatique et soumettre le bilan à décision humaine.

## Conversion

001 reprend J03, 002 reprend J04 après 001. Priorité P1, story_realisation puis story_relecture. Aucune création, clôture ou modification des prompts. Les liens historiques restent valides, le complément r2 est dans la nouvelle fiche. Aucun contrat HTTP. Première tâche du graphe, 001, en attente d'arbitrage. 002 reste suspendue.

Reprise éventuelle après décision explicite et vérification de la révision, jamais lancée ici.

```text
$validation-workflow-fr story 071 base 7700bd50af7a67611b3de50504ccb72feba6478d avec corrections fiche docs/stories/071/validation/2026-12-29-130753-7700bd5/J03.md
```

Contrôles depuis la racine, codes 0. `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/071/validation/2026-12-29-130753-7700bd5/index.md` puis avec `--strict`, ordre 001 puis 002, prochain numéro libre 003. `python -B tools/workflow.py --story 071` et `python -B tools/workflow.py --missions docs/stories/071/cycles/002/missions.json` valident la planification et le registre, 26 skills et 40 profils. La story sans correspondance NFR structurée exige la revue manuelle ci-dessus. Seuls les trois documents de cette édition sont ajoutés par v2.
