# Tâche #004 - Story #027 — Vérifier les traces avant de comparer les diagnostics

## Objectif
Réunir les preuves comparables de la révision stabilisée pour revue indépendante. Collecte et revue uniquement, sans correction de diagnostic ni modification du dépôt.

## Contexte
- [Story #027](../story.md), [conception](../conception.md), [qualité](../qualite.md), [protocole](../non-fonctionnel.md), C3 C6 C7 N2
- Constats : D01
- [D01](../validation/2026-12-26-1041-97325e7/D01.md) P0, collecte finale bloquée. Les tâches 005, 006, 007 et [008](../cycles/009/task-008.md) sont terminées. La dernière fournit l’outillage. La [preuve indépendante](../cycles/010/task-004.md) reste à obtenir. R03 est résolu sur le cas caractérisé en 007.
- Dépend de : Tâche #005, Tâche #006, Tâche #007, Tâche #008, Tâche #010
- Nécessaire pour : Tâche #003
- Responsable : fix_outillage
- Relecteur : qa_statique
- Politique regressions-v1 de l'[audit 011](../validation/2026-12-26-1041-97325e7/index.md), pending sur l’ancien candidat uniquement. Les cinq résultats du candidat actuel restent inconnus. Reprise unique consommée. La pause s’applique à la nouvelle collecte et à la validation. Aucun lancement automatique de cycle. Préserver les plans figés des cycles [008](../cycles/008/plan.json) et [009](../cycles/009/plan.json).
- Conserver aussi le [plan 010](../cycles/010/plan.json). Préserver le [plan 011](../cycles/011/plan.json). [B09](../validation/2026-12-26-0125-97325e7/B09.md) est résolu sur reconstruction isolée selon le [reçu de #010](../cycles/011/task-010.md). Tous les prérequis numérotés sont terminés. La [suspension 011](../cycles/011/task-004.md) reste en vigueur pour #004, première tâche du graphe. L’obtention des éléments externes peut se préparer indépendamment, sans relancer la collecte.

## Prompt
**D01 est suspendu en attente d’une preuve externe.** Le responsable doit fournir une source indépendante des traitements prévus par chemin complet et règle, avec multiplicité, démarrage, tentative, annulation et publication XML, ou une équivalence explicitement approuvée pour la même révision. Sans cet apport, ne lancer aucune recherche, inspection ni comparaison. Les commandes ci-dessous ne valent pas mandat.

Respecter AGENTS.md et CONTRIBUTING.md, JDK 25 pour Gradle, compilation, tests et inspections, anglais pour code, commentaires, tests et commits. Aucun commit ni publication. Suivre le [guide](../../../guides/workflow.md#comparer-les-diagnostics-statiques). Vérifier la base locale et le candidat final avant intervention. Écarter les anciennes empreintes du travail local.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| .idea/inspectionProfiles/Project_Default.xml | Lire | Vérifier le profil réellement actif |
| ci/review.py:41–73 | Lire | Vérifier les inventaires attendus, sans lancer la qualification du build |
| tools/inspection_inputs.py, tools/inspection_equivalence.py | Utiliser si équivalence | Inventorier et vérifier les pièces approuvées |
| tools/diagnostics.py, tools/validation_summary.py | Utiliser | Comparer les paires et vérifier la couverture |
| Scripts, tests et consommateurs affectés | Inspecter | Inclure les effets indirects |

### Signatures / Structures
Sur deux copies isolées fidèles, attester SDK, versions, plugins, indexation achevée, racine du worktree, dépendances, configuration et fichiers couverts. Exiger les exports complets de compilation principale et tests JDK 25 sous Gradle 9.9.4, Checkstyle 10.26.1 XML, TypeScript 5.9.3, ESLint 10.17.0 et JetBrains IU-263.9005.84 Inspect Code Project Default ou équivalence explicitement validée pour le même SHA. Une sonde de fichier isolée ne suffit pas. Vérifier les versions réellement actives. Inclure ci/runner/release.test.ts hors du projet TypeScript web et les effets indirects au-delà de ci/.

Conserver hors dépôt les originaux et deux JSON UTF-8 par outil selon le guide. Lier revision et fingerprint au snapshot de chaque côté, vérifier outil, version, configuration et périmètre communs. Attester complete même pour un rapport vide uniquement après couverture prouvée. Inclure les alertes faibles, sans message brut.

### Tests à implémenter
Vérifier sans écrire de test les compteurs new, worsened, unchanged, improved et resolved. Sur copie temporaire des nouvelles pièces uniquement, une paire incomplète doit rester en attente (code 2). Signaler séparément new ou worsened (code 1) sans les corriger. Aucune régression admise et aucun contrôle neutralisé.

La [collecte 005](../cycles/005/task-004.md) atteste 444/460 puis 467/483 chemins IDE. Les quatre paires vertes ne lèvent pas le code 2 global, pending et wait sans jeton. Ne pas répéter cette inspection à l’identique. La [revue automatique 006](../cycles/006/revue-004.md) des chemins, XML, plugins, types, affectations et migrations SQLite est terminée. Ne pas la répéter à entrées identiques. Les indexations terminées et les témoins SQLite réussis ne permettent ni de compléter la couverture ni de reclasser un signal.

Les [témoins du cycle 007](../cycles/007/task-004.md) portent sur des sous-ensembles historiques. Sur 29 chemins attendus par côté, 13 présentent 2 334 couples chemin et règle distincts pour 2 750 puis 2 754 fins. Les retraits JSON et HTML ont déjà donné 2 grâce au précontrôle qui transmet `complete=false`. Le comparateur ne lit pas les traces. Ne rejouer ni ces retraits ni l’inspection. Au gel, recalculer les inventaires avec coverage(files, tool) de ci/review.py. Les 460 puis 492 chemins IDE de l’audit antérieur sont des attendus, sans preuve de traitement.

L’[étude 008](../cycles/008/task-004.md) a épuisé les pièces disponibles. Les catalogues concordants de 2 706 règles dont 2 008 activées, les filtres et les neuf entrées SEVERE par côté ne prouvent pas les exécutions. Sur web/package.json, sous l’hypothèse d’une occurrence de PackageJsonMismatchedDependency par côté et à XML intact, 1/1 a donné 0 et 21 avertissements inchangés. Pour 0/0 et 1/2, le précontrôle a transmis `complete=false` du côté incomplet et la comparaison a rendu 2. Ne répéter ni ces essais ni l’analyse des mêmes pièces.

Le [brouillon du cycle 009](../cycles/009/task-008.md) à 00 h 47 comptait 460 et 498 chemins attendus, dont 444 et 482 sans pièce et seize par côté avec complément incomplet. La syntaxe seule ne démontre ni typage ni couverture. Le refus sans accord était attendu. Ne pas le relancer à l’identique. Recalculer les inventaires et empreintes au gel, documents compris.

1. Uniquement sur pièces nouvelles autorisées, vérifier la provenance et le périmètre de la méthode ou de l’équivalence. Ne déduire aucun attendu des fins reçues ou de leur intersection.
2. Avant attestation, rapprocher automatiquement de chaque côté les filtres et les occurrences attendues des démarrages, fins, annulations et résultats XML par tentative. Distinguer répétition légitime, perte et excédent. Justifier chaque écart sans dédoublonner.
3. Sur docs/workflow-dev.html, expliquer les quatre fins GLOBAL_SIMPLE supplémentaires (35 puis 39) et les trois résultats XML présents une fois puis deux pour CssNonIntegerLengthInPixels, GrazieInspection et GrazieStyle. Deux fins locales CSS de chaque côté ne permettent pas d’attribuer les résultats à une tentative. Le retour -1 de CssUnusedSymbol indique une collection indisponible et ne prouve aucune annulation. Conserver le code 1 du témoin CSS sans conclure à une régression produit. Toute ambiguïté maintient la pause.
4. Exiger une preuve pour les seize chemins manquants de chaque côté, huit XML .idea, six scripts Kotlin, web/package-lock.json et web/tests/OutageAuthorizationService.java. Les neuf refus de shouldInspect et les sept du filtre batch sur témoins ne valent aucune exemption. Les rangs natifs 16 et 14 sont sous WEAK WARNING 200, sans correspondance approuvée. Conserver en privé les occurrences de GRAMMAR_ERROR (21 puis 20) et STYLE_SUGGESTION (1 puis 1). Rapprocher automatiquement toute nouvelle définition disponible de tools/diagnostics.py, puis faire justifier la correspondance ou valider explicitement une équivalence pour le même SHA. Aucune exclusion ni modification du profil, du dialecte ou des gravités.
5. Respecter les [conditions de reprise](../cycles/006/task-004.md). Maintenir la pause jusqu’à preuve nouvelle permettant de combler les lacunes, revue humaine de l’isolement et mandat distinct. Alors seulement renouveler les cinq paires sur le candidat stabilisé incluant les huit ajouts CI, les trois ajouts tools de 008 et leurs consommateurs. Inclure les modifications de ci/test_broker.py et web/tests/e2e/project-errors.test.ts de [009](../cycles/010/task-009.md), puis, pour #010, web/src/index.css, web/src/components/ProjectEditor.tsx et la version actualisée de web/tests/e2e/project-errors.test.ts, selon les outils applicables. Le typage et le lint sur copie privée ne remplacent aucune paire. Ne réutiliser aucun ancien rapport ni attribuer de nouvelles empreintes à des mesures historiques. Toute couverture ou gravité inconnue maintient pending. Ne déduire aucune correction du tri exploratoire.

### Critère de fin - tests verts (obligatoire)
Après levée des prérequis uniquement, depuis la racine avec Python 3.13, relever avant et après collecte `python -B tools/diagnostics.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --snapshot`. Si les empreintes diffèrent, invalider la collecte et identifier la dérive avant toute nouvelle mesure.

Si la voie d’[équivalence](../../../guides/workflow.md#préparer-et-vérifier-une-équivalence-dinspection-jetbrains) est retenue, appliquer ces étapes dans l’intervalle entre les deux relevés, depuis la racine de confiance, sans `--combined`.

1. Définir $target au SHA cible complet ci-dessus et $directory au chemin d’un dossier privé neuf hors dépôt. Exécuter `python -B -m tools.inspection_equivalence prepare --target $target --directory $directory`. Le code 0 crée un brouillon. Conserver hors du dossier tout decision.json avant nouvelle préparation, même après interruption. Fournir dans reference et candidate les exports direct.json et compléments extra-*.json selon le modèle, puis refaire la préparation sur ces pièces nouvelles.
2. Automatiser les rapprochements ci-dessus avant revue. Exiger une partition exacte, missing vide, pièces complètes et profils, versions et commandes homologues. Faire confronter chaque pièce aux originaux par un tiers habilité, justifier les doublons, les couvertures et chaque conversion de niveau dans decision.json. Ne retirer aucune alerte SQL sans preuve.
3. Placer dans $approved le SHA-256 approuvé reçu par canal distinct, jamais calculé pour simuler l’accord. Choisir $output inexistant hors dépôt et hors dossier de décision. Exécuter `python -B -m tools.inspection_equivalence verify --target $target --directory $directory --approved $approved --output $output`. Sur 2, suspendre sans rapport. Sur 0 ou 1, conserver receipt.json et copier reference.json et candidate.json à octets identiques sous les noms jetbrains-reference.json et jetbrains-candidate.json du répertoire de comparaison. Sur 1, signaler les régressions sans clôture. L’accord IDE reste distinct de la revue B05.

Dans un répertoire privé hors dépôt, préparer les cinq paires sous les noms ci-dessous. Définir $reports au chemin absolu de ce répertoire dans PowerShell. Depuis la racine, conserver chaque code de sortie et les compteurs avant de passer à la paire suivante.

```powershell
$target = '97325e7bd8df14c89da8e64073d6458e58071605'
$arguments = @('--target', $target, '--full')
foreach ($tool in 'javac', 'checkstyle', 'typescript', 'eslint', 'jetbrains') {
    $reference = Join-Path $reports "$tool-reference.json"
    $candidate = Join-Path $reports "$tool-candidate.json"
    python -B tools/diagnostics.py --target $target $reference $candidate
    Write-Output "$tool exit code $LASTEXITCODE"
    $arguments += @('--reports', $reference, $candidate)
}
python -B tools/validation_summary.py @arguments
```

Exiger code 0 sur les paires réelles et la synthèse, couverture exhaustive vérifiée, zéro pending, new ou worsened. Une preuve absente maintient le blocage. Seul le coordinateur peut renommer en task-004-done.md après tests verts et revue indépendante.

### Documentation
Restituer la source des attendus, le rapprochement des occurrences, les deux empreintes, rapports expurgés, commandes, versions, codes, compteurs par gravité et classe, limites et décision du relecteur. Prévenir story-docs que cette collecte locale ne qualifie pas le build combiné. Préserver les audits historiques.
