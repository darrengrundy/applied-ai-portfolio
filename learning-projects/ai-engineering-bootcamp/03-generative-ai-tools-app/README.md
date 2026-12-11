# Generative AI Application with Web and File Search

> A travel-assistant prototype that grounds model responses with current web information and authorised local documents through Foundry-hosted tools.

## Project status

**Status:** Complete - web search, brochure file search and cleanup validated live on 11 December 2026

**Context:** AI Engineering Bootcamp assignment

**Prepared:** August 2026  
**Validated:** 11 December 2026, shared with [AI-103 Lab 1.4](../../microsoft-ai-engineering/1-4-generative-ai-tools-app/)

## Problem

A general-purpose language model can provide broad travel information, but its training data may not contain current events or the services offered by a specific travel company. Useful answers therefore need grounding in both current public information and private organisational documents.

## Solution

The application uses the OpenAI Responses API with two hosted tools:

- `web_search` for current destination information and travel advice; and
- `file_search` for services described in locally supplied travel brochures.

At startup, authorised PDFs from a local `brochures` directory are uploaded to a temporary vector store. The application preserves conversational context while routing retrieval through the model's hosted tools. The temporary vector store and the uploaded brochure files are deleted when the application exits. Tool status and source links or brochure filenames are printed with answers.

## Architecture

```mermaid
flowchart LR
    User["Console user"] --> App["Python travel assistant"]
    App --> API["Foundry Responses API"]
    API --> Model["Language model"]
    Model --> Web["Hosted web_search"]
    Model --> Files["Hosted file_search"]
    Files --> Store["Temporary vector store"]
    Docs["Authorised local PDFs"] --> Store
```

## Key capabilities

- current-information retrieval through hosted web search
- document grounding through hosted file search
- vector-store creation and batch document upload
- conversational continuity using previous response IDs
- Entra ID authentication without embedded API keys
- automatic cleanup of the vector store created by the application

## Repository structure

```text
03-generative-ai-tools-app/
|-- src/
|   `-- tools_app.py
|-- brochures/             # local, authorised PDFs; not committed
|-- .env.example
|-- requirements.txt
`-- README.md
```

## Setup

Create an environment, install dependencies, and sign into Azure:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
az login
```

Update `.env` with the Azure OpenAI endpoint and exact model deployment name. Create a local `brochures` directory containing PDFs you are authorised to use. The lab uses the six PDFs in [Microsoft's official starter folder](https://github.com/MicrosoftLearning/mslearn-ai-studio/tree/main/labfiles/tools/python/tools-app/brochures); download these locally rather than committing them. Configuration is loaded only from this project folder's `.env`. Then run:

```powershell
python src/tools_app.py
```

Representative test sequence:

1. `What's happening in San Francisco next month?`
2. `What hotels does Margie's Travel offer there?`

The first answer should use current web information. The follow-up should combine retained context with information retrieved from the brochures.

## Testing and evidence

The initial August 2026 audit was blocked by the intended model deployment. Live validation subsequently passed on 11 December 2026 using an existing compatible `gpt-4.1` deployment and Entra ID. The learner confirmed the playground comparison, both Python searches and cleanup.

| Check | Observed evidence |
|---|---|
| Indexing | Six official lab brochure PDFs indexed successfully |
| Web search | `web_search_call: completed` with public source URLs |
| Follow-up file search | `file_search_call: completed`, citing `San Francisco Brochure.pdf` |
| Grounding | The Lombard Hotel and The Wharf Hotel matched the brochure |
| Cleanup | Temporary vector store deleted; six of six uploaded files removed |
| Recovery | A Windows Unicode-print failure was corrected; a restrictive 700-token output cap was raised to 4,000 and incomplete responses now display their reason without terminating interactive chat |

The final interactive code was exercised with both tools available and automatic tool selection. The optional `--smoke-test` mode forces one tool at a time to check support; it is distinct from the interactive lab run. Full model answers and identity-bearing screenshots are not published.

## Design decisions

- Entra ID is used instead of API-key authentication.
- Course brochure PDFs are not redistributed in this repository.
- Each brochure file handle is closed immediately after upload; SDK clients and credential sessions close on exit.
- Cleanup targets only this run's vector store and uploaded file IDs. A one-day expiry is also configured for the store; uploaded files still require explicit cleanup.
- Configuration validation produces clear errors before an API call is attempted.

## Known limitations

- Hosted tool support can vary by model, region, API version, and service rollout.
- Web results and model answers are non-deterministic and require source-aware user judgement.
- The console displays source URLs and brochure filenames, but does not implement production tracing, retry logic or persistent local history.
- Cleanup may require manual action if the process is forcibly terminated or a cleanup API request fails; errors are reported.

## Security and responsible AI

- No credentials, endpoint URLs, private PDFs, or generated vector-store identifiers are committed.
- Users should only upload documents they are authorised to process.
- Web-derived claims should be checked against the cited primary source before consequential use.
- Production use would require content safety, logging controls, retention rules, access controls, rate limits, and human oversight.

## What I learned

1. Tools can ground a model in sources beyond its training data.
2. Web search and file search solve different freshness and specificity problems.
3. Conversation state helps a follow-up question connect current information with company documents.
4. Temporary AI resources need an explicit lifecycle and cleanup strategy.
5. A working retrieval pipeline still requires evaluation of answer quality and source use.

## Attribution

Developed as a learning implementation based on Microsoft Learning's [Create a generative AI app that uses tools](https://microsoftlearning.github.io/mslearn-ai-studio/Instructions/Exercises/04a-use-own-data.html) exercise. Microsoft-provided brochure PDFs are intentionally not redistributed. Lab-guided code was prepared with AI assistance and exercised by the learner; upstream source and licensing are available in [MicrosoftLearning/mslearn-ai-studio](https://github.com/MicrosoftLearning/mslearn-ai-studio).

## Licence

No project-specific licence has been granted. Unless stated otherwise, this documentation and original adaptation are all rights reserved.
