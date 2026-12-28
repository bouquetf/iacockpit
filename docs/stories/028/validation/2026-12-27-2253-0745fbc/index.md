# Story 028 UI · Audit complet du cycle 005 — GO avec réserves

Le suivi TEST relie les deux branches à leurs paquets, versions et rapports. Après arrêt du producteur, chaque instance a conservé ses données synthétiques propres. Aucune anomalie obligatoire ouverte. Les réserves portent sur les réponses lentes, la dépendance au balisage du bandeau et les vérifications exploratoires décrites plus bas.

La [revue de 002](../../cycles/005/task-002.md) clôt la dernière tâche après 001. La [tâche terminée](../../story/task-002-done.md) correspond au SHA-256 b1b358ba562aeaca3f08b7034c52dc7997f6b3e27497fdfe75acb32d1f0397cc du [plan 005](../../cycles/005/plan.json). Le maintien de 002 hors mandat en 004 expliquait l’incohérence du bilan antérieur. Les six tâches sont maintenant terminées. Ce verdict local ne qualifie ni une future révision rejouée ni une livraison.

## Candidat

Audit du 27 décembre 2026 à partir de 22 h 53 CET dans ., branche story/028, base et HEAD 0745fbc9305d2218b3541423e60d4cad73174a65. Les quatre documents figés en 005 correspondent octet pour octet aux documents actifs, [story](../../story.md), [conception](../../conception.md), [qualité](../../qualite.md) et [protocole](../../non-fonctionnel.md). L’ancienne base 7fba426 de la conception et de la qualité est dépassée selon [la revue précédente](../2026-12-27-2231-0745fbc/index.md). Sources des exigences [CI §5](../../../../specification/ci-cd-locale.md) et [NFR](../../../../specification/exigences-non-fonctionnelles.md).

Au départ, 93 lignes dans git status --short --untracked-files=all, aucune entrée indexée. git diff donne cinq modifications dans ci (README.md, __main__.py, evidence.py, service.py et test_broker.py), +105/−21. Neuf nouveaux fichiers sous ci dont le proxy test_proxy.cjs et deux classes Java TestDeployment et TestDeploymentTest restent hors index avec les documents de 028. Préserver ces onze fichiers lors de la préparation de livraison. Aucun fichier étranger repéré.

Recalcul SHA-256 local sans écart pour les 16 entrées de chacun des inventaires build/wave4/a5.json et v.json, les cinq de a6-summary.json et les seize pièces de build/final028/evidence-sha256.txt. Les matrices et résultats repris de l’édition précédente concernent ce même produit. Les dates, autorisations, diagnostics et statuts de tâche sont réévalués ici.

[B03](../2026-12-27-1635-0745fbc/B03.md) résolu par 005 après raccordement 006. Le [suivi](../../cycles/004/suivi.md) et le [reçu](../../cycles/004/task-005.md) distinguent les montages abandonnés de la qualification retenue. La revue indépendante #027 fait partie des entrées du succès complet. Les deux autorisations portent sur les empreintes des revues en TEST jetable. Le watcher déploie ensuite sans commande de promotion manuelle. Aucune autorisation de livraison.

Dans build/final028 (F), inputs.json rattache au socle 0745fbc les deux fichiers Java du dépôt synthétique e2c04c5. Le service hôte utilise le code local. Ce montage ne qualifie aucun commit de livraison. Recalcul local de chaque manifeste, archive et draft.json conforme à history.json. Pipeline 027, trois SUCCESS, deux bascules. Les entrées ACTIVE sont historiques.

| Job et tentative | Révision testée | SHA-256 du paquet contrôlé avant et après démarrage |
|---|---|---|
| main 2, ed37fa1e880045ff961a7e6c56bd0d9a | 908aea505621d9cc756751a081dd16e8c31b03f9, combinaison de 9d2e3bd5 et e196cb70 | 450631fb4d5a9e09d780b875d5be2ebb314ee895b78fc80cafdc5b482bb70932 |
| review 1, e0b63ca4959f421aa2240e176ca6f8cc | 3b568fcdcddf8dd5bf171469141a3bfaacfc47c1, avance rapide | 8546112a296010b86ae0763f361e728a6f886d140a8a5fe6b7171a4fc7c3c7ea |

## Matrice métier

H désigne F/handoff.py et handoff.log, J désigne F/jenkins.log. Dans build/wave4, S désigne a6-final.log et a6-summary.json, D désigne a5-probe.log. Les sondes S et D à reçus simulés complètent la qualification réelle H.

| Critère et tâches | Attendu | Observation et preuve |
|---|---|---|
| C1 002 | TEST, tentative, SHA, rapports et aucune livraison | D, deux sentinelles par liens clavier, une propre à chaque branche. ci/dashboard.py 25–59 et TestDeployment.java 13–41. Aucun appel de fusion ou déploiement personnel. |
| C2 002 004 005 006 | Instance indépendante du producteur | H 119–138, mêmes conteneurs sains après arrêt du contrôleur. Réseaux dédiés dans ci/deployment_runtime.py 91–139. |
| C3 001 005 006 | PASS complet automatique seulement | H, deux scans sans reçu, refus des pièces altérées avant tout démarrage, puis deux démarrages du watcher. ci/service.py 29–57. |
| C4 002 003 004 | Ports et données isolés | D, 127.0.0.1 ports 57635 et 57671. H, URL distinctes et lecture de la seule sentinelle attendue après arrêt. |
| C5 002 003 | Santé, version et fumée avant bascule | D, refus des trois échecs et maintien de la version saine. ci/probe_deployment.py 166–199. H, sondes après arrêt. |
| C6 001 002 005 006 | Retard rejeté, branches simultanées | H, exclusion de 9aed0072, projet propre à chaque tentative. S, révision supplantée pendant la fumée. |
| C7 001 002 005 006 | Composant quarkus-app exact sans reconstruction | H, identités du tableau et contrôle runtime.version sur package.tar. D, refus du paquet incomplet. |
| C8 001 002 005 006 | Rejeu unique et contrôle de la pointe | H, deux scans concurrents après activation et décisions rejouées sans nouvel appel start. ci/deployment.py 180–192, latest et tips sous transaction. S, tête modifiée avant activation. |

## Obligations non fonctionnelles

| Identifiants | Critères et tâches | Attendu, constat et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 | C1 002 | Clavier, focus et noms accessibles vérifiés dans D et screens-live.log, détails UI ci-dessous. |
| NFR-A-004 NFR-A-005 NFR-A-011 | C1 C5 002 | Refus explicite, contraste supérieur à 4,5 et aucune violation axe observée. |
| NFR-E-001 NFR-E-007 | C1 002 | Bureau et parcours essentiels Playwright, D et screens-live.log. |
| NFR-S-002 NFR-S-004 NFR-S-006 | C2 C4 C5 001–006 | J zéro fuite de marqueur, S stderr masqué, H corrélation par tentative et SHA, sentinelles isolées. |
| NFR-R-001 NFR-R-002 NFR-R-003 | C5 C6 C8 001 002 005 006 | S, interruption et conflit de reçus. H, rejeu concurrent sans écrasement ni duplication. |
| NFR-R-004 NFR-R-005 | C5 001 002 003 006 | S, nouvelle tentative après refus et état récupéré. D, défauts de sonde. a5-jenkins.log, reprise de l’observateur. |
| NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 | C1–C8 001–006 | Comparaison ci-dessous, conception, verifyModules et régressions B01/B02 dans S, a6-before.txt puis S pour le raccordement. |
| NFR-C-002 NFR-C-003 | C2 C6 001 002 005 006 | J, intervalles en ms main [1798405707306,1798405976299) puis [1798405976551,1798406370412), review [1798405707306,1798405976372). Pics 1 par branche et 2 global. |
| NFR-C-006 NFR-C-007 NFR-C-008 | C1 C3 C7 001 002 005 006 | F, draft.json et summary.txt par job. H, refus de substitution et relecture hors ligne après arrêt, rapprochement avec les archives après démontage. Les échecs FAIL et BLOCKED sont relus séparément à 80 et 120 colonnes dans S, ci/test_broker.py 1087–1096 et 1600–1615. |
| NFR-C-010 NFR-C-011 | C2 C4 C6 001 002 004 005 006 | J, isolation simultanée et zéro résidu. H, inventaire TEST vide avant lancement et après retrait, D, conteneurs, volumes et réseaux absents aux deux bornes. |
| NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 | C1–C8 001–006 | Exigences de la story et du protocole conservées, exclusions et explorations motivées. |
| NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009 | C1–C8 001–006 | Réemploi après comparaison des entrées, assertions et rapports. Pas de nouveau défaut antérieur étranger identifié. |

E5 et E6 sans objet sur le suivi en lecture seule. S1, S3 et S7, aucun droit projet, passerelle métier ou contrat associé modifié. Les refus du proxy TEST restent couverts. Arrêt concurrent de l’infrastructure complète et exploitation de la flotte relèvent de la recette CI globale. Pas de nouveau seuil de performance. J et capacity.jsonl, 123 relevés, 59 et 112 ms pour détecter les deux candidats retenus, durée Jenkins maximale de 394,052 s et durée cumulée des étapes mesurées de 339,751 s au maximum. Pic d’intervalle de 4,07 cœurs pour une cible indicative de 4, mémoire runner jusqu’à 2 692 411 392 octets, /tmp jusqu’à 865 640 Kio. Aucun OOM rapporté, pics entre mesures inconnus. Séries froid/chaud exploratoires non établies.

## Diagnostics et vérifications reprises

Le plan 005 applique errors-v1. Le coordinateur a actualisé la comparaison avant cet index. F/control-4a18d14e46/reuse.json et summary.json documentent la vérification des sources contre 908aea50, puis python -B tools/validation_summary.py --target HEAD --policy errors-v1 avec --reports pour les quatre paires. Référence 4f3b0bad52d583979c7b80eae70ab30255b73783f898cefbbe9a7023ac3ea45a et candidat 4a18d14e46ccfe2ca6e869d505031bc950b03ef99ba2f611eb71ed5c14fb1e1d. Résultat pass, continue, 4 appels sur 4, aucun pending, full=false, promotion=false. Les 28 avertissements javac sont informatifs. La création du présent document modifie l’empreinte globale et impose son actualisation par le coordinateur avant utilisation ultérieure.

| Outil, profil et couverture | Commande depuis la racine et preuve | Code référence/candidat | Diagnostic |
|---|---|---|---|
| javac 25.0.5.1, Gradle 9.9.4 build.gradle.kts, 70 fichiers | .\gradlew.bat --offline compileJava compileTestJava checkstyleMain checkstyleTest --continue --warning-mode all, build/wave2/v2-reference-gradle-ok.log, build/wave4/v-gradle-ok.log, F/diagnostics.log | 0/0 | 0 erreur, 0 puis 28 avertissements classfile Vert.x rattachés à TestDeployment, tous nouveaux et aucun aggravé. Journal brut de compilation, 26 GenIgnore et 2 VertxGen, distinction perdue dans la normalisation. Avertissement natif externe du lanceur Gradle séparé. |
| Checkstyle 10.26.1 config/checkstyle/checkstyle.xml, 70 | même commande et XML main/test | 0/0 | 0 erreur et 0 avertissement |
| TypeScript 5.9.3 web/tsconfig.json, 40 | npm.cmd --prefix web run check, build/wave4/v-check.log | 0/0 | 0 erreur et 0 avertissement |
| ESLint 10.17.0 web/eslint.config.js, 28 | npm.cmd --prefix web run lint, build/wave4/v-lint.log | 0/0 | 0 erreur et 0 avertissement |
| JetBrains Project Default | recommandé, non mesuré | inconnu | inconnus, faibles compris |

## Suites et UI

Réemploi contrôlé depuis la racine sans nouveau service. Le mandat exclut Docker et suites complètes non réservées. Les piles sont retirées.

- Python 3.13.7, python -B -m unittest ci.test_deployment ci.test_broker ci.test_deployment_runtime, code 0, 106 tests en 115,835 s, S. node --test ci/proxy.test.cjs, code 0, 3/3 antérieurs sur proxy inchangé, build/wave2/a4-node-green.log. Suites auxiliaires antérieures, build/a028-extra-granted.log 58/58.
- .\gradlew.bat quarkusBuild, a5-package.log, succès en 25 s. python -B -m ci.probe_deployment, D, 1 OK en 88,121 s. Codes numériques non inscrits dans ces deux journaux. python -B -m build.wave4.a5-live BuildTests.test_targeted_builds_after_observer_restart, a5-jenkins.log, code 0, 1 OK en 365,178 s.
- python -B build/final028/probe.py, check028.py, keep.py, integrity.py et handoff.py avec les deux revues du suivi, codes 0 selon le reçu 005. Refus intermédiaire attendu des pièces altérées. Deux dossiers `F/archives/<tentative>` dont combined pour main. Sur chacun, sh /opt/step.sh pour quick, java, web, contract et build, codes 0 dans les JSON. 141 tests Java sur 18 suites, aucun échec ou omission, Flyway et quatre contrôles de frontière, 80 tests web, 40 entrées du client identiques et paquet Quarkus. Avis JVM et générateur consignés dans les rapports.
- Chromium en environnement isolé, Playwright test --config=browser.config.cjs, code 0 par paquet. Chaque package.json atteste le même SHA-256 que H, 47 cas passés et 14 analyses axe 4.14.1 sans violation ni indéterminé, sommes revérifiées dans chaque JSON. Ces essais avant activation ne démontrent pas le bandeau en TEST.
- Navigation au pointeur sur suivi simulé vide, attente, refus et actif. Chromium 161.0.8219.4, Playwright 1.66.1, 1280 et 390 × 844. node build/a028/screens.cjs, code 0 antérieur. Clic rapports, Health check failed visible sur échec, retour All attempts au clavier, focus de 3 px. 14 analyses sans violation ni indéterminé, build/a028/screens-live.log.
- Clavier sur deux instances de D après arrêt du contrôleur jetable distinct du producteur. Chromium 320 × 800, Tab puis Entrée sur Reports for attempt et Open TEST, focus attendu observé, Build PASS, région Test deployment, SHA et sentinelle par branche. Aucun débordement ni violation axe, résultats incomplets non exportés par ci/probe_dashboard.cjs. Contrastes sur blanc calculés à 18,10:1 pour #161616 et 9,31:1 pour #003dab. H vérifie le bandeau par HTTP et les rapports hors ligne après arrêt du vrai producteur. Aucun parcours navigateur unique après cet arrêt. Clic sur Open TEST aux deux grandes largeurs, dimensions tactiles, historique, Maj+Tab, masquage du focus, zoom natif, autres moteurs et lecteur d’écran sans preuve directe. Ces limites exploratoires ne permettent aucune certification WCAG. Aucun obstacle essentiel observé.

## Conception et risques secondaires

SRP et DIP, le suivi lit le registre, le service appelle le journal et injecte le moteur. OCP, LSP et ISP, cinq opérations du protocole Runtime couvrent implémentation Docker et double de test, y compris les refus et retraits. DRY, promotion.decision fait autorité, y compris avant activation. La sonde de version dépend du texte HTML exact de TestDeployment.java 38–40, fragilité à surveiller lors d’une évolution du bandeau. KISS et YAGNI, contrainte d’unicité ACTIVE, transaction de bascule et seul composant quarkus-app. Pas de cycle Java détecté. Tests, code et commentaires en anglais et guide technique en français.

Sans test-runtime.json, aucune mise en file. Les codes de promotion sont conservés. Le proxy exige volontairement Origin pour les mutations, y compris hors navigateur. Vérifier ce point lors de la rédaction du guide. Les listes explicites d’en-têtes excluent les cookies et les autorisations, une assertion dédiée serait utile. Les droits du registre privé relèvent de l’opérateur selon ci/README.md 322–330. Aucune mesure des permissions du poste.

Exploration de robustesse, ci/deployment_runtime.py 59–65 et 139–147. Les délais contrôlent l’inactivité. Une réponse lente mais continue pourrait prolonger STARTING et retarder la branche suivante. Scénario suggéré avec horloge simulée et fragments toutes les deux secondes, observer la durée, la conservation de ACTIVE et le traitement de l’autre branche. Aucun échec démontré ni budget absolu fixé par la story. Surveiller les durées, refus, reprises et nettoyages. Les évolutions éventuelles de délai ou de contrat HTML sont à discuter séparément.

La mesure J couvre les jobs Jenkins. « No approval inferred » décrit la fermeture de la fenêtre sans décision implicite. H lignes 5–22 impose séparément les deux condensats sur cette même pile. La capacité TEST en charge reste inconnue. Le suivi relit les deux historiques complets par requête et la file peut être relue plusieurs fois par branche. Coût mémoire estimé linéaire en historique par requête, paquet borné à 128 Mio hors copies et extraction. Surveiller la mémoire et l’intervalle entre scans.

## Traçabilité, gouvernance et décision

Le [registre 005](../../cycles/005/missions.json) attribue audit028 à story_validation pour 15 minutes. Contexte neuf distinct des auteurs. Quatre places occupées au contrôle de disponibilité. Passes locales séquentielles, sans sous-délégation ni nouvelle exécution des services. L’indépendance repose sur les avis déjà obtenus pour le même produit, [registre antérieur](../2026-12-27-2231-0745fbc/missions.json), et sur les contrôles favorables r282 (qa_securite) et inc282 (qa_increment) de 002. Les passes locales ne constituent pas de nouveaux avis indépendants. Modèles, coûts et durées individuelles inconnus. La racine verrouillée ne contient pas .iaflow/project.yaml. Aucun service ni liaison IAFlow utilisé.

- V1 périmètre et métier, inventaires et C1 à C8 rapprochés du point 5 de la spécification.
- V2 régression, architecture, robustesse, sécurité, performance, navigation et accessibilité. Revue du déclenchement dans ci/service.py, du dernier contrôle de pointe et des transactions de ci/deployment.py, des réseaux et sondes dans ci/deployment_runtime.py, du proxy et des états du suivi.
- V3 couverture, assertions de rejeu, refus et séparation, parcours distincts des liens sur données simulées et réelles. Matrices ci-dessus.
- V4 statique, exécution, non fonctionnel et deux revues UI. Relecture de S, D, H, des statuts PASS de chaque étape archivée et des compteurs Java, web et Playwright par paquet. Le contrôle de chaque archive, manifeste et revue est fondé sur les octets locaux. Les codes et mesures historiques restent ceux des reçus. V5 exclue en audit.
- V6 trace, les 27 exigences du protocole et les huit règles W sont rapprochées manuellement. Gouvernance, aucun dépassement relevé dans les preuves ni écriture produit par cette mission. Les registres déclaratifs ne mesurent pas l’isolation effective. Synthèse, aucun blocage subsistant ni dérive du produit entre les cycles 004 et 005. Réserves facultatives à examiner en revue humaine avant livraison.

## Fiches ouvertes et tâches

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|

[B01](../2026-12-27-1333-7fba426/B01.md) → 003 et [B02](../2026-12-27-1333-7fba426/B02.md) → 004 restent résolues selon les tests de régression S et les fichiers inchangés. B03 → 005 après 003, 004 et 006 est confirmée par H. Aucune réouverture, fiche, conversion, tâche disponible ou commande de reprise. Le prochain numéro libre reste 007. Aucune correction, publication ou modification des référentiels.

À 22 h 55 CET, après environ trois minutes de mission, contrôle local de publication depuis la racine. python -B .agents/skills/validation-tasks-fr/scripts/controle.py sur cet index, puis --strict, python -B tools/workflow.py --story 028 puis --missions docs/stories/028/cycles/005/missions.json et git diff --check ont tous rendu 0. Ordre vide, 007 libre. Tous les liens directs existent. Seul cet index est ajouté, 94 lignes d’état Git au total.
