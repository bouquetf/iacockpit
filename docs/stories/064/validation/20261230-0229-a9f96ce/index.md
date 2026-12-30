# Validation de la story 064 — NO GO

Le 30 décembre 2026, la restauration sur doubles annonce une réussite dans huit cas où la tâche 006 exige un refus. Le test modifie une seule valeur du manifeste puis recalcule la référence pour isoler le contrôle de structure. Une altération du seul manifeste reste détectée. Aucune perte réelle ni défaillance d’authentification n’est démontrée. La [fiche B05](B05.md) décrit le correctif proposé. Garder 006 ouverte et ses assertions intactes.

- Cause stable : recovery.restore.invalid-manifest-types

## Candidat

Audit de la [story 064](../../story.md) entière, après le [cycle 002](../20261230-0129-a9f96ce/index.md), sur la [demande B](../../cycles/003/plan.json). Branche story/064, HEAD, base et base commune `a9f96ce1eb9c588b4b57bbc43f0b67fb801ff3ec`. Aucun changement indexé. Quatre fichiers suivis modifiés, CHANGELOG.md, docs/guides/deploiement-local.md, tools/deploy_local.py et tools/test_deploy_local.py. Sept scripts non suivis à inclure dans la revue et toute livraison ultérieure sous tools, recovery.py, recovery_store.py, recovery_postgres.py, recovery_drill.py, recovery_capture_probe.py, test_recovery.py et test_recovery_contracts.py. Les autres ajouts sont le guide fonctionnel et les pièces de la story. Les guides et le journal proviennent du travail antérieur. Aucune mise à jour fonctionnelle dans cet audit.

Candidat local r25 `0dd820cba1193182ba132638428d03d886e3ab27fe2e7fd82518395304d7a496`. Avant planification corrective, 53 entrées applicatives, 48 de qualité et 13 de suivi concordent avec les empreintes de build/iac064/c3/demande.json. Contrôle séparé des pièces hors empreinte du plan, SHA-256 abrégés du journal 4722e43c, du guide fonctionnel 88792811 et de ci/deployment_runtime.py f0630efa, appelé par recovery_drill.py. Ce dernier est inchangé depuis la base.

## Critères et couverture

Les chemins Python sont relatifs à tools. Voir [choix de conception](../../conception.md), [matrice qualité](../../qualite.md), [stratégie](../../non-fonctionnel.md), [limites et protocole](../../limites.md).

| Critère · tâches | Précondition, action et attendu | Observation et preuve |
|---|---|---|
| CA1 · 001, 004, 006, 007 | Sur installation identifiée avec catalogue stable, capturer un état cohérent daté malgré une écriture SQL. | recovery.py 241–298, recovery_postgres.py 123–153. Verrou SHARE sur neuf tables dont Flyway, deux instantanés et trois lectures du catalogue. Mutation bloquée puis validée sur la source après libération, état initial conservé sur les trois tailles. Manifeste nominal contrôlé par test_recovery_contracts.py 67–86. |
| CA2 · 001 | Stocker en privé hors montages, Jenkins et TEST. Interdire la lecture et la suppression du témoin par TEST. | recovery.py 70–87, recovery_store.py 54–73, test_recovery.py 271–314. Refus des permissions et emplacements inadéquats. recovery_drill.py 99–126 contrôle le témoin après nettoyage. |
| CA3 · 001, 005, 007 | Restaurer A hors réseau, préserver la source et vérifier les données après redémarrage. | recovery_postgres.py 287–327 et recovery_drill.py 60–70,129–155. Comparaison avant et après redémarrage des lignes, séquence et catalogue. Deux projets, une action commune, liens, état, planification et historique contrôlés. |
| CA4 · 001, 005, 006 | Refuser les copies incompatibles ou altérées, conserver A si B échoue. | **Échec B05** dans test_recovery_contracts.py 134–172. Référence inchangée, suppression et substitution refusées. Tests de panne et interruption dans test_recovery.py 391–423,572–603. Reçu de mise en service contrôlé à l’écriture, sans lecteur produit de receipt.json. |
| CA5 · 001, 002, 003, 006 | Vérifier les sources avant remplacement, même lors d’un premier démarrage. | recovery.py 124–238,301–321 et deploy_local.py 146–179. Configuration, paquet, montages et historique vérifiés. Refus sur doubles avant remplacement dans test_deploy_local.py 124–189 et test_recovery.py 467–565,622–668. |

## Exécution et diagnostics

Le coordinateur parent a exécuté les commandes depuis la racine sur Windows x64, CPython 3.13.7. Les [preuves expurgées](../../cycles/003/preuves.json) reprennent par module les nombres de tests, codes, durées et empreintes des rapports. Les 18 empreintes concordent avec les fichiers de build/iac064/c3/0dd820cb…/. Voir le [suivi](../../cycles/003/suivi.md), les reçus [006](../../cycles/003/task-006.md) et [007](../../cycles/003/task-007.md).

| Contrôle, portée et méthode | Code | Erreurs / avertissements | Résultat et preuve |
|---|---|---|---|
| CPython, profil compile-default-warnings-all, `python -B -m build.iac064.c3.compile` | individuel inconnu | 0 / 0 | Compilation en mémoire de 36 puis 43 fichiers tools/*.py, aucune erreur ou alerte dans les rapports complets |
| `python -B tools/validation_summary.py --target a9f96ce --policy errors-v1 --reports build/iac064/c3/reference.json build/iac064/c3/candidate.json` | statut pass, continue | 0 / 0 | Comparaison complète 29303269da05ae4ab8e2e70d8bbcb0b8cfe9842b0a173ab83a4322e3e0350afe dans build/validation/comparisons, aucun diagnostic dans les cinq classes, new, worsened, unchanged, improved et resolved |
| JetBrains, recommandé | inconnu | inconnus, y compris faibles | Non mesuré. Aucun outil de typage ou de lint Python séparé retenu. |
| `python -B -m build.iac064.c3.controls diagnostics` | 1 | 8 sous-tests / sans objet | 18 modules, 234 méthodes dont 233 réussies en 244 719 ms cumulés. Par module, `python -B -m unittest discover -s tools -p <module>.py`. test_recovery 33/33, test_deploy_local 16/16, test_recovery_contracts 11/12. |
| `python -B build/iac064/c3/drill2.py`, appelle tools/recovery_drill.py | 0 | 0 / inconnu | 34 984 ms sur r25. Témoin intact, aucun conteneur ni volume iac064 avant et après. |
| `python -B build/iac064/c3/probe.py`, appelle tools/recovery_capture_probe.py | 0 | 0 / inconnu | 49 739 ms sur r23, trois tailles, inventaires vides avant et après dans les [mesures](../../cycles/003/mesures.json) |
| `python -B -m unittest discover -s tools`, suite finale | non lancée | inconnus | Aucune réservation éligible sur test obligatoire rouge. Les exécutions par module restent diagnostiques. |

Empreintes de comparaison CPython sur a9f96ce, référence `91bb9fcad3ee05fd85339509732b4c14d7fb317bf88ad5b221d4198f9d43c0ef`, candidat `bf95cb682913eb4cdf0ef97216cfe36997bb92296cd8336670e8d966e1593210`. La comparaison et les mesures précèdent la clôture documentaire de 007. Les entrées applicatives sont inchangées de r23 à r25, empreinte `eefe11d5353070e4a11f3a69f38616993197eafcc0c7f14237b8292cf51e0e25`.

### Rapprochement historique

Les [quatre constats de 001](../20261230-0043-a9f96ce/index.md) corrigés en 002 restent couverts sur r25. B01 et B02, inventaire de migrations et contrôle du volume existant, test_recovery.py 467–565,622–668. B03, identité de l’image Compose et de la promotion, lignes 377–389 et test_recovery_contracts.py 225–255. B04, pertes de réponse et ressources incertaines, test_recovery.py 115–258 et recette. Les contrôles du reçu et des champs nominaux demandés en réserve en 002 sont maintenant présents. Les échecs de B05 concernent la lecture après substitution, distincte de l’émission du reçu.

### Conception et langue

- **SOLID.** Le stockage privé et la publication atomique sont séparés du traitement SQL. Les tables et migrations (recovery_postgres.py 19–42) alimentent le contrôle de paquet. Le format reste dispersé entre écriture, lecture et restauration, d’où B05. Trial dans recovery_drill.py 94–123 n’utilise que name et remove de Runtime et n’initialise pas tout le contrat de lancement. Limiter cet usage au nettoyage. Les contextes fresh et restored rendent un identifiant. Les imports de deploy_local vers recovery, recovery_postgres puis recovery_store restent sans cycle. Couplage au client Docker via recovery.pg.docker.
- **DRY.** Le contrôle du nom de volume dans recovery.py 313–317 répète recovery_postgres.py 179–183. Réutiliser volume_exists lors d’une évolution pour éviter une divergence de refus.
- **KISS et YAGNI.** Les contextes bornent les verrous et le cycle de vie des ressources. Les parcours de conservation temporaire et explicite ont chacun un usage et une couverture. Les remarques de maintenance ne bloquent pas.
- Code, tests et commentaires modifiés en anglais, guides en français. Aucune modification du binaire Java, API, client, migration ou pipeline. Gradle, Checkstyle, ESLint et packaging applicatif hors cible. UI non applicable, pas d’écran, navigation, focus, état web, navigateur, dimensions, axe ou parcours à vérifier au pointeur. Le clavier concerne la CLI.

## Exigences non fonctionnelles

Les références renvoient au [référentiel transversal](../../../../specification/exigences-non-fonctionnelles.md). Une capture et un écrivain à la fois, sans préchauffage dédié. PostgreSQL 17.12 sur Docker local 29.9.2, ressources iac064 hors réseau et sans port publié. La recette utilise les migrations SQL du dépôt, un registre Flyway et des références Git synthétiques. Le catalogue et la base partagent un conteneur de test. Aucune bascule, installation personnelle, lecture du dépôt Git par l’application complète ni qualification d’un paquet réel.

| Obligation | Critères · tâches | Attendu, observation et preuve |
|---|---|---|
| NFR-A-001, NFR-A-004, NFR-E-001 | CA1–4 · 001, 005, 006 | CLI au clavier, aide et erreurs textuelles indépendantes des couleurs. recovery.py 324–367 et test_recovery.py 314–325. Les huit refus manquants relèvent de B05. |
| NFR-S-002, NFR-S-004 | CA2–4 · 001, 005, 006, 007 | Diagnostic corrélé sans marqueur privé sur succès et échec de sauvegarde. test_recovery.py 213–258,314–325. Tests du reçu et des échecs de restauration dans test_recovery_contracts.py. Succès indu sur huit mutations, limite de corrélation tardive ci-dessous. |
| NFR-S-006, NFR-C-010 | CA2–4 · 001, 005, 006, 007 | Données synthétiques, accès TEST refusé et témoin indépendant inchangé. Recette et sonde, inventaires dans les preuves. |
| NFR-C-011 | CA2–4 · 001, 005, 006, 007 | Inventaires vides avant et après nettoyage. Réponses perdues à la création du volume puis du conteneur réconciliées. Identité douteuse préservée. La création après le dernier inventaire demande un nettoyage séparé, exécuté dans le harnais. |
| NFR-R-001, NFR-R-002 | CA3–4 · 001, 005, 006 | Publication atomique de la seule référence vérifiée. A récupérée après interruption de B. Même opération refusée sans double effet sur la cible conservée, test_recovery.py 140–159. Une restauration volontaire distincte garde sa propre cible. |
| NFR-R-003 | CA1 · 001, 004, 007 | Verrou opérateur commun et conflit SQL. test_private_generation_and_shared_operator_lock, recovery_drill.py 73–87 et mesures du même écrivain avant et après déblocage. |
| NFR-R-004, NFR-R-005 | CA3–4 · 001, 005, 006, 007 | Interruption, indisponibilité et récupération de A vérifiées. **Échec B05** sur les refus de format, test_recovery_contracts.py 134–172. |
| NFR-Q-001 | Tous · 001–007 | Aucun diagnostic nouveau ou aggravé, comparaison CPython errors-v1. |
| NFR-Q-006, NFR-Q-007 | Tous · 001–007 | Revue de conception ci-dessus, imports sans cycle ni nouvelle dépendance interdite identifiée. |
| NFR-Q-009 | CA1, CA3–5 · 001–007 | Reproductions avant et après dans les reçus de 002. Régression couverte mais encore rouge pour 006. Conserver les assertions jusqu’à preuve de correction. |
| NFR-W-001, NFR-W-002, NFR-W-003, NFR-W-004 | Tous · 001–007 | Exclusions justifiées, obligations rattachées aux critères et à la demande B. Aucune nouvelle exigence de performance ou de configuration personnalisée. |
| NFR-W-005, NFR-W-007, NFR-W-008 | Tous · 001–007 | Reçus ciblés et réemploi des mesures sur entrées identiques. Modules complets en diagnostic, validation finale indisponible sur échec obligatoire. |
| NFR-W-009 | CA2 · 001 | Le chemin du reçu de déploiement est déjà affiché à la base dans deploy_local.py. Point de suivi dans les [limites de 002](../../cycles/002/limites.md). |

Les autres exigences graphiques, de formulaire et de navigateur sont hors cible. Aucune modification des droits serveur ou par projet, de la passerelle, de l’ordonnancement du cluster, de la promotion ou de la conservation des rapports CI.

### Mesures et supervision humaine

Sur 100, 10 000 puis 100 000 événements, l’écriture attend 2,412, 2,617 et 2,992 s jusqu’au retour de la ligne. Au dernier point, verrou encadré entre 3,104 et 3,345 s, capture de 10,724 s et mémoire échantillonnée de la source de 117,9 à 187,1 Mio. Un essai par taille, catalogue de 10 Kio, un processeur, 1 Gio et 128 processus par conteneur, sans mesure du client ni de la cible. Aucun seuil produit. Quatre instantanés trient et agrègent neuf tables, dont deux instantanés sous verrou. Surveiller attente des écritures, espace temporaire et mémoire avec de longues lignes et un gros catalogue.

- Maintenir la configuration standard sur 8080, conserver les copies en clair sur support chiffré de confiance et suspendre les écritures externes du catalogue. Trois lectures peuvent manquer un changement transitoire.
- La réponse perdue suivie d’une création visible après le dernier contrôle ne produit pas nécessairement **Cleanup unconfirmed**. Le harnais a vérifié la réconciliation ciblée, y compris après indisponibilité simulée. La CLI annonce l’opération dès le départ. Le reçu failed de deploy_local.py 146–148,173–185 n’expose pas le nom généré par fresh pour une tentative tardive. Conserver toute ressource incertaine. Améliorations possibles, tracer l’opération dès la création et étendre les tests de marqueur au reçu et à la restauration réussie.
- qa_regression relève que recovery.py 130–189 compare l’URL JDBC sans vérifier une redéfinition de l’hôte db par ExtraHosts. Une configuration personnalisée pourrait désigner une autre base. Aucun tel réglage dans compose.yaml ni dans la surcharge produite par deploy_local.py 116–131. Hors configuration standard et sans incident démontré sur la cible, examiner séparément cette hypothèse sur doubles avant de prendre en charge ces variantes. B01 concernait l’inventaire du paquet et des migrations.

## Avis indépendants

Le [registre](../../cycles/003/missions.json) a été contrôlé par `python -B tools/workflow.py --missions docs/stories/064/cycles/003/missions.json` avant chaque délégation et avant verdict. Contextes vierges distincts avec instructions des TOML. Les agents d’audit ont lu les sources, les diffs et les rapports sans exécuter les suites. Les horaires du [suivi](../../cycles/003/suivi.md) sont arrondis. Aucun coût ni modèle précis exposé.

- Vague 1, vers 02h16–02h18. qa_perimetre confirme le périmètre et relève les trois pièces hors gel. qa_metier constate l’écart CA4.
- Vague 2, vers 02h18–02h22. qa_regression, qa_architecture, qa_robustesse et qa_securite confirment B05. qa_performance vérifie les mesures exploratoires. Les points de supervision ci-dessus reprennent leurs réserves.
- Vague 3, vers 02h22–02h24. qa_couverture confirme les cinq lignes de la matrice. Les doubles neutralisent les ACL, le verrou SQL et certaines étapes de déploiement. La recette complète les contrôles de séparation et de concurrence. Aucun test ignoré ni dépendance entre méthodes repérés. Pour B05 conserver les huit mutations et vérifier aussi les champs obligatoires absents avec référence recalculée. Trois diagnostics ne sont contrôlés que par leur préfixe. L’essai réel de dérive du catalogue reste exploratoire.
- Vague 4, vers 02h24–02h27. qa_statique valide la comparaison CPython. qa_execution confirme la fraîcheur des 18 rapports, sans module vide ni test ignoré signalé. qa_nonfunctional confirme les mesures, l’échec des refus CA4 et la réserve de traçabilité en cas de création tardive. Aide CLI déjà relevée au [reçu 001](../../cycles/001/task-001.md), sans nouveau relevé r25.
- Vague 5 sans objet en audit. Les profils de navigation et d’accessibilité web sont exclus pour les motifs ci-dessus.
- Vague 6, vers 02h27–02h28. qa_trace rapproche les 17 obligations produit, les règles de validation et les deux cycles précédents. B05 est distinct de B01 à B04. Les copies figées de qualite.md et non-fonctionnel.md gardent des liens relatifs cassés après déplacement. Cet index renvoie aux originaux de la story.
- qa_governance confirme la séparation auteurs, relecteurs et contrôleurs, la reprise unique de 006 et la demande B distincte. La différence d’arrondi des horaires de a6b et a7 est expliquée au suivi. Les horodatages des fichiers corroborent la succession des écritures. Aucun dépassement de mandat identifié. Isolation effective et appels externes non attestables par le seul registre.
- Vers 02h28–02h29, qa_synthese recommande NO GO pour B05. Après vérification des rapports, des entrées et du registre, la coordination confirme ce verdict. Revalider R4, R5 et Q9 puis la suite finale sur un candidat admissible. Aucun blocage externe.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B05](B05.md) | P1 | À corriger | fix_backend | Aucune | Refuser un manifeste de restauration mal typé avant création de cible |

## Planification corrective

De 02h29 à 02h31, qa_planification a créé uniquement **008** pour B05. Aucun réemploi ni prérequis, aucun exemple HTTP applicable. Première correction disponible sur mandat, 008 par fix_backend puis qa_robustesse. La tâche de tests 006 conserve son prompt et reste ouverte jusqu’à sa propre validation après correction. La tâche 007 demeure clôturée. Les deux empreintes du plan sont conservées.

Contrôle initial, B05 sans tâche et prochain numéro 008. Après rédaction, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/064/validation/20261230-0229-a9f96ce/index.md --strict` donne B05 vers 008, ordre 008, prochain numéro 009, code 0. `python -B tools/workflow.py --story 064` donne le code 0 avec mention du format historique. Rapprochement NFR manuel ci-dessus. Registre valide et 34 liens vérifiés dans la fiche, l’index et le prompt. Les seuls écrits de cette validation sont le registre, le suivi, la copie expurgée des preuves du parent, ce dossier et 008. Aucun défaut déclaré résolu par cette conversion.

Reprise sur mandat explicite uniquement, `$validation-workflow-fr story 064 avec corrections fiche docs/stories/064/validation/20261230-0229-a9f96ce/B05.md`. Aucune correction, nouvelle boucle, publication ou livraison dans cette passe.
