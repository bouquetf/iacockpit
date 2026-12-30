# IA Cockpit project instructions

Use [.agents/skills](.agents/skills) as the authoritative workflow and [.codex/agents](.codex/agents) for role definitions. Follow [agent governance](docs/architecture/gouvernance-agents.md) before assigning work. Start with [story-orchestrator-fr](.agents/skills/story-orchestrator-fr/SKILL.md) for a full development cycle. See the [portable setup](docs/guides/workflow.md).

Read [CONTRIBUTING.md](CONTRIBUTING.md) before writing code or preparing commits. Apply these rules in all workflows and pass them to delegated agents, including agents starting with an empty context.

- Use JDK 25 for Gradle, compilation, tests and IDE inspections. Keep the application build and runtime images on Java 25.
- Write new and modified code, comments, tests and commit messages in English, even when the conversation or skill is in French. Review changed lines and the final commit message for language consistency.
- Keep user documentation in the language of the existing guide. Preserve actual interface labels when explaining a workflow.
- On successful story delivery, run [story-docs](.agents/skills/story-docs/SKILL.md) before the final report or delivery commit. For a validation loop, do this only on a confirmed GO or GO with optional reservations. Include links to the functional guide and changelog in the handoff.
- A read-only audit, planning run or failed cycle must not publish functional changes. Do not rewrite existing commits or release history to apply these rules.

## Linear integration

Run `python -B tools/linear_history.py` from the trusted repository root on setup. Keep story, integration and master histories linear. Replay divergent story changes on the updated base and validate again. Check ancestry and reject any merge commit in the incoming range before `git merge --ff-only`. Use only rebase or squash for pull requests, including story closure. Never force-push shared history.

## Jenkins and human approval before merging

For an authorized independent PR review, assign `iaflow_pr_reviewer` with [iaflow-pr-review](.agents/skills/iaflow-pr-review/SKILL.md) in a fresh read-only session. The coordinator saves the reading pack outside Git, links it for human review and records only the actual reply.

Follow the [independent attestation handoff](docs/guides/attestation-independante.md). If a mandatory receipt is missing, publish the blocked review and ask the human how to proceed in the same turn. After independent verification, ask the human to finalize the review separately. Confirm the dashboard actually holds each pending question, including with older clients. Never treat a reply as a receipt or a merge decision.

On terminal PR CI, run the [parallel review](docs/guides/workflow.md#revue-parallèle-après-jenkins) in the same turn. Invite human inspection while starting authorized independent analysis. Do not mark the session stopped after collecting evidence. Reconcile interrupted reviews before relaunching. Present the report and ask only for the next eligible decision.

Open a separate pull request for each story. Include its target story number in the title (for example, [#031] Secure gateway mutations). After committing and pushing a story, verify the remote branch SHA and run the trusted Jenkins build on that exact revision. Follow [the release gate](docs/guides/workflow.md#validation-jenkins-avant-fusion). Wait for a terminal status and verify the build evidence. Report the result and stop for fresh user approval before merging the PR. Approval to push or open a PR is insufficient. Never enable auto-merge. Recheck the PR head and target before merging. A new candidate invalidates the previous result and approval.

## After each integration

Record the source, replay and PR branches with their exact tips and the target SHA before merging. After every PR merged into master, including follow-ups and closures, run [story-cleanup-fr](.agents/skills/story-cleanup-fr/SKILL.md). Verify linear history on GitHub. Include dedicated local and remote branches and worktrees, even after rebase or squash. Verify the exact integrated changes before removing divergent branches. Obtain explicit remote deletion approval with the merge decision. Preserve active work, unique evidence and unrelated resources. Report any deferred cleanup.

## Local capabilities

Read [.iaflow/project.yaml](.iaflow/project.yaml) and run `iaflow doctor`, `iaflow capabilities` and `iaflow plan CAPABILITY` to resolve local procedures. Use a CLI built with project configuration support. Stop on invalid or disabled bindings. The project manifest never grants permission to publish, deploy or restore.

## Deployment after integration

After every confirmed master integration, invoke iaflow_deployer with the [deployment skill](.agents/skills/iaflow-deploy/SKILL.md) and [local runbook](docs/guides/deploiement-local.md). Preserve verified promotion evidence before cleanup. Report running state separately from Git integration. Require distinct explicit deployment approval for the local target, master SHA and package digest. Never block required closure or cleanup while awaiting a deployment decision.
