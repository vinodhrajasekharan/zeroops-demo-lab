# ACM ZeroOps demo runbook

## Purpose and scope

Investigate a failing Add to Cart operation in the dedicated Grubify sample environment. Identify the actual resource group, app, revision, and observation window before querying. Use only the resources granted to the demo agent.

## Investigation

1. Confirm the reported symptom. Distinguish frontend behavior, API behavior, and platform health.
2. Inspect recent application errors and container system events. Identify the query, source, time range, and relevant results.
3. Examine memory and restart behavior using metric definitions available on the target resource. Compare timing with the failing operation. Check for alternative explanations.
4. Consult the architecture and runbook context. Treat a memory leak as a hypothesis until evidence supports it. Without code access, explain the limit on identifying a specific code defect.
5. Return an evidence-backed summary. Mark unavailable data and query failures explicitly.

## Recovery review

Propose one bounded action with its exact target, expected effect, risk, and a way to recover if it fails. Obtain the required human approval through configured controls before infrastructure changes. Escalate if the action falls outside the granted resource or tool scope.

## Verification

Test the cart operation after recovery. Check errors and relevant metrics over a stated observation window. Record whether the operation recovered and whether the suspected underlying defect remains. A health endpoint alone cannot verify the cart workflow.

## Escalation

Hand the investigation to the presenter if telemetry is missing, evidence conflicts, the target resource is ambiguous, or a proposed action exceeds the lab permissions. Return the useful evidence gathered so far.

## Output

Keep the report in the conversation. Include impact, evidence, hypotheses, action proposal, approval/executor where applicable, verification, and follow-up. External communications are outside this exercise.
