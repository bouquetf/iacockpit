# Story 057 — Audit du 24 décembre 2026 à 13 h 00 — NO GO

Branche story/057-validation. HEAD, référence et candidat local sur b10e1de08fffccfe6e7b0a13e5ac4364c8db96b8. [Plan 003](../../cycles/003/plan.json), politique regressions-v1. Base historique des études 9664d2d antérieure à 056. [Audit précédent](../20261224-122129-b10e1de/index.md).

- Cause stable : validation.trusted-build.missing
- Blocage externe : oui

La clôture dépend de B01. Une action secondaire locale B07 reste possible indépendamment. Aucune relance du Jenkins partagé. Le mode complet local couvre les seules paires déclarées.

## Périmètre et critères

Depuis la racine Windows, git status --short --untracked-files=all, git diff --cached et git diff. Index vide, 8 modifications, 3 suppressions, 55 fichiers non suivis. Trois modules Python et leurs trois tests non suivis, appelant le comparateur 056. Deux skills de validation et [guide technique](../../../../guides/workflow.md) modifiés. Tâches 001 et 002 remplacées par leurs variantes -done, 003 ouverte, 004–008 terminées, cycles et audits locaux. Hors story, six écarts .idea dont suppression de db-forest-config.xml, profil local modifié et .name. Profil Git retenu dans les deux copies isolées. UI non applicable. Aucun impact Java, web, HTTP, autorisations applicatives ou migrations. Gradle, Checkstyle, npm, ESLint, packaging applicatif et navigateur exclus.

| Critère et risque | Contrôle et oracle | Résultat et preuve |
| --- | --- | --- |
| C1, comparaison biaisée | Apparier les entrées, phases et verdicts avant et après | Mesures ci-dessous, tools/test_validation_metrics.py:11,30,49,65 |
| C2, preuve périmée | À SHA fixe modifier dépendance, profil ou rapport, recalcul ciblé sans succès partiel | tools/test_validation_evidence.py:50,69,74,114,123 et test_validation_summary.py:213,305 favorables |
| C3, couverture | Comparer un changement isolé au complet, refuser la promotion locale et attester un build unique | test_validation_summary.py:240–304 favorable localement. B01 bloquant, voir [003](../../cycles/003/task-003.md) |
| C4, attente ou fuite | Deux attentes sans sollicitation, une reprise à réception, sortie expurgée et consultable | test_validation_summary.py:89–212 favorable pour la publication et la reprise. B07 sur perte ultérieure du rapport. Aucune instrumentation des missions CI |

## Contrôles et diagnostics

Réemploi des [reçus 008](../../cycles/003/task-008.md) et [006](../../cycles/003/task-006.md), JDK 25.0.5.1 et Python 3.13.7. Racine du worktree, sorties privées build/057/a308 et build/057/a308isolated. Aucune relance des suites.

| Contrôle et portée | Commande ou méthode | Code | Erreurs, avertissements, résultat |
| --- | --- | --- | --- |
| Python, CLI et structure | python -B -m tools.validation_summary --help puis python -B tools/workflow.py --story 057 | 0 chacun | 19 skills et 37 profils |
| Python, outils dont 056 | python -B -m unittest discover -s tools -v | 0 | final.log, 42 tests OK sans test ignoré en 45,932 s, 0 erreur. NativeCommandError de PowerShell sur la première ligne stderr de unittest |
| Python, cycles | python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts | 0 | 15 tests, 0 erreur selon reçu |
| PyCharm 2026.3.2 PY-263.9005.85, PythonCore et Pythonid 263.9005.85, Project Default Git | deux scans indexés, outils 056 et six ajouts | 0 chacun | de chaque côté 0 erreur, 2 avertissements, 6 faibles |
| Empreintes | python -B tools/diagnostics.py --target b10e1de --snapshot avant et après collecte | 0 chacun | start.json = end.json |
| Comparaison 056 | python -B tools/diagnostics.py --target b10e1de ../reference.json ../candidate.json avec chemins privés adaptés | 0 | comparison.json, new 0, worsened 0, unchanged 8, improved 0, resolved 0 |
| Synthèse | python -B tools/validation_summary.py --target b10e1de --reports ../reference.json ../candidate.json puis --full | 0 chacun | summary.json et full.json, pass, continue puis review, 1 appel par mode, aucun réemploi ni pending, promotion fausse |

Avertissements Python non quantifiés. Vérification du coordinateur par python -B -c (0), empreintes start/end et huit fichiers candidate-files.json conformes sur disque. Après la première collecte a308final (candidat 0f4504e9141991a8bad358d243da2a139e1cbc820db8fce13255908147269e46, code 0), le registre a changé, comme l’établit a308/registry-delta.log pour i308 et r308. Les reçus et noms de tâches ont également évolué. Le rejeu avec l’ancienne paire sur une nouvelle empreinte globale donne pending selon 006. Deux collectes sur le registre figé ont permis de trancher le doute. La première, build/057/inspect308.ps1 -Name a308audit (0), produit une comparaison et deux synthèses code 1. Référence 2 avertissements et 6 faibles, candidat 4 et 12, zéro erreur. 8 new et 8 unchanged, autres classes à zéro. Les huit occurrences supplémentaires reproduisent exactement les nœuds XML originaux des deux fichiers 056, à raison de deux copies de chacun. Deux sondes python -B - (0) ont comparé les journaux et les multisets de nœuds problem sérialisés. Un passage par fichier, référence égale aux deux côtés de a308final, candidat égal à deux fois cette référence. Deux PyTypeCheckerInspection lignes 174–175 de tools/diagnostics.py, un DuplicatedCode ligne 129 et cinq PyUnresolvedReferencesInspection lignes 82, 113, 133 et 152 deux fois de tools/test_diagnostics.py.

La collecte de récupération a308isolated (0) reprend prepare.py et check.py, même inspect.bat -v2, un répertoire système et une configuration séparés par processus, profil Git a8c3a0f7054049e799af13d895c5bce8be7562489f4be00a258a91726a2b81bd. Même empreinte globale et mêmes fichiers avant et après. Le tableau retient cette paire symétrique sans aucune suppression ni déduplication. Les huit alertes inchangées de 056 ne donnent lieu à aucune fiche. Conserver cette isolation pour les futures collectes. Cette revue confirme le résultat sur les sources inspectées à la collecte uniquement. Renouveler les preuves 056 sur tout nouveau candidat figé avant décision de confiance. Ne pas réutiliser cette paire comme succès sur un autre état global.

## Empreintes SHA-256 à la collecte

- reference a1ce929ba88c8bb412f99fd2a1b28621dd29f371dd4126f880b4280e8d74fcea
- candidate 38fd83a7231dc21b654e830d3357b159c66ba1b1c89ddf35b4fbe3b78c4f466d
- tool 7f5effba4da0fc825aa799e9bb3e4c50aec930e34f26e37f75a58fd3e26b0a38
- version 35bf215e859132e16745fb2667ce5f545eba20fba773711d140277c0a0cc6571
- profile 5fcc819d5de7bb2926a8fd680a6560e5901d8cdff7e0e037a5b1740916b43eb3
- scope bf67a2149fc53462f63aa580cd72d8cd49aa15b0abbbaa45421806d23e0b2c38
- tools/diagnostics.py bad676cdf2674364e2b850c015f0b4c11fb1897728798293f8f8cec052edb846
- tools/test_diagnostics.py e364fde2ee0176378e489b4dd27c49a41f26d8d489857115d81fb7e0cd05dc92
- tools/test_validation_evidence.py cb176e0f47c9f538954aafbdc909fcecb40542926c6c4d3ba3b278126652c655
- tools/test_validation_metrics.py 36d918b634533fee0179759651764ac9e2eff8463c5845da7f58e0cb4bd5443b
- tools/test_validation_summary.py 270c4143fd8be25be9fec8078b1afb0e04709635dfaa1659b03f1d51bccde576
- tools/validation_evidence.py 892221a507795a84f733b32cd3c101ae54c052dc1dd60ab38d66397e80c9c120
- tools/validation_metrics.py ff1af986176cbc9be4cf45bac4f2072cfa8521df017424c0a7fdda6ca712f2d5
- tools/validation_summary.py 349f1263b7eaa02fe34d8e508f8c7ea3fc9a54720283af5022d8cd784467d335

## Contrôles non fonctionnels

[Protocole](../../cycles/003/non-fonctionnel.md), Windows AMD64, Python 3.13.7. build/057/a308/bench/full.json et local.json, trois paires séquentielles, deux compilations synthétiques par phase en mode complet. Comparaison python -B -c (0), neuf paires de lignes de mêmes entrées, phases, scripts, commandes et résultats. Temps cumulés en ms, tokens et coûts indisponibles.

| Phase ou risque | Appels complet → cache | Réemplois | Durée complet → cache | Écart ou décision |
| --- | --- | --- | --- | --- |
| Défaut à froid | 6 → 6 | 0 | 126,63 → 141,75 | +15,12 |
| Correction | 6 → 3 | 3 | 128,02 → 83,60 | −44,42 |
| Rejeu à chaud | 6 → 0 | 6 | 134,06 → 13,73 | −120,33, seuil ≥ 1 appel évité atteint |
| Total | 18 → 9 | 9 | 388,71 → 239,09 | −149,62, 0 divergence |
| Confidentialité | tests de falsification et de non-divulgation | cache privé | droits du poste non mesurés | promotion refusée |
| Reprise | test_validation_summary.py:117,160,180 | zéro à vide | une à réception | B07 sur consultation uniquement |

Le rejeu optimisé va de 1,69 à 10,25 ms contre 40,47 à 49,52 ms. Latence exploratoire, aucun gain CI démontré. Surveiller p95, mémoire selon volume des rapports, taux de réemploi, attentes et erreurs SQLite sans contenu brut. Après interruption entre transaction et réponse, rapprocher manuellement les missions. Tester à terme deux notifications simultanées et le délai d’un verrou SQLite, sans en faire de nouveaux seuils de livraison.

## Conception et rapprochement

OCP, LSP et ISP, contrôle interchangeable et limité dans validation_metrics.py:59–64,109, contrats de concordance dans test_validation_evidence.py:106–123. SRP et DIP, EvidenceStore et adaptateur de mesure cohabitent dans validation_evidence.py:73–135. Séparer à terme le banc et le calcul d’empreinte limiterait les invalidations de stockage lors d’une évolution des mesures. DRY, Request.accepts et diagnostics.classify centralisent intégrité et régression. Pas de divergence métier repérée. KISS et YAGNI, transaction SQLite justifiée par la prise en charge unique. Aucun ajout spéculatif identifié.

B03 et B04, cas de cohérence et de cache facultatif couverts par la suite actuelle. B02, collecte disponible. B05, 53 nouveaux diagnostics disparus dans la nouvelle comparaison avec Git, sans régression résiduelle. B06, [007](../../cycles/003/task-007.md) et tests lignes 89 et 117 confirment review à la panne de publication puis reprise après réparation. B07 concerne une perte après publication réussie. Trois revues et deux sondes en mémoire convergent. La robustesse suggère P1 pour l’intégrité du lien, l’architecture une réserve mineure. P2 retenue pour la perte de consultation en attente sans faux succès ni consommation de reprise. B01 reste le seul obstacle de confiance.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |
| [B01](B01.md) | P1 | contrôle bloqué | story_realisation | 002 et 006 terminées | Attester le build unique du candidat isolé |
| [B07](B07.md) | P2 | à corriger | fix_outillage | Aucun | Écarter les liens perdus ou altérés pendant l’attente |

## Traçabilité et gouvernance

v303, audit du 24 décembre 2026 à partir de 12 h 49, plafond de 17 min. [Registre](../../cycles/003/missions.json) contrôlé via python tools/workflow.py --missions docs/stories/057/cycles/003/missions.json avant délégations et verdict (0). Le validateur a refusé la déclaration d’un chemin produit pour la planification. Déclaration rectifiée avant lancement, avis rédactionnel uniquement. Derniers mandats déclarés dans l’ordre prévu avant gel du registre. Contextes neufs, identifiants v303- suivis du suffixe du profil qa_, 3 min maximum chacun. Modèles et coûts non relevés. Outils de lecture locaux, Git et Python. Aucune écriture produit.

- 12 h 49–50, vague 1, perimetre et metier. Carte et critères ci-dessus.
- 12 h 50–52, vague 2, regression, architecture, robustesse, securite, performance. Pas de rupture de la CLI 056, B07 signalé et confirmé.
- 12 h 52–53, vague 3, couverture. Comparer les octets et pas seulement les chaînes de liens. Vérifier l’attestation de confiance.
- 12 h 53–55, vague 4, statique, execution et nonfunctional. 42 tests dont 26 de validation, aucun ignoré. Revue des ajouts Python en anglais, pas d’écart observé. Renouvellement #056 demandé sur registre figé. Vague 5 exclue en audit.
- 12 h 57–58, vague 6, governance puis trace. Aucun dépassement établi. Séparation des missions 307 et 308 et des relectures, 006 mutualisée avec 008. Le registre ne prouve pas l’isolation effective. Tentative 2 sur 2. B01 persiste depuis 001. Les mesures de compilation liées aux scripts inchangés ne mesurent pas la CI du nouvel état global. Les deux avis retiennent également le code 1 de a308audit avant examen des XML.
- 12 h 59–13 h 00, synthese indépendante. NO GO confirmé pour B01, B07 P2, comparaison isolée conforme. Revue humaine du justificatif et des écarts IDE hors story requise.

## Planification et contrôle final

v303-planification, qa_planification, 13 h 00 à 13 h 02. Contrôle préalable controle.py (0), prochain numéro 009. Une seule rédaction documentaire, aucun exemple HTTP applicable.

- B01 → réemploi de 003, P1, story_realisation et qa_trace après 002 et 006 terminées. Le prompt conserve son lien d’origine et son empreinte du plan 003. Attendre une attestation autorisée avant toute reprise.
- B07 → création 009, P2, fix_outillage et qa_robustesse, sans prérequis. Première intervention locale possible sur mandat distinct.

Depuis la racine, python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/057/validation/20261224-130035-b10e1de/index.md --strict (0), ordre 003 puis 009, prochain numéro 010. python -B .agents/skills/story-loop-fr/scripts/cycle.py plan 057 (0) confirme le même ordre. Les deux tâches sont disponibles au sens du graphe. Le graphe ne vérifie pas l’arrivée de la preuve externe.

Écritures limitées au registre, à cette édition, au prompt 009 et aux sorties locales de contrôle. Index Git vide, 8 modifications, 3 suppressions, 59 fichiers non suivis après les quatre ajouts documentaires. Liens, profils, huit empreintes des sources et empreinte de 003 vérifiés avec python -B - (0). Cette édition et 009 sont postérieures à la collecte, avec une nouvelle empreinte globale attendue. Aucune correction, nouvelle boucle ou publication.

Reprise ciblée sur mandat uniquement, `$validation-workflow-fr story 057 base b10e1de avec corrections fiche docs/stories/057/validation/20261224-130035-b10e1de/B07.md`.
