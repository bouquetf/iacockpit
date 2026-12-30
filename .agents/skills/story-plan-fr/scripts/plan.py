"""Print dependency layers from the story documents without changing Git."""
import json
import re
from pathlib import Path


def layers(root):
    rules = Path(__file__).resolve().parents[2] / "story-loop-fr/references/integration.json"
    policies = json.loads(rules.read_text(encoding="utf-8"))
    graph = {}
    completed = set()
    for path in sorted(root.glob("*/story.md")):
        match = re.fullmatch(r"(\d{3})(?:-done)?", path.parent.name)
        if not match:
            continue
        key = match[1]
        if key in graph or key in completed:
            raise ValueError(f"Duplicate story {key}")
        if path.parent.name.endswith("-done"):
            completed.add(key)
            continue
        body = path.read_text(encoding="utf-8-sig")
        section = re.search(r"(?ms)^## Dépendances[^\n]*\n(.*?)(?=^## |\Z)", body)
        if not section:
            raise ValueError(f"Missing dependency section in {path}")
        graph[key] = set(re.findall(r"#(\d{3})\b", section[1]))
        policy = policies.get(key, {})
        graph[key].update(policy.get("additional", []))
        graph[key].difference_update(policy.get("informational", []))
    if not graph and not completed:
        raise ValueError("No story found")
    for deps in graph.values():
        deps.difference_update(completed)
    result = []
    while graph:
        ready = sorted(k for k, deps in graph.items() if not deps)
        if not ready:
            raise ValueError(f"Missing prerequisite or dependency cycle: {graph}")
        result.append(ready)
        graph = {k: deps.difference(ready) for k, deps in graph.items() if k not in ready}
    return result


if __name__ == "__main__":
    print(json.dumps(layers(Path("docs/stories")), indent=2))
