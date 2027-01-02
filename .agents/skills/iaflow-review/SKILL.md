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

## Parallel review after CI

When authorized, use iaflow_pr_reviewer with iaflow-pr-review on the exact
diff in a fresh read-only session. Publish the reading pack locally and
show its link and limits to the human before requesting a decision.
Reuse an existing pack only for identical evidence and revisions.
The reviewer cannot attest, approve or act on a reply.

On each terminal CI result for a pull request, record delivery.updated with
the PR, target branch, CI result, evidence reference and a short summary
including the build and target SHA. Set revision to the tested commit and
base to the target SHA. Use one stable eventId per attempt.
Do not repeat the CI field on unrelated updates. A new attempt, revision
or target needs fresh evidence. Never reuse approval.

In the same turn, invite the user to inspect the diff and evidence and
start authorized automated analysis without waiting for a reply. Include
the missing checks and known risks. Use an independent reviewer when
required and authorized. If unavailable, report the reason and the safe
next options. Do not stop a session just because CI finished.

Use the CI eventId as causationId for both events below:
- After actual launch, record phase.changed with phase review.started.
- Record report.available with evidence, verdict and a message summarizing
  findings, limits, human observations (or pending), and a recommended next step.
  Use GO, NO GO or PASS WITH RESERVATIONS. Missing mandatory evidence blocks GO.

Present the report as soon as available. Route authorized bounded corrections
back to the builder and repeat the affected review. At a human decision
boundary, ask decision.requested in the same turn for the next eligible action,
with causationId set to the report eventId, evidence, explicit options and
a recommendation. For independent attestation use the atomic handoff below
instead of sending a second request. A new CI attempt invalidates a linked pending decision.
Human comments are
not approval. Only record an actual reply to the matching question.
If interrupted, reconcile dashboard status --json and existing jobs before
resuming. Handle requested reviews, recover running reviews and present
reported results without duplicate work. Use session.resumed for a stopped
session. Never infer approval from a report, a notification or silence.

## Automatic independent attestation

For every new PR requiring a receipt follow the [service procedure](../../../docs/guides/attestation-automatique.md).
Run `python -B -m ci.attestation_client` before qualification. On verified PR CI
success run `python -B -m ci.evidence --config CONFIG --promotion-only --pr PR ATTEMPT`
from trusted controls alongside the independent reading. Do not request
a manual digest, operator designation or confirmation to launch the client.
On PENDING resume automatically on the service event with the same inputs.
Report missing evidence in the same turn and reuse an existing matching
question. Use the handoff below only for an unresolved exception needing
human action. Never switch issuers automatically or override a refusal.
On PASS keep the coverage, review finalization and merge decisions separate.

## Human handoff for independent attestation

When successful PR CI still lacks a mandatory independent receipt, finish the
authorized checks and invite human inspection in parallel. Do not leave an
idle report or repeat the same experiment. Present the evidence, exact PR,
build, source and target revisions, limitations and the missing authority.
For a shared blocker, ask once on the priority PR and link the other cases.
When separate requests are required, use the same explicit decisionGroup on
related review.attestation reports if supported. Keep each answer, receipt
and verification tied to its own attempt and revisions. Never group final
approvals or copy a reply across stories. Omit decisionGroup on older clients.
Recheck every target after each integration.

Use a v1 report.available with phase review.attestation, verdict NO GO,
the full source SHA in revision, full target SHA in base, and causationId
equal to the current terminal delivery.updated eventId. Include a stable
eventId, a redacted evidence reference and a nonempty message naming the
attempt. Use base on delivery.updated for the target SHA when available.
The dashboard records a linked decision.requested in the same write.
Check dashboard status --json and relay the exact question and options to
the human in this turn. Never request it twice. On older clients, if the
report exists without a question, explicitly request the decision using
the report eventId as causationId. If disabled, ask in conversation.

Only record the actual reply. Ask an authorized independent reviewer to
verify originals and return a scoped receipt through a separate trusted
channel. Keep credentials and receipt contents out of the dashboard.
Verify the reviewer, authority, evidence, attempt, validity and both live
revisions before checking promotion without side effects. A conversational
reply cannot be the receipt. Missing, rejected, expired or changed evidence
blocks progression. Show the reason and the next eligible action. After
verification, send a new report.available with phase review.finalize, the
same current CI event and full revisions, a fresh eventId, redacted proof
of the verified receipt and promotion check, and GO or PASS WITH RESERVATIONS.
This requests a separate human decision to close only the review. Apply
the same conversational and legacy fallback rules. A dashboard entry is
a record of checks, never their execution or a substitute for proof.
Never infer merge, publication, activation or deployment permission.

Qualify a new service in isolation under a distinct identity. Test durable
replay protection, revocation, tamper detection and recovery. Obtain explicit
scope and access before any real-data observation. Compare read-only results
with independent decisions, resolve discrepancies and ask for human approval
before enabling issuance. Keep the existing path available for rollback.

Use iaflow dashboard report --run RUN --story STORY for a scoped draft.
Compare local, published, tested and target revisions. Recheck the independent
review separately from validation. Finalize only with current evidence.
Report missing authority as an external wait with a named resumption signal.
Never derive a receipt from a mandate plan, report or service readiness.

## Requester decision on coverage

For a story, the coordinator automatically assigns iaflow_alignment_verifier
in a fresh read-only session when authorized. Supply the trusted specification,
story, base, source, successor stories and redacted evidence. If the profile
is not discovered yet, load its trusted instructions in a fresh read-only
session and disclose the fallback. If isolation is unavailable, keep the
check open. Use the independent findings in the PR reading pack, without
repeating the same analysis. The coordinator checks every criterion is
accounted for and presents the report before recording the actual reply.
A changed specification, scope or evidence invalidates reuse.

For an independent critical review, follow iaflow-pr-review and its
criterion-by-criterion scope check first. Use the same CI trigger and
reading pack. After review.started record report.available with phase
review.coverage, the full target in base, full source in revision,
causationId of the terminal delivery event, verdict, concise findings
and evidence. Use NO GO for failed CI or missing mandatory evidence.
The dashboard attaches a linked question. On older clients check status
and, only if missing, send one decision.requested linked to the report
with accept assessment only, redirect or defer. Never translate unrelated
letter choices into another decision. A new attempt or changed input
requires a fresh assessment. For local work without CI, present the
report directly, without inventing a build.

Keep the attestation status visible. If a separate mandatory receipt is
missing, explain the missing authority, evidence and next step in the same
handoff. Never replace a pending question. After the actual reply, route
corrections or resume the existing attestation protocol on the same
attempt. Never turn acceptance of coverage into approval of a receipt.
