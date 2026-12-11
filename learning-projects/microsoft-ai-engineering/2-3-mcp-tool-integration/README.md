# MCP Tool Integration (AI-103 Lab 2.3)

> Retrieve official documentation through a remote MCP server and query sample inventory through a local MCP server.

## Project status

**Status:** Complete - remote Microsoft Learn MCP and local inventory MCP workflows validated

**Context:** Microsoft AI-103 exercise 2.3

**Lab run:** 11 December 2026, own Azure subscription

## Problem

An agent needs access to external knowledge and application data through discoverable tools, with a clear boundary between model reasoning and tool execution.

## Solution

Reused the existing Foundry project and compatible `gpt-4.1` deployment for two demonstrations. The first agent queried the Microsoft Learn remote MCP server after explicit tool approvals and returned Azure CLI examples with sources. The second used a Python client to discover and invoke a local inventory server's tools, returning inventory and sales data to a Foundry agent for recommendations.

## Architecture

Remote workflow: Python client -> Foundry agent -> approved Microsoft Learn MCP calls -> documentation-based answer.

Local workflow: Python client -> local stdio MCP server for discovery and calls; discovered tool schemas -> Foundry agent -> function-call requests -> client dispatch -> MCP results -> agent answer.

The local server is not exposed publicly or contacted directly by Azure. The client bridges its results to the agent.

## Technologies

- Microsoft Foundry prompt agents and existing `gpt-4.1` deployment
- Azure AI Projects SDK and OpenAI Responses API
- MCP Python SDK 1.30.0, including its bundled FastMCP server
- Python 3.13, Azure Identity and Azure CLI tenant-specific authentication

## Key capabilities

- Remote documentation retrieval with per-request approval
- Local MCP tool discovery over stdio
- Dynamic conversion of discovered schemas into agent function tools
- Inventory and weekly-sales queries
- Stateful follow-up questions and rule-based recommendations
- Temporary agent-version and conversation cleanup on exit

## Repository structure

This page records the completed run. Local scripts are `agent.py` for the remote test, `server.py` for inventory tools and `client.py` for the bridge and chat loop. Environment configuration and local implementation files are not published here.

## Setup

Requires access to the existing Foundry project and deployment, Python dependencies and Azure CLI sign-in. Local settings are `PROJECT_ENDPOINT`, `MODEL_DEPLOYMENT_NAME` and `AZURE_TENANT_ID`; the clients use `AzureCliCredential`.

Run `python agent.py` for the remote Learn test and review each requested documentation tool call before approval. Run `python client.py` for inventory chat; it launches the local server automatically with the same Python interpreter. Type `quit` to finish.

## Demonstration

Remote prompt requested documentation-backed Azure CLI commands for a Container App with a system-assigned managed identity. The learner confirmed MCP calls and a sourced response. Suggested commands were displayed, not executed.

Local prompts requested inventory levels, restock recommendations and clearance recommendations.

## Design decisions

Kept the local server on stdio and bridged it through the client instead of deploying another Azure service. The synthetic tools are read-only. Restricted dispatch to discovered tool names and returned outputs to the same conversation. Cleanup removes only the temporary agent version created by that run, preserving shared resources and the earlier IT support agent.

## Testing and evidence

| Check | Observed result |
|---|---|
| Remote Learn MCP | Learner confirmed tool use and commands returned with sources |
| Local discovery | Live client listed get_inventory_levels and get_weekly_sales |
| Local calls | Both tools invoked successfully in the live Azure-connected test |
| Restock | Moisturizer: stock 6, sales 22; Shampoo: stock 8, sales 18; Skin Serum: stock 9, sales 19 |
| Clearance | Body Spray: stock 28, sales 3; Cleanser: stock 30, sales 4 |
| Learner run | Confirmed both MCP tools, inventory answers and restock/clearance recommendations |
| Cleanup | Live one-shot inventory test deleted its temporary agent version and conversation |

Restock criteria: inventory < 10 and weekly sales > 15. Clearance criteria: inventory > 20 and weekly sales < 5. Live recommendations matched the sample data and these rules.

## Known limitations

- Inventory and sales are fixed synthetic course examples.
- Recommendations are generated from instructions; no orders or inventory changes occur.
- The local server must remain available through the client process.
- The standalone FastMCP package encountered dependency/API incompatibilities. The working server uses the MCP SDK's bundled FastMCP implementation.
- Foundry Toolkit was installed; validation here used Python clients in VS Code.
- The planned consignment-tracking adaptation remains unbuilt.

## What I learned

Remote MCP tools can be invoked by Foundry with approvals. A local stdio server instead needs a client bridge: discover its tools, expose their schemas to the agent, dispatch calls locally and return results. MCP standardizes tool discovery and transport without making local services directly reachable from Azure.

## Next steps

- Continue with lab 2.4 Foundry IQ.
- Add deterministic validation of recommendation rules before using operational data.

## Security and responsible AI

Used Entra authentication without API keys. Real endpoints, tenant identifiers, environment files and personal paths are excluded. Remote documentation calls require explicit approval; local tools expose only synthetic read-only data. No Container Apps resources were created by the documentation test. Shared Azure resources were retained for subsequent labs.

## Attribution

Adapted with AI assistance from Microsoft Learning's [Extend agents with Model Context Protocol tools](https://microsoftlearning.github.io/mslearn-ai-agents/Instructions/Exercises/03-mcp-integration.html) and [starter files](https://github.com/MicrosoftLearning/mslearn-ai-agents/tree/main/Labfiles/03-mcp-integration/Python). The learner completed both interactive demonstrations.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
