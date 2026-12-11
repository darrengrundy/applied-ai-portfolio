# Custom Function Tools (AI-103 Lab 2.2)

> An astronomy assistant calls local Python functions to look up sample events, calculate telescope costs and write an observation report.

## Project status

**Status:** Complete - event lookup, cost calculation and local report generation validated

**Context:** Microsoft AI-103 exercise 2.2

**Lab run:** 11 December 2026, own Azure subscription

## Problem

A model needs deterministic calculations and application actions to turn a natural-language request into a useful observation report.

## Solution

Built the course astronomy agent using the existing Foundry project and compatible `gpt-4.1` deployment. Defined three strict function schemas and a local dispatch loop. The agent requests function calls; Python executes allowlisted functions and returns their outputs to the same conversation.

## Architecture

VS Code Python client -> saved Foundry astronomy agent -> function-call request -> local Python function -> tool output -> agent answer.

The report-writing function saves a text file on the local PC. It returns a status and filename to Azure; it does not upload the report file.

## Technologies

- Microsoft Foundry prompt agent and existing `gpt-4.1` deployment
- Azure AI Projects SDK and OpenAI Responses API
- Python 3.13, Azure Identity and Azure CLI tenant-specific authentication
- Strict JSON function schemas and local course sample data

## Key capabilities

- Find the next sample event visible from a continent
- Calculate telescope rental costs with a priority multiplier
- Generate a local observation report
- Resolve multiple rounds of tool calls within a conversation
- Clean up the temporary conversation and newly created astronomy agent version on exit

## Repository structure

This page records the lab evidence. The adapted client, course functions, input data and generated report remain in the local lab folder; no credentials or course input files are redistributed here.

## Setup

Requires the existing Foundry project and model deployment, Python dependencies and Azure CLI sign-in. Local settings are `PROJECT_ENDPOINT`, `MODEL_DEPLOYMENT_NAME` and `AZURE_TENANT_ID`. The client uses `AzureCliCredential` for the intended tenant.

Run `python agent.py` in the local lab folder. Type `quit` when finished. The client sets its working directory to its own folder, so reports are saved alongside the script.

## Demonstration

First prompt: find the next event visible from South America and calculate five hours of premium telescope time at normal priority.

Follow-up: generate that information in a report for Bellows College.

The report records the Geminids Meteor Shower, sample date December 14, premium telescope hire at $300 per hour, five hours and a 1.25 priority multiplier. Total: **$1,875**.

## Design decisions

Reused the existing Azure setup instead of creating another project or model deployment. Kept function execution local, used an explicit function allowlist and sanitized the event-derived filename. Returned function outputs through the same conversation, with a bounded loop for additional tool calls. Cleanup targets only the astronomy agent version created by the run, preserving the existing IT support agent and shared resources.

## Testing and evidence

| Check | Observed result |
|---|---|
| Event lookup | Live tool result returned Geminids Meteor Shower, December 14, visible from South America |
| Cost calculation | Live tool result: 5 × $300 × 1.25 = $1,875 |
| Report function | Learner screenshot shows the function call and successful filename result |
| Local artifact | Report file independently inspected; contains Bellows College, event, booking details and matching cost |
| Follow-up context | Learner generated the report using the earlier observation details |
| Cleanup | One-shot live test removed its temporary conversation and astronomy agent version |

The screenshot is retained locally because it includes personal filesystem paths.

## Known limitations

- Events are fixed course sample data, not live astronomical forecasts.
- The course lookup only searches remaining dates in the current year; it does not wrap into the next year.
- During the initial test, the model added an unsupported December 12-14 range; the tool and saved report correctly contain December 14.
- This is a local learning demonstration, not a real telescope booking service.
- The planned carrier-performance adaptation remains unbuilt.

## What I learned

Function calling asks the application to perform work. The application executes the function, returns structured results and controls local side effects. Conversation state connects the event and cost lookup to a later report request.

## Next steps

- Continue with lab 2.3 MCP integration.
- Harden argument validation and date handling before adapting the pattern to operational data.

## Security and responsible AI

Microsoft Entra authentication is used without API keys. Endpoints, tenant identifiers, environment files and personal paths are excluded. Only allowlisted functions execute. Reports stay local; structured function arguments and results are exchanged with Azure. Shared lab resources remain available for subsequent exercises.

## Attribution

Adapted with AI assistance from Microsoft Learning's [Integrate custom tools into your agent](https://microsoftlearning.github.io/mslearn-ai-agents/Instructions/Exercises/02-agent-custom-tools.html) and its [starter code and sample data](https://github.com/MicrosoftLearning/mslearn-ai-agents/tree/main/Labfiles/02-agent-custom-tools/Python). The learner ran the conversational report-generation demonstration.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
