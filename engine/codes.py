"""Family discount codes, drafted for Krish to switch on: one per gift and platform, never one per post.

A code is a tracking word a buyer types at checkout. It carries no discount, because every dollar off comes out of
the profit goal. Krish creates each code in Shopify himself and registers it in config/codes.json, which is when
engine/attribution.py starts counting it. Nothing here writes to the store, to config/codes.json or to any tracked file.

Until 26 December this drafted one code per post and platform, 60 for one sprint, each for him to create by hand. A
family code says which gift and platform brought the order, not which post: factory/loop.py therefore never reads two
posts that share one as two versions of the same idea (engine/readers.py).

Only slots that sell need a code: intent buy, or the signature lane. A standalone joke never carries a code line
(docs/CHANNEL-TASKS.md). Facebook gets none, because a Facebook caption carries its own tracked link and
engine/batch_gate.py refuses one that does not.
"""
import re

PLATFORMS = {'instagram': ('IG', 'I'), 'tiktok': ('TT', 'T')}
# Reserved concept numbers, as C900 is each platform's profile link: a family, never a post (PLAYBOOK.md, "Creative ids").
GIFTS = {'gift': ('GIFT', 'C910'), 'mug': ('MUG', 'C911'), 'portrait': ('PORTRAIT', 'C912'), 'blanket': ('BLANKET', 'C913')}
RESERVED = re.compile(r'^C9\d\d$')


def selling(slot):
    """True for a slot that may carry a code line: intent buy or a signature post."""
    return slot.get('intent') == 'buy' or slot.get('lane') == 'signature'


def gift(slot):
    """The gift whose code this slot carries. A slot that shows no single gift for sale takes the general one."""
    return slot.get('product') if slot.get('product') in GIFTS else 'gift'


def draft(m):
    """One draft per gift and platform the sprint sells on, with the slots that would say it."""
    out = {}
    for slot in m['slots']:
        for platform in (slot.get('platforms') or []) if selling(slot) else []:
            if platform not in PLATFORMS:
                continue
            (word, concept), (prefix, letter) = GIFTS[gift(slot)], PLATFORMS[platform]
            code = f'{word}{concept[1:]}{letter}'
            out.setdefault(code, {'code': code, 'gift': gift(slot), 'platform': platform, 'family': f'{prefix}_OFFER_{concept}', 'discount': None,
                                  'slots': [], 'status': 'draft: Krish creates it in Shopify, then registers it'})['slots'].append(slot['id'])
    return [out[code] for code in sorted(out)]


def registry(drafts):
    """The families block these drafts would add to config/codes.json, once each code exists in Shopify."""
    return {d['code']: d['family'] for d in drafts}


def render(drafts):
    lines = [f'{len(drafts)} draft code(s), tracking words with no discount: one per gift and platform. Nothing is switched on: '
             'Krish creates each code in Shopify, then adds its line to config/codes.json.', '']
    for d in drafts:
        lines.append(f"{d['code']:14} {d['gift']:9} {d['platform']:10} {d['family']:14} {len(d['slots'])} post(s): {', '.join(d['slots'])}")
    return '\n'.join(lines + ['', 'Facebook needs no code: each Facebook post carries its own tracked link.'])
