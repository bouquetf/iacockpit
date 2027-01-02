---
name: story-workflow-en
description: >-
  Guides a story from start to finish in a dedicated worktree: task decomposition
  with tasks-en, sequential task execution, independent validation, and pull request preparation.
---

# Story implementation workflow (English)

## Objective

Take a story identifier and orchestrate its decomposition, implementation, and delivery in a dedicated branch and worktree, with explicit pauses for decisions, validation, and actions that belong to the user.

## Usage

Provide a single story identifier, for example `1`, `story-004`, or `004`:

> Read `.agents/skills/story-workflow-en/SKILL.md` and implement story `004`.

Normalize the identifier to three digits (`1` → `001`). The source story is `docs/stories/<id>/story.md`.

## Mandatory rules

- Read the root `AGENTS.md` and `CONTRIBUTING.md`. Pass the English code, comments, tests and full commit message requirements to each agent and verify them before each commit. Keep user documentation in its existing language.

- Read and follow `.agents/skills/tasks-en/SKILL.md` for decomposition and `../commit-message/SKILL.md` for commit messages. `CONTRIBUTING.md` remains the source of truth for commits.
- The paths in this workflow take precedence over the `tmp/` paths in `tasks-en`: read the story from `docs/stories/<id>/story.md` and create and maintain tasks, examples, and `questions.md` under `docs/stories/<id>/story/` in the dedicated worktree.
- Keep all story changes in its worktree and branch. Do not conclude that a session associated with another project cannot work there before checking MCP targeting as described below.
- Never incorporate, overwrite, commit, or delete pre-existing user changes. Never use `git add -A`, `git add .`, a destructive Git command, or forced worktree removal.
- Process each task in order. Rename `task-YYY.md` to `task-YYY-done.md` (and its associated files) only after its test criteria pass.
- Stop and ask the user to intervene if `questions.md` exists, a decision is blocking, a test fails without a safe resolution, or a Git/PR operation cannot be performed safely.
- Report successful checks and continue in scope. Pause for required manual acceptance or a requested step-by-step review. Follow the [decision guide](../../../docs/guides/workflow.md#quand-demander-une-décision) and [cycle rules](../story-loop-fr/SKILL.md) for corrective work.
- Never remove the worktree before the pull request is confirmed merged. A review request, commit, or push does not mean the PR has been integrated.

## Targeting an open worktree through IntelliJ MCP

A session can operate on a worktree already open in another IntelliJ IDEA window if the IntelliJ MCP tools allow a project to be selected. Do not assume the active editor's project is automatically the target:

1. For every IntelliJ MCP call, provide the exact absolute path of the dedicated worktree as `projectPath`. For terminal calls, provide that project as well and run commands from its directory or explicitly target the repository (for example, `git -C <worktree-path>`). Never rely on an implicit current directory.
2. Before making changes, check Git status using that same `projectPath` and confirm the expected branch and known worktree state. Reuse exactly that path for searches, reads, edits, builds, tests, and Git operations; check Git status again after changes.
3. If the tool cannot select that project, the returned branch does not match, or Git status shows unexpected changes, make no edits. Ask the user to open or resume a session from the exact worktree, then wait.

## Step 1 — Validate the input and prepare the worktree

1. Validate and normalize the identifier; verify that `docs/stories/<id>/story.md` exists.
2. Identify the main branch from the default remote reference (`origin/HEAD`) or the available branch references. Do not guess: ask the user if several candidates are plausible or none can be determined.
3. Create a short slug from the title and check the branch `story/<id>-<slug>` and the proposed worktree directory, for example `../diapofap-story-<id>`. If either already exists, do not overwrite anything; ask whether to resume the worktree or choose another name. The `story/<id>-<slug>` pattern lets `commit-message` identify the story.
4. Check the Git status of the original worktree. If it contains local changes, leave them strictly untouched and explain that they will not be transferred to the new worktree. Never include them in the story commits.
5. Create the worktree from the main branch with a new dedicated branch, for example:

   ```text
   git worktree add <worktree-path> -b story/<id>-<slug> <main-branch>
   ```

   Before continuing, confirm the path, branch, and base `HEAD`. If creation fails, do not attempt to remove or forcibly reuse an existing branch or worktree; explain the blocker and ask what to do.
6. Open the dedicated worktree as a project in a new IntelliJ IDEA window, without replacing the original project. After opening it, follow “Targeting an open worktree through IntelliJ MCP”: if targeting and its checks succeed, the current session can continue without being moved. If opening or MCP targeting fails, ask the user to open or resume a session from that worktree and wait for confirmation. Apply these checks when resuming an existing worktree as well.

## Step 2 — Break down the story and commit the decomposition

1. From the dedicated worktree, execute the instructions in `.agents/skills/tasks-en/SKILL.md` for the normalized identifier, using the `docs/stories/<id>/` paths specified above. Generate and verify the tasks in `docs/stories/<id>/story/`. Ensure each task specifies the exact commands required to validate its completion and leaves the relevant tests green.
2. If tasks already exist, preserve them: resume a consistent plan and ask before replacing it or resolving ambiguous scope. If `docs/stories/<id>/story/questions.md` is created, immediately suspend execution. Present the context and ask the user to answer in that file; do not start tasks or commit a partial decomposition. Resume only after their response and the task updates by `tasks-en`.
3. Continue only when `tasks-en` has completed its verification and no questions remain open. Then use `commit-message` to propose the decomposition commit message.
4. Only if the user requested a separate decomposition commit, create it after proposing the message and checking its content: inspect the diffs, select only the task files generated or updated for this story and their associated examples, then check the staged diff before committing. Do not include the source story, pre-existing changes, or any file outside the decomposition. If the scope is ambiguous or contains unrelated changes, suspend the commit and ask the user.
5. Verify the task list and any requested commit before starting implementation.

## Step 3 — Execute tasks sequentially

For each `task-YYY.md` task that does not yet have the `-done` suffix, in dependency order:

1. Read and follow its entire prompt; inspect the relevant code in the worktree.
2. Implement the task and required tests. Do not weaken, disable, or delete tests to bypass a failure.
3. Run the exact commands in the task's completion criteria. For a bug, verify the failing behavior before the fix when possible, then confirm it is fixed.
4. If a test fails, do not rename the task. Analyze the failure and fix it if it remains within scope; otherwise, explain the facts and invite the user to unblock the situation. Keep the worktree and wait.
5. After tests and independent review pass, rename the task and its associated files with `-done` according to `tasks-en`. Report the outcome and continue unless a manual checkpoint applies.
6. If the user requests a correction, address it and repeat the necessary validation before continuing. If another decision is required, stop and ask for it.

## Step 4 - Document the story and prepare delivery

After independent validation confirms GO or GO with only optional reservations, with all tasks closed and questions resolved, run [story-docs](../story-docs/SKILL.md) before the rename. Generate or refresh `docs/functional/<id>.md` and `CHANGELOG.md` for user-visible changes. Verify both links after the rename, review both documents in the delivery diff and link them in the PR. Refresh them after corrections before presenting the new diff. If interrupted after validation, resume the missing documentation without repeating implementation.

When all generated tasks are marked `-done` and no unfinished task or open question remains:

Keep `docs/stories/<id>/` until the merge into `master`.

1. Run `../commit-message/SKILL.md` on the final story changes and present the recommended message along with a summary of changes and tests.
2. Address requested changes and repeat affected checks. Ask only for missing publication authority if publication is the requested next step.
3. Follow [story-delivery-fr](../story-delivery-fr/SKILL.md). An explicit request to deliver through PR creation covers commit, push and opening the PR after the required checks. Verify the published SHA. A local implementation or draft request stops before publication.
4. For an authorized PR, verify both tips, run trusted Jenkins and complete independent review. Require fresh human merge approval after reporting the evidence. Keep remote deletion and deployment decisions separate. Preserve the worktree until integration.

## Step 5 — After pull request integration

1. Verify integration using the hosting service. Request confirmation only if direct verification is unavailable. A push or approval alone is insufficient.

After the delivery PR merges into `master`, follow [story-delivery-fr](../story-delivery-fr/SKILL.md) and run `python -B tools/complete_stories.py NNN` before cleanup.

2. After each PR merges into master, including follow-ups and closure, always follow [story-cleanup-fr](../story-cleanup-fr/SKILL.md) and report GitHub history checks, branches and worktrees. After each merge, assign `iaflow_deployer` using the [local runbook](../../../docs/guides/deploiement-local.md). Preserve the promoted package before cleanup and require separate deployment approval.

## Resuming after a pause

At each pause, provide the story identifier, worktree path, branch, current step, relevant files or questions, completed validations, and action expected from the user. On resumption, verify these elements in the worktree before acting; do not repeat a commit, rename, or removal that has already been performed.
