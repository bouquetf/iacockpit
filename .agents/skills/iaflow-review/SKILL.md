---
name: iaflow-review
description: Assess a candidate against its acceptance criteria and report release readiness.
---

# Assess a candidate against its acceptance criteria and report release readiness

Inspect the actual diff and check each criterion against reproducible evidence.
Verify failure paths, permissions, compatibility and documentation.
Run relevant checks independently where possible.
List defects with location, reproduction and impact.
Report NO GO for unmet criteria or missing required checks.
After fixes rerun affected checks and review the new candidate.
Report GO only with evidence, residual risks and reviewer identity.
Distinguish self-review from independent review.
A GO does not authorize publication or merge.

Compare the specification and actual impact with the story and task IDs.
Verify the assertions and candidate evidence behind each required outcome.
Report missing or failed required checks as blockers. Record recommendations
separately. Do not turn a declined check, tool example or exploratory finding
into a new obligation without user approval. Report demonstrated violations
under their existing requirements and track unrelated prior defects separately.
Follow the agreed diagnostic policy. Distinguish errors from advisory warnings.
Avoid repeating a sufficient automated check manually. Document design tradeoffs
and apply specialist reviews only where relevant or explicitly required.

After a verified merge, hand the coordinator the tested revision and evidence for iaflow-deploy. Reviewers must not deploy.

If .iaflow/project.yaml exists, check iaflow doctor and iaflow capabilities.
Read the declared conventions and use iaflow plan CAPABILITY for applicable
review and documentation bindings. Apply the local procedures within the assigned scope.
Do not recursively invoke this skill or treat configuration as permission.
