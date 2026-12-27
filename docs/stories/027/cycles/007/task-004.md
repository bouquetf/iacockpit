# 004 — preuve de fin par règle sur jeux témoins

Le 25 décembre, 23 h 12 à 23 h 31. Branche story/027-evidence, base 97325e7bd8df14c89da8e64073d6458e58071605. Étude préalable D01 uniquement. Le contrôle complémentaire de d7 des anciens journaux ne donne pas de preuve de fin par règle. Nouveaux essais par le coordinateur sur sous-ensembles privés des [copies historiques](../005/task-004.md), avant 007. Aucune nouvelle mesure sur le candidat complet ni reprise de ses anciennes empreintes.

## Source et protocole

IntelliJ IU-263.9005.84, JBR 25.0.5.1, SDK temurin-25, outils JDK 25 et Python 3.13.7. Observateur Java temporaire compilé avec javac -proc:none --release 21 sur les bibliothèques de l’IDE par le JDK 25, plugin non installé dans le profil personnel. Caches, propriétés, sorties et configurations privées. Dernier JAR SHA-256 058b9f178578a4b1eca92c339306ab26121db6f4b92a794e6f3a352926f2f429. Sources et scripts auxiliaires conservés hors dépôt dans trace007 et methods, avec les journaux et XML. Aucun changement de profil, dialecte, niveaux ou seuils.

- Inspection avec inspect.bat sur la racine du jeu, .idea/inspectionProfiles/Project_Default.xml et -v2. Souscription de projet à com.intellij.codeInspection.ex.InspectListener, événement inspectionFinished. Enregistrement des chemins relatifs complets sous la racine, identifiant court de règle, type et compteurs. Une fin ne garantit ni succès ni applicabilité. Ne jamais déduire une inspection de la seule présence du fichier dans les index.
- Premier jeu de 22 fichiers incomplet, import Gradle impossible faute de modules malgré le code 0, écarté. Ajout des deux définitions de modules, fichiers du wrapper, propriétés et configuration Checkstyle. Trente objets par côté vérifiés par identifiant de blob, dont 29 attendus selon ci/review.py coverage (jar hors inventaire). Un .idea/.gitignore généré ne fait pas partie des entrées. Essais initiaux sans extensions Python puis avec elles. Les résultats varient selon les extensions, aucun mélange de ces jeux.
- Paire finale run-ref6 et run-can6, codes 0. Même liste analysée de composants embarqués, 28 extensions personnalisées historiques retrouvées plus l’observateur. Neuf lignes SEVERE de chaque côté, chargement de plugins et descriptions d’inspections. Le bloc d’incompatibilité au démarrage existe aussi dans la collecte historique, préfixe SHA-256 6f14e5b013 identique. Aucune exception de l’observateur relevée. Ces essais ne prouvent pas la disponibilité de tous les outils.
- Traces finish.tsv SHA-256 référence c748a96f22a93d70b7b7bd1946641e471ac481adcd248accf653b1371905941b et candidat c16cfdb02044486a877709aba55079d946f0b85bc4b444ef0fde33efca9b7d7b. Respectivement 2750 et 2754 événements, 2334 couples chemin et règle distincts des deux côtés, sur 13 fichiers. Quatre événements supplémentaires GLOBAL_SIMPLE sur docs/workflow-dev.html, sans couple distinct supplémentaire. Ne pas imposer arbitrairement une occurrence par règle.

## Les seize chemins sans événement

Photographie lors de la première notification sous ReadAction. Sur les deux copies, fichiers présents dans le contenu, hors sources, ni exclus ni ignorés par ProjectFileIndex. PSI disponible, index en mode normal à cet instant. Les seize absences correspondent exactement aux refus combinés ci-dessous. Les quatre témoins Python, HTML, JSON et Kotlin passent les deux filtres.

| Fichiers | HighlightingLevelManager.shouldInspect | ProblemHighlightFilter.shouldProcessFileInBatch |
|---|---|---|
| Huit XML .idea dont Project_Default, [liste détaillée](../006/revue-004.md) | faux | vrai |
| web/package-lock.json | faux | vrai |
| Six scripts Kotlin, deux init Gradle et quatre sous .agents et ia | vrai | faux, JavaProblemHighlightFilter et ScriptProblemHighlightFilter |
| web/tests/OutageAuthorizationService.java | vrai | faux, JavaProblemHighlightFilter |

Ceci localise les filtres de l’IDE sur le témoin. Il n’existe pas de fin par règle pour ces seize chemins. Les décisions de filtre ne constituent pas une exemption admise par regressions-v1. Le nombre de règles réellement attendues par fichier doit être établi indépendamment de la trace observée.

## Contrôles de retrait

Dépôts Git jetables limités à un fichier avec son chemin, sans historique de livraison. Inventaire de chaque témoin vérifié avant et après avec tools/diagnostics.py --snapshot. Les rapports du contrôle contiennent uniquement la règle annoncée. Une première comparaison avec empreintes brutes de profils a rendu 2. Identité des profils vérifiée après normalisation CRLF vers LF, SHA-256 a8c3a0f7054049e799af13d895c5bce8be7562489f4be00a258a91726a2b81bd. Les originaux restent inchangés.

Le contrôle préalable vérifie le couple attendu et le nombre d’événements du témoin intact sur duplicata. Il transmet complete=false en cas de perte. tools/diagnostics.py seul ne détecte pas la perte d’une ligne TSV. Appel python -B tools/diagnostics.py --target <révision privée> <référence> <candidat>.

- web/package.json et PackageJsonMismatchedDependency, révision 074c8d215351a4f2e4d412e155ff2ed53ff906c1. Une trace de cette règle parmi 63, 21 avertissements identiques, code 0. Retrait de cette seule trace dans masked6h.tsv, 62 autres traces toujours présentes, même XML, seul couple manquant détecté, code 2 pending.
- docs/workflow-dev.html et CssNonIntegerLengthInPixels, révision 3f50d238bfb54d4cf5441ff66df6211a0bf70556. Une première hypothèse d’unicité a échoué. Deux fins par côté, mais un diagnostic faible XML en référence et deux identiques côté candidat, ligne 3, décalage 501. Fichiers HTML identiques après normalisation des fins de ligne. Comparaison sans dédoublonnage, code 1, un stable et un supplémentaire sur ce seul témoin. Retrait d’une puis des deux traces, 627 → 626 → 625 lignes sur le fichier, code 2 à chaque retrait. Le premier retrait serait invisible avec un simple ensemble de couples. La paire antérieure avec seulement les extensions Python et l’observateur donnait deux occurrences XML des deux côtés, codes 0, 2 et 2. Origine de la dispersion inconnue. Ce signal n’est pas une régression classée du produit.

## Grazie et décision

Le registre SeverityRegistrar des deux projets instrumentés donne INFORMATION 10 (rang 0), STYLE_SUGGESTION 14 (2), GRAMMAR_ERROR 16 (4), WEAK WARNING 200 (8), WARNING 300 (10), ERROR 400 (11). Les niveaux natifs sont distincts et sous le premier niveau reconnu par tools/diagnostics.py. Aucune équivalence automatique avec weak, warning ou error. Conserver les signaux historiques en privé, aucun reclassement.

**D01 ouvert.** Obtenir une justification validée pour les chemins filtrés ou une inspection équivalente, les niveaux Grazie et les multiplicités. La revue d’isolement et un mandat distinct précèdent la collecte des cinq paires complètes sur un candidat stabilisé. Le témoin ne qualifie ni ce candidat ni le build combiné.
