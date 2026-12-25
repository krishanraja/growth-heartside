---
repo: krishanraja/growth-heartside
product: Heartside growth engine
as_of: 2026-12-25
head: 34291d0
lifecycle: live
production_url: none
state_doc: docs/HANDOFF.md
history_log: docs/history/LOG.md
truth_files: []
authority_order: [Heartside's canon at the synced commit (krishanraja/heartside read through python3 growth.py sync), AGENTS.md, PLAYBOOK.md, docs/ENGINE.md, BROWSER.md, docs/GET-GOING.md, docs/HANDOFF.md, knowledge/README.md]
steward: https://github.com/krishanraja/ai-harness/blob/main/docs/steward/RUNBOOK.md
never_publish: [any credential or the name of any secret, the Control Center engine token, any customer's name or email or address or dog or photo or typed answer, any named creator or the creator shortlist, Krish's personal email address, provider credit balances]
---
# Heartside growth engine: where it is right now

**Paused: "Heartside site is paused till further notice" (Krish, 2026-12-20).** The store is locked, so nothing this engine makes can sell. Propose no post, campaign or spend until Krish reopens it; the one step that does is under "What is next".

## What it is

The Heartside growth engine drafts the organic marketing that is meant to take Heartside, gifts from your dog, to $10,000 of Shopify net sales in a calendar month with low paid acquisition cost (`README.md`). A Python engine (`growth.py`, `engine/`) on GitHub Actions reads the heartside repository and the live store before every job, renders native Reels, TikToks, Stories, carousels and Pins with captions and subtitles, packages them as reviewable packs, keeps a creative and evidence history, and reports to Control Center through the growth engine protocol (`README.md`; `docs/ENGINE.md`). It never posts, sends, follows, orders, changes the store or spends on its own; the one exception is a go-live Krish approved on his list in Control Center, taken live exactly as approved (`AGENTS.md`, "Autonomy" and rule 1).

## Who it is for and why it matters for Mindmake

It is an internal engine, not sold. Its customer is Heartside: the US dog owner buying a gift that sounds like their dog (heartside's `docs/NORTH_STAR.md`). Its North Star is that by 31 December 2026 organic posts sell more Heartside gifts than paid ads ever have, with every winning format found by the engine and approved by Krish in one press (`docs/NORTH_STAR.md`).

What it proves for Mindmake: an AI engine can run a store's acquisition with a person holding every wall. Angles a writer can use:

- **Autonomy is given where it is deserved.** Krish's ruling of 19 Oct: the engine shows its plan, he approves, it builds up to go-live and asks him to review; repeated declines or poor work are how it loses autonomy (`AGENTS.md`, "Autonomy"; `8ba5523`).
- **Facts only from four places.** The live store, heartside's canon at the synced commit, a platform page read today, or the thread being answered; a missing number is "not shown", never a guess (`AGENTS.md`, rules 3 and 8).
- **It stops itself when the product changes.** When heartside ruled on 20 Oct that gift lines are the dog talking, every pack stopped until the engine took the ruling in (`ca52b75`).
- **Idle credits are not a reason to generate** (`docs/briefs/2026-10-22-media-credits.md`, "Counterpoint to carry").

Objection it answers: "An AI marketing engine will spam and invent." Here it drafts, checks every pack against the store and the canon, and cannot publish without a press bound to the exact payload (`docs/CONTROL-CENTER-BRIEF.md`).

## Where it is right now (as of 2026-12-25)

<!-- north-star-state {"week_of": "2026-12-21", "week_target": 35966, "current": 0, "current_as_of": "2026-12-21", "current_source": "Shopify Admin API orders, read only: the whole store had 0 orders in the trailing 28 days, so organic is 0", "urgency": 5, "urgency_reason": "0% of the week's target, and the store is paused"} --> **North Star number: U5, stalled while the site is paused.** Heartside net sales attributed to organic posts, trailing 4 weeks, with $0 of paid ads behind them: $0 (21 December; the whole store took no order in the window), against $35,966 this week, on the way to $50,000 by 28 December 2026. Short by $35,966 with a week left. The first organic order is still to come, and none can come while the store is locked.

**Off STOP since 29 Oct.** The rule checks are built on heartside's current sources (NORTH_STAR's number, SCOPE's non-negotiables, ECONOMICS's 26 Oct ruling, NOW's never-publish list, and Buddy's and the gift lines' voice in `n8n/build.mjs`). The live catalog last bound the blanket ($129), the portrait ($59 or $119), the mug ($45) and the $29 Artist's touch at canon prices on 29 Oct (`python3 growth.py readiness`); it cannot be read while the store is locked. The seven campaigns render from the live store's own gallery pictures, unaltered and with no label (Krish, 2 Nov), re-pinned on 12 Nov after heartside rebuilt its galleries; none uses Biscuit. The organic share is measured by the engine's own attribution read (`growth.py attribution`) and reported to Control Center as `organic_net_sales_usd` from 12 Nov.

Lifecycle: live. The engine is merged and active on `main` (`docs/HANDOFF.md`). The pause has not switched the automations off (GitHub Actions, 21 Dec): `engine.yml` and the 05:10 UTC Control Center directive still run and pass, and `sync.yml` has failed on every run since 19 Dec because the store does not answer, which is what it is built to do. The day pack, radar, creators and store jobs have been off the schedule since 14 Nov (Krish's ruling).

Live:

- The two lines in the North Star file that say which of Krish's goals this project helps, and what the project is for, are now plain sentences that make sense to someone who has never seen it. The North Star, its number, target and date are unchanged. (2026-12-25)
- The number missed its date of 28 December 2026 and keeps its size. Its date is now 29 March 2027, by Krish's ruling of 25 December 2026, with new weekly steps from 28 December. The missed date and the last reading stay in `docs/NORTH_STAR.md`. (2026-12-25)
- The North Star file now names the goal of Krish's that this repository serves, and says in one line what the repository is there to do. Its North Star, number, target and date are unchanged. (2026-12-25)
- The North Star check line is put back to an open question for Krish. A closeout note earlier on 25 December wrote "holds" over it by mistake; nothing about the pause, the target or the deadline had changed. (2026-12-25)
- A new plan this engine puts on Krish's list is now titled "A new route to the number". It says how far the reading is from this week's target, then the first step. The plan and the report's lines no longer use a word that grades the number. No target, date, reading or level changed, the pause holds, and nothing here reaches the store or an audience. (2026-12-25)
- The quality manual is at docs/QUALITY_MANUAL.md: 14 parts, each with its bar, a dated good and bad example, its check, its last result and the next thing to raise. Every pull request checks that the files and checks it names exist. The judge is now measured on 28 recorded answers from Krish and agrees on 13 (46%); its report fails below 80%, where before it always passed. A rule on the floor that says code enforces it must name the test that proves it; four did not have that code. Of the 105 posts scheduled on 18 November, 14 had a counted way to an order. (2026-12-24)
- The nightly docs steward is pinned to ai-harness #424, so its work lands even when main moves while it writes. Before, such a night went to a fallback branch. (2026-12-23)
- A pull request that adds a font Krish banned now fails the check (`font-rule.json`, #185). Only the merge gate changed: the pause holds, and nothing here reaches the store or an audience. (2026-12-23)
- The humour reads no longer lose a sound reading to how the reply cites a supplied fact. The pinned engine threw a whole reading away when the reply named the fact as `provided_facts[0]`, or put a target or an extra label where only one value fits: three of eight real replies saved from another caller. The pin is now f23129a, which keeps all eight and still refuses a fact that was not supplied or a quote that is not in the text. The joke lab now takes what a joke is aimed at from the reading's own target field, because the engine no longer returns it among the labels. Maintenance only while the site is paused: nothing here reaches the store or an audience. (2026-12-22)
- The hourly store sync is prepared for a schedule pause; manual dispatch and all strict failure checks remain intact. No storefront, publishing, spending or order-workflow change. The daily personal posting calendar recurrence was ended on 22 December, with its prior schedule retained in the event description. (2026-12-22)
- A green pull request labelled `keep` no longer merges itself here. Until today `auto-merge.yml` never read labels, so one Krish had labelled to wait would have merged as soon as its checks passed. The label counts in any letter case, and it is read again just before the merge. Only the merge gate changed: the pause holds, and nothing here reaches the store. The pinned humour engine moved to ec752c3 in the same change: the old pin had begun installing old code, which failed the required check on every pull request. (2026-12-22)
- The Heartside storefront has been behind its password since 2026-12-16, and the site is paused by Krish's word of 2026-12-20. Shopify itself reports the password setting on and the plan active (read only, 21 Dec); every page lands on /password and the product reads answer HTTP 401, so all four gifts read "public catalog could not be checked". Until 19 Dec the runs stayed green and nobody was told. Since #172 `growth.py sync` prints its notes, `--strict` exits 3 when the store does not answer, `sync.yml` uses it, and the Control Center purchase hold names the cause. (2026-12-21)

Waiting or not measured:

- The 21 Dec report to Control Center went out as `held` with one hold. All three objectives are measured (`net_sales_usd`, `organic_orders`, `organic_net_sales_usd`), and three asks are open on Krish's list: the TikTok "Link in bio" captions, the tracking codes, and the rule that restarts creators.
- Missed, with no result recorded here: A1's 20 November stop rule and its 27 November verdict on whether strangers buy (`docs/plans/A1.md`, section 2).

## What changed recently

- 2026-12-24 Current documents were read against the code and corrected, and README.md now lists every current one. Nothing reaches the store, an audience or a schedule. (2026-12-24)
- 2026-12-22 Every pull request now installs the pinned humour engine and runs the two joke lab tests that need it. They had been skipped, so a pin that did not install or no longer fitted could have merged on green. The tests make no paid call.
- 2026-12-22 The Wednesday Answers brief keeps the exact address of a site fix that names a file, such as /llms.txt or a page's Markdown copy; it used to drop the address. That fix was written on 15 December and missed its pull request by two minutes. Its address pattern could hang on a long bad address, so it was tightened before it went in, with a test. The Control Center protocol copy is 1.61.0, which changes no report field this engine sends, and the humour engine pin moved to that repository's main of 22 December. Nothing keeps these two copies in step by itself.
- 2026-12-22 A merge now waits for every check on the commit, not only `check`. The closeout fold reads the hook's hash from the one file the publisher updates. The store sync still fails while the shop is locked, and its message now names the cause: rules changed, store locked, or store not answering. The Control Center protocol copy is 1.60.0 (was 1.38.0), the humour engine pin is its current main, and the note renderer's two known dependency faults are fixed. #175 stays open: its publisher holds it until Krish lifts the pause.
- 2026-12-21 The documents say the pause first, then the outcome and the number. `docs/plans/A1.md` is named as the one plan, with its passed dates shown as missed.
- 2026-12-15 Ruling (Krish, 2026-12-15) extended rule 7 beyond the 20 approved creators to these notes; AGENTS.md rule 7, jobs/answers.md, knowledge/COPY-DOCTRINE.md and docs/GEO-AEO.md say so, and engine/ai_answers.py draft_notes builds them with synthetic-kit tests.
- 2026-12-15 Ruling (Krish, 2026-12-15) asked for off-site citation routes prepared up to the send and Markdown and llms.txt fixes; this engine prepares the target list and the heartside build brief only.
- 2026-12-08 The canon block in `AGENTS.md` moved to v2026.12.07.2 (`a6bc82b`, #156), rendered from ai-harness; it moves no product or engine state.

## What is next and what is waiting on Krish

- Next (2026-12-25): Once the site reopens by Krish's explicit decision, manually dispatch sync and verify a successful live catalog read, then restore the hourly schedule (`17 * * * *`). Preserve the other existing reopening checks.
- **On hold until the site reopens:** the read of Ads Manager and every Boost history for 1 Oct to 15 Nov (objective, destination_url and approval), due since 15 November and still open on 2026-12-21, which settles the F10 pilot and the 11 to 13 Nov burst. Codex does it first on the day Krish reopens; done when the boost audit judges both.
- **Waiting on Krish, each one word once the site reopens** (asked 29 October, still open on 2026-12-22, on the review queue as D7): New York posting times on the three Heartside Buffer channels, a heartside build session for shoppable product tags (`docs/briefs/2026-10-29-heartside-shopping-tags.md`), and the US groomer list. Every post, send and spend still needs their yes at that moment.
- **Still to rewrite:** `PLAYBOOK.md` and `STRATEGY.md` carry a 29 Oct banner saying heartside's canon wins; their Biscuit-era passages are still there and are A1's housekeeping item (section 7). Until that pull request lands, follow heartside's canon and copy nothing from them.
- **Rule on the media brief's creative direction before it is proposed.** `docs/briefs/2026-10-22-media-credits.md` asks for "your dog's performance review" stills "in the V2 voice" and a "$12 product" in which "the dog reads your review". Heartside's V3 retired the HR review builder and the poster range (heartside `docs/history/V3-GIFTS-FROM-YOUR-DOG-2026-10-13.md`), and heartside's canon beats this repository (`AGENTS.md`, rule 2).
- North Star check (2026-12-25): recalibration proposed. The storefront pause prevents organic revenue, so no weekly step can be met until Krish reopens the store. The size and the new date are his ruling of 25 December and stand.

## Read next

1. Heartside's own canon, through `python3 growth.py sync` (and heartside's `NOW.md`, read live): it beats everything in this repository (`AGENTS.md`, rule 2).
2. `AGENTS.md`: the whole operating brief, Krish's rulings and the rules that never bend.
3. `PLAYBOOK.md`: the organic commerce operating system, applied to Heartside.
4. `docs/ENGINE.md`: production, reporting and the Control Center loop.
5. `BROWSER.md`: what a session may and may never do in Krish's signed-in browser.
6. `docs/GET-GOING.md`: the build, as a checklist.
7. `docs/plans/A1.md`: the one plan, in order, held with the site.
8. `docs/HANDOFF.md`: what was delivered on 17 Oct and its verification.
9. `knowledge/README.md` and `knowledge/COPY-DOCTRINE.md`: the reference corpus and how it applies to copy.

## Do not trust

- `docs/CONTROL-CENTRE-BRIEF.md`: superseded on 2026-10-18 by `docs/CONTROL-CENTER-BRIEF.md`, as its own banner says.
- `docs/HANDOFF.md` where it says the public catalog does not offer the four V3 gifts, and that product work is in heartside PR #13; `STRATEGY.md` also points at PR #13. Heartside's chat-led store went live on 19 Oct (heartside `docs/history/HANDOFF-2026-10-21.md`, section 3), and heartside's own `NOW.md`, not that pull request, holds its product state.
- `docs/HANDOFF.md` on "seven" jobs: it is the 17 Oct record; there are eight since the Answers job of 2026-10-21 (`70fa624`), four scheduled and four off the schedule since 14 Nov (`automations.json`).
- `docs/briefs/2026-10-22-media-credits.md` on its creative direction: see "What is next" above.
- Briefs in `docs/briefs/` that ask for an Example label on product pictures (the 27 Oct revamp impact, the 29 Oct creative direction, the 2 Nov sound and scripts): Krish ruled on 2 Nov "We never need EXAMPLE badges anywhere" (`AGENTS.md`, rule 4).
- Anything in `docs/history/`, including `2026-10-22-HEARTSIDE-NOW.md`: the record, not current guidance.
