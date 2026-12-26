# Knowledge Mining with Azure AI Search (AI-103 Lab 4.8)

> Index six travel brochures with AI enrichment, then query their content, locations and key phrases from a Python client.

## Project status

**Status:** Complete (adapted) — Free Search tier; semantic ranking omitted; indexing objects created in Python rather than submitting the portal wizard.

**Context:** Microsoft AI-103 exercise 4.8 (lab guide episode 26)

**Lab run:** 26 December 2026, own Azure subscription. Portfolio evidence, not formal assessment credit.

## Problem

PDF brochures contain useful facts in text and images. Full-text indexing alone does not expose entities and key phrases as fields that applications can retrieve and filter.

## Solution and architecture

Private Blob PDFs → document cracking and normalized images → OCR → text merge → entity recognition, key phrases, image tags and categories → Search index → Python SearchClient.

Reused an existing Free Search service, preserving its earlier product index. Created a dedicated Standard LRS storage account in the same East US region, uploaded six Microsoft sample PDFs to a private container, and created a separate `margies-index` with its data source, skillset and run-once indexer.

## Technologies and capabilities

- Azure Blob Storage: private source documents.
- Azure AI Search REST API: index, data source, five skills and indexer definitions.
- Built-in free AI enrichment allowance: no paid Foundry Tools resource attached.
- Python `azure-search-documents`: simple keyword queries, selected fields, alphabetical ordering, counts and metadata filtering.
- VS Code Run and Debug: setup and client executed visibly; Azure portal used to inspect capacity, indexer success and live Search explorer results.

## Repository structure

```text
4-8-knowledge-mining/
|-- setup-index.py
|-- search-app.py
|-- index-schema.json
|-- validation-summary.json
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- UPSTREAM-LICENSE.txt
`-- README.md
```

## Setup

Requires Python, Azure CLI sign-in, an existing Free Search service with an available index/data-source/skillset/indexer slot, and a private Blob container named `documents` holding the six [Microsoft sample brochures](https://github.com/MicrosoftLearning/mslearn-ai-information-extraction/tree/main/Labfiles/04-knowledge-mining).

Install `requirements.txt` into a virtual environment, copy `.env.example` to `.env`, and supply your own resource names. For a new lab setup, run `python setup-index.py`. It validates the Free tier and refuses to overwrite objects with the lab prefix. It reads existing admin/storage keys into memory and appends the existing query key and client settings to the ignored `.env`. It does not provision or upgrade the Search service, create storage, or upload documents.

For an already populated index, configure only `SEARCH_ENDPOINT`, `QUERY_KEY` and `INDEX_NAME` and run:

```text
python search-app.py --demo
```

Use `python search-app.py` for interactive queries. In VS Code, select the virtual environment and debug the script with `--demo`; the recorded run used the Debug Console. Machine-specific launch settings are excluded.

## Demonstration and testing evidence

Indexer result: **success, 6 processed, 0 failed**. One advisory warns that image extraction has a separate charge. Search remained on Free; semantic ranking was off.

| Query | Filter | Documents returned |
|---|---|---:|
| `*` | — | 6 |
| `New York` | — | 3 |
| `New York` | `metadata_storage_size lt 380000` | 1 |
| `London` | — | 2 |
| `flights` | — | 1 |

The Python demo asserted the six-document total, nonempty New York/London/flights results, and populated AI locations and key phrases. It completed with PASS. The London query was also run in portal Search explorer. [validation-summary.json](validation-summary.json) retains counts and checks without resource identifiers or raw brochure text.

## Design decisions and limitations

- **Free tier:** semantic ranking deliberately skipped. No semantic configuration or paid Search upgrade was created.
- **Python setup:** the current portal wizard selected managed identity, which Free does not support for outbound access. Its validation eventually passed, but the wizard was not submitted; Python REST calls created the objects using key authentication.
- **Small data set:** six documents, no production-scale validation. No indexer schedule was configured.
- **Costs:** Free Search does not establish a zero total bill. Blob storage/operations and image extraction can have charges; the indexer emitted a billing advisory. Actual billing was not independently checked.
- **Knowledge store:** excluded from the current exercise and not created.

## What I learned

A data source describes where documents live; an indexer reads them and executes a skillset; an index defines and holds the searchable fields. Output mappings connect enriched values to index fields. `select` limits returned fields, `filter` restricts matches using filterable metadata, and `order_by` requires sortable fields. AI enrichment happens during indexing; ordinary keyword queries can then retrieve the enriched fields.

## Next steps

The planned supply-chain extension is a searchable archive of carrier contracts and rate cards. It has not been implemented. The remaining core labs are tracked in the [AI-103 tracker](../README.md).

## Security and retained resources

Only fictional Microsoft sample documents were uploaded. No new roles or keys were created. Existing keys were used locally; the client uses a read-only query key. Real `.env` values, endpoints, resource names, local paths, raw data-source credentials and screenshots with account details are excluded from this publication.

The lab's dedicated storage and Search objects remain for review. The shared Free service and previous product index remain intact. Clean up only the dedicated brochure storage and this lab's named objects when no longer needed; do not delete the shared resource group or Search service.

## Attribution and licence

Based on Microsoft's [Create a knowledge mining solution](https://microsoftlearning.github.io/mslearn-ai-information-extraction/Instructions/Exercises/04-knowledge-mining.html) and [starter repository](https://github.com/MicrosoftLearning/mslearn-ai-information-extraction), licensed under MIT; its notice is retained in [UPSTREAM-LICENSE.txt](UPSTREAM-LICENSE.txt). Code was adapted with AI assistance. No additional project-specific licence is granted, subject to upstream rights.
