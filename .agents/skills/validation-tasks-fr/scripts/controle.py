"""Read-only check of story validation findings and their tasks."""
import argparse
import re
from graphlib import TopologicalSorter, CycleError
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("index", type=Path)
parser.add_argument("--strict", action="store_true")
args = parser.parse_args()
index = args.index.resolve(strict=True)
root = index.parents[2]
tasks = root / "story"
if index.name != "index.md" or index.parents[1].name != "validation" or not tasks.is_dir():
    parser.error("Expected <story>/validation/<run>/index.md and <story>/story/")

def ids(value):
    return re.findall(r"\b[A-Z]+\d+\b", value)

def fail(message):
    raise SystemExit(message)

findings = {}
requirements = {}
priority = {}
for line in index.read_text(encoding="utf-8-sig").splitlines():
    match = re.match(r"^\|\s*\[([^]]+)\]\(([^)]+\.md)\)", line)
    if not match:
        continue
    label, target = match.groups()
    if Path(target).name != target or not (index.parent / target).is_file():
        fail("Missing local finding: " + target)
    keys = ids(label)
    if not keys:
        fail("Missing finding ID: " + label)
    for key in keys:
        if key in findings:
            fail("Duplicate finding: " + key)
        findings[key] = target
        rank = re.search(r"\bP(\d+)\b", line)
        priority[key] = int(rank[1]) if rank else 99
        requirements[key] = re.findall(r"\[([A-Z]+\d+)\]\(", line[match.end():])

active, closed, deps, numbers = {}, {}, {}, set()
maximum = 0
for path in sorted(tasks.glob("task-*")):
    prefix = re.match(r"task-(\d+)", path.name)
    if prefix:
        maximum = max(maximum, int(prefix[1]))
    match = re.fullmatch(r"task-(\d+)(-done)?\.md", path.name)
    if not match:
        continue
    number, done = match.groups()
    if number in numbers:
        fail("Duplicate task number: " + number)
    numbers.add(number)
    text = path.read_text(encoding="utf-8-sig")
    tag = re.search(r"^- Constats : (.+)$", text, re.M)
    if not tag:
        continue
    if done:
        for key in ids(tag[1]):
            closed[key] = number
        continue
    for key in ids(tag[1]):
        if key in active:
            fail("Duplicate pending task for " + key)
        active[key] = number
    dependency = re.search(r"^- Dépend de : (.+)$", text, re.M)
    if not dependency:
        fail("Missing dependency field: " + path.name)
    deps[number] = re.findall(r"#(\d+)", dependency[1])
    if args.strict:
        for heading in ("## Objectif", "## Contexte", "## Prompt", "### Fichiers concernés",
                        "### Signatures / Structures", "### Tests à implémenter",
                        "### Critère de fin - tests verts", "### Documentation"):
            if heading not in text:
                fail("Missing section in " + path.name + " " + heading)
        for link in re.findall(r"\]\(([^)]+\.md)\)", text):
            if not (tasks / link).is_file():
                fail("Missing link " + link)
        if "### Exemples d'API" in text and not (tasks / f"task-{number}-examples.http").is_file():
            fail("Missing HTTP example: " + number)

missing = []
for key in findings:
    if key in active:
        print(key, "->", active[key])
        for dep in requirements[key]:
            expected = active.get(dep, closed.get(dep))
            if expected != active[key] and expected not in deps[active[key]]:
                fail(f"{key}: missing dependency {dep}")
    elif key in closed:
        print(key, "closed", closed[key], "verify recurrence")
    else:
        missing.append(key)
        print(key, "unassigned")
if args.strict:
    if missing:
        fail("Unassigned: " + ", ".join(missing))
    if not findings and "NO GO" in index.read_text(encoding="utf-8-sig").splitlines()[0]:
        fail("NO GO without finding rows")
    for number, parents in deps.items():
        if not set(parents) <= numbers:
            fail("Unknown dependency of " + number)
    ranks = {n: min((priority.get(k, 99) for k, task in active.items() if task == n), default=99)
             for n in deps}
    graph = TopologicalSorter({n: set(parents).intersection(deps) for n, parents in deps.items()})
    try:
        graph.prepare()
    except CycleError as error:
        fail("Dependency cycle: " + " -> ".join(error.args[1]))
    ready, order = set(), []
    while graph.is_active():
        ready.update(graph.get_ready())
        current = min(ready, key=lambda n: (ranks[n], int(n)))
        ready.remove(current)
        order.append(current)
        graph.done(current)
    print("Order:", *order)
print(f"Next: {maximum+1:03d}")
