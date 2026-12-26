"""Counted paths from a scheduled post to an order (engine/paths.py)."""
import datetime
import json
import os
import tempfile
import unittest

import growth
from engine import attribution, paths

FB_CID = 'FB_ENT_REEL_C171_H01_V1_20261118'
TT_CID = 'TT_ENT_REEL_C171_H01_V1_20261118'
IG_CID = 'IG_ENT_REEL_C171_H01_V1_20261118'


def row(platform, cid, caption, link=''):
    return {'slot': f'2026-11-18_08:00_{platform}', 'platform': platform, 'post_id': 'F52', 'creative_id': cid,
            'caption': caption, 'link': link}


class PathTests(unittest.TestCase):
    def test_a_tracked_link_is_counted_under_its_family(self):
        link = growth.tracked('https://heartside.io', FB_CID)
        self.assertEqual(paths.counted_path(row('facebook', FB_CID, 'x\n' + link, link), {}, {}), ('tracked_link', 'FB_ENT_C171'))

    def test_another_posts_tags_do_not_count_for_this_row(self):
        link = growth.tracked('https://heartside.io', 'FB_ENT_REEL_C172_H01_V1_20261118')
        self.assertEqual(paths.counted_path(row('facebook', FB_CID, link, link), {}, {})[0], 'none')

    def test_tiktok_link_in_bio_is_uncounted_until_the_profile_link_is_set(self):
        r = row('tiktok', TT_CID, 'joke\n\nGifts from your dog. Link in bio.', 'link in bio')
        path, why = paths.counted_path(r, {}, {})
        self.assertEqual(path, 'none'); self.assertIn('TikTok', why)
        self.assertEqual(paths.counted_path(r, {}, {'tiktok': '2026-11-15'}), ('profile_link', 'TT_OFFER_C900'))

    def test_a_registered_code_in_the_caption_counts(self):
        r = row('instagram', IG_CID, 'joke. Code HEART171I at checkout.')
        self.assertEqual(paths.counted_path(r, {'HEART171I': 'IG_ENT_C171'}, {}), ('code', 'IG_ENT_C171'))
        self.assertEqual(paths.counted_path(r, {}, {})[0], 'none')

    def test_a_second_route_never_excuses_a_dead_link_in_bio(self):
        r = row('instagram', IG_CID, 'joke. Link in bio, code HEART171I.')
        self.assertEqual(paths.counted_path(r, {'HEART171I': 'IG_ENT_C171'}, {})[0], 'code')
        self.assertIn('no date for instagram', paths.dead_ends(r, 'code', {})[0])
        self.assertEqual(paths.dead_ends(r, 'code', {'instagram': '2026-11-15'}), [])

    def test_facebook_always_needs_its_own_link(self):
        self.assertIn('own tracked link', paths.dead_ends(row('facebook', FB_CID, 'Code HEART171F.'), 'code', {})[0])
        self.assertIn('own tracked link', paths.dead_ends(row('facebook', FB_CID, 'Link in bio.'), 'profile_link', {'facebook': '2026-11-15'})[0])
        self.assertEqual(paths.dead_ends(row('facebook', FB_CID, 'joke'), 'tracked_link', {}), [])

    def test_the_profile_url_classifies_in_the_engine_tier(self):
        for p in ('instagram', 'tiktok', 'facebook', 'pinterest'):
            url = paths.profile_url(p)
            cid = paths.profile_creative_id(p)
            self.assertTrue(attribution.CREATIVE_ID.match(cid))
            q = dict(kv.split('=') for kv in url.split('?', 1)[1].split('&'))
            visit = {'landingPage': '/', 'referrerUrl': '', 'source': '', 'utmParameters': {
                'source': q['utm_source'], 'medium': q['utm_medium'], 'campaign': q['utm_campaign'], 'content': q['utm_content']}}
            order = {'discountCodes': [], 'customerJourneySummary': {'ready': True, 'lastVisit': visit, 'firstVisit': None}}
            tier, family = attribution.classify(order, {})
            self.assertEqual(tier, 'engine', p); self.assertTrue(family.endswith('_OFFER_C900'))

    def test_the_shipped_profile_config_holds_real_dates(self):
        """Krish sets a profile link and a session records the day. The day must be a real one, never "yes" or "soon"."""
        for platform, day in paths.set_profiles().items():
            self.assertLessEqual(datetime.date.fromisoformat(day), datetime.date.today() + datetime.timedelta(days=1), platform)

    def test_a_week_already_sent_to_the_scheduler_can_be_checked(self):
        """The batch of 18 November: 105 posts, and only the Facebook reels had a counted path."""
        rows = paths.read_rows(os.path.join(paths.HERE, 'docs', 'social', '2026-11-18-buffer-week.json'))
        counted = [r for r in paths.audit(rows, {}, {}) if r['path'] != 'none']
        self.assertEqual((len(rows), len(counted)), (105, 14))
        self.assertEqual({(r['platform'], r['path']) for r in counted}, {('facebook', 'tracked_link')})

    def test_a_file_with_nothing_to_check_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            def read(name, text):
                path = os.path.join(tmp, name)
                with open(path, 'w', encoding='utf-8') as handle:
                    handle.write(text)
                return paths.read_rows(path)
            for name, text in (('a.csv', ''), ('b.csv', 'platform,caption\n'), ('c.csv', 'channel,words\nig,x\n'),
                               ('d.json', '[]'), ('e.json', '{"platform": "tiktok"}'), ('f.json', '[{"asset": "x"}]')):
                with self.assertRaises(ValueError, msg=name):
                    read(name, text)
            self.assertEqual(read('g.csv', '\ufeffplatform,caption\ntiktok,x\n')[0]['platform'], 'tiktok')
            link = growth.tracked('https://heartside.io', FB_CID)
            borrowed = read('h.json', json.dumps([{'platform': 'instagram', 'text': link}]))
            self.assertEqual(paths.audit(borrowed, {}, {})[0]['path'], 'none')   # a Facebook tag on an Instagram post


if __name__ == '__main__':
    unittest.main()
