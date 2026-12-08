# Prompts to paste into Azure SRE Agent

Replace `<lab-resource-group>` with your setup output. Keep the agent in Review mode. Start a manual chat; select the incident handler if you want to inspect its explicit tools.

## Investigate first

```text
Investigate the Grubify Add to Cart failure in <lab-resource-group>.
Use the lab runbook and recent Log Analytics evidence.
Evidence only: do not change resources or send messages.
Show the UTC window, query, affected revision and supporting results.
Check exceptions, cache log counters, platform events and restarts.
Separate measured memory from app-reported cache size, and observations from hypotheses.
Return a concise impact/cause/next-step summary.
```

## Propose one recovery

```text
Propose the smallest evidence-supported temporary mitigation for this lab.
Include the exact target and command, expected effect, risks, and verification.
Explain what data a restart would lose and why it does not fix the code defect.
Wait for my review; do not execute yet.
```

## Approve only after checking the proposal

Check the subscription, group, app and revision yourself. For the disposable lab only, authorize the specific reviewed command. The actual product should then pause at **Approve action** before an infrastructure write. Inspect and approve that specific action. Do not grant broad allow rules or switch to Autonomous to force it through. If no approval gate appears, stop and inspect effective modes/policies before proceeding.

## Verify

```text
Report the action result and current revision health without further writes.
Distinguish approval evidence, executor and any missing metadata.
I will test one Add to Cart in the browser and check the basket.
Combine that presenter-supplied evidence with post-action logs over a stated window.
State remaining risk; do not claim the cache defect is fixed.
```

Do not repeatedly run the check script during verification; each cart POST adds one retained buffer. A successful /health response alone does not validate the user operation.
