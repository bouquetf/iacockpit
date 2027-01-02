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


def read_record(path):
    def plan_object(pairs):
        require(sum(key == "diagnosticsPolicy" for key, _ in pairs) <= 1,
                "Duplicate diagnostics policy")
        fields = dict(pairs)
        require(len(fields) == len(pairs), "Duplicate field in cycle record")
        return fields

    record = json.loads(read(path), object_pairs_hook=plan_object)
    require(isinstance(record, dict), "Invalid cycle record")
    return record


def read_plan(path):
    plan = read_record(path)
    return plan, diagnostics_policy(plan)


def plan_fingerprint(plan):
    # Bind the original names as well as the contents, independent of JSON formatting.
    return hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def story_fingerprint(story):
    return hashlib.sha256((story / "story.md").read_bytes()).hexdigest()


def audit_index(story, plan, name):
    require(isinstance(name, str) and re.fullmatch(r"[\w-]+", name) and name not in plan["audits"],
            "A new audit is required")
    folder = story / "validation"
    index = folder / name / "index.md"
    require(index.resolve().is_relative_to(folder.resolve()), "Audit outside the validation directory")
    return index.read_bytes()


def example_fingerprints(story):
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted((story / "story").glob("task-*-examples*.http"))}


def task_transitions(plan, current):
    closed = sorted(set(plan["ordre"]) & set(current["terminees"]))
    created = sorted(set(current["ordre"]) - set(plan["ordre"]) - set(plan["terminees"]))
    return closed, created


def examples_match(plan, examples, closed, created):
    expected = plan["exampleFingerprints"].copy()
    for number in closed:
        name = f"task-{number}-examples.http"
        done = f"task-{number}-examples-done.http"
        if name in expected:
            if done in expected:
                return False
            expected[done] = expected.pop(name)
    # Validation can add tasks with their own examples.
    for number in created:
        name = f"task-{number}-examples.http"
        if name in examples:
            expected.setdefault(name, examples[name])
    return expected == examples


def task_snapshot(story, current):
    # The regular inventory only fingerprints open prompts.
    completed = {number: hashlib.sha256((story / "story" / f"task-{number}-done.md").read_bytes()).hexdigest()
                 for number in current["terminees"]}
    return dict(current, completedFingerprints=completed, exampleFingerprints=example_fingerprints(story))


def completed_match(plan, completed):
    initial = plan.get("completedFingerprints")
    if not isinstance(initial, dict) or set(initial) != set(plan["terminees"]):
        return False
    # Only prompts that were open in the plan can join the completed set.
    expected = initial.copy()
    for number in completed.keys() & set(plan["ordre"]):
        expected[number] = plan["taches"][number]["empreinte"]
    return expected == completed


def continuation_scope(last, previous, identity, story, current):
    plan, _ = read_plan(last / "plan.json")
    mandate = plan.get("mandate")
    require(isinstance(mandate, str) and mandate.strip() and mandate == previous.get("mandate"),
            "Missing or inconsistent mandate")
    require(previous.get("humanDecisionRequired") is False and previous.get("decision") == "CONTINUER"
            and previous.get("verdict") == "NO GO" and previous.get("reasons") == [],
            "The last report does not allow continuation")
    require(all(type(record.get("attempt")) is int and record["attempt"] == 1 for record in (plan, previous)),
            "Continuation requires a completed first attempt")
    for name in ("bilan.md", "transmis.md"):
        require((last / name).is_file() and read(last / name).strip(), f"Missing or empty {name}")
    require(plan.get("git") == identity, "Git target changed since the mandate")
    require(plan.get("storyFingerprint") == story_fingerprint(story), "Story changed since the mandate")
    audit = audit_index(story, plan, previous.get("audit"))
    require(previous.get("auditFingerprint") == hashlib.sha256(audit).hexdigest(),
            "Audit changed since the report")
    require(current["disponibles"] and previous.get("restantes") == current["ordre"]
            and previous.get("taskInventory") == current,
            "Task inventory changed since the report")
    require(completed_match(plan, current["completedFingerprints"]),
            "Missing or inconsistent initial completed task fingerprints")
    closed, created = task_transitions(plan, current)
    require(isinstance(plan.get("exampleFingerprints"), dict)
            and examples_match(plan, current["exampleFingerprints"], closed, created),
            "Missing or inconsistent initial HTTP example fingerprints")
    require(previous.get("planFingerprint") == plan_fingerprint(plan),
            "Missing plan fingerprint or plan changed since the report")
    return dict(continuedAfter=last.name, objective=mandate, mandate=mandate,
                storyFingerprint=plan["storyFingerprint"])


class SingleOption(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        require(getattr(namespace, self.dest) is None, f"Duplicate option {option_string}")
        setattr(namespace, self.dest, True if self.nargs == 0 else values)


def parse_args():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("action", choices=["plan", "debut", "bilan"])
    parser.add_argument("story")
    parser.add_argument("--audit", action=SingleOption, help="Validation directory for this cycle")
    parser.add_argument("--nouvelle", action=SingleOption, nargs=0, help="Explicitly requested new series")
    parser.add_argument("--facultatives", action=SingleOption, nargs=0, help="Only optional tasks remain")
    parser.add_argument("--accord", action=SingleOption, help="Last completed cycle approved by the user")
    parser.add_argument("--objectif", action=SingleOption, help="Scope chosen by the user for the next cycle")
    parser.add_argument("--mandat", action=SingleOption, help="Initial objective covering one corrective cycle")
    parser.add_argument("--poursuivre", action=SingleOption, help="Last cycle reported under the mandate")
    args = parser.parse_args()
    approval = args.accord is not None or args.objectif is not None or args.nouvelle
    require(args.action == "bilan" or (args.audit is None and not args.facultatives),
            "Audit options are only valid for a report")
    require(args.action == "debut" or (not approval and args.mandat is None and args.poursuivre is None),
            "Start options are only valid when starting a cycle")
    if args.poursuivre is not None:
        require(not approval and args.mandat is None, "Use --poursuivre alone")
    if approval:
        require(args.accord and args.objectif and args.objectif.strip(),
                "Approval requires both --accord and a non-empty --objectif")
        args.objectif = args.objectif.strip()
    if args.mandat is not None:
        args.mandat = args.mandat.strip()
        require(args.mandat, "A mandate requires a non-empty objective")
        require(not approval or (args.nouvelle and args.objectif == args.mandat),
                "A new mandate must match the approved objective of a new series")
    return args


def main():
    args = parse_args()
    m = re.fullmatch(r"(?:story-)?(\d{1,3})", args.story)
    require(m, "Identifiant de story invalide")
    story = Path("docs/stories") / m[1].zfill(3)
    require(not story.with_name(story.name + "-done").exists(), "Story already integrated")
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
    history = sorted((p for p in cycles.glob("*") if p.is_dir() and p.name.isdigit()), key=lambda p:int(p.name))
    last = history[-1] if history else None
    opened = last and not (last / "resultat.json").exists()
    if args.action == "debut":
        require((args.accord is None and args.poursuivre is None) or (last and not opened),
                "No completed cycle awaiting approval or continuation")
        require(not args.mandat or not last or args.nouvelle, "A mandate must start a series")
        if opened:
            old, _ = read_plan(last / "plan.json")
            require(old["git"] == identity, "Reprise impossible sans vérifier le changement de cible Git")
            if "mandate" in old:
                require(old.get("storyFingerprint") == story_fingerprint(story), "Story changed since the mandate")
            print("REPRISE", last)
            return
        attempt = 1
        scope = {}
        if args.mandat or args.poursuivre is not None:
            current = task_snapshot(story, current)
        if last:
            previous = read_record(last / "resultat.json")
            if args.poursuivre is not None:
                require(args.poursuivre == last.name, "Continuation must reference the last completed cycle")
                scope = continuation_scope(last, previous, identity, story, current)
            else:
                require(args.accord == last.name,
                        "Obtain user approval first, then supply --accord " + last.name + " and --objectif")
                scope = dict(approvedAfter=last.name, objective=args.objectif)
                require((last/"bilan.md").is_file(), "Write the report before starting another cycle")
                require((last/"transmis.md").is_file(), "Present the report before starting another cycle")
                require(previous["decision"] in {"CONTINUER", "PAUSE", "RENDRE", "RENDRE_AVEC_RESERVES", "INCOHERENCE"},
                        "Unknown cycle decision")
                require(previous["decision"] == "CONTINUER" or args.nouvelle,
                        "A pause or completed validation requires an explicit new series")
            if previous["decision"] == "CONTINUER":
                require(not args.nouvelle, "Cannot reset an active cycle budget")
                attempt = previous.get("attempt", 1) + 1
                require(attempt <= MAX_CYCLES, "Cycle budget exhausted")
        if args.mandat:
            scope.update(mandate=args.mandat, storyFingerprint=story_fingerprint(story))
        dest = cycles / f"{int(last.name)+1 if last else 1:03d}"
        audits = [p.name for p in (story/"validation").glob("*") if p.is_dir()]
        dest.mkdir(parents=True, exist_ok=False)
        save(dest/"plan.json", dict(git=identity, audits=audits, attempt=attempt,
                                   diagnosticsPolicy=DIAGNOSTICS_POLICY, **scope, **current))
        print("DEBUT", dest)
        return
    require(opened, "Aucun cycle ouvert")
    before, policy = read_plan(last / "plan.json")
    require(before["git"] == identity, "La cible Git a changé")
    name = args.audit
    audit = audit_index(story, before, name)
    lines = audit.decode("utf-8-sig").splitlines()
    require(lines, "Empty audit index")
    body = "\n".join(lines)
    title = lines[0].strip().strip("*")
    verdict = re.search(r"\b(NO GO|GO avec réserves|GO)$", title)
    require(verdict, "Verdict absent ou ambigu dans le titre")
    closed, created = task_transitions(before, current)
    missing = set(before["ordre"]) - set(closed) - set(current["ordre"])
    require(not missing, f"Tâches disparues {missing}")
    for n in closed:
        prompt = story / "story" / f"task-{n}-done.md"
        require(hashlib.sha256(prompt.read_bytes()).hexdigest() == before["taches"][n]["empreinte"],
                "Contenu du prompt modifié à la clôture #" + n)
        require(not list(prompt.parent.glob(f"task-{n}-examples.http")), "Exemple non clôturé #" + n)
    issues = sorted(set(re.findall(r"\b[A-Z]+\d+\b", " ".join(
        line.split("]")[0] for line in lines if line.startswith("| [") and ".md)" in line))))
    prev = read_record(history[-2] / "resultat.json") if len(history) > 1 else {}
    attempt = before.get("attempt", 1)
    mandate = before.get("mandate")
    if "mandate" in before:
        require(isinstance(mandate, str) and mandate.strip(), "Invalid mandate")
        require(type(before.get("attempt")) is int and 1 <= attempt <= MAX_CYCLES, "Invalid mandate attempt")
        current = task_snapshot(story, current)
    causes = sorted(set(re.findall(r"(?m)^- Cause stable : ([a-z0-9][a-z0-9._-]*)[ \t]*$", body)))
    reasons = []
    if mandate and "completedFingerprints" in before:
        if not completed_match(before, current["completedFingerprints"]):
            require(verdict[1] == "NO GO", "Completed tasks changed since the mandate")
            reasons.append("completed-changed")
    if mandate and "exampleFingerprints" in before:
        require(isinstance(before["exampleFingerprints"], dict), "Invalid example fingerprints")
        if not examples_match(before, current["exampleFingerprints"], closed, created):
            require(verdict[1] == "NO GO", "HTTP examples changed since the mandate")
            reasons.append("example-changed")
    if mandate and before.get("storyFingerprint") != story_fingerprint(story):
        require(verdict[1] == "NO GO", "Story changed since the mandate")
        reasons.append("story-changed")
    if mandate and any(before["taches"][n]["empreinte"] != current["taches"][n]["empreinte"]
                       for n in set(before["ordre"]).intersection(current["ordre"])):
        require(verdict[1] == "NO GO", "Open prompts changed since the mandate")
        reasons.append("prompt-changed")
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
        if re.search(r"(?m)^- Blocage externe : oui[ \t]*$", body):
            reasons.append("external-blocker")
    repeated = bool(reasons)
    if args.facultatives:
        require(verdict[1] == "GO avec réserves" and (last/"reserves.md").is_file(),
                "Justifier les tâches facultatives dans reserves.md")
        require(all(t["priorite"] != 0 for t in current["taches"].values()), "Priorité P0 encore ouverte")
    decision = decide(verdict[1], current["ordre"], repeated, args.facultatives)
    # Legacy mandates can finish, but lack the baseline for automatic continuation.
    can_continue = (decision == "CONTINUER" and mandate is not None
                    and "completedFingerprints" in before and "exampleFingerprints" in before)
    result = dict(diagnosticsPolicy=policy, humanDecisionRequired=not can_continue,
                  attempt=attempt, causes=causes, reasons=reasons, audit=name, verdict=verdict[1], constats=issues, cloturees=closed,
                  nouvelles=created, restantes=current["ordre"], decision=decision)
    if mandate:
        result["mandate"] = mandate
    if can_continue:
        result["planFingerprint"] = plan_fingerprint(before)
        result["auditFingerprint"] = hashlib.sha256(audit).hexdigest()
        result["taskInventory"] = current
    save(last/"resultat.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as error:
        raise SystemExit(str(error))
