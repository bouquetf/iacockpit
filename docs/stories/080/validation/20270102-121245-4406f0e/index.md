# Story 080 — NO GO

Le 2 janvier 2027, une sonde en mémoire montre que le lanceur appelle l’agent malgré une décision humaine devenue pendante pendant la dernière vérification de la dépendance Git. Le critère CA2 échoue. Aucun agent réel n’a reçu cette mission de test. Le parent signale une demande d’arrêt par STOP, sans lancement des stories surveillées. Vérifier l’arrêt effectif avant toute remise en service.

- Cause stable : resume.handoff.stale-dashboard
- Cible : [story 080](../../story.md) complète, [tâche 001](../../story/task-001-done.md), cycle 001, première validation, audit seul.
- Racine : `.`, branche `story/080-automatic-resumption`.
- Base demandée, base commune et HEAD : `4406f0edffcdc851df7b02df3bf63981b093ad1e`. Candidat local non commité. Politique [errors-v1](../../cycles/001/plan.json).
- Sources : [conception](../../conception.md), [qualité](../../qualite.md), [référentiel transversal](../../../../specification/exigences-non-fonctionnelles.md), [guide du coordinateur](../../../../guides/reprise-stories.md).

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P0 | À corriger | story_realisation | Aucune | Relire IAFlow après les lectures Git avant la remise à l’agent. |

Relecture indépendante par `qa_securite`. Le mécanisme est un outil Python local, hors passerelle. Le profil généraliste `story_realisation` convient au travail prévu et au planificateur du dépôt. Aucune correction engagée.

## Diff et preuves

Depuis la racine, `git status --short --untracked-files=all`, `git diff --cached`, `git diff`, `git merge-base 4406f0edffcdc851df7b02df3bf63981b093ad1e HEAD` et `git diff 4406f0edffcdc851df7b02df3bf63981b093ad1e` aboutissent (0). Index Git vide. Seul le plan d’implémentation est modifié parmi les fichiers suivis. Nouveaux fichiers lus hors Git dans le guide, la story, son cycle et les quatre modules ci-dessous. Aucun changement étranger détecté. Aucun historique de validation pour cette story.

| Fichier sous tools/ | SHA-256 du candidat |
|---|---|
| resume_story.py | B9F09990A0C323EC6D398721C2DE1E8CFA4B11987D3B22D24A89FEC67E56527F |
| resume_worker.py | 5C088BA7F765610EE77EB47F8F8DE903C11BF78C8F39F69C1C15123E2949FF5C |
| test_resume_story.py | 806815C860118500030F1863B0AB4574E3713781DD871B49B25D5EE463BDACEE |
| test_resume_worker.py | ED64DEFE03520B03E125CA1EE3057E275EF97CB0085DCAB1606710C685895489 |

## Critères et couverture

Les lignes de tests renvoient à `tools/test_resume_story.py` (S) et `tools/test_resume_worker.py` (W). Le [reçu du cycle](../../cycles/001/task-001.md) et le [suivi](../../cycles/001/suivi.md) portent la suite et l’essai sur dépôt jetable.

| Critère, tâche 001 | Attendu et risque | Observation et preuve |
|---|---|---|
| CA1 | Chaque attente reste indépendante des blocages voisins. | Vérifié. S 87–98, 343–349 et W 90–110 isolent attente externe, décision et panne Git. Boucle à 300 s après passage dans resume_worker.py 120–129. Sur le poste, deux attentes signalées par le parent. |
| CA2 | Seule une preuve courante autorise la remise, sans décision ni session arrêtée. | Échec. S 112–186, 223–259, 328–342 et W 114–129 refusent les écarts déjà présents au début des lectures. B01 montre une décision apparue pendant le dernier appel Git. |
| CA3 | Réservation unique et persistante avant remise, y compris après interruption. | Vérifié sur les cas prévus. S 197–222, 260–287 et W 130–160. Deux processus donnent une seule réservation acquise. Deux passages avec SQLite donnent une remise. Révocation et arrêt laissent une réservation à rapprocher. |
| CA4 | Restituer l’issue, conserver le mandat, sans commande issue du cockpit. | W 35–97 et 130–160, resume_worker.py 41–70. Portée structurée, directives locales, résultat borné, refus des doublons, aucun droit de livraison accordé. L’agent est simulé. Le lancement indu de B01 compromet le respect du mandat avant exécution. |

## Matrice non fonctionnelle

| Exigence, tâche 001 | Critère et résultat attendu | Observation et preuve |
|---|---|---|
| NFR-S-001 | CA2, refuser une décision en cours | Échec B01 malgré les refus préalables de S 112–148. |
| NFR-S-002 | CA4, aucune donnée privée dans les comptes rendus | S 64–86, 197–206 et W 29–34, 130–148 vérifient marqueur et absence de jeton dans le statut. Le jeton de claim est réservé au demandeur local. |
| NFR-S-004 | CA3–4, relier réservation, contexte et issue | SQLite conserve règle, preuve et dates, resume_story.py 209–222, 272–281. S 270–287 empêche la réécriture. |
| NFR-S-006 | CA1–4, isoler les essais | Doubles, données fictives et dossiers temporaires au cycle, sonde B01 entièrement en mémoire, aucun accès privé par m7. |
| NFR-R-001 | CA3, état cohérent après interruption | S 197–222 vérifie interruption, base vide et corruption. |
| NFR-R-002 | CA3, un effet après rejeu | W 130–148 constate un appel sur deux passages. |
| NFR-R-003 | CA3, refuser un concurrent | S 260–269, un seul état claimed entre deux processus. |
| NFR-R-004 | CA1, motif visible et poursuite des autres attentes | S 343–349 et W 60–69, délai dépassé et motif de rapprochement. |
| NFR-R-005 | CA3, reprendre sans relancer à tort | S 197–215 et W 149–160, réservation toujours visible après nouvel examen. |
| NFR-Q-001 | CA1–4, aucune erreur nouvelle | Quatre fichiers ajoutés compilés, zéro diagnostic. Aucun lint ou typage Python configuré identifié. |
| NFR-Q-006 | CA1–4, examiner la conception | Revue ci-dessous. La fenêtre de décision B01 exige une correction. |
| NFR-Q-009 | CA2–4, couvrir les corrections | Portée, arrêt et résultat contradictoire couverts par W 35–97 et S 223–259. Prévoir la régression B01 avec la correction. |
| NFR-C-006 | CA2, lier la preuve au candidat exact | SHA de master vérifié par S 312–342. Empreintes locales ci-dessus. Aucune qualification de paquet revendiquée. |
| NFR-C-007 | CA2, bloquer une preuve devenue incohérente | Échec B01 sur la reprise locale. Aucun chemin de promotion CI modifié. |
| NFR-W-001 | CA1–4, borner les contrôles au diff | Outillage Python seul, exclusions motivées ci-dessous. |

## Revue de conception et diagnostics

**SOLID.** Le lanceur gère cadence et remise, le module de réservation décide et persiste. Les deux modes d’attente partagent un contrat de preuve, avec une branche spécialisée pour la dépendance 075. Les doubles de lecture et d’exécution remplacent les adaptateurs sans hiérarchie. Les consommateurs utilisent inspect, handoff_scope et finish. Les lectures Git au sein de la décision allongent la validité supposée de l’instantané IAFlow (B01).

**DRY.** CLI et lanceur réutilisent evidence et la politique. Les contrôles de format au passage du jeton protègent la frontière locale. **KISS.** Transaction unique avant remise, contrôle de sortie structuré. Séparer la vérification IAFlow de la lecture Git permettrait un dernier contrôle local sans nouvelle attente réseau. **YAGNI.** Pas de nouvelle bibliothèque ni de service additionnel.

| Outil, état local ci-dessus | Méthode à la racine et périmètre | Code | Erreurs / avertissements | Preuve et portée |
|---|---|---|---|---|
| IAFlow 0.10.0 | iaflow doctor, iaflow capabilities, iaflow plan test | 0 | 0 manquant / 21 extensions locales modifiées | Liaison validation-workflow-fr active. |
| Git | git diff --check | 0 | 0 / 0 | Fichier suivi. Nouveaux fichiers examinés séparément. |
| Python 3.13.7 | python -B - avec compile en mémoire et warnings.simplefilter("always") sur tools/*resume*.py | 0 | 0 / 0 | Quatre nouveaux modules, absents de la base. Code, commentaires et tests en anglais. Aucun rapport comparatif Java ou web pertinent. |
| Python 3.13.7 | python -B tools/workflow.py --story 080 et --missions docs/stories/080/cycles/001/missions.json séparément | 0 | 0 / 0 | 15 exigences, 15 missions, 27 skills et 42 profils vérifiés. Liens locaux de sept documents contrôlés en Python, code 0. |
| unittest 3.13.7 | Avec `$env:PYTHONPATH=(Resolve-Path tools).Path`, `python -B -m unittest tools.test_resume_story tools.test_resume_worker tools.test_workflow` | 0 | 0 échec / avertissements inconnus | Reçu réutilisé, 41 tests en 1,181 s sur l’hôte, dont 22 de réservation, 11 du lanceur et 8 du workflow. |
| Python 3.13.7 | Sonde B01 via python -B - avec doubles en mémoire | 0 | 1 défaut métier / avertissements inconnus | Une remise dans chacun des deux cas, contre zéro attendu avec décision. Le code de sortie indique la fin de la mesure. |
| IntelliJ Project Default | Inspection recommandée sous errors-v1 | Non exécutée | Inconnu / inconnu, y compris faibles | Aucun export de cette racine et de cet état utilisé. |

**UI et autres exclusions.** Aucune interface, API applicative, donnée affichée, migration, passerelle, infrastructure de qualification ou image modifiée. Les revues navigation et accessibilité, les dimensions, le clavier, axe, Playwright, Java 25, Gradle, Checkstyle, npm, la construction d’un paquet et Jenkins sont hors cible. Aucune mesure de charge requise. Chaque agent peut retarder le suivant d’une heure, puis la pause dure cinq minutes. Suivre la fraîcheur de status.json et les réservations incertaines. Aucun seuil de performance ajouté.

## Avis et décision

Le coordinateur a réservé les autres créneaux. m7 a réalisé les passes périmètre, métier, régression, architecture, robustesse, sécurité, performance, couverture, statique, exécution, non fonctionnel et synthèse séquentiellement, sans sous-délégation. La passe de correction est exclue. Les avis indépendants suivants ont été reçus dans des contextes distincts.

- **qa_trace m13** confirme le lien entre le plan, la tâche, les quatre empreintes et le reçu des 41 tests. Premier cycle, aucune dérive identifiée. L’essai IAFlow avec agent simulé et les deux attentes du poste ne prouvent aucun démarrage réel.
- **qa_governance m14** confirme les déclarations, les séparations m4 → m5/m6, m8 → m9, m11 → m12/m13 et l’indépendance de m7. Un cycle et une reprise ciblée. À la suite de son avis, le parent a complété le reçu avec l’ordre des écritures, le lancement à 12 h 09, STOP à 12 h 12 et les empreintes. Horaires précis des auteurs et coûts individuels inconnus. Aucune vérification privée du processus, du réseau ou du quota par m7.
- **Synthèse m7** maintient le NO GO. B01 complète la couverture examinée par m13. Le contrôle demandé à l’agent après lancement arrive trop tard pour empêcher sa sollicitation. La reprise reste à suspendre jusqu’à correction autorisée, nouvelle validation et vérification humaine du périmètre et des réservations.

## Planification et contrôle final

Passe qa_planification réalisée localement par m7. B01 → tâche 002 créée, priorité P0, seule disponible, sans dépendance, sans réemploi. Tâche 001 terminée conservée. Aucun blocage externe à la préparation de la correction. La tâche 002 reste en attente.

Depuis la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/080/validation/20270102-121245-4406f0e/index.md` a proposé 002. Après création, la même commande avec `--strict` donne le code 0, B01 → 002, ordre 002, prochain numéro 003. Les contrôles workflow de la story et des missions passent (0). L’inventaire en lecture seule confirme les profils et la priorité. Liens relatifs et empreintes comparés au reçu avec succès. HEAD et branche inchangés. Les seules écritures m7 sont cet index, B01 et le prompt 002.

Après autorisation explicite uniquement, la commande de reprise ciblée est `$validation-workflow-fr story 080 avec corrections fiche docs/stories/080/validation/20270102-121245-4406f0e/B01.md`. Aucune reprise lancée pendant cet audit.
