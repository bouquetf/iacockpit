# Story 001 — Audit UI du cycle 020 — GO avec réserves

Les six critères et les contrôles obligatoires sont étayés sur le contenu local complet. Aucun P0/P1 ni risque important non résolu identifié selon les décisions du cycle 020. Le commit seul ne reproduit pas cet état. Les réserves portent sur les inspections, le WARN bêta OpenAPI 3.1 accepté, la reprise après perte d'une réponse PATCH, les compléments manuels UI et les précisions documentaires. Avant livraison, contrôler les huit fichiers src et web hors Git.

Le 22 décembre 2026 à partir de 01 h 04, audit complet de la [story 001](../../story.md) avec UI sur F:/work/Current/dev/iacockpit, branche story/001-projets-actions, base commune master 494158bbca867727b8e539cac36f518aaf73cdf3, HEAD a9341fcf7ce4d0672fcff40295186fa7f10cce96 et travail local. [Mandat](mandat.md), [règles du cycle](../../cycles/020/qualite.md), [preuves](../../cycles/020/suivi.md), [édition précédente](../20261222-003643-a9341fc/index.md).

## Cible et précautions de livraison

Comparaisons git status --short --untracked-files=all, git diff --cached, git diff, git diff 494158b. De master à HEAD, 507 ajouts et 21 modifications. Depuis la base sur disque, 489 ajouts et 49 modifications suivies. État initial de 476 lignes, dont deux ajouts indexés .idea/db-forest-config.xml et jpa.xml, 75 modifications et 20 suppressions avec homologues terminés hors Git. Aucun changement de ces fichiers ni du profil local modifié extérieurement. Hors attribution, plan, spécifications, autres stories, ADR, guide workflow et outillage transversal.

Inclure à la livraison les huit fichiers src et web non suivis, notamment IfMatch.java requis par ActionResource:15 et ProjectResource:24, les trois nouveaux tests Java, les trois tests web et le README généré. Conserver les réglages SQL et profils HTTP synthétiques attribués, dont l'exemple de la tâche 002. Aucun test sur un clone du seul commit. Le patch build/validation/correctifs001-020.patch de 45 fichiers est identique à 018, SHA-256 5C33B0DD96FA827672345D9862EDCDA6591BBCD0B9AEF285D4A08315E19D1910, git apply -R --check code 0. Comparaison SHA-256 indépendante de 173 entrées du manifeste inspect019/retry/manifest.json pour src, web, configuration, build, guide et exemples HTTP, zéro différence après rapprochement des renommages.

## Critères et résultats

| Critère | Action, risque et résultat obtenu | Preuve |
| --- | --- | --- |
| C1 saisir et modifier | Créer deux projets et leurs actions, modifier, recharger et resélectionner. Valeurs retrouvées et brouillons séparés | ProjectList.tsx:24, ProjectEditor.tsx:38, ActionForm.tsx:112, workflow.test.ts:209,285,343 |
| C2 identité et planification | Changer l'état, conserver UUID et planification indépendante | ActionService.java:105-178, ActionServiceTest.java:71, workflow.test.ts:343, ActionResourceTest.java:883 |
| C3 relier | Avec deux projets, lier au second sans duplication ni changement du principal. L'E2E est complété par les assertions du service | ActionService.java:205-225, ActionServiceTest.java:43,56, workflow.test.ts:421-440 |
| C4 autoriser et tracer | Refus avant restitution, aucune divulgation au rejeu. Acteur, date, objet et valeurs au succès en transaction | SecurityGateway.java:21-25, DefaultGatewayTest.java:68-113, AuditLog.java:12-36, ActionResourceTest.java:593-630,679-713 |
| C5 rejouer et protéger | Répéter une clé sans doubler une mutation, conflit 409 si contenu divergent. Deux écritures concurrentes 204 et 412 avec audit unique | IdempotencyService.java:43-55, ui.test.ts:535-590, ActionResourceTest.java:131-206,287-321 |
| C6 attendre confirmation | Écriture retardée, refusée ou réponse perdue. Pas de succès anticipé, saisie récupérable et confirmation après réponse positive | ProjectEditor.tsx:38-47, ProjectDetail.tsx:145-158, project-editor.test.tsx:88, ui.test.ts:535,809 |

## Conception et compatibilité

- SRP et DIP. ActionService.java:189-194 connaît la requête Panache de contrôle concurrent. La déplacer à terme vers ActionRepository limiterait le couplage aux tests de persistance. Préserver l'ordre du contrôle et du flush aux lignes 255-258.
- DRY et KISS. IfMatch.java:12-24 centralise la syntaxe mais la comparaison nullable se répète dans ActionService.java:117,212,238 et ProjectService.java:89. Les entrées REST imposent la précondition. Une future mutualisation avec type primitif doit conserver le rejeu avant comparaison et la relecture SQL spécifique.
- OCP, LSP, ISP. AuthorizationService.java:5-6 expose une seule décision substituable, injectée dans SecurityGateway.java:12-25. DenyAllAuthorizationService.java:15-23 refuse une opération inconnue. DefaultGatewayTest.java:68-111 distingue refus et rejeu local.
- YAGNI. ActionForm.tsx:40-43 guide le choix des états. ActionState.java:9-15 et ActionService.java:137 font autorité. conflict.test.tsx:31,60 couvre les états terminaux. Pas de nouvelle abstraction requise.
- Aucun client existant sur master. Rejeu d'une clé historique sans acteur depuis V1.3, réponse vide 404 sans mutation. Avec acteur, ancien format et 201 conservés avec JSON, ETag et Location, ProjectResourceTest.java:78-106. Lignes simulées après migration. Pas de preuve de montée complète sur une ancienne installation peuplée.
- Relecture ciblée de la langue du code, tests et commentaires des modifications. Aucun changement de l'historique, pas de revue ligne par ligne des artefacts générés.

### Améliorations facultatives hors des critères figés

Le risque de reprise déjà documenté en 019 demeure une réserve d'ergonomie P2. Après un PATCH action enregistré dont la réponse 200 se perd, ActionForm.tsx:92-120,132-140,195 réémet avec une nouvelle clé. Le 412 protège la révision et le brouillon, mais l'interface peut attribuer le changement à tort à un tiers. Aucun doublon à clé identique, écrasement ou succès anticipé déduit. Pour étendre la reprise transparente, interrompre le premier 200 au proxy, vérifier UUID, révision +1 et audit unique, puis tester une clé conservée comme dans ProjectEditor.tsx:78-82 et une attribution neutre. Scénario non rejoué.

Préciser à la prochaine revue du guide technique (lignes 54 et 232) la distinction entre espaces ordinaires et U+00A0. workflow.test.ts:64-115 et la tâche 064 distinguent explicitement l'API qui accepte ce dernier seul et l'UI qui le refuse à la création et permet le renommage via UUID. Ne pas changer le contrat. Envisager un repère de projet principal depuis un contexte lié (ProjectDetail.tsx:96-119). Le guide distingue déjà sauvegarde et liaison, à vérifier aussi dans l'ordre sauvegarde puis liaison.

## Exigences non fonctionnelles

Les mêmes budgets qu'en 019 s'appliquent. Aucun seuil de latence ou délai de reprise ajouté après observation.

| Famille | Contrôle, preuve et suite |
| --- | --- |
| Volume et supervision | ActionResourceTest.java:483-541 avec statistiques Hibernate sur 1, 10 et 100 liens, deux requêtes préparées avec ou sans liens, une en cas de projet inaccessible. Pour les mutations, checkProjects dans ActionService.java:62-69 peut demander 1 + D lectures à froid pour D projets distincts hors action et rejeu. Collections et rendu linéaires. À explorer à 1, 100 et 1 000 liens avec allocations, p95 après préchauffage, attentes du pool et verrous. Surveiller 409, 412, rejeux et 5xx sans contenu utilisateur. Pas de mesure de saturation ni de télémétrie métier dédiée |
| Intégrité et reprise | PostgreSQL jetable, quatre migrations, verrou par clé et audit transactionnel. AuditLogTest.java:25-58 couvre insertion et annulation. Complément possible après flush avant sauvegarde de la clé, vérifier annulation complète et reprise unique. Pas de restauration de volume chronométrée |
| Confidentialité | Identité locale unique. Les noms et titres figurent dans l'audit, descriptions non reproduites, ActionResourceTest.java:706-713. Protéger les réponses stockées et les journaux. Avant changement de fournisseur, tester un acteur nul et un refus sans identifiant, SecurityGateway.java:22-24 et UnauthorizedExceptionMapper.java:18. LocalActorProvider.java:19 construit toujours l'acteur. Pas de sondage externe des dépendances |
| Portabilité et maintenance | Build local, contrat sur deux copies et contrôles IDE détaillés ci-dessous. Pas de validation CI distante. Conserver les mesures de contrat à chaque changement de générateur |
| Accessibilité | Chromium en pile isolée, scénarios, limites et contrôles humains ci-dessous |

## Contrôles sur l'état local a9341fc

Commandes à la racine. Preuves sous build/validation, codes dans commands020.log, a20052/final/codes.log et le suivi 020. Lecture indépendante des journaux, sans nouvelle exécution des suites. Les groupes Java se recouvrent.

| Outil, méthode et version | Résultat et preuve | Erreurs et avertissements |
| --- | --- | --- |
| Java 21, .\gradlew.bat test --tests avec *ResourceTest, puis *GatewayTest avec *ActionResourceTest et *ProjectResourceTest, puis *ActionServiceTest | 0 chacun, XML resource020-results, gateway020-results, service020-results. 64, 83 et 3 tests, aucun ignoré | 0 erreur. JVM de test, voir ci-dessous |
| Gradle 9.9.4, .\gradlew.bat build --warning-mode all | 0, build020.log, 47 s. Deux tâches exécutées, 16 à jour dont compileJava, compileTestJava et packaging. 13 suites et 98 tests réexécutés sans échec ni omission dans build020-results. IntegrationTest et NativeTest sans source | 0 erreur ou avertissement projet. OpenJDK signale la limitation du partage de classes après extension du classpath de démarrage, sans impact constaté |
| Checkstyle 10.26.1 via checkstyleMain et checkstyleTest | 0, à jour. build/reports/checkstyle/main.xml et test.xml, 39 et 18 fichiers | 0 et 0 |
| Node 24.22.1, TypeScript 5.9.3 et ESLint 10.17.0, npm.cmd --prefix web ci puis run check et run lint avec même préfixe | 0 sur A et B, a20052/final. Installation initiale bloquée EPERM, reprise hors ligne autorisée. tsc --noEmit et lint --max-warnings 0, généré hors lint | 0 et 0 après reprise |
| Vitest 4.1.12 et Vite 7.3.8, même préfixe avec test puis run build | 0 par commande sur A et B, 74 succès sur neuf fichiers par copie | 0 et 0 |
| OpenAPI Generator 7.28.0, même préfixe avec run generate:api | 0 sur deux copies, compare.log et contract.log. 35 fichiers identiques entre A, B et la livraison, sept chemins, origine courante préservée. Témoins 018 recomparés, deux écarts ProjectDTO et trois avec serveur explicite dans scenarios.log | 0 erreur, WARN bêta 3.1 dans les deux journaux ligne 5. Réserve explicitement acceptée compte tenu des vérifications |
| Compose et Playwright 1.66.1, docker compose config --quiet puis powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 | 0 pour les deux. Une exécution par ui20. ui020.log:285-299, 37 succès en 32,3 s, zéro ignoré ou instable. Pile, réseau et images retirés, couches Docker réutilisées | 0 erreur et 0 avertissement produit relevés. Progression sur stderr |
| Python, version inconnue, python -B -m unittest discover -s DOSSIER | Quatre codes 0 en 012, python012-1 à 4.log, 3 + 12 + 4 + 4 tests sur tools, story-loop-fr et deux copies story-docs, scripts inchangés | 0 erreur, avertissements inconnus |

## Revue des inspections et requalification

Décision utilisateur du 22 décembre limitée à 001. Erreur du périmètre, P0/P1, risque important y compris insuffisamment expliqué ou preuve indispensable manquante bloquent. Les diagnostics gardent leur sévérité d'origine. Le classement précédent des fiches dépendait du zéro avertissement brut. Les mesures ne sont pas cumulables entre moteurs.

| IntelliJ IDEA 2026.3.2 IU-263.9005.84, état local a9341fc | Erreurs | Avertissements | Faibles | Méthode et limites |
| --- | --- | --- | --- | --- |
| Projet entier 018 | 2 | 188 | 37 | Project Default actif a8c3a0f7, export interactif de 17 XML, ide018/summary.json et all-alerts.json. Code inconnu. Inclut 55 747 TYPO, 64 GRAMMAR_ERROR et 53 STYLE_SUGGESTION comptés séparément |
| Dont Java | 0 | 136 | 0 | 55 applicatifs et 81 tests sur 31 fichiers. Analyse à la volée java019.json sur 57 fichiers sans diagnostic, code inconnu |
| Dont web, scripts et exemples actifs 018 | 0 | 0 | 0 | Exemples avec sélection des environnements synthétiques. Après renommage, http020.json signale neuf WARNING pour sélection absente, huit sur 051 et un sur 052. Resélectionner task-051 et task-052 dans Run with si nécessaire, sans requête envoyée |
| Dont liens historiques | 0 | 40 | 0 | ide018/link-targets.json, 21 cibles renommées présentes. Les clôtures ultérieures peuvent affecter d'autres liens historiques. Aucun effet sur le produit |
| Dont fichiers extérieurs | 2 | 12 | 37 | Les deux ERROR de thème talk-deck, huit WARNING et 34 faibles dans les skills, trois faibles de workflow-dev.html restent à leurs propriétaires. Quatre références de schéma openapitools.json racine vers node_modules, sans effet sur la génération dans web |
| Copie isolée restaurée 019 entière | 2 | 881 | 58 | inspect019/retry/report.json, profil versionné e52b2c3d, inspect.bat -v2 code 0 après reprise, 947 fichiers et 932 chemins rapportés, 57 Java. Temurin 21, JUnit, CDI, Quarkus et JPA, import Gradle et indexation consignés dans log. Premier essai non retenu après délais TS et conflit Python |
| Dont Java restauré | 0 | 52 | 0 | java-restored.json, 40 production et 12 tests. Témoin négatif ActionResourceTest:920 à 54, deux alertes attendues, code 0 |
| Dont web restauré | 0 | 34 | 25 | restored-rows.json, copie sans node_modules. 21 dépendances, quatre références de schéma, sept symboles et deux sélecteurs inutilisés. 18 références JS et sept modules faibles |

La copie isolée sans configuration privée ajoute 31 alertes JPA et le contexte documentaire de la copie comporte notamment 264 alertes de variables et 511 liens Markdown. Les sept symboles web concernent cinq méthodes du service TypeScript (normalize-client.mjs:18-23) et deux membres du runtime généré. Les sélecteurs success-message et sr-only ne sont pas utilisés. Ni effet de bord ni échec du typage, du lint, des appels de génération ou des assertions concernés sur les copies installées. L'export actif et la copie se complètent, sans démontrer l'équivalence des moteurs. Aucun changement de profil. Écart de configuration HTTP et reconnaissance des injections à étudier avec le propriétaire si utile.

Les 115 WARNING Java « unused declaration » sans identifiant technique de ide018/export/.xml (69 tests et 46 production, 81 méthodes, 25 classes et neuf champs) ne se reproduisent pas sur copie. Les 20 unused et SameReturnValue communs aux lots sont détaillés ci-dessous. Les tests exécutés et les usages indirects attestés ne justifient aucune suppression. Les alertes absentes sur copie ne sont pas déclarées corrigées.

## Suivi des fiches de 019

Les huit tâches sont clôturées. Les contrôles et les décisions de 020 permettent de lever les anciennes priorités fondées sur le seuil brut. Les références aux reçus ci-dessous détaillent les auteurs et relecteurs indépendants.

| Constat | Tâche | Preuve et portée |
| --- | --- | --- |
| B14 | [047](../../cycles/020/task-047.md) | Les huit alertes initiales sont absentes. Douze communes aux deux lots portent sur dix champs injectés, une constante CsvSource et un retour de test fixe. junit018/report.json et 98 exécutions confirment les usages |
| B15 | [048](../../cycles/020/task-048.md) | Six champs persistés et trois getters Jackson. framework018/orm.txt et result.txt, usage synthétique de setInstance. Aucun retrait justifié |
| M29 | [051](../../cycles/020/task-051.md) | IfMatch.java:12-24 et entrées des deux ressources. À révision 12, 400 malformé, 428 absent et 412 périmé sans mutation, ETag, liens et audit préservés, puis succès et rejeu. ActionResourceTest.java:403-416 et InputValidationAssertions.java:46-50 |
| M30 | [052](../../cycles/020/task-052.md) | Deux exécutions complètes du guide, contrat et fichiers conformes. WARN conservé selon décision spécifique |
| M35 | [059](../../cycles/020/task-059.md) | Huit couples explicites, six commandes étrangères refusées. DefaultGatewayTest, 17 succès. ReplayAssertions.java:16-73 contrôle absence de fuite et intégrité |
| M36 | [060](../../cycles/020/task-060.md) | LocalBindingTest et a20060/ports.json, six rendus dont deux publications générales rejetées par le contrôle. Boucle locale par défaut, surcharge possible. UI sans publication |
| M37 | [061](../../cycles/020/task-061.md) | AuditLog.id Integer IDENTITY conforme à SERIAL, key013 sur copie neuve et historique, deux tests d'audit au build. Surveiller la limite 2 147 483 647 et les trous après rollback |
| M33 | [055](../../cycles/020/task-055.md) | ActionServiceTest avec collaborateurs simulés, trois succès, dont 409 sur lien au principal sans mutation ni inscription de rejeu |

B19/057 reste valable pour les profils fournis. Les sélections locales de deux exemples renommés sont à renouveler au besoin. B10, M31, M39, M40, B13 et B18 ne font pas l'objet d'une nouvelle déclaration de résolution.

## Navigation et accessibilité

Chromium isolé, build/validation/iac-ui-99f6a8ef83af, results.json et report.json incorporé à html/index.html concordants, 37 traces non vides. Les assertions suivantes passent, sans obstacle important identifié sur les parcours vérifiés.

| Écran, état, dimensions et saisie | Étapes et résultats attendus observés | Preuve |
| --- | --- | --- |
| Liste et détail, 1280 × 720, pointeur | Deux projets et actions, édition IN_PROGRESS, rechargement, liaison et second rechargement. UUID, états et unicité après resélection | workflow.test.ts:343-439, trace 13975, 17 clics |
| Brouillon, 390 × 844, pointeur et clavier | Refuser le changement conserve la saisie et le projet actif. Accepter ouvre B sans reprise du brouillon. Une écriture vers B puis isolation après actualisation | workflow.test.ts:284-341, traces e6af5 et 3b864 |
| Liste vide simulée et détail mobile | À 390 × 844 la capture vide ne prouve aucune persistance. À 390 × 900 action liée et données réelles avec liste interceptée, texte CSS à 100 et 200 %, sans débordement. Edit en mode trial | ui.test.ts:42-52,766-807 |
| Création et édition au clavier, Chromium par défaut | Créer, recharger, sélectionner, puis édition et annulation sur données simulées. Focus rendu et entièrement visible sur Edit Project avec contour plein de 2 px. Contraste 5,00 au repos et 4,58 au survol pour 1 | ui.test.ts:126-152,170-217 |
| Liaison au clavier, 320 × 800 | Tab et Entrée depuis le chargement, annuler rend le focus au déclencheur, Maj+Tab et flèche, refus 403 simulé vers l'alerte, sélection conservée. Reprise 204, focus vers Create New Action puis Action Title | ui.test.ts:464-533, ui-link-an-action*/trace.zip. Conflit concurrent aux lignes 664-755 |
| Axe et redistribution | Six pièces axe sans violation ni résultat incomplet sur listes vides simulées 320 et 1440, détail, panneau, refus simulé et succès. Identifiants longs redistribués à 320, 390, 768 et 1440 px, police racine à 100 et 200 % | results.json, ui.test.ts:784-804 |

Contrôles facultatifs non exécutés après retrait de la pile. Vérifier les annonces au lecteur d'écran, le zoom natif, le masquage de chaque arrêt, les cibles tactiles et la liaison au pointeur à 390 px. Certaines confirmations et créations utilisent locator.press, dialog.accept/dismiss ou le pointeur. Le focus est injecté aux lignes 300 et 823 de ui.test.ts. La preuve ne couvre donc pas toutes les traversées Tab ni Échap ou Espace physiques. La restauration automatique de la sélection n'est pas exigée. Pas de certification WCAG.

## Registre et avis

[Registre de lecture](missions.json), [registre parent](../../cycles/020/missions.json). Missions v20 suivies du suffixe du profil qa_, racine et critères du mandat. Préenregistrement par vague ou groupe et vérification par python tools/workflow.py --missions avant lancement. Horaires locaux approximatifs, maximum trois minutes par lecteur. Contextes vierges distincts, reprise des deux mêmes lecteurs UI. Outils de lecture Git, PowerShell, sources, XML, JSON et archives locales. Aucun fichier changé par les lecteurs, aucune substitution de rôle. Modèle exact et coûts non exposés. Autorisations déclaratives, pas d'attestation d'isolation matérielle.

- 01 h 05 à 01 h 06, perimetre et metier. Carte et matrice ci-dessus, attention aux fichiers hors Git et à U+00A0.
- 01 h 06 à 01 h 09, navigation et accessibilite préparent les parcours, regression et architecture vérifient contrat et conception, robustesse et securite examinent la reprise, les droits et la boucle locale, performance distingue les lectures des mutations. Lots de deux au maximum.
- 01 h 09 à 01 h 10, couverture confirme la matrice. Tests complémentaires proposés sur perte du 200, double clic avec sauvegarde retardée, principal après liaison dans les deux contextes et navigation sans focus injecté. Les GET sont permis pendant les changements de contexte. Vérifier la stabilité du comptage des boutons dans ui.test.ts:126-145.
- 01 h 10 à 01 h 13 environ, statique, nonfunctional puis execution relisent les preuves déjà établies du contenu inchangé. Tous favorables avec réserves. ui20 mandaté par le parent a assuré l'exécution unique de 01 h 00 min 32 s à 01 h 03. navigation et accessibilite vérifient les pièces du navigateur. Vague 5 sans objet.
- 01 h 13 à 01 h 14, trace confirme C1 à C6, le périmètre et les empreintes des sources de 019. Les causes des éditions 018 et 019 sont requalifiées et non masquées. La suppression de projets ou actions n'est pas exigée. Le mandat a été précisé en ce sens.
- 01 h 13 à 01 h 14, governance confirme huit binômes distincts et seize lecteurs sans écriture produit autorisée. Première tentative sur deux, aucun écart de mandat relevé. Les huit reçus de tâche du parent ne détaillent pas les horaires individuels. Le respect des quinze minutes reste partiellement vérifiable. Les coûts et un relevé réseau indépendant sont indisponibles.
- Registres des missions du parent et du dossier validés avant verdict, code 0. Empreintes des flux PowerShell via git hash-object --stdin identiques avant et après relectures pour le statut hors présent dossier (e11768b1), le diff indexé (49f85f31), le diff local (d8623b54) et le diff depuis la base (d40f444f).
- 01 h 14 à 01 h 15, synthese recommande GO avec réserves, confirmé par le coordinateur après rapprochement des XML et journaux. Le dossier de travail preuves.md relu en vague 6 est intégré à cet index. La décision d'intégration appartient à l'équipe.

## Fiches ouvertes et tâches

| Fiche | Priorité | État | Agent | Après | Objectif |
| --- | --- | --- | --- | --- | --- |

Aucune fiche ouverte, aucun correctif requis, aucune tâche à créer, réemployer ou reprendre. Les 64 tâches demeurent clôturées. Conversion et délégation à qa_planification sans objet. Les réserves et pistes hors critères ne constituent pas une nouvelle campagne de corrections. Aucun changement de code, test, profil, prompt ou index Git. Aucune boucle ni publication.

Vérification complémentaire à la racine, le 22 décembre vers 01 h 15. `python .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/001/validation/20261222-010440-a9341fc/index.md --strict` renvoie 0, ordre vide, prochain numéro 065. `python .agents/skills/story-loop-fr/scripts/cycle.py plan 001` renvoie 0 avec 64 tâches terminées et aucune disponible.