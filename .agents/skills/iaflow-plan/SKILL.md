---
name: iaflow-plan
description: Plan a bounded change with verifiable acceptance criteria.
---

# Plan a bounded change with verifiable acceptance criteria

Read the request, project conventions and current Git status.
Identify the user outcome, dependencies and excluded work.
Record a small plan in the existing tracker or response.
For each acceptance criterion name an observable result, a negative case and a check.
Identify affected contracts, permissions, data migrations and rollback risks.
Split work by ownership and serialize overlapping edits.
Resolve material ambiguity before editing.
Leave dependent stories outside scope.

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
