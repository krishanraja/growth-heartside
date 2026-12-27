"""The autonomy loop against stand-ins (docs/GET-GOING.md, Step 1). Synthetic words; nothing leaves this process or 127.0.0.1."""
import copy
import datetime as dt
import json
import math
from pathlib import Path
import tempfile
import unittest

from engine import attribution, autonomy, forecast, readers, control_center, ledger, operations, pause, protocol
from tests.test_pause import HELD, PAUSED, write
from tests import test_protocol
from tests.test_protocol import DIRECTIVE, SCHEMA, STATE, validate

ROOT = Path(__file__).resolve().parent.parent
NOW = dt.datetime(2027, 1, 18, 12, tzinfo=dt.timezone.utc)
SOON = dt.datetime(2027, 1, 20, 15, tzinfo=dt.timezone.utc)  # an hour before the first post
ENV = {autonomy.CHANNELS_ENV: json.dumps({'allowed': {'instagram': 'synthetic1', 'facebook': 'synthetic2'}, 'denied': ['synthetic9']})}
PLAN = {'run': 'week-one', 'title': 'Post three dog jokes a day for a week', 'why': 'Synthetic.', 'plan': 'Three posts a day.', 'ends_on': '2027-01-27'}
PLAN_ID, GOLIVE = 'heartside:plan:week-one', 'heartside:golive:wed'
MADE = {'checked_against': 'the quality manual', 'alternatives': ['a slower cut', 'a still'], 'why_this_one': 'the joke lands without sound.'}
GOOD = lambda root, posts, already=None: [{'post_id': p['post_id'], 'platform': p['platform'], 'problems': []} for p in posts]


def post(n=1, platform='instagram', at='2027-01-20T16:00:00Z', **changes):
    return {'post_id': f'S{n}', 'platform': platform, 'due_at': at, 'caption': f'Synthetic words {n}.', 'media_sha256': f'{n:064d}', 'made': MADE, **changes}


def say(proposal, decision='approved', at='2027-01-19T09:00:00Z', payload=None):
    d = {'proposal_id': proposal['proposal_id'], 'decision': decision, 'decided_at': at, 'payload_sha256': proposal['payload_sha256'],
         'stage': proposal['stage'], 'amended': payload is not None}
    if payload is not None:
        d.update(exact_payload=payload, amount_usd=None, amended_sha256=control_center.sha256({'amount_usd': None, 'exact_payload': payload}))
    return d


class Failing(autonomy.StandInPublisher):
    """Schedules, then says it failed; `blind` also refuses to say what it holds."""
    blind = False

    def schedule(self, key, line):
        super().schedule(key, line)
        raise autonomy.PublisherError('timeout')

    def find(self, key):
        if self.blind and self.calls:
            raise autonomy.PublisherError('timeout')
        return super().find(key)


class LoopCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.switch(True)
        self.db = ledger.connect(self.root / 'local/engine.sqlite3')
        self.addCleanup(self.db.close)
        self.publisher = autonomy.StandInPublisher()

    def switch(self, value):
        (self.root / 'config').mkdir(exist_ok=True)
        (self.root / autonomy.CONFIG).write_text(json.dumps({'schema': 'heartside-autonomy/1', 'on': value}))

    def stage(self, record, now=NOW):
        return autonomy.stage(self.root, self.db, record, now, ENV, GOOD)

    def day(self, *posts, run='wed', **more):
        self.stage(PLAN)
        self.stage({'run': run, 'plan': 'week-one', 'posts': list(posts) or [post(1), post(2, 'facebook')], **more})
        self.kept = autonomy.staged(self.db)
        return self.kept[PLAN_ID], self.kept.get('heartside:golive:' + run)

    def act(self, *decisions, now=SOON, publisher=None, held=False):
        return autonomy.act(self.root, self.db, list(decisions), publisher or self.publisher, now, held)


class GoLiveTests(LoopCase):
    def test_an_approved_plan_never_goes_live(self):
        plan, _ = self.day()
        self.assertEqual((self.act(say(plan))['released'], self.publisher.calls), (0, []))

    def test_one_yes_releases_the_exact_batch_once_each_with_a_receipt(self):
        plan, go = self.day()
        first = self.act(say(plan), say(go))
        self.assertEqual((first['released'], first['loud']), (2, []))
        for line in json.loads(go['exact_payload'])['slots']:
            held = self.publisher.held[GOLIVE, line['slot_id']]
            self.assertEqual({k: held[k] for k in ('words', 'due_at', 'assets', 'buffer_channel_id')}, {k: line[k] for k in ('words', 'due_at', 'assets', 'buffer_channel_id')})
        self.assertEqual(sorted(json.loads(c['receipt'])['reference'] for c in autonomy.claims(self.db)), ['stand-in-1', 'stand-in-2'])
        self.assertEqual(self.act(say(plan), say(go))['outcomes'], {'already_scheduled': 2})  # a replay publishes nothing
        self.assertEqual(len(self.publisher.calls), 2)

    def test_an_amended_yes_goes_out_in_his_words(self):
        plan, go = self.day()
        his = json.loads(go['exact_payload'])
        his['slots'] = [{**his['slots'][0], 'words': 'His own words.', 'due_at': '2027-01-20T16:20:00Z'}]  # and he dropped the other
        self.assertEqual(self.act(say(plan), say(go, payload=json.dumps(his)))['released'], 1)
        self.assertEqual([h['words'] for h in self.publisher.held.values()], ['His own words.'])

    def test_an_amendment_that_changes_more_than_words_or_time_holds(self):
        plan, go = self.day()
        for change in ({'assets': ['f' * 64]}, {'buffer_channel_id': 'synthetic9'}, {'due_at': '2027-01-21T16:00:00Z'}, {'slot_id': 'other'}, {'words': ''}, {'extra': 1}):
            his = json.loads(go['exact_payload']); his['slots'][0].update(change)
            self.assertEqual(self.act(say(plan), say(go, payload=json.dumps(his)))['loud'], ['amendment_not_releasable'], change)
        forged = {**say(go, payload=go['exact_payload']), 'amended_sha256': '0' * 64}
        self.assertEqual(self.act(say(plan), forged)['loud'], ['amendment_digest_mismatch'])
        self.assertEqual(self.publisher.calls, [])

    def test_a_declined_check_in_stops_its_plan_for_good(self):
        plan, go = self.day()
        no = {'proposal_id': 'heartside:check:week-one:d2', 'decision': 'declined', 'decided_at': '2027-01-20T10:00:00Z', 'stage': 'check_in'}
        yes = {**no, 'proposal_id': 'heartside:check:week-one:d4', 'decision': 'approved', 'decided_at': '2027-01-20T11:00:00Z'}
        self.assertEqual(self.act(say(plan), say(go), no, yes)['outcomes'], {'plan_not_open': 1})
        self.assertEqual(self.publisher.calls, [])

    def test_his_no_or_a_yes_to_other_words_or_a_late_yes_releases_nothing(self):
        plan, go = self.day()
        for decisions in ([say(plan)], [say(plan), say(go, 'declined')], [say(go)], [say(plan, 'declined'), say(go)],
                          [say(plan), {**say(go), 'payload_sha256': '0' * 64}], [say(plan), say(go, at='2027-01-20T16:00:00Z')],
                          [say(plan), say(go), say(go, 'declined', at='2027-01-19T10:00:00Z')]):
            self.assertEqual(self.act(*decisions)['released'], 0)
        self.assertEqual(self.publisher.calls, [])

    def test_the_pull_after_scheduling_is_loud_and_never_unschedules(self):
        plan, go = self.day()
        self.act(say(plan), say(go))
        pulled = self.act(say(plan), say(go), say(go, 'declined', at='2027-01-20T15:10:00Z'))
        self.assertEqual((pulled['loud'], pulled['outcomes']['scheduled_after_decline']), (['scheduled_after_decline'], 2))
        self.assertEqual(len(self.publisher.held), 2)

    def test_the_window(self):
        plan, go = self.day(post(1))
        due = dt.datetime(2027, 1, 20, 16, tzinfo=dt.timezone.utc)
        self.assertEqual(self.act(say(plan), say(go), now=due - dt.timedelta(minutes=91))['outcomes'], {'not_yet_due': 1})
        self.assertEqual(self.act(say(plan), say(go), now=due - dt.timedelta(minutes=5))['loud'], ['due_time_passed'])
        self.assertEqual(self.act(say(plan), say(go), now=due - dt.timedelta(minutes=90))['released'], 1)

    def test_the_pause_blocks_and_so_do_a_hold_the_switch_and_unread_decisions(self):
        plan, go = self.day()
        yes = [say(plan), say(go)]
        self.assertEqual(self.act(*yes, held=True)['stopped_by'], 'engine_held')
        self.assertEqual(autonomy.act(self.root, self.db, None, self.publisher, SOON)['stopped_by'], 'decisions_unread')
        self.assertEqual(autonomy.act(self.root, self.db, yes, None, SOON)['stopped_by'], 'no_publisher')
        write(self.root, PAUSED)
        self.assertEqual(self.act(*yes)['stopped_by'], 'paused')
        write(self.root, 'not json')
        self.assertEqual(self.act(*yes)['stopped_by'], 'paused')
        (self.root / pause.PATH).unlink()
        self.switch(False)
        self.assertEqual(self.act(*yes)['stopped_by'], 'autonomy_off')
        self.assertEqual((self.publisher.calls, autonomy.claims(self.db)), ([], []))

    def test_a_pause_that_begins_after_scheduling_says_so_loudly(self):
        plan, go = self.day()
        self.act(say(plan), say(go))
        write(self.root, PAUSED)
        self.assertEqual(self.act(say(plan), say(go))['loud'], ['scheduled_while_paused'])

    def test_an_uncertain_send_is_read_back_and_never_repeated(self):
        plan, go = self.day(post(1))
        landed = Failing()
        self.assertEqual(self.act(say(plan), say(go), publisher=landed)['released'], 1)
        self.assertEqual(len(landed.calls), 1)

    def test_a_send_nobody_can_read_back_stays_claimed_until_it_can(self):
        plan, go = self.day(post(1))
        lost = Failing(); lost.blind = True
        self.assertEqual(self.act(say(plan), say(go), publisher=lost)['loud'], ['uncertain'])
        self.assertEqual(self.act(say(plan), say(go), publisher=lost)['loud'], ['publisher_unread'])
        lost.blind = False
        self.assertEqual(self.act(say(plan), say(go), publisher=lost)['outcomes'], {'scheduled': 1})
        self.assertEqual(len(lost.calls), 1)

    def test_a_lost_checkpoint_does_not_post_twice(self):
        plan, go = self.day(post(1))
        self.act(say(plan), say(go))
        self.db.execute('DELETE FROM autonomy_claims'); self.db.commit()
        self.assertEqual(self.act(say(plan), say(go))['released'], 1)  # found on the platform and recorded again
        self.assertEqual(len(self.publisher.calls), 1)


class StageTests(LoopCase):
    def test_the_batch_gate_the_creative_review_and_the_channels_all_hold_a_go_live(self):
        self.stage(PLAN)
        go = {'run': 'wed', 'plan': 'week-one', 'posts': [post(1)]}
        with self.assertRaisesRegex(ValueError, 'batch gate refuses 1 of 1'):
            autonomy.stage(self.root, self.db, go, NOW, ENV)  # the real gate: this post has no lock
        for made in (None, {**MADE, 'alternatives': ['one']}, {**MADE, 'alternatives': ['same', 'same']}, {**MADE, 'why_this_one': ''}):
            with self.assertRaises(ValueError):
                self.stage({**go, 'posts': [post(1, made=made)]})
        for env in ({}, {autonomy.CHANNELS_ENV: '{"allowed": {}}'}, {autonomy.CHANNELS_ENV: '{"allowed": {"instagram": "synthetic1"}, "denied": ["synthetic1"]}'}):
            with self.assertRaisesRegex(ValueError, 'channels'):
                autonomy.stage(self.root, self.db, go, NOW, env, GOOD)
        for posts in ([], [post(1), post(2, at='2027-01-21T16:00:00Z')], [post(1, 'tiktok')]):
            with self.assertRaises(ValueError):
                self.stage({**go, 'posts': posts})
        with self.assertRaisesRegex(ValueError, 'plan staged here first'):
            self.stage({**go, 'plan': 'other'})
        self.assertEqual(list(autonomy.staged(self.db)), [PLAN_ID])

    def test_the_same_words_again_change_nothing_and_other_words_need_a_new_name(self):
        self.day(); self.day()
        with self.assertRaisesRegex(ValueError, 'use a new run name'):
            self.day(post(1, caption='Other words.'))

    def test_a_rebuilt_batch_replaces_the_declined_one(self):
        plan, go = self.day()
        with self.assertRaisesRegex(ValueError, 'already in another batch'):
            self.day(post(1, caption='Better.'), run='wed-b')
        _, better = self.day(post(1, caption='Better.'), run='wed-b', replaces='wed')
        done = self.act(say(plan), say(go), say(better))
        self.assertEqual((done['released'], done['outcomes'].get('replaced')), (1, 1))
        self.assertEqual([h['words'] for h in self.publisher.held.values()], ['Better.'])

    def test_a_post_shown_alone_is_its_own_yes_and_a_long_day_splits(self):
        self.day(post(1), post(2, 'facebook', alone=True), post(3, caption='x' * 4500), post(4, caption='y' * 4500))
        self.assertEqual([p for p in self.kept if p.startswith(GOLIVE)], [GOLIVE + ':item-1', GOLIVE + ':p1', GOLIVE + ':p2'])
        for p in self.kept.values():
            self.assertLessEqual(len(p['exact_payload']), 8000)

    def test_off_stages_nothing_and_the_operator_route_stages_the_same_way(self):
        event = {'event_id': 'plan-week-one', 'type': 'autonomy', 'record': PLAN}
        self.assertEqual(operations.apply(self.root, self.db, [event])[0]['status'], 'applied')
        self.assertIn(PLAN_ID, autonomy.staged(self.db))
        self.switch(False)
        with self.assertRaisesRegex(ValueError, 'is off'):
            operations.apply(self.root, self.db, [{**event, 'event_id': 'again'}])

    def test_the_committed_switch_is_off_and_the_command_releases_nothing(self):
        self.assertFalse(autonomy.on(ROOT))
        self.assertEqual(autonomy.rehearse(ROOT, self.db, None, None, NOW)['stopped_by'], 'autonomy_off')


class CheckInTests(LoopCase):
    def report(self, *decisions, now=NOW, allowed=True, **kw):
        return autonomy.report(self.root, self.db, list(decisions), now, autonomy.channels(ENV) if allowed else None, **kw)

    def ids(self, *decisions, **kw):
        return [p['proposal_id'] for p in self.report(*decisions, **kw)['proposals']]

    def test_the_plan_comes_first_then_its_go_live(self):
        plan, go = self.day()
        self.assertEqual(self.ids(), [PLAN_ID])
        self.assertEqual(self.ids(say(plan, at='2027-01-18T09:00:00Z')), [GOLIVE])
        self.assertEqual(self.ids(say(plan, at='2027-01-18T09:00:00Z'), say(go, at='2027-01-18T10:00:00Z')), [])
        self.assertEqual(self.ids(say(plan, 'declined')), [])
        self.assertIn('Buffer channels', self.report(say(plan, at='2027-01-18T09:00:00Z'), allowed=False)['holds'][0]['reason'])
        self.assertEqual(autonomy.report(self.root, self.db, None, NOW)['holds'][0]['reason'], 'decisions_unread')

    def test_a_check_in_every_other_day_and_after_first_results(self):
        plan, go = self.day()
        yes = [say(plan, at='2027-01-18T09:00:00Z'), say(go, at='2027-01-18T10:00:00Z')]
        later = lambda days: NOW + dt.timedelta(days=days)
        self.assertEqual(self.ids(*yes, now=later(1)), [])
        self.assertEqual(self.ids(*yes, now=later(2)), ['heartside:check:week-one:d2'])
        self.assertEqual(self.ids(*yes, now=later(3)), ['heartside:check:week-one:d2'])  # unanswered, it keeps its place
        answered = {'proposal_id': 'heartside:check:week-one:d2', 'decision': 'approved', 'decided_at': '2027-01-20T13:00:00Z'}
        self.assertEqual(self.ids(*yes, answered, now=later(3)), [])
        self.assertEqual(self.ids(*yes, answered, now=later(3), first_results=[GOLIVE]), ['heartside:check:week-one:results-wed'])
        self.assertEqual(self.ids(*yes, answered, now=later(4)), ['heartside:check:week-one:d4'])
        self.assertEqual(self.ids(*yes, {**answered, 'decision': 'declined'}, now=later(6)), [])
        self.assertEqual(self.ids(*yes, now=later(10)), [])  # the plan has ended

    def test_a_released_batch_is_reported_with_its_evidence_and_an_unknown_one_is_held(self):
        plan, go = self.day()
        self.act(say(plan), say(go))
        out = self.report(say(plan), say(go), now=SOON)
        self.assertEqual([(e['event'], e['proposal_id']) for e in out['events']], [('posts_released', GOLIVE)])
        self.db.execute("UPDATE autonomy_claims SET outcome='claimed', receipt=NULL WHERE channel='facebook'"); self.db.commit()
        out = self.report(say(plan), say(go), now=SOON)
        self.assertEqual((out['events'], out['holds'][0]['reason']), ([], 'A post may or may not have been scheduled'))


class DailyReportTests(test_protocol.ReportTests):
    def build_at(self, now, decisions, directive=None, capabilities={'buffer_channels': True}, **kw):
        state = {**copy.deepcopy(STATE), 'synced_at': '2027-01-18T10:00:00Z'}
        return protocol.build_report(root=self.root, state=state, db=self.db, now=now, run_id='heartside:2027-01-18:synthetic', mode='live',
                                     directive=directive, recommendations=[], capabilities=capabilities,
                                     queue_decisions=decisions, buffer_channels=autonomy.channels(ENV), **kw)

    def test_the_report_carries_the_loop_only_while_it_is_on_and_nothing_stops_it(self):
        (self.root / 'config').mkdir(exist_ok=True)
        (self.root / autonomy.CONFIG).write_text('{"schema": "heartside-autonomy/1", "on": true}')
        autonomy.stage(self.root, self.db, PLAN, NOW, ENV, GOOD)
        autonomy.stage(self.root, self.db, {'run': 'wed', 'plan': 'week-one', 'posts': [post(1)]}, NOW, ENV, GOOD)
        plan = autonomy.staged(self.db)[PLAN_ID]
        report = self.build_at(NOW, [say(plan, at='2027-01-18T09:00:00Z')])
        self.assertEqual(validate(SCHEMA, report), [])
        go = report['proposals'][0]
        self.assertEqual((go['stage'], go['wall'], go['parent_proposal_id'], go['proposal_id']), ('go_live', 'post', PLAN_ID, GOLIVE))
        self.assertEqual((report['schema_version'], report['buffer_channels']['denied']), ('1.17.0', ['synthetic9']))
        self.assertEqual(self.build_at(NOW, [], directive=HELD)['proposals'], [])
        write(self.root, PAUSED)
        paused = self.build_at(NOW, [say(plan, at='2027-01-18T09:00:00Z')])
        self.assertEqual([p['proposal_id'] for p in paused['proposals']], ['heartside:pause:reopen'])
        self.assertNotIn('buffer_channels', paused)
        (self.root / pause.PATH).unlink()
        (self.root / autonomy.CONFIG).write_text('{"schema": "heartside-autonomy/1", "on": false}')
        self.assertEqual(self.build_at(NOW, [])['proposals'], [])


    def test_each_posts_numbers_go_only_where_control_center_takes_them(self):
        seen = {'source': 'buffer', 'since': '2027-01-06T12:00:00Z', 'observed_at': '2027-01-20T12:00:00Z', 'posts': [
            {'id': 'syntheticpost1', 'status': 'sent', 'sentAt': '2027-01-19T08:00:00Z', 'channelId': 'synthetic1', 'text': 'x',
             'metrics': [{'type': 'reach', 'value': 90, 'unit': 'count'}, {'type': 'shares', 'value': 2, 'unit': 'count'}]}]}
        now = dt.datetime(2027, 1, 20, 13, tzinfo=dt.timezone.utc)
        readers.record(self.db, seen, {'allowed': {'instagram': 'synthetic1'}, 'denied': []}, now)
        report = self.build_at(now, [], capabilities={'post_metrics': True})
        self.assertEqual(validate(SCHEMA, report), [])
        self.assertEqual([(r['reach'], r['sends'], r['saves']) for r in report['post_metrics']], [(90, 2, None)])
        self.assertNotIn('post_metrics', self.build_at(now, [], capabilities={}))

    def test_the_forecast_and_an_old_reading_go_only_where_control_center_takes_them(self):
        served = {'forecast': True, 'reading_stale': True}
        for name in ('docs/NORTH_STAR.md', 'config/pause.json'):
            (self.root / name).parent.mkdir(exist_ok=True)
            (self.root / name).write_text((ROOT / name).read_text(encoding='utf-8'), encoding='utf-8')

        def number(observed, net, **capabilities):
            attribution.store(self.db, 'trailing_28d', {'start': '2026-12-21', 'end': '2027-01-18', 'timezone': 'Europe/London',
                                                        'organic': {'orders': 2, 'net_sales': net}}, observed)
            report = self.build_at(NOW, [], capabilities=capabilities)
            self.assertEqual(validate(SCHEMA, report), [])
            return report, report['objectives'][-1].get('forecast'), [h for h in report['holds'] if h['reason'] == 'reading_stale']

        old = (NOW - dt.timedelta(days=9)).isoformat()
        report, ahead, stale = number(old, 100.0, **served)
        self.assertEqual((report['schema_version'], ahead['happened'], ahead['reaches']), ('1.62.0', None, 'unknown'))
        self.assertEqual([(h['objective_key'], h['age_days']) for h in stale], [('organic_net_sales_usd', 9)])
        self.assertIn('paused', report['holds'][0]['reason'])  # the pause still leads; the old reading sits beside it
        report, ahead, stale = number(old, 100.0)
        self.assertEqual((ahead, stale, report['schema_version'] == '1.62.0'), (None, [], False))

        fresh = NOW.isoformat()
        for factor, value in {'posts': 10, 'views': 1000, 'us_share': .5, 'tap_rate': .01, 'conversion': .02, 'counted_share': 1}.items():
            forecast.record(self.db, {'factor': factor, 'value': value, 'as_of': fresh, 'source': 'synthetic'})
        report, ahead, stale = number(fresh, 100.0, **served)
        self.assertEqual((ahead['from'], ahead['to'], ahead['happened'], ahead['reaches'], stale), ('2026-12-21', '2027-01-17', 100.0, 'no', []))
        self.assertNotIn('$', ahead['basis'])
        self.assertEqual(ahead['inputs'][0]['needed'], math.ceil(ahead['needed'] / .2))
        forecast.record(self.db, {'factor': 'views', 'value': 10 ** 6, 'as_of': fresh, 'source': 'synthetic'})
        self.assertEqual(number(fresh, 100.0, **served)[1]['reaches'], 'yes')
        self.assertIsNone(number(fresh, -5.0, **served)[1])


class Paged:
    """Serves his decisions 100 a read, oldest first, as Control Center does."""
    def __init__(self, rows, held=False, directive=True):
        self.rows, self.reads, self.held, self.served = rows, 0, held, directive

    def decisions(self, since):
        self.reads += 1
        return [r for r in self.rows if r['decided_at'] > since][:100]

    def directive(self):
        return (HELD if self.held else DIRECTIVE) if self.served else None


class DecisionReadTests(LoopCase):
    def test_a_no_past_the_first_hundred_decisions_is_still_read(self):
        plan, go = self.day()
        filler = [{'proposal_id': f'x{n}', 'decision': 'done', 'decided_at': f'2027-01-19T10:{n // 60:02}:{n % 60:02}Z'} for n in range(250)]
        rows = [say(plan), say(go)] + filler + [say(go, 'declined', at='2027-01-20T14:00:00Z')]
        client = Paged(rows)
        self.assertEqual(len(control_center.decisions_paged(client, '2027-01-18T00:00:00Z')), len(rows))
        self.assertEqual(autonomy.rehearse(self.root, self.db, Paged(rows), self.publisher, SOON)['released'], 0)
        self.assertEqual(autonomy.rehearse(self.root, self.db, Paged(rows[:-1]), self.publisher, SOON)['released'], 2)

    def test_pages_that_never_end_and_an_unread_hold_stop_the_step(self):
        plan, go = self.day()
        stuck = Paged([{'proposal_id': f'x{n}', 'decision': 'done', 'decided_at': '2027-01-19T10:00:00Z'} for n in range(100)])
        self.assertIsNone(control_center.decisions_paged(stuck, '2027-01-18T00:00:00Z'))
        yes = [say(plan), say(go)]
        self.assertEqual(autonomy.rehearse(self.root, self.db, Paged(yes, directive=False), self.publisher, SOON)['stopped_by'], 'decisions_unread')
        self.assertEqual(autonomy.rehearse(self.root, self.db, Paged(yes, held=True), self.publisher, SOON)['stopped_by'], 'engine_held')
        self.assertEqual(self.publisher.calls, [])


for name in [n for n in dir(test_protocol.ReportTests) if n.startswith('test_') and n not in vars(DailyReportTests)]:
    setattr(DailyReportTests, name, None)  # proved in tests/test_protocol.py

if __name__ == '__main__':
    unittest.main()
