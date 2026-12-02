import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

SNAPSHOT = Path(__file__).resolve().parent.parent / '_data' / 'scholar.json'
SCHOLAR_ID = os.environ.get('GOOGLE_SCHOLAR_ID') or json.loads(SNAPSHOT.read_text())['scholar_id']
SERPAPI_KEY = os.environ.get('SERPAPI_KEY', '').strip()


def fetch_serpapi():
    """Use the configured Scholar API when direct requests are rate limited."""
    author, publications, start = None, {}, 0
    while True:
        r = requests.get('https://serpapi.com/search.json', timeout=60, params={
            'engine': 'google_scholar_author', 'author_id': SCHOLAR_ID, 'hl': 'en',
            'num': 100, 'start': start, 'api_key': SERPAPI_KEY,
        })
        r.raise_for_status()
        data = r.json()
        if 'error' in data:
            raise RuntimeError('Scholar API returned an error')
        if author is None:
            author = data
        articles = data.get('articles', [])
        for a in articles:
            publications[a['citation_id']] = {
                'author_pub_id': a['citation_id'],
                'bib': {'title': a.get('title'), 'pub_year': a.get('year')},
                'num_citations': (a.get('cited_by') or {}).get('value') or 0,
            }
        if not data.get('serpapi_pagination', {}).get('next'):
            break
        if not articles or start >= 9900:
            raise RuntimeError('Invalid pagination response')
        start += len(articles)

    table = {k: v for row in author.get('cited_by', {}).get('table', []) for k, v in row.items()}
    return {
        'scholar_id': SCHOLAR_ID,
        'name': author.get('author', {}).get('name'),
        'citedby': table.get('citations', {}).get('all'),
        'hindex': table.get('h_index', {}).get('all'),
        'i10index': table.get('i10_index', {}).get('all'),
        'cites_per_year': {str(row['year']): row['citations'] for row in author['cited_by']['graph']},
        'publications': publications,
    }


def fetch_scholarly():
    from scholarly import scholarly
    scholarly.set_timeout(30)
    scholarly.set_retries(2)
    author = scholarly.search_author_id(SCHOLAR_ID)
    scholarly.fill(author, sections=['basics', 'indices', 'counts', 'publications'])
    author['publications'] = {v['author_pub_id']: v for v in author['publications']}
    return author


def validate_author(author):
    if author.get('scholar_id') != SCHOLAR_ID:
        raise ValueError('Unexpected Scholar author ID')

    def count(value):
        if isinstance(value, str) and value.isdecimal():
            value = int(value)
        if type(value) is not int or value < 0:
            raise ValueError('Missing or invalid citation count')
        return value

    for key in ('citedby', 'hindex', 'i10index'):
        author[key] = count(author.get(key))
    if not isinstance(author.get('cites_per_year'), dict):
        raise ValueError('Missing yearly citation data')
    years = {}
    for year, citations in author['cites_per_year'].items():
        if len(str(year)) != 4 or not str(year).isdecimal():
            raise ValueError('Invalid citation year')
        years[str(year)] = count(citations)
    author['cites_per_year'] = dict(sorted(years.items()))
    for paper_id, paper in author['publications'].items():
        if not paper_id.startswith(SCHOLAR_ID + ':'):
            raise ValueError('Unexpected publication author ID')
        paper['num_citations'] = count(paper.get('num_citations'))
    return author


def write_json(path, data):
    temporary = Path(str(path) + '.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def main():
    fetchers = ([fetch_serpapi] if SERPAPI_KEY else []) + [fetch_scholarly]
    author = None
    for fetch in fetchers:
        for attempt in range(2):
            try:
                author = validate_author(fetch())
                break
            except Exception as e:
                author = None
                # HTTP exception strings can contain API keys from request URLs.
                print(f'{fetch.__name__} attempt {attempt + 1} failed: {type(e).__name__}', file=sys.stderr)
                if attempt == 0:
                    time.sleep(5)
        if author:
            print(f'Fetched via {fetch.__name__}')
            break
    if not author:
        print('All fetchers failed; keeping existing data.', file=sys.stderr)
        return 1

    author['updated'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    os.makedirs('results', exist_ok=True)
    write_json('results/gs_data.json', author)
    write_json('results/gs_stats.json', {k: author.get(k) for k in ('scholar_id', 'citedby', 'hindex', 'i10index', 'cites_per_year', 'updated')})

    shieldio_data = {
        'schemaVersion': 1,
        'label': 'citations',
        'message': f"{author['citedby']}",
    }
    write_json('results/gs_data_shieldsio.json', shieldio_data)
    print(json.dumps({k: author.get(k) for k in ('name', 'citedby', 'hindex', 'i10index')}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
