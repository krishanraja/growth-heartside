"""The batch gate (docs/GET-GOING.md, Step 9): no lock, no counted route or a sixth post in a day refuses the batch."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

import growth
from engine import batch_gate
from factory import lock

ROOT = Path(__file__).resolve().parent.parent
WEEK = ROOT / 'docs/social/2026-11-18-buffer-week.json'
CID = 'FB_ENT_REEL_C171_H01_V1_20261118'


class Passing:
    """The real lock lookup and fingerprint, with a gate that passes: the media gate itself is proved in test_factory_lock.py."""
    lock_for, matches = staticmethod(lock.lock_for), staticmethod(lock.matches)

    def __init__(self, problems=()):
        self.problems, self.calls = list(problems), []

    def gate(self, spec, mp4, release=None, review=None):
        self.calls.append((spec['id'], Path(mp4).name, release, review))
        return self.problems, []


class BatchGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        shutil.copy(ROOT / 'factory/specs/F02.json', self.root / 'F02.json')
        (self.root / 'cut.mp4').write_bytes(b'synthetic film')

    def post(self, n=1, **changes):
        cid = CID.replace('C171', f'C{170 + n}')
        return {'post_id': f'P{n}', 'platform': 'facebook', 'due_at': '2027-01-20T16:00:00Z', 'creative_id': cid,
                'caption': 'A dog.\n' + growth.tracked('https://heartside.io', cid), 'spec': 'F02.json', 'media': 'cut.mp4',
                'media_sha256': hashlib.sha256(b'synthetic film').hexdigest(), **changes}

    def codes(self, *posts, lock=None, **kwargs):
        checked = batch_gate.check(self.root, list(posts), registry={}, profiles={}, lock=lock or Passing(), **kwargs)
        return [sorted({code for code, _ in c['problems']}) for c in checked]

    def test_the_week_of_105_posts_is_refused_whole(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(batch_gate.main(ROOT, WEEK), 1)
        self.assertIn('105 post(s): 0 ready, 105 refused', out.getvalue())
        checked = batch_gate.check(ROOT, batch_gate.read(WEEK), registry={}, profiles={})
        self.assertTrue(all('unlocked' in dict(c['problems']) for c in checked))
        self.assertEqual(sum('uncounted' in dict(c['problems']) for c in checked), 91)

    def test_a_locked_reviewed_post_with_a_counted_route_is_ready(self):
        gate = Passing()
        self.assertEqual(self.codes(self.post(), lock=gate), [[]])
        self.assertEqual(gate.calls, [('F02', 'cut.mp4', None, None)])

    def test_the_real_gate_still_asks_for_the_placement_review_and_the_reviewer(self):
        checked = batch_gate.check(self.root, [self.post()], registry={}, profiles={})
        self.assertEqual({code for code, _ in checked[0]['problems']}, {'unreviewed'})

    def test_a_post_with_no_lock_or_a_drifted_one_is_refused(self):
        spec = json.loads((self.root / 'F02.json').read_text())
        (self.root / 'new.json').write_text(json.dumps({**spec, 'id': 'F999'}))
        spec['shots'][0]['until'] += 1
        (self.root / 'drift.json').write_text(json.dumps(spec))
        for name in ('new.json', 'drift.json', 'missing.json', '../F02.json', None):
            self.assertEqual(self.codes(self.post(spec=name)), [['unlocked']], name)

    def test_the_committed_f01_changed_after_its_lock_and_is_refused(self):
        """Edited on 4 November 2026, the day after its lock (docs/plans/A1.md, D15). When Krish locks it again, this test goes."""
        shutil.copy(ROOT / 'factory/specs/F01.json', self.root / 'F01.json')
        self.assertEqual(self.codes(self.post(spec='F01.json')), [['unlocked']])

    def test_the_file_going_out_must_be_the_file_that_was_checked(self):
        self.assertEqual(self.codes(self.post(media_sha256='0' * 64)), [['unreviewed']])
        self.assertEqual(self.codes(self.post(media='other.mp4')), [['unreviewed']])

    def test_a_hold_from_the_lock_gate_or_a_crash_in_it_is_a_refusal(self):
        self.assertEqual(self.codes(self.post(), lock=Passing(['Krish declined this post'])), [['unreviewed']])
        (self.root / 'F02.json').write_text('{"id": "F02"')
        self.assertEqual(self.codes(self.post()), [['unreviewed']])

    def test_a_post_no_order_can_be_traced_to_is_refused(self):
        self.assertEqual(self.codes(self.post(caption='A dog. Link in bio.')), [['dead_end', 'uncounted']])

    def test_the_sixth_post_on_one_platform_in_a_new_york_day_refuses_that_day(self):
        five = [self.post(n) for n in range(1, 6)]
        self.assertEqual(self.codes(*five), [[]] * 5)
        self.assertEqual(self.codes(*five, self.post(6)), [['over_ceiling']] * 6)
        # 03:00 UTC on the 21st is still the 20th in New York; 06:00 UTC is not
        self.assertEqual(self.codes(*five, self.post(6, due_at='2027-01-21T03:00:00Z')), [['over_ceiling']] * 6)
        self.assertEqual(self.codes(*five, self.post(6, due_at='2027-01-21T06:00:00Z')), [[]] * 6)
        self.assertEqual(self.codes(self.post(), already={('facebook', '2027-01-20'): 5}), [['over_ceiling']])

    def test_a_time_without_an_offset_and_a_repeated_post_are_refused(self):
        self.assertEqual(self.codes(self.post(due_at='2027-01-20T16:00:00')), [['undated']])
        self.assertEqual(self.codes(self.post(), self.post()), [['repeated']] * 2)

    def test_a_paused_shop_refuses_a_batch_with_nothing_wrong_in_it(self):
        (self.root / 'b.json').write_text(json.dumps({'schema': 'heartside-batch/1', 'posts': [self.post()]}))
        clean = [{'post_id': 'P1', 'platform': 'facebook', 'day': '2027-01-20', 'path': 'tracked_link', 'problems': []}]
        stopped = {'words': 'Paused.', 'ruled_on': '2026-12-20', 'reopen': None, 'problem': None}
        with mock.patch.object(batch_gate, 'check', return_value=clean), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(batch_gate.main(self.root, self.root / 'b.json'), 0)
            with mock.patch.object(batch_gate.pause, 'current', return_value=stopped):
                self.assertEqual(batch_gate.main(self.root, self.root / 'b.json'), 1)
        self.assertIn('while the shop is paused', out.getvalue())

    def test_a_file_that_is_no_batch_exits_2(self):
        for text in ('', '[]', '{}', '{"schema": "heartside-batch/1", "posts": []}', '{"schema": "heartside-batch/1", "posts": [{}]}'):
            (self.root / 'b.json').write_text(text)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(batch_gate.main(self.root, self.root / 'b.json'), 2, text)


if __name__ == '__main__':
    unittest.main()
