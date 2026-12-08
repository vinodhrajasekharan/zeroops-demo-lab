# Zero Ops demo lab: agents operate, humans govern

An attendee exercise accompanying Vinodh Rajasekharan's ACM/IEEE Austin presentation. Deploy a disposable food-ordering sample, reproduce a failing cart, ask **Azure SRE Agent** to investigate, review one proposed mitigation, and verify the cart afterward.

This is a personal educational adaptation of the public [Microsoft SRE Agent starter lab](https://github.com/microsoft/sre-agent/tree/main/labs/starter-lab). It contains no Microsoft production code, customer incidents, internal metrics, or personal deployment configuration. It is not an official Microsoft product or support commitment.

## Using an AI assistant

Ask your coding assistant to read [AGENTS.md](AGENTS.md) first. It explains the sandbox boundary, approval flow, evidence standards and cleanup rules. Claude and GitHub Copilot entry points refer to the same guidance. For discussion prompts and incident questions, see [Q&A](docs/QANDA.md).

## What you will learn

1. Delegate one bounded investigation while retaining human judgment.
2. Supply a runbook and current telemetry as operational context.
3. Separate observations, hypotheses, and source-code context.
4. Review an exact action before the agent executes it.
5. Validate a customer operation rather than equating a command's success with recovery.

**Outcome:** evidence → proposal → approval → temporary recovery → verified cart. A restart does not repair the deliberately unbounded sample cache.

## Time, cost and prerequisites

Allow **45–60 minutes or more** for initial deployment, then **10–15 minutes** for the exercise. Region availability, build speed, authentication and telemetry ingestion can add time.

Use a sandbox subscription where you can create a resource group and role assignments (Owner is the simplest lab prerequisite). Resources are billable. Budget roughly **USD 15–25 for a small one-day exercise**, subject to current pricing and active agent usage; this is not a free lab or a spending cap. Delete the resource group afterward. Check [current pricing](https://aka.ms/sreagent/pricing).

Local machine: macOS, Linux, or Windows with Bash (WSL recommended), Git, curl, Python 3.10+, Node.js 22+, [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), and [Azure Developer CLI](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd). Update the Bicep CLI with `az bicep upgrade`. Docker Desktop and a local .NET SDK are not required: ACR builds the API and runtime images; Node builds the frontend locally.

Azure SRE Agent is GA; individual features and configuration API versions can still be preview. See [product documentation](https://sre.azure.com/docs/) and [the GA announcement](https://techcommunity.microsoft.com/blog/appsonazureblog/announcing-general-availability-for-the-azure-sre-agent/4500682). This lab uses the starter's data-plane configuration APIs, which can change.

## 1. Clone and deploy

```bash
git clone https://github.com/vinodhrajasekharan/zeroops-demo-lab.git
cd zeroops-demo-lab
az login
# Use your own sandbox subscription ID and a unique lowercase environment name.
bash scripts/setup.sh '<your-subscription-id>' zeroops-lab
```

The script selects the subscription, shows its identity, registers providers, creates an azd environment in **East US 2**, and previews the infrastructure. Review it, then type `deploy` to provision. It creates:

- Grubify API and React/Nginx frontend on Azure Container Apps
- Azure Container Registry Basic and a Container Apps environment
- Log Analytics, Application Insights for agent telemetry, and an HTTP 5xx metric alert
- Azure SRE Agent and its managed identity

The managed identity's Reader, Monitoring Reader, Monitoring Contributor, Log Analytics Reader and Container Apps Contributor roles are scoped **only to the lab resource group**. The presenter receives SRE Agent Administrator at agent scope. The starter's registry admin-credential mechanism is retained for image pulls; treat this as disposable lab infrastructure.

**Defaults:** global Review mode, Review response plan **disabled**, no scheduled tasks, no GitHub/email/Teams connectors. The alert may fire, but the automatic response plan does not run. Use a manual investigation.

Setup prints your frontend, API and agent names. Open the frontend, choose **Tony's Italian Bistro → VIEW MENU → Margherita Pizza → ADD TO CART**, confirm the dialog, then open the cart icon. Check that your item appears.

If provisioning succeeded but configuration failed while the agent was warming up:

```bash
bash scripts/post-provision.sh --configure-only
```

If an image build or app deployment failed, rerun `bash scripts/post-provision.sh` from the selected environment. Do not repeatedly create new environments to recover a build.

## 2. Reproduce the sample failure

```bash
python3 scripts/exercise.py check
python3 scripts/exercise.py fault
```

Type `fault` when prompted. This workload is limited to the API discovered from **your selected azd environment**, sends at most 90 sequential cart requests, and stops after three failures. Results are saved under ignored `measurements/`.

In the original rehearsal, 74 requests succeeded and then three returned HTTP 500, in about 37 seconds. Your counts can differ. Verify what happened; do not assume success because a workload completed.

The source retains a 10 MB byte buffer per Add to Cart request in a static list. The observed failure was an **in-process OutOfMemoryException**, not a platform OOM kill or automatic container restart. App-reported cache sizes are logical allocation counters, not measured resident memory. The cart store is also process-local.

## 3. Investigate with the agent

Open [sre.azure.com](https://sre.azure.com/) and select the agent printed by setup. Confirm **Review** mode and the intended resource scope. Start a chat and use [the investigation prompts](docs/PROMPTS.md).

Ask for evidence only first. The agent should use the uploaded runbook and actual Log Analytics results. Useful evidence includes `System.OutOfMemoryException`, `CartController.AddItemToCart`, cache log counters, and platform events. Request exact queries and UTC windows. It should distinguish known source context supplied in the runbook from independent code inspection; no source connector is installed.

Grubify logs are in `ContainerAppConsoleLogs_CL` and `ContainerAppSystemLogs_CL`. The Application Insights traces in this lab belong to the **agent**, not the sample application. The 5xx alert needs more than five 5xx requests in five minutes, so the bounded workload may not reach its threshold.

## 4. Review and recover

Ask for one bounded mitigation. Check the exact subscription, resource group, API revision, command and risks before approving. A restart clears sample carts and temporarily interrupts the single replica.

Authorize only the reviewed command. Verify that the product pauses at **Approve action**, review the action card, and approve that exact operation. The completed action should identify its executor/result. Do not bypass Review mode to force a demo. If the identity lacks permissions or the gate is missing, investigate the configuration instead.

A presenter-operated fallback is available; label the executor accurately:

```bash
python3 scripts/exercise.py reset
```

## 5. Verify the outcome

Return to the browser menu. Add one pizza, open the basket, and confirm it is present. Recheck logs over a stated window. Tell the agent which browser checks you actually performed.

Successful cart behavior validates **immediate recovery only**. The defect remains and will recur under repeated cart traffic. Discuss bounded caching/eviction or persistent storage as follow-up work rather than claiming a restart fixed the code.

## 6. Clean up

From this repository, confirm the selected azd environment and subscription, then remove the lab:

```bash
azd env list
azd down
```

Review the deletion prompt. Confirm the dedicated resource group and its resources/role assignments are gone, and check Azure Cost Management for remaining charges. Avoid `--purge` or blanket subscription-wide delete commands.

## Troubleshooting

- **Wrong account/subscription:** run `az account show`; compare it with `azd env get-value AZURE_SUBSCRIPTION_ID`. Setup stops if those differ.
- **Python TLS trust issues:** scripts use curl with the system certificate store; do not disable TLS verification.
- **No logs yet:** allow ingestion time; inspect Container Apps console streaming and confirm the workspace connection.
- **Healthy endpoint but failing cart:** expected. Verify the cart operation itself.
- **Agent's inference conflicts with evidence:** preserve the conflict and inspect the actual source/configuration.
- **Capacity/region/policy error:** inspect the deployment error and subscription policy. Do not expand access or deploy into production to get around it.
- **Source unavailable/changed:** the app is pinned; do not silently switch to main. See [provenance](docs/PROVENANCE.md).

## Validation and provenance

The originating personal deployment and full approval/recovery/browser rehearsal succeeded on December 7, 2026. This portable package is separately checked for Bicep compilation, syntax, pinned-source patch application, and absence of personal deployment configuration. A clean deployment of this exact published package in a second subscription has not been run. See [provenance and local adaptations](docs/PROVENANCE.md).
