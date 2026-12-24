"""The judging panel: code checks, judge briefs drawn from the floor and anchors, and agreement with Krish."""
import json, os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'factory'))
import panel  # noqa: E402
from PIL import Image  # noqa: E402

MANIFEST = os.path.join(os.path.dirname(__file__), '..', 'factory', 'sprints', '2026-11-S120.json')
# Records nobody rewrites. A living file (factory/bank/anchors.json, docs/SCHEDULE.md, codex/INDEX.md) would turn this
# test red the day a session improves it.
KEPT = ('docs/briefs/', 'docs/history/', 'docs/inventory/', 'docs/audits/', 'factory/floor.json')


class PanelTest(unittest.TestCase):
    def test_tier0_passes_a_good_slot_and_holds_missing_media(self):
        self.assertEqual(panel.tier0(MANIFEST, 'V001'), [])
        self.assertTrue(panel.tier0(MANIFEST, 'V001', '/nope.mp4'))
        self.assertTrue(panel.tier0(MANIFEST, 'V999'))

    def test_briefs_carry_the_floor_and_the_anchors(self):
        t1 = panel.brief('tier1', ['a.png'])
        self.assertIn('real-dogs', t1); self.assertIn('text-clear-of-faces', t1)
        t2 = panel.brief('tier2', ['a.png'])
        self.assertIn('yt:u7s47cIeh6M', t2)
        self.assertIn('These dogs look fake and sometimes malformed.', t2)

    def test_tier2_brief_carries_every_live_post(self):
        # 18 Nov: a retread of the live V005 "gym era" scored 9 on words because the judge never saw it.
        import jokelab
        t2 = panel.brief('tier2', ['a.png'])
        for i, _ in jokelab.live_posts():
            self.assertIn(f'- {i}: ', t2)
        self.assertIn('V005', t2)
        self.assertNotIn('UNREAD', t2)

    def test_an_image_sheet_is_the_picture_scaled(self):
        with tempfile.TemporaryDirectory() as d:
            Image.new('RGB', (2000, 3000)).save(f'{d}/a.png')
            panel.sheet(f'{d}/a.png', f'{d}/s.png')
            self.assertLessEqual(max(Image.open(f'{d}/s.png').size), 1024)

    def test_a_batch_tiles_up_to_four_sheets_into_one_image(self):
        with tempfile.TemporaryDirectory() as d:
            for i in range(4):
                Image.new('RGB', (1024, 900)).save(f'{d}/{i}.png')
            panel.batch([f'{d}/{i}.png' for i in range(4)], f'{d}/b.png')
            self.assertEqual(Image.open(f'{d}/b.png').width, 1536)
            with self.assertRaises(SystemExit):
                panel.batch([f'{d}/0.png'] * 5, f'{d}/x.png')

    def test_agreement_counts_only_slots_both_judged(self):
        rows = [{'slot': 'A', 'tier': 'tier2', 'verdict': 'tier2-9', 'score': 9},
                {'slot': 'A', 'tier': 'krish', 'verdict': 'krish-yes', 'score': None},
                {'slot': 'B', 'tier': 'tier2', 'verdict': 'tier2-9', 'score': 9},
                {'slot': 'B', 'tier': 'krish', 'verdict': 'krish-no', 'score': None},
                {'slot': 'C', 'tier': 'tier2', 'verdict': 'tier2-7', 'score': 7}]
        self.assertEqual(panel.agreement(rows), (0.5, 2))

    def test_a_judge_that_disagrees_or_was_never_measured_fails(self):
        # Until 24 Dec the command printed "rebuild the anchors" and exited 0 at any rate, and with no data at all.
        def run(rows):
            with tempfile.TemporaryDirectory() as d:
                log = os.path.join(d, 'panel.jsonl')
                with open(log, 'w', encoding='utf-8') as f:
                    f.writelines(json.dumps(r) + '\n' for r in rows)
                done = subprocess.run([sys.executable, panel.__file__, 'agreement'], capture_output=True, text=True,
                                      env={**os.environ, 'HEARTSIDE_PANEL_LOG': log})
                return done.returncode, done.stdout
        def pair(slot, score, krish):
            return [{'slot': slot, 'tier': 'tier2', 'verdict': 'read', 'score': score},
                    {'slot': slot, 'tier': 'krish', 'verdict': krish, 'score': None}]
        right = [r for i in range(4) for r in pair(f'R{i}', 9, 'krish-yes')]
        self.assertEqual(run([])[0], 1)
        self.assertEqual(run(right + pair('W', 8, 'krish-yes'))[0], 0)                          # 4 of 5 is 80%
        code, said = run(right[:6] + pair('W', 8, 'krish-yes'))                                 # 3 of 4 is 75%
        self.assertEqual(code, 1); self.assertIn('rebuild the anchors', said)

    def test_every_frozen_verdict_quotes_the_record_it_came_from(self):
        root = os.path.join(os.path.dirname(__file__), '..')
        with open(panel.FROZEN, encoding='utf-8') as f:
            cases = json.load(f)['cases']
        self.assertEqual(len({c['id'] for c in cases}), len(cases))
        flat = lambda t: ' '.join(t.split())
        for c in cases:
            self.assertIn(c['krish'], ('yes', 'no'), c['id'])
            self.assertTrue(c['panel_reads'] and all(1 <= n <= 10 for n in c['panel_reads']), c['id'])
            for source in (c['panel_source'], c['krish_source']):
                self.assertTrue(source['file'].startswith(KEPT), f"{c['id']}: quote a dated record ({', '.join(KEPT)}); {source['file']} is rewritten")
                with open(os.path.join(root, source['file']), encoding='utf-8') as f:
                    self.assertIn(flat(source['says']), flat(f.read()).replace('\\"', '"'), c['id'])
        rate, n = panel.agreement(panel.frozen_rows())
        self.assertEqual(n, len(cases))


if __name__ == '__main__':
    unittest.main()


class HumourAnchorTest(unittest.TestCase):
    def test_tier2_brief_carries_krish_humour_profile(self):
        text = panel.brief('tier2', ['x.jpg'])
        self.assertIn('an intelligent observation, an utterly stupid premise, and a slightly cruel payoff', text)
        self.assertIn('docs/HUMOUR.md', text)
        self.assertIn('"humour"', text)

    def test_humour_profile_doc_exists_with_krish_words(self):
        import os
        doc = open(os.path.join(os.path.dirname(__file__), '..', 'docs', 'HUMOUR.md'), encoding='utf-8').read()
        self.assertIn('Make sure every build in all the sessions anchors towards this', doc)
