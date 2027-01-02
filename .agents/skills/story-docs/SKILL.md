---
name: story-docs
description: Generate or refresh a French user guide and functional changelog for a completed IA Cockpit story. Use after successful story validation or on an explicit request for functional documentation or release notes.
---

# Functional documentation

Run `$story-docs story 001` from the target worktree. Use the actual three-digit story ID throughout. This step does not commit, publish a release or change the validation verdict.

## Establish what users can do

1. Read the root project rules, the story under `docs/stories/<id>/` or `<id>-done/`, its acceptance criteria, completed tasks and relevant diff. Check the latest applicable audit and test evidence. On a documentation-only checkout use the implemented behavior and its tests. Resolve mismatches before making claims.
2. In a loop, require the current cycle's final decision to be `RENDRE` or `RENDRE_AVEC_RESERVES`. In an interactive workflow, wait for the required tests and any mandatory or requested user review. Skip failed, partial, planning and read-only runs. Describe only delivered behavior. Mention any optional restriction that affects the user. If nothing changes for users, record why in the handoff and leave both files untouched.

## Write the two deliverables

1. Create or update `docs/functional/<id>.md` in French. Start with the user's goal. Explain prerequisites, the shortest working path, exact visible labels, expected results and recovery from likely errors. Include keyboard navigation for UI changes and any action needed by existing users. Use a realistic anonymized example. Link back to `../../CHANGELOG.md`. Preserve unrelated edits and existing useful guidance. Keep technical setup in the engineering guide.
2. Write a short French summary of the user-visible benefit and any required action. Avoid task numbers in prose, internal identifiers, test counts and implementation details. From the repository root, run the helper below with the actual ID and summary. When using the installed copy, its sibling `scripts/changelog.py` is equivalent.

```powershell
python .agents/skills/story-docs/scripts/changelog.py 001 "Vous pouvez suivre une même action dans plusieurs projets sans la dupliquer."
```

The helper maintains one linked bullet per story under **À paraître** in the root `CHANGELOG.md`. Review the existing entry before replacing it. Merge any human edits into the summary. Never infer a version or release date. On a reported conflict, preserve released sections and reconcile the pending entry only.

## Verify and hand off

Compare each instruction with the UI or tests. Check the links both ways, including after any story directory rename. Run the same command with `--check` to verify the entry without writing. Review both files, including untracked files. Return their paths and the verification result for the final report and PR. If documentation is incomplete, report what failed and resume this step before delivery without rerunning the implementation or changing the audit.
