"""May this batch of posts go to the scheduler? Reads only; posts, schedules and approves nothing.

`python3 growth.py batch check FILE` refuses a batch (docs/GET-GOING.md, Step 9) unless every post in it:

  1. is a locked post. Its `spec` is a factory spec whose lock Krish gave (factory/locks/), unchanged since
     (`lock.fingerprint`), and the exact file going out, named by `media` and `media_sha256`, passes `lock.gate`:
     the media checks, the placement review, the independent reviewer and Krish's own yes where the ramp needs it.
     A spec with no lock is refused here, because `lock.check` alone says nothing about one;
  2. has a counted route to an order (`paths.audit`), and never sends a buyer to a "Link in bio" that is not on record,
     nor leaves a Facebook post without its own tracked link (`paths.dead_ends`), whatever other route it has;
  3. leaves its platform at five posts or fewer that New York day (Krish, 2026-10-29: "up to 5 posts a day per platform").

A batch is {"schema": "heartside-batch/1", "posts": [{"post_id", "platform", "due_at", "caption", "creative_id",
"link"?, "spec", "media", "media_sha256", "release", "review"}]}, paths relative to the repository. The plain list a
scheduler takes (docs/social/2026-11-18-buffer-week.json) can be read too, and is refused: it names no lock.

A check that cannot be made is a refusal, never a pass. While the shop is paused every batch is refused (engine/pause.py).
"""
import collections
import datetime as dt
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from . import paths, pause

SCHEMA = 'heartside-batch/1'
DAILY_CEILING = 5
NEW_YORK = ZoneInfo('America/New_York')
REASONS = {'unlocked': 'no lock on this exact post', 'unreviewed': 'the lock gate holds it', 'uncounted': 'no counted route to an order',
           'dead_end': 'the caption sends a buyer nowhere we can count',
           'undated': 'no usable due time', 'over_ceiling': f'more than {DAILY_CEILING} posts on one platform in a day',
           'repeated': 'the same post twice on one platform'}


def _text(value):
    return value.strip() if isinstance(value, str) else ''


def read(path):
    """The batch as normalised posts. A file with nothing to check is refused with a ValueError."""
    data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if isinstance(data, list):
        rows = [{**paths.batch_row(item), 'due_at': item.get('dueAt') or item.get('due_at')} for item in data]
    elif isinstance(data, dict) and data.get('schema') == SCHEMA and isinstance(data.get('posts'), list):
        rows = data['posts']
        if not all(isinstance(r, dict) and _text(r.get('platform')) and _text(r.get('post_id')) and isinstance(r.get('caption'), str) for r in rows):
            raise ValueError('every post in a batch needs a post_id, a platform and a caption')
    else:
        raise ValueError(f'a batch is a {SCHEMA} document or a list of posts')
    if not rows:
        raise ValueError('no posts to check')
    return [{**r, 'platform': r['platform'].strip().lower()} for r in rows]


def day_of(due_at):
    """The New York day a post goes out, or None. A time with no offset is not a time anyone agreed on."""
    try:
        moment = dt.datetime.fromisoformat(_text(due_at).replace('Z', '+00:00'))
    except ValueError:
        return None
    return moment.astimezone(NEW_YORK).date().isoformat() if moment.tzinfo else None


def _file(root, name):
    """A file inside the repository, or None. A batch never points the checks at a file elsewhere."""
    if not _text(name):
        return None
    path = (Path(root) / name).resolve()
    return path if path.is_file() and Path(root).resolve() in path.parents else None


def lock_problems(root, post, lock):
    """[(code, detail)] for one post's lock, its exact file and the gate over both."""
    spec_file = _file(root, post.get('spec'))
    if not spec_file:
        return [('unlocked', 'the post names no factory spec in this repository')]
    try:
        spec = json.loads(spec_file.read_text(encoding='utf-8'))
        held, _ = lock.lock_for(spec)
        if not held or held.get('status') != 'locked':
            return [('unlocked', f'{spec["id"]} has no lock in force')]
        if not lock.matches(spec, held['fingerprint']):
            return [('unlocked', f'{spec["id"]} has changed since Krish locked it')]
        media = _file(root, post.get('media'))
        if not media:
            return [('unreviewed', 'the file going out is not in this checkout, so nothing about it can be checked')]
        if hashlib.sha256(media.read_bytes()).hexdigest() != post.get('media_sha256'):
            return [('unreviewed', 'the file is not the one the batch names (its checksum differs)')]
        named = [str(_file(root, post.get(k)) or '') or None for k in ('release', 'review')]
        problems, _ = lock.gate(spec, str(media), *named)
    except Exception as error:  # a check that cannot be made is a refusal, whatever stopped it
        return [('unreviewed', f'the lock could not be checked ({type(error).__name__})')]
    return [('unreviewed', p) for p in problems]


def check(root, posts, already=None, registry=None, profiles=None, lock=None):
    """Every post with its problems, [(code, detail)]; none means it may be put in front of Krish.

    `already` counts posts that other batches put on a (platform, New York day), so two small batches cannot
    pass the ceiling between them."""
    if lock is None:
        from factory import lock
    profiles = paths.set_profiles() if profiles is None else profiles
    days = collections.Counter(already or {})
    for post in posts:
        days[post['platform'], day_of(post.get('due_at'))] += 1
    seen = collections.Counter((p['platform'], p['post_id']) for p in posts if p['post_id'])
    out = []
    for post, route in zip(posts, paths.audit(posts, registry, profiles)):
        day, problems = day_of(post.get('due_at')), lock_problems(root, post, lock)
        if route['path'] == 'none':
            problems.append(('uncounted', route['detail']))
        problems += [('dead_end', why) for why in paths.dead_ends(post, route['path'], profiles)]
        if day is None:
            problems.append(('undated', 'due_at needs a date, a time and an offset'))
        elif days[post['platform'], day] > DAILY_CEILING:
            problems.append(('over_ceiling', f'{days[post["platform"], day]} on {post["platform"]} on {day}'))
        if seen[post['platform'], post['post_id']] > 1:
            problems.append(('repeated', post['post_id']))
        out.append({'post_id': post['post_id'], 'platform': post['platform'], 'day': day, 'path': route['path'], 'problems': problems})
    return out


def render(checked):
    refused = [c for c in checked if c['problems']]
    lines = [f'{len(checked)} post(s): {len(checked) - len(refused)} ready, {len(refused)} refused']
    counts = collections.Counter(code for c in refused for code in {code for code, _ in c['problems']})
    lines += [f'  {counts[code]:4}  {REASONS[code]}' for code in REASONS if counts[code]]
    for c in refused:
        lines += ['', f'{c["post_id"] or "(no id)"} on {c["platform"]}, {c["day"] or "no day"}']
        lines += [f'  {detail}' for _, detail in c['problems']]
    return '\n'.join(lines)


def main(root, path):
    """0 every post may go to Krish, 1 the batch is refused, 2 the file cannot be read. A batch passes whole or not at all."""
    try:
        posts = read(path)
        checked = check(root, posts)
    except (OSError, ValueError, KeyError) as error:
        print(f'Not ready: {error}')
        return 2
    stopped = pause.current(root)
    if stopped:
        print(pause.line(stopped) + '\n')
    print(render(checked))
    refused = any(c['problems'] for c in checked)
    if stopped:
        print('\nThe batch is refused whole: nothing goes out while the shop is paused.')
        return 1
    print('\nThe batch is refused whole: fix or drop each post above.' if refused else
          '\nEvery post may be put in front of Krish. This check approves and schedules nothing.')
    return 1 if refused else 0
