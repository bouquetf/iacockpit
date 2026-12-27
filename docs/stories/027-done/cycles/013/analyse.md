# B04 — Collecte indépendante des quatre paires

Mission r13 du 27 décembre 2026, [tâche 003](../../story/task-003-done.md), branche `story/027-evidence`, base `97325e7bd8df14c89da8e64073d6458e58071605` avec modifications locales. Analyse en lecture seule. La collecte est réalisable avec les outils du projet et un contrôle externe des sorties. La sonde seule ne produit aucune des huit attestations.

## Vérification locale

`git rev-parse HEAD` et `git status -sb` ont confirmé la base et le travail en cours. Reproduction en mémoire par `python -B -` (code 0, refus attendus interceptés), selon `ci/qualify_probe.py:28-39`. Les deux noms de révision sont fictifs.

```python
from tools import diagnostics
from ci import review

base = diagnostics.tree("HEAD")
target = dict(base, **{"probe-target.md": base["CONTRIBUTING.md"]})
merged = dict(target, **{"probe-source.md": base["CONTRIBUTING.md"]})
print(diagnostics.fingerprint(target) != diagnostics.fingerprint(merged))
reports = review.requirements({"incompleteAxe": 0}, {
    "reference": ("target-example", target), "candidate": ("merge-example", merged)
})["reports"]
for tool in ("javac", "checkstyle", "typescript", "eslint"):
    a, b = [reports[side][tool] for side in ("reference", "candidate")]
    print(tool, len(a["covered"]), len(b["covered"]), a["covered"] == b["covered"])
    try:
        review.normalized(b, b, {})
    except ValueError as exc:
        print(str(exc))
```

Les empreintes globales diffèrent. Les chemins attendus sont identiques par paire, avec 68 fichiers Java pour chaque contrôle, 39 TypeScript et 27 ESLint sur cette base. Les quatre canevas candidats provoquent `Incomplete or incomparable independent evidence`. Les champs `profile`, `command`, `durationMs`, `complete` et `findings` restent nuls. Ces nombres décrivent le modèle sur HEAD, sans mesure du candidat stabilisé.

## Collecte à rapprocher du build

1. Dans la fenêtre privée du coordinateur, exécuter `python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --requirements $attempt`. Les contrôles de `ci/promotion.py:97-140` exigent notamment les passages valides, le paquet, les pointes et le succès terminal Jenkins. Conserver le contexte de cette tentative.
2. Depuis le dépôt jetable de la sonde, reproduire la cible par `ci.snapshot.snapshot(repo, target)` et la combinaison par `ci.snapshot.candidate(repo, source, target, True)`. Vérifier parents, arbre, `testedSha`, SHA-256 de l’archive combinée et inventaires de blobs de `ci.review.inventory` contre le manifeste et `promotion.inputs`. La fusion est construite dans un dépôt temporaire. Le mode `tools/diagnostics.py --combined` exige une histoire linéaire et exclut cette fusion. Le passage source et les exports historiques ne la représentent pas.
3. Analyser séparément les deux archives fidèles dans l’environnement isolé approuvé. Vérifier les octets avant et après. Les [collectes 004](../004/task-004.md) et [005](../005/task-004.md) documentent la méthode. Leurs empreintes et profils sont historiques.

| Outil | Commande ou tâche sur chaque copie | Original à contrôler |
|---|---|---|
| javac 25 | Gradle 9.9.4 hors ligne, JDK 25, `compileJava compileTestJava`, sans cache de build, tâches réexécutées | Entrées effectives de chaque JavaCompile via script d’initialisation de confiance, options dont `-Xlint:all`, journaux complets sans troncature |
| Checkstyle 10.26.1 | `checkstyleMain checkstyleTest` pour tous les modules | JAR, règles et XML de chaque tâche, y compris les fichiers sans alerte |
| TypeScript 5.9.3 | Dans web après installation verrouillée, `tsc --noEmit --pretty false --listFiles` | Diagnostics et liste des fichiers du projet, dont sources et tests |
| ESLint 10.17.0 | Dans web, `eslint . --report-unused-disable-directives --format json` | JSON de tous les chemins analysés, hors client généré, avec les avertissements |

4. Confronter les chemins réels à chaque liste triée de `ci.review.coverage`. Conserver les originaux privés et chaque occurrence avec chemin Git, règle, symbole, contexte stable et gravité. Justifier aussi toute liste vide. Renseigner les durées positives, versions, commandes et empreintes SHA-256 des profils, identiques par paire pour les métadonnées et commandes. Attester la complétude après rapprochement. Omettre `jetbrains` des deux côtés si absent. Suivre la [revue indépendante](../../../../../ci/README.md#revue-indépendante) pour les autres champs et le condensat approuvé du document complet.

## Limites

`ci/runner/step.sh:29-35` exécute les contrôles rapides sans exporter ces inventaires complets. La sonde vérifie même que `complete` reste nul. Aucun collecteur intégré identifié dans `ci/` ou `tools/` ne convertit les quatre sorties brutes en revue attestée. `tools/inspection_inputs.py:107` cible JetBrains. La comparaison de `ci.review.compare` repose sur les déclarations approuvées et ne relit pas les originaux. Une preuve obligatoire incomplète doit rester bloquante.

Les branches compatibles ajoutent seulement du Markdown. Les trois défauts de `--boundaries` ne produisent pas le quatrième témoin. Il reste à établir séparément une erreur apparue uniquement à la combinaison, la publication des avertissements sans refus et l’acceptation du déplacement seul selon `errors-v1`. Aucun lancement Docker, navigateur ou Jenkins, aucune collecte privée ni décision de promotion dans cette mission.
