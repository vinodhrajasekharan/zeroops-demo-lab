# Grubify architecture — deployed ACM/IEEE lab

Verified against the deployed local starter configuration and sample source on December 7, 2026. This replaces the upstream document, which incorrectly described a Node.js backend and guaranteed platform OOM restarts.

## Components

- API: ASP.NET Core / C#, local adaptation targeting .NET 10. Azure Container App `<api-app>`, port 8080, 0.5 vCPU / 1 GiB, min 1 / max 5 replicas.
- Frontend: React static build served by Nginx, `<frontend-app>`, HTTPS external ingress. API base URL ends in `/api`.
- Source: public sample https://github.com/dm-chelupati/grubify ; the local lab has runtime and health-endpoint adaptations. No repository connector is configured on the agent.
- Both apps use ACR images under `<registry>.azurecr.io`.
- Console and platform events go to Log Analytics `<workspace-name>`, workspace `<workspace-id>`.
- Application Insights exists for the SRE agent's telemetry. The sample Grubify API is not instrumented with the App Insights SDK. Do not attribute agent AppTraces to the application.
- Agent managed resources and Azure roles are restricted to `<lab-resource-group>`. Global mode Review. Automatic incident response plan disabled; no scheduled tasks or external write integrations.

## Relevant routes

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Process health, does not validate Add to Cart |
| GET | `/api/fooditems` | Menu |
| GET | `/api/restaurants` | Restaurants |
| GET | `/api/cart/{userId}` | Cart contents |
| POST | `/api/cart/{userId}/items` | Add item; fault workload |

## Sample defect and evidence limits

Presenter source inspection: `GrubifyApi/Controllers/CartController.cs` retains a new 10 MB byte buffer per AddItemToCart call in a static `RequestDataCache` list without eviction. The cart store is also process-local. Restarting the API clears both; it is temporary mitigation with loss of sample carts, not a code fix.

Runtime evidence must still be queried. The rehearsal produced in-process `System.OutOfMemoryException` and HTTP 500 while the container continued running. Do not claim OOMKilled or a platform restart unless platform events and metrics actually show that. The app's logged `Cache size` is a logical allocation counter, not the container's resident working-set measurement. Do not equate those figures.

Use bounded workload `rehearse-load.py` supplied by the presenter. Do not run unbounded traffic or change memory limits to force a result. The 5xx alert requires more than five 5xx requests in five minutes, so the bounded three-failure workload may not trigger it; use manual chat.

## Evidence query

```kusto
ContainerAppConsoleLogs_CL
| where ContainerAppName_s == "<api-app>"
| where TimeGenerated > ago(30m)
| where Log_s has_any ("OutOfMemoryException", "CartController", "Cache size")
| project TimeGenerated, RevisionName_s, Log_s
| order by TimeGenerated desc
```

Inspect `ContainerAppSystemLogs_CL` and actual metric definitions separately. Record time windows, revisions, query failures, and evidence gaps. Validate cart POST and basket after any reviewed recovery.
