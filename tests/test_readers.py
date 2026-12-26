"""Post readings and the test cards (engine/readers.py, engine/test_cards.py). Synthetic posts and counts only."""
from contextlib import closing
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import growth
from engine import attribution, autonomy, forecast, ledger, operations, readers, test_cards
from factory import loop

ROOT = Path(__file__).resolve().parent.parent
NOW = dt.datetime(2026, 12, 20, 12, tzinfo=dt.timezone.utc)
CHANNELS = {'allowed': {'instagram': 'channel0instagram', 'facebook': 'channel00facebook', 'tiktok': 'channel0000tiktok'}, 'denied': []}
SHOWN = {'reach': 1000, 'views': 1200, 'shares': 4, 'saves': 2, 'follows': 0, 'likes': 30, 'comments': 1}


def post(n, hours=30, platform='instagram', concept=301, metrics=SHOWN, text=None, **extra):
    link = growth.tracked('https://heartside.io', f"{readers.PREFIX[platform]}_EMO_REEL_C{concept}_H01_V1_20261201")
    return {'id': f'post{n:08d}', 'status': 'sent', 'via': 'buffer', 'sentAt': (NOW - dt.timedelta(hours=hours)).isoformat(),
            'text': f'Your dog loves you too. {link}' if text is None else text, 'channelId': CHANNELS['allowed'][platform],
            'externalLink': f'https://www.example.com/p/{n}', 'metrics': [{'type': k, 'value': v, 'unit': 'count'} for k, v in (metrics or {}).items()], **extra}


def reading(*posts, at=NOW, days=14):
    return {'source': 'buffer', 'since': (at - dt.timedelta(days=days)).isoformat(), 'observed_at': at.isoformat(), 'posts': list(posts)}


class Case(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'engine.sqlite3'
        self.db = ledger.connect(self.path)
        self.addCleanup(self.db.close)

    def read(self, *posts, **kw):
        document = reading(*posts, **kw)
        return readers.record(self.db, document, CHANNELS, NOW + dt.timedelta(days=30))

    def cards(self):
        return {c['card']: c for c in test_cards.read(self.db, NOW)}


class ReadingTests(Case):
    def test_a_post_is_read_at_each_mark_and_the_loop_takes_it(self):
        self.assertEqual(self.read(post(1, 30), post(2, 80), post(3, 170), post(4, 5), post(5, 60)),
                         {'posts': 5, 'readings': 3, 'unread': 0, 'other_channels': 0})
        kept = readers.readings(self.db)
        self.assertEqual(sorted(r['hours'] for r in kept), [24, 72, 168])
        self.assertTrue(all(loop.valid_reading(r) is None for r in kept))
        self.assertEqual({(p['lane'], p['concept']) for p in readers.placements(self.db)}, {('buy', 'C301')})

    def test_a_zero_buffer_prints_for_an_unmeasured_post_is_unread(self):
        nothing = {k: 0 for k in SHOWN}
        self.assertEqual(self.read(post(1, metrics=nothing), post(2, metrics=None))['unread'], 2)
        self.assertEqual([r['counts'] for r in readers.readings(self.db)], [{}, {}])
        self.assertEqual(len(readers.week(self.db, NOW)['unread']), 2)
        self.assertEqual(readers.post_metrics(self.db, NOW), [])

    def test_a_real_zero_stays_a_zero_and_a_field_not_shown_stays_out(self):
        self.read(post(1, metrics={'reach': 500, 'shares': 0}))
        row = readers.post_metrics(self.db, NOW)[0]
        self.assertEqual((row['reach'], row['sends'], row['saves'], row['likes']), (500, 0, None, None))

    def test_an_empty_or_older_read_never_replaces_a_number(self):
        self.read(post(1))
        self.read(post(1, metrics=None), at=NOW + dt.timedelta(hours=2))
        self.read(post(1, metrics={**SHOWN, 'reach': 9}), at=NOW - dt.timedelta(hours=2))
        self.assertEqual(readers.readings(self.db)[0]['counts']['reach'], 1000)

    def test_other_ventures_posts_and_captions_are_never_kept(self):
        other = post(2, channelId='channel0another')
        self.assertEqual(self.read(post(1, text='A private sentence.'), other)['other_channels'], 1)
        self.assertNotIn('private sentence', '\n'.join(self.db.iterdump()))
        with self.assertRaisesRegex(ValueError, 'shared'):
            readers.record(self.db, reading(post(1)), None, NOW)

    def test_a_link_for_another_platform_or_shop_is_not_a_counted_route(self):
        wrong = growth.tracked('https://heartside.io', 'FB_EMO_REEL_C301_H01_V1_20261201')
        elsewhere = growth.tracked('https://example.com', 'IG_EMO_REEL_C301_H01_V1_20261201')
        self.read(post(1, text=wrong), post(2, text=elsewhere), post(3, text='Link in bio.'))
        self.assertEqual({p['lane'] for p in readers.placements(self.db)}, {'viral'})

    def test_a_registered_code_in_a_caption_is_a_counted_route(self):
        self.assertEqual(readers.family('Type PRESS301I at checkout.', 'instagram', {'PRESS301I': 'IG_EMO_C301'}), 'IG_EMO_C301')
        self.assertIsNone(readers.family('Type PRESS301I at checkout.', 'tiktok', {'PRESS301I': 'IG_EMO_C301'}))
        self.assertIsNone(readers.family('Type PRESS301I at checkout.', 'instagram', {}))

    def test_posts_sharing_a_gift_code_are_not_versions_of_one_idea(self):
        with mock.patch.object(attribution, 'load_codes', return_value={'MUG911I': 'IG_OFFER_C911'}):
            self.read(*[post(n, text='Type MUG911I at checkout.') for n in (1, 2, 3)])
        placed = readers.placements(self.db)
        self.assertEqual(({p['lane'] for p in placed}, len({p['concept'] for p in placed})), ({'buy'}, 3))

    def test_a_client_that_fails_or_answers_oddly_writes_nothing(self):
        client = mock.Mock(**{'list_posts.return_value': {'error': 'no'}})
        with self.assertRaisesRegex(ValueError, 'no list of posts'):
            readers.pull(self.db, client, CHANNELS, NOW)
        self.assertIsNone(readers.last_read(self.db))
        client.list_posts.return_value = {'edges': [{'node': post(1)}]}
        self.assertEqual(readers.pull(self.db, client, CHANNELS, NOW)['readings'], 1)
        self.assertEqual({c[0] for c in client.method_calls}, {'list_posts'})  # it can only ever read


class UseTests(Case):
    def test_the_forecast_takes_posts_and_views_and_an_unread_week_stays_unknown(self):
        self.assertNotIn('posts', forecast.inputs(self.db, NOW))
        self.read(*[post(n, 30) for n in range(1, 6)], post(6, 30, text='A joke with no link.'))
        found = forecast.inputs(self.db, NOW)
        self.assertEqual((found['posts']['value'], found['views']['value']), (5, 1200))
        with closing(ledger.connect(Path(self.temp.name) / 'short.sqlite3')) as db:
            readers.record(db, reading(post(1), days=3), CHANNELS, NOW)
            self.assertNotIn('posts', forecast.inputs(db, NOW))  # three days cannot say what a week held

    def test_a_golives_first_numbers_reach_its_check_in_and_its_row(self):
        self.read(post(1))
        claim = {'golive': 'heartside:golive:run:2026-12-19', 'receipt': json.dumps({'reference': 'post00000001', 'url': None})}
        with mock.patch.object(autonomy, 'claims', return_value=[claim]):
            self.assertEqual(readers.first_results(self.db), [claim['golive']])
            self.assertEqual(readers.post_metrics(self.db, NOW)[0]['proposal_id'], claim['golive'])

    def test_events_bring_in_posts_the_shop_and_the_till(self):
        month = {'start': '2026-11-22', 'end': '2026-12-20', 'timezone': 'Europe/London'}
        events = [{'event_id': 'p1', 'type': 'posts', 'reading': reading(post(1))},
                  {'event_id': 's1', 'type': 'shop_report', 'report': {'platform': 'shopify', 'scope': 'store', 'currency': 'USD', 'source': 'readback',
                   'observed_at': NOW.isoformat(), 'period': month, 'values': {'sessions': 400, 'orders': 0, 'sessions_with_cart_additions': 7}}},
                  {'event_id': 't1', 'type': 'till', 'reading': {'schema': 'till-readback/1', 'observed_at': NOW.isoformat(),
                   'accepting_payments': True, 'test_mode': False, 'paid_checkouts_7d': 0}},
                  {'event_id': 'c1', 'type': 'card', 'reading': {'name': 'us_share_tiktok', 'value': .2, 'as_of': NOW.isoformat(), 'source': 'TikTok audience page'}}]
        with mock.patch.object(autonomy, 'channels', return_value=CHANNELS):
            self.assertEqual({r['status'] for r in operations.apply(ROOT, self.db, events)}, {'applied'})
            self.assertNotIn('applied', {r['status'] for r in operations.apply(ROOT, self.db, events)})
        cards = self.cards()
        self.assertEqual((cards['T0']['answer'], cards['T2']['answer'], cards['T4']['answer']), ('open', 'go', 'stop'))
        self.assertIn('leaves the number', cards['T2']['why'])

    def test_the_weekly_command_prints_what_was_read(self):
        self.read(post(1))
        for args, said in (([str(self.path)], 'Posts last read'), ([str(self.path) + '.missing'], 'No engine ledger')):
            out = subprocess.run([sys.executable, str(ROOT / 'factory/loop.py'), '--db', *args], capture_output=True, text=True, cwd=self.temp.name)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn(said, out.stdout)


class CardTests(Case):
    def test_every_card_the_plan_wrote_is_here_and_nothing_read_is_unread(self):
        plan = (ROOT / 'docs/plans/2026-11-13-order-loop.md').read_text(encoding='utf-8')
        written = [c for c in (f'T{n}' for n in range(11)) if f'| {c} ' in plan]
        self.assertEqual([c for c, _, _ in test_cards.CARDS], written)
        self.assertNotIn('T5', written)
        self.assertEqual({c['answer'] for c in self.cards().values()}, {'unread', 'closed'})

    def test_300_visits_with_no_order_is_exactly_where_one_in_a_hundred_is_ruled_out(self):
        self.assertLess(test_cards.upper_bound(0, 300), .01)
        self.assertGreater(test_cards.upper_bound(0, 298), .01)
        self.assertGreater(test_cards.upper_bound(3, 300), .01)
        self.assertEqual(test_cards.upper_bound(2, 2), 1.0)

    def test_a_till_that_is_off_stops_and_a_partial_readback_stays_unread(self):
        base = {'schema': 'till-readback/1', 'observed_at': NOW.isoformat()}
        test_cards.record_till(self.db, {**base, 'accepting_payments': True}, NOW)
        self.assertEqual(self.cards()['T0']['answer'], 'unread')
        test_cards.record_till(self.db, {**base, 'accepting_payments': True, 'test_mode': True}, NOW)
        self.assertEqual(self.cards()['T0']['answer'], 'stop')
        with self.assertRaises(ValueError):
            test_cards.record_till(self.db, {**base, 'accepting_payments': True, 'customer': 'x'}, NOW)

    def test_an_old_reading_is_unread_again(self):
        test_cards.record(self.db, {'name': 'song_ratio', 'value': 2, 'as_of': (NOW - dt.timedelta(days=9)).isoformat(), 'source': 'Buffer'}, NOW)
        self.assertEqual(self.cards()['T9']['answer'], 'unread')


if __name__ == '__main__':
    unittest.main()
