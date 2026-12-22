"""Check the workflow installation and declared agent assignments without running a story."""
import argparse
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path, PureWindowsPath

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
PROFILES = ROOT / ".codex/agents"
WORKFLOW = """story-orchestrator-fr story-plan-fr story-prepare-fr story-design-fr
story-quality-fr story-nfr-fr story-loop-fr story-task-fr validation-workflow-fr
validation-tasks-fr story-bilan-fr story-docs story-delivery-fr story-cleanup-fr
tasks-fr story-fr specification-fr commit-message playwright-cli""".split()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_missions(rows, profiles):
    require(isinstance(rows, list) and rows, "Expected a non-empty mission list")
    seen = {}
    for row in rows:
        role, key, paths = row["role"], row["id"], row["paths"]
        require(role in profiles and key and key not in seen, "Unknown role or duplicate session")
        require(row["scope"] and type(row["minutes"]) is int and row["minutes"] > 0, "Invalid budget or scope")
        require(isinstance(paths, list), "Expected a list of write paths")
        writer = role.startswith("fix_") or role in {"story_realisation", "qa_correction"}
        require(bool(paths) == writer, f"Unexpected write scope for {role}")
        for value in paths:
            path = PureWindowsPath(value)
            require(path.parts and not path.anchor and ".." not in path.parts
                    and path.parts[0].lower() != ".git" and ":" not in value
                    and not set("*?[]").intersection(value), f"Invalid write path {value}")
            resolved = ROOT.joinpath(*path.parts).resolve()
            require(resolved.is_relative_to(ROOT) and not resolved.is_relative_to(ROOT / ".git"),
                    "Write outside workspace")
            if role == "qa_correction":
                require(any(part.lower() in {"test", "tests", "__tests__"} for part in path.parts)
                        or re.search(r"\.(test|spec)\.", path.name), "Tests only")
        if "reviews" in row:
            author = seen.get(row["reviews"])
            require(not writer and (role.startswith("qa_") or role == "story_relecture")
                    and author and author["paths"] and author["scope"] == row["scope"],
                    "Review needs a separate earlier author in the same scope")
        seen[key] = row


def verify():
    profiles = set()
    for path in PROFILES.glob("*.toml"):
        spec = tomllib.loads(path.read_text(encoding="utf-8-sig"))
        require(spec["name"] == path.stem and spec["developer_instructions"].strip(), str(path))
        profiles.add(path.stem)
    for name in WORKFLOW:
        path = SKILLS / name / "SKILL.md"
        text = path.read_text(encoding="utf-8-sig")
        require(f"name: {name}\n" in text, f"Invalid skill {name}")
        for role in re.findall(r"\b(?:qa|design|story|fix)_[a-z][a-z_]+\b", text):
            require(role in profiles, f"Unknown profile {role} in {name}")
        for ref in re.findall(r"\]\((\.\.?/[^)#]+|references/[^)#]+)\)", text):
            require((path.parent / ref).is_file(), f"Broken link {ref} in {name}")
    for path in ["AGENTS.md", "CONTRIBUTING.md", "docs/architecture/gouvernance-agents.md",
                 "config/checkstyle/checkstyle.xml", ".idea/inspectionProfiles/Project_Default.xml"]:
        require((ROOT / path).is_file(), f"Missing {path}")
    print(f"Verified {len(WORKFLOW)} skills and {len(profiles)} profiles")
    return profiles


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--missions", type=Path)
    parser.add_argument("--story", help="Check an existing task plan without making changes")
    args = parser.parse_args()
    profiles = verify()
    if args.missions:
        check_missions(json.loads(args.missions.read_text(encoding="utf-8-sig")), profiles)
        print("Mission declarations valid")
    commands = [[SKILLS / "story-plan-fr/scripts/plan.py"]]
    if args.story:
        commands.append([SKILLS / "story-loop-fr/scripts/cycle.py", "plan", args.story])
    for command in commands:
        subprocess.run([sys.executable, "-B", *command], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    print("Planning checks passed")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
