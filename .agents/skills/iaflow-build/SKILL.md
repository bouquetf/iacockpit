---
name: iaflow-build
description: Implement one planned change and gather repeatable evidence.
---

# Implement one planned change and gather repeatable evidence

Read the accepted scope and inspect existing tests.
Reproduce the issue or add a failing check where practical.
Implement the smallest complete change.
Keep secrets and local evidence out of tracked files.
Run targeted checks followed by the relevant project suite.
Record commands, outcomes, skipped checks and reasons.
Review the diff for unrelated files and update user documentation.
Hand the exact revision or working diff and acceptance criteria to review.

Carry assigned requirement IDs into the work and record the expected outcome,
observed result, candidate revision and evidence for each. Run focused checks
after each task and the applicable full suites on the final candidate.
Add a regression test for each fix where practical. Reuse evidence only when
inputs, environment and scope still match and delivery policy permits it.
Check accessibility on affected journeys. A keyboard trace can show focus
movement but cannot establish what a screen reader actually announced.

If .iaflow/project.yaml exists, check iaflow doctor and iaflow capabilities.
Read the declared conventions and use iaflow plan CAPABILITY for applicable
build and test bindings. Apply the local procedures within the assigned scope.
Do not recursively invoke this skill or treat configuration as permission.
