"""How each post did at 24 hours, 72 hours and 7 days, as Buffer shows it (docs/GET-GOING.md, Step 14).

Two ways in, one shape. A session whose Buffer tools can read hands in what it read as a `posts` event
(`growth.py events import`). Once Krish adds a read-only Buffer key, a client with one method does the same:

  list_posts(status='sent', since=ISO time)   a list of Buffer's Post objects, each with its `metrics`

No such client ships here: nothing in this file opens a connection, and it cannot post, schedule or edit. Posts count
only on the channels this engine is given (engine/autonomy.py `channels`), because the Buffer account is shared.

Unread is never zero. Buffer prints 0 for a post it never measured (docs/audits/2026-11-16-buffer-all-posts.md: nine
Instagram stills and seven TikTok photo posts, all live, all 0). So a post with no reach and no views is unread, whole.
Counts, addresses and creative ids are kept; a caption is read for its tracked link or code, then dropped.
"""
import datetime as dt
import json
import re
import statistics
from urllib.parse import parse_qsl, urlsplit

from . import attribution, autonomy, codes
from factory import loop

MARKS = {24: 48, 72: 96, 168: 216}  # the mark, and the age in hours at which a reading is too late to stand for it
FIELDS = ('reach', 'views', 'likes', 'reactions', 'comments', 'shares', 'saves', 'follows', 'clicks')
PLATFORMS = loop.PLATFORMS + ('pinterest',)
PREFIX = {'instagram': 'IG', 'tiktok': 'TT', 'facebook': 'FB', 'pinterest': 'PIN'}
POST_ID = re.compile(r'^[A-Za-z0-9]{8,57}$')  # with "buffer:" in front, the 64 characters a report's slot_id takes
URL = re.compile(r'https?://[^\s<>"]+')
WINDOW_DAYS = 14


def setup(db):
    db.execute('''CREATE TABLE IF NOT EXISTS reader_posts(post_id TEXT, platform TEXT, posted_at TEXT, url TEXT, family TEXT,
        PRIMARY KEY(post_id, platform))''')
    db.execute('''CREATE TABLE IF NOT EXISTS post_readings(post_id TEXT, platform TEXT, hours INTEGER, observed_at TEXT, counts_json TEXT,
        PRIMARY KEY(post_id, platform, hours))''')
    db.execute('CREATE TABLE IF NOT EXISTS reader_runs(observed_at TEXT PRIMARY KEY, since TEXT)')
    db.commit()


def instant(value):
    stamp = dt.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    if not stamp.tzinfo:
        raise ValueError('a time needs its UTC offset')
    return stamp.astimezone(dt.timezone.utc)


def counts(metrics):
    """{field: whole number} for what Buffer measured; {} when it measured nothing. A field it did not show is absent."""
    out = {}
    for item in metrics if isinstance(metrics, list) else []:
        if not isinstance(item, dict) or item.get('type') not in FIELDS or item.get('unit', 'count') != 'count':
            continue
        value = item.get('value')
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0 or value != value or value % 1:
            continue
        out[item['type']] = int(value)
    if not out.get('reach') and not out.get('views'):
        return {}
    return {k: v for k, v in out.items() if v or k not in ('reach', 'views')}


def family(text, platform, registry):
    """The post family a sale from this post would be credited to, by its tracked link or its registered code, or None."""
    for found in URL.findall(text):
        try:
            parts = urlsplit(found.rstrip('.,;)'))
        except ValueError:
            continue
        tags = dict(parse_qsl(parts.query))
        match = attribution.CREATIVE_ID.match(tags.get('utm_content', ''))
        if (parts.hostname or '').removeprefix('www.') == 'heartside.io' and match and tags.get('utm_campaign', '').startswith('hs_growth_') \
                and match.group(1) == PREFIX[platform]:
            return f'{match.group(1)}_{match.group(2)}_C{match.group(4)}'
    words = {w.upper() for w in re.findall(r'[A-Za-z0-9]+', text)}
    return next((f for code, f in sorted(registry.items()) if code in words and f.startswith(PREFIX[platform] + '_')), None)


def _nodes(listed):
    if isinstance(listed, dict):
        listed = [e.get('node') for e in listed['edges']] if isinstance(listed.get('edges'), list) else listed.get('posts')
    if not isinstance(listed, list) or not all(isinstance(p, dict) for p in listed):
        raise ValueError('Buffer answered with no list of posts, so nothing was read')
    return listed


def record(db, document, allowed, now=None):
    """Keep one read of Buffer's sent posts: {source, since, observed_at, posts}. Returns what it kept, as counts."""
    if not isinstance(document, dict) or set(document) != {'source', 'since', 'observed_at', 'posts'} or document['source'] != 'buffer':
        raise ValueError('a posts reading is exactly source (buffer), since, observed_at and posts')
    if not allowed:
        raise ValueError(f'name the Buffer channels this engine may read first ({autonomy.CHANNELS_ENV}); the account is shared')
    observed, since = instant(document['observed_at']), instant(document['since'])
    if not since < observed <= (now or dt.datetime.now(dt.timezone.utc)) + dt.timedelta(minutes=5):
        raise ValueError('since comes before observed_at, and neither is in the future')
    mine = {cid: name for name, cid in allowed['allowed'].items() if name in PLATFORMS}
    registry, kept = attribution.load_codes(), {'posts': 0, 'readings': 0, 'unread': 0, 'other_channels': 0}
    rows = []
    for post in _nodes(document['posts']):
        channel = post.get('channel') if isinstance(post.get('channel'), dict) else {}
        platform = mine.get(channel.get('id') or post.get('channelId'))
        if platform is None:
            kept['other_channels'] += 1
            continue
        if post.get('status') != 'sent' or not POST_ID.match(str(post.get('id'))) or not isinstance(post.get('sentAt'), str):
            continue
        posted = instant(post['sentAt'])
        if not since <= posted <= observed:
            continue
        link = post.get('externalLink')
        rows.append((post['id'], platform, posted, link if isinstance(link, str) and link.startswith('https://') else None,
                     family(_words(post), platform, registry), counts(post.get('metrics'))))
    setup(db)
    with db:
        for post_id, platform, posted, url, fam, shown in rows:
            db.execute('''INSERT INTO reader_posts VALUES(?,?,?,?,?) ON CONFLICT(post_id, platform) DO UPDATE SET
                url=COALESCE(excluded.url, url), family=COALESCE(excluded.family, family)''', (post_id, platform, posted.isoformat(), url, fam))
            kept['posts'] += 1
            age = (observed - posted).total_seconds() / 3600
            mark = next((h for h, late in MARKS.items() if h <= age < late), None)
            if mark is None:
                continue
            kept['readings' if shown else 'unread'] += 1
            old = db.execute('SELECT * FROM post_readings WHERE post_id=? AND platform=? AND hours=?', (post_id, platform, mark)).fetchone()
            if old and (instant(old['observed_at']) >= observed or (not shown and old['counts_json'] != '{}')):
                continue  # an older read, or one that shows nothing, never replaces a number already read
            db.execute('INSERT OR REPLACE INTO post_readings VALUES(?,?,?,?,?)',
                       (post_id, platform, mark, observed.isoformat(), json.dumps(shown, sort_keys=True)))
        db.execute('INSERT OR REPLACE INTO reader_runs VALUES(?,?)', (observed.isoformat(), since.isoformat()))
    return kept


def _words(post):
    meta = post.get('metadata') if isinstance(post.get('metadata'), dict) else {}
    link = meta.get('linkAttachment') if isinstance(meta.get('linkAttachment'), dict) else {}
    return ' '.join(v for v in (post.get('text'), link.get('url'), meta.get('firstComment'), meta.get('link')) if isinstance(v, str))


def pull(db, client, allowed, now=None):
    """One read through a client. A client that fails raises, and nothing is written."""
    now = now or dt.datetime.now(dt.timezone.utc)
    since = now - dt.timedelta(days=WINDOW_DAYS)
    return record(db, {'source': 'buffer', 'since': since.isoformat(), 'observed_at': now.isoformat(),
                       'posts': client.list_posts(status='sent', since=since.isoformat())}, allowed, now)


# ---------------------------------------------------------------------------
# What reads them.
# ---------------------------------------------------------------------------
def placements(db):
    """Every post as factory/loop.py takes it. A counted route puts it in the buy lane; without one it only builds audience.

    A family code names a gift, not an idea (engine/codes.py), so posts that share one are never versions of each other."""
    setup(db)

    def concept(r):
        name = loop.concept_of(r['family'])
        return name if name and not codes.RESERVED.match(name) else 'post-' + r['post_id']
    return [{'post_id': r['post_id'], 'platform': r['platform'], 'lane': 'buy' if r['family'] else 'viral', 'concept': concept(r), 'posted_at': r['posted_at']}
            for r in db.execute('SELECT * FROM reader_posts ORDER BY posted_at, post_id') if r['platform'] in loop.PLATFORMS]


def readings(db):
    """Every reading as loop.valid_reading takes it. The reader is Buffer, never the session that made the post."""
    setup(db)
    return [{'post_id': r['post_id'], 'platform': r['platform'], 'hours': r['hours'], 'source': 'buffer', 'verifier': loop.READER,
             'observed_at': r['observed_at'], 'counts': json.loads(r['counts_json'])}
            for r in db.execute('SELECT * FROM post_readings ORDER BY observed_at, post_id') if r['platform'] in loop.PLATFORMS]


def week(db, now):
    """The Order Loop's calls (factory/loop.py) on what was read, with the orders attribution credited to each family."""
    sales = attribution.latest(db)
    orders = [{'concept': f, 'tier': 'engine', 'orders': v['orders']} for f, v in ((sales or {}).get('families') or {}).items()]
    return {'read_at': last_read(db), 'placements': len(placements(db)), **loop.decide(placements(db), readings(db), orders, now)}


def last_read(db):
    setup(db)
    return db.execute('SELECT max(observed_at) FROM reader_runs').fetchone()[0]


def newest(db):
    """The latest reading that shows a number, per post, joined to the post."""
    setup(db)
    best = {}
    for r in db.execute('''SELECT p.*, r.hours, r.observed_at, r.counts_json FROM reader_posts p JOIN post_readings r
                           USING(post_id, platform) WHERE r.counts_json != '{}' ORDER BY r.hours'''):
        best[r['post_id'], r['platform']] = {**dict(r), 'counts': json.loads(r['counts_json'])}
    return list(best.values())


def _golives(db):
    """{a post's id or address on the platform: the go-live that released it}, from the autonomy loop's receipts."""
    out = {}
    for c in autonomy.claims(db):
        receipt = json.loads(c['receipt'] or '{}')
        out.update({receipt[k]: c['golive'] for k in ('reference', 'url') if receipt.get(k)})
    return out


def post_metrics(db, now):
    """The protocol's post_metrics rows (1.17.0): at most 60, newest first, null for a number Buffer did not show."""
    golives, rows = _golives(db), []
    for r in sorted(newest(db), key=lambda r: r['posted_at'], reverse=True):
        if instant(r['posted_at']) < now - dt.timedelta(days=WINDOW_DAYS):
            continue
        c = r['counts']
        rows.append({'proposal_id': golives.get(r['post_id']) or golives.get(r['url']), 'slot_id': 'buffer:' + r['post_id'], 'channel': r['platform'],
                     'posted_at': r['posted_at'], 'url': r['url'], 'measured_at': r['observed_at'], 'reach': c.get('reach'),
                     'sends': c.get('shares'), 'saves': c.get('saves'), 'likes': c.get('likes', c.get('reactions')), 'comments': c.get('comments')})
    return rows[:60]


def first_results(db):
    """The go-lives with a first number read, for the check-in that follows them (engine/autonomy.py `check_ins`)."""
    golives = _golives(db)
    return sorted({g for r in newest(db) if (g := golives.get(r['post_id']) or golives.get(r['url']))})


def factors(db):
    """The two forecast factors this reader knows (engine/forecast.py): {factor: (value, as_of, source)}."""
    setup(db)
    run = db.execute('SELECT * FROM reader_runs ORDER BY observed_at DESC LIMIT 1').fetchone()
    if not run:
        return {}
    at, out = instant(run['observed_at']), {}
    buy = {(p['post_id'], p['platform']) for p in placements(db) if p['lane'] == 'buy'}
    if instant(run['since']) <= at - dt.timedelta(days=7):  # the read reached back a whole week, so none found means none
        posted = [instant(p['posted_at']) for p in placements(db) if p['lane'] == 'buy']
        out['posts'] = (sum(at - dt.timedelta(days=7) < p <= at for p in posted), run['observed_at'], 'posts with a counted route, last 7 days, in Buffer')
    views = [r['counts']['views'] for r in newest(db) if (r['post_id'], r['platform']) in buy and 'views' in r['counts']
             and instant(r['posted_at']) > at - dt.timedelta(days=28)]
    if len(views) >= loop.MIN_MEASURED:
        out['views'] = (statistics.fmean(views), run['observed_at'], f'mean of {len(views)} posts with a counted route, last 28 days, in Buffer')
    return out


def lines(out):
    """The week's calls in plain words."""
    if not out['read_at']:
        return ['No post has been read here, so there is no winner and nothing to stop.']
    said = [f"Posts last read {out['read_at'][:16].replace('T', ' ')} UTC; {out['placements']} on record."]
    for w in out['winners']:
        said.append(f"Winner: {w['concept']} on {w['platform']}. Its next two versions held up.")
    for key, words in (('candidates', 'At or above the mark, waiting on their next two versions'), ('kills', 'Stop'), ('graduated', 'Brought a counted order'),
                       ('baseline', 'Too few like posts to compare yet'), ('unread', 'Unread, which is not zero')):
        if out[key]:
            named = sorted({k if isinstance(k, str) else f"{k['concept']} on {k['platform']}" for k in out[key]})
            said.append(f'{words}: {len(named)} ({", ".join(named[:5])}{", and more" if len(named) > 5 else ""}).')
    return said
