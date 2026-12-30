# Contrôle complémentaire du plafond par branche

Le 30 décembre à 02 h 04, le coordinateur a exécuté ce contrôle sur la révision 4 avec python -B - depuis la racine. Il répond à la suggestion facultative de r2. Aucune écriture ni service. Le troisième intervalle débute exactement à la libération du second agent. Seule la référence varie.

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
third.update(attempt="4" * 32, build=8, agent="agent2", startMs=200, endMs=300)
for index, container in enumerate(third["containers"]):
    container["id"] = str(6 + index) * 64
    for sample in container["samples"]:
        sample["atMs"] += 100
block["attempts"].append(third)
for window in block["monitoring"].values():
    window["endMs"] = 300
for ref, expected in ((left["ref"], False), (right["ref"], True)):
    third["ref"] = ref
    measured = observations.replay(block, doc["context"])
    doc["measurements"].update(measured)
    assert measured["maxTotal"] == 2
    assert observations.passed(doc, doc["context"]) is expected
    print(measured["maxPerBranch"], measured["maxTotal"], expected)
```

Résultat (pic par branche, pic total, admissibilité des mesures), code 0.

```text
2 2 False
1 2 True
```

Le contrôle reste reproductible dans le reçu, en complément des tests automatisés.
