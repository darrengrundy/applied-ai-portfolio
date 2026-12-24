# Extract Data with Document Intelligence (AI-103 Lab 4.7)

> Use the Read model for multilingual text, the prebuilt invoice model, and a custom template model trained on labelled forms.

## Project status

**Status:** Complete (adapted) - Studio steps run with the Python SDK; existing Foundry resource and a private storage container used

**Context:** Microsoft AI-103 exercise 4.7 (lab guide episode 25)

**Lab run:** 24 December 2026, own Azure subscription

## Problem

Many documents have fixed layouts (invoices, order forms) where the fields are always in the same place. The lab compares off-the-shelf models with a custom model trained on a handful of labelled examples.

## Solution

- **Read with language detection:** analysed the Studio's sample `read-german.pdf` with `prebuilt-read` and the `languages` feature.
- **Prebuilt invoice:** completed `document-analysis.py` to run `prebuilt-invoice` on the lab's sample invoice by URL.
- **Custom template model:** uploaded the lab's 16 training files (5 forms with labels and OCR, plus fields.json) to a private container, built model `lab47-forms-20261224` in template mode, and tested it with `test-model.py`.

## Architecture

Document URL or blob container -> Document Intelligence on the Foundry (AI Services) resource -> prebuilt-read / prebuilt-invoice / custom template model -> fields with confidence.

## Technologies

- Azure Document Intelligence (served by the existing East US 2 Foundry resource)
- Existing storage account, new private `sampleforms` container
- Python, azure-ai-documentintelligence 1.0.2, azure-identity, azure-storage-blob

## Key capabilities

- Per-span language detection
- Prebuilt invoice fields with confidence
- Custom template model built from labelled data via `begin_build_document_model`
- Keyless Entra authentication for every Document Intelligence call

## Repository structure

This page records the completed run. Scripts remain in the local lab workspace; sample forms and JSON results are not published.

## Setup

Requires a Foundry or Document Intelligence resource, a storage container holding the labelled training files, and an Azure CLI sign-in. Settings are the resource endpoint and MODEL_ID.

## Demonstration

| Step | Result |
|---|---|
| Read + languages | 1 page, 47 lines; languages de (3 spans, 1.00), en (4 spans, 0.90), es (1 span, 1.00) |
| Prebuilt invoice | Vendor CONTOSO LTD. (0.94), customer MICROSOFT CORPORATION (0.89), total $110.00 (0.93) |
| Custom model build | 15 fields (14 string, Quantity number), build mode TEMPLATE |
| Custom model test (test1.jpg) | Document confidence 0.82; 12 of 15 fields at 0.99, Email 0.85, Signature 0.62, CompanyAddress 0.60 |

## Design decisions

**SDK instead of Studio.** The classic Document Intelligence Studio did not list the Foundry (AI Services) resource and offered only endpoint-and-key access. The Read step and model training were done with the SDK against the same resource, without pasting a key.

**No new resource.** The Foundry resource serves Document Intelligence, so the lab's separate resource was not created.

**Private training data.** The lab's setup script creates a public container and a read-write SAS valid until 2028. Instead, files went to a private container in an existing storage account, and the build used a read+list SAS valid for 24 hours, generated at runtime and never printed or saved.

## Testing and evidence

| Check | Observed result |
|---|---|
| Read model | German body text extracted; English and Spanish spans also detected |
| Prebuilt invoice | Three fields returned with confidence 0.89-0.94 |
| Custom build | Model created and listed on the resource |
| Custom test | All 15 fields returned; weaker on handwriting and free-form address |

All runs succeeded on the first attempt.

## Known limitations

- Read and training were done in code, not in the Studio UI the lab describes.
- The template model was trained on 5 forms and tested on 1.
- CompanyAddress picked up a trailing "Phone:" label; Signature (handwritten) scored 0.62.
- Storage account still allows shared-key access; switching to role-based data access is a pending hardening step.

## What I learned

Prebuilt models cover common documents with no training. A template model learns field positions from a few labelled examples: near-perfect on fixed layout, weaker on handwriting and free-form areas. Read's language detection works per text span, not per document.

## Next steps

- Lab 4.8: knowledge mining with Azure AI Search.

## Security and responsible AI

Entra authentication for all Document Intelligence calls. The storage key was used only in-process to sign a short-lived read+list SAS. Only the lab's fictional sample documents were analysed.

## Attribution

Based on Microsoft Learning's [Extract data with Azure Document Intelligence](https://microsoftlearning.github.io/mslearn-ai-information-extraction/Instructions/Exercises/03-document-intelligence.html), its starter code and sample forms, and the Document Intelligence Studio's sample read-german.pdf. Code completion used AI assistance.

## Licence

No project-specific licence granted; all rights reserved, subject to upstream rights.
