# Validation de la story 026, cycle 002 — NO GO

C4, C6 et CI-2 ne sont pas satisfaits. Le risque prioritaire est le blocage de la reprise du courtier par un rapport qu’il a lui-même écrit. Cinq fiches ouvertes. Aucune correction lancée.

23 décembre 2026, audit complet de story/026-build dans .worktrees/026. Base commune et HEAD bf0c614a43cf9d8b1c3c0b2c534544659f72f712. Index Git vide, six modifications et 54 fichiers non suivis au départ dont 14 sous ci et 40 pièces de suivi. Aucun renommage, suppression ou changement étranger détecté. Préserver les nouveaux fichiers. Les SHA synthétiques ne sont pas un commit de livraison. Aucun déploiement.

## Critères et preuves

Voir [story](../../story.md), [conception](../../cycles/002/conception.md), [stratégie](../../cycles/002/qualite.md), [protocole](../../cycles/002/non-fonctionnel.md), [suivi](../../cycles/002/suivi.md) et [premier audit](../20261223-0332-bf0c614/index.md). Les lignes du journal ci-dessous renvoient à build/fix02607-suite.log. La suite Jenkins existante réussit. Les sondes complémentaires isolent des branches hors des scénarios exécutés. Aucun faux succès sur un paquet réel démontré.

| Critère | Action et attendu | Observé |
|---|---|---|
| C1 | Jenkinsfile candidat en erreur, deux agents dédiés | Pipeline de confiance et topologie vérifiés dans ci/test_build.py:444-515,575-585. Aucun accès indésirable observé. La succession de deux tentatives sur un même agent après annulation reste fragile. |
| C2 | Déplacer ou supprimer une branche, comparer deux copies sans témoin du poste | ci/test_broker.py:37-48 et ci/test_build.py:570-585, inventaires identiques. Deux copies de 7bcd6a0 et deux de ad5ab4f dans la campagne CI-3. |
| C3 | Enchaîner les six étapes avec durées | ci/runner/step.sh:28-63, ci/test_build.py:552-572 et build/ci3-cycle2.json:1548-1686, contrôles rapides, Java et Flyway, Vitest, contrat depuis serveur isolé, build complet et paquet servi. |
| C4 | Bloquer les étapes dépendantes, restituer le premier diagnostic | Refus attendus lignes 566-582. Persistance et reprise en défaut sur les cas complémentaires. Un chemin Vitest peut à tort faire échouer des tests réussis. |
| C5 | Relier SHA et empreinte aux octets testés, isoler les données | ci/test_build.py:444-515,552-572, empreintes recalculées. Exemple de relance ligne 954, f87ddf6206019b96c6c3bbde78a44b63cab36dd817130d3a18131c8c505f0f86. Pas de garantie d’identité binaire entre tentatives. |
| C6 | Wrapper complet et ciblage de la rupture | Graphe bf0c614 limité à racine → foundation, settings.gradle.kts:2 et build.gradle.kts:44. Les cas du premier audit passent. verifyModules accepte des projets supplémentaires, build.gradle.kts:98-150 et gateway-green ligne 589. En cas de compilation rouge de gateway, le diagnostic ciblé manque. |

## Rapprochement des causes

- B03, tâche 003, résolution démontrée pour la dernière garde et la publication interrompue. AdmissionTests et lignes 942-954, paquet bloqué en 5,364 s sans composant, deux reprises et relance vérifiée. Le défaut de fermeture avant enregistrement est une autre cause.
- B01, tâche 004, les deux ruptures de l’API, la compilation locale et la bibliothèque en erreur sont distinguées lignes 572-580. Le diagnostic reste lié à une liste codée en dur. Le nouveau témoin de module reproduit la perte du ciblage C6. Pas de régression démontrée sur les cas Actor déjà traités.
- B02, tâche 005, six refus de suites incomplètes lignes 566-571. Le signal moteur complète les XML, 99 tests racine et un dans foundation sur la copie enrichie, ci/test_build.py:218-229. Résolu pour les formats et modules éprouvés.
- B04, tâche 006, séparation vérifiée par marqueurs distincts, deux consoles et quatorze JSON lignes 691-709. Pas de fuite observée. Le balayage ne couvre pas le contenu du paquet ni toutes les sorties du courtier.
- B05, tâche 007, garde :gateway:checkstyleMain observée en mémoire, motif expurgé consultable après nettoyage aux largeurs 80 et 120, ci/test_build.py:397-442 et lignes 582,589. Résolu.

## Conception et compatibilité

Jenkins ordonne, le courtier authentifie, Sandbox exécute et Evidence archive. Interface de six champs contrôlés sans commande arbitraire. Aucune hiérarchie concurrente à substituer. La structure de reprise répond aux interruptions testées, sans abstraction spéculative. La duplication du graphe dans ci/evidence.py:34-49,76-81 limite l’extension aux autres modules alors que verify.gradle:14-27 parcourt tous les projets. L’import de STAGES depuis la sonde Docker pour la lecture hors ligne est un couplage mineur. Pas de duplication de règle métier React. Code, commentaires et tests modifiés en anglais, guide technique en français.

Admission v1 et registre v4 conservés. Le mode par défaut exige le courtier. CI_MODE=metadata conserve le parcours 025 et ne valide aucun livrable. Sur registre déjà alimenté, scan déduplique et retry crée une tentative enfant. Préciser cette transition lors de la livraison et actualiser la mention dépassée de six révisions synthétiques dans ci/README.md. La vérification de structure exécutée est verifyModules. Aucune vérification d’installation des workflows d’agents dans le runner n’est revendiquée. Clarifier ce point transverse de la spécification ligne 14 avant promotion.

## Interface

UI web non applicable. Dix actions de test ProjectList enveloppées dans act, web/tests/components.test.tsx:381-456, assertions de clavier et de focus conservées. Aucun écran, contrat HTTP, droit ou client applicatif modifié. Navigateur, viewport, axe et saisie web hors périmètre. La consultation CLI sans couleur à 80 et 120 colonnes vérifie PASS et FAIL. La comparaison HTTP du paquet ne démontre ni rendu ni accessibilité. Aucune certification WCAG.

## Diagnostics et commandes

Base bf0c614 avec changements locaux. Rapports sous build/, sauf indication contraire. Les commandes partent de la racine. Codes initiaux tirés des reçus et journaux. Aucun redémarrage de pile pendant cet audit. Les témoins intentionnellement rouges et les essais avant correction sont exclus des compteurs nominaux.

| Outil et portée | Méthode | Code | Erreurs / avertissements | Preuve |
|---|---|---|---|---|
| Python 3.13.7, Docker 29.9.2, Compose 5.6.1, Jenkins jetable | python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build | 0 | 0 échec, avertissements non comptés | fix02607-suite.log:999-1003, 52 tests en 1 683,776 s |
| JDK 25, Gradle 9.9.4, Checkstyle 10.26.1 | step.sh quick, wrapper compileJava compileTestJava checkstyleMain checkstyleTest verifyModules installWeb | 0 via pipeline | 0 / 0 déduits des seuils, compte XML direct inconnu | ci3-cycle2.json, trois PASS. build.gradle.kts:18-35,98-150 impose Werror et maxWarnings 0 sans ignoreFailures |
| Quarkus 3.40.2, PostgreSQL 17, générateur 7.28.0 | step.sh java, contract, build, package | 0 via pipeline | 0 échec et 0 avertissement obligatoire détecté | fix02607-suite.log:695-715 et ci3-cycle2.json, Flyway, génération dans un arbre vide et comparaison, paquet extrait servi, assets comparés |
| Node 24.22.1 poste, 22.20.0 runner, npm 10.9.3 runner | web/ npm.cmd run check, npm.cmd run lint, npm.cmd test | 0 chacun | 0 / 0 | web26-{check,lint,test}.log, TypeScript 5.9.3, ESLint 10.17.0 max-warnings 0, Vitest 4.1.12, 76 sur 76 en 5,54 s. Test TSX inchangé depuis ces contrôles |
| PyCharm 2026.3.2, SDK Python 3.13 | inspection Project Default de la copie CI | inconnu | 0 / 0 y compris faibles | validation/jenkins-live-inspect/ci26v.{json,out}, 35 empreintes identiques |
| Connecteur IDE, version inconnue | huit compléments dont Jenkinsfile, Groovy, Gradle et TSX | sans objet | 0 / 0 rapporté | validation/ide-extra-cycle2b.json, huit empreintes identiques. Profil et paramètre errorsOnly absents du fichier, TSX également dans ide-extra.json avec avertissements activés selon le premier audit |
| Git, Python, Node | git diff --check, python -B compilation en mémoire de 20 fichiers, node --check ci/runner/contract.mjs | 0 | 0 / 0 | Revue statique, aucune écriture produit |
| Python | sondes en mémoire des fiches, inventaires et mesures sur rapports | 0 | écarts fonctionnels ci-dessous | Le code 0 des sondes indique qu’elles ont pu afficher le résultat |

Profil versionné et copie ci26v-project identiques, SHA-256 592fa944950d89bf356ce9df767ff8f9904f1e8289ef9fc641016ccfb9efc931. Le journal log/idea.log indique le chargement des plugins à 07 h 36 min 02 et la fin d’indexation à 07 h 36 min 06. .idea/misc.xml désigne Temurin 25. Aucun Java modifié. Notification native du chargeur Gradle sur le poste, option enable-native-access du runner. Les notifications JVM et générateur externes sont distinguées dans ci/evidence.py, totaux individuels inconnus. Les XML et paquets temporaires ne sont plus disponibles pour une seconde lecture. Des tâches Gradle déjà à jour peuvent être acceptées.

## Non fonctionnel

| Seuil | Résultat et limites |
|---|---|
| CI-1, séparation totale et intégrité | Deux réseaux internes distincts, PostgreSQL séparés. Quotas par runner de 4 CPU, 8 Gio mémoire et 10 Gio temporaires vérifiés. Lignes 691-712, 61 échantillons chacun, intervalle maximal de 2,35 et 2,40 s. Pics mesurés de 4,05 et 3,99 cœurs sur une fenêtre, 2 664 652 800 et 2 637 791 232 octets, 860 396 et 860 188 Kio temporaires. Pas de mesure des pics instantanés. |
| CI-2, aucune dépendance exécutée après échec, nettoyage et diagnostic | Lignes 566-582. Compilation 32,519 s, rupture 32,584 s, dérive client 19,513 s, test rouge 32,203 s, warning 47,316 s, dépendance absente 20,141 s, contrôle ignoré 40,332 s, historique sans correctif React 5,673 s. Ressources nettoyées dans ces scénarios. Réserves bloquantes de reprise détaillées dans les fiches. |
| CI-3, moins de 60 s, une par branche et deux au total, 30 min maximum | ci3-cycle2.py et ci3-cycle2.json, code 0, image d8a2fb28. 141 relevés sur 280,425 s. Pic de deux, aucun doublon de branche observé, trois SUCCESS et PASS. Deux tentatives ad5ab4f avec 99 tests puis main 6c92b64 combiné à 031 avec 135 tests sans valider cette story. Perte d’agent en 6,305 s et 5,364 s, relance distincte réussie. |

Le script CI-3 communiqué par le parent après la revue de performance lève le doute sur le point de départ. Il soustrait au champ detected l’instant du lancement de l’observateur pour les deux premières références (0,008 et 0,079 s), puis l’instant précédant update-ref pendant la surveillance pour la troisième (0,156 s). La seule différence admitted-detected de ci/test_build.py:560 ne suffirait pas. Un chevauchement plus court que le pas peut échapper aux relevés.

Surveiller expirations, BLOCKED par étape, disque, disponibilité des agents et délai de reprise. À titre exploratoire, 1 000 paquets au plafond représenteraient 125 Gio relus à la reprise, environ 640 s à 200 Mio/s hors autres coûts, ci/broker.py:191-209. Les réconciliations chargent aussi tout l’historique Jenkins. Aucune campagne à cette échelle.

## Avis indépendants et reçu

[Registre](../../cycles/002/missions.json) contrôlé avec python tools/workflow.py --missions docs/stories/026/cycles/002/missions.json avant chaque lot et avant verdict. Mission audit0262, heures de Paris approximatives. Chaque identifiant v2 suivi du nom ci-dessous désigne le profil qa_ correspondant. Contextes neufs sans historique, deux lecteurs simultanés au plus, aucune substitution. Modèles et coûts inconnus. Aucun fichier produit écrit. Les outils et preuves figurent dans les tableaux précédents.

| Fenêtre maximale observée | Missions et avis |
|---|---|
| 08 h 26–28 | perimetre et metier, carte du diff et C1 à C6, parcours nominaux favorables |
| 08 h 28–30 | regression et architecture, compatibilité 025, revue de conception et sondes B09 et B01 |
| 08 h 30–34 | robustesse, securite, performance, CI-1 à CI-3 et défauts B06 à B08 |
| 08 h 33–35 | couverture, matrice des oracles reprise dans les fiches |
| 08 h 35–39 | statique puis execution, aucun diagnostic rapporté, suite finale et packaging vérifiés |
| 08 h 39–41 | nonfunctional, relecture des mesures avec les avis des spécialistes de vague 2, reproduction de B06 à B08 sur doubles et données synthétiques. Aucune vague corrective |
| 08 h 40–43 | trace et governance, avis ci-dessous |

qa_trace recommande NO GO pour C4, CI-2 et C6. C1, C2, C3 et C5 favorables sur les essais. Comparaison par cause avec le seul cycle antérieur. qa_governance confirme la séparation des missions et une reprise pour 004 et 007. Aucun dépassement de mandat démontré. L’extension au test React du premier cycle est consignée dans [le reçu 002](../../cycles/001/task-002.md). Aucun secret apparent dans les reçus. Horaires, isolation effective et appels externes non intégralement vérifiables.

Le coordinateur commun des stories 026 et 031 a précisé avoir enregistré à 08 h 33 le script exécuté par entrée standard, après production du JSON de 08 h 25, sans réécriture du résultat. Le mandat de progression du lot 1 couvrait l’essai de compatibilité sur dépôt temporaire avec lecture seule des sources 031 à empreintes contrôlées. Le script écrit le JSON avant son assertion finale. Le code 0 est celui du reçu et les résultats sont recoupés dans le JSON. qa_execution retrouve indépendamment l’empreinte des 1 202 fichiers des deux copies 026, 8b8b2de5…139964a.

Empreinte SHA-256 de la concaténation des SHA-256 binaires des 20 fichiers CI et web modifiés ou nouveaux par chemin trié, inchangée avant décision, 458c3e6fb99851a626d991b4d0a0ff933bc85bd153e1b2423e72691eec2a3154. Journal final 85d3b42ba9eb2aea39fe2532a04894ceedb17d4a3b94520b0ad6cea094cd7671 et JSON CI-3 1129638e603b42136e3b2bdfdb4d6137ffb1f2012a4d643b4805c6211207e0eb.

De 08 h 42 à 08 h 44, qa_synthese recommande NO GO pour les cinq constats. Le coordinateur de validation confirme cette décision. Le pic sur une fenêtre dépasse le budget nominal de 1,25 % sans démontrer une violation du quota. Conserver les séries brutes et les compteurs de limitation au prochain passage. La synthèse demande aussi de documenter la relecture Checkstyle. Le contrôle a bien tourné avec seuils stricts, la relecture directe des XML reste indisponible. Lors de la revalidation, vérifier et consigner les totaux main et test avant destruction de la copie. Faire revoir humainement les scénarios de reprise et la confidentialité des diagnostics. Deux cycles atteints, aucune relance automatique.

## Fiches ouvertes

- Cause stable : ci.evidence.report-size
- Cause stable : ci.cleanup.lost-diagnostic
- Cause stable : ci.session.cancelled-between-stages
- Cause stable : ci.modules.consumer-diagnostic
- Cause stable : ci.web.warning-path

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B06](B06.md) | P0 | à corriger | story_realisation | Aucune | Borner les rapports avant publication |
| [B07](B07.md) | P1 | à corriger | story_realisation | Aucune | Conserver le diagnostic après erreur de fermeture |
| [B08](B08.md) | P1 | à corriger | story_realisation | Aucune | Isoler la tentative qui suit une annulation |
| [B01](B01.md) | P1 | à corriger | fix_outillage | Aucune | Identifier les modules supplémentaires en erreur |
| [B09](B09.md) | P1 | à corriger | fix_outillage | Aucune | Distinguer chemin Vitest et avertissement |


## Conversion en tâches

v2planification, de 08 h 44 à 08 h 47, a rédigé cinq tâches en attente dans story/. Aucune tâche réutilisée, aucun exemple HTTP requis. La tâche 011 traite la persistance du défaut B01 sur un module supplémentaire après la tâche 004. Les responsables suivent les profils admis par cycle.py. Aucun blocage de planification, aucune dépendance. Utiliser un seul rédacteur à la fois sur les fichiers communs.

| Constat | Création | Responsable | Relecture |
|---|---|---|---|
| B06 | 008 | story_realisation | qa_robustesse |
| B07 | 009 | story_realisation | qa_robustesse |
| B08 | 010 | story_realisation | qa_robustesse |
| B01 | 011 | fix_outillage | qa_regression |
| B09 | 012 | fix_outillage | qa_regression |

Depuis la racine, python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/026/validation/20261223-0844-bf0c614/index.md --strict et python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 026 réussissent, codes 0. Tâches 001 à 007 terminées, ordre 008 à 012, première disponible 008, prochain numéro 013. Tous les liens Markdown vérifiés. État final attendu de six modifications et 65 fichiers non suivis, index Git vide. Écritures de validation limitées au registre, à ce dossier et aux cinq tâches. Aucune exécution corrective. Audit terminé vers 08 h 47 après environ 21 minutes.
