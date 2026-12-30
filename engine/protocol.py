"""Report this engine's work to Control Center through the growth engine protocol (1.0.0 to 1.62.0).

One run: journal the attempt, read today's directive, read what the engine
already has (product truth and the ledger restored from the latest
checkpoint), report it, read the report back by digest, read Krish's
decisions, then close the attempt. It renders nothing, calls no paid
provider and never posts, sends, publishes or spends. A matching decision only
records that Krish said yes to exactly one payload; he still acts by hand.
"""
import datetime as dt
import json
import os
from pathlib import Path
import re
import sqlite3
from zoneinfo import ZoneInfo

from . import ai_answers, attribution, autonomy, control_center, credits, divergent as divergent_thinker, drive_library, engine_state, forecast, ledger, offers, pause, readers, review_queue
from .control_center import CODE, Client, ProtocolError, report_digest, sha256

ENGINE_ID, PRODUCT_SLUG, SLUG, COMMAND = 'growth-heartside', 'heartside', 'heartside', 'directive'
DEFAULT_URL = 'https://controlcenter.krishraja.com'
LONDON, NEW_YORK = ZoneInfo('Europe/London'), ZoneInfo('America/New_York')
ATTEMPT_FILE = 'local/control-center/attempt.json'
RUNNER_INDEX = 'local/automation/index.json'
STORE_URL = 'https://heartside.io/'
ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9:._-]{0,119}$')
HTTPS = re.compile(r'^https://\S+$')
MAX_PROPOSALS, MAX_EVENTS = 10, 40
CHANNELS = {'IG': 'instagram', 'FB': 'facebook', 'TT': 'tiktok', 'PIN': 'pinterest', 'YT': 'youtube'}
NAMES = {'instagram': 'Instagram', 'facebook': 'Facebook', 'tiktok': 'TikTok', 'pinterest': 'Pinterest', 'youtube': 'YouTube'}


def stamp(moment):
    return moment.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def midnight(day, zone=LONDON):
    return dt.datetime.combine(day, dt.time(), zone)


def money(value):
    value = round(float(value), 2)
    return int(value) if value.is_integer() else value


def fit(text, limit):
    """Shorten at a sentence or word boundary, never mid-word."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = cut.rfind('. ')
    return cut[:end + 1] if end > limit // 2 else cut[:cut.rfind(' ')].rstrip(' ,;:')


# ---------------------------------------------------------------------------
# Objectives: unknown is null with a reason, a measured zero is 0.
# ---------------------------------------------------------------------------
def month_window(now):
    end = now.astimezone(LONDON).date()
    first = end.replace(day=1)
    if first == end:  # on the 1st, the month that just closed
        first = (end - dt.timedelta(days=1)).replace(day=1)
    return first, end


def month_reading(db, now, base, first, end):
    """net_sales_usd from the month window the attribution read stores from the runner's own read_orders app
    (engine/attribution.py windows): every counted order in the London month to date, all tiers. It replaces the
    import credential GET-GOING Step 2 waited on. Refunds include any refunded shipping and tax, so it can only
    understate. None when no reading covers this month."""
    month = attribution.latest(db, 'month')
    if not month or month.get('start') != first.isoformat():
        return None
    observed = dt.datetime.fromisoformat(month['observed_at'].replace('Z', '+00:00'))
    last = dt.date.fromisoformat(month['end'])
    reading = {**base, 'value': money(month['store']['net_sales']), 'window_start': midnight(first).isoformat(),
               'window_end': midnight(last).isoformat()}
    if last == end and now - observed <= dt.timedelta(hours=26):
        return {**reading, 'availability': 'measured', 'reason': None}
    return {**reading, 'availability': 'stale',
            'reason': f'Shopify orders were last read at {month["observed_at"]}, through {last - dt.timedelta(days=1)}'}


def net_sales(db, now):
    first, end = month_window(now)
    base = {'key': 'net_sales_usd', 'unit': 'USD', 'timezone': 'Europe/London'}
    empty = {'value': None, 'window_start': None, 'window_end': None, 'availability': 'missing'}
    if db is None:
        return {**base, **empty, 'reason': 'No engine ledger checkpoint was available to this run, so no Shopify aggregate could be read'}
    month = month_reading(db, now, base, first, end)
    if month and month['availability'] == 'measured':
        return month  # the runner's own read is fresher than any import, so it is read first
    ends = sorted({dt.date.fromisoformat(r['end']) for r in db.execute(
        "SELECT end FROM metrics WHERE platform='shopify' AND timezone='Europe/London' AND start>=? AND end<=?",
        (first.isoformat(), end.isoformat()))}, reverse=True)
    for last in ends:
        if last <= first:
            continue
        # ledger.summary never adds overlapping windows; require every day covered.
        summary = ledger.summary(db, first.isoformat(), last.isoformat(), 'Europe/London')
        if summary['covered_days'].get('net_sales') != summary['days']:
            continue
        reading = {**base, 'value': money(summary['totals']['net_sales']),
                   'window_start': midnight(first).isoformat(), 'window_end': midnight(last).isoformat()}
        if last == end:
            return {**reading, 'availability': 'measured', 'reason': None}
        if month and dt.date.fromisoformat(month['window_end'][:10]) >= last:
            return month  # the runner's own read reaches as far or further, so a shorter import never masks it
        return {**reading, 'availability': 'stale',
                'reason': f'Imported Shopify net sales run only through {last - dt.timedelta(days=1)}; later days are not imported yet'}
    if month:
        return month
    return {**base, **empty, 'reason': f'No Shopify reading covers every day from {first} to {end - dt.timedelta(days=1)} '
            '(Europe/London). Missing is not zero'}


def attributed(db, now, base, value):
    """One objective from the stored trailing-28-day organic attribution reading (engine/attribution.py).

    Reads only: the draft engine (engine.yml, "Read organic attribution") is the only writer. Fresh for
    26 hours after the read; older is stale, never measured; never read is missing with the reason.
    """
    reading = attribution.latest(db) if db is not None else None
    if not reading:
        return {**base, 'value': None, 'window_start': None, 'window_end': None, 'availability': 'missing',
                'reason': 'Organic order attribution has not been read yet: the runner needs the read-only Shopify app '
                          '(scope read_orders) named in docs/ENGINE.md, "Organic attribution"'}
    observed = dt.datetime.fromisoformat(reading['observed_at'].replace('Z', '+00:00'))
    fresh = now is None or now - observed <= dt.timedelta(hours=26)
    window = {'value': value(reading['organic']),
              'window_start': midnight(dt.date.fromisoformat(reading['start'])).isoformat(),
              'window_end': midnight(dt.date.fromisoformat(reading['end'])).isoformat()}
    if fresh:
        return {**base, **window, 'availability': 'measured', 'reason': None}
    return {**base, **window, 'availability': 'stale', 'reason': f'Organic attribution was last read at {reading["observed_at"]}'}


def organic_orders(db=None, now=None):
    return attributed(db, now, {'key': 'organic_orders', 'unit': 'orders', 'timezone': 'Europe/London'},
                      lambda organic: organic['orders'])


def organic_net_sales(db=None, now=None):
    """The North Star number (docs/NORTH_STAR.md): net sales attributed to organic posts, trailing 28 days.

    Control Center registered it as this engine's objective organic_net_sales_usd on 12 Nov 2026 and reads it
    from the latest live report each morning (ENGINE-PROTOCOL.md, "Your own number"), so it is reported
    measured, stale or missing exactly as organic_orders is, from the same stored reading.
    """
    return attributed(db, now, {'key': 'organic_net_sales_usd', 'unit': 'USD', 'timezone': 'Europe/London'},
                      lambda organic: money(organic['net_sales']))


# ---------------------------------------------------------------------------
# Proposals, events and holds from what the engine already keeps.
# ---------------------------------------------------------------------------
# Proposals this engine sent and has since replaced: taken back from Krish's list when the directive serves
# features.withdrawn (1.10.0), so a stale ask never sits there again. A decided one is left as it is.
WITHDRAWN = {
    'heartside:rec:product-readiness': 'Replaced: the gift range is live at canon prices (growth.py readiness); the next ask is the buy-lane plan.',
    'heartside:rec:measurement': 'Replaced: organic net sales are measured by the runner since 12 Nov; the next ask is the buy-lane plan.',
}
PLAN_WALLS = ('strategy', 'spend', 'send', 'post')


def recommendation_proposals(recommendations):
    """Advice, or a plan behind a wall (stage plan, the plan's exact words in exact_payload, 1.1.0)."""
    out = []
    for rec in recommendations:
        if (not isinstance(rec, dict) or not ID.match(str(rec.get('id', ''))) or not CODE.match(str(rec.get('close_event', '')))
                or not CODE.match(str(rec.get('objective_key') or 'none'))):
            raise ValueError('each recommendation needs a stable id, a lower_snake close_event and objective_key')
        payload = {k: rec[k] for k in ('title', 'why', 'next_action', 'closes_when')}
        why = rec['why'] + ' Next: ' + rec['next_action']
        if len(rec['title']) > 160 or len(why) > 1000 or len(rec['closes_when']) > 500:
            raise ValueError(f'recommendation {rec["id"]} is longer than the protocol allows')
        plan = rec.get('plan')
        if plan is not None and (not isinstance(plan, str) or not plan.strip() or len(plan) > 8000 or rec.get('wall') not in PLAN_WALLS):
            raise ValueError(f'recommendation {rec["id"]}: a plan is its exact words (up to 8000 characters) behind a wall')
        proposal = {'proposal_id': rec['id'], 'title': rec['title'], 'why': why, 'kind': 'prepared' if plan else 'advice',
                    'wall': rec['wall'] if plan else 'none', 'amount_usd': None, 'channel': None,
                    'objective_key': rec.get('objective_key'), 'exact_payload': plan,
                    'payload_sha256': sha256(dict(payload, plan=plan)) if plan else sha256(payload),
                    'evidence': [{'label': rec['title'], 'url': rec['target_url']}] if HTTPS.match(rec.get('target_url', '')) else [],
                    'close_condition': {'event': rec['close_event'], 'reference': rec['closes_when']}, 'expires_at': rec.get('expires_at')}
        if plan:
            proposal.update(stage='plan', parent_proposal_id=None)
        out.append(proposal)
    return out


def withdrawals(body, proposals, capabilities=None, lapsed=None):
    """The replaced proposals and lapsed asks to take back, only when capabilities (or the directive) serve withdrawn.

    Control Center leaves one Krish decided as it is, so a lapsed ask is never turned into an answer of his."""
    if not ((capabilities or {}).get('withdrawn') or engine_state.features(body).get('withdrawn')):
        return []
    live = {p['proposal_id'] for p in proposals}
    return [{'proposal_id': pid, 'reason': reason} for pid, reason in {**WITHDRAWN, **(lapsed or {})}.items() if pid not in live][:40]


def caption_index(root):
    """Stored pack items by creative id: the hot run workspace and local packs."""
    index = {}
    for pattern in ('local/automation/runs/*/daily-pack/pack.json', 'local/automation/runs/*/daily-pack/history/*.json',
                    'local/packs/*.json', 'local/packs/history/*.json'):
        for path in sorted(Path(root).glob(pattern)):
            try:
                pack = json.loads(path.read_text())
            except (OSError, ValueError):
                continue
            for item in (pack.get('items') or []) if isinstance(pack, dict) else []:
                if isinstance(item, dict) and isinstance(item.get('creative_id'), str) and isinstance(item.get('text'), str):
                    index.setdefault(item['creative_id'], []).append(item)
    return index


def expiry(creative_id):
    """Hot media is pruned seven New York days after its creative date (engine/retention.py)."""
    match = re.search(r'_(\d{8})$', creative_id)
    if not match:
        return None
    return midnight(dt.datetime.strptime(match[1], '%Y%m%d').date() + dt.timedelta(days=7), NEW_YORK)


def post_payload_sha256(creative_id, revision, channel, caption):
    return sha256({'caption': caption, 'channel': channel, 'creative_id': creative_id, 'revision': revision})


def posting_channels(root):
    """The channels Krish has approved for posting (config/channels.json). Unreadable means none."""
    try:
        data = json.loads((Path(root) / 'config/channels.json').read_text())
        return {c for c, when in (data.get('posting') or {}).items() if when}
    except (OSError, ValueError, AttributeError):
        return set()


def post_proposals(root, db, now):
    """Approved creatives whose media and caption still match their render manifest."""
    from . import media, operations, creative_ui
    rows = db.execute('''SELECT * FROM (SELECT *, row_number() OVER (PARTITION BY creative_id
      ORDER BY updated_at DESC, rowid DESC) AS rank FROM creatives) WHERE rank=1 AND status='approved'
      ORDER BY updated_at DESC, creative_id''').fetchall()
    index = caption_index(root) if rows else {}
    approved = posting_channels(root)
    proposals, holds = [], []
    for row in rows:
        cid, revision = row['creative_id'], row['revision']
        channel, expires = CHANNELS.get(cid.split('_')[0]), expiry(cid)
        if channel and channel not in approved:
            holds.append({'reason': 'A post on a channel Krish has not approved for posting is held',
                          'detail': fit(f'{cid}: {NAMES[channel]} is not in config/channels.json. Only Krish adds a channel.', 500)})
            continue
        try:
            if not channel or not ID.match('heartside:post:' + cid) or not re.fullmatch(r'[a-f0-9]{64}', revision):
                raise ValueError('unsupported creative')
            if expires is None or expires <= now:
                raise ValueError('expired')
            operations.validate_creative(root, db, cid, revision)
            expected = json.loads(row['manifest'])['copy_sha256'][cid]
            item = next(i for i in index.get(cid, []) if media.copy_digest(i) == expected)
            if len(item['text']) > 8000:
                raise ValueError('caption too long')
            placement_problems = creative_ui.proposal_errors(root, cid, revision, item, json.loads(row['manifest']), today=now.date())
            if placement_problems:
                holds.append({'reason': 'Placement UI review required before proposing this post',
                              'detail': fit(f'{cid}: ' + '; '.join(placement_problems), 1000)})
                continue
        except (ValueError, KeyError, TypeError, StopIteration, OSError):
            holds.append({'reason': 'An approved creative was not proposed: its media or caption could not be verified',
                          'detail': f'{cid} at revision {revision[:12]}. Render it again or restore its checkpoint, then record a fresh approval.'})
            continue
        try:
            mechanism = json.loads(row['spec']).get('mechanism') or ''
        except ValueError:
            mechanism = ''
        why = f'Reviewed and approved at revision {revision[:12]}. The caption and media match the render manifest. ' + mechanism
        proposals.append({'proposal_id': 'heartside:post:' + cid, 'title': f'Post {cid} on {NAMES[channel]}',
                          'why': fit(why.strip(), 1000), 'kind': 'prepared', 'wall': 'post', 'amount_usd': None,
                          'channel': channel, 'objective_key': 'organic_orders', 'exact_payload': item['text'],
                          'payload_sha256': post_payload_sha256(cid, revision, channel, item['text']), 'evidence': [],
                          'close_condition': {'event': 'creative_published', 'reference': cid}, 'expires_at': stamp(expires)})
    return proposals, holds


def publication_events(db, now, days=14):
    rows = db.execute('''SELECT c.creative_id, c.published_url, max(e.recorded_at) AS at FROM creatives c
      JOIN creative_events e ON e.creative_id=c.creative_id AND e.revision=c.revision AND e.status='published'
      WHERE c.status='published' GROUP BY c.creative_id, c.revision ORDER BY at DESC, c.creative_id''').fetchall()
    events = []
    for row in rows:
        at = dt.datetime.fromisoformat(row['at'])
        if at.tzinfo is None or at < now - dt.timedelta(days=days):
            continue
        events.append({'event': 'creative_published', 'proposal_id': 'heartside:post:' + row['creative_id'], 'at': stamp(at),
                       'evidence_url': row['published_url'] if HTTPS.match(row['published_url'] or '') else None})
    return events[:MAX_EVENTS]


def product_holds(state):
    """The product constraint that is heartside's to clear, read from current product truth."""
    gifts = offers.catalog(state)
    ready = sum(1 for gift in gifts if gift['ready'])
    if not gifts or ready < len(gifts):
        detail = (f'The live store did not answer at the last sync, so none of the {len(gifts)} canonical gifts '
                  'could be checked as on sale (a storefront password or a blocked read). Audience material continues.'
                  if gifts and state.get('store') is None else
                  f'{ready} of {len(gifts)} canonical gifts are live at the approved price. Audience material continues.'
                  if gifts else f'The canonical gift range was not read from Heartside\'s canon at this commit.')
        return [{'reason': 'Purchase claims held until the public catalog matches the canonical gifts', 'detail': detail}]
    if not state.get('homepage_v3'):
        seen = 'could not be checked' if state.get('homepage_v3') is None else 'is not public yet'
        return [{'reason': 'Conversion editions held until the V3 homepage is public',
                 'detail': f'All {len(gifts)} canonical gifts are live, but the V3 homepage {seen}. Audience material continues.'}]
    return []


def order_holds(db):
    """A paid order Printful has not shipped in a week: the order path may be broken and money is waiting.

    The heartside order workflows keep no successful runs (since 10 Nov), so this outcome count from the runner's
    own read-only orders read is what still sees them. A count only, never an order."""
    reading = attribution.latest(db) if db is not None else None
    stuck = (reading or {}).get('unfulfilled_over_7_days') or 0
    if not stuck:
        return []
    return [{'reason': 'Paid orders not shipped within a week',
             'detail': fit(f'{stuck} paid order(s) in the trailing 28 days are still unfulfilled more than '
                           f'{attribution.UNFULFILLED_DAYS} days after they were placed (read {reading.get("observed_at")}). '
                           'Check the heartside order workflows and Printful in a heartside session.', 500)}]


def runner_holds(root, now):
    """Scheduled draft jobs whose latest run failed, this New York day or the one before.

    Read from the runner's index in the restored checkpoint (engine/runner.py), never written. Each
    carries the runner's own reason when it recorded one, so a stopped job shows on Growth > Engines
    instead of only in an Actions log. Only each job's latest day counts: once the same job has
    completed on a later day, an earlier failure is no longer held. Today's failure retries while the
    job is due; a day that has passed is never run again, and its hold says so.
    """
    try:
        history = json.loads((Path(root) / RUNNER_INDEX).read_text())
    except (OSError, ValueError):
        return []
    today = now.astimezone(NEW_YORK).date()
    latest = {}
    for key, entry in history.items() if isinstance(history, dict) else ():
        day, _, job = str(key).partition('/')
        try:
            when = dt.date.fromisoformat(day)
        except ValueError:
            continue
        if isinstance(entry, dict) and job and (job not in latest or when > latest[job][0]):
            latest[job] = (when, entry)
    holds = []
    for job, (when, entry) in sorted(latest.items(), key=lambda item: (item[1][0], item[0]), reverse=True):
        if entry.get('status') != 'failed' or not 0 <= (today - when).days <= 1:
            continue
        why = entry.get('error') or f'{entry.get("error_type") or "an error"}, with no reason recorded'
        after = 'it retries while the job is due today' if when == today else 'that day is not run again'
        holds.append({'reason': 'A scheduled draft job failed',
                      'detail': fit(f'{job} for {when} failed after {entry.get("attempts", 1)} attempt(s): {why}. '
                                    f'{after[0].upper() + after[1:]}.', 1000)})
    return holds[:3]


def latest_decisions(decisions):
    latest = {}
    for d in decisions or []:
        if isinstance(d, dict) and isinstance(d.get('proposal_id'), str):
            if d['proposal_id'] not in latest or str(d.get('decided_at')) > str(latest[d['proposal_id']].get('decided_at')):
                latest[d['proposal_id']] = d
    return latest


def build_report(*, root, state, db, now, run_id, mode, directive, recommendations, degraded=(), credits_spent=(),
                 instruction_seen=False, answers=(), capabilities=None, queue_decisions=None, divergent=None,
                 buffer_channels=None):
    """The report envelope, exactly engine-report.schema.json, sealed with its digest.

    `credits_spent` is what this run itself spent of the prepaid share (engine/credits.py); the
    daily credits session records its own spend through Control Center and never here.
    `instruction_seen` says an earlier live report already acked the directive's krish_instruction
    as received (engine/engine_state.py); his words never reach the report.
    `queue_decisions` is his GET decisions read for review/queue.json's asks (I-24), or None when it
    could not be read: then the report holds decisions_unread and applies nothing.
    `divergent` is what consulting divergent-thinker gave this run (engine/divergent.py, `recovery`): its one
    recovery plan and its lines, or None when it was not consulted.
    `buffer_channels` is the list a go-live of posts is approved against (engine/autonomy.py, 1.17.0), or None.
    """
    spent = credits.spent(credits_spent)
    body = (directive or {}).get('directive') or {}
    # The pause (config/pause.json) and a hold Krish set in Control Center: either way nothing he would have to
    # answer is proposed. Paused, the one proposal is the step that reopens the shop; held, there is none at all.
    paused, held = pause.current(root), engine_state.held(body)
    stopped = bool(paused or held)
    # 1.20.0: his instruction's line goes first, by id only.
    activity, acks = engine_state.instruction_lines(body, now, instruction_seen)
    holds = []
    action = body.get('next_action') or {}
    if body:
        activity.append(f'Read directive {fit(str(body.get("directive_id")), 80)}, chosen by {fit(str(directive.get("chosen_by")), 20)}: '
                        f'next action {fit(str(action.get("proposal_id") or "none"), 130)}.')
        if str(action.get('proposal_id') or '').startswith('heartside:post:'):
            activity.append('Today\'s push is a post. The engine never posts; it waits for Krish to post by hand and record the permalink.')
    else:
        activity.append('No directive was available for today; the run reported what the engine already has.')
    activity.append(f'Read Heartside product truth at {state["sha"][:10]}, synced {state.get("synced_at", "at an unknown time")}.')
    if body:
        activity += credits.lines(credits.read(body))
    activity += list(degraded)
    activity += list(answers)

    proposals, events = [], []
    if not state.get('rules_ok'):
        holds.append({'reason': 'Heartside rules changed since growth.py was last updated',
                      'detail': 'No copy is proposed until a person updates growth.py in an interactive session (AGENTS.md, rule 2).'})
    product = product_holds(state)
    holds += product
    if state.get('rules_ok') and not product:
        # GET-GOING step 5: the conversion hold releases on its own, saying why, with the evidence.
        activity.append(('Conversion editions are not held: every canonical gift is live at its approved price and '
                         'the public homepage is the V3 gift journey.', STORE_URL))
    constraints = [h['reason'] for h in holds]
    holds += runner_holds(root, now)
    holds += order_holds(db)
    if db is not None:
        holds += forecast.holds(db, now, coded=bool((capabilities or {}).get('reading_stale')))
        latest = db.execute('''SELECT status, count(*) AS n FROM (SELECT status, row_number() OVER (PARTITION BY creative_id
          ORDER BY updated_at DESC, rowid DESC) AS rank FROM creatives) WHERE rank=1 GROUP BY status ORDER BY status''').fetchall()
        activity.append('Read the engine ledger: ' + (', '.join(f'{r["n"]} {r["status"]}' for r in latest) or 'no creative revisions recorded') + '.')
        if state.get('rules_ok') and not stopped:
            posts, post_holds = post_proposals(root, db, now)
            proposals += posts
            holds += post_holds
        events = publication_events(db, now)
        if events:
            activity.append(f'Reported {len(events)} publication(s) Krish recorded in the last 14 days.')
    if not stopped:
        proposals += recommendation_proposals(recommendations)
    elif paused and not held and pause.step(paused):
        proposals += recommendation_proposals([pause.step(paused)])
    if divergent and not stopped:  # recovery plays at U4 and U5, only when nothing else is proposed (run() decides)
        proposals += list(divergent.get('proposals') or [])
        activity += list(divergent.get('activity') or [])
    # I-24: Heartside's asks, walled, in priority order, ahead of everything else on his list.
    asks = review_queue.load(root)
    known = list(body.get('decisions_since') or []) + list(queue_decisions or [])
    if review_queue.unanswered(asks):
        if not stopped:
            proposals = review_queue.proposals(asks, known, review_queue.per_report(root)) + proposals
        if queue_decisions is None:
            holds.append({'reason': 'decisions_unread',
                          'detail': 'His decisions could not be read, so no answer to a review/queue.json ask is applied this run.'})
        else:
            activity.append(review_queue.line(review_queue.to_apply(asks, known)))
    # The autonomy loop (Step 1): his staged plans, go-lives and check-ins, only while it is on and nothing stops the engine.
    loop = {} if stopped or not state.get('rules_ok') else autonomy.report(root, db, queue_decisions, now, buffer_channels,
                                                                                     first_results=readers.first_results(db) if db is not None else ())
    proposals += loop.get('proposals', [])
    holds += [h for h in loop.get('holds', []) if h['reason'] not in {x['reason'] for x in holds}]
    activity += loop.get('activity', [])
    events = (events + loop.get('events', []))[:MAX_EVENTS]
    for pid, decision in latest_decisions(body.get('decisions_since')).items():
        current = next((p for p in proposals if p['proposal_id'] == pid), None)
        if current is None:
            continue
        if decision.get('payload_sha256') != current['payload_sha256']:
            activity.append(f'The payload for {pid} changed since Krish decided on it, so it goes back to him.')
        elif decision.get('decision') in ('declined', 'done'):
            proposals.remove(current)
            activity.append(f'Krish {"declined" if decision["decision"] == "declined" else "marked done"} {pid} on this exact payload; it is not proposed again.')
        elif decision.get('decision') == 'approved':
            activity.append(f'Krish approved {pid} on this exact payload. Only he acts on it, by hand.')
    if held:
        holds.insert(0, {'reason': 'Krish has held this engine',
                         'detail': 'He held it in Control Center, so this run proposes nothing and asks nothing. His release on Growth, Engines clears it.'})
    if paused:
        creatives = db.execute('''SELECT count(*) FROM (SELECT status, row_number() OVER (PARTITION BY creative_id
          ORDER BY updated_at DESC, rowid DESC) AS rank FROM creatives) WHERE rank=1 AND status='approved' ''').fetchone()[0] if db is not None else 0
        holds.insert(0, pause.hold(paused, len(review_queue.waiting(asks, known)), creatives, len(recommendations)))
    posts = [p for p in proposals if p['wall'] == 'post']
    room = MAX_PROPOSALS - (len(proposals) - len(posts))
    if len(posts) > room:  # newest first; the rest wait for the next report
        holds.append({'reason': 'More approved creatives than one report can carry',
                      'detail': f'{len(posts) - room} older approved creative(s) wait for the next report.'})
        proposals = [p for p in proposals if p['wall'] != 'post' or p in posts[:room]]
    if posts_count := sum(1 for p in proposals if p['wall'] == 'post'):
        activity.append(f'Proposed {posts_count} approved creative(s) for posting, each bound to its creative, revision and caption.')
    activity.append('Proposed no paid boost: the budget is $0 and the engine recommends no spend.')
    if spent:
        activity.append(f'Spent {len(spent)} prepaid credit generation(s) inside the share; nothing was posted, sent or published.')
    else:
        activity.append('Nothing was rendered, posted, sent, published or spent by this run.')

    taken_back = withdrawals(body, proposals, capabilities, review_queue.lapsed(asks))
    if taken_back:
        activity.insert(0, 'Took back ' + str(len(taken_back)) + ' replaced proposal(s): ' + ', '.join(w['proposal_id'] for w in taken_back) + '.')
    if paused:  # AGENTS.md: "say the pause first in every report"
        activity.insert(0, pause.line(paused))
    status = 'degraded' if degraded or db is None else 'held' if holds else 'ready'
    # 1.20.0 fields only when the served directive says features.engine_state; an ack never goes in holds.
    constraints = [h['reason'] for h in holds[:int(bool(paused)) + int(held)]] + constraints
    current = engine_state.state(root, body, now, constraints, [] if stopped else recommendations) if engine_state.serves_state(body) else {}
    if engine_state.serves_state(body) and acks:
        current['instruction_acks'] = acks[:engine_state.ACKS_MAX]
    # Raised only for the field that needs it: 1.20.0 for the engine's state, 1.16.0 when this run spent credits.
    staged = any(p.get('stage') for p in proposals)
    listed = buffer_channels if loop.get('proposals') and mode == 'live' and (capabilities or {}).get('buffer_channels') else None
    # Each post's numbers as Buffer showed them (engine/readers.py), only where Control Center serves the field.
    metrics = readers.post_metrics(db, now) if db is not None and ((capabilities or {}).get('post_metrics')) else None
    objectives = [net_sales(db, now), organic_orders(db, now), organic_net_sales(db, now)]
    ahead = forecast.objective(db, now, engine_state.north_star(root)) if db is not None and (capabilities or {}).get('forecast') else None
    if ahead:
        objectives[-1]['forecast'] = ahead
    coded = any(h['reason'] == 'reading_stale' for h in holds[:40])
    version = (forecast.VERSION if ahead or coded else engine_state.VERSION if current else '1.17.0' if listed or metrics else credits.VERSION if spent else '1.10.0' if taken_back
               else '1.1.0' if staged else '1.0.0')
    report = {'schema_version': version, 'engine_id': ENGINE_ID, 'product_slug': PRODUCT_SLUG, 'run_id': run_id, 'mode': mode,
              'observed_at': stamp(now), 'source': {'revision': state['sha'], 'captured_at': stamp(dt.datetime.fromisoformat(state['synced_at'].replace('Z', '+00:00')))},
              'status': status, 'objectives': objectives,
              'activity': [{'line': fit(line, 500), 'evidence_url': None} if isinstance(line, str) else
                           {'line': fit(line[0], 500), 'evidence_url': line[1]} for line in activity][:40],
              'proposals': proposals, 'events': events, 'holds': holds[:40]}
    if taken_back:
        report['withdrawn'] = taken_back
    if spent:
        report['credits_spent'] = spent
    if listed:
        report['buffer_channels'] = listed
    if metrics:
        report['post_metrics'] = metrics
    report.update(current)
    report['payload_sha256'] = report_digest(report)
    return report


# ---------------------------------------------------------------------------
# The loop.
# ---------------------------------------------------------------------------
def directive_day(env):
    match = re.fullmatch(r'heartside:(\d{4}-\d{2}-\d{2})', env.get('CC_DIRECTIVE_ID', '').strip())
    return match[1] if match else None


def run_identity(day, mode, env, now):
    """One id per wake: the day, the kind and the GitHub run, so a second wake the same day never collides.

    Control Center can wake the engine again the same day when Krish gives it an instruction
    (protocol 1.20.0), so the daily dispatch carries its GitHub run id too; a rerun of the same
    run adds -a<n>. The attempt id is the same string.
    """
    run = env.get('GITHUB_RUN_ID', '')
    run = run if run.isdigit() else now.strftime('%H%M%S')
    kind = ('directive-' if env.get('GITHUB_EVENT_NAME') == 'repository_dispatch' else 'manual-') + run
    attempt = env.get('GITHUB_RUN_ATTEMPT', '1')
    if attempt.isdigit() and int(attempt) > 1:
        kind += f'-a{int(attempt)}'
    return f'{SLUG}:{day}:' + ('synthetic-' if mode == 'synthetic' else '') + kind


def deliver(client, report):
    """POST once, then read back. A 409 or an uncertain write is read back, never retried."""
    try:
        ack = client.post_report(report)
    except ProtocolError as error:
        uncertain = error.status is None or error.status >= 500
        if not uncertain and error.status != 409:
            raise
        try:
            stored = client.read_report(report['run_id'])
        except ProtocolError:
            if uncertain:
                raise ProtocolError('report_outcome_unknown') from None
            raise
        if stored and stored.get('payload_sha256') == report['payload_sha256']:
            return {'replayed': True, 'readback': 'match'}
        if uncertain:
            raise ProtocolError('report_outcome_unknown') from None
        raise ProtocolError('report_conflict' if stored or error.code == 'conflict' else error.code, 409) from None
    stored = client.read_report(report['run_id'])
    if not stored or stored.get('payload_sha256') != report['payload_sha256']:
        raise ProtocolError('readback_mismatch')
    return {'replayed': bool(ack.get('replayed')), 'readback': 'match'}


def bind_decisions(decisions, proposals):
    current = {p['proposal_id']: p['payload_sha256'] for p in proposals}
    out = []
    for d in decisions:
        pid = d.get('proposal_id') if isinstance(d, dict) else None
        if not isinstance(pid, str) or not ID.match(pid):
            continue
        binding = ('not_in_this_report' if pid not in current else
                   'matches_current_payload' if d.get('payload_sha256') == current[pid] else 'payload_changed')
        out.append({'proposal_id': pid, 'decision': d.get('decision') if d.get('decision') in ('approved', 'declined', 'done') else 'unknown',
                    'binding': binding})
    return out


def _write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, indent=2) + '\n')
    temporary.replace(path)


def start(root, client, mode, now, env):
    """Journal the attempt before any source is read. The local file holds no credential."""
    day = directive_day(env) or now.astimezone(LONDON).date().isoformat()
    run_id = run_identity(day, mode, env, now)
    record = {'attempt_id': run_id, 'command': COMMAND, 'run_id': run_id, 'status': 'started', 'phase': 'start',
              'error_code': None, 'started_at': stamp(now)}
    local = {**record, 'mode': mode, 'github_run': env.get('GITHUB_RUN_ID'), 'terminal': None, 'start_error': None}
    try:
        client.attempt(record)
    except ProtocolError as error:
        local['start_error'] = error.code
    _write(Path(root) / ATTEMPT_FILE, local)
    if local['start_error']:
        raise ProtocolError(local['start_error'])
    return local


def current_attempt(root, mode, env):
    path = Path(root) / ATTEMPT_FILE
    try:
        local = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    if local.get('mode') != mode or local.get('github_run') != env.get('GITHUB_RUN_ID') or local.get('terminal'):
        return None
    return local


def finish(root, client, local, status, code, phase, now):
    """Exactly one terminal record per attempt; a second call is a no-op."""
    if local.get('terminal'):
        return local['terminal']
    record = {'attempt_id': local['attempt_id'], 'command': COMMAND, 'run_id': local['run_id'], 'status': status,
              'phase': phase, 'error_code': code, 'started_at': local['started_at'], 'finished_at': stamp(now)}
    try:
        client.attempt(record)
        recorded = True
    except ProtocolError:
        recorded = False
    local['terminal'] = {'status': status, 'error_code': code, 'phase': phase, 'recorded': recorded}
    _write(Path(root) / ATTEMPT_FILE, local)
    return local['terminal']


def capture(growth):
    """Product truth first; a failed sync falls back to the last checkpoint reading and says so."""
    try:
        return growth.sync(quiet=True), []
    except Exception as error:  # network or GitHub limits; never echo a response body
        state = growth.load_state()
        if not state or not state.get('sha') or not state.get('synced_at'):
            raise ProtocolError('product_state_missing') from None
        return state, [f'Product sync failed ({type(error).__name__}); used the last checkpoint reading instead.']


def run(root, growth, client, mode, env, recommendations, now=None, clock=None):
    clock = clock or (lambda: dt.datetime.now(dt.timezone.utc))
    now = now or clock()
    summary = {'engine_id': ENGINE_ID, 'mode': mode, 'posted': 0, 'sent': 0, 'spent_usd': 0}
    local = current_attempt(root, mode, env)
    if local is None:
        try:
            local = start(root, client, mode, now, env)
        except ProtocolError as error:
            local = json.loads((Path(root) / ATTEMPT_FILE).read_text())
            summary.update(run_id=local['run_id'], attempt=finish(root, client, local, 'failed', error.code, 'start', clock()))
            return summary
    summary['run_id'] = local['run_id']
    phase, db = 'directive', None
    try:
        directive = client.directive(local['run_id'].split(':')[1])
        expected = env.get('CC_DIRECTIVE_ID', '').strip()
        if directive and expected and directive['directive'].get('directive_id') != expected:
            raise ProtocolError('directive_mismatch')
        found = engine_state.instruction(((directive or {}).get('directive') or {}))
        seen = False
        if found:
            summary['instruction'] = found  # its id and a digest of the words, never the words
            try:  # did an earlier live report already receive it? Unknown counts as no.
                seen = engine_state.received_before(client.recent_reports(10), found['id'])
            except ProtocolError:
                seen = False
        phase = 'capture'
        state, degraded = capture(growth)
        # 1.22.0: Heartside's AI answers are AEO-Engine's (Ruling, Krish, 2026-11-12); one line, a request when none is on
        # file, a replacing one only when the bank's valid questions outnumber it (or, where the request carries its
        # digest, differ from it), and none when unserved or unread. With the detail served (1.26.0), the kits
        # are kept under local/ and the shipped answers told once per change; the lines carry counts only.
        answers = ai_answers.sync(client, directive, root)
        # 1.35.0 (I-25): the Drive listing Control Center serves, audited every run; counts only, unknown never clean.
        summary['drive'] = drive_library.check(root, directive or {})
        database = Path(root) / 'local/engine.sqlite3'
        if database.exists():
            db = ledger.connect(database)
        else:
            degraded.append('No engine checkpoint was available, so the ledger could not be read.')
        try:  # capabilities name the flags the directive does not carry (withdrawn, 1.10.0); unread means none
            served = client.capabilities()
        except ProtocolError:
            served = {}
        queue_decisions, asks = None, review_queue.load(root)
        begin = [review_queue.since(asks, now)] + ([stamp(t)] if autonomy.on(root) and (t := autonomy.since(db, now)) else [])
        if (start_at := min((b for b in begin if b), default=None)) is not None:
            try:  # I-24: his answers to the queue's asks, read before the report; unread holds decisions_unread
                queue_decisions = control_center.decisions_paged(client, start_at)
            except ProtocolError:
                queue_decisions = None
        phase = 'plan'
        report = build_report(root=root, state=state, db=db, now=now, run_id=local['run_id'], mode=mode,
                              directive=directive, recommendations=recommendations, degraded=degraded, answers=answers,
                              instruction_seen=seen, capabilities=served, queue_decisions=queue_decisions,
                              buffer_channels=autonomy.channels(env))
        if not report['proposals'] and not pause.current(root):
            # The protocol's step 5: nothing proposed, so at U4 or U5 ask divergent-thinker for recovery plays
            # (engine/divergent.py). Dormant until capabilities serve features.divergent; never fails the run.
            consulted = recovery_plays(root, growth, client, directive, served, state, report, mode, now)
            if consulted['proposals'] or consulted['activity']:
                summary['divergent'] = [p['proposal_id'] for p in consulted['proposals']]
                report = build_report(root=root, state=state, db=db, now=now, run_id=local['run_id'], mode=mode,
                                      directive=directive, recommendations=recommendations, degraded=degraded,
                                      answers=answers, instruction_seen=seen, capabilities=served,
                                      queue_decisions=queue_decisions, divergent=consulted,
                                      buffer_channels=autonomy.channels(env))
        if queue_decisions is not None:
            summary['answers_to_apply'] = [a['id'] for a in review_queue.to_apply(asks, queue_decisions)]
        report, left_out = checked(client, served, report)
        if left_out:
            summary['left_out'] = [h['proposal_id'] for h in left_out]
        phase = 'report'
        summary['delivery'] = deliver(client, report)
        summary.update(status=report['status'], payload_sha256=report['payload_sha256'],
                       objectives={o['key']: o['availability'] for o in report['objectives']},
                       proposals=[p['proposal_id'] for p in report['proposals']], holds=len(report['holds']),
                       schema_version=report['schema_version'],
                       withdrawn=[w['proposal_id'] for w in report.get('withdrawn', [])],
                       acks=[a['state'] for a in report.get('instruction_acks', [])])
        phase = 'decisions'
        summary['decisions'] = bind_decisions(client.decisions(stamp(now - dt.timedelta(days=7))), report['proposals'])
        summary['attempt'] = finish(root, client, local, 'succeeded', None, 'finish', clock())
    except ProtocolError as error:
        status = 'unknown' if error.code == 'report_outcome_unknown' else 'failed'
        summary['attempt'] = finish(root, client, local, status, error.code, phase, clock())
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error):
        summary['attempt'] = finish(root, client, local, 'failed', 'engine_error', phase, clock())
    finally:
        if db is not None:
            db.close()
    return summary


def checked(client, served, report):
    """(report, left out) after asking what Krish already decided about each ask in it (engine/earlier.py), sealed again.
    Unserved, or with nothing to ask, it is the report as it was."""
    from . import earlier
    kept, held, line = earlier.ask(report['proposals'], served, lambda body: client.earlier(body),
                                   [w['proposal_id'] for w in report.get('withdrawn', [])])
    if line is None:
        return report, []
    report = {**report, 'proposals': kept, 'activity': report['activity'][:39] + [{'line': line, 'evidence_url': None}]}
    report.pop('payload_sha256')
    report['payload_sha256'] = control_center.report_digest(report)
    return report, held


def recovery_plays(root, growth, client, directive, served, state, report, mode, now):
    """divergent-thinker's recovery plays for an empty report, or nothing. Any failure is a line, never a failed run."""
    body = (directive or {}).get('directive') or {}
    organic = next((o for o in report['objectives'] if o['key'] == 'organic_net_sales_usd'), None)
    try:
        return divergent_thinker.recovery(
            root=root, growth=growth, client=client, body=body, features=served, state=state, organic=organic,
            north_star=engine_state.north_star_line(root, body, now), held=engine_state.held(body), mode=mode, now=now,
            price_points=state.get('price_points') or (), recent_reports=lambda: client.recent_reports(10))
    except (ProtocolError, ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        return {'proposals': [], 'activity': [f'divergent-thinker was not consulted ({getattr(error, "code", type(error).__name__)}).']}


def main(root, growth, action, mode, code=None, env=None):
    env = os.environ if env is None else env
    token = env.get('CONTROL_CENTER_ENGINE_TOKEN', '').strip()
    base = env.get('CONTROL_CENTER_URL', '').strip() or DEFAULT_URL
    if not token:
        if action == 'queue':
            print(review_queue.status(root, None))
            return 1
        if action == 'kits':  # a visible hold on the Wednesday brief, never a silent fall back to bank order
            ai_answers.hold_kits(root, 'the Control Center engine token is not given to this job, so AEO-Engine\'s kits were not read')
        print('Not ready: CONTROL_CENTER_ENGINE_TOKEN is not set in this environment. No request was made.')
        return 1
    try:
        client = Client(base, token, SLUG)
    except ProtocolError as error:
        print(f'Not ready: {error.code}. No request was made.')
        return 1
    if action == 'queue':
        # I-24, the session start read: each answer to a review/queue.json ask still to apply, by id.
        try:
            items = review_queue.load(root)
            start_at = review_queue.since(items, dt.datetime.now(dt.timezone.utc))
            print(review_queue.status(root, client.decisions(start_at) if start_at else []))
        except ProtocolError as error:
            print(review_queue.status(root, None) + f' ({error.code})')
            return 1
        return 0
    if action == 'kits':
        # 1.26.0: AEO-Engine's win kits, read on their own (GET answers) and kept under gitignored local/
        # for the Wednesday Answers brief. Read only; it prints counts, never a kit's words.
        print(ai_answers.fetch(client, root))
        return 0
    now = dt.datetime.now(dt.timezone.utc)
    if action == 'start':
        try:
            local = start(root, client, mode, now, env)
        except ProtocolError as error:
            local = current_attempt(root, mode, env)
            terminal = finish(root, client, local, 'failed', error.code, 'start', now) if local else None
            print(json.dumps({'attempt': 'start_failed', 'error_code': error.code, 'terminal': terminal}))
            return 1
        print(json.dumps({'run_id': local['run_id'], 'attempt': 'started'}))
        return 0
    if action == 'finish':
        local = current_attempt(root, mode, env)
        if local is None:
            print(json.dumps({'attempt': 'nothing_open'}))
            return 0
        result = finish(root, client, local, 'failed', code if CODE.match(code or '') else 'workflow_failed', 'capture', now)
        print(json.dumps({'run_id': local['run_id'], 'attempt': result}))
        return 1
    recommendations = json.loads((Path(growth.HERE) / 'recommendations.json').read_text())
    summary = run(root, growth, client, mode, env, recommendations, now)
    print(json.dumps(summary, indent=2))
    outcome = summary.get('attempt') or {}
    if env.get('GITHUB_STEP_SUMMARY'):
        with open(env['GITHUB_STEP_SUMMARY'], 'a') as out:
            out.write(f'# Control Center report\n\n- run: {summary.get("run_id")}\n- mode: {mode}\n'
                      f'- attempt: {outcome.get("status")} {outcome.get("error_code") or ""}\n'
                      f'- report status: {summary.get("status", "not reported")}\n'
                      f'- objectives: {summary.get("objectives", {})}\n- proposals: {len(summary.get("proposals", []))}\n'
                      f'- Krish\'s instruction: {(summary.get("instruction") or {}).get("id", "none")} '
                      f'(words sha256 {(summary.get("instruction") or {}).get("words_sha256", "none")}), acks {summary.get("acks", [])}\n'
                      '\nNothing was posted, sent, published or spent.\n')
    return 0 if outcome.get('status') == 'succeeded' and outcome.get('recorded') else 1
