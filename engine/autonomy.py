"""The autonomy loop: plan, go-live, the go-live step and check-ins (docs/GET-GOING.md, Step 1).

Krish approves a plan; the engine builds a day's posts and shows him that exact batch; one yes releases every
post in it, once, each with a receipt (Ruling, Krish, 2026-12-26: "Yes, except my network."). Ported from
growth-makeyourmindup's engine/run/handoff.py and autorelease.py.

What has to be true before one post goes out, checked again each time the go-live step runs:
  - config/autonomy.json is on, and config/pause.json does not say the shop is paused;
  - the go-live's newest decision is his yes, given before it expired, on exactly the payload staged here;
  - an amended yes is his version, bound by `amended_sha256`, and changes only words, a time that day, or drops a post;
  - its plan's newest decision is his yes, and no check-in on that plan was ever answered no;
  - it is due within 90 minutes and more than 5 minutes ahead, so his Pull works until then;
  - its platform has room under five posts that New York day.

Once: a claim is written to the ledger before the publisher is called. A claim whose outcome is unknown is read
back and never sent again. A post already scheduled when he says no is reported loudly and never unscheduled here.

The publisher is an interface with two calls, both keyed by (go-live id, slot id):
  find(key)            what the platform holds for that key, as a receipt, or None. Raises PublisherError when unread.
  schedule(key, line)  schedule exactly that line, checking each file against `assets`. Raises PublisherError.
A receipt is {"reference", "words", "due_at", "buffer_channel_id", "assets", "url"}. Only `StandInPublisher` ships:
who writes to Buffer is Krish's ruling (docs/CHANNEL-TASKS.md gives it to the Publishing desk alone).

Claims, staged proposals and receipts live in local/engine.sqlite3, which only .github/workflows/engine.yml writes.
Proposals arrive there as `autonomy` operator events. The daily report reads them and writes nothing.
"""
import collections
import datetime as dt
import json
import os
from pathlib import Path
import re

from . import batch_gate, control_center, pause

CONFIG = 'config/autonomy.json'
CHANNELS_ENV = 'HEARTSIDE_BUFFER_CHANNELS'  # {"allowed": {channel: id}, "denied": [id]}; a repository variable, never in the tree
MANIFEST = 'growth-golive-manifest/1'
LINE = ('slot_id', 'channel', 'due_at', 'publish_mode', 'buffer_channel_id', 'words', 'assets')
AMENDABLE = {'words', 'due_at'}
RUN = re.compile(r'^[a-z0-9][a-z0-9-]{0,39}$')
SLOT = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._:-]{0,63}$')
BUFFER_ID = re.compile(r'^[A-Za-z0-9]{8,64}$')
CHANNEL = re.compile(r'^[a-z][a-z0-9_-]{0,31}$')
MAX_PAYLOAD, MAX_POSTS = 8000, 12
OPENS, CLOSES = dt.timedelta(minutes=90), dt.timedelta(minutes=5)
CHECK_IN_EVERY = dt.timedelta(days=2)  # Krish, 2026-10-19: "at least every other day"
PLAN_ID, GOLIVE_ID, CHECK_ID = 'heartside:plan:', 'heartside:golive:', 'heartside:check:'


class PublisherError(Exception):
    """The platform could not be read, or did not confirm. The message is a lower_snake code."""


class StandInPublisher:
    """A platform in memory, for tests and rehearsals. It reaches nothing."""

    def __init__(self):
        self.held, self.calls = {}, []

    def find(self, key):
        return self.held.get(key)

    def schedule(self, key, line):
        self.calls.append(key)
        self.held[key] = {'reference': f'stand-in-{len(self.calls)}', 'url': None,
                          **{k: line[k] for k in ('words', 'due_at', 'buffer_channel_id', 'assets')}}
        return self.held[key]


def on(root):
    """True only when the file says so in so many words. Missing or malformed is off."""
    try:
        doc = json.loads((Path(root) / CONFIG).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return False
    return isinstance(doc, dict) and doc.get('schema') == 'heartside-autonomy/1' and doc.get('on') is True


def channels(env=None):
    """The Buffer channels this engine may post on, or None when they are not given or not usable."""
    try:
        doc = json.loads((os.environ if env is None else env).get(CHANNELS_ENV) or 'null')
    except ValueError:
        return None
    if not isinstance(doc, dict) or set(doc) - {'allowed', 'denied'} or not isinstance(doc.get('allowed'), dict) or not doc['allowed']:
        return None
    allowed, denied = doc['allowed'], doc.get('denied') or []
    if not isinstance(denied, list) or len(allowed) > 20 or len(denied) > 50:
        return None
    if not all(CHANNEL.match(k) and isinstance(v, str) and BUFFER_ID.match(v) and v not in denied for k, v in allowed.items()):
        return None
    if not all(isinstance(v, str) and BUFFER_ID.match(v) for v in denied):
        return None
    return {'allowed': allowed, 'denied': denied}


def _text(value, limit):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit


def _instant(value):
    try:
        moment = dt.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except ValueError:
        return None
    return moment.astimezone(dt.timezone.utc) if moment.tzinfo else None


def _stamp(moment):
    return moment.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def tables(db):
    db.executescript('''
      CREATE TABLE IF NOT EXISTS autonomy_proposals (
        proposal_id TEXT PRIMARY KEY, stage TEXT NOT NULL, parent TEXT, payload_sha256 TEXT NOT NULL,
        body TEXT NOT NULL, staged_at TEXT NOT NULL, ends_on TEXT, replaces TEXT);
      CREATE TABLE IF NOT EXISTS autonomy_claims (
        golive TEXT NOT NULL, slot_id TEXT NOT NULL, action_sha256 TEXT NOT NULL, channel TEXT NOT NULL,
        day TEXT NOT NULL, due_at TEXT NOT NULL, claimed_at TEXT NOT NULL, outcome TEXT NOT NULL, receipt TEXT,
        PRIMARY KEY (golive, slot_id));''')


def staged(db):
    """Every staged proposal by id. Empty when nothing was ever staged; never creates a table."""
    if db is None or not db.execute("SELECT 1 FROM sqlite_master WHERE name='autonomy_proposals'").fetchone():
        return {}
    return {r['proposal_id']: {**json.loads(r['body']), 'staged_at': r['staged_at'], 'ends_on': r['ends_on'], 'replaces': r['replaces']}
            for r in db.execute('SELECT * FROM autonomy_proposals ORDER BY staged_at, proposal_id')}


def replaced(kept):
    """Go-lives a later batch took the place of. They are never proposed or acted on again."""
    runs = {p['replaces'] for p in kept.values() if p.get('replaces')}
    return {pid for pid in kept if pid.startswith(GOLIVE_ID) and pid[len(GOLIVE_ID):].split(':')[0] in runs}


def claims(db):
    if db is None or not db.execute("SELECT 1 FROM sqlite_master WHERE name='autonomy_claims'").fetchone():
        return []
    return [dict(r) for r in db.execute('SELECT * FROM autonomy_claims ORDER BY claimed_at, golive, slot_id')]


# ---------------------------------------------------------------------------
# Building what he is asked.
# ---------------------------------------------------------------------------
def _proposal(pid, stage, parent, title, why, wall, payload, event, reference, expires_at, channel=None, evidence=()):
    if len(pid) > 120 or len(title) > 160 or len(why) > 1000 or len(payload) > MAX_PAYLOAD:
        raise ValueError('the proposal is longer than Control Center takes')
    body = {'proposal_id': pid, 'title': title, 'why': why, 'kind': 'prepared', 'wall': wall, 'amount_usd': None, 'channel': channel,
            'objective_key': 'organic_net_sales_usd', 'exact_payload': payload, 'evidence': list(evidence),
            'close_condition': {'event': event, 'reference': reference}, 'expires_at': expires_at, 'stage': stage, 'parent_proposal_id': parent}
    body['payload_sha256'] = control_center.sha256({k: body[k] for k in ('proposal_id', 'stage', 'parent_proposal_id', 'amount_usd', 'exact_payload')})
    return body


def plan(record):
    """{"run", "title", "why", "plan", "ends_on"} as a plan he approves, amends or declines."""
    if set(record) != {'run', 'title', 'why', 'plan', 'ends_on'} or not RUN.match(str(record['run'])):
        raise ValueError('a plan is exactly run, title, why, plan and ends_on')
    if not _text(record['title'], 160) or not _text(record['why'], 1000) or not _text(record['plan'], MAX_PAYLOAD):
        raise ValueError('a plan needs a title, a why and its own words')
    ends = dt.date.fromisoformat(record['ends_on'])
    expires = _stamp(dt.datetime.combine(ends, dt.time.max, batch_gate.NEW_YORK))
    return _proposal(PLAN_ID + record['run'], 'plan', None, record['title'], record['why'], 'strategy', record['plan'],
                     'plan_finished', record['ends_on'], expires)


def _creative_review(post):
    """The review every go-live passes, as one line of evidence. Weak work is held here, never proposed."""
    made = post.get('made')
    if not isinstance(made, dict) or not _text(made.get('checked_against'), 160) or not _text(made.get('why_this_one'), 200):
        raise ValueError(f'{post["post_id"]}: say what it was checked against and why this version wins')
    others = made.get('alternatives')
    if not isinstance(others, list) or len({str(o).strip() for o in others if _text(o, 200)}) < 2:
        raise ValueError(f'{post["post_id"]}: at least two alternatives were made, or it is not ready')
    return {'label': f'{post["post_id"]}: checked against {made["checked_against"]}; {len(others)} alternatives made; '
                     f'this one wins because {made["why_this_one"]}'[:500], 'url': None}


def golives(root, record, plan_id, allowed, already=None, gate=None):
    """One New York day's posts as go-lives: one yes for the batch, and one each for a post marked `alone`.

    record is {"run", "posts"}, the posts as in engine/batch_gate.py plus `made`, the creative review, and an
    optional `alone`. The whole batch passes the batch gate or nothing is built."""
    if set(record) - {'replaces'} != {'run', 'plan', 'posts'} or not RUN.match(str(record['run'])):
        raise ValueError('a go-live is run, plan and posts, and optionally the run it replaces')
    if not allowed:
        raise ValueError('the Buffer channels are not given to this run, so no post can name the one it goes to')
    posts = record['posts']
    if not isinstance(posts, list) or not posts:
        raise ValueError('no posts to stage')
    refused = [c for c in (gate or batch_gate.check)(root, posts, already) if c['problems']]
    if refused:
        first = refused[0]
        raise ValueError(f'the batch gate refuses {len(refused)} of {len(posts)} posts; {first["post_id"]} on {first["platform"]}: {first["problems"][0][1]}')
    days = {batch_gate.day_of(p['due_at']) for p in posts}
    if len(days) != 1:
        raise ValueError('one go-live is one New York day')
    day = dt.date.fromisoformat(days.pop())
    entries = []
    for post in sorted(posts, key=lambda p: (_instant(p['due_at']), p['platform'], p['post_id'])):
        if post['platform'] not in allowed['allowed']:
            raise ValueError(f'{post["platform"]} is not one of the listed Buffer channels')
        line = {'slot_id': f'{post["post_id"]}:{post["platform"]}:{day:%Y%m%d}', 'channel': post['platform'], 'due_at': _stamp(_instant(post['due_at'])),
                'publish_mode': 'engine', 'buffer_channel_id': allowed['allowed'][post['platform']], 'words': post['caption'],
                'assets': [post['media_sha256']]}
        if not SLOT.match(line['slot_id']):
            raise ValueError(f'{post["post_id"]}: the post id is too long or holds a character Control Center refuses')
        entries.append((line, _creative_review(post), bool(post.get('alone'))))

    def manifest(lines):
        return control_center.canonical({'schema': MANIFEST, 'run_id': record['run'], 'slots': lines})

    groups = [[]]
    for entry in [e for e in entries if not e[2]]:
        if len(groups[-1]) == MAX_POSTS or len(manifest([e[0] for e in groups[-1]] + [entry[0]])) > MAX_PAYLOAD:
            groups.append([])
        groups[-1].append(entry)
    groups = [g for g in groups if g]
    named = [(GOLIVE_ID + record['run'] + (f':p{n}' if len(groups) > 1 else ''), g) for n, g in enumerate(groups, 1)]
    named += [(f'{GOLIVE_ID}{record["run"]}:item-{n}', [e]) for n, e in enumerate((e for e in entries if e[2]), 1)]
    out = []
    for pid, group in named:
        lines = [e[0] for e in group]
        where = sorted({l['channel'].capitalize().replace('Tiktok', 'TikTok') for l in lines})
        many = len(lines) > 1
        title = f'Post {len(lines) if many else "one"} Heartside {"posts" if many else "post"} on {day:%A} {day.day} {day:%B}: {", ".join(where)}'
        why = (f'Your yes releases exactly {"these " + str(len(lines)) + " posts" if many else "this post"}, each once, at the time shown. '
               'Pull works until 90 minutes before a post is due. Every one is a post you locked, passed its review and has a counted route to an order.')
        out.append(_proposal(pid, 'go_live', plan_id, title, why, 'post', manifest(lines), 'posts_released', record['run'],
                             lines[0]['due_at'], lines[0]['channel'] if len(where) == 1 else None, [e[1] for e in group]))
    return out


def stage(root, db, record, now=None, env=None, gate=None):
    """Keep one plan or one day's go-lives in the ledger. The same words again change nothing; other words under
    an id he may have answered are refused. Proposes nothing itself: the daily report does, once this is on."""
    if not on(root):
        raise ValueError(f'the autonomy loop is off ({CONFIG})')
    if not isinstance(record, dict):
        raise ValueError('an autonomy record is a plan or a go-live')
    tables(db)
    kept = staged(db)
    if 'posts' in record:
        parent = kept.get(PLAN_ID + str(record.get('plan')))
        if not parent:
            raise ValueError('a go-live names a plan staged here first')
        # Posts of other go-lives that day count towards the ceiling, whether or not he has answered them yet.
        # A batch he declined is rebuilt under a new run name that says which one it replaces.
        gone = replaced({**kept, '': {'replaces': record.get('replaces')}})
        others = [l for pid, p in kept.items() if p['stage'] == 'go_live' and pid not in gone
                  and pid[len(GOLIVE_ID):].split(':')[0] != str(record.get('run')) for l in json.loads(p['exact_payload'])['slots']]
        already = collections.Counter((l['channel'], batch_gate.day_of(l['due_at'])) for l in others)
        made, ends = golives(root, record, parent['proposal_id'], channels(env), already, gate), None
        twice = {l['slot_id'] for l in others} & {l['slot_id'] for p in made for l in json.loads(p['exact_payload'])['slots']}
        if twice:
            raise ValueError(f'{sorted(twice)[0]} is already in another batch; name the run this one replaces')
    else:
        made, ends = [plan(record)], record.get('ends_on')
    for p in made:
        if p['proposal_id'] in kept and kept[p['proposal_id']]['payload_sha256'] != p['payload_sha256']:
            raise ValueError(f'{p["proposal_id"]} is already staged with other words; use a new run name')
    at = _stamp(now or dt.datetime.now(dt.timezone.utc))
    with db:
        for p in made:
            db.execute('INSERT OR IGNORE INTO autonomy_proposals VALUES (?,?,?,?,?,?,?,?)', (
                p['proposal_id'], p['stage'], p['parent_proposal_id'], p['payload_sha256'], json.dumps(p, sort_keys=True), at, ends, record.get('replaces')))
    return [p['proposal_id'] for p in made]


# ---------------------------------------------------------------------------
# Reading what he decided.
# ---------------------------------------------------------------------------
def _latest(decisions):
    from .protocol import latest_decisions
    return latest_decisions(decisions)


def _check_plan(pid):
    """The plan a check-in id names. The id carries it, so a no is understood without reading anything back."""
    return PLAN_ID + pid[len(CHECK_ID):].rsplit(':', 1)[0] if pid.startswith(CHECK_ID) else None


def stopped_plans(kept, decisions):
    """Plans that are over for good: any no on the plan or on any check-in, even one he answered yes to later."""
    out = set()
    for d in decisions or []:
        if isinstance(d, dict) and d.get('decision') == 'declined' and isinstance(d.get('proposal_id'), str):
            pid = d['proposal_id']
            out.add(pid if pid in kept and kept[pid]['stage'] == 'plan' else _check_plan(pid))
    return out - {None}


def approved(proposal, decision):
    """His exact approved payload for a staged proposal, or (None, why not)."""
    if not decision or decision.get('decision') != 'approved':
        return None, 'not_approved'
    if decision.get('payload_sha256') != proposal['payload_sha256']:
        return None, 'payload_changed'
    at, expires = _instant(decision.get('decided_at')), _instant(proposal['expires_at'])
    if at is None or (expires and at >= expires):
        return None, 'approved_too_late'
    if not decision.get('amended'):
        return proposal['exact_payload'], None
    version = {'amount_usd': decision.get('amount_usd'), 'exact_payload': decision.get('exact_payload')}
    if version['amount_usd'] is not None or not isinstance(version['exact_payload'], str):
        return None, 'amendment_not_releasable'
    if control_center.sha256(version) != decision.get('amended_sha256'):
        return None, 'amendment_digest_mismatch'
    return version['exact_payload'], None


def signed_lines(proposal, payload):
    """The lines his yes covers. His version may change words, move a time inside that day, or drop a post."""
    ours = {l['slot_id']: l for l in json.loads(proposal['exact_payload'])['slots']}
    try:
        doc = json.loads(payload)
        lines = doc['slots']
        ids = [l['slot_id'] for l in lines]
    except (ValueError, KeyError, TypeError):
        raise ValueError('amendment_not_releasable') from None
    if doc.get('schema') != MANIFEST or len(set(ids)) != len(ids):
        raise ValueError('amendment_not_releasable')
    for l in lines:
        mine = ours.get(l['slot_id'])
        if not mine or set(l) != set(LINE) or any(l[k] != mine[k] for k in set(LINE) - AMENDABLE):
            raise ValueError('amendment_not_releasable')
        if not _text(l['words'], MAX_PAYLOAD) or batch_gate.day_of(l['due_at']) != batch_gate.day_of(mine['due_at']):
            raise ValueError('amendment_not_releasable')
    return lines


# ---------------------------------------------------------------------------
# The go-live step.
# ---------------------------------------------------------------------------
def _same(receipt, line):
    return (isinstance(receipt, dict) and _instant(receipt.get('due_at')) == _instant(line['due_at'])
            and all(receipt.get(k) == line[k] for k in ('words', 'buffer_channel_id', 'assets')))


def _release(db, publisher, proposal, line, action_sha, now):
    """One post, once. Returns its outcome; `loud` ones need a person."""
    key, due, day = (proposal['proposal_id'], line['slot_id']), _instant(line['due_at']), batch_gate.day_of(line['due_at'])
    claim = db.execute('SELECT * FROM autonomy_claims WHERE golive=? AND slot_id=?', key).fetchone()

    def done(receipt):
        with db:
            db.execute("UPDATE autonomy_claims SET outcome='scheduled', receipt=? WHERE golive=? AND slot_id=?", (json.dumps(receipt, sort_keys=True), *key))
        return 'scheduled'

    if claim and claim['outcome'] == 'scheduled':
        return 'already_scheduled'
    if not claim and db.execute('SELECT 1 FROM autonomy_claims WHERE slot_id=?', (line['slot_id'],)).fetchone():
        return 'released_in_another_batch'
    if not claim and due - now > OPENS:
        return 'not_yet_due'
    try:
        found = publisher.find(key)  # first, always: a checkpoint lost after an earlier run must never mean a second post
    except PublisherError:
        return 'publisher_unread'
    if claim:
        return done(found) if _same(found, line) else 'uncertain'  # claimed, outcome unknown: read back, never sent again
    if not found:
        if due - now <= CLOSES:
            return 'due_time_passed'
        taken = db.execute('SELECT count(*) FROM autonomy_claims WHERE channel=? AND day=?', (line['channel'], day)).fetchone()[0]
        if taken >= batch_gate.DAILY_CEILING:
            return 'over_ceiling'
    with db:
        db.execute("INSERT INTO autonomy_claims VALUES (?,?,?,?,?,?,?,'claimed',NULL)",
                   (*key, action_sha, line['channel'], day, line['due_at'], _stamp(now)))
    if not found:
        try:
            publisher.schedule(key, line)
        except PublisherError:
            pass  # it may have landed: the readback below decides, and nothing is sent twice
        try:
            found = publisher.find(key)
        except PublisherError:
            return 'uncertain'
    return done(found) if _same(found, line) else 'uncertain'


QUIET = {'scheduled', 'already_scheduled', 'not_yet_due', 'not_approved', 'plan_not_open', 'replaced'}


def act(root, db, decisions, publisher, now, held=False):
    """Release what he approved and is due. Returns counts and codes only, and `loud`, the ones a person must see.

    `decisions` is every decision since the oldest staged proposal, or None when they could not be read."""
    outcome = {'released': 0, 'outcomes': {}, 'loud': [], 'stopped_by': None}
    counts = collections.Counter()

    def scheduled_ahead(code, over=None):
        ahead = [c for c in claims(db) if c['outcome'] == 'scheduled' and _instant(c['due_at']) > now and (over is None or over(c))]
        counts[code] += len(ahead)

    if not on(root):
        outcome['stopped_by'] = 'autonomy_off'
    elif pause.current(root):
        outcome['stopped_by'] = 'paused'
        scheduled_ahead('scheduled_while_paused')
    elif held:
        outcome['stopped_by'] = 'engine_held'
        scheduled_ahead('scheduled_while_held')
    elif decisions is None:
        outcome['stopped_by'] = 'decisions_unread'
    elif publisher is None:
        outcome['stopped_by'] = 'no_publisher'
    else:
        tables(db)
        kept, latest = staged(db), _latest(decisions)
        over, gone = stopped_plans(kept, decisions), replaced(kept)
        for pid, proposal in kept.items():
            if proposal['stage'] != 'go_live':
                continue
            if pid in gone:
                counts['replaced'] += 1
                scheduled_ahead('scheduled_version_replaced', lambda c, p=pid: c['golive'] == p)
                continue
            parent = kept.get(proposal['parent_proposal_id'])
            if proposal['parent_proposal_id'] in over or not parent or approved(parent, latest.get(parent['proposal_id']))[1]:
                counts['plan_not_open'] += 1
                scheduled_ahead('scheduled_after_decline', lambda c, p=pid: c['golive'] == p)
                continue
            payload, why = approved(proposal, latest.get(pid))
            if why is None:
                try:
                    lines = signed_lines(proposal, payload)
                except ValueError as error:
                    why = str(error)
            if why:
                counts[why] += 1
                scheduled_ahead('scheduled_after_decline', lambda c, p=pid: c['golive'] == p)
                continue
            action_sha = control_center.sha256({'amount_usd': None, 'exact_payload': payload})
            scheduled_ahead('scheduled_version_replaced', lambda c, p=pid, a=action_sha: c['golive'] == p and c['action_sha256'] != a)
            for line in lines:
                result = _release(db, publisher, proposal, line, action_sha, now)
                counts[result] += 1
                outcome['released'] += result == 'scheduled'
    outcome['outcomes'] = {k: v for k, v in sorted(counts.items()) if v}
    outcome['loud'] = sorted(k for k in outcome['outcomes'] if k not in QUIET)
    return outcome


# ---------------------------------------------------------------------------
# What the daily report says.
# ---------------------------------------------------------------------------
def _open_plans(kept, decisions, now):
    latest, over = _latest(decisions), stopped_plans(kept, decisions)
    for pid, p in kept.items():
        if p['stage'] == 'plan' and pid not in over and approved(p, latest.get(pid))[1] is None and _instant(p['expires_at']) > now:
            yield p, _instant(latest[pid]['decided_at'])


def check_ins(kept, released, decisions, now, first_results=()):
    """Every other day while a plan is open, and once more after the first results of each of its go-lives.

    Its number counts two-day steps since his yes, so one unanswered keeps its place and never becomes two asks."""
    latest, out = _latest(decisions), []
    for p, since in _open_plans(kept, decisions, now):
        run, step = p['proposal_id'][len(PLAN_ID):], (now - since) // CHECK_IN_EVERY
        mine = {pid for pid, g in kept.items() if g['stage'] == 'go_live' and g['parent_proposal_id'] == p['proposal_id']}
        went = [c for c in released if c['golive'] in mine and c['outcome'] == 'scheduled']
        gone = sum(1 for c in went if _instant(c['due_at']) <= now)
        marks = [f'd{step * CHECK_IN_EVERY.days}'] if step >= 1 else []
        marks += ['results-' + g[len(GOLIVE_ID):].replace(':', '-') for g in sorted(mine & set(first_results))]
        for mark in marks:
            pid = f'{CHECK_ID}{run}:{mark}'
            if pid in latest or len(pid) > 120:
                continue
            payload = (f'The plan: {p["title"]}\nSo far: {gone} post{"" if gone == 1 else "s"} went out and {len(went) - gone} '
                       f'more {"is" if len(went) - gone == 1 else "are"} scheduled, from {len(mine)} batch{"" if len(mine) == 1 else "es"} shown to you.\n'
                       f'What comes next: the posts you have approved go out at their times, and the plan ends on {p["ends_on"]}.')
            out.append(_proposal(pid, 'check_in', p['proposal_id'], f'On track? {p["title"]}'[:160],
                                 'Yes keeps the plan going, your changes redirect it, and no stops it for good.', 'strategy', payload,
                                 'check_in_answered', p['proposal_id'], p['expires_at']))
            break  # one ask at a time for one plan
    return out


def since(db, now):
    """When to read his decisions from, or None when nothing is staged."""
    times = [_instant(p['staged_at']) for p in staged(db).values()]
    return min(times + [now - dt.timedelta(days=7)]) if times else None


def report(root, db, decisions, now, allowed=None, first_results=()):
    """{proposals, holds, activity, events} for the daily report. Empty while the loop is off or nothing is staged."""
    out = {'proposals': [], 'holds': [], 'activity': [], 'events': []}
    kept = staged(db) if on(root) else {}
    if not kept:
        return out
    if decisions is None:
        out['holds'].append({'reason': 'decisions_unread', 'detail': 'His decisions could not be read, so no plan, go-live or check-in is proposed this run.'})
        return out
    released, latest, over, gone = claims(db), _latest(decisions), stopped_plans(kept, decisions), replaced(kept)
    for pid, p in kept.items():
        parent = kept.get(p['parent_proposal_id'])
        if pid in latest or pid in gone or (p['expires_at'] and _instant(p['expires_at']) <= now):
            continue
        if p['stage'] == 'go_live':
            if p['parent_proposal_id'] in over or not parent or approved(parent, latest.get(p['parent_proposal_id']))[1]:
                continue  # a go-live is shown only once its plan is approved
            if not allowed:
                out['holds'].append({'reason': 'A go-live waits for the list of Buffer channels',
                                     'detail': f'{pid} cannot be approved until this run is given the channels it may post on.'})
                continue
        out['proposals'].append({k: v for k, v in p.items() if k not in ('staged_at', 'ends_on', 'replaces')})
    out['proposals'] += check_ins(kept, released, decisions, now, first_results)
    for pid, d in latest.items():
        if _check_plan(pid) in kept and d.get('decision') == 'approved' and d.get('amended'):
            out['activity'].append(f'Krish redirected {_check_plan(pid)} in {pid}. A session reads his version and restages what follows.')
    by_golive = collections.defaultdict(list)
    for c in released:
        by_golive[c['golive']].append(c)
    for pid, group in by_golive.items():
        if all(c['outcome'] == 'scheduled' for c in group) and pid in kept:
            payload, why = approved(kept[pid], latest.get(pid))
            if why is None and len(group) == len(json.loads(payload)['slots']) and _instant(max(c['due_at'] for c in group)) > now - dt.timedelta(days=14):
                url = next((r['url'] for r in (json.loads(c['receipt']) for c in group) if r.get('url')), None)
                out['events'].append({'event': 'posts_released', 'proposal_id': pid, 'at': max(c['claimed_at'] for c in group), 'evidence_url': url})
        if (unknown := sum(c['outcome'] != 'scheduled' for c in group)):
            out['holds'].append({'reason': 'A post may or may not have been scheduled',
                                 'detail': f'{unknown} in {pid}. It is never sent again; a person looks on the platform.'})
    if released:
        out['activity'].append(f'{sum(c["outcome"] == "scheduled" for c in released)} post(s) released on his exact approvals, each with a receipt.')
    return out


# ---------------------------------------------------------------------------
# The command.
# ---------------------------------------------------------------------------
def rehearse(root, db, client, publisher, now):
    """One go-live step with his decisions and his hold read fresh. Unread, either one stops it."""
    from . import engine_state
    try:
        begin = since(db, now) if on(root) and not pause.current(root) and publisher else None
        decisions = control_center.decisions_paged(client, _stamp(begin)) if begin else []
        directive = client.directive() if begin else None
        if begin and not directive:
            decisions = None  # no directive means his hold was not read
        held = engine_state.held((directive or {}).get('directive') or {})
    except control_center.ProtocolError:
        decisions, held = None, False
    return act(root, db, decisions, publisher, now, held)


def main(root, action, env=None, now=None):
    """`growth.py autonomy status|act`. There is no live publisher, so act releases nothing whatever the switch says."""
    from contextlib import closing
    from . import ledger
    now = now or dt.datetime.now(dt.timezone.utc)
    with closing(ledger.connect(Path(root) / 'local/engine.sqlite3')) as db:
        if action == 'status':
            kept, stopped = staged(db), pause.current(root)
            print(f'The autonomy loop is {"on" if on(root) else "off"} ({CONFIG}).')
            if stopped:
                print(pause.line(stopped))
            print(f'{sum(p["stage"] == "plan" for p in kept.values())} plan(s) and {sum(p["stage"] == "go_live" for p in kept.values())} '
                  f'go-live(s) staged; {sum(c["outcome"] == "scheduled" for c in claims(db))} post(s) released.')
            print('No live publisher is built: who writes to Buffer is Krish\'s ruling.')
            return 0
        result = rehearse(root, db, None, None, now)
    print(json.dumps(result, sort_keys=True))
    return 1 if result['loud'] else 0
