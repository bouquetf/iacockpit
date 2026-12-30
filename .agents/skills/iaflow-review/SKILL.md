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

Accept manual security evidence only where project policy permits it.
Check the requirement, exact candidate, environment, date, expected and
observed outcomes and sanitized evidence reference. Missing, stale or
failed evidence blocks approval for a required check. A manual result
cannot replace a mandatory automated gate.

If .iaflow/project.yaml exists, check iaflow doctor and iaflow capabilities.
Read the declared conventions and use iaflow plan CAPABILITY for applicable
review and documentation bindings. Apply the local procedures within the assigned scope.
Do not recursively invoke this skill or treat configuration as permission.

For affected UI journeys, compare evidence with validation.viewports in
the project plan. Missing or failing required widths block approval.
Record recommended checks separately. Optional widths are exploratory.
An issue confined to a non-required width does not block by itself.
Check whether it also violates another requirement. Without a policy,
follow existing project requirements.

## Outcome and closure

Verify that any reused evidence still covers unchanged inputs, environment,
scope and policy. Require the complete mandatory audit on the stabilized
candidate. Track unchanged prerequisites by reference with the responsible
party and the signal for resumption. A wait alone needs no human decision.
For an agreed single PR, review the final guide, plan and closure changes
alongside code and tests. Verify the exact source and target again after
each integration. A change to either tip invalidates CI, receipts and
revision-bound approvals. Confirm closure only after verifying integration.
Keep publication, review finalization, merge and deployment decisions distinct.

Use iaflow dashboard report --run RUN --story STORY for a scoped draft.
Compare local, published, tested and target revisions. Recheck the independent
review separately from validation. Finalize only with current evidence.
Report missing authority as an external wait with a named resumption signal.
Never derive a receipt from a mandate plan, report or service readiness.
