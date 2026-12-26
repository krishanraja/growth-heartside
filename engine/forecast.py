"""The weekly forecast: what the present route would bring in four weeks, against that week's step (GET-GOING, Step 11).

The sum is the one in docs/plans/2026-11-13-order-loop.md, "The model":

    counted organic dollars a week = posts x views x US share x link taps per view x stranger conversion
                                     x counted share x basket x Christmas factor

A factor nobody has read, or read more than FRESH_DAYS ago, is unknown, and one unknown factor makes the answer unknown:
never zero, never last month's figure. The Christmas factor is an assumption rather than a reading, so it is 1 until a
session records another. Nothing here posts, sends, spends or sets a target.
"""
import datetime as dt
import json
import math

from . import attribution, engine_state, ledger, readers

FRESH_DAYS = 7  # config/revenue-desk.json freshness_days; tests/test_forecast.py holds the two together
VERSION = '1.62.0'  # the protocol version that added the forecast field and the reading_stale hold
WEEKS = 4       # the North Star number is a trailing four weeks
FACTORS = {
    'posts': 'posts a week that end on the real product',
    'views': 'views per post',
    'us_share': 'share of views in the US',
    'tap_rate': 'link taps per view',
    'conversion': 'orders per visit',
    'counted_share': 'share of orders the engine can count',
    'basket': 'dollars per order',
    'season': 'Christmas factor',
}
SHARES = ('us_share', 'tap_rate', 'conversion', 'counted_share')


def when(value):
    stamp = dt.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=dt.timezone.utc)


def record(db, reading):
    """Keep one factor a person or a reader read: {factor, value, as_of, source}. Aggregates only."""
    if not isinstance(reading, dict) or set(reading) != {'factor', 'value', 'as_of', 'source'} or reading['factor'] not in FACTORS:
        raise ValueError(f'a forecast reading is factor, value, as_of and source, with the factor one of {tuple(FACTORS)}')
    value = reading['value']
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError('a factor is a number, zero or more; leave out what was not read')
    if reading['factor'] in SHARES and value > 1:
        raise ValueError(f"{reading['factor']} is a share between 0 and 1")
    if not isinstance(reading['source'], str) or not 3 <= len(reading['source'].strip()) <= 200 or '@' in reading['source']:
        raise ValueError('name where the factor was read, with no address of a person')
    db.execute('CREATE TABLE IF NOT EXISTS forecast_factors(factor TEXT, as_of TEXT, value REAL, source TEXT, PRIMARY KEY(factor, as_of))')
    with db:
        db.execute('INSERT OR REPLACE INTO forecast_factors VALUES(?,?,?,?)',
                   (reading['factor'], when(reading['as_of']).isoformat(), value, reading['source'].strip()))


def inputs(db, now):
    """The newest reading of each factor, from the records and from what the engine already reads for itself."""
    found = {}

    def offer(factor, value, as_of, source):
        if when(as_of) <= now and (factor not in found or when(as_of) > when(found[factor]['as_of'])):
            found[factor] = {'value': value, 'as_of': as_of, 'source': source}
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='forecast_factors'").fetchone():
        for r in db.execute('SELECT * FROM forecast_factors'):
            offer(r['factor'], r['value'], r['as_of'], r['source'])
    for factor, reading in readers.factors(db).items():
        offer(factor, *reading)
    sales = attribution.latest(db)
    if sales and sales['organic']['orders']:
        offer('basket', sales['organic']['net_sales'] / sales['organic']['orders'], sales['observed_at'], 'organic orders in the last 28 days')
    end = now.astimezone(engine_state.LONDON).date()
    month = ledger.summary(db, (end - dt.timedelta(days=28)).isoformat(), end.isoformat(), attribution.TIMEZONE)
    totals, days = month['totals'], month['covered_days']
    if totals.get('sessions') and 'orders' in totals and days['sessions'] == days['orders'] == month['days']:
        read = min((e['observed_at'] for m in ('sessions', 'orders') for e in month['evidence'][m]), key=when)
        offer('conversion', totals['orders'] / totals['sessions'], read, 'all shop orders per visit in the last 28 days')
    return found


def age(as_of, now):
    return (now - when(as_of)).days


def weekly(factors):
    return math.prod(factors[k] for k in FACTORS)


def forecast(found, now, star=None):
    """The answer, or what stands between the engine and one."""
    found = {'season': {'value': 1, 'as_of': now.isoformat(), 'source': 'no Christmas factor applied'}, **found}
    stale = [k for k in FACTORS if k in found and k != 'season' and age(found[k]['as_of'], now) > FRESH_DAYS]
    unread = [k for k in FACTORS if k not in found]
    due = (now + dt.timedelta(weeks=WEEKS)).date()
    step = next(((d.isoformat(), v) for d, v in reversed((star or {}).get('ladder') or []) if d <= due), None)
    out = {'read_at': now.isoformat(), 'four_weeks_usd': None, 'step': step, 'views_needed_per_post': None,
           'unread': unread, 'stale': {k: age(found[k]['as_of'], now) for k in stale}, 'factors': found}
    if not unread and not stale:
        values = {k: found[k]['value'] for k in FACTORS}
        out['four_weeks_usd'] = round(WEEKS * weekly(values), 2)
        per_view = WEEKS * weekly({**values, 'views': 1})
        if step and per_view:
            out['views_needed_per_post'] = math.ceil(step[1] / per_view)
    return out


def sales_age(db, now):
    """The line that leads the Sunday report when the North Star reading is missing or too old, or None."""
    sales = attribution.latest(db)
    if not sales:
        return 'Sales from organic posts have never been read here.'
    days = age(sales['observed_at'], now)
    return f'Sales from organic posts were last read {days} days ago, on {when(sales["observed_at"]):%Y-%m-%d}.' if days > FRESH_DAYS else None


def lines(out):
    if out['four_weeks_usd'] is None:
        said = ['Forecast: unknown.']
        if out['unread']:
            said.append('Not read: ' + '; '.join(FACTORS[k] for k in out['unread']) + '.')
        if out['stale']:
            said.append('Read too long ago: ' + '; '.join(f'{FACTORS[k]}, {n} days' for k, n in out['stale'].items()) + '.')
        return said
    said = [f"Forecast: four weeks at this pace would bring ${out['four_weeks_usd']:,.2f} from organic posts."]
    if out['step']:
        day, value = out['step']
        said.append(f'The step for {day} is ${value:,.0f}.')
        said.append(f"Reaching it at this pace needs {out['views_needed_per_post']:,} views per post; the last reading is {out['factors']['views']['value']:,.0f}."
                    if out['views_needed_per_post'] else 'No number of views reaches it while one of the other factors is zero.')
    said.append('Read from: ' + '; '.join(f"{FACTORS[k]} {out['factors'][k]['value']:,.4g} ({out['factors'][k]['source']})" for k in FACTORS) + '.')
    return said


def number(value):
    """A count as the report carries it: whole numbers as int, because Control Center hashes 1 where Python writes 1.0."""
    return None if value is None else int(value) if float(value).is_integer() else round(value, 2)


def objective(db, now, star):
    """The same answer in the protocol's shape for organic_net_sales_usd (1.62.0, features.forecast), or None before the ladder
    starts and in four weeks whose refunds outweigh the sales, which the field cannot carry.

    It speaks about the four weeks the newest sales reading covers and this week's step, both in the objective's own unit.
    One number missing or too old is null and the answer unknown. The words carry no amount of money: this repository is public."""
    today = now.astimezone(engine_state.LONDON).date()
    needed = next((v for d, v in reversed((star or {}).get('ladder') or []) if d <= today), None)
    if needed is None:
        return None
    sales, found = attribution.latest(db), inputs(db, now)
    if sales and sales['organic']['net_sales'] < 0:
        return None
    fresh = bool(sales) and age(sales['observed_at'], now) <= FRESH_DAYS
    end = dt.date.fromisoformat(sales['end']) if fresh else today
    out = forecast(found, now)
    value = lambda k: out['factors'][k]['value']
    said = {'from': (end - dt.timedelta(weeks=WEEKS)).isoformat(), 'to': (end - dt.timedelta(days=1)).isoformat(), 'needed': number(needed),
            'happened': number(sales['organic']['net_sales']) if fresh else None}
    if out['four_weeks_usd'] is None or not fresh:
        gaps = [] if fresh else ['Sales from organic posts have ' + ('not been read for more than a week.' if sales else 'never been read here.')]
        for keys, words in ((out['unread'], 'Not read yet: '), (out['stale'], 'Read too long ago: ')):
            if keys:
                gaps.append(words + '; '.join(FACTORS[k] for k in keys) + '.')
        views = value('views') if 'views' in out['factors'] and 'views' not in out['stale'] else None
        return {**said, 'reaches': 'unknown', 'basis': ' '.join(gaps)[:1000], 'inputs': [{'measure': FACTORS['views'], 'needed': None, 'happened': number(views)}]}
    views = WEEKS * value('posts') * value('views')
    taps = views * value('us_share') * value('tap_rate')
    basis = (f"{value('posts'):,.4g} posts a week at {value('views'):,.4g} views each is {views:,.0f} views in four weeks. That is about {taps:,.1f} "
             f"visits from the US and {taps * value('conversion') * value('counted_share'):,.2f} orders the engine can count. "
             'Dollars per order are in the sum and left out of this line, which is public.')
    per_view = WEEKS * weekly({**{k: value(k) for k in FACTORS}, 'views': 1})
    said.update(reaches='yes' if out['four_weeks_usd'] >= needed else 'no', basis=basis)
    if per_view:
        said['inputs'] = [{'measure': FACTORS['views'], 'needed': math.ceil(needed / per_view), 'happened': number(value('views'))}]
    return said


def holds(db, now, coded=False):
    """One hold for every reading gone too old. A factor nobody ever read is a gap the Sunday report names, not a hold.

    `coded` is features.reading_stale (1.62.0): the sales reading then has its own hold, which names the objective and its
    age in days, or null when it was never read."""
    old = [f'{FACTORS[k]}, {n} days' for k, n in forecast(inputs(db, now), now)['stale'].items()]
    sales, line, own = attribution.latest(db), sales_age(db, now), []
    if coded and line:
        own = [{'reason': 'reading_stale', 'objective_key': engine_state.NORTH_STAR_OBJECTIVE,
                'age_days': age(sales['observed_at'], now) if sales else None, 'detail': f'{line} A reading counts for {FRESH_DAYS} days.'}]
    if coded or not sales:
        line = None
    if not old and not line:
        return own
    return own + [{'reason': 'A reading is too old to forecast from',
             'detail': ' '.join(filter(None, [line, 'Read too long ago: ' + '; '.join(old) + '.' if old else None,
                                              f'A reading counts for {FRESH_DAYS} days.']))[:1000]}]
