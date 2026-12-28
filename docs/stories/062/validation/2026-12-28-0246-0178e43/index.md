# Story 062, cycle 005 — GO

Le 28 décembre 2026 à 02 h 46, validation UI de [la story entière](../../story.md) sur la branche story/062. Le verdict du cycle reste visible quand la CI fournit un SHA pour la même tentative. La vue demande de vérifier la révision, sans valider le candidat ni lui attribuer les justificatifs du cycle. [B06](../2026-12-28-0202-0178e43/B06.md) est résolu. Aucun constat ouvert. La décision porte sur le contenu local avant intégration.

## Périmètre et preuves

Worktree dédié à la story 062. HEAD et base commune avec master 0178e4379410b3e75679900dbd180ee581db6d3c. Au début, 151 entrées de git status --short --untracked-files=all, aucun changement indexé. Dix fichiers suivis avec diff effectif, dix-neuf nouveaux fichiers applicatifs. Les autres statuts de génération n’ont pas de diff effectif. Suivi documentaire traité séparément. Le changement couvre le collecteur Python, la lecture Quarkus, le client généré, ProjectDetail et ses composants, Compose et les tests. Aucune migration ou modification de pipeline.

Candidat d868b2a50f0a37c00e9b5e5461b1a6dee4e7917e7e457ef4207210f1c83702de. SHA-256 revérifiés dans build/suite5/final.json sur 29 fichiers applicatifs et 13 documents y compris les tâches renommées. Plan local révision 14 puis réservation unique en révision 15, full/reserve.json. Les 27 preuves de départ sont distinctes des compléments documentaires et de la sonde clavier. Références de décision dans [conception](../../conception.md), [qualité](../../qualite.md), [protocole](../../non-fonctionnel.md), [spécification](../../../../specification/specification.md), [exigences transversales](../../../../specification/exigences-non-fonctionnelles.md) et [index précédent](../2026-12-28-0202-0178e43/index.md).

## Critères et couverture

Les tâches [001](../../cycles/005/task-001.md) et 005 couvrent les six critères. Les preuves ci-dessous sont relatives à build/suite5. T désigne target, S stream/run.log, K keyboard/run.log, U full/ui.log et le rapport Chromium build/validation/iac-ui-0ed70b792937/results.json avec html/index.html.

| Critère et tâches | Attendu et risque | Observation et preuve |
|---|---|---|
| C1 · 002 003 008 | Restreindre les preuves à la tentative et à la révision exactes. Écarter un ancien essai | T rejette les contradictions et distingue les clôtures groupées. S et U retirent le lien sur relance ou expiration. K confirme l’ancre interne sans justificatif attribué. Aucune mutation |
| C2 · 004 | Préserver le plan daté malgré une interruption. Distinguer les écarts | T couvre la première publication concurrente, la reprise, la référence tronquée, les ajouts et retraits. U distingue le report de jalon |
| C3 · 003 008 | Distinguer fin, validation et intégration dans le détail | U ouvre le cycle et ses preuves, un candidat validé sur deux puis passage de zéro à une intégration. S conserve le verdict sans lien au SHA en 137 ms. K confirme le choix Verify candidate revision |
| C4 · 002 004 008 | Actualiser en 6 s, signaler le retard à 15 s et reprendre sans doublon | S observe les fusions après 794 et 295 ms, le retard à 15 001 ms, puis la reprise après 503. T rejette les signaux tardifs et répétés. U mesure 4 818 et 4 827 ms depuis le dépôt JSON |
| C5 · 003 | Expliquer le prochain choix sans inventer de délai ni de total | T traite les tâches inconnues. ProjectTracking affiche les dénominateurs et l’inconnu. U montre la dépendance bloquante puis levée |
| C6 · 006 007 008 | Respecter droits et confidentialité, conserver le focus, annoncer une fois | S et K vérifient refus, absence de témoin et focus. S constate une seule modification du résumé vivant par fusion et largeur. U couvre les actions voisines |

B01 (002), B02 (003) et B03 (004) restent couverts par T. La suite isolée U confirme V01 (005), B04 (006) et B05 (007). Pour [008](../../cycles/005/task-008.md), les reproductions avant correction et les tests T, S et K lèvent B06. Trois tests de reprise atomique échouaient avant la lecture unique du plan et du résultat puis les 21 tests Python réussissent. La garantie porte sur chaque fichier. L’[exemple HTTP archivé](../../story/task-008-examples-done.http) est renommé, le texte de la consigne conserve le nom d’origine.

## Matrice non fonctionnelle

Correspondance manuelle avec la story historique, en complément des critères et tâches ci-dessus. Chaque ligne concerne aussi 001 et 005.

| Exigences | Critères et autres tâches | Résultat requis, mesure et preuve |
|---|---|---|
| NFR-A-001 NFR-A-002 NFR-A-003 | C3 C6 · 006 007 008 | Clavier, focus et noms accessibles vérifiés dans U, S et K, arbre ARIA enregistré |
| NFR-A-004 NFR-R-004 NFR-R-005 | C4 C6 · 004 006 | Erreur explicite et reprise après JSON invalide ou 503, retrait après refus, U et S |
| NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 | C3 C6 · 006 007 008 | Contraste 7,79 pour 1 au minimum contre 4,5 requis. Aucune violation ni indétermination axe dans les états sondés S et K. Parcours automatisés U |
| NFR-S-001 NFR-S-003 NFR-S-007 | C1 C6 · 006 | ProjectTrackingResource.read vérifie les droits avant lecture. A et B en 200 puis refus 403, aucun événement croisé, no-store et 22 lectures sans mutation dans S |
| NFR-S-002 NFR-S-006 | C6 · 006 | Données synthétiques, marqueur absent des réponses et des 74 lignes de journaux applicatifs et base de S. Piles jetables retirées selon S, K et U |
| NFR-R-001 NFR-R-002 | C2 C4 · 002 004 008 | T et atomic vérifient remplacement interrompu, suppression du temporaire, conservation du dernier instantané et déduplication |
| NFR-Q-001 NFR-Q-007 | Tous | Aucune erreur comparée, verifyModules et build réussis dans full/gradle.log |
| NFR-Q-006 NFR-Q-009 | Tous · 002 à 008 | Revue de conception ci-dessous, régressions vérifiées par T, S, K et U |
| NFR-C-006 | C1 C3 C4 · 002 003 008 | Empreintes du gel revérifiées et séparation des preuves par tentative confirmée par T et S. Qualification Jenkins hors de cet audit local |

Aucune nouvelle saisie, écriture métier ou opération sensible de livraison pour E5, E6, R3 et S4. Les tests existants de conflit restent inclus. Les obligations relatives à la concurrence du cluster et à la promotion relèvent du pipeline inchangé.

## Exécutions et revues UI

Résultats relus sans relancer les suites. Racine du worktree, JDK 25.0.5.1, commandes et codes sous commands.txt, target et full dans build/suite5.

| Commande ou méthode | Code et durée | Preuve et portée |
|---|---|---|
| python -B tools/test_tracking.py -v | 0 en 1,63 s | T/python.log, 21 tests |
| gradlew.bat --offline checkstyleMain test --tests *Tracking* | 0 en 18,22 s | T/gradle.log, 6 tests ciblés |
| npm.cmd --prefix web run check, run lint puis test -- Tracking | 0 chacun en 2,65, 2,81 et 2,89 s | T, 5 tests Vitest |
| npm.cmd --prefix web run check, run lint puis test | 0 chacun en 2,31, 2,63 et 8,35 s | full, 95 tests réussis |
| gradlew.bat --offline build --max-workers=2 --no-build-cache --rerun-tasks --warning-mode all | 0 en 122,90 s | full/gradle.log, 38 tâches, 162 tests dans 21 XML, cinq sous-modules sans tests locaux |
| powershell.exe -NoProfile -File build/suite3/ui.ps1 | 0 en 144,15 s | U, variante isolée de validate-ui.ps1, couches Docker réutilisées, 48 sur 48 sans omission ni instabilité |
| powershell.exe -NoProfile -File build/suite5/stream/live.ps1 puis keyboard/live.ps1 depuis le même dossier de preuves | 0 en 174,02 et 26,74 s | S et K, collecteur réel avec deux projets synthétiques et double CDI |

Chromium à 320 et 1280 × 800. S vérifie l’entrée au clavier à 320 et au pointeur à 1280. Tab et Entrée ouvrent le détail, le lien d’essai, les preuves et le résumé, Maj+Tab revient à la ligne. Après fusion et reprise, le focus reste sur la ligne. Après révocation il rejoint Tracking unavailable. K vérifie aux deux largeurs le parcours depuis le chargement jusqu’à Story tracking puis #001, le retour au clavier et le centre du focus visible. Sur verdict non rattaché, texte de 14 à 28 px sans débordement horizontal. La première sonde unbound/live.ps1 a échoué en 33,55 s en refusant même l’ancre interne. K vérifie sa destination et l’absence de preuve associée au SHA. Aucun défaut produit démontré par cet échec.

U complète la vérification avec instantanés injectés, révocation puis liste à nouveau disponible, projets Alpha et B à 320 px. Quatre Tab atteignent Story tracking, Tab rejoint Edit Review, Maj+Tab puis Tab confirment l’ordre. Liaison 204 et conflit 412 vérifiés. Aucune anomalie de navigation ou d’accessibilité observée sur ces états. Le grossissement CSS ne teste pas le zoom natif. Aucune certification WCAG, restitution vocale physique ou mesure exhaustive des cibles tactiles. Le double d’autorisation vérifie les décisions par projet sans exercer deux propriétaires réels ni le fournisseur d’identité de production.

## Conception et diagnostics

SOLID — ProjectService garde le contrôle d’accès, TrackingReader filtre un contrat de lecture limité, useTracking gère les requêtes annulables et ProjectTracking les choix visibles. L’ajout optionnel cycleVerdict reste compatible avec les instantanés antérieurs sans SHA. Contrat et 49 fichiers générés rapprochés en copie isolée. DRY — lecture unique des octets pour décodage et empreinte, libellé de verdict commun. L’expiration côté navigateur protège aussi pendant une requête bloquée. KISS et YAGNI — interrogation à cinq secondes uniquement quand le panneau est ouvert, sans nouveau flux persistant. Identifiants, code, tests et commentaires relus en anglais.

Une lecture immédiate puis environ douze GET par minute par panneau, instantané limité à 4 Mio côté Java. Collecte proportionnelle aux fichiers et événements, historique Git relu à chaque passage. Mesures ponctuelles sur deux stories sans estimation de capacité sous charge. Surveiller en exploitation la durée de collecte, les réponses 503, les données périmées, la taille et la fréquence des changements de tentative.

Politique errors-v1 du [plan](../../cycles/005/plan.json). Sous build/validation062, provenance.json et paires *-ref.json et *-cand.json pour HEAD et état local ci-dessus. Empreintes statiques c9f227c2de47 vers c542c8d998d2. summary.json actualisé et build/suite5/summary-at-start.json conservé au gel donnent chacun quatre comparaisons pass, zéro attente et zéro régression. Les indicateurs full et promotion sont faux. Les codes isolés des collectes ne figurent pas dans les JSON. Les codes ci-dessous sont ceux des commandes finales équivalentes. Les profils sont abrégés.

| Outil et profil | Fichiers base puis candidat | Commande, code | Erreurs et avertissements, résultat |
|---|---|---|---|
| javac 25 · 408f9770 | 76 puis 80 | compileJava et compileTestJava via build, 0 | 0 et 0, conforme |
| Checkstyle 10.26.1 · caafcf37 | 76 puis 80 | checkstyleMain et checkstyleTest via build, 0 | 0 et 0, conforme |
| TypeScript 5.9.3 · e96ae433 | 45 puis 53 | run check, 0 | 0 et 0, conforme |
| ESLint 10.17.0 · 54deb8f6 | 34 puis 38 | run lint, 0 | 0 et 0, conforme |
| JetBrains | Facultatif sous errors-v1 | Non exécuté | Inconnus |

Les notifications de chargement natif et de partage JVM concernent l’environnement. Les quatre packages répartis signalés par Quarkus restent à surveiller séparément.

## Indépendance et contrôle du dossier

[Registre](../../cycles/005/missions.json) et [suivi](../../cycles/005/suivi.md). Audit distinct audit625, plafond de 20 min. Faute de place, passes locales de périmètre, métier, architecture, régression, robustesse, performance, couverture et exigences non fonctionnelles, sans indépendance supplémentaire par spécialité. Le parent a organisé les avis externes. robust625 puis verify625 sur la reprise, inc625b sur l’incrément, read625 sur 001, trace625 sur 008, static625 et exec625 sur les preuves finales, security625, nav625 et access625 sur les scénarios concernés. gov625 favorable, durées et coûts individuels partiellement vérifiables. synth625 confirme le GO sur C1 à C6 et les exigences du protocole après vérification des 29 empreintes applicatives, 17 pièces finales et 27 initiales.

Aucune fiche ouverte, aucune tâche à créer ou réemployer. Seul cet index est ajouté par la mission. Aucun correctif, nouvelle suite, commit ou publication. La revue humaine peut vérifier la distinction entre verdict du cycle et verdict du candidat avant livraison.

Contrôles depuis la racine, python -B tools/workflow.py --missions docs/stories/062/cycles/005/missions.json et --story 062 réussis, avec avertissement de correspondance historique traité ci-dessus. python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/062/validation/2026-12-28-0246-0178e43/index.md --strict réussit, ordre vide et prochain numéro 009. Git final 152 entrées, index Git vide et diff --check sans erreur.
