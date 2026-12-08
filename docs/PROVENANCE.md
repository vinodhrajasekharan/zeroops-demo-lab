# Sources and adaptations

- Infrastructure/configuration derived from [Microsoft SRE Agent starter lab](https://github.com/microsoft/sre-agent/tree/3b9a14f1c8187979050ce5da810813f5af238ac4/labs/starter-lab), pinned commit `3b9a14f1c8187979050ce5da810813f5af238ac4`. MIT license retained in LICENSE.
- Application downloaded at setup from [dm-chelupati/grubify](https://github.com/dm-chelupati/grubify), commit `6592accc6eef73e2d7c7339885386480cb49838f`. Application source is not vendored or relicensed here; review its repository terms before reuse beyond this exercise.
- This package's patches update the sample API to .NET 10/OpenAPI 2.7.5, add /health, and update the frontend build stage to Node 22. Runtime images are built into each attendee's registry.
- Local adaptations constrain roles to the lab resource group, set Review, disable automatic response plans, use bounded fault load, remove unrelated external integrations, correct the architecture/runbook, and package a locally built frontend in Nginx.
- Scripts and documentation are an educational adaptation by Vinodh Rajasekharan. The lab is not production guidance or a Microsoft endorsement.

No real customer data, internal Microsoft code/metrics, personal subscription IDs, credentials, or live presenter endpoints are included. Attendees provide their own sandbox and pay their own resource charges.
