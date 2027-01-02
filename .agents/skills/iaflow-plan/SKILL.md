---
name: iaflow-plan
description: Plan a bounded change with verifiable acceptance criteria.
---

# Plan a bounded change with verifiable acceptance criteria

Read the request, project conventions and current Git status.
Identify the user outcome, dependencies and excluded work.
For a required attestation, plan the [issuer check](../../../docs/guides/emetteur-independant.md)
before Jenkins. Run the trusted host's ensure command on entry and resume
with the installation configuration. Never use candidate code to issue a receipt.
Record a small plan in the existing tracker or response.
For each acceptance criterion name an observable result, a negative case and a check.
Identify affected contracts, permissions, data migrations and rollback risks.
Split work by ownership and serialize overlapping edits.
Resolve material ambiguity before editing.
Leave dependent stories outside scope.

Agree the outcome, owned paths or components, permitted checks, review,
documentation, correction allowance, budget and stop conditions before launch.
Batch related work within existing limits. Include a focused correction after
review and its recheck. Prepare the environment early and request any required
external observation as soon as the target and authority are known.
Keep one live finding per unmet prerequisite with its owner, evidence,
impacted work and observable resumption signal. Link it from later reports.
Recheck when inputs, policy or the signal change, or a required gate is due.
Avoid another audit solely to repeat an unchanged finding.

For new stories where the project permits it, plan one PR for implementation,
tests, final documentation and conditional closure. Include the agreed plan
and closure paths in the review scope. Preserve existing closure procedures
for in-flight work. A session ending cannot close a story.

Define non-functional outcomes in the specification before splitting stories.
Classify each decision as required, recommended or declined. Give each required
outcome a stable ID, source, applicable users and conditions, measurable pass
rule and sufficient evidence. Keep proposals separate until the user decides.
Map applicable IDs to acceptance criteria and verification tasks. Justify
exclusions and check the plan with iaflow check-nfr where supported.
For older projects without IDs, review the existing obligations manually.
Check indirect impact too. Running a UI suite for a packaging change does not
by itself require a manual accessibility audit.

For security checks, identify the authorized target, scope and expected
evidence. Agree which checks require a human and whether manual evidence
can satisfy each requirement. Keep mandatory automated gates explicit.

If .iaflow/project.yaml exists, check iaflow doctor and iaflow capabilities.
Read the declared conventions and use iaflow plan CAPABILITY for applicable
plan and design bindings. Apply the local procedures within the assigned scope.
Do not recursively invoke this skill or treat configuration as permission.

For affected UI journeys, read validation.viewports from iaflow capabilities
or a project plan. Plan evidence at each required CSS pixel width in the
declared order. Keep recommended widths advisory and optional widths
exploratory. Without a policy, follow existing project requirements.

Run iaflow preflight --json on entry and resume. Check dependency proofs on
a refreshed remote-tracking base, matching baseSha against the actual target.
Preview updates first and use --apply only within an authorized migration.
For bounded delivery, prepare an iaflow mandate request with outcome, scope,
changed paths, risk, impacts, mandatory checks, budget and actual permissions.
Use an independent service preflight when the project requires attestation.
