# Validation de la story 064 — NO GO

30 décembre 2026 à 00h43, premier audit du cycle 001, branche story/064. Base explicite, base commune et HEAD a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec. Quatre écarts bloquants par inspection malgré 203 tests réussis. Les scénarios de refus manquants ci-dessous sont déduits des branches du code. Aucun incident réel ni perte de données observés.

- Cause stable : recovery.candidate.incomplete-migration-inventory
- Cause stable : recovery.first-start.unchecked-existing-volume
- Cause stable : recovery.backup.unidentified-compose-installation
- Cause stable : recovery.cleanup.unacknowledged-creation

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | À corriger | fix_backend | Aucun | Bloquer une configuration de persistance non couverte |
| [B02](B02.md) | P1 | À corriger | fix_backend | Aucun | Contrôler le volume existant avant la dispense de première capture |
| [B03](B03.md) | P1 | À corriger | fix_backend | Aucun | Identifier la version locale construite par Compose |
| [B04](B04.md) | P1 | À corriger | fix_backend | Aucun | Réconcilier la cible de restauration après une création interrompue |

Aucune dépendance fonctionnelle entre les fiches. Sérialiser les modifications des fichiers communs. Aucune correction, publication ou mise en service autorisée par cet audit.

## Conversion en tâches

Quatre créations par qa_planification, aucun réemploi ou blocage de conversion. Le responsable fix_backend intervient sur la persistance. Le profil qa_correction est limité aux tests dans le registre du projet.

| Constat | Tâche créée | Relecture |
|---|---|---|
| B01 | 002 | qa_regression |
| B02 | 003 | qa_robustesse |
| B03 | 004 | qa_regression |
| B04 | 005 | qa_robustesse |

Contrôle strict réussi, ordre 002, 003, 004, 005. Prochain numéro 006. Vérification workflow de la story réussie avec rapprochement manuel pour le format historique. Après mandat, la première fiche se reprend avec `$validation-workflow-fr story 064 avec corrections fiche docs/stories/064/validation/20261230-0043-a9f96ce/B01.md`.

## Périmètre

Index Git vide de changements, trois fichiers suivis modifiés (tools/deploy_local.py, tools/test_deploy_local.py et docs/guides/deploiement-local.md), cinq ajouts Python non suivis (recovery.py, recovery_store.py, recovery_postgres.py, recovery_drill.py et test_recovery.py sous tools). Les documents de préparation, de cycle, de validation et de tâches sont distincts du produit. Aucun autre changement relevé, aucun historique de validation antérieur. git diff --check réussi. Aucun test relancé par les relecteurs.

## Critères et observations

[Story 064](../../story.md), [tâche 001](../../story/task-001-done.md), [matrice](../../cycles/001/qualite.md), [seuils](../../cycles/001/non-fonctionnel.md), [spécification](../../../../specification/specification.md), [référentiel transversal](../../../../specification/exigences-non-fonctionnelles.md). Le format historique de la story nécessite ce rapprochement manuel.

| Critère de 001 | Attendu et risque | Observé et preuve | Résultat |
|---|---|---|---|
| CA1 | Sauvegarde identifiée et cohérente pendant une mutation | Verrous SHARE, séquence et trois inventaires, manifeste dans tools/recovery.py:195–222. Écriture refusée pendant le dump, tools/recovery_drill.py:74–87,140–147. VERSION est injectée et l’image Compose documentée manque des labels requis. | Partiel, B03 |
| CA2 | Droits privés et séparation du nettoyage TEST | tools/recovery_store.py:54–78, tools/test_recovery.py:49–95. Témoin inaccessible en lecture et suppression dans le conteneur synthétique, puis encore présent après Runtime.remove, tools/recovery_drill.py:100–130. | Vérifié pour la cible isolée |
| CA3 | Restaurer sur cible neuve, mêmes données après redémarrage | Contrôle des lignes, liens, historiques, séquence et fichiers, tools/recovery_postgres.py:226–247. Deux projets et action partagée retrouvés sans source, tools/recovery_drill.py:61–71,157–161. | Vérifié sur le cas nominal |
| CA4 | Signaler les échecs et préserver A en cas d’interruption de B | Pièces absentes ou altérées, schéma incompatible, échec de restauration et publication, tools/test_recovery.py:126–169,240–273. A récupérée après interruption post-dump. Cas de création interrompue hors recette. | Reprise de A vérifiée, limite B04 |
| CA5 | Bloquer le remplacement en présence d’une source inconnue | Tests de montages, racines et migrations, tools/test_recovery.py:188–239,274–290, refus avant remplacement tools/test_deploy_local.py:124–132. Configuration effective et premier démarrage partiellement contrôlés. | Échec par inspection, B01 et B02 |

La [procédure technique](../../../../guides/deploiement-local.md) couvre création, stockage, limites, reprise sur poste vierge et contrôle sans bascule. Compléter les prérequis d’image. Le guide fonctionnel et le journal attendent une validation favorable. La [story 065](../../../065/story.md) porte la suspension des écritures jusqu’à bascule. Le catalogue hôte doit rester stable. La recette vérifie les octets présents et des références Git synthétiques, sans vérifier un véritable commit avec profile.yaml ni le démarrage de l’application. Le registre Flyway est synthétique avec migrations SQL réelles. La recette retire sa cible, aucune mesure séparée de la conservation par keep=True.

## Revue de conception

- SOLID. L’orchestration, la persistance privée et les opérations PostgreSQL ont des responsabilités distinctes. Les tables pilotent le verrou et les comparaisons. Aucune hiérarchie de production à substituer. Les interfaces fournissent des opérations ciblées. Le déploiement connaît le détail recovery.pg.docker, couplage limité aux appels Docker.
- DRY. Une seule règle require_volume_root pour les deux services et leurs configurations. La règle check_volume doit aussi couvrir le premier démarrage.
- KISS et YAGNI. Les gestionnaires de contexte limitent la durée des verrous et des cibles sans hiérarchie supplémentaire. La création interrompue nécessite de vérifier l’état réel de la cible.
- Dépendances orientées de deploy_local vers recovery, puis recovery_postgres et recovery_store. Aucun cycle observé. La recette utilise ci/deployment_runtime.py pour le nettoyage. Les changements de code, commentaires et tests sont en anglais.

## Commandes et preuves

Depuis la racine, Windows, Python 3.13.7. [Reçu de tâche](../../cycles/001/task-001.md), [suivi](../../cycles/001/suivi.md), [plan](../../cycles/001/plan.json). Rapports privés sous build/iac064. Les chemins abrégés désignent les préfixes des clés suivantes.

- b42d826883c933604dd8cd73e06c0c9f9cc5af0900bc261d471259700e7ea24e pour les contrôles ciblés.
- d73f059310f13361a7860b89d153fc1a6cceec809ce1b09eea8e1d299356a5db après renommage de la tâche terminée, contenu identique 5a1dee4ffa9e875c999f97d5e29ed9ec639e5ede16672a85e855a8af68b0c29c attesté au suivi. Même HEAD et environnement.
- CPython référence 91bb9fcad3ee05fd85339509732b4c14d7fb317bf88ad5b221d4198f9d43c0ef et candidat 6875ab13249f255ca682ec666a48d343fbf11689b4df65351ba8a456cc260902.

| Outil, commande ou méthode | Portée | Code | Erreurs / avertissements | Preuve et constat |
|---|---|---|---|---|
| CPython compile-default-warnings-all, python -B tools/validation_summary.py --policy errors-v1 --target a9f96ce --reports build/iac064/reference.json build/iac064/candidate.json | tools/*.py, 36 puis 41 fichiers | 0 | 0 / 0 | build/validation/comparisons/a97bab11041060398a73359b334ebf7c5a454c8fa02c6d4f9322222cf63fac46.json, pass, aucun diagnostic nouveau ni aggravé |
| CPython compile avec -W error | sept scripts et tests concernés | 0 | 0 / 0 | b42d8268…/lint.json, compilation, aucun typage ou lint séparé |
| JetBrains | facultatif sous errors-v1 | inconnu | inconnu, y compris faibles | aucune inspection IDE revendiquée |
| python -B -m unittest discover -s tools -p test_recovery.py | récupération | 0 | 0 / sans objet | b42d8268…/unit.json, 18 réussis en 16,803 s |
| python -B -m unittest discover -s tools -p test_deploy_local.py | barrière de mise à jour simulée | 0 | 0 / sans objet | b42d8268…/workflow.json, 12 réussis en 0,220 s |
| python -B tools/workflow.py --story 064 | format historique | 0 | 0 / revue manuelle requise | b42d8268…/links.json |
| python -B tools/recovery_drill.py | PostgreSQL 17, Docker 29.9.2, une exécution sans préchauffage, aucun réseau ni port | 0 | 0 / inconnu | reçu et suivi, 27 103 ms, zéro conteneur et volume iac064 avant et après. Pas de journal Docker brut joint. |
| python -B -m unittest discover -s tools | suite complète réservée par le coordinateur, sans cache | 0 | 0 / sans objet | d73f0593…/final.json, 203 tests OK sans omission en 258,735 s, 259 141 ms au total |
| Lanceur privé controls.py | interprétation du bilan | 1 | faux positif / sans objet | Le coordinateur signale un test de fin de chaîne inadapté aux sorties après OK. Une seule synthèse de tests, code réel 0 confirmé dans le JSON. La version du lanceur disponible est postérieure au rapport, la cause historique exacte reste déclarative. Aucun nouvel essai. |

Pas de build Java, packaging, Checkstyle, client, ESLint ou contrat HTTP modifié. UI non applicable. Aucune navigation web, aucun écran ni mode de saisie modifié, donc aucun navigateur, viewport, axe ou parcours à qualifier. Les contrôles clavier concernent la CLI. Aucune promotion, installation ou donnée personnelle utilisée dans l’audit.

## Exigences non fonctionnelles

Chaque ligne concerne la tâche 001 et les preuves ci-dessus, sous les hypothèses du guide. Les durées et volumes sont exploratoires. Aucun nouveau seuil.

| Exigences | Critère et attendu | Observation et preuve |
|---|---|---|
| NFR-A-001, NFR-A-004, NFR-E-001 | CA1–4, saisie clavier, refus textuels sur poste | Aide et diagnostic CLI sur Windows, reçu, tools/recovery.py:242–276 et test_private_diagnostics |
| NFR-S-002, NFR-S-004 | CA2–4, absence de marqueur sensible et corrélation des résultats | Sorties synthétiques sans marqueur et identifiant d’opération, reçu et test_private_diagnostics. La corrélation à une cible orpheline reste insuffisante, B04. |
| NFR-S-006, NFR-C-010 | CA2–4, isolation et données synthétiques | Recette iac064 sans réseau et sans port, témoin TEST inaccessible, tools/recovery_drill.py:100–130 |
| NFR-C-011 | CA2–4, aucun résidu après nettoyage | Inventaires Docker vides sur le scénario exécuté. Création acceptée sans retour d’identité non réconciliée dans fresh, B04. |
| NFR-R-001, NFR-R-002, NFR-R-005 | CA3–4, interruption, rejeu, reprise | Publication atomique et reprise de A après B, cible neuve à chaque restauration volontaire sans écraser la source. Limite de nettoyage B04. |
| NFR-R-003 | CA1, éviter les écrasements | Conflit de verrou opérateur en unitaire, mutation SQL bloquée après 300 ms de délai configuré, tools/recovery_drill.py:74–87 |
| NFR-R-004 | CA4, refus compréhensible et reprise | Diagnostics contrôlés de la CLI. Une erreur de retrait du volume peut masquer la perte de réponse de création, B04. |
| NFR-Q-001 | Tous, aucune erreur nouvelle | Comparaison CPython errors-v1 pass et compilation ciblée |
| NFR-Q-006, NFR-Q-007 | Tous, revue de conception et absence de cycle | Revue ci-dessus des imports et des responsabilités |
| NFR-Q-009 | CA5, régression automatisée sur correction | Reçu, test_volume_roots_required_for_installed_and_candidate_sources rouge puis vert, code 1 puis 0 |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004 | Tous, périmètre et obligations tracés | Matrice et exclusions de cet index, aucun seuil supplémentaire |
| NFR-W-005, NFR-W-007, NFR-W-008 | Tous, contrôles ciblés et finaux sans répétition | Rapports et continuité de contenu attestée au suivi |
| NFR-W-009 | Tous, écarts antérieurs hors périmètre | Point de suivi hors correction ci-dessous |

Les autres exigences graphiques, de formulaire ou navigateur, d’autorisations métier et de passerelle sont hors périmètre de la CLI locale. Les règles d’ordonnancement du cluster, de preuve de promotion et de conservation des rapports CI ne concernent aucun changement de pipeline ici.

## Limites et suivi hors corrections obligatoires

- Le chemin absolu du reçu de déploiement était déjà imprimé dans la base par tools/deploy_local.py. Point de backlog W9 pour la restitution en terminal. Aucun contenu de sauvegarde divulgué observé. Préférer un identifiant et étendre la vérification des diagnostics filtrés au point d’entrée du déploiement.
- La mesure complète de recette ne donne pas la durée du verrou. Les quatre comparaisons de neuf tables utilisent string_agg, avec risque de pression mémoire sur un gros historique. Mesurer sur un volume synthétique croissant avant de fixer un budget. Aucune saturation observée.
- Aucun test d’intrusion, de déploiement réel ni d’exécution sur des données utilisateur. Les administrateurs locaux et opérateurs Docker restent de confiance.

- B interrompue laisse des pièces privées de la génération inachevée dans tools/recovery.py:195–222. L’avis de robustesse signale le coût en espace. La revue non fonctionnelle et la synthèse distinguent ce stockage du nettoyage des ressources Docker jetables de C11. Documenter sa rétention et surveiller l’espace, sans purger les générations vérifiées.

## Avis indépendants et décision

Le registre [missions.json](../../cycles/001/missions.json) a été contrôlé avant les missions et le verdict. Contextes distincts, lecteurs sans écriture produit, synthèse et dossier par le coordinateur de validation. Les avis de périmètre, métier, architecture et régression convergent sur CA5. La couverture, la robustesse, la sécurité, les performances et les trois revues des résultats sont intégrées ci-dessus. Vague de correction sans objet.

- qa_trace confirme les 17 obligations du découpage, les quatre écarts et deux limites de preuve. R2 montre une reconstruction fidèle de A deux fois, sans mesure d’une même requête rejouée à identifiant constant. Chaque invocation volontaire de restore crée une nouvelle cible selon le guide. La publication ne conserve qu’une référence vérifiée. Aucune obligation supplémentaire de fusion des cibles. S2 couvre le succès et l’échec de la CLI directe. Le traitement des erreurs par le déploiement mérite un test dédié, sans fuite constatée.
- qa_governance ne signale aucun dépassement. Horaires arrondis dans le suivi, chronométrage individuel exact, coûts et isolation effective non vérifiables sur dossier.
- qa_synthese confirme les quatre défauts bloquants. L’équipe doit examiner les origines d’installation prises en charge, les déclarations de persistance et la reprise après interruption. À la prochaine qualification, comparer les ressources avant et après essai et revoir les preuves sur le contenu corrigé.
