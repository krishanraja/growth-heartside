"""The shop brief of 26 December 2026: its public words pass the copy check, and its examples are what the engine imports."""
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import growth
from engine import attribution, ledger

BRIEF = open(os.path.join(ROOT, 'docs/briefs/2026-12-26-shop-follow-through.md'), encoding='utf-8').read()
WORDS = re.findall(r'^(?:Copy|Headline): (.+)$', BRIEF, re.M)
EXAMPLES = [json.loads(block) for block in re.findall(r'```json\n(.*?)```', BRIEF, re.S)]


class ShopBrief(unittest.TestCase):
    def test_every_public_line_passes_the_copy_check(self):
        self.assertGreaterEqual(len(WORDS), 12)
        for line in WORDS:
            self.assertEqual(growth.problems({'platform': 'email', 'text': line}, [45.0, 59.0, 119.0, 129.0]), [], line)

    def test_the_visits_example_is_a_report_the_engine_imports(self):
        report = ledger.normalize_report(EXAMPLES[1])
        self.assertIn('sessions_with_cart_additions', report['values'])

    def test_a_card_or_a_cart_email_is_never_credited_to_a_post(self):
        for query in re.findall(r'`utm_source=(\w+)&utm_medium=(\w+)`', BRIEF):
            visit = {'utmParameters': {'source': query[0], 'medium': query[1]}, 'landingPage': 'https://heartside.io/'}
            tier, family = attribution.classify({'customerJourneySummary': {'ready': True, 'lastVisit': visit}}, {})
            self.assertNotIn(tier, attribution.ORGANIC, query)
            self.assertIsNone(family)
        self.assertEqual(len(re.findall(r'`utm_source=(\w+)&utm_medium=(\w+)`', BRIEF)), 2)


if __name__ == '__main__':
    unittest.main()
