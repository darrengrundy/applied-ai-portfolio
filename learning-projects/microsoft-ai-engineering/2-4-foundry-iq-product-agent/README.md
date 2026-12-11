# Product Knowledge Agent (AI-103 Lab 2.4)

> Answer Contoso product questions from three PDF catalogs using Foundry IQ, with user approval before knowledge searches.

## Project status

**Status:** Complete - portal retrieval and approval-controlled Python client validated

**Context:** Microsoft AI-103 exercise 2.4; curriculum overlap with DAX #9

**Lab run:** 11 December 2026, own Azure subscription

## Problem

A product assistant needs reliable catalog information and source citations. An application also needs control over when the agent searches its knowledge base.

## Solution

Created a product-expert prompt agent in the existing Foundry project, connected a Foundry IQ knowledge base backed by Azure AI Search and Blob Storage, and indexed three course product PDFs. Tested catalog questions in the portal, set the knowledge MCP tool to require approval, and connected a Python chat client from VS Code.

## Architecture

Python client or Foundry playground -> product agent -> Foundry IQ knowledge MCP tool -> Azure AI Search knowledge base -> indexed product PDFs in Blob Storage.

The Python client displays each knowledge-search request and submits the learner's approval or denial before the lookup continues.

## Technologies

- Microsoft Foundry prompt agent using the existing compatible gpt-4.1 deployment
- Foundry IQ and Azure AI Search Free tier
- Azure Blob Storage, Standard LRS, with public blob access disabled
- Existing text-embedding-3-small deployment
- Python 3.13, Azure AI Projects SDK, OpenAI Responses API and Azure Identity

## Key capabilities

- Retrieval across tent, backpack and camping-accessory PDFs
- Source citations in product answers
- Per-lookup approval handling
- Conversation context and client-side history
- Temporary conversation cleanup while retaining the shared agent and knowledge base

## Repository structure

This page records the completed run. The local client and setup scripts remain in the lab workspace. Course PDFs, environment configuration and screenshots containing personal paths are not redistributed.

## Setup

Requires access to the existing Foundry project, deployed chat and embedding models, connected Search resource, Blob source and active knowledge base. Local settings are PROJECT_ENDPOINT, AGENT_NAME and AZURE_TENANT_ID. Authentication uses AzureCliCredential for the intended tenant.

Run `python agent_client.py` from the local lab folder. Enter yes or no when prompted for each knowledge lookup. Type history to review the conversation and quit to finish.

## Demonstration

Portal questions covered tent types, backpacks available in XL and camping accessories. Answers cited the corresponding product PDFs.

The Python demonstration covered outdoor product categories and tent weatherproofing. The learner confirmed approval prompts and cited product answers.

## Design decisions

Reused the existing Foundry project and model deployments. East US 2 rejected Free Search provisioning due to regional capacity, so the Free service was created in East US while the existing project remained in place.

Used the portal-created knowledge base and preserved its generated name. Changed the actual knowledge MCP tool's require_approval setting to always through the SDK, then read back the saved version. The tested agent version was 3. This achieves the approval configuration through code rather than the guide's Toolkit UI.

## Testing and evidence

| Check | Observed result |
|---|---|
| Source documents | All three product PDFs verified in the private blob container |
| Knowledge attachment | Saved agent version 2 displayed the knowledge base and Blob source |
| Tent question | Portal answer cited the tents catalog and showed the knowledge tool call |
| XL backpacks and accessories | Portal answer cited the backpack guide and accessories catalog |
| Approval configuration | Saved version 3 read back with require_approval=always on the knowledge tool |
| Python approval probe | Live product request returned a pending knowledge_base_retrieve approval; probe submitted no approval |
| Learner Python run | Confirmed approval requests and product answers with citations; supplied screenshot shows tent-weatherproofing output |
| Probe cleanup | Temporary conversation deleted; agent and knowledge base preserved |

## Known limitations

- This is a sample catalog demonstration, not a production product service.
- Retrieval and citations do not independently prove every generated statement is correct.
- The complete set of optional comparison, pricing, denial and history interactions was not separately evidenced.
- Foundry IQ features and portal behavior may change.
- The planned Chain of Responsibility adaptation remains unbuilt.

## What I learned

Knowledge-base attachment and approval policy are separate settings. The approval must apply to the knowledge MCP tool the agent actually calls. A Python client can display request arguments, collect a decision and continue the same conversation with the approval result.

## Next steps

- Continue with lab 2.5 Microsoft 365 integration, checking licensing and account prerequisites first.
- Exercise denial, missing-information and citation-quality cases before operational use.

## Security and responsible AI

Used Entra authentication for the Python client. Service connections used the lab's key authentication path; keys and real endpoints are excluded from this repository. Storage public blob access is disabled. Only course sample documents were uploaded. The Python client requires explicit decisions for knowledge lookups. Shared lab resources were retained for subsequent work.

## Attribution

Based on Microsoft Learning's [Integrate an AI agent with Foundry IQ](https://microsoftlearning.github.io/mslearn-ai-agents/Instructions/Exercises/04-integrate-agent-with-foundry-iq.html) and [Contoso product sample documents](https://github.com/MicrosoftLearning/mslearn-ai-agents/tree/main/Labfiles/04-integrate-agent-with-foundry-iq). Setup and client development used AI assistance; the learner configured the knowledge source and completed the interactive Python demonstration.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
