# Validation de la story 026, cycle 003 — NO GO

Le courtier publie des preuves qu’il refuse ensuite de relire. Le cas survient avec des diagnostics contradictoires dans un journal de contrôle rapide. Il peut bloquer le démarrage des deux agents. Deux autres écarts concernent les chemins Vitest et les noms de jobs personnalisés.

Audit du 23 décembre 2026 à Paris. [Story](../../story.md), [plan](../../cycles/003/plan.json), [suivi](../../cycles/003/suivi.md), [conception](../../cycles/003/conception.md), [stratégie](../../cycles/003/qualite.md), [protocole](../../cycles/003/non-fonctionnel.md) et [édition précédente](../20261223-0844-bf0c614/index.md). Racine .. Branche story/026-build, HEAD et base commune bf0c614a43cf9d8b1c3c0b2c534544659f72f712. Incrément local des trois cycles inclus. Index Git vide, six modifications, 79 fichiers non suivis au départ dont 14 CI et 65 pièces de story. Aucun renommage, suppression ou changement étranger observé. Préserver les nouveaux fichiers à la livraison. Aucun changement de code ou de test produit pendant cet audit.

## Critères et résultats

Les chemins de code sont relatifs à la racine. Les journaux sont sous build/. Les numéros de ligne du journal principal renvoient à a312b-suite.log.

| Critère | Action et résultat attendu | Preuve et décision |
|---|---|---|
| C1 | Jenkinsfile piégé, exécution de confiance et agents isolés | ci/test_build.py:68,600-664,725. Aucun accès indésirable observé. Contrôle du job personnalisé en défaut au-delà de 64 caractères. |
| C2 | Branche déplacée, témoin local absent, même inventaire pour deux essais du même SHA | ci/snapshot.py:20-118, ci/test_broker.py:38-47, ci/test_build.py:709-734. Deux copies 9d06fcb7, empreinte source 1f7871c2…5e12, même verdict. Conforme. |
| C3 | Six étapes ordonnées et chronométrées | ci/runner/step.sh:28-65, v303-ci3.json. Trois séries complètes avec 99 tests Java, Flyway, Vitest, contrat régénéré en environnement isolé, build et paquet servi. Conforme sur ces cas. |
| C4 | Bloquer les dépendances sur défaut, conserver des diagnostics valides | ci/evidence.py:21-24,82-121,246-248 et ci/broker.py:194-230. Refus attendus vérifiés, mais faux positif Vitest et archives illisibles. Échec. |
| C5 | Vérifier le paquet lié au SHA et la séparation des tentatives | ci/evidence.py:257-290, ci/test_build.py:600-734. Deux empreintes de paquet distinctes 4bab0dbe…1c91 et 014d28ef…1b77 relues et vérifiées. Identité binaire non exigée. Témoin de séparation conforme. |
| C6 | Module fautif, consommateur et build racine complet | ci/runner/verify.gradle:5-28, ci/evidence.py:40-79, ci/test_build.py:454-566. Rupture consommateur détectée avant paquet. Pour gateway, diagnostic explicite et consommateurs inconnus sans graphe prouvé. Cas vert 484c2eab. Conforme sur les modules testés. |

## Conception et compatibilité

Jenkins ordonne, le courtier authentifie, Sandbox isole et Evidence conserve. Le protocole fermé aux six étapes limite les commandes. Les tâches obligatoires s’étendent aux modules Java. Pas de hiérarchie concurrente à substituer. L’interface de production des preuves viole le contrat du lecteur sur les diagnostics, avec une règle dupliquée à un coût démontré par B10. La reprise des sessions justifie l’état mutable. Aucune abstraction spéculative ou duplication métier React repérée. Import des étapes depuis la sonde et ordre répété dans le Jenkinsfile à surveiller. Le registre v4 déduplique les anciens succès de métadonnées. Prévoir retry pour une nouvelle tentative de construction. Les trois jobs livrés sont compatibles. Le mode metadata ne prouve aucun paquet.

## Interface

UI web non applicable. web/tests/components.test.tsx:381-456 enveloppe dix interactions ProjectList dans act et conserve les assertions. Aucun écran, appel REST applicatif, droit ou client modifié. Navigateur, viewport, axe et saisie web hors périmètre. Résumés CLI après nettoyage vérifiés à 80 et 120 colonnes par ci/test_build.py:311-318,735-744. Un contrôle HTTP du paquet ne démontre ni le rendu ni la conformité WCAG.

## Diagnostics et commandes

État bf0c614 avec incrément local. Commandes à la racine sauf web. Les codes sont ceux des processus sauf mention contraire. Les scénarios négatifs attendus ne sont pas des avertissements de la révision nominale.

| Outil, version et portée | Méthode et preuve | Code | Erreurs / avertissements et statut |
|---|---|---|---|
| Python 3.13.7, Docker 29.9.2, Compose 5.6.1, Jenkins jetable | python -B -m unittest -v ci.test_ci ci.test_runner ci.test_broker ci.test_cluster ci.test_build, a312b-suite.log:1143-1146 | 0 | 68 réussites, 0 échec ou ignoré, 1 810,126 s. Avertissements de l’infrastructure non comptés. |
| JDK 25, Gradle 9.9.4 et Checkstyle 10.26.1 | ci/runner/step.sh quick, wrapper compileJava compileTestJava checkstyleMain checkstyleTest verifyModules installWeb. checkstyle-c3.log:47 et a312b-samples.jsonl | 0 via pipeline et 0 local selon suivi ligne 9 | 0 / 0. 17 tâches exécutées localement en 208 s, trois XML, foundation:checkstyleTest sans source. Deux fois quatre XML dans la fixture enrichie, 37/18 et 2/1 fichiers. |
| Quarkus 3.40.2, PostgreSQL 17, générateur 7.28.0 | step.sh java, contract, build et package, v303-ci3.json | 0 via pipeline | 0 échec ou avertissement obligatoire détecté. 13 suites Java par copie, aucun test ignoré. Des tâches Gradle peuvent être déjà à jour. |
| TypeScript 5.9.3, ESLint 10.17.0, Vitest 4.1.12, Node 24.22.1 poste et 22.20.0 runner | web/ npm.cmd run check, npm.cmd run lint et npm.cmd test, web26-*.log, contrôles identiques réutilisés et recoupés par le runner | 0 selon reçus et pipeline | 0 / 0, seuil ESLint zéro, 76 tests du nominal. B09 sur fixture additionnelle. |
| PyCharm 2026.3.2, Python 3.13, Project Default | validation/jenkins-live-inspect/a312b.json et .out, 35 fichiers CI, quatre pièces documentaires et profil vérifiés sur disque | 0 | 0 / 0 exporté, y compris faibles. Fin Done, plugins et indexation consignés dans idea.log:27162,27570 selon qa_statique. |
| Connecteur JetBrains, version non exposée, projet 026 | get_file_problems errorsOnly=false pour huit fichiers avec empreintes dans v303-ide.json, dont verify.gradle et TSX | sans objet | 0 / 0 remonté. Complément de l’export ide-extra-cycle2b.json qui omettait l’option. Temurin 25 dans .idea/misc.xml, profil unique Project_Default.xml, modules Java et fondation listés, get_symbol_info sur verify.gradle:3 infère org.gradle.api.Project, donc résolution Groovy et Gradle effective. Le connecteur ne renvoie pas le nom du profil dans le résultat individuel. |
| Git, Python et Node | git diff --check bf0c614, compile() en mémoire sur 20 fichiers CI et node --check ci/runner/contract.mjs | 0 | 0 / 0. Nouvelles lignes de code, commentaires et tests en anglais. |
| Python et Docker Linux, image d8a2fb28 | PYTHONPATH=. puis python -B -u build/v303-ci3.py, v303-vitest.py, v303-expiry2.py et v303-report.py sous build/ | 0 chacun | Sondes exécutées. Les rapports v303-ci3.json, v303-vitest2.log, v303-expiry2.log et v303-report.log démontrent les résultats ci-dessous. Les codes 0 ne valident pas les défauts observés. docker ps -a et docker network ls sans reste visible des deux projets et deux sondes nommés, code 0. |

Notifications externes du lanceur natif Gradle sur le poste, option enable-native-access dans le runner. Notifications JVM et générateur décomptées séparément des avertissements obligatoires, totaux inconnus. Les erreurs locales d’accès Docker et de répertoire temporaire, d’encodage et d’indentation de la sonde ont été levées. Sous Windows, sortie limitée aux compteurs dans la fixture simplifiée. Le résultat Linux avec la configuration réelle fait foi pour B09. Pas de modification des règles ou des assertions des sources.

## Mesures et contrôles non fonctionnels

| Seuil | Résultat et limites |
|---|---|
| CI-1, séparation, intégrité, budgets 4 CPU, 8 Gio, 10 Gio temporaires par runner | a312b-samples.jsonl, 105 relevés sur deux runners. Maximum mesuré 3,96 CPU, 2 801 573 888 octets et 860 196 Kio temporaires. Pas de mesure des pics instantanés. Réseaux distincts, pas de route externe ou montage partagé, marqueurs absents des consoles et rapports examinés. Le contenu de tout paquet et chaque sortie du courtier ne sont pas couverts par ce balayage. |
| CI-2, diagnostic, arrêt et reprise | a312b-suite.log. Échecs attendus en ms pour compilation 30 324, consommateur 28 618, client 17 282, test rouge 30 218, avertissement quick 44 460, React 4 220, dépendance absente 22 240, contrôle ignoré 36 605. Pas de paquet en aval des refus testés. Échec sur les cas supplémentaires B09 et B10. |
| CI-3, détection < 60 s, une exécution par branche, deux au total, 30 min par tentative | v303-ci3.json. Trois demandes sur main et review, dépôt synthétique 026 uniquement, module gateway ajouté à la troisième. Détections en 0,010, 0,067 et 0,151 s. Trois SUCCESS et PASS en 304,560 s, 153 relevés, pic deux, aucune branche en double observée. Les intervalles de deux secondes peuvent masquer de brefs chevauchements. Perte réelle d’agent dans a312b-suite.log:966-972,1082-1095, blocages en 5,728 s et 5,245 s puis nouvelle tentative réussie. |

## Rapprochement des éditions

- B01, tâches 004 et 011. Refus de la rupture de contrat et de gateway-red e4b71037 après 32,578 s avec le module nommé. Défaut antérieur non reproduit.
- B02 et B05, tâches 005 et 007. Six refus de suites JUnit incomplètes et garde Checkstyle ignorée refusée, diagnostics à 80 et 120 colonnes. B03, tâche 003, interruption de publication et reprise sans paquet promu. B04, tâche 006, marqueurs privés distincts et contrôles de séparation. Cas revérifiés dans a312b-suite.log.
- B06, tâche 008. Normalisation de 70 001 espaces et seuil 64 Kio vérifiés, ci/test_broker.py:521-540. Le nouveau défaut B10 relève du contenu du diagnostic, indépendamment de la taille.
- B07, tâche 009. Pannes de fermeture persistantes et transitoires, ci/test_broker.py:420-517. Conservation du premier motif et nettoyage contrôlés.
- B08, tâche 010. Passage au successeur en 7,885 s avant expiration, aucune confusion de réponse. Après 61 s, le successeur atteint encore six PASS sur le même agent et la première demande arrive en 0,700 s. v303-expiry2.log:96-115 montre ABORTED et quick PASS 47,207 s sans paquet. Le motif d’attente ne change qu’à la première reprise puis reste identique à la seconde, voir B12.
- B09, tâche 012. Les cas @ et + sont couverts. Le défaut subsiste sur un fichier sans préfixe.

## Traçabilité et mandats

[Registre](../../cycles/003/missions.json) contrôlé par python tools/workflow.py --missions docs/stories/026/cycles/003/missions.json avant chaque délégation et avant verdict. Mandat prolongé à 17 h 03 avant échéance, [suivi ligne 20](../../cycles/003/suivi.md), plafond de v303 à 21 h 35. Tous les agents de validation ont travaillé en contextes distincts sans historique. Une place disponible, missions en série. Modèles et coûts non exposés. Lecture seule des agents, aucune substitution. Le coordinateur v303 a piloté les sondes locales et le connecteur, tenu le registre et rédigé le dossier. Seules les pièces d’audit, le registre, les tâches nouvelles et les sorties locales de build ont été écrites. Aucun commit du projet, envoi externe, changement de branche ou correction. Les dépôts et instantanés synthétiques étaient confinés aux fixtures. Vague 5 sans objet en audit.

Horaires de Paris, intervalles arrondis du lancement au retour, six minutes maximum par lecteur. Même base et mêmes critères que la matrice pour tous. Les identifiants locaux sont v303 suivi du suffixe du profil qa_.

| Vague | Missions et créneaux | Méthode et conclusion |
|---|---|---|
| 1 | perimetre 20 h 02–03, metier 03–04 | Git et recherche des exigences. Six critères et impact CI, aucun changement de parcours. |
| 2 | regression 04–05, architecture 05–06, robustesse 06–08, securite 08–09, performance 09–10 | Lecture du diff et des sources, sondes Python et mesures des journaux. B10 et B11, garanties de séparation et coût de reprise. |
| 3 | couverture 10–11 | Rapprochement des tests et assertions. Cas limites de la matrice à ajouter. |
| 4 | statique 11–13, execution 13–15, nonfunctional 15–16 | Python, Node, empreintes et rapports. Réserve initiale sur verify.gradle complétée par le connecteur. Inventaires CI-3 reconstruits indépendamment en mémoire et conformes aux trois empreintes. CI-2 en échec. |
| 6 | trace 16–17 | Huit empreintes IDE conformes. NO GO confirmé, B09 persiste, B10 et B11 distincts, B12 secondaire. |
| 6 | governance 17–18 | Registre valide, auteurs et lecteurs distincts, reprise unique de 012. Aucun dépassement observé. Les déclarations seules ne démontrent ni les permissions effectives ni l’historique des appels. |
| 6 | synthese 18–19 | NO GO indépendant, trois causes bloquantes, C2, C3, C5 et C6 étayés sur les essais réalisés. Décision confirmée par v303. |

## Revue humaine et supervision

Surveiller détection, attente, motif de blocage, nettoyage, durée de reprise et espace disque. Le courtier relit les paquets sous verrou, jusqu’à 125 Gio pour mille paquets de 128 Mio. Estimation, aucune campagne de charge prolongée. Coordonner la rétention avec la story 029. Vérifier les traces du courtier pour les marqueurs privés lors d’une prochaine campagne. La preuve de test issue d’un processus candidat reste déclarative. Aucune fusion candidate ni promotion validée.

Hors périmètre immédiat, anticiper la prochaine référence de confiance. La sonde skipped de ci/runner/probe.py:62-68 travaille sur le SHA figé bf0c614 sans gateway. Sur simulation d’une future référence contenant déjà ce module, le bloc shell répète l’inclusion et remplace les deux fichiers témoins dans la copie jetable, v303-vitest2.log:24-26. Isoler ce témoin avant de changer TRUST. Aucun fichier de 031 consulté ou transféré et aucune validation de cette story. Corriger le décompte historique des révisions de ci/README.md:186-188 à la livraison. Faire confirmer la portée transverse du contrôle de structure dans la spécification CI, car verifyModules vérifie la structure Gradle.

B12 est une réserve secondaire.

- Cause stable : ci.session.expired-reason

 Les trois causes suivantes bloquent la validation.

## Fiches ouvertes

- Cause stable : ci.evidence.pass-diagnostic
- Cause stable : ci.web.warning-path
- Cause stable : ci.admission.job-length

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B10](B10.md) | P0 | À corriger | story_realisation | Aucune | Garantir la relecture des diagnostics publiés |
| [B09](B09.md) | P1 | À corriger | fix_outillage | Aucune | Distinguer chemin Vitest et avertissement |
| [B11](B11.md) | P1 | À corriger | story_realisation | Aucune | Aligner la longueur du nom de job avant admission |
| [B12](B12.md) | P2 | À corriger | story_realisation | Aucune | Expliquer l’interruption après expiration de la session |

## Conversion et contrôle

v303planification, qa_planification, 20 h 20–21, même périmètre et révision. Contrôle préliminaire code 0, prochain numéro 013. Trois prompts créés, une tâche réutilisée sans écrasement. Aucun exemple HTTP nécessaire. Aucun lancement autorisé par cette conversion.

| Constat | Tâche | Décision | Responsable | Relecture |
|---|---|---|---|---|
| B10 | 013 | Création P0 | story_realisation | qa_robustesse |
| B09 | 012 | Réemploi P1 | fix_outillage | qa_regression |
| B11 | 014 | Création P1 | story_realisation | qa_regression |
| B12 | 015 | Création P2 | story_realisation | qa_robustesse |

Aucun prérequis entre fiches. Prévoir un seul auteur à la fois sur les fichiers partagés. Ordre 013, 012, 014, 015. Joindre impérativement la fiche B09 de cette édition au prompt 012 conservé, qui ne mentionne pas le nouveau témoin tests/warning/.test.tsx.

Depuis la racine, python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/026/validation/20261223-2019-bf0c614/index.md --strict et python .agents/skills/story-loop-fr/scripts/cycle.py plan 026 ont rendu 0. Profils et dépendances concordants, prochain numéro 016. Résolution de 53 tests ciblés sans exécution selon qa_planification. Aucun blocage de conversion. L’audit v303 débuté à 20 h 02 se termine vers 20 h 22, environ 20 minutes. Aucun début de correction ni clôture de tâche.
