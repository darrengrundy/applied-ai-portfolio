"""AI-103 lab 1.4, based on MicrosoftLearning/mslearn-ai-studio.

Official brochures remain local. Temporary uploads are removed on exit.
"""
import argparse
from pathlib import Path
import os
import sys

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]


def require_setting(name):
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing {name}; configure this folder's .env file")
    return value


def display(response):
    print("Assistant:", response.output_text)
    calls = [f"{item.type}: {item.status}" for item in response.output
             if item.type in ("web_search_call", "file_search_call")]
    print("Tools:", ", ".join(calls) or "No tool called")
    sources = set()
    for item in response.output:
        if item.type != "message":
            continue
        for part in item.content:
            for annotation in getattr(part, "annotations", []):
                if annotation.type == "url_citation":
                    sources.add(annotation.url)
                elif annotation.type == "file_citation":
                    sources.add(annotation.filename)
    for source in sorted(sources):
        print("Source:", source)


def main():
    # Web answers can contain Unicode outside the Windows legacy code page.
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke-test", action="store_true")
    args = parser.parse_args()
    load_dotenv(ROOT / ".env")
    endpoint = require_setting("AZURE_OPENAI_ENDPOINT")
    model = require_setting("MODEL_DEPLOYMENT")
    brochures = sorted((ROOT / "brochures").glob("*.pdf"))
    if not brochures:
        raise FileNotFoundError("No brochure PDFs found in this folder's brochures directory")
    credential = DefaultAzureCredential()
    uploaded = []
    vector_store_id = None
    cleanup_errors = []
    files_removed = 0
    try:
        with OpenAI(base_url=endpoint,
                    api_key=get_bearer_token_provider(credential, "https://ai.azure.com/.default"),
                    timeout=90, max_retries=0) as client:
            try:
                print(f"Uploading {len(brochures)} official lab brochures...")
                for path in brochures:
                    with path.open("rb") as stream:
                        uploaded.append(client.files.create(file=stream, purpose="assistants").id)
                store = client.vector_stores.create(
                    name="ai103-lab14-temporary-brochures",
                    expires_after={"anchor": "last_active_at", "days": 1},
                )
                vector_store_id = store.id
                batch = client.vector_stores.file_batches.create_and_poll(
                    vector_store_id=store.id, file_ids=uploaded,
                )
                if batch.status != "completed" or batch.file_counts.completed != len(brochures):
                    raise RuntimeError(f"Brochure indexing did not complete: {batch.status}, {batch.file_counts}")
                print(f"Vector store ready: {batch.file_counts.completed} brochures indexed.")
                tools = [{"type": "web_search"},
                         {"type": "file_search", "vector_store_ids": [store.id]}]
                previous_response_id = None
                tests = iter([
                    ("What's happening in San Francisco next month? Give two examples briefly with sources.", [tools[0]]),
                    ("What hotels does Margie's Travel offer there? Use the brochure and list their names briefly.", [tools[1]]),
                ])
                print("Margie's Travel | web + brochure search | type quit to finish")
                while True:
                    if args.smoke_test:
                        try:
                            prompt, active_tools = next(tests)
                        except StopIteration:
                            break
                        print("You:", prompt)
                    else:
                        prompt = input("You: ").strip()
                        if prompt.lower() == "quit":
                            break
                        if not prompt:
                            continue
                        active_tools = tools
                    response = client.responses.create(
                        model=model,
                        instructions=("You are a travel assistant for Margie's Travel. "
                                      "Use file search for company services and hotels, and web search "
                                      "for current destination information. Cite sources. Do not invent company offerings. "
                                      "Keep answers concise: at most three examples unless asked for more."),
                        input=prompt,
                        previous_response_id=previous_response_id,
                        tools=active_tools,
                        tool_choice="required" if args.smoke_test else "auto",
                        max_output_tokens=4000,
                    )
                    if response.status == "incomplete":
                        display(response)
                        reason = getattr(response.incomplete_details, "reason", "unknown")
                        print(f"Answer stopped early ({reason}). Ask a shorter question or request fewer examples.")
                        if args.smoke_test:
                            raise RuntimeError(f"Test response incomplete: {reason}")
                        continue
                    if response.status != "completed":
                        raise RuntimeError(f"Response did not complete: {response.status}; {response.error}")
                    display(response)
                    if args.smoke_test:
                        expected = active_tools[0]["type"] + "_call"
                        if not any(item.type == expected and item.status == "completed" for item in response.output):
                            raise RuntimeError(f"Expected completed {expected}")
                    previous_response_id = response.id
            finally:
                if vector_store_id:
                    try:
                        client.vector_stores.delete(vector_store_id)
                        print("Temporary vector store deleted.")
                    except Exception as exc:
                        cleanup_errors.append(str(exc))
                for file_id in uploaded:
                    try:
                        client.files.delete(file_id)
                        files_removed += 1
                    except Exception as exc:
                        cleanup_errors.append(str(exc))
                print(f"Temporary brochure files removed: {files_removed} of {len(uploaded)}")
                if cleanup_errors:
                    raise RuntimeError("Temporary resource cleanup needs attention: " + "; ".join(cleanup_errors))
    finally:
        credential.close()


if __name__ == "__main__":
    main()
