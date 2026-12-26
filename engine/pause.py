"""The pause the code reads (docs/GET-GOING.md, Step 8).

Ruling (Krish, 2026-12-20): "Heartside site is paused till further notice". `config/pause.json` holds
his words, the day and the one step that ends the pause. While it stands the Control Center report says
the pause first, proposes only that step, and holds everything else; the scheduled jobs keep reading,
drafting and reporting, each saying the pause in its headline. Nothing here posts, sends or spends, and
nothing here ends a pause: a session sets `paused` to false only with his words under `reopened`.

A file that cannot be read counts as a pause: a typing mistake must never put asks back on his list.
A root with no file has no pause; `growth.py --self-test` fails when this repository's own is missing.
"""
import datetime as dt
import json
from pathlib import Path
import re

PATH = 'config/pause.json'
SCHEMA = 'heartside-pause/1'
STEP = ('id', 'title', 'why', 'next_action', 'closes_when', 'close_event')
ID = re.compile(r'^heartside:pause:[a-z0-9][a-z0-9._-]{0,80}$')
EVENT = re.compile(r'^[a-z][a-z0-9_]{0,63}$')


def _day(value):
    try:
        return dt.date.fromisoformat(value).isoformat() == value
    except (TypeError, ValueError):
        return False


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def problem(doc):
    """Why this pause file cannot be trusted, or None."""
    if not isinstance(doc, dict) or doc.get('schema') != SCHEMA:
        return f'it is not a {SCHEMA} document'
    if not isinstance(doc.get('paused'), bool):
        return 'paused is true or false'
    if not _text(doc.get('words')) or not _day(doc.get('ruled_on')):
        return 'a pause carries his words and the day he said them'
    step = doc.get('reopen')
    if not isinstance(step, dict) or not all(_text(step.get(k)) for k in STEP):
        return 'reopen names the one step that ends the pause: ' + ', '.join(STEP)
    if not ID.match(step['id']) or not EVENT.match(step['close_event']):
        return 'reopen needs an id heartside:pause:<slug> and a lower_snake close_event'
    if len(step['title']) > 160 or len(step['why'] + step['next_action']) > 900 or len(step['closes_when']) > 500:
        return 'the reopening step is longer than a proposal may be'
    if not doc['paused']:
        reopened = doc.get('reopened')
        if not isinstance(reopened, dict) or not _text(reopened.get('words')) or not _day(reopened.get('on')):
            return 'only Krish ends a pause: record his words and the day under reopened'
    return None


def current(root):
    """The pause in force as {words, ruled_on, reopen, problem}, or None when there is none."""
    path = Path(root) / PATH
    if not path.exists():
        return None
    try:
        doc = json.loads(path.read_text(encoding='utf-8'))
        why = problem(doc)
    except (OSError, ValueError):
        doc, why = None, 'it could not be read'
    if why:
        return {'words': None, 'ruled_on': None, 'reopen': None, 'problem': why}
    if not doc['paused']:
        return None
    return {'words': doc['words'], 'ruled_on': doc['ruled_on'], 'reopen': doc['reopen'], 'problem': None}


def line(pause):
    """The sentence every report opens with."""
    if pause['problem']:
        return f'Treated as paused: {PATH} cannot be trusted ({pause["problem"]}), so nothing is proposed until a session mends it.'
    return f'Paused: "{pause["words"]}" (Krish, {pause["ruled_on"]}). No post, campaign or spend is proposed until he reopens it.'


def headline(pause, text):
    """A scheduled pack's headline with the pause said first."""
    return f'Paused by Krish on {pause["ruled_on"]}. {text}' if pause['ruled_on'] else f'Treated as paused. {text}'


def hold(pause, asks=0, creatives=0, recommendations=0):
    """The one hold for the pause, counting what waits behind it. Each count is what this run would have proposed from."""
    waiting = [f'{n} {one if n == 1 else many}' for n, one, many in (
        (asks, 'open ask', 'open asks'), (creatives, 'approved creative', 'approved creatives'),
        (recommendations, 'recommendation', 'recommendations')) if n]
    detail = line(pause) + (' Waiting behind it: ' + ', '.join(waiting) + '.' if waiting else ' Nothing waits behind it.')
    if pause['reopen']:
        detail += ' What clears it: ' + pause['reopen']['closes_when']
    return {'reason': 'Heartside is paused by Krish' if not pause['problem'] else 'The pause file cannot be trusted',
            'detail': detail[:1000]}


def step(pause):
    """The reopening step as one unwalled recommendation, or None. Unwalled, so it never becomes an ask on his list."""
    if not pause['reopen']:
        return None
    return {**{k: pause['reopen'][k] for k in STEP}, 'objective_key': None, 'target_url': ''}
