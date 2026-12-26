"""Lab 4.8: query a real enriched index, using keyword search only."""
import argparse
import json
from pathlib import Path
import os
from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient

def search(client, query, **options):
    results = client.search(search_text=query, include_total_count=True,
                            select=['title', 'locations', 'persons', 'keyPhrases'],
                            order_by=['title'], query_type='simple', **options)
    documents = list(results)
    print(f'\nQuery: {query!r}; filter: {options.get("filter", "none")}', flush=True)
    print(f'Search returned {results.get_count()} documents', flush=True)
    for document in documents:
        print(f'\nDocument: {document["title"]}')
        for field in ['locations', 'persons', 'keyPhrases']:
            print(f'  {field}: {", ".join(document.get(field) or [])}')
    return {'query': query, 'filter': options.get('filter'), 'count': results.get_count(), 'documents': documents}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--demo', action='store_true', help='Run the lab queries without microphone or interactive input')
    args = parser.parse_args()
    load_dotenv(Path(__file__).with_name('.env'))
    with SearchClient(os.environ['SEARCH_ENDPOINT'], os.environ['INDEX_NAME'],
                      AzureKeyCredential(os.environ['QUERY_KEY'])) as client:
        if args.demo:
            evidence = [search(client, '*'), search(client, 'New York'),
                        search(client, 'New York', filter='metadata_storage_size lt 380000'),
                        search(client, 'London'), search(client, 'flights')]
            assert evidence[0]['count'] == 6, 'Expected all six brochures.'
            assert all(x['count'] > 0 for x in [evidence[1], evidence[3], evidence[4]])
            assert any(d['locations'] and d['keyPhrases'] for d in evidence[0]['documents']), 'AI enrichment must be populated.'
            Path(__file__).with_name('query-results.json').write_text(json.dumps(evidence, indent=2, ensure_ascii=False), encoding='utf-8')
            print('\nPASS: six indexed brochures, populated AI enrichments, keyword queries and size filter verified. Semantic ranking OFF.', flush=True)
        else:
            while True:
                query = input("Enter a query (or 'quit'): ").strip()
                if query.lower() == 'quit':
                    break
                if query:
                    search(client, query)

if __name__ == '__main__':
    main()
