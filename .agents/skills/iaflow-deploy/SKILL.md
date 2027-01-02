---
name: iaflow-deploy
description: Check the integrated default branch and deploy an approved revision to one named environment.
---

# Deploy after integration

After a confirmed integration, including fixes and closures, check the project
configuration. When .iaflow/project.yaml exists, run iaflow doctor and
iaflow plan deploy. Follow the returned local skill and conventions. Stop if
invalid or disabled. A manual trigger waits for a separate request. For
after-merge, the coordinator invokes iaflow_deployer to prepare the plan.
Require results for every declared check. For recovery, use iaflow plan rollback
only under a separate mandate. Without a manifest, use the existing trusted
project runbook. Without either, report blocked. With delegation
disabled, follow the same steps in the parent and disclose that substitution.
Always report a deployment outcome separately from integration and cleanup.

## Optional read-only reconciliation

Read the deploy plan from the trusted checkout. Check each selected event once
before reporting its outcome. Use after-ci for terminal delivery builds including
failures and cancellations, and after-merge for confirmed default branch integrations.
These checks also apply to manual deployments. Only the checks run on these events.

Use the project's trusted read-only probes for the named environment.
For ensure-running verify service availability and readiness. For ensure-current
compare the running artifact identity and digest with verified evidence for the
remote default branch tip. Recheck the tip after probing. Never use a candidate
as the target. Report each requested result with the observed and expected
identities where available. Missing evidence, failed probes or a moving tip
block a claim of success. Report drift or downtime and the next required action.
Never restart, promote or roll back during reconciliation. A CI result alone
cannot trigger rollout. Continue the existing after-merge procedure only on
confirmed integration. Manual rollout still requires a separate request.

## Deployment procedure

1. Read the trusted project runbook and required checks. Identify the repository,
   environment, default branch and full remote tip. Verify the merged revision
   and its relationship to the tested source, including tree equality for a
   squash or rebase. Verify the required CI and promotion evidence and artifact
   digest. Stop on missing evidence or a changed target. Never deploy a PR head,
   dirty workspace, floating tag or unverified artifact. Use a clean build from
   the integrated commit only when the project permits it and verify that build.
2. Compare the running digest and health with the requested release. Report
   unchanged only with proof. A documentation-only merge may skip rollout
   if the runbook proves the deployed inputs are unchanged. Retain the last
   actual deployed revision. Never infer deployment from a successful build.
3. Identify the previous release, data compatibility, backup and recovery path.
   Report the plan, endpoint, expected impact and rollback limits. Require
   explicit human approval for the environment and exact revision before any
   deployment. Merge approval is insufficient. Without approval or a trusted
   adapter, report pending or blocked and the missing prerequisite. Never
   invent commands or substitute another environment.
4. Serialize by environment. Recheck the remote tip and evidence under the
   lock immediately before rollout. Stop if stale. Use only the approved
   adapter. Preserve data, unrelated services and credentials. Do not edit
   sources, publish, merge, or perform destructive recovery.
5. Check readiness with a timeout, the running artifact identity, a functional
   smoke test and the remote tip again. Record environment, revision, digest,
   previous release, time, checks, URL and outcome without secrets. On failure
   report the actual state and use only a separately authorized, compatible
   rollback. Verify recovery. Never mark a failed or superseded release current.
