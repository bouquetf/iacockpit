# Reproduction sur 89fad75

Le coordinateur a vérifié le 30 décembre à 01 h 49 que ci/review.py était identique à la base (git diff --exit-code), puis a lancé en mémoire avec python -B - le script suivant. Aucun fichier de revue créé ou consulté. Le numéro identifie le scénario synthétique. Le test isole la comparaison des compteurs et ne reproduit ni le contenu des builds ni une décision Jenkins.

```python
from ci import review
for build in (11, 7):
    context = dict(build=build, incompleteAxe=0, policy="errors-v1")
    snapshots = {"candidate": ("a" * 40, {"src/main/java/S.java": "b" * 40, "web/src/a.ts": "c" * 40})}
    draft = review.requirements(context, snapshots)
    reports = draft["reports"]["candidate"]
    del reports["jetbrains"]
    for entry in reports.values():
        entry.update(command="synthetic", profile="d" * 64, durationMs=1, complete=True, findings=[])
    for key in review.OPTIONAL_CHECKS:
        draft["manual"][key] = review.NOT_REQUIRED
    draft["measurements"].update(detectionMs=20, maxPerBranch=1, maxTotal=1, residualResources=0,
                                 leakedMarkers=0, crossAccess=0, saturationEvents=0)
    print(build, review.compare(draft, context, snapshots)[0])
```

Sortie observée, code 0.

```text
11 PASS
7 PASS
```

Un seul build déclaré, aucune pièce de concurrence ou de saturation. La régression doit interdire ces deux succès.
