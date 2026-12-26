"""The weekly forecast (engine/forecast.py). Synthetic readings, apart from the rates printed in the 13 November plan."""
from contextlib import closing
import datetime as dt
import json
from pathlib import Path
import tempfile
import unittest

import growth
from engine import attribution, engine_state, forecast, ledger, operations

ROOT = Path(__file__).resolve().parent.parent
NOW = dt.datetime(2027, 1, 24, 12, tzinfo=dt.timezone.utc)
STAR = {'ladder': [(dt.date(2027, 1, 18), 1976.0), (dt.date(2027, 2, 15), 9016.0), (dt.date(2027, 2, 22), 12387.0)]}
# The two sets of rates docs/plans/2026-11-13-order-loop.md prints beside its table. It records no posts a week, US share,
# counted share or Christmas factor, so its table itself cannot be reproduced; ONE stands in for each of them.
BASE = {'tap_rate': .0033, 'conversion': .01, 'basket': 45}
BREAKOUT = {'tap_rate': .01, 'conversion': .02, 'basket': 85}
ONE = {k: 1 for k in forecast.FACTORS}


def readings(at='2027-01-23T12:00:00Z', **values):
    values = {'posts': 10, 'views': 1000, 'us_share': .5, 'tap_rate': .01, 'conversion': .02, 'counted_share': .8, 'basket': 50, **values}
    return {k: {'value': v, 'as_of': at, 'source': 'synthetic'} for k, v in values.items() if v is not None}


class ForecastTests(unittest.TestCase):
    def test_the_13_november_rates_give_the_plans_worth_of_a_view(self):
        self.assertAlmostEqual(1000 * forecast.weekly({**ONE, **BASE}), 1.485)
        self.assertAlmostEqual(1000 * forecast.weekly({**ONE, **BREAKOUT}), 17.0)
        # "Today's upper bound is about $0.50 a week", at its 56 views a post: six posts a week, every share at its ceiling.
        self.assertAlmostEqual(forecast.weekly({**ONE, **BASE, 'posts': 6, 'views': 56}), 0.50, places=2)
        plan = (ROOT / 'docs/plans/2026-11-13-order-loop.md').read_text(encoding='utf-8')
        for printed in ('tap rate 0.33%, conversion 1%, $45', '(1%, 2%, $85)', 'about $0.50 a week', "today's average is 56"):
            self.assertIn(printed, plan)

    def test_a_full_set_answers_against_the_step_four_weeks_on(self):
        out = forecast.forecast(readings(), NOW, STAR)
        self.assertEqual((out['four_weeks_usd'], out['step']), (160.0, ('2027-02-15', 9016.0)))
        self.assertEqual(out['views_needed_per_post'], 56350)
        self.assertIn('56,350 views per post', ' '.join(forecast.lines(out)))

    def test_one_unread_or_eight_day_old_factor_makes_the_answer_unknown(self):
        for name in readings():
            out = forecast.forecast(readings(**{name: None}), NOW, STAR)
            self.assertEqual((out['four_weeks_usd'], out['unread']), (None, [name]))
        old = readings(); old['views']['as_of'] = '2027-01-16T12:00:00Z'
        out = forecast.forecast(old, NOW, STAR)
        self.assertEqual((out['four_weeks_usd'], out['stale']), (None, {'views': 8}))
        self.assertEqual(forecast.lines(out), ['Forecast: unknown.', 'Read too long ago: views per post, 8 days.'])
        old['views']['as_of'] = '2027-01-17T12:00:00Z'
        self.assertIsNotNone(forecast.forecast(old, NOW, STAR)['four_weeks_usd'])
        self.assertEqual(json.loads((ROOT / 'config/revenue-desk.json').read_text())['freshness_days'], forecast.FRESH_DAYS)

    def test_a_reading_of_zero_is_a_reading(self):
        out = forecast.forecast(readings(conversion=0), NOW, STAR)
        self.assertEqual((out['four_weeks_usd'], out['views_needed_per_post']), (0, None))
        self.assertIn('No number of views', ' '.join(forecast.lines(out)))


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.db = ledger.connect(Path(self.tmp.name) / 'local/engine.sqlite3'); self.addCleanup(self.db.close)

    def sales(self, observed, orders=0, net=0.0):
        attribution.store(self.db, 'trailing_28d', {'start': '2026-12-26', 'end': '2027-01-23', 'timezone': 'Europe/London',
                                                    'organic': {'orders': orders, 'net_sales': net}}, observed)

    def test_an_empty_ledger_knows_nothing_and_holds_nothing(self):
        out = forecast.forecast(forecast.inputs(self.db, NOW), NOW)
        self.assertEqual(out['unread'], [k for k in forecast.FACTORS if k != 'season'])
        self.assertEqual((forecast.holds(self.db, NOW), forecast.sales_age(self.db, NOW)), ([], 'Sales from organic posts have never been read here.'))

    def test_the_engine_reads_what_it_already_holds(self):
        self.sales('2027-01-24T06:00:00+00:00', 2, 118.0)
        ledger.import_report(self.db, {'platform': 'shopify', 'scope': 'store', 'source': 'synthetic', 'currency': 'USD', 'observed_at': '2027-01-24T06:00:00+00:00',
                                       'period': {'start': '2026-12-27', 'end': '2027-01-24', 'timezone': 'Europe/London'}, 'values': {'sessions': 400, 'orders': 2}})
        found = forecast.inputs(self.db, NOW)
        self.assertEqual((found['basket']['value'], found['conversion']['value']), (59.0, .005))

    def test_an_eight_day_old_sales_reading_leads_and_holds(self):
        self.sales('2027-01-16T12:00:00+00:00')
        self.assertEqual(forecast.sales_age(self.db, NOW), 'Sales from organic posts were last read 8 days ago, on 2027-01-16.')
        self.assertIn('8 days ago', forecast.holds(self.db, NOW)[0]['detail'])
        self.sales('2027-01-17T12:00:00+00:00')
        self.assertEqual((forecast.sales_age(self.db, NOW), forecast.holds(self.db, NOW)), (None, []))

    def test_a_never_read_number_has_a_hold_with_no_age_once_control_center_takes_one(self):
        hold, = forecast.holds(self.db, NOW, coded=True)
        self.assertEqual((hold['reason'], hold['objective_key'], hold['age_days']), ('reading_stale', 'organic_net_sales_usd', None))

    def test_a_reading_arrives_as_an_operator_event_and_a_guess_does_not(self):
        reading = {'factor': 'us_share', 'value': .4, 'as_of': '2027-01-23T12:00:00Z', 'source': 'Instagram audience page'}
        operations.apply(self.tmp.name, self.db, [{'event_id': 'us-1', 'type': 'forecast', 'reading': reading}])
        self.assertEqual(forecast.inputs(self.db, NOW)['us_share']['value'], .4)
        for bad in ({'value': 40}, {'value': None}, {'value': True}, {'factor': 'luck'}, {'source': 'a@example.com'}, {'as_of': 'yesterday'}):
            with self.assertRaises(ValueError, msg=str(bad)):
                forecast.record(self.db, {**reading, **bad})

    def test_the_sunday_pack_carries_it_and_passes_the_copy_check(self):
        text = '\n'.join(forecast.lines(forecast.forecast(readings(), NOW, engine_state.north_star(ROOT))))
        item = {'platform': 'other', 'target_name': 'Forecast', 'why': 'The sum of 13 November on this week\'s readings.', 'text': text}
        pack = {'pack_date': '2027-01-24', 'venture': 'heartside', 'kind': 'report', 'heartside_sha': 'a' * 40, 'headline': 'Synthetic', 'items': [item]}
        self.assertEqual(growth.check_pack(pack, [], state={}), [])
        runner = (ROOT / 'engine/runner.py').read_text()
        self.assertIn("write_json(out / 'forecast.json'", runner)
        self.assertLess(runner.index('forecast.sales_age'), runner.index('pause.headline('))  # the pause is said first


if __name__ == '__main__':
    unittest.main()
