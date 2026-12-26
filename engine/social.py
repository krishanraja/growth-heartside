"""Social operating history: engagement tests and the first-follower monitor.

Krish, 2026-11-09, on the engagement desk's handover: "We need to upgrade the Growth-Heartside engine to ensure
it learns from the attached Markdown file". The handover asked for continuity inside the existing engine, not a
parallel system. So these records arrive through the existing operator-event import (`growth.py events import`,
type `social`), get the same receipts and replay protection (operations.py), live in local/engine.sqlite3 beside
the creative ledger, and travel in the existing checkpoint (state_store.py). The radar and report jobs read them
back, and `growth.py social status` prints what is outstanding, who owns it and what not to do.

Records are append-only. A correction is a new record naming the one it corrects in `supersedes`; nothing is
rewritten. A failed observation is kept as `unavailable` and never replaces the last successful count.

Only public brand facts belong here: brand-authored text, public brand post URLs and aggregate counts. No
commenter, follower or customer identity, ever (AGENTS.md rule 6).
"""
import datetime as dt
import hashlib
import json
import re

CHANNELS = ('instagram', 'facebook', 'tiktok', 'pinterest')
HOSTS = {'instagram': ('instagram.com',), 'facebook': ('facebook.com',), 'tiktok': ('tiktok.com',),
         'pinterest': ('pinterest.com', 'pinterest.co.uk')}
# The handover's lifecycle (Krish's engagement desk, 7 to 9 Nov 2026): proposed, approved, handed off,
# live verified, measuring, evaluated. held and cancelled stop a test without deleting it.
STAGES = ('proposed', 'approved', 'handed_off', 'live_verified', 'evaluated', 'held', 'cancelled')
OWNERS = ('krish', 'engagement', 'publishing', 'production', 'audience', 'engine')
MONITOR = ('watching', 'delivered', 'retired')
WINDOW_HOURS = 48
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
FIELDS = {
    'engagement': {'kind', 'test_id', 'stage', 'channel', 'at', 'at_precision', 'source', 'target_url', 'text', 'approval',
                   'interaction', 'viewer_route', 'decision_rule', 'evidence', 'next_action', 'owner',
                   'outcome', 'supersedes'},
    'follower_check': {'kind', 'channel', 'at', 'at_precision', 'status', 'count', 'source', 'evidence', 'supersedes'},
    'monitor': {'kind', 'channel', 'state', 'at', 'at_precision', 'source', 'evidence', 'supersedes'},
    # Codex's go-live check of one approved Schedule row (Ruling, Krish, 2026-11-15): the live post read back for its
    # cover or thumbnail, its caption and its call to action against the approved row. Claude writes the Sheet.
    'post_check': {'kind', 'channel', 'at', 'at_precision', 'source', 'post_url', 'creative_id', 'schedule_row',
                   'status', 'cover_ok', 'caption_ok', 'cta_ok', 'evidence', 'supersedes'},
    # One paid boost's results, read by Codex in Krish's signed-in Ads Manager or TikTok Ads Manager (no API reaches
    # them). Aggregates only, never an audience member. Paid never counts toward the organic North Star.
    'boost': {'kind', 'channel', 'at', 'at_precision', 'source', 'post_url', 'creative_id', 'platform', 'window_start',
              'window_end', 'status', 'spend_usd', 'results', 'organic_before', 'evidence', 'supersedes',
              # Read with the results so the boost audit (engine/ad_audit.py) can check them: the campaign objective,
              # the Shop now button's website URL, and the review board item or Krish's words that approved it.
              'objective', 'destination_url', 'approval',
              # Meta's learning phase as Ads Manager shows it, and why when the campaign never left it (HS-M06).
              'learning_phase', 'learning_reason'},
    # Whether Meta can be believed about the shop: one reading of Events Manager, signed in as Krish (HS-M01 to HS-M05).
    # Yes or no, and Meta's own word for the match. Never an account, pixel or person's identifier.
    'measurement': {'kind', 'channel', 'at', 'at_precision', 'source', 'status', 'evidence', 'supersedes',
                    'pixel_receiving', 'server_events', 'deduplicated', 'match_quality', 'domain_verified'},
}
REQUIRED = {'engagement': {'kind', 'test_id', 'stage', 'channel', 'at', 'source'},
            'follower_check': {'kind', 'channel', 'at', 'status', 'source'},
            'monitor': {'kind', 'channel', 'state', 'at', 'source'},
            'post_check': {'kind', 'channel', 'at', 'source', 'post_url', 'status', 'evidence'},
            'boost': {'kind', 'channel', 'at', 'source', 'post_url', 'platform', 'window_start', 'window_end', 'status', 'evidence'},
            'measurement': {'kind', 'channel', 'at', 'source', 'status', 'evidence'}}
CHECK_STATUS = ('verified', 'mismatch', 'unavailable')
BOOST_PLATFORMS = ('meta', 'tiktok')
BOOST_OBJECTIVES = ('landing_page_views', 'link_clicks', 'engagement', 'reach', 'video_views', 'sales', 'boost_button', 'other')
BOOST_RESULTS = ('impressions', 'reach', 'video_views_3s', 'thruplays', 'link_clicks', 'landing_page_views',
                 'add_to_cart', 'checkouts', 'purchases', 'purchases_click', 'purchases_view', 'purchase_value_usd',
                 'follows', 'shares', 'saves')
LEARNING = ('left', 'learning', 'learning_limited')
MATCH_QUALITY = ('poor', 'ok', 'good', 'great')
MEASURED = ('pixel_receiving', 'server_events', 'deduplicated', 'domain_verified')


def setup(db):
    db.execute('CREATE TABLE IF NOT EXISTS social_events(event_id TEXT PRIMARY KEY, kind TEXT NOT NULL, '
               'subject TEXT NOT NULL, at TEXT NOT NULL, recorded_at TEXT NOT NULL, body TEXT NOT NULL)')


def when(value):
    try:
        stamp = dt.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except ValueError:
        raise ValueError(f'not an ISO time: {value}')
    if stamp.tzinfo is None:
        raise ValueError(f'a time needs its zone, in UTC: {value}')
    return stamp.astimezone(dt.timezone.utc)


def text_sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def validate(record):
    if not isinstance(record, dict) or record.get('kind') not in FIELDS:
        raise ValueError('a social record is an engagement, follower_check, monitor, post_check, boost or measurement record')
    kind = record['kind']
    if not REQUIRED[kind] <= set(record) or not set(record) <= FIELDS[kind]:
        raise ValueError(f'{kind} uses the exact allowlisted fields: {sorted(FIELDS[kind])}')
    if record['channel'] not in CHANNELS:
        raise ValueError(f'channel must be one of {CHANNELS}')
    when(record['at'])
    if record.get('at_precision') not in (None, 'minute', 'day'):
        raise ValueError('at_precision is minute or day; a day-precision time is the date at 00:00 UTC, never a guessed hour')
    flat = json.dumps(record, ensure_ascii=False)
    if EMAIL.search(flat) or len(flat) > 6000:
        raise ValueError('social records hold public brand facts only: no email address, no long transcript')
    if kind == 'engagement':
        if record['stage'] not in STAGES:
            raise ValueError(f'stage must be one of {STAGES}')
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]{2,63}', record['test_id']):
            raise ValueError('test_id is lowercase words joined by hyphens')
        if record.get('owner') not in (None, *OWNERS):
            raise ValueError(f'owner must be one of {OWNERS}')
        url = record.get('target_url')
        if url is not None and not (url.startswith('https://') and any(h in url.split('/')[2] for h in HOSTS[record['channel']])):
            raise ValueError('target_url is the public brand post on the named channel')
        if record['stage'] in ('approved', 'handed_off') and not record.get('text'):
            raise ValueError('an approved or handed-off test carries its exact text')
        if record['stage'] == 'approved' and not record.get('approval'):
            raise ValueError("an approval carries Krish's exact words and their scope")
        if record['stage'] in ('live_verified', 'evaluated') and not record.get('evidence'):
            raise ValueError('live and evaluated stages carry the evidence that verified them')
    elif kind == 'follower_check':
        if record['status'] not in ('counted', 'unavailable'):
            raise ValueError('a follower check is counted or unavailable; unavailable is never zero')
        if record['status'] == 'counted' and not (isinstance(record.get('count'), int) and record['count'] >= 0):
            raise ValueError('a counted follower check carries a whole count')
        if record['status'] == 'unavailable' and 'count' in record:
            raise ValueError('an unavailable check carries no count')
    elif kind == 'measurement':
        seen = [k for k in (*MEASURED, 'match_quality') if k in record]
        if record['channel'] not in ('facebook', 'instagram'):
            raise ValueError('a measurement reading is of Meta: channel facebook or instagram')
        if record['status'] not in ('counted', 'unavailable') or (record['status'] == 'counted') != bool(seen):
            raise ValueError('a counted measurement carries what Events Manager showed; an unavailable one carries nothing')
        if any(not isinstance(record[k], bool) for k in MEASURED if k in record):
            raise ValueError(f'{MEASURED} are true or false; leave out what was not shown')
        if record.get('match_quality') not in (None, *MATCH_QUALITY):
            raise ValueError(f"match_quality is Meta's own word: one of {MATCH_QUALITY}")
        if re.search(r'\d{9,}', flat):
            raise ValueError('a measurement holds no account, pixel or event identifier')
    elif kind in ('post_check', 'boost'):
        url = record['post_url']
        if not (url.startswith('https://') and any(h in url.split('/')[2] for h in HOSTS[record['channel']])):
            raise ValueError('post_url is the public brand post on the named channel')
        if kind == 'post_check':
            if record['status'] not in CHECK_STATUS:
                raise ValueError(f'a post check is one of {CHECK_STATUS}')
            flags = [record.get(k) for k in ('cover_ok', 'caption_ok', 'cta_ok')]
            if record['status'] == 'verified' and flags != [True, True, True]:
                raise ValueError('verified means the cover, the caption and the call to action each matched the approved row')
            if record['status'] == 'mismatch' and all(f is True for f in flags):
                raise ValueError('a mismatch names which of cover_ok, caption_ok or cta_ok failed')
        else:
            if record['platform'] not in BOOST_PLATFORMS:
                raise ValueError(f'platform must be one of {BOOST_PLATFORMS}')
            if when(record['window_end']) < when(record['window_start']):
                raise ValueError('a boost window ends after it starts')
            if record.get('objective') not in (None, *BOOST_OBJECTIVES):
                raise ValueError(f'objective is one of {BOOST_OBJECTIVES}')
            dest = record.get('destination_url')
            if dest is not None and not (isinstance(dest, str) and dest.startswith('https://') and len(dest) <= 500):
                raise ValueError('destination_url is the https link the boost sent people to, as Ads Manager shows it')
            approval = record.get('approval')
            if approval is not None and not (isinstance(approval, dict) and isinstance(approval.get('words'), str) and approval['words'].strip()):
                raise ValueError("approval is shaped like an engagement test's: Krish's exact words, by, date, where and scope")
            if record.get('learning_phase') not in (None, *LEARNING):
                raise ValueError(f'learning_phase is one of {LEARNING}, as Ads Manager shows it')
            if record['status'] not in ('counted', 'unavailable'):
                raise ValueError('a boost reading is counted or unavailable; unavailable is never zero')
            if record['status'] == 'counted':
                spend, results = record.get('spend_usd'), record.get('results')
                if not isinstance(spend, (int, float)) or spend < 0 or not isinstance(results, dict) or not results:
                    raise ValueError('a counted boost carries spend_usd and the results Ads Manager showed')
                for k, v in results.items():
                    if k not in BOOST_RESULTS or not isinstance(v, (int, float)) or v < 0:
                        raise ValueError(f'boost results are non-negative numbers named from {BOOST_RESULTS}')
            elif 'spend_usd' in record or 'results' in record:
                raise ValueError('an unavailable boost reading carries no numbers')
    elif record['state'] not in MONITOR:
        raise ValueError(f'monitor state must be one of {MONITOR}')
    return record


def clicked_purchases(results):
    """Sales after a click. Meta also claims sales from people who only saw the advert; those are never buying intent."""
    return results.get('purchases_click', results.get('purchases')) or 0


def boost_verdict(boost):
    """What a boost bought, from its own results. Interest is shown by buying intent (add to cart, checkout,
    purchase), never by paid reach: a boost that bought landing visits and no cart is reach without interest."""
    if boost.get('status') != 'counted':
        return {'verdict': 'unmeasured', 'why': 'no reading from Ads Manager yet; Codex reads it in Krish\'s browser'}
    r, spend = boost['results'], boost['spend_usd']
    visits = r.get('landing_page_views') or r.get('link_clicks') or 0
    intent = (r.get('add_to_cart') or 0) + (r.get('checkouts') or 0) + clicked_purchases(r)
    out = {'spend_usd': spend, 'visits': visits, 'intent_actions': intent,
           'cost_per_visit_usd': round(spend / visits, 2) if visits else None}
    if intent:
        out.update(verdict='worth_testing_again', why=f'{intent} buying action(s) from {visits} paid visit(s)')
    elif visits >= 50:
        out.update(verdict='reach_without_interest', why=f'{visits} paid visits and no add to cart, checkout or purchase')
    else:
        out.update(verdict='inconclusive', why=f'only {visits} paid visit(s): too few to judge')
    return out


def record(db, event_id, body, recorded_at):
    """Store one validated record. Exact approved text can never change under the same test."""
    setup(db)
    body = validate(body)
    subject = body.get('test_id') or body.get('post_url') or body['channel']
    if body['kind'] == 'engagement' and body.get('text'):
        for row in db.execute("SELECT body FROM social_events WHERE kind='engagement' AND subject=?", (subject,)):
            earlier = json.loads(row['body'])
            if earlier.get('text') and earlier['stage'] in ('approved', 'handed_off', 'live_verified') and earlier['text'] != body['text']:
                raise ValueError(f'{subject}: the approved text cannot change; a new wording is a new test')
    with db:
        db.execute('INSERT INTO social_events VALUES(?,?,?,?,?,?)',
                   (event_id, body['kind'], subject, when(body['at']).isoformat(), recorded_at, json.dumps(body, ensure_ascii=False, sort_keys=True)))


def rows(db, kind):
    setup(db)
    found = [dict(json.loads(r['body']), event_id=r['event_id']) for r in
             db.execute('SELECT event_id, body FROM social_events WHERE kind=? ORDER BY at, rowid', (kind,))]
    gone = {r['supersedes'] for r in found if r.get('supersedes')}
    return [r for r in found if r['event_id'] not in gone]


def status(db, now=None):
    """What is true, what is outstanding, who owns it, and what must not be done again."""
    now = now or dt.datetime.now(dt.timezone.utc)
    tests = {}
    for r in rows(db, 'engagement'):
        t = tests.setdefault(r['test_id'], {'test_id': r['test_id'], 'channel': r['channel'], 'history': []})
        t['history'].append({k: r[k] for k in ('stage', 'at', 'source') if k in r} | ({'evidence': r['evidence']} if r.get('evidence') else {}))
        for k in ('target_url', 'text', 'approval', 'interaction', 'viewer_route', 'decision_rule', 'outcome'):
            if r.get(k) is not None:
                t[k] = r[k]
        t['stage'] = r['stage']
        if r['stage'] == 'live_verified':
            t['live_at'] = r['at']
        if r.get('next_action'):
            t['next_action'], t['owner'] = r['next_action'], r.get('owner', 'engine')
    for t in tests.values():
        if t.get('text'):
            t['text_sha256'] = text_sha(t['text'])
        reached = {h['stage'] for h in t['history']}
        if t['stage'] in ('held', 'cancelled', 'evaluated'):
            t.setdefault('next_action', {'evaluated': 'Feed the result to the radar and the weekly report; repeat only as the decision rule says.'}.get(t['stage'], 'Stopped. Nothing to do unless Krish reopens it.'))
            t.setdefault('owner', 'engine')
        elif 'live_verified' in reached:
            ends = when(t['live_at']) + dt.timedelta(hours=WINDOW_HOURS)
            t['window_ends'] = ends.isoformat()
            if now < ends:
                t['next_action'], t['owner'] = f'Measuring until {ends:%Y-%m-%d %H:%M} UTC. Record replies and aggregate changes at the end of the window; post nothing new to gather data.', 'engagement'
            else:
                t['next_action'], t['owner'] = 'Window closed. Count unique substantive replies (brand activity excluded), record outcome and the keep/iterate/hold/retire decision as an evaluated record.', 'engagement'
        elif 'handed_off' in reached:
            t['next_action'], t['owner'] = ('Publishing desk: check the native post and the desk receipt first. If the exact comment is already live, record live_verified with its permalink and time. '
                                            'Post it once only if it is absent. Never send it twice.'), 'publishing'
        elif 'approved' in reached:
            t['next_action'], t['owner'] = 'Hand the exact approved text, unchanged, to the publishing desk and record handed_off.', 'engagement'
        else:
            t['next_action'], t['owner'] = 'Waiting for Krish to approve the exact text and target.', 'krish'
        t['do_not'] = ['send the comment again before checking the native post',
                       'treat approval or handoff as publication',
                       'reuse this approval for any other comment, post or emoji']
    channels = {}
    for c in CHANNELS:
        checks = [r for r in rows(db, 'follower_check') if r['channel'] == c]
        good = [r for r in checks if r['status'] == 'counted']
        states = [r for r in rows(db, 'monitor') if r['channel'] == c]
        channels[c] = {
            'monitor': states[-1]['state'] if states else 'not_monitored',
            'last_successful': {k: good[-1][k] for k in ('at', 'count', 'source')} if good else None,
            'last_attempt': {k: checks[-1][k] for k in ('at', 'status', 'source') if k in checks[-1]} if checks else None,
        }
        last = checks[-1] if checks else None
        channels[c]['current'] = ('unknown: the latest check failed; the last successful count still stands as history, not as now'
                                  if last and last['status'] == 'unavailable' else
                                  f"{last['count']} at {last['at']}" if last else 'never checked')
        failures = 0
        for r in reversed(checks):
            if r['status'] != 'unavailable':
                break
            failures += 1
        channels[c]['consecutive_failures'] = failures
    watching = [c for c, v in channels.items() if v['monitor'] == 'watching']
    checks = rows(db, 'post_check')
    latest = {}
    for r in checks:
        latest[r['post_url']] = r
    boosts = [dict(b, **boost_verdict(b)) for b in rows(db, 'boost')]
    return {'tests': list(tests.values()), 'channels': channels, 'monitor_remaining': watching,
            'post_checks': {'verified': sum(r['status'] == 'verified' for r in latest.values()),
                            'mismatch': [r for r in latest.values() if r['status'] == 'mismatch'],
                            'unavailable': [r for r in latest.values() if r['status'] == 'unavailable']},
            'boosts': boosts,
            'rules': ['Aggregate views, likes or comments never establish what a follower did.',
                      'Follower counts are milestone triggers, not the North Star; sales are.',
                      'An unavailable count is unknown, never zero.',
                      'One follower is not a rate and not a winner.',
                      'Paid results never count toward the organic North Star; a boost is judged by buying intent, not reach.']}


def lines(report):
    """Plain lines for a pack item or the terminal; no public copy rules apply because none of it is posted."""
    out = []
    for t in report['tests']:
        out.append(f"Test {t['test_id']} ({t['channel']}): {t['stage']}. Owner: {t['owner']}. Next: {t['next_action']}")
        if t.get('target_url'):
            out.append(f"  target {t['target_url']}")
        if t.get('text'):
            out.append(f"  exact approved text (sha256 {t['text_sha256'][:16]}): {t['text']}")
        if t.get('window_ends'):
            out.append(f"  48h window from verified publication ends {t['window_ends']}")
    for c, v in report['channels'].items():
        if v['monitor'] == 'not_monitored' and not v['last_attempt']:
            continue
        last = v['last_successful']
        out.append(f"Followers {c}: monitor {v['monitor']}; current {v['current']}; last successful "
                   + (f"{last['count']} at {last['at']}" if last else 'none') + f"; failed checks in a row {v['consecutive_failures']}")
    pc = report.get('post_checks') or {}
    if pc:
        out.append(f"Go-live checks: {pc['verified']} verified; {len(pc['mismatch'])} mismatched; {len(pc['unavailable'])} unread")
        for r in pc['mismatch']:
            bad = [k[:-3] for k in ('cover_ok', 'caption_ok', 'cta_ok') if r.get(k) is not True]
            out.append(f"  mismatch {r['post_url']}: {', '.join(bad)} differ from the approved row. Claude fixes the Sheet; nothing is re-posted without Krish")
    for b in report.get('boosts') or []:
        out.append(f"Boost {b['platform']} {b['post_url']} {b['window_start'][:10]} to {b['window_end'][:10]}: {b['verdict']} ({b['why']})")
    if report['monitor_remaining']:
        out.append('First-follower monitor still watching: ' + ', '.join(report['monitor_remaining']) + '. At the first verified count of 1 or more, bring one engagement test for review.')
    return out
