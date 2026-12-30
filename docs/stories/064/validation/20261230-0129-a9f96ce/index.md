# Validation de la story 064 — GO avec réserves

Le 30 décembre 2026 à 01h29, les cinq critères sont vérifiés sur le candidat local ede3b359. Les quatre causes bloquantes du cycle 001 sont levées. La suite finale compte 222 tests réussis sans omission. Les réserves concernent la compatibilité de la console, la couverture supplémentaire et la supervision. Aucune correction obligatoire ni fiche ouverte.

## Candidat et décision

Audit intégral du 30 décembre 2026, [story 064](../../story.md), [plan 002](../../cycles/002/plan.json). Worktree local story/064, HEAD, base demandée et base commune `a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec`. Aucun changement indexé. Dans le diff, le guide de déploiement, tools/deploy_local.py et tools/test_deploy_local.py. Ajouter à la lecture les cinq fichiers encore non suivis sous tools, recovery.py, recovery_store.py, recovery_postgres.py, recovery_drill.py et test_recovery.py. Les autres ajouts concernent uniquement les pièces de story. Aucun changement de source ni de test pendant l'audit.

## Critères et couverture

Les numéros de ligne ci-dessous sont ceux des fichiers sous tools. La [matrice](../../cycles/002/qualite.md) et les [seuils](../../cycles/002/non-fonctionnel.md) reprennent les obligations de la [tâche 001](../../story/task-001-done.md).

| Critère et tâches | Attendu et risque | Observation et preuve du candidat |
|---|---|---|
| CA1 · 001, 004 | Sauvegarde datée cohérente, image identifiable, schéma, empreintes et exclusions. Empêcher une mutation concurrente. | recovery.py 241–298, recovery_postgres.py 123–153. Verrous SHARE sur neuf tables dont Flyway. La mutation concurrente a échoué sur délai de verrou de 300 ms. Trois inventaires du catalogue, deux instantanés et identité de transaction comparés. Refus des écarts de séquence et de catalogue dans test_recovery.py 424–434. |
| CA2 · 001 | Stockage privé séparé des montages, Jenkins et TEST. | recovery.py 70–87, recovery_store.py 54–73 et test_recovery.py 271–314. Chevauchement et permissions refusés. Dans recovery_drill.py 99–126, TEST ne lit ni ne supprime le marqueur. Nettoyage puis référence de A toujours utilisable. |
| CA3 · 001, 005 | Base neuve isolée, liens et historique fidèles après redémarrage, source préservée. | recovery_postgres.py 287–327 et recovery_drill.py 60–70,129–155. Comparaison des lignes, de la séquence et du catalogue avant et après redémarrage. Deux projets, une action commune, deux révisions et planification retrouvés. Source inchangée après A puis récupération sans elle. |
| CA4 · 001, 005 | Signaler les échecs et préserver la dernière copie vérifiée. | recovery_store.py 115–140, recovery.py 290–299 et test_recovery.py 391–423,572–603. Corruption, absence, schéma incompatible, échec de restauration, divergence après redémarrage et publication interrompue refusés. B interrompue après dump, puis A relue. test_deploy_local.py 101–155 vérifie l'absence de remplacement sur échec. |
| CA5 · 001, 002, 003 | Refuser les stockages ou migrations non couverts avant remplacement, y compris au premier démarrage. | recovery.py 124–238,301–321 et deploy_local.py 146–179. Configuration résolue, paquet, montages et contenu de la base vérifiés avant dispense ou déploiement. Cas nominaux et refus sur doubles dans test_recovery.py 467–565,622–668. |

## Rapprochement de l'[audit 001](../20261230-0043-a9f96ce/index.md)

Les reçus documentent les reproductions avant correction, code 1, puis les validations ciblées, code 0. Tous les cas font partie des fichiers de tests du dernier candidat. L'historique reste inchangé.

- [B01](../20261230-0043-a9f96ce/B01.md), [002](../../cycles/002/task-002.md). 18 refus manquants sur quatre tests puis sept tests ciblés réussis. Configurations, surcharges, modules et migrations inconnus refusés, sept migrations connues et sommes contrôlées.
- [B02](../20261230-0043-a9f96ce/B02.md), [003](../../cycles/002/task-003.md). Huit échecs sur quatre tests puis quatre réussites. Volume absent ou local sans options accepté sur base vide. Inspection incertaine bloquante et aucune mutation. Sonde distincte de compatibilité du volume local dans le reçu.
- [B03](../20261230-0043-a9f96ce/B03.md), [004](../../cycles/002/task-004.md). Deux tests rouges puis cinq verts. Image Compose identifiée par ID immuable, provenance promue vérifiée séparément, incohérences refusées sur doubles.
- [B04](../20261230-0043-a9f96ce/B04.md), [005](../../cycles/002/task-005.md). Quatre écarts et deux erreurs puis six tests verts et refus de déploiement. Corrélation avant création, réconciliation des créations certaines et conservation des identités douteuses. Les deux pertes de réponse après création effective sont vérifiées par les assertions du lanceur drill2.py et attestées au suivi. Le JSON rapporte le témoin inchangé et les inventaires, sans journal individuel des injections.

## Commandes, diagnostics et fraîcheur

Depuis la racine sur Windows x64, CPython 3.13.7. [Suivi](../../cycles/002/suivi.md), [préparation](../../preparation/suivi.md) et [référentiel](../../../../specification/exigences-non-fonctionnelles.md). Préfixes des rapports privés sous build/iac064.

- 01c1857d désigne `01c1857da2c0f43d6328a0a4a1dc5cc0589cdf53c43796fbab659bc992131077`.
- ede3b359 désigne `ede3b359bfbf5282ca888a1ba713c6bc27241bdbd634473b1521f0fc268a9a19`, après renommage de la tâche 005. Empreinte applicative `7c6ea1ef5395c01a0faf88b972cae76ece0296a41519874b9e8b20c72ee8c204`. Les 51 entrées applicatives, 48 entrées qualité et 10 entrées de suivi de demande.json correspondent aux SHA-256 du disque. Le suivi atteste le même contenu applicatif sur les deux candidats.
- Comparaison errors-v1 du plan sur a9f96ce, référence `91bb9fcad3ee05fd85339509732b4c14d7fb317bf88ad5b221d4198f9d43c0ef`, candidat local avant renommage `eb00f7108d24e40b11d8e7fb891f812fc575c4a78e9a11bf4c1c2889e478e520`. Rapport build/validation/comparisons/e7343ec4889f65b93f29f01bac3d098838ec740eff3216363b21a79df38bd6e9.json complet, pass, aucune erreur nouvelle ou aggravée. Le code 0 du tableau concerne validation_summary, confirmé par le parent. Le code du collecteur compile.py n’est pas archivé séparément.

| Contrôle et portée | Code | Erreurs / avertissements | Preuve |
|---|---|---|---|
| CPython compile-default-warnings-all, python -B tools/validation_summary.py --policy errors-v1 --target a9f96ce --reports build/iac064/reference.json build/iac064/candidate.json | 0 | 0 / 0 | 36 puis 41 fichiers tools/*.py, profil et version identiques |
| CPython compile en mémoire avec -W error sur les sept fichiers Python concernés | 0 | 0 / 0 | 01c1857d…/lint.json, 97 ms. Pas de typage ou lint séparé configuré. |
| JetBrains, inspection recommandée | inconnu | inconnu, y compris faibles | Non mesuré. Aucune équivalence revendiquée. |
| python -B -m unittest discover -s tools -p test_recovery.py | 0 | 0 / sans objet | 01c1857d…/unit.json, 33 OK en 27,509 s |
| python -B -m unittest discover -s tools -p test_deploy_local.py | 0 | 0 / sans objet | 01c1857d…/workflow.json, 16 OK en 0,276 s |
| python -B tools/workflow.py --story 064 | 0 | 0 / format historique | 01c1857d…/links.json, rapprochement NFR manuel ci-dessous |
| python -B build/iac064/drill2.py appelant tools/recovery_drill.py | 0 | 0 / inconnu | drill-ede3b359….json, 27 850 ms, témoin indépendant intact, zéro conteneur et volume iac064 avant et après |
| python -B -m unittest discover -s tools | 0 | 0 / sans objet | ede3b359…/final.json, r18 réservée au parent, sans cache, 222 OK sans omission en 263,541 s, 263 881 ms au total |

Aucun changement des sources Java, API, migrations, client, UI ou pipeline. Gradle, Checkstyle, ESLint, packaging et qualification d'un paquet réel hors cible. UI non applicable, aucun écran ni état web modifié, donc aucun parcours, navigateur, viewport, axe, interaction au pointeur ou revue de navigation à valider. Le clavier concerne la CLI.

## Revue de conception et diagnostics

Revue statique du diff, des nouveaux modules, des appelants et des tests. Les changements de code, commentaires et tests sont en anglais, le [guide technique](../../../../guides/deploiement-local.md) en français.

- SOLID. La capture coordonne les opérations, le stockage gère les permissions et la publication, la couche PostgreSQL les transactions et cibles. Les inventaires de colonnes et migrations alimentent les contrôles du paquet et du schéma, avec refus des extensions inconnues. L'interface Trial de recovery_drill.py 94–105 hérite de Runtime sans initialiser image et pool. Seuls name et remove sont nécessaires et éprouvés. Un futur usage de ces attributs pourrait casser la recette. En cas d'évolution, réduire le contrat au nettoyage. Dépendances orientées de deploy_local vers recovery, puis recovery_postgres et recovery_store. Pas de cycle constaté. Le client Docker reste accessible via recovery.pg, couplage direct limité.
- DRY. La validation de la racine des volumes est commune. La recherche d'un nom exact dans recovery.py 313–317 répète celle de recovery_postgres.py 179–183. Réutiliser volume_exists lors d'une évolution pour éviter un écart de traitement.
- KISS et YAGNI. Les gestionnaires de contexte bornent le verrou et la conservation des cibles sans hiérarchie générique de sauvegarde. Les deux modes de conservation sont utilisés et couverts. Les deux remarques de maintenance ne démontrent aucun défaut sur les appels actuels.

## Exigences non fonctionnelles

Chaque ligne renvoie aux preuves ci-dessus, sous les conditions du guide. Une recette en série sans préchauffage, deux projets, une action commune, un écrivain concurrent, Docker 29.9.2, PostgreSQL 17 sans réseau ni port. Le lanceur a été exécuté par le parent avec accès au démon local. Aucune nouvelle exécution en audit.

| Obligations | Critères et tâches | Attendu, observation et preuve |
|---|---|---|
| NFR-A-001, NFR-A-004, NFR-E-001 | CA1–4, 001 et 005 | CLI de poste au clavier, aide et erreurs textuelles sans dépendance à la couleur. recovery.py 324–367, test_private_diagnostics sur Windows et aide déjà observée au [reçu 001](../../cycles/001/task-001.md). |
| NFR-S-002, NFR-S-004 | CA2–4, 001 et 005 | Action et résultat corrélés sans marqueur sensible en succès ou échec. test_recovery.py 213–249,314–325 vérifie aussi la tentative et le diagnostic de reprise. |
| NFR-S-006, NFR-C-010 | CA2–4, 001 et 005 | Données fictives en environnement isolé. Témoin privé inaccessible depuis TEST, témoin indépendant intact, recette et drill2.py. |
| NFR-C-011 | CA2–4, 001 et 005 | Inventaires Docker vides avant et après recette. Perte de réponse réconciliée et identité étrangère préservée dans test_recovery.py 115–211. Une cible explicitement conservée reste disponible. |
| NFR-R-001, NFR-R-002 | CA3–4, 001 et 005 | Publication atomique, une seule référence vérifiée. Après B interrompue, A restaurée fidèlement une seconde fois. Une demande explicite de restauration crée sa propre cible. Même opération refusée sans effet sur la cible conservée, test_recovery.py 140–159. |
| NFR-R-003 | CA1, 001 | Verrou opérateur commun et conflit d'écriture SQL vérifiés dans test_private_generation_and_shared_operator_lock et recovery_drill.py 73–87. |
| NFR-R-004, NFR-R-005 | CA3–4, 001 et 005 | Après indisponibilité, diagnostic initial préservé, cible et tentative identifiées, reprise contrôlée. test_recovery.py 213–258 et recette de récupération de A. |
| NFR-Q-001 | Tous, 001–005 | Aucun diagnostic nouveau ou aggravé, comparaison CPython et compilation ciblée. |
| NFR-Q-006, NFR-Q-007 | Tous, 001–005 | Revue des cinq axes SOLID, DRY, KISS, YAGNI et imports ci-dessus. Bibliothèque standard et outillage du dépôt, aucune dépendance nouvelle interdite. |
| NFR-Q-009 | CA1, CA3–5, 001–005 | Refus des sous-chemins de volumes testé en 001, puis quatre reproductions et corrections dans les reçus 002 à 005, suite finale verte. |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004 | Tous, 001–005 | Matrice, sources et exclusions motivées, pistes facultatives séparées des obligations. |
| NFR-W-005, NFR-W-007, NFR-W-008 | Tous, 001–005 | Contrôles ciblés des reçus, preuves conservées sur contenu applicatif inchangé, une seule finale réservée pour ce candidat. |
| NFR-W-009 | CA2, 001 | Point antérieur du chemin du reçu de déploiement, origine dans deploy_local.py à la base, suivi dans les [limites](../../cycles/002/limites.md). |

Les autres exigences graphiques, de formulaire ou de navigateur ne concernent pas cette CLI. Aucune modification des autorisations serveur, des droits par projet, de la passerelle, de l'ordonnancement du cluster, de la preuve de promotion ou de la conservation des rapports CI.

## Limites et revue humaine

- La cible du guide est le projet Compose iacockpit sur 8080. Si la console de la [construction locale](../../../../functional/030.md) conserve IACOCKPIT_PORT=18030, local_state refuse aussi la sauvegarde indépendante (recovery.py 90–92,358–360). Utiliser une console sans surcharge pour la capture. Rappeler cette condition au guide fonctionnel. Pas de modification de la cible de déploiement.
- La recette utilise les migrations SQL du dépôt, une table Flyway synthétique, des références Git fictives et une identité injectée dans capture. Les provenances d'image et le paquet sont éprouvés sur doubles. Pas de bascule applicative ni de relecture par une véritable application. La restauration garde une cible isolée. La bascule personnelle complète relève de #065.
- Le catalogue hôte doit rester stable. Fermer les éditeurs externes, conserver les copies privées en clair sur support de confiance et surveiller l'espace libre. Les empreintes détectent les altérations accidentelles. Administrateurs et opérateurs Docker restent de confiance.
- Une création rendue visible après le dernier inventaire est hors de la sonde de perte de réponse. En cas de doute vérifier manuellement les identités avant retrait. Le reçu de déploiement affiche déjà un chemin absolu dans la base. Préférer un identifiant et étendre la vérification des marqueurs à cette entrée.
- Quatre instantanés complets, dont deux sous verrou, effectuent 36 agrégations triées sur neuf tables. Surveiller durée du verrou, mémoire et espace temporaire sur historiques croissants. Prévoir au pic de capture le dump et trois archives en plus des générations précédentes. Les échecs peuvent conserver des fichiers privés. La mesure globale ne fixe aucun délai de reprise.
- Deux compléments de couverture facultatifs. Vérifier explicitement la date UTC et les exclusions du manifeste, puis comparer la génération du reçu à verified.json dans un déploiement avec remplacement simulé. La voie nominale du test de déploiement simule backup. Les appels réels de la recette passent par capture.

## Avis indépendants et suites

Les [missions](../../cycles/002/missions.json) ont été contrôlées par `python -B tools/workflow.py --missions docs/stories/064/cycles/002/missions.json` avant chaque lancement et avant verdict. Contextes vierges distincts, instructions des profils du dépôt. Les seuls écrits de cette validation sont le registre, le suivi et cet index. La vague 5 est sans objet en audit. Les huit fichiers produit sont inchangés durant les revues. Conserver les cinq nouveaux scripts lors de la préparation de livraison.

- qa_trace confirme le rapprochement manuel des 17 obligations produit, des règles de validation et des cinq critères, ainsi que la résolution des quatre causes du seul cycle antérieur. R2 porte sur l'absence de double effet lors de la reprise, sans fusion de deux restaurations volontaires. Les limites C11 et S2 figurent ci-dessus.
- qa_governance confirme la séparation entre auteurs et relecteurs, la conformité des fichiers déclarés aux mandats et le respect du second cycle autorisé. Horaires arrondis, coûts non exposés, isolation effective et vérifications préalables non attestables par le seul registre.
- qa_synthese recommande un GO avec réserves facultatives. Après vérification du registre, du contenu et des rapports, la coordination confirme cet avis. Maintenir les limites du guide et surveiller verrou, mémoire et espace. Aucune garantie de délai de reprise ni de lecture complète par l'application.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|

Aucune tâche à créer ou à réemployer. Les pistes ci-dessus ne sont pas des anomalies à corriger pour la validation de cette story. La décision porte sur le candidat local et ne vaut aucune autorisation de publication, fusion ou déploiement.
