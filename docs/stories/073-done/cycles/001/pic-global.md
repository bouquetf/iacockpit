# Complément après audit — pic global

Le 30 décembre à 02 h 18, contrôle du coordinateur en mémoire par python -B - sur le même code. Trois références distinctes. Décaler le début de la troisième tentative conserve le pic par branche à un. Le dépassement global implique aussi la réutilisation d’un des deux agents. Aucun changement de seuil, du verdict indépendant ou de la suite automatisée.

```python
from copy import deepcopy
from ci import observations
from ci.test_observations import simulate_observations, synthetic_context

doc = {"context": synthetic_context()}
simulate_observations(doc)
block = doc["observations"]
left, right = block["attempts"]
left["endMs"] = 240
third = deepcopy(left)
third.update(ref="refs/heads/third", attempt="4" * 32, build=8, agent="agent2", startMs=200, endMs=300)
for index, container in enumerate(third["containers"]):
    container["id"] = str(6 + index) * 64
    for sample in container["samples"]:
        sample["atMs"] += 100
block["attempts"].append(third)
for window in block["monitoring"].values():
    window["endMs"] = 300
for start, expected in ((240, True), (199, False)):
    third["startMs"] = start
    for container in third["containers"]:
        container["samples"][0]["atMs"] = 250
    measured = observations.replay(block, doc["context"])
    doc["measurements"].update(measured)
    assert measured["maxPerBranch"] == 1
    assert measured["maxTotal"] == (2 if expected else 3)
    assert observations.passed(doc, doc["context"]) is expected
    print(measured["maxPerBranch"], measured["maxTotal"], expected)
```

Résultat (pic par branche, pic total, admissibilité des mesures), code 0.

```text
1 2 True
1 3 False
```
