"""The Order Loop's test cards, read from what is on record (docs/plans/2026-11-13-order-loop.md, "Test cards").

Each card answers open, stop, go, or unread with what is missing. The bars are the plan's own; only Krish changes them.
The plan names T0 to T10 but never wrote a T5, so there is none here. A card proposes nothing and starts nothing.
"""
import datetime as dt
import json
import math

from . import attribution, engine_state, ledger, readers
from factory import loop

FRESH_DAYS = 7  # as engine/forecast.py
# What a person or a session may record by hand for the cards nothing here can read: counts and shares, never a person.
FACTS = {'us_share_instagram': 1, 'us_share_tiktok': 1, 'us_share_facebook': 1, 'tiktok_code_orders': None, 'tiktok_direct_orders': None,
         'daily_views_change': None, 'panel_agreement': 1, 'panel_items': None, 'song_ratio': None, 'pinterest_rate': None, 'facebook_rate': None}
TILL = {'schema', 'observed_at', 'accepting_payments', 'test_mode', 'paid_checkouts_7d'}


def setup(db):
    db.execute('CREATE TABLE IF NOT EXISTS card_facts(name TEXT, as_of TEXT, value REAL, source TEXT, PRIMARY KEY(name, as_of))')
    db.commit()


def _keep(db, facts, as_of, source, now=None):
    at = readers.instant(as_of)
    if at > (now or dt.datetime.now(dt.timezone.utc)) + dt.timedelta(minutes=5):
        raise ValueError('a reading cannot be from the future')
    setup(db)
    with db:
        for name, value in facts.items():
            db.execute('INSERT OR REPLACE INTO card_facts VALUES(?,?,?,?)', (name, at.isoformat(), value, source))


def record(db, fact, now=None):
    """One hand-read number: {name, value, as_of, source}."""
    if not isinstance(fact, dict) or set(fact) != {'name', 'value', 'as_of', 'source'} or fact['name'] not in FACTS:
        raise ValueError(f'a card reading is name, value, as_of and source, with the name one of {tuple(FACTS)}')
    value, most = fact['value'], FACTS[fact['name']]
    low = -1 if fact['name'] == 'daily_views_change' else 0
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < low or (most and value > most):
        raise ValueError(f"{fact['name']} is out of range; leave out what was not read")
    if not isinstance(fact['source'], str) or not 3 <= len(fact['source'].strip()) <= 200 or '@' in fact['source']:
        raise ValueError('name where it was read, with no address of a person')
    _keep(db, {fact['name']: value}, fact['as_of'], fact['source'].strip(), now)


def record_till(db, doc, now=None):
    """The shop session's payments readback (docs/briefs/2026-12-26-shop-follow-through.md, 5a). A field left out stays unknown."""
    if not isinstance(doc, dict) or doc.get('schema') != 'till-readback/1' or 'observed_at' not in doc or set(doc) - TILL:
        raise ValueError('a till readback is schema till-readback/1, observed_at and only the counted fields the brief names')
    facts = {k: doc[k] for k in ('accepting_payments', 'test_mode', 'paid_checkouts_7d') if k in doc}
    count = facts.get('paid_checkouts_7d', 0)
    if not facts or not all(isinstance(facts.get(k, True), bool) for k in ('accepting_payments', 'test_mode')) \
            or isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError('accepting_payments and test_mode are true or false, and paid_checkouts_7d is a whole number')
    _keep(db, {'till_' + k: int(v) for k, v in facts.items()}, doc['observed_at'], 'the shop session\'s till readback', now)


def upper_bound(orders, sessions):
    """The highest order rate still believable at 95%, from this many orders in this many sessions (exact, one-sided)."""
    if orders >= sessions:
        return 1.0
    low, high = 0.0, 1.0
    for _ in range(60):
        p = (low + high) / 2
        chance = sum(math.comb(sessions, k) * p ** k * (1 - p) ** (sessions - k) for k in range(orders + 1))
        low, high = (p, high) if chance > .05 else (low, p)
    return high


def _facts(db, now):
    setup(db)
    out = {}
    for r in db.execute('SELECT * FROM card_facts ORDER BY as_of'):
        if now - dt.timedelta(days=FRESH_DAYS + 1) < readers.instant(r['as_of']) <= now:
            out[r['name']] = r['value']
    return out


def _t0(f, db, now):
    on, test, paid = (f.get('till_' + k) for k in ('accepting_payments', 'test_mode', 'paid_checkouts_7d'))
    if on == 0 or test == 1:
        return 'stop', 'The shop is not taking real payments, so nothing scales.'
    if on is None or test is None or paid is None:
        return 'unread', 'Needs the shop session\'s till readback from the last 7 days.'
    return ('go', f'{paid:.0f} real paid checkout(s) in 7 days.') if paid else ('open', 'Payments are on, and no real card has gone through in 7 days.')


def _t1(f, db, now):
    placed = [p for p in readers.placements(db) if p['lane'] == 'buy' and now - dt.timedelta(days=14) <= readers.instant(p['posted_at']) <= now]
    if not placed:
        return 'unread', 'No post with a counted route was read in the last 14 days.'
    if any(w['lane'] == 'buy' for w in readers.week(db, now)['winners']):
        return 'go', 'A buy post won and its next two versions held up: 70 in 100 on winners, 20 on variations, 10 on new.'
    if len(placed) < 40:
        return 'open', f'{len(placed)} of 40 posts so far.'
    at24, _ = loop.latest(readers.readings(db), 24)
    middle, weak, judged = loop.medians(placed, {24: at24}, now), 0, 0
    for platform in loop.PLATFORMS:
        base = middle.get((platform, 'buy'))
        seen = [loop.signal(platform, at24[key]['counts'], 'buy') for p in placed if (key := (p['post_id'], platform)) in at24 and p['platform'] == platform]
        seen = [s for s in seen if s is not None]
        if base and seen:
            judged += 1
            weak += max(seen) < loop.REPLICATE * base
    if weak >= 2:
        return 'stop', 'No post reached one and a half times the middle one on two platforms: 80 in 100 go to new ideas.'
    return ('open', 'Enough posts, and no clear answer yet.') if judged >= 2 else ('unread', 'Too few platforms show the numbers this card compares.')


def _t2(f, db, now):
    share = {p: f['us_share_' + p] for p in loop.PLATFORMS if 'us_share_' + p in f}
    low = [p for p in share if share[p] < .5]
    if low:
        return 'go', 'Under half the audience is in the US on ' + ' and '.join(low) + ': at most 3 posts a day there.' + (
            ' TikTok is under 30 in 100, so it leaves the number\'s plan.' if share.get('tiktok', 1) < .3 else '')
    if len(share) < len(loop.PLATFORMS):
        return 'unread', 'Needs the audience by country on ' + ', '.join(p for p in loop.PLATFORMS if p not in share) + '.'
    return ('stop', 'At least 60 in 100 are in the US everywhere, so this card closes.') if min(share.values()) >= .6 else ('open', 'Between half and 60 in 100 are in the US.')


def _t3(f, db, now):
    coded, direct = f.get('tiktok_code_orders'), f.get('tiktok_direct_orders')
    if coded:
        return 'go', 'A code brought an order from TikTok: put a code on every selling post.'
    if coded is None or direct is None:
        return 'unread', 'Needs 14 days of code orders, and of direct orders on TikTok days.'
    return ('stop', 'Direct orders came on TikTok days and none used a code: ask for a shorter way to the shop.') if direct >= 3 else ('open', 'No code order, and too few direct orders to judge.')


def _t4(f, db, now):
    end = now.astimezone(engine_state.LONDON).date()
    month = ledger.summary(db, (end - dt.timedelta(days=28)).isoformat(), end.isoformat(), attribution.TIMEZONE)
    sessions, orders = (month['totals'].get(k) for k in ('sessions', 'orders'))
    if not sessions or orders is None or month['covered_days']['sessions'] != month['covered_days']['orders']:
        return 'unread', 'Needs visits and orders for the same days of the last 28.'
    most = upper_bound(orders, sessions)
    said = f'{orders} order(s) in {sessions} visits, so at most {most:.2%} of visitors buy.'
    if sessions >= 300 and most < .01:
        return 'stop', said + ' No request for more posts.'
    return ('go', said) if orders >= 3 and orders / sessions >= .01 else ('open', said)


def _t6(f, db, now):
    change = f.get('daily_views_change')
    if change is None:
        return 'unread', 'Starts only when Krish approves more posts a day.'
    return ('stop', 'The middle post lost half its views or more.') if change <= -.5 else ('go', 'Views held within a quarter: propose the next step.') if change >= -.25 else ('open', 'Views fell between a quarter and a half.')


def _t7(f, db, now):
    agree, items = f.get('panel_agreement'), f.get('panel_items')
    if agree is None or items is None or items < 20:
        return 'unread', 'Needs the judge scored against 20 of Krish\'s answers.'
    return ('stop', 'The judge disagrees with Krish too often.') if agree < .7 else ('go', 'The judge agrees with Krish: check one in ten.') if agree >= .85 else ('open', 'Agreement is between 70 and 85 in 100.')


def _t8(f, db, now):
    return 'closed', 'Its date, 8 December 2026, passed with no reading on record.'


def _t9(f, db, now):
    ratio = f.get('song_ratio')
    if ratio is None:
        return 'unread', 'Needs the same post with and without a phone song.'
    return ('stop', 'Songs go on winners only.') if ratio < 1.5 else ('go', 'Up to three song posts a day.') if ratio >= 2 else ('open', 'Better, and not yet twice as good.')


def _t10(f, db, now):
    pin, fb = f.get('pinterest_rate'), f.get('facebook_rate')
    if pin is None or fb is None:
        return 'unread', 'Needs both clicks per 1,000 reached, on Pinterest and on Facebook.'
    return ('go', 'Pinterest does at least as well as Facebook.') if pin >= fb else ('stop', 'Pinterest does worse than Facebook.')


CARDS = (('T0', 'Does the till take money?', _t0), ('T1', 'Do selling posts get a response?', _t1), ('T2', 'Is the audience in the US?', _t2),
         ('T3', 'Do codes count TikTok sales?', _t3), ('T4', 'Do strangers buy?', _t4), ('T6', 'Do more posts a day cost views?', _t6),
         ('T7', 'Does the judge agree with Krish?', _t7), ('T8', 'Does a late gift sell?', _t8), ('T9', 'Do phone songs help?', _t9),
         ('T10', 'Is Pinterest worth posting on?', _t10))


def read(db, now):
    facts = _facts(db, now)
    return [dict(zip(('card', 'question', 'answer', 'why'), (cid, question, *judge(facts, db, now)))) for cid, question, judge in CARDS]


def lines(cards):
    return [f"{c['card']}. {c['question']} {c['answer'].capitalize()}. {c['why']}" for c in cards]
