# Story 070, validation UI du cycle 001 — NO GO

La décision rejette deux pointes master valides et accepte deux branches périmées avant synchronisation. La reprise après perte d’agent échoue au contrôle de durée. Le paquet exact, la conservation de TEST et les parcours obligatoires ne sont pas démontrés. Verdict confirmé par qa_synthese et par la coordination. Aucun correctif, commit, changement de branche, publication ou déploiement.

- Cause stable : ci.agent.expiry
- Cause stable : ci.jenkins.reason
- Cause stable : ci.master.target
- Cause stable : ci.promotion.stale
- Cause stable : ci.qualification.incomplete
- Cause stable : ci.guides.routing

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P1 | à corriger | story_realisation | Aucune fiche | Mesurer le délai de reprise après perte d’agent |
| [B02](B02.md) | P1 | à corriger | story_realisation | Aucune fiche | Afficher le motif de l’arrêt dans Jenkins |
| [B03](B03.md) | P1 | à corriger | story_realisation | [B01](B01.md), [B02](B02.md) | Qualifier master sans autociblage |
| [B04](B04.md) | P1 | à corriger | story_realisation | [B01](B01.md), [B02](B02.md) | Contrôler la fraîcheur lors de la décision |
| [B05](B05.md) | P1 | à confirmer | story_realisation | [B01](B01.md), [B02](B02.md) | Distinguer qualification et succès sans reçu |
| [M01](M01.md) | P1 | à confirmer | story_realisation | [B01](B01.md), [B02](B02.md) | Vérifier le nettoyage TEST en panne de synchronisation |
| [B06](B06.md) | P1 | contrôle bloqué | story_realisation | [B03](B03.md), [B04](B04.md), [B05](B05.md), [M01](M01.md) | Qualifier les deux jobs et leur paquet exact |
| [B07](B07.md) | P1 | à corriger | story_realisation | [B03](B03.md), [B04](B04.md), [B05](B05.md), [M01](M01.md) | Aligner les guides sur les deux jobs |

B05 concerne exclusivement le mode qualifiant. La construction historique sans --browser est prévue par ci/README.md:200,216. M01 demande une caractérisation. Ces deux risques ne fondent pas seuls la décision. Les fiches confiées à story_realisation couvrent le fonctionnement de la CI Python et Jenkins, sans modification de l’application ni de ses dépendances.

## Périmètre et méthode

Story 070 entière, variante UI, audit sans correction le 28 décembre 2026 sur story/070. Base explicite, base commune et HEAD 9a7b13e6b45c4e80c31c3ef6788a1855d1164934. Aucun commit intermédiaire, index Git vide. Diff local de 17 fichiers suivis (+688 / −223), complété par ci/sync.py et ci/test_sync.py non suivis à préserver, pièces de conception, prompts et cycle. Aucune modification du produit Java, React, OpenAPI ou PostgreSQL. Pas d’édition précédente. L’audit ne qualifie aucun commit de livraison.

Sources de décision dans docs/stories/070/{story.md,conception.md,qualite.md,non-fonctionnel.md}, cycles/001/{plan.json,suivi.md,task-001.md,task-002.md}, docs/specification/{ci-cd-locale.md,exigences-non-fonctionnelles.md}. Le plan du cycle est l’instantané initial. Le reçu de 001 et le prompt terminé attestent sa clôture. Les tâches 002 à 004 restent ouvertes.

## Critères et observations

| Critère | Tâches | Attendu et scénario contraire | Observation et preuve |
|---|---|---|---|
| C1 | 002, 004 | Deux jobs de confiance réappliqués, ignorer le Jenkinsfile versionné | Partiel. ci/jenkins/init.groovy:109–135 et ci/test_cluster.py:202–318, réapplication et désactivation. Le témoin de ci/test_ci.py:761–766 reste hors commit. Vérifier celui de ci/test_build.py:72 dans les deux parcours. |
| C2 | 001, 002, 004 | Synchroniser deux branches et master, refuser origine, rôle ou SHA invalides avant node | Partiel. ci/registry.py:159–178, ci/test_sync.py:49–68 et ci/test_cluster.py:396–430. Autorisation hôte en lecture seule, validée à l’admission et après verrou. Caractériser la coupure avant marqueur Admitted et la reprise avec verrou Git résiduel. |
| C3 | 001–004 | Dédupliquer, revalider si cible seule change, borner concurrence et relance | Échec. Suite 002b, ci/test_ci.py:754. Le test de cible seule simule le client Jenkins. La décision sur une pointe ancienne doit être refusée. |
| C4 | 002–004 | Étapes réelles, qualification ou motif précis en conflit et en échec | Échec. ci/broker.py:226–251 distingue les motifs côté hôte, ci/jenkins/Jenkinsfile:59–81 rend un statut générique. Plan complet bloqué. |
| C5 | 003, 004 | Vérifier les preuves et rejeter leurs substitutions, garder TEST saine | Incomplet. Jenkinsfile:87–96 peut finir verified sans reçu. ci/promotion.py:59 exige qualified. Aucun passage indu en TEST établi. Nettoyage à éprouver en panne de synchronisation. |
| C6 | 003, 004 | Qualifier le SHA intégré sans autociblage et obtenir sa propre archive | Échec. ci/registry.py:176 enregistre la cible vide, ci/promotion.py:93 demande target_tip sans référence, ci/source.py:71–78,109 retourne master. Aucun paquet du SHA intégré vérifié. |
| Documentation | 004 | Déclenchement, relance et contrôle des deux SHA | Échec. ci/README.md:35,154 et docs/guides/workflow.md:245 conservent les anciens parcours. |

## Obligations non fonctionnelles

| Identifiant | Critère / tâche | Attendu | Observation et preuve |
|---|---|---|---|
| NFR-C-002 | C1–3 / 002,004 | Une exécution par branche | Sur métadonnées, séparation de 217 ms entre deux A (build/070/002b/full.log:690), puis 56 ms calculées sur main en perte d’agent (lignes 83–85, fin à fiabiliser). |
| NFR-C-003 | C1–3 / 002,004 | Pic global ≤ 2 | Pic de deux, chevauchements A/B de 4 037 ms et master/A de 3 877 ms (même journal, ligne 690). Qualification complète à faire. |
| NFR-C-006 | C2–6 / 001–004 | Lier dépôt, rôles, SHA, parents, cible, tentative, version, build et archive | Refus de master dans tips. Le paquet intégré et ses parents ne sont pas prouvés. |
| NFR-C-007 | C2–6 / 001–004 | Bloquer omission, péremption, substitution | Reçu vérifié en aval, fraîcheur à corriger. Aucune preuve bout en bout avec TEST. |
| NFR-C-008 | C4–5 / 002–004 | Diagnostic expurgé relisible hors ligne, aucun secret témoin | ci/test_ci.py:737–754 et console partielle. Motif imprécis, inventaire des archives non vérifié. |
| NFR-C-010 | C1–6 / 001–004 | Aucune lecture croisée, réseaux et volumes isolés | Piles de métadonnées synthétiques seulement. Rapprocher données et ressources des deux paquets. |
| NFR-C-011 | C1–6 / 001–004 | Aucun résidu | build/070/002b/resources.txt et reçu 002, zéro correspondance parmi huit projets, y compris arrêtés selon coordination. Reprise TEST non vérifiée. |
| NFR-Q-001 et NFR-Q-007 | C4 / 004 | Compilation, typage, lint, frontières de modules | ci/runner/step.sh:33–35 attend verifyModules et contrôles Java et web, rapports exacts manquants. Pas de nouvelle frontière métier. |
| NFR-Q-006 | C1–6 / 001–004 | Revue de conception | Effectuée ci-dessous. |
| NFR-Q-009 | C2–6 / 001–004 | Régression de chaque correction | Reçus 001 et 002, reproductions avant correction, suite après reprise rouge. Nouvelles corrections hors audit. |

C1, C4, C5 et C9 du référentiel CI sont recommandés. Détection sous 60 s, durée de 30 min, 4 CPU, 8 Gio RAM, 10 Gio temporaires et lisibilité à 80/120 colonnes non mesurés. Deux annonces Git, fetch et fsck par scan, jusqu’à 64 admissions séquentielles, recherche potentiellement proportionnelle au produit des tentatives par l’historique (ci/sync.py:38–71 et ci/client.py:133–169). Suivre durée p95 et maximum, mémoire, taille de file et âge des tentatives inconnues. Aucun dépassement déduit. C12 et C13 hors exigences d’après la spécification CI. Les budgets applicables au paquet restent exigés.

## Conception et reprise

SRP et DIP, la vérification Git en transaction dans ci/registry.py:16–41 pourrait partager la lecture des objets de ci/sync.py:62–66. OCP, ISP et YAGNI, les rôles utilisent un pipeline commun et une interface approved limitée, sans besoin d’abstraction supplémentaire. Substitution et DRY, la règle de cible vide diverge entre admission et promotion. KISS, le statut terminal sans reçu entretient l’ambiguïté. Redondance hôte et contrôleur justifiée par les frontières de confiance. Marqueur Admitted et attribution atomique limitent le rejeu, la panne entre les deux reste à caractériser.

Revue simulée de compatibilité, un ancien build v5 terminé sans marqueur peut rester unknown après migration (ci/client.py:141–169). Les archives complètes conservent le job historique (ci/evidence.py:483–488,699–702). Un dossier 027 interrompu sans manifeste risque un refus de reprise (ci/broker.py:319–331). Respecter le prérequis de conception de vider ou rapprocher la file avant migration et préserver l’ancienne configuration. La bascule permanente et sa restauration relèvent de #071. Ne pas supprimer un verrou Git sans vérifier l’absence de propriétaire.

## Contrôles et diagnostics

Révision et état local ci-dessus pour chaque ligne, sauf mention historique. Commandes à la racine du worktree 070. Politique errors-v1 du cycle. Les compteurs inconnus ne valent pas zéro.

| Outil, profil et portée | Commande ou méthode | Code | Erreurs / avertissements | Preuve et portée du résultat |
|---|---|---|---|---|
| iaflow 0.4.0 | doctor, capabilities, plan test | Plan test résolu | 18 extensions locales modifiées, 0 absente | Liaison validation-workflow-fr active. Installation du hook déjà vérifiée par le parent après refus chmod du bac à sable. |
| Git, workflow | git diff --check HEAD et python -B tools/workflow.py --story 070 | 0 chacun | 0 / 0, un avis informatif | 26 skills, 40 profils, ancienne story sans mapping automatique, revue manuelle. |
| Python 3.13.7 | compile sur 13 fichiers, JSON ×2, PyYAML 6.0.3 ×1, 30 plugins distincts épinglés | 0 | 0 / 0 | build/070/v701/stat.txt partiel et reçu v7020. Recherche de langue sans écart. Ruff et mypy absents, aucun typage Python revendiqué. |
| Groovy 4.0.33, Gradle 9.9.4, Temurin 25.0.5.1 | Parseur sur init et deux variantes substituées du Jenkinsfile | 0 | 0 / 0 | Reçu v7020. Groovy 3.0.24 incompatible avec ce JDK. Modèle brut invalide avant substitutions prévues init.groovy:124–127. Syntaxe seulement, hors CPS. |
| Python, nouvelle exécution | python -B -m unittest ci.test_broker ci.test_deployment ci.test_deployment_runtime ci.test_build.BatchTests ci.test_build.ModuleReportTests | 0 | 0 échec, 0 ignoré / inconnu | build/070/v701/execUnits.txt, 115/115 en 69,745 s. Runtime simulé. |
| Python, dépôt Git synthétique réel | python -B -, fixture SyncTest, submit et reconcile simulés, scan, tips, avancée de master, tips puis nouveau scan | 1 | 4 écarts / inconnu | build/070/v701/execTips.txt, 12 observations. Deux refus de master courant et deux acceptations de branches périmées avant scan. Après scan, anciennes branches rejetées. Aucun déploiement. |
| Jenkins jetable du cycle, empreintes rapprochées | python -B -m unittest ci.test_sync ci.test_ci ci.test_cluster | 1 | 1 échec / inconnu | build/070/002b/full.log, 53/54 en 292,608 s, test_agent_loss_expiry_and_linked_retry. Fenêtre [15000,25000[ ms, résultat 14684. Trois ABORTED. Origine de la différence non établie. |
| Java 25, Checkstyle 10.26.1, TypeScript, ESLint | ci/runner/step.sh quick, java, web, contract, build, package | non lancé | inconnus | Manquent rapports du paquet exact, comparaison --policy errors-v1 indisponible. Aucun ancien rapport considéré équivalent. |
| JetBrains Project_Default | inspection facultative | non lancée | inconnus, faibles compris | Pas de couverture établie sur ces octets, sans blocage propre. |

La suite 001 (46/46) et les premières suites 002 (53/53 et 115/115) portent sur un autre état. Vérification des SHA-256 avant audit avec build/070/002/sha256.txt et build/070/002b/after.txt pour les modifications de 002. Les données de 002b sont des preuves locales de tâche, non une qualification finale. Voir cycles/001/v701/before.txt pour les 19 empreintes du périmètre CI.

Plan local build/070/v701/plan7.log puis plan8.log, révision 8, candidat 54f05bb14a079e1184fa13d5eba7413328549c1b5c34fe8054ab5ec145509006. Avis indépendant défavorable, targeted vide, final_ready false, aucun action=start. Conformément à docs/guides/validation-locale.md, ne pas lancer la suite complète, le packaging ni la qualification avant levée des causes. Preuves externes runtime, inspection et publication absentes dans le plan. Publication désigne une preuve documentaire. Aucun envoi requis. Pas de nouvelle comparaison antérieure à reprendre ni jeton d’attente.

## UI demandée

| Écran et état | Navigateur, dimensions, saisie et étapes | Attendu | Observé et gravité | Source |
|---|---|---|---|---|
| Jenkins, historique, succès, refus, sonde, conflit | Chromium prévu, clavier et pointeur, ouvrir les deux jobs, build, paramètres, graphe et console, retour et lien direct | Identifier branche, deux SHA, tentative, phases et motif en texte | Bloqué, aucun Jenkins isolé encore actif. Motif générique confirmé à la lecture, majeur C4. Retour et lisibilité exploratoires. | Story C4–5 et qualite.md:10, Jenkinsfile:59–81 |
| Paquet, projets et actions, création, édition et reprise | Chromium Playwright 1.66.1 prévu, clavier et pointeur 1280 et 390 px, choisir A, annuler puis accepter le passage vers B, enregistrer, actualiser et resélectionner, provoquer erreur puis réessayer | Brouillon conservé puis écarté explicitement, données isolées et persistantes, pas de double écriture | Bloqué par absence du paquet exact. Aucune conclusion sur la restauration de sélection. | qualite.md:14–16 et ci/runner/release.test.ts:5–30 |
| Paquet, liste vide simulée et écrans avec stockage | Chromium prévu, 320 px et 640 px échelle 2, Tab et Maj+Tab, activation et sortie, refus et alerte | Focus visible et restitué, noms et erreurs accessibles, aucune violation axe | Bloqué. Aucun rapport lié aux 48 cas et 15 audits attendus, incomplets inconnus. Aucun écart WCAG constaté ou exclu. | non-fonctionnel.md et ci/runner/browser.py:13–74,111–144 |

Les parcours et audits du paquet exact sont obligatoires pour C4–C5, sans reconstruction locale. Aucun results.json, rapport HTML ou trace de ce paquet disponible. Examiner chaque audit incomplet à la reprise. Zoom natif à 200 %, contraste manuel et lecteur d’écran exploratoires en l’absence de changement React. Aucune certification WCAG.

## Avis indépendants

- qa_trace confirme la concordance des 19 empreintes CI et des journaux full.log et execTips.txt avec demande8.json. NO GO. Sept NFR-C obligatoires couverts par la matrice, contrôles Q001/007 et Q009 ouverts. Un seul cycle, pas d’index antérieur. Délai inchangé, autociblage et péremption confirmés entre demandes 7 et 8. La tâche 001 contribue à C3.
- qa_governance confirme les trois registres, 35 empreintes avant conversion, séparation des auteurs et relecteurs, absence de dépassement établi. Les reçus historiques agrègent les horaires par tâche, coûts et isolation effective non vérifiables. Les lignes v7015 et v7016 du reçu local ont été séparées. La reprise unique de 002 est consommée dans ce cycle.
- Limite de reproductibilité, la sonde a été transmise sur entrée standard, sans conservation de son texte intégral. Pour reproduire, utiliser ci.test_sync.SyncTest.setUp puis Config.read et Registry sur sa fixture, neutraliser Registry.reconcile et simuler Jenkins.submit avec queued. Appeler scan, évaluer promotion.tips sur chacune des trois lignes, avancer uniquement la pointe publiée via advance, réévaluer les trois lignes avant scan puis les six après scan, terminer par doCleanups. Attendre douze décisions concordantes, dont le rejet immédiat des trois anciennes pointes après déplacement. Aucun appel réseau réel.

## Suite et supervision

Voir [registre](../../cycles/001/v701/missions.json) et [reçu](../../cycles/001/v701/recu.md). Soumettre à revue humaine la chronologie de perte d’agent, la séparation entre construction et qualification ainsi que la reprise de nettoyage TEST. Suivre les motifs, intervalles, refus de péremption, inventaires et archives expurgées. Aucun nouveau cycle engagé. Exemple de reprise ciblée sur mandat ultérieur uniquement, `$validation-workflow-fr story 070 UI avec corrections fiche docs/stories/070/validation/2026-12-28-1628-9a7b13e/B01.md`.

## Conversion des constats en tâches

Huit fiches P1. Trois prompts réemployés, aucune création, aucun exemple HTTP requis car le contrat métier ne change pas. Le prochain numéro libre 005 n'est pas attribué. Les références aux tâches restent numériques.

| Tâche | Constats | Après | Relecture | Situation |
|---|---|---|---|---|
| 002 | B01 B02 | 001 terminée | qa_robustesse | Seule disponible dans le graphe. Reprise consommée pour ce cycle. |
| 003 | B03 B04 B05 M01 | 002 | qa_securite | Bloquée par 002 |
| 004 | B06 B07 | 003 | qa_execution | Bloquée par 003 et prérequis du plan pour la finale |

Chaque tâche conserve story_realisation, profil des travaux CI hors spécialités fix_ compatible avec le contrôle d'attribution de cycle.py:34–38. Les prescriptions initiales sont conservées sous [002](../../cycles/001/v701/initial-002.txt), [003](../../cycles/001/v701/initial-003.txt) et [004](../../cycles/001/v701/initial-004.txt). Les empreintes de ces copies correspondent au plan 001. Les prompts en attente ont été complétés avec les identifiants, les relecteurs, les signatures, les oracles et la documentation.

À la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/070/validation/2026-12-28-1628-9a7b13e/index.md --strict` et `python -B tools/workflow.py --story 070` donnent le code 0. Contrôle de l'inventaire en lecture seule, dépendances, profils et liens vérifiés. L'avis de rapprochement NFR manuel est traité par la matrice. L'index et les prompts sont les seuls livrables de planification, sans effet sur les sources, les tests, le plan initial, la tâche terminée ou le verdict.
