# Story 025 - GO avec réserves

Les cinq critères obligatoires sont couverts pour l’admission de métadonnées sur Jenkins. Les cinq fiches précédentes sont résolues. Une réserve facultative porte sur la conservation d’un résultat textuel inattendu en provenance du contrôleur. Aucun échec de cette nature sur la pile réelle. La décision d’intégration revient à l’équipe.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [M03](M03.md) | P2 | à confirmer | story_realisation | - | Caractériser les résultats textuels inconnus de Jenkins |

## Périmètre et état

Audit indépendant du 22 au 23 décembre 2026, [story 025](../../story.md) entière sous .worktrees/025, branche story/025-ci. Base, merge-base et HEAD 8661456772fb0cf324223c83443c0154e36165ee plus incrément local. git diff --cached vide. git status --short --untracked-files=all donne 146 chemins avant édition. Le diff suivi (égal à git diff HEAD) couvre neuf documents sur les guides, spécifications, plan et stories 025 à 029. Ajouter explicitement les 21 fichiers non suivis de ci/ à toute revue de livraison. 112 documents nouveaux dont [ADR 002](../../../../architecture/adr-002-jenkins-local.md) et les pièces de suivi. Préserver les quatre écarts étrangers .idea (db-forest-config.xml supprimé, vcs.xml et inspectionProfiles/Project_Default.xml modifiés, .name nouveau). L’avertissement Git de conversion CRLF sur le profil local est hors cible.

[Conception](../../cycles/006/conception.md), [qualité](../../cycles/006/qualite.md) et [protocole CI-1](../../cycles/006/non-fonctionnel.md) du cycle 006. Les tâches 001 à 004 concernent le prototype SQLite v3. Les preuves du prototype ne valident pas la cible Jenkins. L’objet livré couvre uniquement les métadonnées. Le checkout et le build du candidat relèvent de 026.

UI non applicable. CLI et Jenkins standard sans écran personnalisé ni modification des données applicatives. Aucun consommateur Java, React ou OpenAPI touché. Gradle, Checkstyle, npm, client généré, Playwright et axe sont hors cible.

## Critères et observations

| Critère | Action et risque | Résultat et preuve |
|---|---|---|
| C1 | Créer puis recréer une pile indépendante sans cockpit, vérifier écoute et persistance | ci/test_cluster.py:102-194 contrôle volumes, réseaux, historique, boucle locale et répartition 0 + 1 + 1. Arrêt et suppression sur projet jetable. |
| C2 | Publier deux SHA, répéter les admissions et tenter une ref interdite | Une réservation automatique par triplet, refus avant agent. ci/registry.py:29-30,75-96, ci/test_ci.py:44-176 et ci/test_cluster.py:164-194. Les pointes remplacées entre deux lectures restent hors garantie selon l’ADR. |
| C3 | Recréer avec file, perdre la réponse puis relancer après déplacement de branche | File retrouvée, rapprochement par paramètres, lien Jenkins et historique conservés, enfant distinct sur le SHA initial. ci/test_cluster.py:164-194 et ci/test_ci.py:203-376,512-573. Le test de recréation ne suit pas le job en file jusqu’à sa fin. |
| C4 | Publier trois paires, déconnecter un agent puis interrompre le contrôleur | Mesures CI-1 ci-dessous. ci/measure.py:49-89 et ci/test_ci.py:481-599. Le budget commence après validation avant node et inclut l’attente de l’agent. La file antérieure au démarrage du pipeline est distincte. |
| C5 | Observer le clone sans checkout, acquitter stop au démarrage et avant POST | Après lecture de génération, aucun nouveau POST. ci/registry.py:37-63 et ci/client.py:79-84 sérialisent l’envoi et l’arrêt. Tests ci/test_ci.py:44-52,182-287,443-471. Pipeline fourni par l’image de confiance sans entrée publique. |

Le [guide technique](../../../../../ci/README.md) et le [cas M02](../20261222-1701-8661456/M02.md) précisent la frontière de prise de possession. Une commande lancée plus tôt qui ouvre le registre après stop peut encore soumettre. Pour la bascule, attendre la sortie du processus et confirmer ce point avec l’opérateur. Les requêtes déjà expédiées restent sous contrôle Jenkins.

## Conception

Observation, registre et API séparés. jobs.json étend les branches sans changement du client, avec six champs à la frontière. Le registre crée directement Jenkins, mais la garde transmise au client masque la transaction. Les doubles de transport respectent le contrat, y compris lors de la perte de réponse. La double vérification de SHA protège deux frontières. Les listes d’états terminaux en ci/registry.py:111,117 coïncident et pourraient être mutualisées si elles évoluent. Pas de second ordonnanceur. Relecture de compactage bornée à deux tours. Code, commentaires et tests en anglais. Aucun nouveau commit.

## Contrôles sur le même état

À la racine du worktree, Windows et Docker Linux. Réutilisation des [résultats 013](../../cycles/006/task-013.md) et de [l’inspection finale](../../cycles/006/task-005.md) sans relancer de service. Sous build/validation, contrôle Python SHA-256 du manifeste ide6/a605.json sur les 21 fichiers ci/ et huit pièces jenkins-live-inspect/cycle613c*, code 0 sans écart. Abréviation ci-dessous, le préfixe cycle613c est commun aux journaux.

| Outil, version et cible | Méthode | Code | Erreurs et avertissements | Preuve et statut |
|---|---|---|---|---|
| Python 3.13.7, ci/ | python -m compileall -q ci | 0 | 0 erreur, avertissements inconnus | Reçu 013. Compilation en mémoire avec -B -Walways sur 11 fichiers, code 0, aucun avertissement |
| Docker 29.9.2, Compose 5.6.1 | docker compose -f ci/compose.yaml config -q | 0 | 0 erreur, avertissements inconnus | Reçus 013 et 005. Images construites et pipeline exécuté par les suites |
| unittest, même Python | python -m unittest ci.test_ci.JenkinsTest.test_controller_restart_keeps_one_timeout_budget -v | 0 | 1 succès, 0 échec, 0 saut | -focus.log, expiration 30 591 ms |
| unittest, même Python | python -m unittest discover -s ci -v | 0 | 29 succès, 0 échec, 0 saut | -tests.log, 122,120 s. NativeCommandError de PowerShell lors de la capture de stderr, suite terminée par OK |
| Python et Docker, CI-1 | python -B -m ci measure | 0 | 8 succès, aucun échec | -measure.log, -cluster.log |
| PyCharm 2026.3.2, SDK 3.13, Project Default de HEAD | inspect -v2 sur copie indexée, ci/ uniquement | 0 | 0 erreur, 0 avertissement ordinaire ou faible | .descriptions.xml, 721 descriptions et 21 chemins concordants |

Les compteurs non consignés sont inconnus. Plugins Python, Docker, YAML, JSON, XML, Markdown et Groovy Scripting. Pas de preuve d’analyse sémantique Groovy par l’IDE. Le pipeline a fonctionné sur la pile réelle jetable.

## Mesures non fonctionnelles

| Risque et objectif | Méthode et valeurs | Décision |
|---|---|---|
| Détection en moins de 60 s hors arrêt, plafonds 1 et 2 | Publication Git à confirmation Jenkins, main et review synthétiques. Maximum de 1,971 s à l’échauffement puis 1,552 / 1,818 / 1,773 s. Pic 2 à chaque paire, sans chevauchement par branche ou agent | Conforme pour cette charge. Budget normal de 1 800 s configuré pendant la mesure |
| Reprise et délai cumulé | Après perte d’agent, deux expirations à 15 594 et 15 577 ms. Enfant à 15 135 ms sur agent restant. Après 12 000 ms d’activité avant redémarrage, expiration à 30 579 ms, un départ et une étape de pause malgré deux messages. ABORTED dans Jenkins et le registre | Bornes [15,25[ et [30,39[ secondes respectées. Un renouvellement complet demanderait au moins 42 s. Essais accélérés sur pause Jenkins sans processus applicatif |
| Ressources, sans seuil | Démarrage 7,310 s, nettoyage 2,190 s. Échantillon après échauffement, contrôleur 846,7 Mio et 0,69 % CPU, agents 184,3 et 190,4 Mio à 0,60 et 0,52 % | Mesure ponctuelle. Acquisition à froid et mémoire Python non isolées. Aucun résidu Compose ci025- signalé dans le [suivi](../../cycles/006/suivi.md) |
| Cloisonnement et confidentialité | Volumes et clés séparés. Refus avant agent et accès administratifs contrôlés. Deux secrets bruts recherchés dans les consoles de test | Pas de fuite constatée sur ces sorties. Aucun inventaire exhaustif des journaux internes ni vérification externe des dépendances |

## Rapprochement de la précédente édition

Les cinq fiches du [22 décembre à 23 h 21](../20261222-2321-8661456/index.md) sont résolues sur cet état. La suite finale reprend les cas ciblés des incréments précédents.

- B05 et Q02, [011](../../cycles/006/task-011.md). B visible dès le premier scan, un POST sur deux scans pendant compactage avant recherche ou stat. Reproductions a611 et b611 puis 22 MonitorTest réussis à l’incrément. Plus de diagnostic sur is_dir ou decode.
- B06, [012](../../cycles/006/task-012.md). Après AttributeError et erreur SQLite reproduites dans a612, 25 MonitorTest réussis. Une file avec task nul préserve le JSON de status et watch reprend sans second POST. Pas de promesse d’atomicité entre tentatives.
- Q03, 013. Sonde a613 puis preuve réelle au redémarrage ci-dessus. Q01, 005. Inspection finale sans avertissement. Annulation B04 également couverte par ci/test_ci.py:203-241.

## Revue humaine et surveillance

Le seul résultat incohérent obtenu sur ce périmètre est une chaîne libre renvoyée par un double de Jenkins. Le client accepte toute chaîne non vide sur un build terminé et ne réinterroge plus cette tentative. M03 propose de vérifier d’abord le domaine des résultats légitimes. Aucune valeur inattendue observée sur la pile réelle. Pas de nouvelle obligation de validation par liste fermée.

Compléments hors périmètre figé, déjà identifiés lors des revues antérieures. Garder stables les noms de jobs tant que des relances historiques sont nécessaires (ci/registry.py:82-85). Prévoir la récupération du compte en cas d’interruption de la toute première installation entre création et écriture du secret (ci/jenkins/init.groovy:30-40). Aucun de ces scénarios de changement d’installation n’a été joué. Pour la migration, arrêter le prototype et sauvegarder le registre v3 séparément. Le test utilise un fichier témoin. Avant 026, versionner le Jenkinsfile témoin dans les commits du candidat, actuellement vides, et envisager des diagnostics expurgés pour les assertions de console en échec.

Surveiller les expirations, l’âge des états unknown dans status, la durée de détection et le volume des réponses. Hors attente, pas de GET de réconciliation. Sinon un GET file et un par job concerné. Pour P demandes pendantes, B builds et Q entrées en file, ci/client.py:103-132 induit jusqu’à P × (B + Q) comparaisons et une mémoire de l’ordre de P + B + Q. Le banc ne caractérise pas un historique long.

## Mandats et contrôles

[Registre](../../cycles/006/missions.json) vérifié avant les lancements par python tools/workflow.py --missions docs/stories/025/cycles/006/missions.json, code 0. Coordination audit6 à partir du 22 à 23 h 57, plafond 35 minutes. Contextes vierges distincts, identifiants v6 suivis du suffixe de chaque profil qa_, cinq minutes maximum chacun. Modèles et coûts non relevés. Lecture seule Git, PowerShell et Python, aucune opération sur une pile. Horaires locaux approximatifs.

| Début | Profils | Durée par rôle | Résultat |
|---|---|---|---|
| 23 h 57 | perimetre et metier | 1 à 2 min | Cartographie et critères, résultat textuel inattendu |
| 23 h 59 à 00 h 01 | architecture, robustesse, regression, securite, performance | 1 à 2 min | Conception, reprise, migration et revue spécialisée CI-1 sur preuves du même état |
| 00 h 02 | couverture | 1 min | Matrice et limites des oracles |
| 00 h 04 à 00 h 05 | statique puis execution et nonfunctional | 1 à 2 min | Diagnostic, suites et seuils, avis spécialisés ci-dessus réutilisés pour la vague 4 |

Pas de vague 5 en audit. Les écritures du coordinateur sont limitées au registre, à la matrice de travail sous build/validation et au nouvel audit. Aucune correction, publication ou exécution des tâches proposées.

## Traçabilité et gouvernance

Vague 6 deux contextes distincts à partir de 00 h 06, environ une minute chacun. qa_trace confirme l’identité des fichiers, de la copie, du profil et des preuves ainsi que les résolutions. Inspection indisponible au cycle 004, disponible avec avertissement au cycle 005 et désormais sans diagnostic. Les réserves sur la portée des essais et sur M03 sont maintenues.

qa_governance confirme la séparation auteur et relecteur, une reprise unique de 011 et le respect des mandats déclarés au cycle 2/2. Les autorisations techniques des essais hors bac de 012 et les coûts ne sont pas vérifiables sur les reçus. Deux renvois imprécis de pièces historiques sont compensés ici. Voir le [registre de préparation Jenkins](../../preparation/jenkins/missions.json) en complément de la préparation initiale citée dans le suivi et la [décision d’architecture](../../../../architecture/adr-002-jenkins-local.md) dont le lien relatif ne fonctionne plus dans la copie de conception du cycle. Les prompts historiques, dont 010 avec des accents dégradés, sont préservés.

Nouvelle vérification Git avant verdict. Index vide, HEAD et 146 chemins identiques. Empreinte de git diff transmise à git hash-object --stdin inchangée (8a7559671740c9d6ec81692fdb492106a4f6d20f). git diff --check HEAD -- docs donne 0. Le registre est valide.

À 00 h 08 qa_synthese confirme en contexte vierge le GO avec réserves, après environ une minute de vérification. Audit6 retient cet avis pour le seul périmètre figé de 025.

## Conversion et vérification finale

v6planification, contexte vierge de 00 h 09 à 00 h 10 environ. Contrôle initial code 0, prochain numéro 014. M03 → 014, création P2 facultative, sans dépendance, disponible. Responsable story_realisation, relecteur qa_robustesse. Aucun réemploi, doublon ou blocage de planification. Contrat interne sans exemple HTTP. Aucun autre prompt modifié. Pour une reprise de la seule fiche en lecture, utiliser `$validation-workflow-fr story 025 fiche docs/stories/025/validation/20261223-0008-8661456/M03.md`. Aucune tâche exécutée.

Depuis la racine, `python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/025/validation/20261223-0008-8661456/index.md --strict` et `python .agents/skills/story-loop-fr/scripts/cycle.py plan 025` donnent 0. Tâches 001 à 013 terminées, ordre 014, prochain numéro 015. Liens et profils vérifiés. Les 149 chemins Git comprennent les trois nouveaux documents. Diff suivi, empreintes de ci/ et prompts historiques préservés. Coordination audit6 achevée vers 00 h 11 après environ 14 minutes.
