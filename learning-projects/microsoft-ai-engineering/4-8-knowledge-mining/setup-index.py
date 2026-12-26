"""Create only this lab's Search objects. Never upgrades or deletes resources.

Uses existing Azure CLI sign-in to read service keys into memory. Keys are
never printed or written to the portfolio. Free enrichment: six documents.
"""
import json
import os
from dotenv import load_dotenv
import subprocess
import time
from pathlib import Path
import requests

load_dotenv(Path(__file__).with_name('.env'))
GROUP = os.environ['AZURE_RESOURCE_GROUP']
SERVICE = os.environ['SEARCH_SERVICE_NAME']
STORAGE = os.environ['STORAGE_ACCOUNT_NAME']
PREFIX = 'margies-index'
ENDPOINT = f'https://{SERVICE}.search.windows.net'
VERSION = '2024-07-01'

def az(*args):
    return json.loads(subprocess.check_output(['az.cmd', *args, '-o', 'json'], text=True))

def main():
    service = az('search', 'service', 'show', '-g', GROUP, '-n', SERVICE)
    if service['sku']['name'].lower() != 'free':
        raise RuntimeError('This lab is restricted to the Free tier.')
    key = az('search', 'admin-key', 'show', '-g', GROUP, '--service-name', SERVICE)['primaryKey']
    headers = {'api-key': key, 'Content-Type': 'application/json'}

    def api(method, path, body=None):
        r = requests.request(method, f'{ENDPOINT}/{path}', params={'api-version': VERSION}, headers=headers, json=body, timeout=90)
        if not r.ok:
            # Service error text may include connection details; keep it out of logs.
            raise RuntimeError(f'{method} {path}: HTTP {r.status_code}; inspect locally without publishing credentials.')
        return r.json() if r.content else None

    for kind in ['indexes', 'datasources', 'skillsets', 'indexers']:
        existing = api('GET', kind)['value']
        if any(x['name'].startswith(PREFIX) for x in existing):
            raise RuntimeError(f'{PREFIX} already exists in {kind}; refusing to overwrite.')
        print(f'{kind}: {len(existing)}/3 slots used', flush=True)

    storage_key = az('storage', 'account', 'keys', 'list', '-g', GROUP, '-n', STORAGE)[0]['value']
    connection = f'DefaultEndpointsProtocol=https;AccountName={STORAGE};AccountKey={storage_key};EndpointSuffix=core.windows.net'
    api('PUT', f'datasources/{PREFIX}-datasource', {
        'name': f'{PREFIX}-datasource', 'type': 'azureblob',
        'credentials': {'connectionString': connection}, 'container': {'name': 'documents'}})

    def field(name, typ='Edm.String', **extra):
        return {'name': name, 'type': typ, 'retrievable': True, 'searchable': False,
                'filterable': False, 'sortable': False, 'facetable': False, **extra}
    fields = [field('id', key=True), field('content', searchable=True),
              field('title', searchable=True, sortable=True, filterable=True, facetable=True),
              field('metadata_storage_size', 'Edm.Int64', filterable=True, sortable=True),
              field('metadata_storage_last_modified', 'Edm.DateTimeOffset', filterable=True, sortable=True)]
    fields += [field(n, 'Collection(Edm.String)', searchable=True, filterable=True, facetable=True)
               for n in ['locations', 'persons', 'keyPhrases', 'imageTags', 'imageCategories']]
    index = {'name': PREFIX, 'fields': fields}
    api('PUT', f'indexes/{PREFIX}', index)
    Path(__file__).with_name('index-schema.json').write_text(json.dumps(index, indent=2))

    skills = [
        {'@odata.type': '#Microsoft.Skills.Vision.OcrSkill', 'name': 'ocr',
         'context': '/document/normalized_images/*', 'defaultLanguageCode': 'en',
         'inputs': [{'name': 'image', 'source': '/document/normalized_images/*'}],
         'outputs': [{'name': 'text', 'targetName': 'ocrText'}]},
        {'@odata.type': '#Microsoft.Skills.Text.MergeSkill', 'name': 'merge', 'context': '/document',
         'insertPreTag': ' ', 'insertPostTag': ' ',
         'inputs': [{'name': 'text', 'source': '/document/content'},
                    {'name': 'itemsToInsert', 'source': '/document/normalized_images/*/ocrText'},
                    {'name': 'offsets', 'source': '/document/normalized_images/*/contentOffset'}],
         'outputs': [{'name': 'mergedText', 'targetName': 'merged_content'}]},
        {'@odata.type': '#Microsoft.Skills.Text.KeyPhraseExtractionSkill', 'name': 'phrases',
         'context': '/document', 'defaultLanguageCode': 'en',
         'inputs': [{'name': 'text', 'source': '/document/merged_content'}],
         'outputs': [{'name': 'keyPhrases', 'targetName': 'keyPhrases'}]},
        {'@odata.type': '#Microsoft.Skills.Text.V3.EntityRecognitionSkill', 'name': 'entities',
         'context': '/document', 'defaultLanguageCode': 'en', 'categories': ['Person', 'Location'],
         'inputs': [{'name': 'text', 'source': '/document/merged_content'}],
         'outputs': [{'name': 'persons', 'targetName': 'persons'}, {'name': 'locations', 'targetName': 'locations'}]},
        {'@odata.type': '#Microsoft.Skills.Vision.ImageAnalysisSkill', 'name': 'image-analysis',
         'context': '/document/normalized_images/*', 'defaultLanguageCode': 'en',
         'visualFeatures': ['tags', 'categories'],
         'inputs': [{'name': 'image', 'source': '/document/normalized_images/*'}],
         'outputs': [{'name': 'tags', 'targetName': 'tags'}, {'name': 'categories', 'targetName': 'categories'}]}
    ]
    api('PUT', f'skillsets/{PREFIX}-skillset', {'name': f'{PREFIX}-skillset', 'skills': skills})
    mappings = [{'sourceFieldName': '/document/merged_content', 'targetFieldName': 'content'}]
    mappings += [{'sourceFieldName': f'/document/{n}', 'targetFieldName': n} for n in ['locations', 'persons', 'keyPhrases']]
    mappings += [{'sourceFieldName': f'/document/normalized_images/*/{src}/*/name', 'targetFieldName': dst}
                 for src, dst in [('tags', 'imageTags'), ('categories', 'imageCategories')]]
    api('PUT', f'indexers/{PREFIX}-indexer', {
        'name': f'{PREFIX}-indexer', 'dataSourceName': f'{PREFIX}-datasource',
        'targetIndexName': PREFIX, 'skillsetName': f'{PREFIX}-skillset',
        'parameters': {'batchSize': 1, 'maxFailedItems': 0, 'maxFailedItemsPerBatch': 0,
                       'configuration': {'dataToExtract': 'contentAndMetadata', 'imageAction': 'generateNormalizedImages'}},
        'fieldMappings': [
            {'sourceFieldName': 'metadata_storage_path', 'targetFieldName': 'id', 'mappingFunction': {'name': 'base64Encode'}},
            {'sourceFieldName': 'metadata_storage_name', 'targetFieldName': 'title'}],
        'outputFieldMappings': mappings})
    print('Created lab data source, index, five AI skills, and run-once indexer. Semantic ranking: OFF.', flush=True)
    query_key = az('search', 'query-key', 'list', '-g', GROUP, '--service-name', SERVICE)[0]['key']
    config = Path(__file__).with_name('.env')
    with config.open('a', encoding='utf-8') as stream:
        stream.write(f'\nSEARCH_ENDPOINT={ENDPOINT}\nQUERY_KEY={query_key}\nINDEX_NAME={PREFIX}\n')
    for _ in range(24):
        status = api('GET', f'indexers/{PREFIX}-indexer/status')
        result = status.get('lastResult') or {}
        print(f"Indexer: {result.get('status', 'starting')}; processed={result.get('itemsProcessed', 0)}, failed={result.get('itemsFailed', 0)}", flush=True)
        if result.get('status') in ['success', 'transientFailure', 'persistentFailure']:
            Path(__file__).with_name('indexer-result.json').write_text(json.dumps(result, indent=2))
            if result['status'] != 'success':
                raise RuntimeError('Indexer did not succeed; inspect indexer-result.json.')
            return
        time.sleep(10)
    print('Still running. Inspect Indexers in the portal.')

if __name__ == '__main__':
    main()
