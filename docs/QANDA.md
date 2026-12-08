# Presenter Q&A and attendee discussion

Keep Q&A within five minutes. If the room is quiet, say: “I can start with a question that often comes up when teams try this.” Ask one question and pause; do not rush through all three.

## 1. Where should our team start?

**Suggested answer (20–30 seconds):**

“Choose one recurring investigation with a clear boundary and an outcome you can check. Give the agent a current runbook and read access to the relevant telemetry. Compare its findings with your on-call process. Introduce one approved recovery action after you understand the failure modes. The lab gives you that small starting point.”

**Audience follow-up:** Which repeated incident or operational task consumes your team's attention today?

## 2. What stops the agent from making an outage worse?

**Suggested answer (20–30 seconds):**

“Use a dedicated identity, narrow permissions and explicit tool controls. In this exercise the agent investigates first, proposes one action and pauses for product approval before an infrastructure change. Check the target and risk, plan for recovery, and verify the result. If evidence is missing or the proposed action exceeds its scope, it should hand back to a person.”

**Audience follow-up:** Which actions would your team keep behind approval even after the investigation is automated?

**Presenter limit:** Review mode and natural-language prompts do not replace RBAC, policy and integration controls. Our rehearsal verified the actual product approval card; do not generalize that single path to every tool or integration.

## 3. How do we know it helped?

**Suggested answer (20–30 seconds):**

“Use a baseline and measure a verified outcome. Track time to useful diagnosis and recovery, escalation and reversal rates, correctness, and cost per resolved case. In this demo we measured the failure, preserved the investigation, approved a specific action and checked the cart afterward. One successful demo doesn't establish production savings or justify removing human review.”

**Audience follow-up:** What evidence would your team require before allowing this workflow more autonomy?

## If asked about a recent Outlook or Microsoft 365 outage

**Short stage answer (about 30 seconds):**

“An outage is disruptive, and that's a fair challenge to raise. I'm discussing the engineering methodology today, so I'll stick to Microsoft's published incident information rather than speculate about that event. Zero Ops doesn't promise zero outages. The question is whether an agent has the right evidence, a safe action boundary and a verified recovery path for the incident in front of it. We would need the actual incident record to judge where an agent could help.”

**If asked ‘Could SRE Agent have prevented it?’**

“I can't establish that from this lab or public headlines. We'd need the failure sequence, available telemetry, dependency health, permissions and feasible mitigations. Claims about prevention or faster recovery need evidence from that specific incident.”

**If asked ‘Did AI or an agent cause it?’**

“Which incident and date do you mean? I wouldn't attribute a service failure to an agent without a verified incident report. For the November 12, 2026 disruption, Microsoft's public statement, as reported by TIME on November 13, described a technical issue and said it was not related to cyber activity or AI/agents. I'd refer you to the published updates and post-incident review for the detailed findings.”

Do not assert that the presenter worked the incident, knows unpublished details, speaks for the incident-response team, or knows whether SRE Agent was deployed in the affected systems. Do not claim this lab's restart would have resolved a service-wide outage.

## Source and scope notes

Checked December 7, 2026, America/Chicago. “Recent Outlook outage” is ambiguous: Outlook.com, the Outlook client and Exchange Online/Microsoft 365 can have different incidents. Ask for the date/product before giving incident-specific facts. The November 12 event is a relevant recent widely reported example, not an assumption about which incident an attendee means.

- [Microsoft 365 public service health](https://status.cloud.microsoft/m365) — current public status. A JavaScript-only page is not evidence of either current health or an outage.
- [Microsoft: how to check service health](https://learn.microsoft.com/en-us/microsoft-365/enterprise/view-service-health?view=o365-worldwide) — tenant-specific incident details and post-incident information where available.
- [TIME, November 13, 2026](https://time.com/article/2026/11/13/microsoft-outage-worldwide-disruption-teams-outlook-emails/) — reports Microsoft's public statement distinguishing the technical issue from cyber activity and AI/agents. This is secondary reporting of that statement, not a first-hand incident assessment by the presenter.

Incident explanations can evolve. Recheck the official incident update before repeating detailed root-cause claims. The safe general answer above does not depend on an unverified root cause.
