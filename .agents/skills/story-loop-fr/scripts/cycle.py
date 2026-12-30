"""Planifier une vague et rapprocher son résultat d'un nouvel audit local."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

def read(path):
    return path.read_text(encoding="utf-8-sig")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def save(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")

AGENTS = Path(__file__).resolve().parents[4] / ".codex/agents"
MAX_CYCLES = 2
DIAGNOSTICS_POLICY = "errors-v1"


def assignment(body, number):
    labels = re.findall(r"(?m)\b(Responsable|Relecteur|Relecture(?: indépendante)?)[ \t]*:", body)
    if not labels and not re.search(r"(?m)^- Constats\s*:", body):
        return "story_realisation", "story_relecture"
    pattern = r"(?m)\b{}[ \t]*:[ \t]*(?:`(\w+)`|(\w+))(?=[ \t]*(?:$|[·•,;|—–-]|Relect))"
    roles = []
    for label, prefixes in (("Responsable", ("fix_", "story_realisation")),
                            ("(?:Relecteur|Relecture(?: indépendante)?)", ("qa_", "story_relecture"))):
        values = [a or b for a, b in re.findall(pattern.format(label), body)]
        require(len(labels) == 2 and len(values) == 1, f"Invalid or duplicate assignment #{number}")
        role = values[0]
        require(role.startswith(prefixes) and role not in {"qa_correction", "qa_planification"}
                and (AGENTS / f"{role}.toml").is_file(),
                f"Unknown or unsuitable profile {role} for #{number}")
        roles.append(role)
    return roles


def inventory(story):
    folder = story / "story"
    require((story / "story.md").is_file(), "Story absente")
    require(not (folder / "questions.md").exists(), "Questions à résoudre dans story/questions.md")
    tasks, done, seen = {}, set(), set()
    for path in sorted(folder.glob("task-*.md")):
        m = re.fullmatch(r"task-(\d{3,})(-done)?\.md", path.name)
        if not m:
            continue
        num = m[1]
        require(num not in seen, f"Deux états pour #{num}")
        seen.add(num)
        if m[2]:
            done.add(num)
            continue
        body = read(path)
        dep = re.search(r"(?im)^-\s*Dépend de\s*:[ \t]*(.*)$", body)
        deps = re.findall(r"#(\d+)", dep[1]) if dep else []
        if dep and not deps:
            require(re.fullmatch(r"(?i)aucun[e]?\.?", dep[1].strip()), f"Prérequis à clarifier #{num}")
        rank = re.search(r"\bP(\d+)\b", body)
        owner, reviewer = assignment(body, num)
        tasks[num] = dict(priorite=int(rank[1]) if rank else 99,
                          dependances=[v.zfill(3) for v in deps],
                          responsable=owner,
                          relecture=reviewer,
                          empreinte=hashlib.sha256(path.read_bytes()).hexdigest())
    require(seen, "Aucune tâche définie. Vérifier le découpage tasks-fr.")
    order, ready = [], []
    left = set(tasks)
    while left:
        eligible = [n for n in left if set(tasks[n]["dependances"]) <= done.union(order)]
        require(eligible, "Cycle ou prérequis absent pour " + ", ".join(sorted(left)))
        if not order:
            ready = sorted(eligible, key=lambda n: (tasks[n]["priorite"], int(n)))
        chosen = min(eligible, key=lambda n: (tasks[n]["priorite"], int(n)))
        order.append(chosen)
        left.remove(chosen)
    return dict(ordre=order, disponibles=ready, terminees=sorted(done), taches=tasks)

def decide(verdict, pending, repeated, optional=False):
    if verdict == "GO":
        return "RENDRE" if not pending else "INCOHERENCE"
    if verdict == "GO avec réserves":
        return "RENDRE_AVEC_RESERVES" if not pending or optional else "INCOHERENCE"
    require(verdict == "NO GO", "Verdict inconnu")
    return "PAUSE" if not pending or repeated else "CONTINUER"

def diagnostics_policy(plan):
    policy = plan.get("diagnosticsPolicy", "strict")
    require(policy in ("strict", "regressions-v1", "errors-v1"), "Unsupported diagnostics policy")
    return policy


def read_plan(path):
    def plan_object(pairs):
        require(sum(key == "diagnosticsPolicy" for key, _ in pairs) <= 1,
                "Duplicate diagnostics policy")
        return dict(pairs)

    plan = json.loads(read(path), object_pairs_hook=plan_object)
    return plan, diagnostics_policy(plan)


def documented_pause(result):
    return (result.get("decision") == "PAUSE" and result.get("validationGlobale") is False
            and result.get("humanDecisionRequired") is True
            and "audit" in result and result["audit"] is None
            and "verdict" in result and result["verdict"] is None)


def has_text(path):
    return path.is_file() and not path.is_symlink() and bool(read(path).strip())


def formal_cycles(folders):
    history = []
    for folder in folders:
        marker = folder / "documentation.json"
        if not marker.exists():
            history.append(folder)
            continue
        require(history and has_text(marker) and not folder.is_symlink()
                and folder.resolve() == folder.absolute(), "Invalid documentation folder")
        previous = history[-1]
        require(json.loads(read(marker)) == {"kind": "documentation", "after": previous.name}
                and (previous / "plan.json").is_file() and (previous / "resultat.json").is_file()
                and documented_pause(json.loads(read(previous / "resultat.json"))),
                "Documentation must reference a recorded partial pause")
        require(all(p == marker or (p.suffix == ".md" and p.name != "bilan.md" and has_text(p))
                    for p in folder.iterdir())
                and all(has_text(folder / name) for name in ("bilan-partiel.md", "transmis.md", "suivi.md")),
                "Documentation must contain only notes, a partial report, tracking and handoff")
    return history


def preflight(story, operation=None):
    """Check managed skills and dependency evidence on a freshly observed remote base."""
    document = read(story / "story.md")
    section = re.search(r"(?ms)^## Dépendances[^\n]*\n(.*?)(?=^## |\Z)", document)
    require(section, "Missing dependency section")
    required = set(re.findall(r"#([0-9]{3})\b", section[1]))
    rules = Path(__file__).resolve().parents[1] / "references/integration.json"
    policy = json.loads(read(rules)).get(story.name, {})
    required.update(policy.get("additional", []))
    if operation:
        operations = policy.get("operations", {})
        require(operation in operations, "Unknown operation for this story")
        required.update(operations[operation])
    required.difference_update(policy.get("informational", []))
    command = ["iaflow", "preflight", "--json"]
    for number in sorted(required):
        require(re.fullmatch(r"[0-9]{3}", number), "Invalid prerequisite")
        command.extend(["--proof", f"docs/stories/{number}-done/story.md"])
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        raise ValueError(result.stdout or result.stderr or "Workflow preflight failed")
    data = json.loads(result.stdout)
    require(data["status"] == "ready", "Workflow update required")
    if required:
        remote = subprocess.check_output(
            ["git", "ls-remote", "--exit-code", "origin", "refs/heads/master"], text=True).split()
        require(remote == [data["baseSha"], "refs/heads/master"],
                "Remote master changed. Refresh origin/master and check dependencies again")
    return dict(workflow=data["installed"], prerequisites=sorted(required), base=data.get("baseSha"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["plan", "debut", "bilan", "synthese", "preflight"])
    parser.add_argument("story")
    parser.add_argument("--audit", help="Nom du dossier de validation de cette vague")
    parser.add_argument("--nouvelle", action="store_true", help="Relance explicitement demandée après restitution")
    parser.add_argument("--facultatives", action="store_true", help="Restes vérifiés comme facultatifs")
    parser.add_argument("--accord", help="Last completed cycle approved by the user")
    parser.add_argument("--objectif", help="Scope chosen by the user for the next cycle")
    parser.add_argument("--lot", nargs="+", help="Task IDs covered by one outcome")
    parser.add_argument("--operation", help="Check operation-specific prerequisites")
    args = parser.parse_args()
    require(not args.operation or args.action in ("debut", "preflight"), "Unexpected operation")
    require(not args.lot or args.action == "debut", "A batch can only be set at cycle start")
    approval = args.accord is not None or args.objectif is not None or args.nouvelle
    require(not approval or args.action == "debut", "Approval is only valid when starting a cycle")
    m = re.fullmatch(r"(?:story-)?(\d{1,3})", args.story)
    require(m, "Identifiant de story invalide")
    story = Path("docs/stories") / m[1].zfill(3)
    require(not story.with_name(story.name + "-done").exists(), "Story already integrated")
    if args.action == "preflight":
        print(json.dumps(preflight(story, args.operation), indent=2))
        return
    current = inventory(story)
    if args.action == "plan":
        print(json.dumps(current, ensure_ascii=False, indent=2))
        return
    def git(*git_args):
        return subprocess.check_output(["git", *git_args], text=True).strip()
    identity = dict(racine=git("rev-parse","--show-toplevel"), branche=git("branch","--show-current"),
                    head=git("rev-parse","HEAD"))
    require(Path(identity["racine"]).resolve() == Path.cwd(), "Partir de la racine du worktree")
    cycles = story / "cycles"
    folders = sorted((p for p in cycles.glob("*") if p.is_dir() and p.name.isdigit()), key=lambda p:int(p.name))
    history = formal_cycles(folders)
    last = history[-1] if history else None
    opened = last and not (last / "resultat.json").exists()
    if args.action == "debut":
        operation = args.operation
        if story.name == "059" and "B03" in (args.lot or []):
            require(operation in (None, "B03"), "Conflicting operation")
            operation = "B03"
        evidence = preflight(story, operation) if operation else preflight(story)
        initial = args.lot and not last and args.accord is None and not args.nouvelle
        require(not (opened and args.lot), "Cannot change an open batch")
        require(initial or not approval or (last and not opened), "No completed cycle awaiting approval")
        if opened:
            require((last / "plan.json").is_file(), "Missing cycle plan, reconcile the folder before resuming")
            old, _ = read_plan(last / "plan.json")
            require(old["git"] == identity, "Reprise impossible sans vérifier le changement de cible Git")
            print("REPRISE", last)
            return
        attempt = 1
        scope = {}
        if last:
            require(args.accord == last.name and args.objectif and args.objectif.strip(),
                    "Obtain user approval first, then supply --accord " + last.name + " and --objectif")
            scope = dict(approvedAfter=last.name, objective=args.objectif.strip())
            previous = json.loads(read(last/"resultat.json"))
            partial = documented_pause(previous) and has_text(last / "bilan-partiel.md")
            require(has_text(last / "bilan.md") or partial, "Write the report before starting another cycle")
            require(has_text(last / "transmis.md"), "Present the report before starting another cycle")
            if partial:
                initial, _ = read_plan(last / "plan.json")
                require(initial["git"] == identity, "Check the paused cycle Git identity before restarting")
            if last != folders[-1]:
                require(partial, "Missing partial report for documentation handoff")
                scope["documentation"] = [p.name for p in folders[folders.index(last) + 1:]]
            if previous["decision"] in {"RENDRE", "RENDRE_AVEC_RESERVES", "INCOHERENCE"}:
                require(args.nouvelle, "Validation terminée ou incohérente. Rendre la main.")
            else:
                require(previous["decision"] != "PAUSE" or args.nouvelle,
                        "Pause. Vérifier le déblocage avant la reprise explicite.")
            if previous["decision"] == "CONTINUER":
                require(not args.nouvelle, "Cannot reset an active cycle budget")
                attempt = previous.get("attempt", 1) + 1
                require(attempt <= MAX_CYCLES, "Cycle budget exhausted")
        if args.lot:
            require(args.objectif and args.objectif.strip(), "Missing batch objective")
            selected = set(args.lot)
            require(len(selected) == len(args.lot) and selected <= set(current["ordre"]),
                    "Expected distinct open task IDs")
            for number in selected:
                require(set(current["taches"][number]["dependances"]) <= selected.union(current["terminees"]),
                        "Missing dependency for " + number)
            scope.update(objective=args.objectif.strip(), lot=[n for n in current["ordre"] if n in selected])
        dest = cycles / f"{int(folders[-1].name)+1 if last else 1:03d}"
        audits = [p.name for p in (story/"validation").glob("*") if p.is_dir()]
        dest.mkdir(parents=True, exist_ok=False)
        save(dest/"plan.json", dict(git=identity, preflight=evidence, audits=audits, attempt=attempt,
                                   diagnosticsPolicy=DIAGNOSTICS_POLICY, **scope, **current))
        print("DEBUT", dest)
        return
    if args.action == "synthese":
        require(last, "No cycle to summarize")
        plan, _ = read_plan(last / "plan.json")
        outcome = {} if opened else json.loads(read(last / "resultat.json"))
        scope = plan.get("lot", plan["ordre"])
        print(f"# Story {story.name} · cycle {last.name} (draft)")
        print(plan.get("objective", ""))
        print("Revision at start", plan["git"]["head"])
        if plan["git"] != identity:
            print("Warning: checkout changed since cycle start")
        print("Scope", ", ".join(scope))
        print("Recorded decision", outcome.get("decision", "pending"))
        print("Recorded verdict", outcome.get("verdict") or "none")
        print("Open now", ", ".join(current["ordre"]) or "—")
        print("\n## Task receipts")
        for number in scope:
            task = plan["taches"][number]
            receipt = f"task-{number}.md"
            evidence = f"[{receipt}](./{receipt})" if has_text(last / receipt) else "missing receipt"
            state = "closed" if number in current["terminees"] else "open" if number in current["ordre"] else "missing"
            print(f"- {number} · {state} · {task.get('responsable') or '—'} · {task.get('relecture') or '—'} · {evidence}")
        print("\n## Evidence")
        for item in sorted(last.iterdir()):
            if (item.is_file() and re.fullmatch(r"[\w-]+[.](?:md|json)", item.name)
                    and not item.name.startswith(("task-", "bilan", "transmis"))):
                print(f"- [{item.name}](./{item.name})")
        return
    require(opened, "Aucun cycle ouvert")
    before, policy = read_plan(last / "plan.json")
    require(before["git"] == identity, "La cible Git a changé")
    name = args.audit
    require(name and re.fullmatch(r"[\w-]+",name) and name not in before["audits"], "Audit neuf requis")
    index = story / "validation" / name / "index.md"
    require(index.resolve().is_relative_to((story / "validation").resolve()), "Audit hors cible")
    title = read(index).splitlines()[0].strip().strip("*")
    verdict = re.search(r"\b(NO GO|GO avec réserves|GO)$", title)
    require(verdict, "Verdict absent ou ambigu dans le titre")
    closed = sorted(set(before["ordre"]) & set(current["terminees"]))
    if "lot" in before:
        newly_done = set(current["terminees"]) - set(before["terminees"])
        require(newly_done <= set(before["lot"]), "Closure outside the approved batch")
    created = sorted(set(current["ordre"]) - set(before["ordre"]))
    missing = set(before["ordre"]) - set(closed) - set(current["ordre"])
    require(not missing, f"Tâches disparues {missing}")
    for n in closed:
        prompt = story / "story" / f"task-{n}-done.md"
        require(hashlib.sha256(prompt.read_bytes()).hexdigest() == before["taches"][n]["empreinte"],
                "Contenu du prompt modifié à la clôture #" + n)
        require(not list(prompt.parent.glob(f"task-{n}-examples.http")), "Exemple non clôturé #" + n)
    issues = sorted(set(re.findall(r"\b[A-Z]+\d+\b", " ".join(
        line.split("]")[0] for line in read(index).splitlines() if line.startswith("| [") and ".md)" in line))))
    prev = json.loads(read(history[-2]/"resultat.json")) if len(history)>1 else {}
    attempt = before.get("attempt", 1)
    causes = sorted(set(re.findall(r"(?m)^- Cause stable : ([a-z0-9][a-z0-9._-]*)[ \t]*$", read(index))))
    reasons = []
    if verdict[1] == "NO GO":
        if attempt >= MAX_CYCLES:
            reasons.append("cycle-budget")
        if attempt > 1 and prev.get("verdict") == "NO GO":
            if set(prev.get("constats", [])) & set(issues) or set(prev.get("causes", [])) & set(causes):
                reasons.append("recurring-finding")
            if not closed:
                reasons.append("no-closure")
        if not current["ordre"]:
            reasons.append("no-action")
        if re.search(r"(?m)^- Blocage externe : oui[ \t]*$", read(index)):
            reasons.append("external-blocker")
    repeated = bool(reasons)
    if args.facultatives:
        require(verdict[1] == "GO avec réserves" and (last/"reserves.md").is_file(),
                "Justifier les tâches facultatives dans reserves.md")
        require(all(t["priorite"] != 0 for t in current["taches"].values()), "Priorité P0 encore ouverte")
    decision = decide(verdict[1], current["ordre"], repeated, args.facultatives)
    result = dict(diagnosticsPolicy=policy, humanDecisionRequired=True,
                  attempt=attempt, causes=causes, reasons=reasons, audit=name, verdict=verdict[1], constats=issues, cloturees=closed,
                  nouvelles=created, restantes=current["ordre"], decision=decision)
    save(last/"resultat.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as error:
        raise SystemExit(str(error))
