"""The pause the code reads (docs/GET-GOING.md, Step 8). Synthetic fixtures only; the stand-in never leaves 127.0.0.1."""
import copy
import json
from pathlib import Path
import unittest

from engine import engine_state, pause, protocol, review_queue, runner
from tests import test_protocol
from tests.test_protocol import CID, DIRECTIVE, SCHEMA, validate
from tests.test_review_queue import ask, queue

ROOT = Path(__file__).resolve().parent.parent
PAUSE = json.loads((ROOT / pause.PATH).read_text())
PAUSED = {**PAUSE, 'paused': True, 'reopened': None}
REOPEN = 'heartside:pause:reopen'
LAPSED = {'on': '2026-12-26', 'why': 'Its date has passed.'}
HELD = {**copy.deepcopy(DIRECTIVE)}
HELD['directive'] = {**HELD['directive'], 'next_action': {'proposal_id': None, 'instruction': engine_state.HELD + ' until it is ready.',
                                                         'why': 'Not ready.', 'close_condition': None}}


def write(root, doc, asks=None):
    (root / 'config').mkdir(exist_ok=True)
    (root / pause.PATH).write_text(doc if isinstance(doc, str) else json.dumps(doc))
    if asks is not None:
        (root / 'review').mkdir(exist_ok=True)
        (root / 'review/queue.json').write_text(json.dumps(asks))


class PauseFileTests(unittest.TestCase):
    def test_the_committed_file_is_trusted_and_quotes_the_words_agents_md_carries(self):
        self.assertIsNone(pause.problem(PAUSE))
        self.assertIn(PAUSE['words'], (ROOT / 'AGENTS.md').read_text())

    def test_only_his_recorded_words_end_a_pause(self):
        self.assertIn('only Krish ends a pause', pause.problem({**PAUSED, 'paused': False}))
        self.assertIsNone(pause.problem({**PAUSED, 'paused': False, 'reopened': {'on': '2027-01-10', 'words': 'synthetic words'}}))

    def test_a_malformed_file_is_named(self):
        for bad in ({}, [], {**PAUSED, 'schema': 'x'}, {**PAUSED, 'paused': 'yes'}, {**PAUSED, 'words': ''},
                    {**PAUSED, 'ruled_on': '20 December'}, {**PAUSED, 'reopen': None},
                    {**PAUSED, 'reopen': {**PAUSED['reopen'], 'id': 'reopen'}},
                    {**PAUSED, 'reopen': {**PAUSED['reopen'], 'title': 'x' * 161}}):
            self.assertTrue(pause.problem(bad), bad)


class PausedReportTests(test_protocol.ReportTests):
    """One proposal while paused, the pause said first, and everything else counted behind one hold."""

    def setUp(self):
        super().setUp()
        write(self.root, PAUSED, queue(ask(1), ask(2), ask(3, kind='spend', amount=20)))

    def build(self, directive=None, decisions=(), capabilities=None, **kwargs):
        from tests.test_protocol import NOW, STATE, recommendations
        return protocol.build_report(root=self.root, state=copy.deepcopy(STATE), db=self.db, now=NOW,
                                     run_id='heartside:2026-10-19:synthetic-pause', mode='synthetic', directive=directive,
                                     recommendations=recommendations(), queue_decisions=decisions, capabilities=capabilities, **kwargs)

    def test_a_paused_report_carries_one_proposal_and_says_the_pause_first(self):
        self.approve()
        report = self.build(divergent={'proposals': [{'proposal_id': 'heartside:divergent:x', 'wall': 'strategy'}], 'activity': []})
        self.assertEqual(validate(SCHEMA, report), [])
        self.assertEqual([p['proposal_id'] for p in report['proposals']], [REOPEN])
        self.assertEqual(report['proposals'][0]['wall'], 'none')  # never an ask on his list
        self.assertTrue(report['activity'][0]['line'].startswith('Paused: "' + PAUSED['words'] + '" (Krish, 2026-12-20)'))
        self.assertEqual(report['holds'][0]['reason'], 'Heartside is paused by Krish')
        self.assertIn('3 open asks, 1 approved creative, 2 recommendations', report['holds'][0]['detail'])
        self.assertEqual(report['status'], 'held')
        self.assertEqual(len(report['objectives']), 3)  # the readings carry on

    def test_the_same_report_with_the_pause_ended_asks_again(self):
        self.approve()
        write(self.root, {**PAUSED, 'paused': False, 'reopened': {'on': '2027-01-10', 'words': 'synthetic words'}})
        ids = [p['proposal_id'] for p in self.build()['proposals']]
        self.assertEqual(ids[:3], ['heartside:ask:t1', 'heartside:ask:t2', 'heartside:ask:t3'])
        self.assertIn('heartside:post:' + CID, ids)
        self.assertNotIn(REOPEN, ids)

    def test_a_file_that_cannot_be_trusted_counts_as_a_pause_and_proposes_nothing(self):
        for bad in ('not json', json.dumps({**PAUSED, 'paused': False})):
            write(self.root, bad)
            report = self.build()
            self.assertEqual(report['proposals'], [])
            self.assertTrue(report['activity'][0]['line'].startswith('Treated as paused'))
            self.assertEqual(validate(SCHEMA, report), [])

    def test_his_answers_are_still_read_while_paused(self):
        decided = [{'proposal_id': 'heartside:ask:t1', 'decision': 'approved', 'decided_at': '2026-11-15T07:00:00Z',
                    'payload_sha256': review_queue.payload_sha256(ask(1)), 'stage': 'plan', 'amended': False}]
        report = self.build(decisions=decided)
        self.assertIn('Answers to apply: 1 (heartside:ask:t1 approved).', [a['line'] for a in report['activity']])
        self.assertIn('2 open asks', report['holds'][0]['detail'])

    def test_a_lapsed_ask_is_taken_back_and_never_recorded_as_his_answer(self):
        write(self.root, PAUSED, queue(ask(1), dict(ask(2), lapsed=LAPSED)))
        self.assertNotIn('withdrawn', self.build())  # not served: nothing is guessed
        report = self.build(capabilities={'withdrawn': True})
        self.assertIn({'proposal_id': 'heartside:ask:t2', 'reason': LAPSED['why']}, report['withdrawn'])
        self.assertNotIn('heartside:ask:t1', [w['proposal_id'] for w in report['withdrawn']])
        self.assertIn('1 open ask,', report['holds'][0]['detail'])
        self.assertTrue(report['activity'][0]['line'].startswith('Paused'))
        self.assertIn('Answers to apply: 0.', [a['line'] for a in report['activity']])
        self.assertEqual(validate(SCHEMA, report), [])

    def test_a_held_engine_proposes_nothing_at_all_paused_or_not(self):
        self.approve()
        report = self.build(directive=HELD)
        self.assertEqual(report['proposals'], [])
        self.assertEqual([h['reason'] for h in report['holds'][:2]], ['Heartside is paused by Krish', 'Krish has held this engine'])
        (self.root / pause.PATH).unlink()
        report = self.build(directive=HELD)
        self.assertEqual((report['proposals'], report['holds'][0]['reason']), ([], 'Krish has held this engine'))
        self.assertEqual(validate(SCHEMA, report), [])

    def test_the_state_he_sees_on_every_place_names_the_pause_and_no_recommendation(self):
        directive = copy.deepcopy(DIRECTIVE)
        directive['directive']['features'] = {'engine_state': True}
        lines = [p['line'] for p in self.build(directive=directive)['priorities']]
        self.assertIn('Heartside is paused by Krish', lines)
        self.assertNotIn('Verify the product before a sales campaign', lines)


# Inherited report tests are proved without a pause in tests/test_protocol.py; here only the ones above run.
for name in [n for n in dir(test_protocol.ReportTests) if n.startswith('test_') and n not in vars(PausedReportTests)]:
    setattr(PausedReportTests, name, None)


class LapsedAskTests(unittest.TestCase):
    def test_an_answer_he_gave_before_the_ask_lapsed_is_still_his(self):
        item = dict(ask(1), lapsed=LAPSED)
        decided = [{'proposal_id': item['id'], 'decision': 'declined', 'decided_at': '2026-11-15T07:00:00Z',
                    'payload_sha256': review_queue.payload_sha256(item)}]
        self.assertEqual([a['id'] for a in review_queue.to_apply([item], decided)], [item['id']])
        self.assertEqual(review_queue.proposals([item], [], 3), [])

    def test_an_ask_is_never_both_answered_and_lapsed(self):
        answer = {'decision': 'done', 'decided_at': 'x', 'applied_on': 'y', 'where': 'z'}
        self.assertIn('never as lapsed', review_queue._problem(dict(ask(1, answer=answer), lapsed=LAPSED)))
        self.assertIn('records the day', review_queue._problem(dict(ask(1), lapsed={'on': 'today', 'why': 'x'})))

    def test_the_committed_lapsed_asks_carry_a_reason_and_no_answer(self):
        items = [i for i in review_queue.load(ROOT) if i.get('lapsed')]
        self.assertTrue(items)
        self.assertTrue(all(i['answer'] is None for i in items))


class PausedLoopTests(test_protocol.LoopTests):
    """The live loop: a paused run spends no model call on new routes and still reports, reads back and finishes."""

    def test_a_paused_run_reports_one_proposal_and_never_consults_divergence_engine(self):
        write(self.root, PAUSED, queue(ask(1)))
        self.stand.features = {'withdrawn': True, 'divergent': True}
        self.stand.divergent = lambda body: (200, {'ok': True})
        for declined in (False, True):
            if declined:  # his No on the one step leaves nothing proposed; that is still no reason to ask a model
                self.stand.directive['directive']['decisions_since'] = [
                    {'proposal_id': REOPEN, 'decision': 'declined', 'decided_at': '2026-10-19T06:00:00Z',
                     'payload_sha256': self.stand.routes('POST', 'reports')[-1][2]['proposals'][0]['payload_sha256']}]
                self.env['GITHUB_RUN_ID'] = '43'
            code, out = self.main()
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)['proposals'], [] if declined else [REOPEN])
        self.assertFalse(self.stand.routes('POST', 'divergent'))


for name in [n for n in dir(test_protocol.LoopTests) if n.startswith('test_')]:
    setattr(PausedLoopTests, name, None)


class PackHeadlineTests(unittest.TestCase):
    def test_a_scheduled_pack_says_the_pause_before_its_own_headline(self):
        stopped = {'words': 'w', 'ruled_on': '2026-12-20', 'reopen': None, 'problem': None}
        self.assertEqual(pause.headline(stopped, 'Weekly report'), 'Paused by Krish on 2026-12-20. Weekly report')
        self.assertIn('pause.headline(stopped', Path(runner.__file__).read_text())


if __name__ == '__main__':
    unittest.main()
