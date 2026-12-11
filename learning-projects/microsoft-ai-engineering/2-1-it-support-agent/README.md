# IT Support Agent (AI-103 Lab 2.1)

> Answer IT policy questions and analyse performance data through a saved Foundry agent, accessed from the portal and Python in VS Code.

## Project status

**Status:** Complete - portal tools and VS Code Python client validated

**Context:** Microsoft AI-103 exercise 2.1; related implementation: [DAX #4](../../ai-engineering-bootcamp/04-ai-agent/)

**Lab run:** 11 December 2026, own Azure subscription

## Problem

An IT support assistant needs access to policy documentation and a way to analyse operational data rather than merely suggest analysis code.

## Solution

Created the prompt agent `it-support-agent` in the existing Microsoft Foundry project. Added file search over the course IT policy and code interpreter with the performance CSV. Tested both tools in the portal, then connected a local Python client from VS Code to the same saved agent.

## Architecture

Foundry portal or VS Code Python client -> Foundry project -> saved prompt agent -> file search / code interpreter -> answer and generated files.

## Technologies

- Microsoft Foundry prompt agent with the existing compatible `gpt-4.1` deployment
- File search and a vector store for policy retrieval
- Code interpreter for CSV analysis and chart generation
- Python 3.13, Azure AI Projects SDK, OpenAI Responses API and Azure Identity

## Key capabilities

- Policy answers grounded in an attached document
- Performance CSV analysis and generated CPU usage charts
- Conversation context retained during a Python chat session
- Downloading generated files from container-file citations
- Deleting the temporary conversation when the client exits while preserving the agent

## Repository structure

This page records the completed AI-103 run. The [shared DAX project](../../ai-engineering-bootcamp/04-ai-agent/) retains its separate implementation and historical validation status. The new local client and environment configuration are not published here. Course documents, CSV data and generated outputs remain local.

## Setup

Requires Python 3.13, Azure CLI sign-in to the intended personal subscription, access to the existing Foundry project and the saved agent. The tested client used `azure-ai-projects==2.12.0`, `openai==3.33.0`, `azure-identity==1.17.1` and `python-dotenv==1.2.4`.

Local environment settings are `PROJECT_ENDPOINT`, `AGENT_NAME` and `AZURE_TENANT_ID`. The client explicitly uses `AzureCliCredential` for the intended tenant. Run `python agent.py` from the local lab folder; type `quit` to exit.

## Demonstration

Asked the agent to analyse the attached performance CSV and generate a CPU usage chart highlighting values above 80%. The agent generated the chart and the Python client downloaded PNG outputs, which were opened in VS Code.

## Design decisions

Reused the existing project, deployment and saved agent. Enabled only file search and code interpreter for this exercise. The Python client calls the saved agent by reference rather than recreating its instructions or attaching a separate copy of its tools.

## Testing and evidence

| Check | Observed result |
|---|---|
| Portal policy retrieval | Learner confirmed the answer referenced the policy document |
| Portal code interpreter | Learner confirmed CSV analysis and CPU chart generation |
| Python agent connection | Live SDK check connected to the saved agent |
| Python policy query | Live response returned the policy password requirements: minimum 12 characters, required character types and no reuse of the last five passwords |
| VS Code CSV analysis | Learner confirmed success; supplied screenshot shows the generated chart and downloaded PNG paths |
| File download | Chart opened in VS Code; values above 80% highlighted |
| Conversation cleanup | One-shot Python policy test deleted its temporary conversation successfully |

The learner screenshot is retained locally rather than published with personal filesystem paths.

## Known limitations

- This is a learning demonstration, not a production support service.
- The chart demonstrates analysis and file generation; it is not a separate audit of all CSV values.
- The Foundry Toolkit extension was installed, but a separate extension-playground invocation was not recorded. VS Code validation used the Python client.
- The older DAX implementation's historical blocker has not been retroactively removed.
- The planned delivery-exception adaptation remains unbuilt.

## What I learned

A saved agent retains tool configuration across portal and SDK clients. Code interpreter executes analysis and returns downloadable artifacts; a plain model client may instead only suggest Python code. Container file citations need explicit download handling in a local client.

## Next steps

- Continue with lab 2.2 custom tools.
- Complete the separate fine-tuning lab once deployment and comparison are finished.

## Security and responsible AI

Used Microsoft Entra authentication without API keys. Real endpoints, identity identifiers, email addresses and local environment files are excluded. Course files are referenced upstream rather than redistributed. The shared Azure setup and agent were retained for subsequent labs.

## Attribution

Based on Microsoft Learning's [Develop AI agents with Microsoft Foundry and Visual Studio Code](https://microsoftlearning.github.io/mslearn-ai-agents/Instructions/Exercises/01-build-agent-portal-and-vscode.html), with [course input files](https://github.com/MicrosoftLearning/mslearn-ai-agents/tree/main/Labfiles/01-build-agent-portal-and-vscode). Local client setup used AI assistance; the learner performed the portal and VS Code demonstration.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
