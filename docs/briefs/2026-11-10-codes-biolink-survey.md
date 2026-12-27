# Codes, bio link and thank-you survey: drafts for Krish to switch on

Status: draft, nothing switched on. R-3 (`docs/briefs/2026-10-27-architecture.md`, 27 Oct) approved that the engine
**drafts** creator codes, post-family codes, a thank-you survey and per-post bio links, and that Krish switches each
one on. This is that draft for the sprint (`factory/sprints/2026-11-S120.json`). The engine creates no code, changes
no store setting and installs nothing (rules 1 and 9).

**North Star part it moves:** the number itself. Today a sprint sale cannot be counted: a shared bio link carries no
post, and until this change a sprint post could not carry a tracked link. With codes registered, an order that types
a post's code lands in the engine tier under that post's family. The number is unchanged until codes are live and
orders use them.

## 1. Post-family codes

- **What (changed 26 December, following his item D3's "family-level codes"):** one code per gift and platform, a
  tracking word with **no discount**. Every dollar off comes out of the profit goal, so a discount is a separate
  decision for Krish, never a default. Until then this page asked for one code per post: 60 for one sprint.
- **Which posts say one:** intent `buy` and the signature lane only. A standalone joke never carries a code line
  (`docs/CHANNEL-TASKS.md`: no product slide, hashtag or shop link on an approved standalone joke).
- **The list:** `python3 growth.py codes` prints every draft: eight, for the mug, the portrait, the blanket and a
  general gift, on Instagram and TikTok. Example: the mug on Instagram is `MUG911I`, family `IG_OFFER_C911`. Facebook
  needs none, because each Facebook post carries its own tracked link.
- **What it cannot say:** which post brought the order, only which gift and platform.
- **Switching one on (Krish):**
  1. In Shopify admin, Discounts, create the code exactly as printed. With no discount wanted, the store's own
     options decide how a zero-value code is made; if Shopify will not take one, tell the engine and it drafts the
     smallest alternative for your yes.
  2. Add its line to `config/codes.json` under `families`, for example `"MUG911I": "IG_OFFER_C911"`, in an
     interactive session. From that commit on, `engine/attribution.py` counts an order using it in the engine tier.
     Paid signals are still checked first, so a boosted order stays paid.
- **Where the code is said:** a caption or on-screen line on the selling post only, in Heartside's voice and through
  `growth.py check`. The words are drafted with the post, not here.

## 2. The bio-link landing (a brief for a heartside build session)

The store is heartside's; this repository never changes it (rule 9). A heartside session would build:

- one landing page for the profile link that lists the posts now live, newest first, each with its picture and the
  real product it ends on, linking to that product with the post's tracked link (`python3 growth.py link <url> <slot>`
  gives it);
- no badge, no invented proof and no price that is not the live store's;
- the page reads the post list from a file the engine can produce, so adding a post needs no store change.

**Blocker: TikTok has no clickable website on the profile** (Codex's 3 Nov audit, `docs/plans/2026-11-04-road-to-posting.md`).
Until the profile shows one, a TikTok viewer has nowhere to tap, so on TikTok the **code is the only signal** that
can tie a sale to a post. Either drop "Link in bio" from TikTok captions or add the link; that choice is Krish's.

## 3. The one-question thank-you survey

- **Question:** "How did you first hear about Heartside?"
- **Answers:** Instagram; TikTok; Facebook; a friend showed me; search; somewhere else.
- **Where:** the order thank-you page, set up in the heartside session; nothing is installed from here.
- **What the engine keeps:** counts per answer per week, nothing else. No answer is stored next to an order, a
  name, an email or a dog (rule 6).
- **How it is read:** a cross-check on attribution, never credit on its own. People remember the memorable touch,
  not the first one (marketingskills, attribution skill, MIT; `knowledge/corpus/external-growth-skills.md`).

## What Krish decides

1. Switch the eight codes on, or first the four for whichever platform has more US viewers (not read yet).
2. Discount or none (the draft says none).
3. Commission the bio-link page and the survey in a heartside session.
4. TikTok: add the website link or drop "Link in bio".

## 4. The tracked profile link (added 14 November): one yes counts every "Link in bio" row

Reproduced on 14 November from the 02t Sheet, read only: of its 45 rows, the 30 Instagram and TikTok rows say
"link in bio" and carry no tracked link or code, while every Facebook row has its own tracked link. Those 30 rows are
approved and already scheduled, so changing their captions would mean pulling scheduled posts.

The smallest change that counts them all is the profile link itself. `python3 growth.py paths <schedule.csv>` prints a
tracked profile URL per platform, each under a reserved creative id (`<P>_OFFER_BIO_C900_H01_V1_20261114`). Set as the
profile's website, every visit it brings lands in the engine tier as family `<P>_OFFER_C900`, so the North Star number
sees it, at platform level rather than per post. 

- **Instagram:** Krish sets the profile website to the Instagram URL `growth.py paths` prints. Recommended yes.
- **TikTok:** the same, if the profile offers a website field; otherwise its rows stay uncounted until a code is registered.
- **Then:** a session records the date in `config/profile-links.json` under `set`, and `growth.py paths` and
  `factory/schedule/build_02t.py` count those rows from that commit. From then the builder writes that URL in the row's link column.
