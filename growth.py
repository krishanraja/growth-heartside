#!/usr/bin/env python3
"""The Heartside growth engine's one tool: stay current with the heartside
repository and the live store, check every draft against Heartside's house
rules, and leave a pack of drafts where Krish can work it.

Core commands use the standard library. Media also needs Pillow and FFmpeg.
Runs anywhere Python 3.9+ and git run (a Codex
session, a Cowork session, a Mac, a GitHub Action). Nothing here posts,
sends, comments, follows, DMs, orders or spends. The only writes are this
engine's own files under local/, plus a pack to Control Center once Control Center can keep Heartside's
packs apart from makeyourmindup's (see `post` below).

    python3 growth.py sync
        Read krishanraja/heartside as it is right now: the commit on main,
        what changed since the last sync, open pull requests, the canon
        documents its README tells every session to read, heartside's own
        NOW.md (read live, and fresh or unknown), and what is on sale in the
        live store. Prints that reading and keeps only the engine's input
        data (commit, canon and rules fingerprints, store, offers) in
        local/state/heartside.json. Heartside's status and plan are never
        stored anywhere here: its repository is the only reference for them
        (Ruling, Krish, 2026-10-22). Every job starts here.

    python3 growth.py now
        Heartside's NOW.md, read live from main, when it is fresh. Unknown
        when it cannot be read, or when a product commit (not automation such as
        docs(steward) or a heartbeat, and not a merge) landed after the latest
        commit that touched it.

    python3 growth.py canon [--full]
        The canon documents at the synced commit, in the order heartside's
        README gives them. --full prints them: the only source of brand and
        product facts besides the live store.

    python3 growth.py store
        What is on sale at heartside.io right now: title, price, link.

    python3 growth.py link URL CREATIVE_ID
    python3 growth.py link URL SLOT [--platform tiktok|instagram|facebook]
        The heartside.io url with the tracking every draft must carry, built
        from the creative id (PLAYBOOK.md, "Every tracked link"). A sprint
        slot id (S01, V001) resolves through its manifest in
        factory/sprints/ to the slot's creative id on that platform (the
        slot's first platform when none is named).

    python3 growth.py paths SCHEDULE.csv|BATCH.json
        Each scheduled post's counted path to an order (tracked link, registered
        code, tracked profile link, or none) and the tracked profile URLs Krish
        can set. Exits non-zero while any row has no counted path, or when
        the file holds no posts. Read only.
    python3 growth.py batch check BATCH.json
        May this batch go to the scheduler? Refused whole unless every post is a
        locked post whose exact file passes lock.py gate, has a counted route to
        an order, and leaves its platform at five posts or fewer that New York
        day (engine/batch_gate.py). Exits 1 when refused, 2 when unreadable.
        Read only: it approves and schedules nothing.
    python3 growth.py codes [MANIFEST]
        Drafts the post-family discount code names for a sprint's buy and
        signature slots, as tracking words with no discount, and the
        config/codes.json families they would add. Prints only: switching a
        code on is Krish's, in Shopify (docs/briefs/2026-11-10-codes-biolink-survey.md).

    python3 growth.py check PACK.json
        Heartside's house rules on every draft, the creative ids and links,
        and that the pack was written against today's heartside (no canon
        change since the sync it names). Exit 1 names everything wrong. It
        also holds every caption to the claims table, refuses one that shares
        an eight-word run with the local swipe file (local/swipe/swipe.jsonl;
        absent means skipped, and it says so), and checks each variation set.

    python3 growth.py claims
        What a caption may claim, given that any caption can be boosted as it
        stands (docs/PAID-BOOSTS.md, "Captions a boost may promote").

    python3 growth.py post PACK.json
        Checks, then stores the pack. Until Control Center keeps a venture
        on each pack, it goes to local/packs/ and is printed in full, never
        to Control Center (where it would replace makeyourmindup's pack for
        the same day and kind).

    python3 growth.py read [--days 7] [--kind daily]
        The packs already stored, newest first (for the Sunday report).

    python3 growth.py doctor
        Is this machine ready? Exit 1 names what is not, with the fix.

    python3 growth.py --self-test

    python3 growth.py floor [--format still]
        What Krish rejected, in his words, and the check each rejection added.
    python3 growth.py still roll|reserve|review|check
        A generated dog still: roll its prompt (factory/dog_roll.py, sent to
        the generator untouched), reserve its credits through the provider
        ledger, bind the independent review, and check it against the floor
        before it reaches Krish's review board (factory/README.md,
        "Generated dog stills"). Nothing here generates or spends.

    python3 growth.py readiness
    python3 growth.py render campaigns/waits-at-the-door.json
    python3 growth.py metrics import local/metrics/report.json
    python3 growth.py creatives list
    python3 growth.py cc run [--mode live]
        See docs/ENGINE.md for production, the local ledger and report windows.

A pack file:
    {"pack_date": "2026-10-19", "kind": "daily", "venture": "heartside",
     "heartside_sha": "<the sha sync printed>",
     "headline": "Monday: 1 Reel brief, 3 native editions, 2 Pins",
     "items": [{"platform": "instagram", "creative_id": "IG_EMO_REEL_C01_H03_V1_20261019",
                "target_url": "", "target_name": "", "why": "...", "text": "..."}],
     "numbers": null, "link": null}
An item that is one of a set of caption variations also carries
    "variation": {"set": "<name>", "angle": "...", "hook": "...", "reader": "...", "borrowed": "SW-004"}
where borrowed is the id of the swipe entry whose pattern it used, never a name.

Kinds: daily, radar, numbers, partners, conversion, report, answers.
Environment: GITHUB_TOKEN (optional, raises GitHub's read limit),
GROWTH_ENGINE_TOKEN (only once Control Center takes Heartside packs),
CONTROL_CENTER_ENGINE_TOKEN (the growth engine protocol bearer, used only by
`growth.py cc`; see docs/ENGINE.md), CONTROL_CENTER_URL (default
https://controlcenter.krishraja.com).
"""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

from engine import offers

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = 'krishanraja/heartside'
BRANCH = 'main'
STORE = 'https://heartside.io'
# The public homepage leads into the V3 gift journey: hs3-chat's config marked the chat
# homepage of 19 Oct, and hs-journey's has marked it since the homepage became the journey
# on 29 Oct (heartside shopify/templates/index.json, 3df57cc). Either one is V3; reading
# only the first held conversion editions from 29 Oct to 12 Nov for a public homepage.
HOMEPAGE_V3_MARKERS = ('data-hs3-config', 'data-hsj-config')


def v3_homepage(page):
    """True when the public homepage is the V3 gift journey, by its section's config marker."""
    return any(marker in page for marker in HOMEPAGE_V3_MARKERS)
RAW = 'https://raw.githubusercontent.com/' + REPO
API = 'https://api.github.com/repos/' + REPO
BASE = os.environ.get('CONTROL_CENTER_URL', 'https://controlcenter.krishraja.com').rstrip('/')
UA = {'User-Agent': 'growth-heartside (+https://github.com/krishanraja/growth-heartside)'}
LOCAL = os.path.join(HERE, 'local')

KINDS = ('daily', 'radar', 'numbers', 'partners', 'conversion', 'report', 'answers')
PLATFORMS = ('instagram', 'facebook', 'tiktok', 'pinterest', 'youtube', 'google', 'email', 'store',
             'reddit', 'creator', 'other')

# ---------------------------------------------------------------------------
# What heartside says every session must read. The README's "Picking this up?"
# line names the canon in order of authority. The newest dated handover in
# docs/ (e.g. docs/COWORK-HANDOVER-2026-10-15.md) is added after it, because
# sessions write those before the README catches up. These are always added.
# ---------------------------------------------------------------------------
ALWAYS_CANON = ('README.md', 'design/CANVA-SOURCES.md', 'shopify/README.md')
FALLBACK_CANON = ('docs/NORTH_STAR.md', 'docs/SCOPE.md', 'docs/ECONOMICS.md', 'docs/SYNC.md')
HANDOVER = re.compile(r'^(?:[A-Z0-9]+-)*HANDOVER-(\d{4}-\d{2}-\d{2})[\w-]*\.md$')
# Files the rules are read from that are not reading for a session: NOW.md is
# heartside's status (read live, never stored), and the text workflow builder
# holds the voice Buddy and the gift lines are written in.
RULE_FILES = ('NOW.md', 'n8n/build.mjs')

# The sections of heartside's sources that the RULES below were written from,
# with their fingerprint at heartside commit 54b6b0e (29 Oct 2026, after the 27
# October relaunch moved V3, HANDOFF and POSITIONING into docs/history/), and
# VOICE and DOG_VOICE at 93780ae (2 Nov 2026: hilarious lines land a punchline,
# over_the_top gift lines may tease the person's habits, a reading age of 12,
# each archetype's comic character, the meaning line at 44 characters). If any
# section changes, or stops being canon, no pack passes until a person reads
# the new words and updates RULES and RULES_BASIS in an interactive session.
# Reviewed at 8e04dba (4 Nov): distinct Roast and Hilarious gift tones, sourced breed facts,
# background photo validation and optional gifts. The house copy checks below still apply.
# Reviewed at b4897a6 (6 Nov): DOG_VOICE replaces the coffee/bone contrast example
# with the asleep/standing-up example. The plain-language rule is unchanged;
# examples remain prohibited as reusable copy. No enforcement change is needed.
# Reviewed on 30 Dec 2026: the shop's $50,000 is now due 29 March 2027, this engine's own date, with new
# weekly steps (Ruling, Krish, 2026-12-30). The metric and the copy checks are unchanged.
# A prefix that is not a heading names a code or front-matter line: the block
# runs to its closing bracket, or is that one line.
RULES_SOURCES = (
    ('docs/NORTH_STAR.md', '## The number'),                   # the metric and ladder reports use
    ('docs/SCOPE.md', '## Non-negotiable instructions'),       # Buddy, US spelling, no em dash or !, no invented proof
    ('docs/ECONOMICS.md', '## Current owner ruling'),          # 30% net floor; the live offers; new offers gated
    ('NOW.md', 'never_publish:'),                              # what never appears in public
    ('n8n/build.mjs', 'const VOICE = ['),                      # Buddy's voice and hype words
    ('n8n/build.mjs', 'const DOG_VOICE = ['),                  # the gift lines: the dog talking, worn lines
)
RULES_BASIS = {
    'docs/NORTH_STAR.md ## The number': '83d55ef2d7f6f0c1',
    'docs/SCOPE.md ## Non-negotiable instructions': '3fc383c18c2642c1',
    'docs/ECONOMICS.md ## Current owner ruling': 'a8cea2c24b9f1ce4',
    'NOW.md never_publish:': 'ce87743276e56558',
    'n8n/build.mjs const VOICE = [': '82fa7a74ed529f65',
    'n8n/build.mjs const DOG_VOICE = [': 'a1735f7777a1f2ba',
}

# ---------------------------------------------------------------------------
# Heartside's house rules, from the sections above. Each line says where.
# ---------------------------------------------------------------------------
EM_DASH = re.compile('\u2014')                                    # SCOPE 10, VOICE, DOG_VOICE
BANNED = ['elevate', 'unleash', 'must-have', 'must have', 'game-changer', 'game changer',
          'fur baby', 'furbaby', 'fur-baby', 'fur babies']        # VOICE (n8n/build.mjs)
SLOP = ['delve', "in today's", 'in a world where', "it's worth noting", 'seamless', 'unlock',
        'harness', 'leverage', 'robust', 'tapestry', 'realm', 'cutting-edge', 'revolutionize',
        'transformative', 'synergy', 'buckle up', 'look no further', 'a testament to']  # Krish's kill list
NOT_BUT = re.compile(r"\b(?:it'?s|this is|that'?s)\s+not\s+(?:just\s+|only\s+|about\s+)?[^.;:!?]{1,60}[,;]\s*(?:it'?s|but)\b"
                     r"|\bisn'?t\s+(?:just|only)\b", re.I)           # AGENTS.md rule 5
RETIRED = [  # the retired lines kept from POSITIONING 3 and V3 2 (now in heartside's docs/history/), SCOPE 5, DOG_VOICE
    (re.compile(r'written by (?:your|the|a) dog', re.I), '"written by your dog" is retired (dogs can\'t write; gifts are FROM the dog)'),
    (re.compile(r"now it'?s in writing", re.I), '"Now it\'s in writing" is retired'),
    (re.compile(r'your dog has notes(?!\w)', re.I), '"Your dog has notes" is retired as a headline and undecided as a sign-off: ask Krish (the handle @yourdoghasnotes is fine)'),
    (re.compile(r'annual review|performance review|body double|areas? for improvement', re.I), 'names a product or the HR joke retired at the v3 launch'),
    # DOG_VOICE (Krish, 20 Oct): gift lines are the dog talking (I is the dog, you is the person); the
    # third-person lines no longer print, so showing them as a gift's words misstates the product
    (re.compile(r"waits at the door for you|steals your side of the bed|lives for our morning walks|your shadow, always|always happy to see you|likes any time with you best", re.I),
     'quotes a retired third-person gift line: gifts now speak as the dog ("I hear your car before anyone else does.")'),
    # POSITIONING 3 (21 Oct): the one-line offer for the retired v2 range
    (re.compile(r'posters?, ornaments? (?:and|&) pillows?', re.I), 'the retired one-line offer: Heartside now sells a mug, a blanket and a portrait from the dog'),
    # SCOPE 5 (27 Oct): the host is Buddy everywhere; Biscuit is retired
    # A customer's dog may be called Biscuit ("Love, Biscuit"), so only host uses are refused (from PR #21).
    (re.compile(r"^\s*biscuit\s*:|\b(?:tell|ask|meet|chat with)\s+biscuit\b|\b(?:i'?m|i am)\s+biscuit\b"
                r"|\bbiscuit,?\s+(?:our|the|heartside'?s)\b|\b(?:our|heartside'?s)\s+(?:[\w-]+\s+){0,3}biscuit\b", re.I | re.M),
     'names Biscuit, the retired host: the host is Buddy everywhere (SCOPE 5)'),
    # DOG_VOICE: the worn lines
    (re.compile(r"\byou'?re welcome\b|\bit isn'?t close\b|\bnot sorry\b|\bobviously\b|\bthat'?s the deal\b|\bthat'?s the rule\b|\bthe whole list\b|\bin this economy\b", re.I),
     'uses a worn line heartside bans (you\'re welcome, it isn\'t close, not sorry, obviously, that\'s the deal, that\'s the rule, the whole list, in this economy)'),
]
# VOICE and DOG_VOICE: never clipped fragments stacked together ("Run. Walk. Fetch. Legend.").
def stacked(line):
    """True when a line holds two sentences in a row of three words or fewer."""
    parts = [p.strip(' "\'\u201c\u201d()') for p in re.split(r'(?<=[.?!])\s+', line.strip())]
    short = [bool(p) and p[-1:] in '.?!' and len(p.split()) <= 3 for p in parts]
    return any(a and b for a, b in zip(short, short[1:]))


# Invented time limits (SCOPE 10): "today only", "this weekend only", "Black Friday only", "for the next 2 hours".
EVENT = r'(?:black friday|cyber (?:monday|week(?:end)?)|bfcm)'
TIME_LIMIT = (r'\b(?:today|tonight|(?:this |the )?weekend|this (?:week|month)|' + EVENT
              + r'|(?:\d+|one|two|three|four|five|six|seven) (?:hours?|days?)) only\b'
              r'|\bfor the next (?:\d+|one|two|three|four|five|six|twelve|few) (?:hours?|days?|minutes?)\b'
              r'|\blimited[- ]time\b')
FAKE_PROOF = [  # SCOPE 10: no invented reviews, sales or approvals
    (re.compile(r'sold out|only \d+ left|selling fast|hurry|last chance|ends (?:tonight|soon|today)|while (?:supplies|stocks?) last|countdown|'
                + TIME_LIMIT, re.I),
     'invented scarcity or urgency (only a real, confirmed order-by date is allowed)'),
    (re.compile(r'best[- ]?sell(?:er|ing)|#1\b|number one|\u2605|5[- ]star|five[- ]star|\d+ reviews|happy customers|customers love|thousands of|loved by'
                r'|\b\d(?:\.\d)?\s?stars?\b|\b(?:over|more than) \d[\d,]* (?:[\w-]+ ){0,2}(?:parents|owners|customers|people|buyers|families|orders|homes)\b', re.I),
     'claims proof Heartside does not have (no invented reviews, ratings, rankings or customer counts)'),
    (re.compile(r'~~|\bwas \$\d|\bregularly \$\d', re.I), 'a strike-through or "was" price'),
]
# heartside's canon on what the product is and what we may claim (heartside README.md and docs/SELLING.md, "Promises
# we can make" and "Claims we must not make (yet)"; Ruling, Krish, 2026-10-31: every gift is artwork only, the note
# comes in the box). Every rule is read one sentence at a time, and never across a full stop, "?" or "!".
GIFT = r'(?:mug|blanket|portrait|print|gift)s?'
POSSESSIVE = r"(?:(?:a|the|your|their|my|his|her|its)\s+)?(?:(?:dog|dog's|dog\u2019s|pup's|pup\u2019s)\s+)?(?:short\s+|own\s+)?"
OWNER = r"(?:(?:a|an|the|your|their|my|his|her|its|each|every|any)\s+)?(?:[\w'\u2019]+\s+){0,2}?"
WORDS = r'(?:words?|note|message|quote|poem|text|lines?|letter)'
# Never "lines": "A portrait with bold lines" is the painting.
WORDS_ANY = r'(?:words?|notes?|messages?|quotes?|poems?|texts?|letters?|captions?|names?|sayings?)'
# Placed on a gift: never "line", which on a mug or a portrait is the painting ("Every line on the portrait is painted").
WORDS_PLACED = r'(?:words?|notes?|messages?|quotes?|poems?|texts?|letters?|captions?|names?|sayings?)'
# Placed "on it" or "on them": only these, never a name ("The blanket? My name is on it now.").
WORDS_ON_IT = r'(?:words?|notes?|messages?|texts?|quotes?)'
QUOTE = '["\u201c\u2018\']'
# "on the mug", "on the front of the mug", "on her coffee mug"
ON_GIFT = r'on\s+(?:the\s+(?:front|back|side|bottom|top|base|rim|handle|corner)\s+of\s+)?' + OWNER + GIFT
ON_IT = r'on\s+(?:it|them)'
PLACED = r'(?:printed|written|engraved|embroidered|goes|go|lives|sits?|is|are|put|there)\s+(?:right\s+)?'
IN_THE_BOX = re.compile(r'\bin(?:side)? (?:the|every|each|your) box\b|packing slip|digital card|\bon (?:a|the) (?:card|slip)\b'
                        r'|\bword[- ]free\b|\b(?:no|without(?: any)?|never)\s+words?\b|\bartwork only\b'
                        r'|\b(?:says?|reads?)\s+nothing\b', re.I)
# A sentence that names the note or the card and says it comes in the box, on the packing slip or on the digital card
# is about the note, so its "signed "Love, Kuku" with a paw" is the note's (heartside docs/GEO-AEO.md, the proof points).
NOTE_IN_BOX = re.compile(
    r'\b(?:notes?|cards?)\b[^\n]{0,80}?\b(?:comes?|travels?|arrives?|ships?|goes|go|is|are|rides?|sits?|waits?)\s+'
    r'(?:\w+\s+){0,2}?(?:in(?:side)?\s+(?:the|every|each|your)\s+box|on\s+(?:the|a)\s+packing\s+slip'
    r'|(?:on|as)\s+(?:a|the)\s+(?:free\s+)?digital\s+card)\b', re.I)
GIFT_WORD = re.compile(r'\b' + GIFT + r'\b', re.I)
SIGNED = re.compile(r'(?:signed|inscribed)\b', re.I)
WITH_NOTE = re.compile(r'\b(?:ships?|comes?|arrives?|travels?)\s+with\s+(?:a|the|its|your)\s+(?:short\s+|free\s+)?(?:note|card)\b', re.I)
# An FAQ yes-or-no question about the product ("Is there text on the mug? No."); never a pitch ("Want ... on the mug?").
FAQ_QUESTION = re.compile(r'^\W*(?:is|are|does|do|did|can|could|will|would|has|have)\b', re.I)
WORDS_ON_GIFT = re.compile(
    r'\bon ' + OWNER + GIFT + r'\s*[:,\u2014-]\s*' + QUOTE
    + r'|^\W*(?:\w+\s+)?' + GIFT + r'\s*:\s*' + QUOTE
    + r'|\b' + WORDS_PLACED + r'\b[^.;\n]{0,40}?\b' + PLACED + ON_GIFT + r'\b'
    + r'|\b' + WORDS_ON_IT + r'\b[^.;\n]{0,40}?\b' + PLACED + ON_IT + r'\b'
    + r'|\b' + WORDS_PLACED + r'\s+' + ON_GIFT + r'\b'
    + r'|\b' + WORDS_ON_IT + r'\s+' + ON_IT + r'\b'
    + r'|\b' + WORDS_PLACED + r'\b[^.;\n]{0,30}?\b(?:across|along|around|under|beneath|below|above)\s+(?:the|your|its|their)\s+'
      r'(?:bottom|top|front|back|side|rim|handle|painting|picture|image|art|artwork)\b'
    + r'|\b(?:print|write|engrave|embroider|put)s?\s+' + OWNER + WORDS_PLACED + r'\s+' + ON_GIFT + r'\b'
    + r'|\bprinted (?:with|on) ' + POSSESSIVE + WORDS + r'\b'
    + r'|\b(?:printed|engraved|embroidered|signed|inscribed)\s+(?:with\s+)?' + OWNER + r'(?:' + WORDS_ANY + r'\b|' + QUOTE + r')'
    + r'|\b' + GIFT + r'\s+(?:(?:covered|filled|decorated|personali[sz]ed)\s+(?:in|with)|with|featuring|carrying|has|have)\s+'
    + OWNER + WORDS_ANY + r'\b'
    # "a mug that says", or the gift says a quotation; never "The mug says it all."
    + r'|\b' + GIFT + r'\s+(?:that\s+(?:says|reads)\b|(?:says|reads)\s*[:,]?\s*' + QUOTE + r')'
    + r'|\b' + GIFT + r' (?:also )?carr(?:y|ies) (?:a |the )?(?:short )?' + WORDS + r'\b', re.I)
# Delivery. Only heartside's two Christmas lines are promises: "order by December 4 for delivery by Christmas to a US
# address", and "an order placed on December 4 arrives by December 22". The anchor counts only inside its own
# sentence: the canon phrase is cut out, and any other promise left, or a word that widens it, refuses.
# heartside closed Christmas 2026 (SELLING.md: "Promise no Christmas delivery"), so while this is False both lines are
# refused too. Open it only when SELLING.md publishes a new order-by date, and change the dates below in the same commit.
CHRISTMAS_OPEN = False
CANON_XMAS = re.compile(
    r'\border(?:ed)? by dec(?:ember)?\.? ?4(?:th)?\b(?:,? for (?:delivery by )?christmas\b)?(?: to a us address\b)?'
    r'|\ban order placed (?:on|by) dec(?:ember)?\.? ?4(?:th)?,? arrives by dec(?:ember)?\.? ?22(?:nd)?\b', re.I)
ORDER_BY_DEC4 = re.compile(r'\border(?:ed|s)?\b[^.\n?!]{0,30}\b(?:by|on|before) dec(?:ember)?\.? ?4(?:th)?\b(?!\s*or\b)', re.I)
NOT_ANCHORED = re.compile(r"\b(?:didn'?t|did not|don'?t|not|never|miss\w*|forg[eo]t\w*|after|unless)\b[^.\n?!]{0,25}$", re.I)
NO_GUARANTEE = re.compile(r'\b(?:not|no|never|without)\s+(?:a\s+|any\s+)?guarantee[ds]?\b', re.I)
XMAS_DATE = r'(?:christmas(?: eve| day)?|xmas|dec(?:ember)?\.? ?22(?:nd)?\b)'
DATE = r'(?:christmas(?: eve| day)?|xmas|the holidays?|the 2[0-5](?:th)?\b|dec(?:ember)?\.? ?\d{1,2}(?:st|nd|rd|th)?\b|tomorrow)'
BY_DATE = re.compile(
    r'(?<!santa )\b(?:arriv(?:es|ing|e)|deliver(?:ed|s|y)?|ships?|shipped|get it|gets? there|be there|under the tree)\b'
    r'[^.\n]{0,30}?\b(?:by|before|in time for|on)\s+(' + DATE + r')'
    r'|\bin time for (christmas(?: eve| day)?|xmas|the holidays?)\b', re.I)  # "In time for Christmas.", "make it in time for"
BY_THE_NTH = re.compile(r'\b(?:by|before)\s+the\s+2\d(?:st|nd|rd|th)\b(?!\s+[a-z])'  # "at the latest by the 20th"; never "by the 20:10 UTC"
                        r'|\b(?:by|before)\s+the\s+2\d\b(?=\s*(?:[.,;:!?)](?!\d)|$|of\b))', re.I)
DELIVERY_PROMISE = re.compile(
    r'\bguarantee[ds]?\b[^.\n]{0,40}\b(?:deliver|arriv|christmas|holiday|in time|ship)'
    r'|\b(?:deliver\w*|arriv\w*|ship\w*|christmas|holiday)\b[^.\n]{0,40}\bguarantee'
    r'|\b(?:delivered|arrives?) tomorrow\b'
    r'|\b(?:order|last order)\w*\b[^.\n]{0,40}\bdec(?:ember)?\.? ?(?:[5-9]|[12]\d|3[01])(?:st|nd|rd|th)?\b(?!:)'
    r'|\b(?:ships?|arriv\w*|deliver\w*|get it)\s+(?:in|within)\s+(?:\d+|one|two|three|four|five)\s+(?:business\s+)?(?:hours?|days?)\b'
    r'|\b(?:\d+|one|two|next|same)[- ]day (?:shipping|delivery)\b'
    r'|\bunder the tree (?:in|on) time\b|\bin time for christmas,? guaranteed\b', re.I)
# Words that widen the canon Christmas line in its own sentence ("Order by December 4, and later orders arrive too").
SHAKY = re.compile(r'\b(?:still (?:arriv|deliver|ship|make|get)\w*|even (?:if|after|when|late)\b|anyway|regardless|later'
                   r'|late orders?|orders? (?:placed |made )?(?:late|after)|any order|every order|next week|no matter'
                   r'|wherever|or later|guarantee\w*|anywhere|worldwide)\b', re.I)
# Shipping is to US addresses only (SELLING.md, "Claims we must not make").
OUTSIDE_US = re.compile(
    r'\b(?:ship\w*|deliver\w*|send\w*|arriv\w*|post\w*)\b[^.\n]{0,40}\b(?:worldwide|internationally|international|overseas|abroad'
    r'|anywhere in the world|canada|mexico|the uk|united kingdom|britain|europe|australia|new zealand)\b'
    r'|\b(?:worldwide|international|global|overseas)\s+(?:shipping|delivery)\b|\bwe ship (?:everywhere|anywhere)\b', re.I)
# Percentages. A percentage is a sale claim only when its sentence says so (off, save, discount, deal, sale, price,
# bundle, code): "100 percent chance through March" and "I'm 100% sure" are not offers. In a sale, only the permanent
# bundle saving, each with its own count: two gifts save 15%, three or more save 20%, with no time limit.
PCT = r'\s?(?:%|percent\b|per cent\b)'
PERCENT_ANY = re.compile(r'\d\s?%|\bper\s?cent\b', re.I)
TWO = r'(?:any |a pair of )?(?:two|2)(?: gifts?)?'
THREE = r'(?:any )?(?:three|3)(?: or more(?: gifts)?| gifts|\+)'
SAVES = r'(?:and\s+)?(?:always\s+|automatically\s+)?(?:save|saves|get|gets)\s+'
# The tier said as a question and its answer ("Three or more gifts? Save 20%.") reads as one sentence.
BUNDLE_TIER = re.compile(
    r'\b15' + PCT + r' (?:off|on) ' + TWO + r'\b'
    + r'|\b(?:bundle |buy |add )?' + TWO + r'[?,]?\s+' + SAVES + r'15' + PCT + r'(?: off)?'
    + r'|\b(?:two|2) gifts[?,]\s+15' + PCT + r'(?: off)?'
    + r'|\bsave 15' + PCT + r' (?:on|with|when you buy) ' + TWO + r'\b'
    + r'|\b(?:add )?a second gift,? ' + SAVES + r'15' + PCT
    + r'|\b20' + PCT + r' (?:off|on) ' + THREE + r'\b'
    + r'|\b(?:bundle |buy |add )?' + THREE + r'[?,]?\s+' + SAVES + r'20' + PCT + r'(?: off)?'
    + r'|\b(?:three|3) or more(?: gifts)?[?,]\s+20' + PCT + r'(?: off)?'
    + r'|\bsave 20' + PCT + r' (?:on|with|when you buy) ' + THREE + r'\b', re.I)
SALE_CUE = re.compile(r'\b(?:off|save[sd]?|saving|savings|discount\w*|deals?|sales?|prices?|priced|bundles?|coupons?|promo\w*|codes?)\b', re.I)
SALE_LIMIT = re.compile(  # a time limit or a scope that is not the bundle
    r'\b(?:today|tonight|tomorrow|(?:this |the )?weekend|this (?:week|month)|for the next|until|till|ends?|ending'
    r'|expires?|(?:\d+|one|two|three|a few)\s+(?:more\s+)?(?:hours?|days?|minutes?)\s+(?:only|left)|limited|' + EVENT
    + r'|sitewide|site-wide|store-?wide|everything|entire|whole)\b', re.I)
PCT_RANGE = re.compile(r'\b15' + PCT + r'?\s*(?:to|-|or|and)\s*20' + PCT, re.I)  # "Bundles save 15 to 20%."
PCT_NUMBER = re.compile(r'(\d+(?:\.\d+)?)\s?(?:%|per\s?cent\b)|\b([a-z]+)\s(?:percent|per\s?cent)\b', re.I)
NUMBER_WORDS = {'fifteen': '15', 'twenty': '20'}
TIER_COUNT = re.compile(  # "two gifts", "a second gift", "three or more"; never "2 more" or "2 hours"
    r'\b(?:(two|2|a pair of|a second)|(three|3|a third)(?:\+|\s+or\s+more)?)\b(?!\s?(?:%|percent|per\s?cent))'
    r'(?!\s+(?:more|hours?|days?|minutes?|weeks?|business|ways?|of|times?|people|dogs?|to\s+\d)\b)', re.I)


def _percent_problem(sentence):
    """True when a sentence states a sale percentage that is not the bundle saving with its own count."""
    if not PERCENT_ANY.search(sentence) or not SALE_CUE.search(sentence):
        return False
    if SALE_LIMIT.search(sentence):
        return True
    if PCT_RANGE.search(sentence):
        if not re.search(r'\bbundles?\b', sentence, re.I):
            return True
        sentence = PCT_RANGE.sub(' ', sentence)
    pcts = [NUMBER_WORDS.get((m.group(2) or '').lower(), m.group(1) or m.group(2)) for m in PCT_NUMBER.finditer(sentence)]
    counts = ['15' if m.group(1) else '20' for m in TIER_COUNT.finditer(sentence)]
    # Read in order: the first percentage goes with the first count ("15% off two gifts, 20% off three").
    return bool(pcts) and pcts != counts


SENTENCE = re.compile('(?<=[.!?\\n])\\s+|(?<=[.!?]["\u201d\'\u2019])\\s+')
CLAUSE = re.compile(r'[;,]\s+|\s+(?:and|plus|but)\s+', re.I)
DASHES = re.compile('[\u2010-\u2013]')  # hyphen, non-breaking hyphen, figure dash, en dash
H = r'hand[\s-]?'
HY = r'[\s-]'
DEAL_CUE = r'(?:\d\s?%|\boff\b|\bsave[sd]?\b|\bsavings?\b|\bdeals?\b|\bsales?\b|\boffers?\b|\bspecials?\b|\bdiscount\w*)'
# The broader words are claims only about a product: "The softest spot on the couch is mine." is the dog talking.
PRODUCT = re.compile(r'\b(?:mug|blanket|portrait|(?<!paw )print|gift|sherpa|canvas|frame|ceramic|card)s?\b', re.I)
HANDMADE = 'says handmade or hand-painted: the painter is an AI artwork system (heartside SELLING.md)'
QUALITY = 'claims physical quality heartside has not inspected yet (say "printed and shipped by Printful"; SELLING.md)'
CLAIMS = [
    (re.compile(r'\b' + H + r'(?:made|crafted|painted|drawn|illustrated|sketched|finished)\b'
                r'|\b(?:made|painted|drawn|illustrated|sketched|crafted|finished) by hand\b', re.I), HANDMADE),
    (re.compile(r'\b(?:gallery|museum|heirloom|highest|top|professional|high|premium|superior|archival)' + HY
                + r'?(?:quality|grade|worthy)\b|\bheirloom\b'
                r'|\bpremium' + HY + r'(?:sherpa|blanket|print|mug|ceramic|canvas|paper|frame|quality|materials?)\b'
                r'|\barchival\b'
                r'|\bdurab(?:le|ility)\b|\blong' + HY + r'?lasting\b|\b(?:built|made) to last\b'
                r'|\blasts? (?:a lifetime|forever|for (?:years|decades))\b'
                r'|\b(?:dishwasher|microwave|machine)' + HY + r'(?:safe|friendly)\b|\b(?:fade|chip|scratch|stain)' + HY + r'?(?:proof|resistant)\b'
                r"|\b(?:colou?rs?|print|ink|painting|portrait|mug|blanket|it|they|this|these)s? (?:that |which )?"
                r"(?:won\W?t|will never|never|don\W?t) (?:fade|pill|chip|crack|peel)s?\b"
                r'|\bstays? (?:bright|vibrant) wash after wash\b', re.I), QUALITY),
    (re.compile(r'\b(?:black friday|cyber (?:monday|week(?:end)?)|bfcm|holiday|christmas)\s+(?:deal|sale|special|offer|discount|doorbuster|savings?)s?\b'
                r'|\b' + EVENT + r'\b[^.?!\n]{0,40}?' + DEAL_CUE + r'|' + DEAL_CUE + r'[^.?!\n]{0,40}?\b' + EVENT + r'\b'
                r"|(?<!go )(?<!goes )(?<!went )(?<!not )(?<!isn't )(?<!isn\u2019t )(?<!is not )\bon sale\b"
                r'|\bflash sale\b|\bsale ends\b|\bdoorbusters?\b|\bbiggest sale\b'
                r'|\b(?:big|huge|massive|sitewide|site-wide|store-?wide|weekend|seasonal|clearance|special|limited[- ]time)\s+(?:sale|deal|offer)s?\b'
                r'|\bdeals? of the (?:day|week)\b|\bsave big\b|\bbogo\b|\bbuy one,? get one\b|\bhalf (?:off|price)\b'
                r'|\bprice (?:drop|cut)s?\b|\bfree gift with\b', re.I),
     'deal or sale wording with no live time-limited offer: the bundle saving is permanent, so it is never a deal'),
]
CLAIMS_ABOUT_A_PRODUCT = [
    (re.compile(r'\b(?:human|real)\s+(?:artists?|illustrators?|painters?)\b|\billustrators?\b|\bartisan', re.I), HANDMADE),
    (re.compile(r'\b(?:luxur(?:y|ious)|heavy' + HY + r'?(?:weight|duty)|softest)\b|\bfor generations\b', re.I), QUALITY),
]


def _words_excused(sentence, match):
    """A words-on-a-gift match is excused by a question (an FAQ), by a box or "no words" phrase in its own clause, or,
    when neither the match nor its clause before it names a gift ("Each mug is signed ..." does), by a sentence that
    says the note or the card comes in the box."""
    if sentence.rstrip().endswith('?') and FAQ_QUESTION.match(sentence):
        return True
    cuts = [0] + [c.end() for c in CLAUSE.finditer(sentence)] + [len(sentence)]
    lo = max(b for b in cuts if b <= match.start())
    hi = min(b for b in cuts if b >= match.end())
    if any(lo <= b.start() and b.end() <= hi for b in IN_THE_BOX.finditer(sentence)):
        return True
    if SIGNED.match(match.group(0)) and IN_THE_BOX.search(sentence) and (
            WITH_NOTE.search(sentence) or not GIFT_WORD.search(sentence[lo:match.start()])):
        return True  # "Every mug ships with a note signed "Love, Kuku" with a paw, in the box."
    return bool(NOTE_IN_BOX.search(sentence)) and not GIFT_WORD.search(sentence[lo:match.end()])


def _anchored(sentence):
    """A plain "order by December 4" in the sentence, not negated ("didn't order by") or widened ("or later")."""
    return any(not NOT_ANCHORED.search(sentence[:m.start()]) for m in ORDER_BY_DEC4.finditer(sentence))


def _delivery_promise(sentence):
    """True when one sentence promises a delivery heartside's two Christmas lines do not. Only an anchor in the same
    sentence counts: the canon phrase is cut out, then any promise left, a date other than Christmas, or a word that
    widens it (later, any order, no matter, wherever, still, even) refuses."""
    if not CHRISTMAS_OPEN and (ORDER_BY_DEC4.search(sentence) or CANON_XMAS.search(sentence)):
        return True
    sentence = NO_GUARANTEE.sub(' ', sentence)
    rest = CANON_XMAS.sub(' ', sentence)
    if DELIVERY_PROMISE.search(rest) or BY_THE_NTH.search(rest):
        return True
    anchored = _anchored(sentence)
    if anchored and SHAKY.search(sentence):
        return True
    dates = [m.group(1) or m.group(2) for m in BY_DATE.finditer(rest)]
    return bool(dates) and not (anchored and all(re.fullmatch(XMAS_DATE, d, re.I) for d in dates))


def claim_problems(text):
    """heartside's claims rules, sentence by sentence (SELLING.md)."""
    out = []
    text = DASHES.sub('-', (text or '').replace('\u00ad', ''))  # any hyphen or en dash reads as a hyphen
    for sentence in SENTENCE.split(BUNDLE_TIER.sub(lambda m: m.group(0).replace('?', ','), text)):
        if any(not _words_excused(sentence, m) for m in WORDS_ON_GIFT.finditer(sentence)):
            out.append('puts words on a gift: every gift is artwork only and the note comes in the box '
                       '(heartside, Ruling 31 Oct)')
        if _delivery_promise(sentence):
            out.append('promises a delivery date: typical times only, and no Christmas line until heartside publishes '
                       'a new order-by date (SELLING.md)')
        if OUTSIDE_US.search(sentence):
            out.append('promises shipping outside the US: heartside ships to US addresses only (SELLING.md)')
        if _percent_problem(sentence):
            out.append('a percentage other than the permanent bundle saving (two gifts save 15%, three or more 20%), '
                       'never a deal')
        out += [why for rx, why in CLAIMS if rx.search(sentence)]
        if PRODUCT.search(sentence):
            out += [why for rx, why in CLAIMS_ABOUT_A_PRODUCT if rx.search(sentence)]
    return list(dict.fromkeys(out))


# AGENTS.md rule 8: statistics the outside growth skills repeat with no source we can check
# (knowledge/corpus/external-growth-skills.md, "Do not quote"). Refused on every line, notes to Krish included.
DO_NOT_QUOTE = [
    # The human claim only: "the 8-second attention span", people/consumers/users and an 8-second span, or "shorter
    # than a goldfish". A dog saying its own attention span is 8 seconds and all of it is on you is a joke, not a stat.
    (re.compile(r'\bthe (?:8|eight)[- ]second attention span'
                r'|\b(?:humans?|people|persons?|consumers?|audiences?|users?|viewers?|shoppers?|buyers?)\W+(?:\w+\W+){0,6}?'
                r'(?:(?:8|eight)[- ]seconds? attention spans?|attention spans?\W+(?:\w+\W+){0,4}?(?:8|eight)[- ]?seconds?)'
                r'|attention spans? (?:is |are )?shorter than (?:a |the |that of a )?goldfish', re.I),
     'quotes the "8-second attention span" statistic, which has no source we can check (AGENTS.md rule 8)'),
    (re.compile(r'infographics?\W+(?:\w+\W+){0,6}\d+\s*(?:x|times)\b|\d+\s*(?:x|times) more (?:likely to be )?(?:shared|read|viewed)\W+(?:\w+\W+){0,3}infographics?', re.I),
     'quotes an "infographics get N times more" statistic, which has no source we can check (AGENTS.md rule 8)'),
    # Only the figure: a referral line with a number or percentage in it.
    (re.compile(r'referr(?:ed|al) customers?[^\n]{0,60}?\d[^\n]{0,60}?(?:ltv|lifetime value)'
                r'|(?:ltv|lifetime value)[^\n]{0,60}?\d[^\n]{0,60}?referr(?:ed|al) customers?', re.I),
     'quotes a referral lifetime-value statistic, which has no source we can check (AGENTS.md rule 8)'),
    (re.compile(r'visuals? (?:are )?processed\W+(?:\w+\W+){0,2}60,?000 times faster', re.I),
     'quotes the "visuals are processed 60,000 times faster" statistic, which has no source we can check (AGENTS.md rule 8)'),
    (re.compile(r'email subscribers?\W+(?:\w+\W+){0,4}\d+\s*(?:x|\u00d7|times) more likely to buy', re.I),
     'quotes an "email subscribers are N times more likely to buy" statistic from another business (AGENTS.md rule 8)'),
]
# A code line sells, so it appears only on an intent-buy item (docs/CHANNEL-TASKS.md: no shop line on a standalone
# joke; engine/codes.py drafts codes for selling slots only).
CODE_ASK = re.compile(r'\b(?:use|enter|apply|type)\s+(?:the\s+|my\s+|our\s+)?(?:discount\s+|promo\s+)?code\b|\b(?:discount|promo)\s+code\b', re.I)
CODE_SHAPE = re.compile(r'\b[A-Z]{3,8}\d{2,3}[TIF]\b')                 # the shape engine/codes.py drafts


def registered_codes():
    try:
        from engine import attribution
        return attribution.load_codes()
    except (ImportError, ValueError, OSError):
        return {}


SAD = re.compile(r'rainbow bridge|passed away|crossed the bridge|in (?:loving )?memory|memorial|put to sleep|\bRIP\b|cancer', re.I)  # VOICE, AGENTS.md rule 5
# Briefs, reports, radar notes and store fixes mix instructions for Krish with
# words the public will see. In those, only lines marked as public get the
# copy rules; every line still gets the em dash and link rules.
INTERNAL = ('other', 'store')
PUBLIC_LINE = re.compile(r'^\s*(?:on[- ]screen|voiceover|vo|buddy|biscuit|caption|cover|copy|headline|title|hook|cta)\s*:', re.I)
UK = [(re.compile(r'personalis', re.I), 'personaliz'), (re.compile(r'\bcolour', re.I), 'color'),
      (re.compile(r'\bfavourite', re.I), 'favorite'), (re.compile(r'\bcentre\b', re.I), 'center'),
      (re.compile(r'\bcatalogue', re.I), 'catalog'), (re.compile(r'\borganis', re.I), 'organiz'),
      (re.compile(r'\bcosy\b', re.I), 'cozy'), (re.compile(r'\bmum\b', re.I), 'mom'),
      (re.compile(r'\bjewellery', re.I), 'jewelry')]               # SCOPE 10: US spelling
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
CONTACT = 'krish@heartside.io'                                     # Ruling (Krish, 2026-10-29)
EMOJI = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27bf]')
HASHTAG = re.compile(r'(?<![\w&])#\w+')
LIMITS = {'instagram': 2200, 'tiktok': 4000, 'pinterest': 500, 'youtube': 5000, 'reddit': 1500}
PRICE = re.compile(r'\$(\d{1,4}(?:\.\d{2})?)(?![\d,])')

# Every link to the store carries tracking built from the creative id.
OWN_LINK = re.compile(r'https?://(?:www\.)?heartside\.io[^\s)>\]"\']*', re.I)
CREATIVE_ID = re.compile(r'^(IG|FB|TT|YT|PIN|GG|EM|WEB|CR)_(EMO|ENT|UTIL|PROOF|OFFER)_'
                         r'(REEL|STORY|POST|CAROUSEL|PIN|SHORT|VIDEO|LIVE|REPLY|BIO|LISTING|ARTICLE|EMAIL|NOTE)_'
                         r'C(\d{2,3})_H(\d{2,3})_V(\d{1,2})_(\d{8})$')
SOURCE = {'IG': 'instagram', 'FB': 'facebook', 'TT': 'tiktok', 'YT': 'youtube', 'PIN': 'pinterest',
          'GG': 'google', 'EM': 'email', 'WEB': 'web', 'CR': 'creator'}


def medium(fmt):
    if fmt in ('REEL', 'SHORT', 'VIDEO', 'LIVE'):
        return 'organic_video'
    return {'LISTING': 'product_listing', 'ARTICLE': 'organic_search', 'EMAIL': 'email'}.get(fmt, 'organic_social')


SLOT_ID = re.compile(r'^[SV]\d{2,3}$')


def slot_creative_id(slot_id, platform=None, sprints_dir=None):
    """A sprint slot id (S01, V001) as its creative id on one platform, from the newest manifest that holds it."""
    sys.path.insert(0, os.path.join(HERE, 'factory'))
    import sprint
    m = sprint.manifest_for_slot(slot_id, sprints_dir)
    slot = sprint.find_slot(m, slot_id)
    platform = platform or slot['platforms'][0]
    if platform not in slot['platforms']:
        raise ValueError(f'{slot_id} is not planned for {platform} (it posts to {", ".join(slot["platforms"])})')
    return sprint.creative_id(m, slot, platform)


def tracked(url, creative_id):
    """The url with this engine's UTM tags (replacing any already there)."""
    m = CREATIVE_ID.match(creative_id or '')
    if not m:
        raise ValueError(f'"{creative_id}" is not a creative id (PLAYBOOK.md, "Creative ids")')
    plat, _pillar, fmt, _c, _h, _v, day = m.groups()
    base, _, frag = url.partition('#')
    base = re.sub(r'([?&])utm_[a-z]+=[^&]*', r'\1', base).rstrip('?&').replace('?&', '?')
    while '&&' in base:
        base = base.replace('&&', '&')
    tags = (f'utm_source={SOURCE[plat]}&utm_medium={medium(fmt)}'
            f'&utm_campaign=hs_growth_{day[:6]}&utm_content={creative_id}')
    return base + ('&' if '?' in base else '?') + tags + (('#' + frag) if frag else '')


# ---------------------------------------------------------------------------
# Reading heartside and the store.
# ---------------------------------------------------------------------------
def http(url, accept_json=True, timeout=60):
    headers = dict(UA)
    if url.startswith('https://api.github.com/'):
        headers['Accept'] = 'application/vnd.github+json'
        if os.environ.get('GITHUB_TOKEN'):
            headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=timeout) as r:
        body = r.read()
    return json.loads(body) if accept_json else body.decode('utf-8', errors='replace')


def head_sha():
    """The commit on heartside's main right now: git first (no rate limit), then the API."""
    try:
        out = subprocess.run(['git', 'ls-remote', f'https://github.com/{REPO}', f'refs/heads/{BRANCH}'],
                             capture_output=True, text=True, timeout=60)
        sha = (out.stdout.split() or [''])[0]
        if re.fullmatch(r'[0-9a-f]{40}', sha):
            return sha
    except (OSError, subprocess.SubprocessError):
        pass
    return http(f'{API}/commits/{BRANCH}')['sha']


def raw(path, sha):
    try:
        return http(f'{RAW}/{sha}/{path}', accept_json=False)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def docs_listing(sha):
    """The file names directly in heartside's docs/ at a commit, or None if GitHub did not answer."""
    try:
        return [x['name'] for x in http(f'{API}/contents/docs?ref={sha}') if x.get('type') == 'file']
    except (urllib.error.URLError, ValueError, KeyError, TypeError):
        return None


def newest_handover(names):
    """The newest dated handover among docs/ file names, as a path, or None."""
    dated = [(m.group(1), n) for n in (names or []) for m in [HANDOVER.match(n)] if m]
    return f'docs/{max(dated)[1]}' if dated else None


def canon_paths(readme, handover=None):
    """The canon heartside's README names, in its order, then the newest handover, then the always-read files."""
    paths = []
    para = next((p for p in (readme or '').split('\n\n') if 'Picking this up' in p), '')
    for p in re.findall(r'\]\(((?:docs|design|shopify)/[^)#\s]+\.md)\)', para):
        if p not in paths:
            paths.append(p)
    found = bool(paths)
    if not found:
        paths = list(FALLBACK_CANON)
    if handover and handover not in paths:
        paths.append(handover)
    for p in ALWAYS_CANON:
        if p not in paths:
            paths.append(p)
    return paths, found


def section(text, prefix):
    """The section that starts with a heading line beginning `prefix`, up to the next heading of the same or higher level.
    A prefix that is not a heading names a line: the block runs to the closing `]` when that line ends with `[`,
    otherwise it is the line alone (a front-matter key)."""
    if text is None:
        return None
    if not prefix.startswith('#'):
        lines = text.split('\n')
        start = next((i for i, l in enumerate(lines) if l.startswith(prefix)), None)
        if start is None:
            return None
        if not lines[start].rstrip().endswith('['):
            return lines[start].strip()
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(']')), None)
        return '\n'.join(lines[start:end + 1]).strip() if end is not None else None
    level = len(prefix) - len(prefix.lstrip('#'))
    lines, out, on = text.split('\n'), [], False
    for line in lines:
        if line.startswith(prefix):
            on = True
            out.append(line)
            continue
        if on:
            m = re.match(r'^(#+) ', line)
            if m and len(m.group(1)) <= level:
                break
            out.append(line)
    return '\n'.join(out).strip() if out else None


def digest(s):
    return hashlib.sha256((s if s is not None else '\0MISSING').encode()).hexdigest()


def fingerprints(texts):
    out = {}
    for path, prefix in RULES_SOURCES:
        out[f'{path} {prefix}'] = digest(section(texts.get(path), prefix))[:16]
    return out


def store_products():
    data = http(f'{STORE}/products.json?limit=250')
    out = []
    for p in data.get('products', []):
        prices = sorted({float(v['price']) for v in p.get('variants', [])})
        out.append({'id': p.get('id'), 'title': p['title'], 'handle': p['handle'], 'type': p.get('product_type') or '',
                    'prices': prices, 'available': any(v.get('available') for v in p.get('variants', [])),
                    'variants': [{'id': v['id'], 'price': v['price'], 'available': v.get('available', False)} for v in p.get('variants', [])],
                    'images': [{'src': i['src'], 'width': i.get('width'), 'height': i.get('height')} for i in p.get('images', []) if i.get('src')],
                    'url': f'{STORE}/products/{p["handle"]}'})
    return out


def canon_prices(texts):
    """Dollar amounts heartside's canon states as configured gift and add-on prices."""
    return sorted({c / 100 for o in offers.canonical_offers(texts) for c in o['prices_cents']})


STATE_DIR = os.path.join(LOCAL, 'state')
# Written by syncs before 2026-10-22. A copy of another repository's status
# goes stale, so a sync removes any it finds (Ruling, Krish, 2026-10-22).
RETIRED_COPY = 'HEARTSIDE-NOW.md'
NOW_FILE = 'NOW.md'
# Automation never makes NOW.md stale; merge commits do not count either. The same
# rule as ai-harness scripts/steward/validate.mjs and scripts/closeout/check.mjs.
AUTOMATION = re.compile(r'^(docs\((steward|harness|canon)\)|chore\((heartbeat|brain)\)):')


def load_state():
    """The latest reading on this machine: the engine's input data, never heartside's status."""
    f = os.path.join(STATE_DIR, 'heartside.json')
    if not os.path.exists(f):
        return None
    with open(f) as fh:
        return json.load(fh)


def now_verdict(commits, now_commit):
    """Is heartside's NOW.md fresh? `commits` is main's history, newest first, as {'sha', 'message'}.
    Fresh when no product commit landed after the latest commit that touched NOW.md: automation
    commits and merge commits do not count. Returns (status, later): status is fresh, stale or
    unknown (the NOW.md commit is not in the history read and nothing in it proves staleness);
    later is the product commits after it."""
    later = []
    for c in commits:
        if c['sha'] == now_commit:
            return ('stale' if later else 'fresh'), later
        if not AUTOMATION.match(c.get('message') or '') and c.get('parents', 1) < 2:
            later.append(c)
    return ('stale' if later else 'unknown'), later


def heartside_now(sha=None):
    """Heartside's own NOW.md, read live at main's head. Never stored.
    {'status': fresh | stale | unknown, 'text': the file when fresh else None, 'now_commit', 'later', 'reason'}.
    Anything but fresh is unknown to every job: unreadable and stale say nothing current."""
    out = {'status': 'unknown', 'text': None, 'now_commit': None, 'later': [], 'reason': ''}
    try:
        sha = sha or head_sha()
        text = raw(NOW_FILE, sha)
        if text is None:
            out['reason'] = f'heartside has no {NOW_FILE} at {sha[:10]}'
            return out
        touched = http(f'{API}/commits?sha={sha}&path={NOW_FILE}&per_page=1')
        if not touched:
            out['reason'] = f'no commit on main touched {NOW_FILE}'
            return out
        out['now_commit'] = touched[0]['sha']
        history = []
        for page in (1, 2, 3):
            batch = http(f'{API}/commits?sha={sha}&per_page=100&page={page}')
            history += [{'sha': c['sha'], 'message': c['commit']['message'], 'parents': len(c.get('parents') or [1])} for c in batch]
            if len(batch) < 100 or any(c['sha'] == out['now_commit'] for c in batch):
                break
        status, later = now_verdict(history, out['now_commit'])
        out['later'] = [{'sha': c['sha'][:10], 'subject': c['message'].splitlines()[0][:140] if c['message'] else ''} for c in later]
        out['status'] = status
        if status == 'fresh':
            out['text'] = text
        elif status == 'stale':
            out['reason'] = f'{len(later)} product commit(s) landed on main after {NOW_FILE} was last written'
        else:
            out['reason'] = f'the commit that last wrote {NOW_FILE} is not in the history read'
    except Exception as e:  # noqa: BLE001 - network, rate limits or a malformed answer all mean unknown
        out.update(status='unknown', text=None, reason=f'{NOW_FILE} not read ({getattr(e, "code", type(e).__name__)}); set GITHUB_TOKEN if GitHub is rate limiting')
    return out


def sync(quiet=False):
    prev = load_state() or {}
    sha = head_sha()
    readme = raw('README.md', sha)
    notes = []
    listing = docs_listing(sha)
    if listing is None:
        handover = prev.get('handover')
        notes.append('heartside\'s docs/ listing not read, so the newest handover is the one last seen; set GITHUB_TOKEN if GitHub is rate limiting')
    else:
        handover = newest_handover(listing)
    paths, found = canon_paths(readme, handover)
    texts = {'README.md': readme}
    for p in paths:
        if p not in texts:
            texts[p] = raw(p, sha)
    for p, _ in RULES_SOURCES:
        if p not in texts:
            try:
                texts[p] = raw(p, sha)
            except (urllib.error.URLError, ValueError) as e:  # unread rules are missing rules: STOP
                texts[p] = None
                notes.append(f'{p} not read ({getattr(e, "code", e)}), so its rules count as changed')
    canon = {p: digest(texts.get(p))[:16] for p in paths}
    prints = fingerprints(texts)
    rules_ok = prints == RULES_BASIS and all(p in paths or p in RULE_FILES for p, _ in RULES_SOURCES)
    commits, pulls = [], []
    try:
        since = prev.get('synced_at') or (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=3)).isoformat()
        for c in http(f'{API}/commits?sha={BRANCH}&per_page=30&since={since}'):
            commits.append({'sha': c['sha'][:10], 'date': c['commit']['committer']['date'],
                            'subject': c['commit']['message'].splitlines()[0][:140]})
        for p in http(f'{API}/pulls?state=open&per_page=20'):
            pulls.append({'number': p['number'], 'title': p['title'][:140], 'branch': p['head']['ref'],
                          'updated': p['updated_at']})
    except (urllib.error.URLError, KeyError, ValueError) as e:
        notes.append(f'commit list and pull requests not read ({getattr(e, "code", e)}); set GITHUB_TOKEN if GitHub is rate limiting')
    live = heartside_now(sha)
    if live['status'] != 'fresh':
        notes.append(f'heartside\'s status is unknown: {live["reason"]}')
    try:
        products = store_products()
        store_error = None
    except (urllib.error.URLError, ValueError, KeyError) as e:
        products = None
        store_error = str(getattr(e, 'code', e))
        notes.append(f'the live store did not answer ({store_error})')
    try:
        homepage_v3 = v3_homepage(http(STORE + '/', accept_json=False))
    except (urllib.error.URLError, ValueError):
        homepage_v3 = None
        notes.append('the public homepage could not be checked; its purchase links are not verified')
    old = prev.get('canon') or {}
    changed = sorted(p for p in canon if p in old and old[p] != canon[p])
    added = sorted(set(paths) - set(prev.get('canon', {}))) if prev.get('canon') else []
    removed = sorted(set(prev.get('canon', {})) - set(paths)) if prev.get('canon') else []
    # Only the engine's input data is kept: the commit it read, canon and rules
    # fingerprints, the store and the offers. Commits, pull requests and NOW.md
    # are heartside's status: read live, printed, never stored.
    state = {
        'repo': REPO, 'sha': sha, 'synced_at': dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        'previous_sha': prev.get('sha'), 'canon_from_readme': found, 'handover': handover, 'canon': canon,
        'rules': prints, 'rules_ok': rules_ok, 'changed_since_last_sync': changed,
        'canon_added': added, 'canon_removed': removed,
        'store': products, 'store_error': store_error, 'price_points': sorted(set(canon_prices(texts)) | {x for p in (products or []) for x in p['prices']}),
        'offers': offers.canonical_offers({p: texts.get(p) for p in paths}), 'homepage_v3': homepage_v3,
        'heartside_status': live['status'],
        'notes': notes,
    }
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(os.path.join(STATE_DIR, 'heartside.json'), 'w') as f:
        json.dump(state, f, indent=1)
    retired = os.path.join(STATE_DIR, RETIRED_COPY)
    if os.path.exists(retired):
        os.remove(retired)
    if not quiet:
        print(reading(state, texts, commits, pulls, live))
    return state


def sync_problems(state):
    """What makes a reading unfit to call a success: the store's catalog was not read, or listed nothing."""
    store = state.get('store')
    if store is None and state.get('store_error') == '401':
        # Shopify's own answer behind the storefront password. A deliberate pause looks like this; an outage does not.
        return ['the store is locked: the live store did not answer because its storefront password is on (401), '
                'so no gift can be checked as on sale']
    if store is None:
        return [f'the live store did not answer ({state.get("store_error") or "no reason given"}), so no gift can be '
                'checked as on sale; check that the store opens for a visitor']
    if not store:
        return ['the live store listed no products']
    return []


def now_section(live):
    """Heartside's NOW.md as read live, or why its status is unknown."""
    if live['status'] == 'fresh':
        return [f'## Heartside\'s own status (`{NOW_FILE}`, read live, fresh)', '', live['text'].rstrip(), '']
    lines = ['## Heartside\'s own status: unknown', '',
             f'{live["reason"] or "not read"}. Assume nothing about heartside\'s plan or work in flight beyond its',
             'canon, commits and store, read live. Do not use an older reading in its place.', '']
    lines += [f'- `{c["sha"]}` {c["subject"]}' for c in live['later'][:10]]
    return lines + ([''] if live['later'] else [])


def reading(s, texts, commits, pulls, live):
    """What the sync read, for the session that ran it. Printed, never written to a file."""
    top = next(iter(s['canon']), '')
    log = section(texts.get(top), '## 13. ') or ''
    log_lines = [l for l in log.splitlines() if l.startswith('- ')][-8:]
    lines = [
        '# Heartside now', '',
        f'Read live from `{s["repo"]}` at commit `{s["sha"][:10]}` on {s["synced_at"]} UTC by `python3 growth.py sync`.',
        'Heartside\'s repository is the only reference for its status and plan. This reading is printed, never stored.', '',
    ]
    if not s['rules_ok']:
        lines += ['## STOP: Heartside\'s rules changed', '',
                  'A rules section this engine checks against has changed or is no longer canon. No pack passes until',
                  'a person reads the new words and updates RULES and RULES_BASIS in growth.py (AGENTS.md, rule 2).', '',
                  '| Section | Now | Engine was written for |', '|---|---|---|']
        lines += [f'| `{k}` | {v} | {RULES_BASIS.get(k)} |' for k, v in s['rules'].items() if v != RULES_BASIS.get(k)]
        lines += ['']
    if s['changed_since_last_sync'] or s['canon_added'] or s['canon_removed']:
        lines += ['## Canon changed since the last sync', '', 'Read these again before drafting anything:', '']
        lines += [f'- changed: `{p}`' for p in s['changed_since_last_sync']]
        lines += [f'- newly canon: `{p}`' for p in s['canon_added']]
        lines += [f'- no longer canon: `{p}`' for p in s['canon_removed']]
        lines += ['']
    lines += ['## The canon, in heartside\'s order', '']
    lines += [f'{i}. `{p}`' for i, p in enumerate(s['canon'], 1)]
    if not s['canon_from_readme']:
        lines += ['', 'The README\'s "Picking this up?" line was not found, so this is the fallback list. Check heartside\'s README.']
    lines += ['', '## On sale at heartside.io now', '']
    if s['store'] is None:
        lines += ['The store did not answer.']
    else:
        lines += ['| Product | Price | Available |', '|---|---|---|']
        lines += [f'| [{p["title"]}]({p["url"]}) | {", ".join(f"${x:g}" for x in p["prices"])} | {"yes" if p["available"] else "no"} |' for p in s['store']]
    lines += ['', '## Recent commits on main', '']
    lines += [f'- `{c["sha"]}` {c["date"][:10]} {c["subject"]}' for c in commits] or ['- none since the last sync']
    lines += ['', '## Work in flight (open pull requests)', '']
    lines += [f'- #{p["number"]} {p["title"]} (`{p["branch"]}`, updated {p["updated"][:10]})' for p in pulls] or ['- none']
    lines += [''] + now_section(live)
    if log_lines:
        lines += [f'## Latest decisions (`{top}`, decision log)', ''] + log_lines
    if s['notes']:
        lines += ['', '## Not read this time', ''] + [f'- {n}' for n in s['notes']]
    return '\n'.join(lines) + '\n'


# ---------------------------------------------------------------------------
# Captions a boost may promote. A boost carries the live post unchanged (docs/PAID-BOOSTS.md), so every caption is
# written as if money may one day sit behind it: held to the claims table below, kept clear of copied ad words, and,
# when it is one of a set of variations, different from the others in angle, hook, length and reader.
# ---------------------------------------------------------------------------
# The swipe file: long-running ads gathered by paste or a handful of public ad library pages read signed out, one
# JSON object a line ({"id": "SW-001", "copy": "...", ...}). It lives under local/, which git ignores, and is never
# committed (rule 6). A pattern is borrowed from it, never a sentence. This holds the words only: proven formats,
# memes and tracks stay free to reuse (factory/floor.json, no-priest).
SWIPE_FILE = os.path.join(LOCAL, 'swipe', 'swipe.jsonl')
SWIPE_ID = re.compile(r'^SW-\d{3,}$')
SWIPE_RUN = 8                    # an eight-word run shared with a swipe entry is copied words
VARIATION_KEYS = ('set', 'angle', 'hook', 'reader', 'borrowed')
VARIATIONS = 3                   # a set holds three variations
LENGTH_STEP = 1.25               # each at least a quarter longer or shorter than each other one


def run_words(text):
    return re.findall(r'[0-9a-z]+', str(text or '').lower())


def word_runs(text, n=SWIPE_RUN):
    tokens = run_words(text)
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def public_text(item):
    """The words the public sees: every line, except on the internal platforms, where only the marked lines."""
    text = item.get('text') if isinstance(item.get('text'), str) else ''
    if item.get('platform') in INTERNAL:
        text = '\n'.join(line for line in text.splitlines() if PUBLIC_LINE.match(line))
    return text


def load_swipe(path=SWIPE_FILE):
    """(entries, errors, note). No file means None: the overlap and borrowed-id checks are skipped, and the note says so."""
    if not os.path.isfile(path):
        return None, [], f'swipe file: none at {os.path.relpath(path, HERE)}, so the eight-word overlap check and the borrowed-id check were skipped'
    entries, errors, seen = [], [], set()
    with open(path, encoding='utf-8') as fh:
        for number, line in enumerate(fh, 1):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                errors.append(f'swipe file line {number}: not valid JSON'); continue
            ident = entry.get('id') if isinstance(entry, dict) else None
            if not isinstance(ident, str) or not SWIPE_ID.match(ident) or not isinstance(entry.get('copy'), str) or not entry['copy'].strip():
                errors.append(f'swipe file line {number}: needs an id like SW-001 (never a name) and the ad\'s copy'); continue
            if ident in seen:
                errors.append(f'swipe file line {number}: {ident} is used twice'); continue
            seen.add(ident)
            entries.append(entry)
    return entries, errors, f'swipe file: {len(entries)} entries read from {os.path.relpath(path, HERE)}'


def swipe_overlap(text, swipe):
    """The ids of the swipe entries that share an eight-word run with text."""
    mine = word_runs(text)
    return [e['id'] for e in swipe or [] if mine & word_runs(e['copy'])] if mine else []


def swipe_warnings(items, swipe=None):
    """Warnings, never refusals (Ruling, Krish, 2026-11-15: the eight-word check warns only): each draft that shares an
    eight-word run with a swipe entry, named by the entry's id. None without a swipe file."""
    out = []
    for i, item in enumerate(items or []):
        if isinstance(item, dict) and isinstance(item.get('text'), str):
            for ident in swipe_overlap(item['text'], swipe):
                out.append(f'draft {i} ({item.get("platform", "?")}): it shares an eight-word run with swipe entry {ident}: '
                           'borrow its pattern, never its words')
    return out


def variation_problems(items, swipe=None):
    """Drafts that carry "variation": {"set", "angle", "hook", "reader", "borrowed"} are one set per name. A set holds
    three, and each differs from each other one in angle, hook (and its first line), reader and length, and shares no
    eight-word run with it. borrowed names the swipe entry whose pattern it used, by id only."""
    errs, sets = [], {}
    known = None if swipe is None else {e['id'] for e in swipe}
    for i, item in enumerate(items, 1):
        if not isinstance(item, dict) or 'variation' not in item:
            continue
        v = item['variation']
        if not isinstance(v, dict):
            errs.append(f'draft {i}: variation must be an object'); continue
        missing = [k for k in VARIATION_KEYS if not isinstance(v.get(k), str) or not v[k].strip()]
        if missing:
            errs.append(f'draft {i}: variation needs {", ".join(missing)}'); continue
        if not SWIPE_ID.match(v['borrowed']):
            errs.append(f'draft {i}: variation borrowed "{v["borrowed"]}" must be a swipe entry id like SW-004, never a name')
        elif known is not None and v['borrowed'] not in known:
            errs.append(f'draft {i}: variation borrowed {v["borrowed"]}, which is not in the swipe file')
        sets.setdefault(v['set'].strip(), []).append((i, public_text(item), v))
    for name, members in sets.items():
        if len(members) < VARIATIONS:
            errs.append(f'variation set "{name}" has {len(members)} draft{"s" if len(members) != 1 else ""}; a set holds {VARIATIONS} that differ')
        for n, (i, a_text, a) in enumerate(members):
            for j, b_text, b in members[n + 1:]:
                pair = f'variation set "{name}", drafts {i} and {j}'
                for key in ('angle', 'hook', 'reader'):
                    if run_words(a[key]) == run_words(b[key]):
                        errs.append(f'{pair}: the same {key}')
                first_a = run_words(next((l for l in a_text.splitlines() if l.strip()), ''))
                first_b = run_words(next((l for l in b_text.splitlines() if l.strip()), ''))
                if first_a == first_b or first_a[:3] == first_b[:3]:
                    errs.append(f'{pair}: they open the same way; each hook needs its own first line')
                na, nb = len(run_words(a_text)), len(run_words(b_text))
                if min(na, nb) == 0 or max(na, nb) < LENGTH_STEP * min(na, nb):
                    errs.append(f'{pair}: about the same length ({na} and {nb} words); make each at least a quarter longer or shorter')
                if word_runs(a_text) & word_runs(b_text):
                    errs.append(f'{pair}: they share an eight-word run, so they are one caption written twice')
    return errs


# What a caption may claim, given that any caption can be boosted as it stands. One row a claim: what Heartside may
# say, why, and what holds it. A row held by "code: <name>" is enforced by that check in this file (the self-test
# proves each one refuses its example and passes its counter-example); "review:" rows are checked by a person.
# Ad field lengths are deliberately absent: a boost promotes the live post, so the caption's own limit (LIMITS) is the
# only length. Separate ad fields wait until Krish opens a paid test.
AD_CLAIM_RULES = {
    'personal-attribute': re.compile(
        r"\b(?:are you|you'?re|you are|feeling)\s+(?:so\s+|still\s+)?(?:lonely|single|depressed|anxious|broke|divorced|grieving"
        r"|overweight|sick|unemployed|alone)\b|\byour\s+(?:depression|anxiety|divorce|debt|diagnosis|weight loss)\b", re.I),
    # Never "full refund": heartside's canon states its cancellation refund, and that line may be quoted as it stands.
    'guarantee': re.compile(r'\bguarantee[ds]?\b|\bmoney[- ]back\b|\brisk[- ]free\b', re.I),
    'dog-health': re.compile(
        r'\bvet[- ](?:approved|recommended|endorsed)\b|\b(?:calms?|soothes?|reduces?|eases?|cures?|treats|helps?(?: with)?)\s+'
        r'(?:\w+\s+){0,2}?(?:anxiety|stress|arthritis|joint pain)\b', re.I),
    'other-brand': re.compile(r'\b(?:better|cheaper|nicer|cuter|softer)\s+than\s+(?:any|every|other|the other|their|those)\b'
                              r'|\bcompetitors?\b', re.I),
    'not-a-real-customer': re.compile(r'\b(?:verified (?:buyers?|purchases?|reviews?)|real customers?|customer (?:photos?|reviews?|stor(?:y|ies))'
                                      r'|testimonials?|as seen on)\b', re.I),
    # heartside docs/SELLING.md, 24 Dec 2026: ordinary orders are confirmed with nobody looking. Krish decides before the shop reopens.
    'person-checks': re.compile(
        r"(?<!my )\b(?:person|human|people|someone|somebody|we|team|artist)\b(?:\s+\w+){0,2}\s+(?:checks?|reviews?|inspects?|approves?|looks? (?:at|over))\s+"
        r"(?:over\s+)?(?:every|each|all|your)\s+(?:\w+\s+){0,2}(?:orders?|gifts?|designs?|portraits?|paintings?|mugs?|blankets?|prints?)\b"
        r"|\b(?:orders?|gifts?|designs?|portraits?|paintings?|mugs?|blankets?|prints?)\s+(?:is|are|gets?)\s+(?:\w+\s+)?"
        r"(?:checked|reviewed|inspected|approved)\s+by\s+(?:an?\s+|our\s+)?(?:\w+\s+)?(?:person|human|people|team|artist)\b"
        r"|\bhuman[- ](?:checked|reviewed|check|review)\b", re.I),
}
AD_CLAIM_WHY = {
    'personal-attribute': 'says or suggests it knows the reader\'s personal circumstances (health, body, money, relationships), which a caption that may be boosted never does (growth.py claims)',
    'guarantee': 'states a guarantee: only one heartside\'s canon names may be said, word for word, and a person checks it first (growth.py claims)',
    'dog-health': 'claims a gift helps a dog\'s health or behavior, or that a vet backs it: Heartside sells gifts, never remedies (growth.py claims)',
    'other-brand': 'names or beats another brand: a caption compares the gift with nothing but the dog\'s own life (growth.py claims)',
    'not-a-real-customer': 'presents a customer, review or testimonial Heartside does not have, which no AI person ever stands in for (AGENTS.md rule 4; growth.py claims)',
    'person-checks': 'says a person checks the orders: heartside\'s sell sheet says that is not what happens (docs/SELLING.md, 24 December 2026; growth.py claims)',
}
AD_CLAIMS = [  # (id, the claim, verdict, held by, fails, passes)
    ('price', 'A price', 'Only a live store price or a canon price, or a sum of two', 'code: PRICE (problems)',
     'The portrait is $31.', 'The portrait is $59.'),
    ('bundle-saving', 'A percentage saving', 'Only the permanent bundle saving (two gifts save 15%, three or more 20%), never a deal',
     'code: _percent_problem', 'Take 30% off every mug.', 'Two gifts save 15%.'),
    ('deal', 'A sale, deal or event offer', 'Never: the bundle saving is permanent', 'code: CLAIMS',
     'Our Black Friday sale starts now.', 'A gift from your dog, in the dog\'s own words, in the box.'),
    ('urgency', 'Scarcity or urgency', 'Only a real, confirmed order-by date', 'code: FAKE_PROOF',
     'Only 3 left, hurry.', 'Each gift is made to order.'),
    ('delivery', 'A delivery date', 'Typical times only; no Christmas line until heartside publishes a new order-by date', 'code: _delivery_promise',
     'Arrives by December 20.', 'Printing usually takes 2 to 5 business days, then delivery takes 3 to 7.'),
    ('outside-us', 'Shipping outside the US', 'Never: US addresses only', 'code: OUTSIDE_US',
     'We ship to Canada too.', 'We ship to US addresses.'),
    ('proof', 'Reviews, ratings, rankings or counts', 'Never invented', 'code: FAKE_PROOF',
     'Loved by thousands of dog parents.', 'Made from a photo of your dog.'),
    ('handmade', 'Handmade or a human artist', 'Never: an AI artwork system paints', 'code: CLAIMS',
     'Each portrait is hand-painted.', 'You see the painting before you pay.'),
    ('person-checks', 'A person checking orders', 'Never, until heartside puts a person back before printing', 'code: AD_CLAIM_RULES',
     'A real person checks every order before it prints.', 'You see the painting before you pay.'),
    ('quality', 'Physical quality', 'Never until heartside has inspected it', 'code: CLAIMS',
     'A premium blanket built to last.', 'Printed and shipped by Printful.'),
    ('words-on-gift', 'Words printed on a gift', 'Never: every gift is artwork only, the note comes in the box', 'code: WORDS_ON_GIFT',
     'Your dog\'s message printed on the mug.', 'The note from your dog comes in the box.'),
    ('was-price', 'A was-price or a strike-through', 'Never', 'code: FAKE_PROOF',
     'Was $45, now $29.', 'The mug is $29.'),
    ('code', 'A discount code', 'Only on an intent buy item', 'code: CODE_ASK',
     'Use code DOG10 at checkout.', 'Find yours at the shop.'),
    ('statistic', 'An outside statistic', 'Never one with no source we can check', 'code: DO_NOT_QUOTE',
     'People have an 8-second attention span.', 'Your dog has watched you eat every meal this year.'),
    ('personal-attribute', 'The reader\'s personal circumstances', 'Never said or suggested', 'code: AD_CLAIM_RULES',
     'Are you lonely this winter?', 'Your dog knows when you are home.'),
    ('guarantee', 'A guarantee', 'Only one heartside\'s canon names, word for word', 'code: AD_CLAIM_RULES',
     'Love it or your money back.', 'Delivery dates are typical, not guaranteed.'),
    ('dog-health', 'A dog\'s health or behavior', 'Never: a gift, never a remedy', 'code: AD_CLAIM_RULES',
     'This blanket calms separation anxiety.', 'This blanket is where the dog sleeps now.'),
    ('other-brand', 'Another brand', 'Never named or beaten', 'code: AD_CLAIM_RULES',
     'Softer than any other blanket brand.', 'Softer than the couch, says the dog.'),
    ('not-a-real-customer', 'A customer, review or testimonial', 'Never one Heartside does not have, and never an AI person as one',
     'code: AD_CLAIM_RULES', 'Real customer photos from dog owners.', 'Made from your own photo.'),
    ('ai-label', 'An AI label, organic or boosted', 'Never added or switched on, for AI dogs or AI people (floor no-ai-label; AGENTS.md rule 4). '
     'One a platform sets by itself is left as it is: changing it is Krish\'s (rule 1)',
     'review: in the Schedule row and in Ads Manager, before Krish says go', '', ''),
    ('ai-person', 'An AI person on screen', 'Only with Krish\'s yes before it is used and his yes on the finished asset, each in his words; '
     'never a customer, buyer, reviewer or testimonial, never holding or reviewing the product as a customer would, and no AI label '
     '(floor ai-person-two-yeses; AGENTS.md rule 4)',
     'review: both yeses on the post\'s Schedule row before it is marked approved', '', ''),
    ('gifted', 'A creator\'s gifted post', 'Always disclosed as gifted (rule 7)', 'review: before the creator note goes', '', ''),
]


# This repository is public: an advertising account, campaign, ad or pixel is named in words, never by its number.
# A public post's address keeps its number, because anyone can already read it.
ACCOUNT_NUMBER = re.compile(r'\bact[=_]\d{6,}|\b(?:business|selected_\w+|pixel|ad_?account)_ids?=\d+'
                            r'|\b(?:accounts?|business|campaign|ad(?: set)?|pixel|dataset|post)\s+(?:id:?\s+|number\s+)?\d{12,}\b', re.I)


def account_identifiers(text):
    return [m.group(0) for m in ACCOUNT_NUMBER.finditer(text or '')]


def ad_claim_problems(text):
    """The claims-table rows that live only here, sentence by sentence: what an ad may never say."""
    out = []
    for sentence in SENTENCE.split(text or ''):
        for rid, rx in AD_CLAIM_RULES.items():
            if rx.search(sentence) and not (rid == 'guarantee' and NO_GUARANTEE.search(sentence)):
                out.append(AD_CLAIM_WHY[rid])
    return list(dict.fromkeys(out))


def render_claims():
    lines = ['What a Heartside caption may claim. Any caption can be boosted as it stands (docs/PAID-BOOSTS.md),',
             'so every caption is held to this table. No ad field lengths: a boost promotes the live post, so the',
             'caption\'s own limit is the only length; separate ad fields wait until Krish opens a paid test.', '']
    for rid, claim, verdict, held, _, _ in AD_CLAIMS:
        lines.append(f'{claim}: {verdict}.\n    held by {held}   [{rid}]')
    return '\n'.join(lines)


# ---------------------------------------------------------------------------
# Checking a pack.
# ---------------------------------------------------------------------------
def problems(item, price_points=(), swipe=None):
    """Every house rule this one draft breaks, in plain words. swipe: the swipe file's entries, or None when absent."""
    out = []
    text = item.get('text') or ''
    if not isinstance(text, str):
        return ['text must be a string']
    platform = item.get('platform') or ''
    if not isinstance(platform, str):
        return ['platform must be a string']
    platform = platform.lower()
    if not text.strip():
        return ['it has no text']
    if platform not in PLATFORMS:
        out.append(f'platform "{platform}" is not one of {", ".join(PLATFORMS)}')
    cid = item.get('creative_id')
    if cid and (not isinstance(cid, str) or not CREATIVE_ID.match(cid)):
        out.append(f'creative_id "{cid}" does not follow PLAYBOOK.md, "Creative ids"')
    if EM_DASH.search(text):
        out.append('it has an em dash (use a comma, a full stop or "and")')
    for rx, why in DO_NOT_QUOTE:
        if rx.search(text):
            out.append(why)
    full = text
    if platform in INTERNAL:
        text = '\n'.join(line for line in full.splitlines() if PUBLIC_LINE.match(line))
    low = text.lower()
    if (item.get('intent') or '') != 'buy':
        reg = registered_codes()
        tokens = {t.upper() for t in re.findall(r'[A-Za-z0-9]+', text)}
        # A typed code carries its number (engine/codes.py), so a plain word that shares a prefix is left alone.
        hit = sorted(t for t in tokens for c in reg if t.startswith(c) and any(ch.isdigit() for ch in t))
        if hit or CODE_SHAPE.search(text) or CODE_ASK.search(text):
            out.append('it carries a discount-code line, which only an intent buy item may (docs/CHANNEL-TASKS.md; '
                       'engine/codes.py)')
    for w in BANNED:
        if re.search(r'(?<!\w)' + re.escape(w) + r'(?!\w)', low):
            out.append(f'it says "{w}", which Heartside bans (Buddy\'s VOICE, n8n/build.mjs)')
    for w in SLOP:
        if w in low:
            out.append(f'it says "{w}", a stock phrase that reads as machine-written')
    if NOT_BUT.search(text):
        out.append('it uses the "it\'s not X, it\'s Y" turn')
    for rx, why in RETIRED + FAKE_PROOF:
        if rx.search(text):
            out.append(why)
    out += claim_problems(text)
    out += ad_claim_problems(text)
    if SAD.search(text):
        out.append('it touches death, illness, memorials or abandonment (not in version one; never a joke)')
    for rx, us in UK:
        m = rx.search(text)
        if m:
            out.append(f'UK spelling "{m.group(0)}" (Heartside uses US spelling: {us}...)')
    for addr in EMAIL.findall(text):
        if addr.lower() != CONTACT:
            out.append(f'the address {addr} (the only customer-facing address is {CONTACT})')
    if '!' in text:
        out.append('an exclamation mark (none in delivered copy, Buddy included: SCOPE 5 and 10)')
    for line in text.splitlines():
        if re.match(r'\s*buddy\s*:', line, re.I) and EMOJI.search(line):
            out.append('a Buddy line with an emoji (Buddy uses none)')
        if stacked(line):
            out.append('clipped fragments stacked together (two short sentences in a row): write one natural sentence')
    tags = HASHTAG.findall(text)
    if len(tags) > 5:
        out.append(f'{len(tags)} hashtags (2 to 5 specific ones at most)')
    if platform in LIMITS and len(text) > LIMITS[platform]:
        out.append(f'it is {len(text)} characters ({LIMITS[platform]} at most on {platform})')
    if len(full) > 6000:
        out.append('it is over 6,000 characters')
    for url in OWN_LINK.findall(full):
        if '/admin' in url:
            continue
        q = dict(re.findall(r'[?&](utm_[a-z]+)=([^&#]*)', url))
        if not all(k in q for k in ('utm_source', 'utm_medium', 'utm_campaign', 'utm_content')):
            out.append(f'the link {url} is not tracked (python3 growth.py link <url> <creative_id>)')
        elif not CREATIVE_ID.match(q['utm_content']):
            out.append(f'the link {url} carries "{q["utm_content"]}", not a creative id')
        elif cid and q['utm_content'] != cid:
            out.append(f'the link {url} is tracked as {q["utm_content"]} but the draft is {cid}')
    if price_points:
        allowed = set(price_points)
        pts = list(price_points)
        allowed |= {round(a + b, 2) for i, a in enumerate(pts) for b in pts[i:]}
        for p in PRICE.findall(text):
            if float(p) not in allowed:
                out.append(f'the price ${p} is not a price in the live store or heartside\'s canon (or a sum of two)')
    return out


def check_pack(pack, price_points=(), state=None, swipe=None):
    errs = []
    if not isinstance(pack, dict):
        return ['pack must be a JSON object']
    if pack.get('kind') not in KINDS:
        errs.append(f'kind must be one of {", ".join(KINDS)}')
    if pack.get('venture', 'heartside') != 'heartside':
        errs.append('venture must be "heartside"')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(pack.get('pack_date') or '')):
        errs.append('pack_date must be YYYY-MM-DD')
    else:
        try:
            dt.date.fromisoformat(pack['pack_date'])
        except ValueError:
            errs.append('pack_date is not a real calendar date')
    if not re.fullmatch(r'[0-9a-f]{7,40}', str(pack.get('heartside_sha') or '')):
        errs.append('heartside_sha is missing: run python3 growth.py sync and copy the commit it read')
    head = pack.get('headline') or ''
    if not isinstance(head, str):
        return errs + ['headline must be a string']
    head = head.strip()
    if not head:
        errs.append('headline is empty')
    elif EM_DASH.search(head):
        errs.append('headline has an em dash')
    items = pack.get('items') or []
    if not isinstance(items, list):
        return ['items must be a list']
    if pack.get('kind') == 'daily' and not items:
        errs.append('a daily pack cannot be empty')
    if len(items) > 40:
        errs.append('more than 40 drafts in one pack')
    seen = set()
    for i, item in enumerate(items, 1):
        if not isinstance(item, dict):
            errs.append(f'draft {i}: must be an object'); continue
        cid = item.get('creative_id')
        if item.get('platform') not in INTERNAL and not cid:
            errs.append(f'draft {i}: creative_id is required')
        if isinstance(cid, str):
            if cid in seen:
                errs.append(f'draft {i}: duplicate creative_id {cid}')
            seen.add(cid)
            match = CREATIVE_ID.match(cid)
            if match:
                if item.get('platform') not in INTERNAL and SOURCE[match.group(1)] != item.get('platform'):
                    errs.append(f'draft {i}: creative_id names a different platform')
                if match.groups()[-1] != str(pack.get('pack_date', '')).replace('-', ''):
                    errs.append(f'draft {i}: creative_id date differs from pack_date')
        for p in problems(item, price_points, swipe):
            errs.append(f'draft {i} ({item.get("platform", "?")}): {p}')
        if state is not None and isinstance(item.get('text'), str):
            public = item['text']
            if item.get('platform') in INTERNAL:
                public = '\n'.join(l for l in public.splitlines() if PUBLIC_LINE.match(l))
            errs += [f'draft {i}: {e}' for e in offers.validate_item(item, public, state)]
    errs += variation_problems(items, swipe)
    if pack.get('kind') == 'numbers':
        rows = pack.get('numbers')
        if not isinstance(rows, list) or not rows:
            errs.append('a numbers pack needs "numbers": one row per place read')
        else:
            for r in rows:
                if not isinstance(r, dict):
                    errs.append('every numbers row must be an object'); continue
                if not r.get('platform') or not r.get('note'):
                    errs.append('every numbers row needs a platform and a note saying where it was read')
                for k, v in r.items():
                    if k not in ('platform', 'note') and v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or isinstance(v, float) and not math.isfinite(v)):
                        errs.append(f'numbers row {r.get("platform")}: {k} must be a number read today, or null')
    elif pack.get('numbers'):
        errs.append('numbers belong on a pack of kind numbers only')
    return errs


def freshness(pack, state, head_fn, fetch_fn, list_fn=lambda sha: None):
    """Was this pack written against today's heartside? A list of reasons it was not."""
    if not state:
        return ['no sync on this machine: run python3 growth.py sync first']
    sha = str(pack.get('heartside_sha') or '')
    if not sha or not state['sha'].startswith(sha):
        return [f'the pack names heartside {sha or "(none)"} but the last sync read {state["sha"][:10]}: sync, re-read, redraft']
    if not state.get('rules_ok', False):
        return ['Heartside\'s rules changed (the "STOP" that python3 growth.py sync prints): a person must update growth.py first']
    now = head_fn()
    if now == state['sha']:
        return []
    readme = fetch_fn('README.md', now)
    listing = list_fn(now)
    paths, _ = canon_paths(readme, newest_handover(listing) if listing is not None else state.get('handover'))
    texts = {'README.md': readme}
    moved = []
    for p in paths:
        if p not in texts:
            texts[p] = fetch_fn(p, now)
        if state['canon'].get(p) != digest(texts[p])[:16]:
            moved.append(p)
    moved += sorted(set(state['canon']) - set(paths))
    for p, _ in RULES_SOURCES:
        if p not in texts:
            texts[p] = fetch_fn(p, now)
    if fingerprints(texts) != RULES_BASIS:
        moved.append('a rules section')
    if moved:
        return [f'heartside moved to {now[:10]} and changed {", ".join(sorted(set(moved)))} since your sync: sync, re-read, redraft']
    return []


# ---------------------------------------------------------------------------
# Storing a pack.
# ---------------------------------------------------------------------------
TOKEN_FILE = os.path.expanduser('~/.config/growth-makeyourmindup/token')


def token():
    t = os.environ.get('GROWTH_ENGINE_TOKEN', '').strip()
    if not t and os.path.exists(TOKEN_FILE):
        t = open(TOKEN_FILE).read().strip()
    return t


def control_center_takes_heartside():
    """True only when Control Center says it keeps packs per venture and knows heartside.
    Today it keeps one pack per (date, kind), so a Heartside pack would replace makeyourmindup's."""
    if os.environ.get('HEARTSIDE_ENABLE_CC_DELIVERY') != '1':
        return False, 'Control Center delivery disabled by scope; handoff brief only'
    from engine.control_center import probe
    result = probe(BASE, token())
    if result['authenticated'] and result['venture_isolation']:
        return True, 'Control Center keeps Heartside packs apart'
    if result['outcome'] == 'missing_runner_secret':
        return False, 'no reporting token in this process; the GitHub Actions workflow can use the existing repository secret'
    if result['authenticated']:
        return False, 'Control Center authenticated the runner but does not keep packs per venture yet (Control Center PR 472)'
    return False, f'Control Center access check: {result["outcome"]} (HTTP {result["http_status"] or "not received"})'


def render_md(pack):
    out = [f'# {pack["headline"]}', '', f'{pack["kind"]}, {pack["pack_date"]}, heartside `{pack["heartside_sha"][:10]}`', '']
    for i, it in enumerate(pack.get('items') or [], 1):
        out += [f'## {i}. {it.get("platform")}' + (f' `{it["creative_id"]}`' if it.get('creative_id') else ''), '']
        for k in ('target_name', 'target_url', 'why'):
            if it.get(k):
                out.append(f'**{k.replace("_", " ")}:** {it[k]}  ')
        out += ['', '```text', it.get('text', ''), '```', '']
    if pack.get('numbers'):
        out += ['## Numbers', '', '```json', json.dumps(pack['numbers'], indent=1), '```', '']
    if pack.get('production'):
        out += ['## Media for review', '', pack['production']['manifest'], '',
                'Open the manifest for the Reel, cover, Stories, Pins and subtitles. Nothing is published.', '']
    return '\n'.join(out)


def store_pack(pack):
    # Keep production manifests and a durable retry copy even when the API
    # stores only its presentation fields or goes away during delivery.
    d = os.path.join(LOCAL, 'packs')
    os.makedirs(d, exist_ok=True)
    name = f'{pack["pack_date"]}-{pack["kind"]}'
    existing = os.path.join(d, name + '.json')
    if os.path.exists(existing):
        with open(existing) as f:
            old = f.read()
        history = os.path.join(d, 'history')
        os.makedirs(history, exist_ok=True)
        with open(os.path.join(history, name + '-' + digest(old)[:16] + '.json'), 'w') as f:
            f.write(old)
    with open(os.path.join(d, name + '.json'), 'w') as f:
        json.dump(pack, f, indent=1)
    with open(os.path.join(d, name + '.md'), 'w') as f:
        f.write(render_md(pack))
    takes, why = control_center_takes_heartside()
    if takes:
        try:
            req = urllib.request.Request(BASE + '/api/growth/packs', data=json.dumps({**pack, 'venture': 'heartside', 'source_revision': pack['heartside_sha']}).encode(),
                                         method='POST', headers={**UA, 'Authorization': f'Bearer {token()}', 'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=30) as r:
                out = json.loads(r.read() or b'{}')
            saved = out.get('pack') or {}
            if (out.get('ok') and saved.get('venture') == 'heartside'
                    and saved.get('source_revision') == pack['heartside_sha']
                    and saved.get('pack_date') == pack['pack_date'] and saved.get('kind') == pack['kind']):
                print(f'stored in Control Center: {pack["kind"]} {pack["pack_date"]} {BASE}/#/growth?section=packs&venture=heartside (local copy retained)')
                return
            why = 'Control Center did not acknowledge the expected venture, date, kind and product SHA'
        except (urllib.error.URLError, ValueError) as e:
            why = f'Control Center delivery failed ({getattr(e, "code", type(e).__name__)}); local retry copy retained'
    print(f'stored on this machine: local/packs/{name}.md ({why}). The pack in full:\n')
    print(render_md(pack))


def read_packs(days, kind):
    d = os.path.join(LOCAL, 'packs')
    days = min(60, max(1, days))
    since = (dt.date.today() - dt.timedelta(days=days - 1)).isoformat()
    out = []
    for f in sorted(os.listdir(d) if os.path.isdir(d) else [], reverse=True):
        if f.endswith('.json') and f[:10] >= since:
            with open(os.path.join(d, f)) as source:
                p = json.load(source)
            if not kind or p.get('kind') == kind:
                out.append(p)
    takes, why = control_center_takes_heartside()
    if takes:
        query = urllib.parse.urlencode({'days': days, 'venture': 'heartside', **({'kind': kind} if kind else {})})
        try:
            req = urllib.request.Request(BASE + '/api/growth/packs?' + query, headers={**UA, 'Authorization': f'Bearer {token()}'})
            with urllib.request.urlopen(req, timeout=30) as r:
                body = json.loads(r.read() or b'{}')
            if not isinstance(body, dict) or not body.get('ok') or not isinstance(body.get('packs'), list):
                raise ValueError('report read refused')
            merged = {(p['pack_date'], p['kind']): p for p in out}
            for p in body.get('packs') or []:
                if not isinstance(p, dict):
                    continue
                if p.get('venture') != 'heartside' or p.get('pack_date', '') < since or (kind and p.get('kind') != kind):
                    continue
                key = (p['pack_date'], p['kind'])
                merged[key] = {**merged.get(key, {}), **p, 'heartside_sha': p.get('source_revision')}
            return sorted(merged.values(), key=lambda p: (p['pack_date'], p['kind']), reverse=True)
        except (urllib.error.URLError, ValueError, KeyError) as e:
            print(f'Control Center read unavailable ({getattr(e, "code", type(e).__name__)}); showing local evidence only', file=sys.stderr)
    else:
        print(f'Control Center read unavailable ({why}); showing local evidence only', file=sys.stderr)
    return out


# ---------------------------------------------------------------------------
# Doctor and self-test.
# ---------------------------------------------------------------------------
def doctor():
    ok = True

    def line(good, what, fix=''):
        nonlocal ok
        ok = ok and good
        print(('ready     ' if good else 'NOT READY ') + what + ('' if good else f'\n          fix: {fix}'))

    line(sys.version_info >= (3, 9), f'Python {sys.version.split()[0]}', 'install Python 3.9 or newer')
    try:
        sha = head_sha()
        line(True, f'heartside main is readable (commit {sha[:10]})')
    except Exception as e:  # noqa: BLE001 - doctor reports, never raises
        line(False, 'heartside main is readable', f'network access is off or GitHub is blocked: {e}')
    try:
        n = len(store_products())
        line(n > 0, f'the live store answers ({n} products on sale)', 'check https://heartside.io/products.json opens')
    except Exception as e:  # noqa: BLE001
        line(False, 'the live store answers', f'network access is off or the store is locked: {e}')
    s = load_state()
    if s:
        age = dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(s['synced_at'])
        line(age < dt.timedelta(hours=26), f'last sync {int(age.total_seconds() // 3600)} hours ago (heartside {s["sha"][:10]})', 'run python3 growth.py sync')
        line(s.get('rules_ok', False), 'Heartside\'s rules match what the checker was written for',
             'read the changed sections python3 growth.py sync prints under "STOP", then update RULES and RULES_BASIS in growth.py')
        ready_offers = offers.catalog(s)
        print(f'note      purchase-ready gifts: {sum(o["ready"] for o in ready_offers)}/{len(ready_offers)}; run growth.py readiness for details')
    else:
        line(False, 'a sync on this machine', 'run python3 growth.py sync')
    autos_config = json.load(open(os.path.join(HERE, 'automations.json')))
    autos = autos_config['automations'] + autos_config.get('off_schedule', [])
    line(all(os.path.exists(os.path.join(HERE, a['job'])) for a in autos),
         f'automations.json ({len(autos_config["automations"])} scheduled, {len(autos_config.get("off_schedule", []))} off the schedule, every job file present)', 'a job file named in automations.json is missing')
    try:
        os.makedirs(os.path.join(LOCAL, 'packs'), exist_ok=True)
        line(True, 'local/ is writable (packs and lists stay on this machine)')
    except OSError as e:
        line(False, 'local/ is writable', str(e))
    _, why = control_center_takes_heartside()
    print(f'note      packs: {why}; until then they are saved in local/packs/ and printed in full')
    print('\nready to run; purchase copy is gated separately per gift' if ok else '\nnot ready: fix the lines above, then run doctor again')
    return 0 if ok else 1


CHANNEL_TASKS = ('platform-truth', 'profile-audit', 'idea-bank', 'reel-script', 'caption-set', 'trend-scan', 'channel-plan')


def crew_errors(crew, scheduled_jobs):
    """Each specialist says what each channel task (ai-harness contract/channel-tasks.md) accomplishes for Heartside
    on its channels, never a template (Krish, 2026-10-30), runs it in a scheduled job, names its leading signal, and
    posts only where Heartside posts (Krish, 2026-10-29)."""
    errors = []
    for sp in crew:
        at = sp.get('id', '?')
        tasks = sp.get('tasks', {})
        if not isinstance(tasks, dict) or not {'reel-script', 'caption-set', 'channel-plan'} <= set(tasks) or not set(tasks) <= set(CHANNEL_TASKS):
            errors.append(f'{at}: tasks must be channel tasks, including reel-script, caption-set and channel-plan')
            tasks = {}
        if any(len(str(v.get('accomplishes', '')).split()) < 8 for v in tasks.values()):
            errors.append(f'{at}: each task says in a sentence what it accomplishes for Heartside')
        if not str(sp.get('signal', '')).strip():
            errors.append(f'{at}: names no leading signal')
        if not all(v.get('job') in scheduled_jobs for v in tasks.values()):
            errors.append(f'{at}: a task runs in a job with no automation')
        if not set(sp.get('channels', [])) <= {'instagram', 'facebook', 'tiktok'}:
            errors.append(f'{at}: Heartside posts only to Instagram, Facebook and TikTok')
    said = [(t, v.get('accomplishes')) for sp in crew if isinstance(sp.get('tasks'), dict) for t, v in sp['tasks'].items()]
    if len(said) != len(set(said)):
        errors.append('two specialists say the same thing for one task')
    channels = sorted(c for sp in crew for c in sp.get('channels', []))
    if crew and all(set(sp.get('channels', [])) <= {'instagram', 'facebook', 'tiktok'} for sp in crew) and channels != ['facebook', 'instagram', 'tiktok']:
        errors.append('every Heartside platform needs exactly one specialist')
    return errors


def self_test():
    n = 0

    def t(name, cond):
        nonlocal n
        if not cond:
            sys.exit(f'self-test FAILED: {name}')
        n += 1
    # Skills: Codex reads .agents/skills (the source), Claude Code reads .claude/skills, which holds a real copy of
    # each, never a symbolic link (the fleet convention in content-engine's scripts/validate-skills.py; Krish,
    # 2026-11-17: "encode them in to a skill in the repository that all future video production gets right").
    agent_skills = os.path.join(HERE, '.agents', 'skills')
    if os.path.isdir(agent_skills):
        for skill in sorted(os.listdir(agent_skills)):
            src = os.path.join(agent_skills, skill, 'SKILL.md')
            if not os.path.isfile(src):
                continue
            copy = os.path.join(HERE, '.claude', 'skills', skill, 'SKILL.md')
            body = open(src, encoding='utf-8').read()
            t(f'.claude/skills/{skill}/SKILL.md is an exact copy of .agents/skills/{skill}/SKILL.md (cp -r .agents/skills/{skill} .claude/skills/)',
              os.path.isfile(copy) and open(copy, encoding='utf-8').read() == body)
            t(f'.agents/skills/{skill}/SKILL.md has name and description frontmatter',
              body.startswith('---\n') and f'\nname: {skill}\n' in body.split('\n---', 1)[0] + '\n'
              and '\ndescription: ' in body.split('\n---', 1)[0])

    # The insight desk adapter (config/insight-desk.json; AGENTS.md, "Insight desk"): it parses, and every command,
    # file and flag it names exists here, so a session that follows it never meets a missing step.
    sys.path.insert(0, os.path.join(HERE, 'factory'))
    try:
        import insight_sheet
    finally:
        sys.path.pop(0)
    for problem in insight_sheet.adapter_problems(HERE) or [None]:
        t(f'config/insight-desk.json: {problem}' if problem else 'config/insight-desk.json parses and names only real commands',
          problem is None)

    # The revenue desk adapter (config/revenue-desk.json; AGENTS.md, "Revenue desk"): it parses, and every function,
    # file and command it names exists here; bands bind nothing, spend authority is none, the store job stays off.
    from engine import revenue_desk
    for problem in revenue_desk.adapter_problems(HERE) or [None]:
        t(f'config/revenue-desk.json: {problem}' if problem else 'config/revenue-desk.json parses and names only real functions',
          problem is None)

    # The pause (config/pause.json; AGENTS.md's first paragraph): the file is here and can be trusted, so a report never
    # falls back to asking because it went missing, and only his recorded words can end a pause.
    from engine import pause
    pause_file = os.path.join(HERE, pause.PATH)
    t('config/pause.json exists', os.path.isfile(pause_file))
    pause_problem = pause.problem(json.load(open(pause_file, encoding='utf-8')))
    t(f'config/pause.json: {pause_problem or "carries his words, the day and the one step that ends the pause"}', pause_problem is None)

    cid = 'IG_EMO_REEL_C01_H03_V1_20261019'
    link = tracked('https://heartside.io/?view=gifts', cid)
    t('a tracked link is built from the creative id', link ==
      'https://heartside.io/?view=gifts&utm_source=instagram&utm_medium=organic_video&utm_campaign=hs_growth_202610&utm_content=' + cid)
    t('tracking replaces old tags', tracked('https://heartside.io/?utm_source=old&a=1', 'PIN_UTIL_PIN_C02_H01_V1_20261101') ==
      'https://heartside.io/?a=1&utm_source=pinterest&utm_medium=organic_social&utm_campaign=hs_growth_202611&utm_content=PIN_UTIL_PIN_C02_H01_V1_20261101')
    good = {'pack_date': '2026-10-19', 'kind': 'daily', 'venture': 'heartside', 'heartside_sha': '1028556df9',
            'headline': 'Monday pack', 'items': [{'platform': 'instagram', 'creative_id': cid,
                                                  'text': f'Your dog loves you too. Make their gift {link}'}]}
    t('a clean pack passes', check_pack(good, [29.0, 45.0, 59.0, 119.0, 129.0]) == [])

    def bad(text, word, platform='instagram', pp=(29.0, 45.0, 59.0, 119.0, 129.0)):
        return any(word in e for e in check_pack({**good, 'items': [{'platform': platform, 'text': text}]}, pp))
    t('an em dash is refused', bad('Love \u2014 Kuku', 'em dash'))
    t('a banned word is refused', bad('For your fur baby', 'bans'))
    t('"must-have" is refused', bad('The must-have gift', 'bans'))
    t('the not-X-but-Y turn is refused', bad("It's not a mug, it's a love letter", "it's not X"))
    t('"written by your dog" is refused', bad('Gifts written by your dog', 'retired'))
    t('a retired third-person gift line is refused', bad('In the box: "Steals your side of the bed."', 'third-person'))
    t('the retired one-line offer is refused', bad('Personalized posters, ornaments and pillows made from their photo', 'one-line offer'))
    t("the dog's own voice passes", not bad('In the box: "I hear your car before anyone else does." Love, Kuku', 'third-person'))
    t('a worn line is refused', bad('In the box: "I took your side of the bed, and I am not sorry."', 'worn line'))
    t('"in this economy" is refused', bad('A gift in this economy', 'worn line'))
    t('stacked fragments are refused', bad('Same stick. Every time.', 'stacked'))
    t('one natural sentence passes', not bad('I keep the couch warm and my eye on you.', 'stacked'))
    t('words on a gift are refused', bad('On the mug: "I hear your car first." Love, Kuku', 'words on a gift'))
    t('a portrait that carries a note is refused', bad('The portrait carries a short note from the dog.', 'words on a gift'))
    t('the note in the box passes', not bad('The note from your dog comes in the box.', 'words on a gift'))
    t('handmade is refused', bad('A handmade gift from your dog', 'handmade'))
    t('gallery quality is refused', bad('A gallery-quality portrait', 'physical quality'))
    t('a delivery promise is refused', bad('It arrives by Christmas.', 'delivery date'))
    t('the closed Christmas date is refused', bad('Order by December 4 for Christmas.', 'delivery date'))
    global CHRISTMAS_OPEN
    was, CHRISTMAS_OPEN = CHRISTMAS_OPEN, True  # the date's own grammar, for the next season
    t('"Order by December 4" passes', not bad('Order by December 4 for Christmas.', 'delivery date'))
    t('a Black Friday deal is refused', bad('Our Black Friday deal is here.', 'deal or sale'))
    t('a bare percentage off is refused', bad('Take 20% off the blanket.', 'percentage other'))
    t('an invented bundle discount is refused', bad('Black Friday: 30% off two gifts.', 'percentage other'))
    t('the bundle saving passes', not bad('Two gifts save 15%. Three or more save 20%.', 'percentage other'))
    t('the canon Christmas promise passes', not bad('Order by December 4 for delivery by Christmas to a US address.', 'delivery date'))
    t('the note on the packing slip passes', not bad('The note printed on the packing slip comes in the box.', 'words on a gift'))
    t('a mug that says something is refused', bad('A mug that says "I saw you eat the cheese."', 'words on a gift'))
    t('hand-painted is refused', bad('A hand-painted portrait of your dog', 'hand-painted'))
    # 13 Nov adversarial review: the claims rules read the ways copy really says it (SELLING.md)
    t('a note that goes on the gift is refused', bad('A short note from the dog goes on it too.', 'words on a gift'))
    t('the gift said "says" is refused', bad('The mug says "I hear your car first."', 'words on a gift'))
    t("a quote on a coffee mug in single quotes is refused", bad("On the coffee mug: 'I hear your car first.'", 'words on a gift'))
    t('a box in another clause does not excuse the gift', bad('A mug with a note on it, plus a card in the box.', 'words on a gift'))
    t('a quote that ends its sentence is its own sentence', bad('On the mug: "I hear your car first." It comes in the box.', 'words on a gift'))
    t('an embroidered name is refused', bad("Each blanket is embroidered with your dog's name.", 'words on a gift'))
    t('a word-free gift passes', not bad('Every gift is artwork only, with no words printed on it.', 'words on a gift'))
    t('the signed note in the box passes', not bad('A short note from the dog, signed "Love, Kuku", comes in the box.', 'words on a gift'))
    t('a figurative "says" passes', not bad('The mug says it all.', 'words on a gift'))
    t('an art line on a portrait passes', not bad('Every line on the portrait is painted from your photo.', 'words on a gift'))
    t('an FAQ question passes', not bad('Is there text on the mug? No, the note comes in the box.', 'words on a gift'))
    t('a quote that closes its sentence is still refused', bad('On the mug: "I hear your car first." The note comes in the box.', 'words on a gift'))
    t('a guarantee after the noun is refused', bad('Christmas delivery guaranteed.', 'delivery date'))
    t('a later order-by date is refused', bad('Order by December 10 for Christmas.', 'delivery date'))
    t('a shipping speed is refused', bad('Ships in 24 hours.', 'delivery date'))
    t('"order by December 4" never excuses a later date', bad('Order by December 4, guaranteed to arrive by December 15.', 'delivery date'))
    t('the slowest-times line passes', not bad('At the slowest times, an order placed on December 4 arrives by December 22.', 'delivery date'))
    t('the Christmas line in one sentence passes', not bad('Order by December 4 and it arrives under the tree by Christmas.', 'delivery date'))
    t('an anchor in the next sentence never excuses a promise', bad('Order by December 4. Late orders arrive by Christmas too.', 'delivery date'))
    t('a widening word beside the anchor is refused', bad('Order by December 4 and any order arrives by Christmas.', 'delivery date'))
    t('"in time for Christmas" alone is refused', bad('Your gift will make it in time for Christmas.', 'delivery date'))
    t('"by the 20th" is refused', bad('It arrives by Christmas, at the latest by the 20th.', 'delivery date'))
    CHRISTMAS_OPEN = was
    t('shipping outside the US is refused', bad('We ship worldwide.', 'outside the US'))
    t('a stray count never makes a deal a bundle', bad('20% off sitewide for the next 2 hours.', 'percentage other'))
    t('the wrong tier is refused', bad('Two gifts save 20%.', 'percentage other'))
    t('a percentage in words is refused', bad('50 percent off portraits.', 'percentage other'))
    t('the canonical tiers pass', not bad('15% off two gifts, 20% off three or more.', 'percentage other'))
    t('the tiers in another order pass', not bad('Two gifts: 15% off. Three or more: 20% off.', 'percentage other'))
    t('the tier range for bundles passes', not bad('Bundles save 15 to 20%.', 'percentage other'))
    t('a percentage with no sale in its sentence passes', not bad("I'm 100% sure it was the cat.", 'percentage other'))
    t('the swapped tiers are refused', bad('Two gifts save 20% and three save 15%.', 'percentage other'))
    t('a time limit on the bundle is refused', bad('15% off two gifts for the next 2 hours.', 'percentage other'))
    t('an invented "Black Friday only" limit is refused', bad('Save 15% on two gifts. Black Friday only.', 'urgency'))
    t('an invented "today only" limit is refused', bad('15% off two gifts, today only.', 'urgency'))
    t('a deal needs its event and cue in one sentence', not bad('Cyber Monday. I save my best naps for you.', 'deal or sale'))
    t('"only" is never a deal cue', not bad('Black Friday. He got the only thing he wanted.', 'deal or sale'))
    t('Cyber Week deals are refused', bad('Cyber Week deals are live.', 'deal or sale'))
    t('a limited-time offer is refused', bad('Limited-time offer: two gifts save 15%.', 'deal or sale'))
    t('limited-time urgency is refused', bad('A limited-time gift from your dog.', 'urgency'))
    t('BOGO is refused', bad('BOGO on every mug.', 'deal or sale'))
    t('"goes on sale" passes', not bad('The card goes on sale December 1.', 'deal or sale'))
    t('"not on sale" passes', not bad('Not on sale: the ornament.', 'deal or sale'))
    t('hand-painted with an en dash is refused', bad('A hand' + chr(0x2013) + 'painted portrait', 'handmade'))
    t('hand-drawn is refused', bad("Hand-drawn from your dog's photo.", 'handmade'))
    t('a human artist is refused', bad('Each portrait is painted by a human artist.', 'handmade'))
    t('the dog as the real artist passes', not bad('I am the real artist in this house.', 'handmade'))
    t('the softest spot on the couch passes', not bad('The softest spot on the couch is mine.', 'physical quality'))
    t('the softest blanket is refused', bad('The softest sherpa blanket you will ever own.', 'physical quality'))
    t('artisan is refused', bad('Artisan-made mugs.', 'handmade'))
    t("the Artist's touch passes", not bad("Our artist also paints the dog's toy or collar.", 'handmade'))
    t('premium-quality is refused', bad('Premium-quality ceramic that lasts.', 'physical quality'))
    t("won't fade is refused", bad("It won't fade, ever.", 'physical quality'))
    t('gallery-quality with a non-breaking hyphen is refused', bad('A gallery' + chr(0x2011) + 'quality portrait.', 'physical quality'))
    t('an invented star rating is refused', bad('Rated 4.9 stars by dog moms.', 'proof'))
    t('Biscuit, the retired host, is refused', bad('Meet Biscuit, our host', 'Biscuit'))
    t('Buddy, the host, passes', not bad('Buddy asks four questions about your dog.', 'Biscuit'))
    t('the host line prefix Biscuit is refused', bad('Biscuit: Tell me about your dog.', 'Biscuit', 'other'))
    t('"Tell Biscuit" is refused', bad('Tell Biscuit about your dog.', 'Biscuit'))
    t('Heartside\'s fictional Biscuit is refused', bad('Shown with Biscuit, our fictional AI dog.', 'Biscuit'))
    t('a customer dog called Biscuit passes', not bad('On the mug: "I hear your car before anyone else does." Love, Biscuit', 'Biscuit'))
    t('"Your dog has notes" asks Krish', bad('Your dog has notes.', 'ask Krish'))
    t('the handle is fine', not bad('Follow @yourdoghasnotes', 'ask Krish'))
    t('the retired poster is refused', bad('The Annual Review is back', 'retired'))
    t('invented urgency is refused', bad('Only 3 left, hurry', 'urgency'))
    t('invented proof is refused', bad('Our bestseller, loved by thousands of dogs', 'proof'))
    t('a was-price is refused', bad('Was $39, now $29', 'was'))
    t('grief is refused', bad('In loving memory of Kuku', 'death'))
    t('UK spelling is refused', bad('A personalised gift in her favourite colour', 'UK spelling'))
    t('"dog mum" becomes mom', bad('For every dog mum', 'mom'))
    t('another email address is refused', bad('Write to hello@krishraja.com', 'customer-facing'))
    t('the store address passes', not bad('Write to krish@heartside.io', 'customer-facing'))
    t('an exclamation in body copy is refused', bad('So cute!', 'exclamation'))
    t('Buddy has no exclamation marks either', bad('Buddy: My tail is going!', 'exclamation'))
    t('Buddy uses no emoji', bad('Buddy: Good dog \U0001F436', 'emoji'))
    t('a hashtag wall is refused', bad('#a #b #c #d #e #f', 'hashtags'))
    t('an untracked store link is refused', bad('Make yours at https://heartside.io/', 'not tracked'))
    t('a mismatched creative id is refused', any('tracked as' in e for e in check_pack(
        {**good, 'items': [{'platform': 'instagram', 'creative_id': 'IG_EMO_REEL_C01_H03_V2_20261019', 'text': link}]})))
    t('a bad creative id is refused', any('creative_id' in e for e in check_pack(
        {**good, 'items': [{'platform': 'instagram', 'creative_id': 'reel-1', 'text': 'Hello'}]})))
    t('an unknown price is refused', bad('Just $35', 'price'))
    t('a live price passes', not bad('The blanket is $129', 'price'))
    t('a sum of two prices passes', not bad('Blanket and framed portrait, $248 together', 'price'))
    t('a retired price is refused', bad('The mug is $29', 'price', pp=(45.0, 59.0, 119.0, 129.0)))
    t('a report can state revenue', not bad('Net sales $604 this week, 11 orders', 'price', 'other'))
    t('a brief may say what must not appear', not bad('Must not appear: memorial content, a countdown, AI customers', 'memorial', 'other'))
    t('a brief\'s on-screen line gets the copy rules', bad('Shot 1: the box\nOn screen: Only 3 left', 'urgency', 'other'))
    t('a brief\'s Buddy line gets the copy rules', bad('Buddy: Our bestseller', 'proof', 'other'))
    t('a store fix may name the abandoned checkout email', not bad('Turn on the abandoned checkout email in Shopify Messaging', 'death', 'store'))
    t('a store fix\'s copy line gets the copy rules', bad('Copy: Personalised gifts from your dog', 'UK spelling', 'store'))
    t('a brief\'s link is still tracked', bad('Landing: https://heartside.io/', 'not tracked', 'other'))
    t('a brief\'s em dash is still refused', bad('Shot 1 \u2014 the box', 'em dash', 'other'))
    t('an unknown kind is refused', any('kind' in e for e in check_pack({**good, 'kind': 'pitches'})))
    t('a pack without heartside_sha is refused', any('heartside_sha' in e for e in check_pack({**good, 'heartside_sha': ''})))
    t('a numbers row needs a note', any('note' in e for e in check_pack({**good, 'kind': 'numbers', 'items': [], 'numbers': [{'platform': 'shopify', 'orders': 3}]})))
    t('a guessed number is refused', any('number read today' in e for e in check_pack({**good, 'kind': 'numbers', 'items': [], 'numbers': [{'platform': 'shopify', 'orders': 'about 3', 'note': 'x'}]})))
    readme = ('# H\n\n**Picking this up? Read [`docs/V3.md`](docs/V3.md) first. Then [`docs/P.md`](docs/P.md).** '
              'What lives where: [`docs/SYNC.md`](docs/SYNC.md).\n\n- other [`docs/X.md`](docs/X.md)')
    paths, found = canon_paths(readme)
    t('canon comes from the README, in its order', found and paths[:3] == ['docs/V3.md', 'docs/P.md', 'docs/SYNC.md'])
    t('canon always adds the Canva handoff', 'design/CANVA-SOURCES.md' in paths and 'docs/X.md' not in paths)
    t('no "Picking this up" line falls back', canon_paths('# nothing')[0][:1] == ['docs/NORTH_STAR.md'])
    t('the newest dated handover wins', newest_handover(['COWORK-HANDOVER-2026-10-15.md', 'HANDOVER-2026-10-20.md', 'HANDOFF.md',
                                                         'COWORK-PROMPT-2026-10-14-V3.md']) == 'docs/HANDOVER-2026-10-20.md')
    t('no handover is None', newest_handover(['HANDOFF.md', 'SYNC.md']) is None and newest_handover(None) is None)
    hp, _ = canon_paths(readme, 'docs/COWORK-HANDOVER-2026-10-15.md')
    t('the handover comes after the README\'s list and before the always-read files',
      hp[:4] == ['docs/V3.md', 'docs/P.md', 'docs/SYNC.md', 'docs/COWORK-HANDOVER-2026-10-15.md'] and hp[4] == 'README.md')
    doc = '# T\n\n## 1. A\none\n\n## 2. Rules\nno em dashes\n### 2.1 sub\nmore\n\n## 3. Next\nthree'
    t('a section runs to the next heading of its level', section(doc, '## 2. ') == '## 2. Rules\nno em dashes\n### 2.1 sub\nmore')
    t('a missing section is None', section(doc, '## 9. ') is None)
    code = 'const A = 1;\nconst DOG_VOICE = [\n  "one",\n  "two"\n].join(x);\nconst B = 2;'
    t('a code block runs to its closing bracket', section(code, 'const DOG_VOICE = [') == 'const DOG_VOICE = [\n  "one",\n  "two"\n].join(x);')
    t('a front-matter key is its own line', section('---\nnever_publish: [a, b]\nx: 1\n---', 'never_publish:') == 'never_publish: [a, b]')
    t('an unclosed code block is None', section('const DOG_VOICE = [\n "one"', 'const DOG_VOICE = [') is None)
    files = {'README.md': readme, 'docs/V3.md': 'v3', 'docs/P.md': 'p', 'docs/SYNC.md': 's',
             'design/CANVA-SOURCES.md': 'b', 'shopify/README.md': 'r'}
    st = {'sha': 'a' * 40, 'rules_ok': True, 'canon': {p: digest(files[p])[:16] for p in paths}}
    same = {**files}
    for p, _ in RULES_SOURCES:
        same.setdefault(p, None)
    global RULES_BASIS
    saved = RULES_BASIS
    RULES_BASIS = fingerprints(same)
    try:
        t('fresh when heartside has not moved', freshness({'heartside_sha': 'aaaaaaa'}, st, lambda: 'a' * 40, lambda p, s: same.get(p)) == [])
        t('fresh when heartside moved but no canon changed', freshness({'heartside_sha': 'aaaaaaa'}, st, lambda: 'b' * 40, lambda p, s: same.get(p)) == [])
        moved = {**same, 'docs/P.md': 'p changed'}
        t('stale when a canon file changed', any('docs/P.md' in e for e in freshness({'heartside_sha': 'aaaaaaa'}, st, lambda: 'b' * 40, lambda p, s: moved.get(p))))
        t('stale when the pack names another sync', any('last sync' in e for e in freshness({'heartside_sha': 'bbbbbbb'}, st, lambda: 'a' * 40, lambda p, s: same.get(p))))
        t('stopped when rules changed', any('rules changed' in e for e in freshness({'heartside_sha': 'aaaaaaa'}, {**st, 'rules_ok': False}, lambda: 'a' * 40, lambda p, s: same.get(p))))
        t('stopped with no sync', any('no sync' in e for e in freshness({'heartside_sha': 'aaaaaaa'}, None, lambda: 'a' * 40, lambda p, s: None)))
        newer = {**same, 'docs/COWORK-HANDOVER-2026-10-20.md': 'new handover'}
        t('stale when a newer handover appears', any('HANDOVER-2026-10-20' in e for e in freshness(
            {'heartside_sha': 'aaaaaaa'}, st, lambda: 'b' * 40, lambda p, s: newer.get(p), lambda s: ['COWORK-HANDOVER-2026-10-20.md'])))
        t('fresh when the docs listing is unavailable and nothing else moved', freshness(
            {'heartside_sha': 'aaaaaaa'}, st, lambda: 'b' * 40, lambda p, s: same.get(p), lambda s: None) == [])
    finally:
        RULES_BASIS = saved
    t('RULES_BASIS is filled in', all(v != 'FILL' and len(v) == 16 for v in RULES_BASIS.values()))
    import inspect
    t('sync stores no copy of heartside\'s status', 'publish' not in inspect.signature(sync).parameters
      and not os.path.exists(os.path.join(HERE, 'state', RETIRED_COPY)))
    steward = {'sha': 'n', 'message': 'docs(steward): refresh NOW.md'}
    t('NOW.md is fresh when only steward commits follow it', now_verdict([{'sha': 'x', 'message': 'docs(steward): log'}, steward], 'n') == ('fresh', []))
    t('NOW.md is stale when other work follows it', now_verdict([{'sha': 'x', 'message': 'Fix the mug'}, steward], 'n')[0] == 'stale')
    t('NOW.md is unknown when its commit is out of reach', now_verdict([{'sha': 'x', 'message': 'docs(steward): log'}], 'n')[0] == 'unknown')
    t('Automation and merges never make NOW.md stale', now_verdict([{'sha': 'h', 'message': 'chore(heartbeat): record'}, {'sha': 'p', 'message': 'docs(harness): maintain repository administration'}, {'sha': 'm', 'message': 'Merge pull request #9', 'parents': 2}, steward], 'n') == ('fresh', []))
    gift = ('The configured baseline is USD45 mug, USD59 unframed portrait, USD119 framed portrait and USD129 blanket. '
            'Two offers are live: the automatic bundle (15% off two gifts, 20% off three or more) and the USD29 Artist\'s touch add-on. '
            'Two mugs sit USD0.79 to USD5.13 below the floor.')
    t('gift prices come from the canon baseline', canon_prices({'docs/ECONOMICS.md': gift}) == [29.0, 45.0, 59.0, 119.0, 129.0])
    t('canon sources that disagree on a price are a conflict', any(o['conflict'] for o in offers.canonical_offers(
        {'docs/ECONOMICS.md': gift, 'README.md': 'The configured retail baseline is $49 mug.'})))
    agents = open(os.path.join(HERE, 'AGENTS.md')).read()
    autos_config = json.load(open(os.path.join(HERE, 'automations.json')))
    autos = autos_config['automations']
    for off in autos_config.get('off_schedule', []):
        t(f'off-schedule job "{off["name"]}" names a job that exists', os.path.exists(os.path.join(HERE, off['job'])))
        t(f'off-schedule job "{off["name"]}" never asks to post', not re.search(r'\b(post|publish|send)\b', off['prompt'], re.I))
    for f in sorted(os.listdir(os.path.join(HERE, 'jobs'))):
        body = open(os.path.join(HERE, 'jobs', f)).read()
        m = re.search(r'Kind `(\w+)`', body)
        t(f'jobs/{f} names a kind', bool(m) and m.group(1) in KINDS or f == 'sync.md')
        t(f'jobs/{f} is on the schedule in AGENTS.md', f'jobs/{f}' in agents)
        t(f'jobs/{f} starts with a sync', 'growth.py sync' in body)
    for au in autos:
        t(f'automation "{au["name"]}" runs a job that exists', os.path.exists(os.path.join(HERE, au['job'])))
        t(f'automation "{au["name"]}" has a schedule rule', au['schedule'].startswith('RRULE:FREQ='))
        t(f'automation "{au["name"]}" never asks to post', not re.search(r'\b(post|publish|send)\b', au['prompt'], re.I))
    def card_errors(text):
        errs = []
        if '## Floor' not in text:
            errs.append('no ## Floor section')
        if re.search(r'\b(buffer|schedul\w*|publish\w*|post it|go live)\b', text.split('## Return')[0], re.I):
            errs.append('names a live queue, scheduler or publishing')
        if re.search(r'03b_Social-Schedule|Posts/', text):
            errs.append('files into 03b; a card files into its 03a session folder')
        return errs
    queue = os.path.join(HERE, 'codex/queue')
    for name in sorted(os.listdir(queue)) if os.path.isdir(queue) else []:
        if name.endswith('.md'):
            t(f'codex card {name} has a floor and no live queue', card_errors(open(os.path.join(queue, name), encoding='utf-8').read()) == [])
    t('a card with no floor that names Buffer is refused', len(card_errors('## Goal\nRe-attach the reel in Buffer.\n## Return\nx')) == 2)
    sys.path.insert(0, os.path.join(HERE, 'factory'))
    import sprint as _sprint
    sprints = os.path.join(HERE, 'factory/sprints')
    for name in sorted(os.listdir(sprints)) if os.path.isdir(sprints) else []:
        if name.endswith('.json'):
            t(f'sprint manifest {name} passes factory/sprint.py check', _sprint.errors(json.load(open(os.path.join(sprints, name), encoding='utf-8'))) == [])
    fr_bank = json.load(open(os.path.join(HERE, 'factory/bank/franchises.json'), encoding='utf-8'))
    t('the franchise bank keeps creator links out of this public repository', 'http' not in json.dumps(fr_bank))
    drive_map = json.load(open(os.path.join(HERE, 'config/drive-map.json')))
    drive_doc = open(os.path.join(HERE, 'docs/DRIVE-MAP.md'), encoding='utf-8').read()
    t('every folder in config/drive-map.json is in docs/DRIVE-MAP.md, by ID',
      all(fid in drive_doc for fid in drive_map['folders']))
    from engine import floor as floor_mod
    t('factory/floor.json is well formed: exact words, a rule and a check for every rejection',
      floor_mod.errors(json.load(open(os.path.join(HERE, 'factory/floor.json'), encoding='utf-8'))) == [])
    t('every floor entry that says code checks it names the test that shows it',
      floor_mod.unproved(json.load(open(os.path.join(HERE, 'factory/floor.json'), encoding='utf-8')), HERE) == [])
    from engine import stills as _stills
    from factory import dog_roll as _dog_roll
    _floor, _pools = _stills.load_floor(HERE), _stills.load_pools(HERE)
    t('the still check and the dog pools name only entries that are in factory/floor.json', bool(_stills.coverage(_floor, _pools)))
    _rolls = _dog_roll.roll(12, history=None, out=None, pools=_pools, floor_data=_floor)
    t('a batch of 12 rolled dogs repeats no breed and uses every setting before it repeats one', len({r['attributes']['breed'] for r in _rolls}) == 12
      and len({r['attributes']['setting'] for r in _rolls}) == len(_pools['settings']))
    t('a random roll never draws a dachshund (it can read as Buddy)', all(r['attributes']['breed'] != 'dachshund' for r in _rolls))
    t('every rolled dog prompt passes the floor\'s prompt checks once its script scores 9',
      all(_stills.check(dict(r, script_score=9), 'prompt', _floor, _pools) == [] for r in _rolls))
    t('a rolled prompt with no script score is held by spend-means-nine',
      [f['id'] for f in _stills.check(_rolls[0], 'prompt', _floor, _pools)] == ['spend-means-nine'])
    _edited = dict(_rolls[0], script_score=9, prompt=_rolls[0]['prompt'].replace('a real pet', 'a stunning pet'))
    t('an edited rolled prompt is held in Krish\'s words (real-scruffy-dogs)',
      any(f['id'] == 'real-scruffy-dogs' and 'way too perfect' in f['words'] for f in _stills.check(_edited, 'prompt', _floor, _pools)))
    import tempfile
    from contextlib import closing as _closing
    from engine import ledger as _ledger, operations as _ops, social as _social
    with tempfile.TemporaryDirectory() as tmp, _closing(_ledger.connect(os.path.join(tmp, 'local/engine.sqlite3'))) as db:
        history = json.load(open(os.path.join(HERE, 'docs/social/2026-11-09-engagement-history.json'), encoding='utf-8'))
        first = _ops.apply(tmp, db, history)
        again = _ops.apply(tmp, db, history)
        t('the social history imports cleanly and replays without duplicates',
          all(r['status'] == 'applied' for r in first) and all(r['status'] == 'already_applied' for r in again))
        t('the social history restores both engagement tests and the two channels still monitored',
          len(_social.status(db)['tests']) == 2 and _social.status(db)['monitor_remaining'] == ['instagram', 'pinterest'])
    crew = json.load(open(os.path.join(HERE, 'crew/registry.json')))['crew']
    t('crew/registry.json maps each specialist to the seven channel tasks', crew_errors(crew, {a['job'] for a in autos + autos_config.get('off_schedule', [])}) == [])
    t('a crew with an unknown task, no signal, an unscheduled job or another platform is refused',
      len(crew_errors([{'id': 'x', 'channels': ['youtube'], 'signal': '', 'tasks': {'viral': {'job': 'jobs/none.md'}}}], set())) == 3)
    vague = {t: {'job': 'jobs/daily-pack.md', 'accomplishes': 'post more'} for t in ('reel-script', 'caption-set', 'channel-plan')}
    t('a task that does not say what it accomplishes for Heartside is refused',
      any('in a sentence' in e for e in crew_errors([{'id': 'x', 'channels': ['tiktok'], 'signal': 's', 'tasks': vague}], {'jobs/daily-pack.md'})))
    same = {t: {'job': 'jobs/daily-pack.md', 'accomplishes': 'the same words for every channel make a template, not a plan'}
            for t in ('reel-script', 'caption-set', 'channel-plan')}
    t('the same outcome on two specialists is refused as a template',
      'two specialists say the same thing for one task' in crew_errors(
          [{'id': 'a', 'channels': ['tiktok'], 'signal': 's', 'tasks': same}, {'id': 'b', 'channels': ['instagram', 'facebook'], 'signal': 's', 'tasks': same}],
          {'jobs/daily-pack.md'}))
    t('every job file is scheduled or listed off the schedule, once', sorted(a['job'] for a in autos + autos_config.get('off_schedule', [])) == sorted(f'jobs/{f}' for f in os.listdir(os.path.join(HERE, 'jobs'))))
    for f in ('PLAYBOOK.md', 'BROWSER.md', 'knowledge/README.md', 'knowledge/organic-pet-commerce-engine.md', 'knowledge/organic-pet-growth-corpus.md',
              'knowledge/COPY-DOCTRINE.md'):
        t(f'{f} exists', os.path.exists(os.path.join(HERE, f)))
    # Preserved originals keep their exact bytes; the manifest is the record.
    for entry in json.load(open(os.path.join(HERE, 'knowledge/corpus-manifest.json')))['files']:
        path = os.path.join(HERE, entry['repository_path'])
        data = open(path, 'rb').read() if os.path.isfile(path) else None
        t(f'{entry["repository_path"]} matches its manifest bytes and SHA-256',
          data is not None and len(data) == entry['bytes'] and hashlib.sha256(data).hexdigest() == entry['sha256'])
    named = []
    for base, dirs, files in os.walk(HERE):
        dirs[:] = [d for d in dirs if d not in ('.git', 'local', 'node_modules', 'tests', '__pycache__')]
        for f in files:
            if f.endswith(('.md', '.json', '.yml', '.csv', '.txt')):
                path = os.path.join(base, f)
                if account_identifiers(open(path, encoding='utf-8', errors='ignore').read()):
                    named.append(os.path.relpath(path, HERE))
    t('no file names an advertising account, campaign or pixel by its number: ' + ', '.join(named), not named)
    t('knowledge/COPY-DOCTRINE.md has no em dash', '\u2014' not in open(os.path.join(HERE, 'knowledge/COPY-DOCTRINE.md'), encoding='utf-8').read())
    ignored = open(os.path.join(HERE, '.gitignore')).read()
    t('local/ is never committed (the repository is public)', re.search(r'^/?local/?$', ignored, re.M) is not None)
    from engine.control_center import report_digest
    example = json.load(open(os.path.join(HERE, 'docs/control-center/engine-report.example.json')))
    t('the Control Center report digest reproduces the protocol worked example',
      report_digest(example) == example['payload_sha256'] == 'f4351324e84aa1baf6afd1bc4d2ffadb3039ab6399b2309c2717b89a26a0a517')
    # Captions a boost may promote: the claims table, the swipe-file overlap and the variation sets.
    pp = [29.0, 45.0, 59.0, 119.0, 129.0]
    rows = {r[0] for r in AD_CLAIMS}
    t('every claims-table row has its own id', len(rows) == len(AD_CLAIMS))
    t('the claims table keeps no ad field lengths', not re.search(r'\b(?:characters?|chars?|max(?:imum)? length)\b', render_claims().split('\n\n', 1)[1], re.I))
    for rid, claim, verdict, held, fails, passes in AD_CLAIMS:
        if held.startswith('code:'):
            t(f'claims row {rid} is held by a check that exists', held.split()[1] in globals())
            t(f'claims row {rid} refuses its example', problems({'platform': 'instagram', 'text': fails}, pp) != [])
            t(f'claims row {rid} passes its counter-example', problems({'platform': 'instagram', 'text': passes}, pp) == [])
        else:
            t(f'claims row {rid} is a review row with no code example', held.startswith('review:') and not fails and not passes)
    t('every new ad rule is a row in the claims table', set(AD_CLAIM_RULES) <= rows and set(AD_CLAIM_RULES) == set(AD_CLAIM_WHY))
    _floor_ids = {e['id'] for e in json.load(open(os.path.join(HERE, 'factory/floor.json'), encoding='utf-8'))['entries']}
    _claim = {r[0]: r for r in AD_CLAIMS}
    t('the claims table and the floor agree on AI labels: the row cites no-ai-label and never asks for one',
      'no-ai-label' in _floor_ids and 'floor no-ai-label' in _claim['ai-label'][2]
      and not re.search(r'never (?:hidden|removed)|switch(?:ed)? it on|turn(?:ed)? it on', _claim['ai-label'][2], re.I))
    t('the claims table and the floor agree on AI people: two yeses, never a customer, no label',
      'ai-person-two-yeses' in _floor_ids and all(w in _claim['ai-person'][2] for w in ('yes before', 'finished asset', 'never a customer', 'no AI label')))
    t('a caption presenting a testimonial is refused whoever speaks it',
      problems({'platform': 'instagram', 'text': 'A testimonial from our presenter: best gift ever.'}, pp) != [])
    t('"not guaranteed" is not a guarantee', ad_claim_problems('Delivery dates are typical, not guaranteed.') == [])
    swipe = [{'id': 'SW-001', 'copy': 'Every morning your cat ignores you and then sits on your laptop like it pays the rent here.'},
             {'id': 'SW-002', 'copy': 'The present your sister will pretend she did not cry over.'}]
    copied = {'platform': 'instagram', 'text': 'He sits on your laptop like it pays the rent here.'}
    t('a caption that shares eight words with a swipe entry is warned about, naming the entry, and never refused',
      any('swipe entry SW-001' in w for w in swipe_warnings([copied], swipe)) and problems(copied, pp, swipe) == [])
    t('seven shared words raise no warning', swipe_warnings([{'platform': 'instagram', 'text': 'He sits on your laptop like it pays for himself.'}], swipe) == [])
    t('the overlap ignores case and punctuation',
      any('SW-002' in w for w in swipe_warnings([{'platform': 'instagram', 'text': 'THE present, your sister will pretend she did not cry over.'}], swipe)))
    t('with no swipe file there is no warning', swipe_warnings([copied], None) == [])
    t('with no swipe file the overlap check is skipped, never failed', problems(copied, pp, None) == [])
    t('the swipe file lives under local/, which git ignores', os.path.dirname(SWIPE_FILE).startswith(LOCAL + os.sep))
    with tempfile.TemporaryDirectory() as tmp:
        absent = load_swipe(os.path.join(tmp, 'none.jsonl'))
        t('a missing swipe file is skipped and said', absent[0] is None and absent[1] == [] and 'skipped' in absent[2])
        path = os.path.join(tmp, 'swipe.jsonl')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(json.dumps(swipe[0]) + '\nnot json\n' + json.dumps({'id': 'Big Brand', 'copy': 'x'}) + '\n' + json.dumps(swipe[0]) + '\n')
        read = load_swipe(path)
        t('a swipe file is read, and a bad line, a name for an id and a reused id are each reported',
          [e['id'] for e in read[0]] == ['SW-001'] and len(read[1]) == 3 and 'never a name' in read[1][1])
    var_ids = ['IG_EMO_REEL_C01_H03_V1_20261019', 'IG_ENT_REEL_C01_H04_V1_20261019', 'IG_UTIL_REEL_C01_H05_V1_20261019']
    var_texts = ['He knocked your coffee over twice this week, and now he wants a gift from you.',
                 'Gift idea for the friend whose dog runs the house: the dog, painted, on the mug she drinks from every morning.',
                 'Tag the person this dog owns. The dog has already approved the portrait, which is how it approves everything '
                 'in that house, from the couch to the good blanket you said was yours.']
    var_meta = [('the dog takes credit', 'a crime report', 'a gift buyer', 'SW-001'),
                ('the friend who has everything', 'a plain gift tip', 'someone buying for a friend', 'SW-002'),
                ('the owner as the joke', 'a direct order', 'a follower who tags friends', 'SW-001')]

    def var_pack(change=None):
        items = [{'platform': 'instagram', 'creative_id': c, 'text': x,
                  'variation': {'set': 'mug-roast', 'angle': m[0], 'hook': m[1], 'reader': m[2], 'borrowed': m[3]}}
                 for c, x, m in zip(var_ids, var_texts, var_meta)]
        if change:
            change(items)
        return {**good, 'items': items}

    def var_errors(change=None, sw=swipe):
        return check_pack(var_pack(change), pp, swipe=sw)
    t('three variations that differ in angle, hook, length and reader pass', var_errors() == [])
    t('two variations are not a set', any('a set holds 3' in e for e in var_errors(lambda items: items.pop())))
    for key in ('angle', 'hook', 'reader'):
        t(f'two variations with the same {key} are refused',
          any(f'the same {key}' in e for e in var_errors(lambda items, k=key: items[2]['variation'].update({k: items[0]['variation'][k].upper()}))))
    t('two variations that open the same way are refused', any('open the same way' in e for e in var_errors(
        lambda items: items[1].update(text='He knocked your mug clean off the table and asked for a portrait of himself on the next one, painted.'))))
    t('variations of about the same length are refused', any('about the same length' in e for e in var_errors(
        lambda items: items[0].update(text='Your dog knocked the coffee over twice this week and now wants a mug of his own, painted.'))))
    t('two variations that share eight words are refused', any('share an eight-word run' in e for e in var_errors(
        lambda items: items[1].update(text=items[1]['text'] + ' The dog has already approved the portrait, which is how it works.'))))
    t('a name in place of a swipe id is refused', any('never a name' in e for e in var_errors(
        lambda items: items[0]['variation'].update(borrowed='the big pet brand'))))
    unknown = lambda items: items[0]['variation'].update(borrowed='SW-099')
    t('a swipe id the file does not hold is refused', any('SW-099, which is not in the swipe file' in e for e in var_errors(unknown)))
    t('with no swipe file the borrowed-id check is skipped', var_errors(unknown, None) == [])
    t('a variation with no reader is refused', any('variation needs reader' in e for e in var_errors(
        lambda items: items[2]['variation'].pop('reader'))))
    recs = json.load(open(os.path.join(HERE, 'recommendations.json')))
    t('every recommendation has a stable proposal id and close event',
      all(re.fullmatch(r'heartside:rec:[a-z0-9-]+', r.get('id', '')) and re.fullmatch(r'[a-z][a-z0-9_]*', r.get('close_event', '')) for r in recs)
      and len({r['id'] for r in recs}) == len(recs))
    print(f'growth-heartside self-test passed: {n} checks')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--self-test', action='store_true')
    sub = ap.add_subparsers(dest='cmd')
    sy = sub.add_parser('sync'); sy.add_argument('--quiet', action='store_true')
    sy.add_argument('--strict', action='store_true', help='exit 3 when the live store did not answer or listed no products')
    sub.add_parser('now')
    cn = sub.add_parser('canon'); cn.add_argument('--full', action='store_true')
    sub.add_parser('store')
    lk = sub.add_parser('link'); lk.add_argument('url'); lk.add_argument('creative_id'); lk.add_argument('--platform')
    cd = sub.add_parser('codes'); cd.add_argument('manifest', nargs='?', default=os.path.join(HERE, 'factory/sprints/2026-11-S120.json'))
    pa = sub.add_parser('paths'); pa.add_argument('schedule')
    ba = sub.add_parser('batch'); ba.add_argument('action', choices=['check']); ba.add_argument('file')
    c = sub.add_parser('check'); c.add_argument('file')
    s = sub.add_parser('post'); s.add_argument('file')
    r = sub.add_parser('read'); r.add_argument('--days', type=int, default=7); r.add_argument('--kind')
    sub.add_parser('doctor')
    sub.add_parser('claims', help='What a caption may claim, given that any caption can be boosted as it stands')
    from engine import cli
    cli.add_commands(sub)
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.cmd in cli.COMMANDS:
        try:
            return cli.run(a, sys.modules[__name__])
        except (ValueError, KeyError, TypeError, ImportError, OSError, subprocess.CalledProcessError) as e:
            sys.exit(f'Not ready: {e}')
    if a.cmd == 'sync':
        st = sync(quiet=a.quiet)
        print(f'heartside_sha: {st["sha"]}')
        # The reading's notes were printed only without --quiet, so a store that stopped
        # answering left every scheduled run green and silent (2026-12-16 to 2026-12-19).
        flag = '::warning::' if os.environ.get('GITHUB_ACTIONS') == 'true' else 'note: '
        for note in st.get('notes') or []:
            print(f'{flag}{note}')
        if not st['rules_ok']:
            print('STOP: Heartside\'s rules changed. No pack can pass until growth.py is updated (AGENTS.md, rule 2).')
            sys.exit(2)
        if a.strict and (problems := sync_problems(st)):
            for problem in problems:
                print(f'STOP: {problem}')
            sys.exit(3)
        return
    if a.cmd == 'now':
        live = heartside_now()
        print('\n'.join(now_section(live)).rstrip())
        return
    if a.cmd == 'canon':
        st = load_state()
        if not st:
            sys.exit('No sync yet: run python3 growth.py sync first.')
        for i, p in enumerate(st['canon'], 1):
            print(f'{i}. {p}  (heartside {st["sha"][:10]})')
            if a.full:
                print('\n' + (raw(p, st['sha']) or '(missing at this commit)') + '\n' + '-' * 72)
        return
    if a.cmd == 'store':
        for p in store_products():
            print(f'{p["title"]:40} {", ".join(f"${x:g}" for x in p["prices"]):16} {"on sale" if p["available"] else "unavailable"}  {p["url"]}')
        return
    if a.cmd == 'link':
        try:
            if SLOT_ID.match(a.creative_id):
                cid = slot_creative_id(a.creative_id, a.platform)
            else:
                cid = a.creative_id
                code = {'tiktok': 'TT', 'instagram': 'IG', 'facebook': 'FB'}
                if a.platform and code.get(a.platform.lower()) != cid.split('_')[0]:
                    raise ValueError(f'--platform {a.platform} does not match {cid}; --platform is for a slot id (S01, V001), '
                                     'and a full creative id already names its platform')
            print(tracked(a.url, cid))
        except ValueError as e:
            sys.exit(str(e))
        return
    if a.cmd == 'codes':
        from engine import codes
        try:
            print(codes.render(codes.draft(json.load(open(a.manifest, encoding='utf-8')))))
        except (OSError, ValueError, KeyError) as e:
            sys.exit(f'Not ready: {e}')
        return
    if a.cmd == 'batch':
        from engine import batch_gate
        sys.exit(batch_gate.main(HERE, a.file))
    if a.cmd == 'paths':
        from engine import paths
        try:
            audited = paths.audit(paths.read_rows(a.schedule))
        except (OSError, ValueError, KeyError) as e:
            sys.exit(f'Not ready: {e}')
        print(paths.render(audited))
        uncounted = sum(1 for r in audited if r['path'] == 'none')
        if uncounted:
            sys.exit(f'{uncounted} row(s) have no counted path (engine/paths.py).')
        return
    if a.cmd in ('check', 'post'):
        try:
            pack = json.load(open(a.file))
        except (OSError, ValueError) as e:
            sys.exit(f'Not ready: could not read pack JSON ({e})')
        st = load_state()
        purchase = False
        if isinstance(pack, dict) and isinstance(pack.get('items'), list):
            for item in pack['items']:
                if not isinstance(item, dict) or not isinstance(item.get('text'), str):
                    continue
                public = item['text']
                if item.get('platform') in INTERNAL:
                    public = '\n'.join(line for line in public.splitlines() if PUBLIC_LINE.match(line))
                purchase = purchase or item.get('intent') == 'buy' or bool(PRICE.search(public)) or bool(offers.BUY.search(public))
        catalog_errors = []
        if purchase and st:
            try:
                st = {**st, 'store': store_products(),
                      'homepage_v3': v3_homepage(http(STORE + '/', accept_json=False)),
                      'synced_at': dt.datetime.now(dt.timezone.utc).isoformat()}
            except (urllib.error.URLError, ValueError, KeyError) as e:
                catalog_errors.append(f'purchase copy blocked: current public offers could not be confirmed ({e})')
        swipe, swipe_errors, swipe_note = load_swipe()
        errs = check_pack(pack, (st or {}).get('price_points') or (), state=st, swipe=swipe)
        errs += swipe_errors + catalog_errors
        if isinstance(pack, dict) and (pack.get('kind') == 'daily' or pack.get('production')):
            from engine.media import verify
            errs += verify(Path(HERE), pack.get('production'), pack)
        try:
            if isinstance(pack, dict):
                errs += freshness(pack, st, head_sha, raw, docs_listing)
        except (urllib.error.URLError, OSError) as e:
            errs.append(f'could not confirm heartside is unchanged since the sync ({e}); with no answer, nothing passes')
        print(swipe_note)
        warned = swipe_warnings(pack.get('items') if isinstance(pack, dict) else [], swipe)
        if warned:
            print('Warnings (they do not block):\n  ' + '\n  '.join(warned))
        if errs:
            print('Not ready:\n  ' + '\n  '.join(errs))
            sys.exit(1)
        if a.cmd == 'check':
            print(f'ready: {len(pack.get("items") or [])} drafts, written against heartside {pack["heartside_sha"][:10]}')
            return
        return store_pack(pack)
    if a.cmd == 'read':
        print(json.dumps(read_packs(a.days, a.kind), indent=1))
        return
    if a.cmd == 'doctor':
        sys.exit(doctor())
    if a.cmd == 'claims':
        print(render_claims())
        return
    ap.print_help()


if __name__ == '__main__':
    main()
