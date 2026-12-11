# Support Ticket Workflow (AI-103 Lab 2.6 Adaptation)

> Classify support tickets, route uncertain cases for clarification, escalate billing issues and draft other responses using Microsoft Agent Framework.

## Project status

**Status:** Complete - Agent Framework adaptation validated against Azure and run by the learner

**Context:** Microsoft AI-103 exercise 2.6, adapted after retirement of the Foundry visual workflow builder; curriculum overlap with DAX #10

**Lab run:** 11 December 2026, own Azure subscription

## Problem

A repeatable support process needs model-based classification combined with explicit routing rules. Billing issues must leave the automated resolution path, while uncertain classifications should request more information.

## Solution

Implemented the lab's three-ticket scenario as a local Microsoft Agent Framework functional workflow using the existing Azure gpt-4.1 deployment. A Triage Agent returns validated structured output. Python routing applies the confidence threshold and category rules. A Resolution Agent drafts responses only for confident Technical and General tickets.

The original portal builder could not be used: the live portal reported workflows retired on 1 December 2026 and existing workflows view-only. Microsoft recommends Agent Framework for new workflows. This is an adaptation of the learning outcomes, not a claim to have completed the retired visual-builder steps.

## Architecture

Local workflow -> sequential ticket loop -> Triage Agent -> validated classification -> deterministic routing.

- Confidence <= 0.6: request more details.
- Confidence > 0.6 and Billing: emit human-support escalation.
- Confidence > 0.6 and Technical or General: Resolution Agent drafts a response.

Both agents call the existing Azure model. Workflow orchestration runs locally, and results are saved locally as JSON.

## Technologies

- Microsoft Agent Framework core 1.27.0 and OpenAI provider 1.18.2
- Functional workflow and step decorators
- Existing Azure gpt-4.1 deployment through the Responses API
- Python 3.13, Pydantic structured output and AzureCliCredential
- Isolated per-lab virtual environment

## Key capabilities

- Sequential processing of the three course sample tickets
- Structured classification constrained to Billing, Technical or General
- Validated confidence range from 0 to 1
- Explicit confidence threshold and billing escalation
- Separate resolution-agent instructions
- Local JSON run results

## Repository structure

This page records the completed adaptation. The local workspace contains workflow.py, requirements.txt, local environment settings and run-results.json. Source code, credentials and screenshots with personal filesystem paths are not published here.

## Setup

Requires access to the existing Azure deployment and Azure CLI sign-in to the intended tenant. Local settings are AZURE_OPENAI_ENDPOINT, MODEL_DEPLOYMENT_NAME and AZURE_TENANT_ID.

Install the pinned dependencies in the isolated virtual environment, then run:

```powershell
.\.venv\Scripts\python.exe workflow.py
```

Results are written to run-results.json beside the script.

## Demonstration

The API 403 ticket is classified Technical and receives a troubleshooting draft. The CSV export question is General, even though it mentions invoices. The duplicate-charge ticket is Billing and produces a human-support escalation message without invoking the resolution path.

## Design decisions

Preserved the lab's scenario, classification fields, sequential loop and routing logic while replacing the unavailable portal engine with Agent Framework. Used local Agent instances rather than creating additional service-managed agents or a hosted deployment. Schema validation and routing stay in application code. No real ticketing integration or message sending is present.

## Testing and evidence

| Check | Observed result |
|---|---|
| Live Technical sample | Confidence 1.0; routed to resolution and generated a draft |
| Live General sample | CSV export question classified General; routed to resolution |
| Live Billing sample | Confidence 1.0; routed to escalation |
| Learner run | Confirmed classification and billing escalation; screenshot shows successful completion |
| Routing boundary checks | Confidence 0.6 and 0.59 request details; confident Billing escalates; General at 0.61 resolves |
| Local artifact | Run writes structured results to run-results.json |
| Infrastructure | Existing Azure deployment reused; no hosted workflow infrastructure created |

The low-confidence branch was verified with synthetic classifications rather than a live low-confidence model response. The learner screenshot is retained locally.

## Known limitations

- The original visual-builder and portal-preview steps were unavailable and were not performed.
- Functional workflow decorators are experimental and emit a warning.
- Model confidence is self-reported, not calibrated.
- Drafts are not grounded in verified ContosoPay documentation and may suggest unsupported product features.
- Escalation is an output message, not delivery to a real human queue.
- The planned freight-invoice approval adaptation remains unbuilt.

## What I learned

Workflow orchestration can separate uncertain model decisions from explicit business rules. Structured output makes category and confidence usable by application logic. Mentioning invoices does not automatically make a question a billing issue. Platform retirement requires recording the replacement approach honestly.

## Next steps

- Continue with lab 2.7 Agent Framework development.
- Ground support drafts in verified product documentation and add a real escalation queue before operational use.

## Security and responsible AI

Used Microsoft Entra authentication without API keys. Real endpoints, identity identifiers and environment files are excluded. Only synthetic course tickets are sent to the model. No actual support tickets, messages or billing actions are sent. Billing remains outside automated resolution.

## Attribution

Adapted with AI assistance from Microsoft Learning's [Build a workflow in Microsoft Foundry](https://microsoftlearning.github.io/mslearn-ai-agents/Instructions/Exercises/06-build-workflow-ms-foundry.html). Replacement approach follows Microsoft's [workflow retirement and migration guidance](https://learn.microsoft.com/azure/foundry/agents/concepts/workflow#migration-guide) and [functional workflow API](https://learn.microsoft.com/agent-framework/concepts/workflows/functional). The learner ran the adapted workflow in VS Code.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
