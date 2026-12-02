import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main as crawler


class CitationTests(unittest.TestCase):
    def setUp(self):
        self.author = {
            'scholar_id': crawler.SCHOLAR_ID, 'name': 'Example',
            'citedby': 0, 'hindex': 0, 'i10index': 0,
            'cites_per_year': {'2026': '0'}, 'publications': {},
        }

    def test_zero_is_valid_and_year_counts_are_normalized(self):
        result = crawler.validate_author(self.author)
        self.assertEqual(result['citedby'], 0)
        self.assertEqual(result['cites_per_year'], {'2026': 0})

    def test_invalid_responses_are_rejected(self):
        for change in ({'citedby': None}, {'hindex': -1}, {'citedby': True},
                       {'scholar_id': 'another-author'}, {'cites_per_year': None}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                crawler.validate_author(dict(self.author, **change))

    def test_serpapi_includes_identity_graph_and_all_pages(self):
        responses = [
            {'author': {'name': 'Example'}, 'cited_by': {
                'table': [{'citations': {'all': 2}}, {'h_index': {'all': 1}}, {'i10_index': {'all': 0}}],
                'graph': [{'year': 2026, 'citations': '2'}],
            }, 'articles': [{'citation_id': crawler.SCHOLAR_ID + ':a', 'title': 'A', 'cited_by': {'value': 2}}],
             'serpapi_pagination': {'next': 'next-page'}},
            {'articles': [{'citation_id': crawler.SCHOLAR_ID + ':b', 'title': 'B', 'cited_by': {}}]},
        ]
        with patch.object(crawler.requests, 'get') as get:
            get.return_value.json.side_effect = responses
            result = crawler.validate_author(crawler.fetch_serpapi())
            self.assertEqual(result['scholar_id'], crawler.SCHOLAR_ID)
            self.assertEqual(result['cites_per_year'], {'2026': 2})
            self.assertEqual(len(result['publications']), 2)
            self.assertEqual(get.call_args.kwargs['params']['start'], 1)

    def test_failure_preserves_snapshot_and_does_not_log_secrets(self):
        from contextlib import redirect_stderr
        from io import StringIO
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                Path('results').mkdir()
                snapshot = Path('results/gs_data.json')
                snapshot.write_text('{"citedby": 123}')
                errors = StringIO()
                with patch.object(crawler, 'SERPAPI_KEY', ''), \
                     patch.object(crawler, 'fetch_scholarly', side_effect=RuntimeError('secret-key'), __name__='fetch_scholarly'), \
                     patch.object(crawler.time, 'sleep'), redirect_stderr(errors):
                    self.assertEqual(crawler.main(), 1)
                self.assertEqual(snapshot.read_text(), '{"citedby": 123}')
                self.assertNotIn('secret-key', errors.getvalue())
            finally:
                os.chdir(previous)

    def test_success_writes_valid_snapshot(self):
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                with patch.object(crawler, 'SERPAPI_KEY', ''), \
                     patch.object(crawler, 'fetch_scholarly', return_value=copy.deepcopy(self.author), __name__='fetch_scholarly'):
                    self.assertEqual(crawler.main(), 0)
                saved = json.loads(Path('results/gs_data.json').read_text())
                self.assertEqual(saved['citedby'], 0)
                self.assertIn('+00:00', saved['updated'])
                self.assertEqual(json.loads(Path('results/gs_stats.json').read_text())['scholar_id'], crawler.SCHOLAR_ID)
            finally:
                os.chdir(previous)


if __name__ == '__main__':
    unittest.main()
