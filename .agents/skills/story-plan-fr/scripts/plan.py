"""Print dependency layers from the story documents without changing Git."""
import json
import re
from pathlib import Path


def layers(root):
    graph = {}
    for path in sorted(root.glob("*/story.md")):
        match = re.fullmatch(r"(\d{3})(?:-done)?", path.parent.name)
        if not match:
            continue
        key = match[1]
        if key in graph:
            raise ValueError(f"Duplicate story {key}")
        body = path.read_text(encoding="utf-8-sig")
        section = re.search(r"(?ms)^## Dépendances[^\n]*\n(.*?)(?=^## |\Z)", body)
        if not section:
            raise ValueError(f"Missing dependency section in {path}")
        graph[key] = set(re.findall(r"#(\d{3})\b", section[1]))
    if not graph:
        raise ValueError("No story found")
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
