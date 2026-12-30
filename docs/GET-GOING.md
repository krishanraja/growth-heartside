# Get going

**Paused: "Heartside site is paused till further notice" (Krish, 2026-12-20).** While the pause stands, "Get going" starts nothing that posts, sells or spends. [NOW.md](../NOW.md) names the step that ends it.

**Start with `docs/plans/A1.md` (13 November 2026).** It is the one plan for this engine: it consolidates every open step below, the
Order Loop exhibit, LOOP.md, the review board's waiting items, the Codex queue, Sprint 120 and the briefs, in order. Work it top to
bottom; the steps below stay as history and as the detail A1 points to.

When Krish opens this repository and says "Get going", this is the work. AGENTS.md says how to use it; this file says what to do. Written 2026-10-19 by Control Center, from this engine's first live reports.

> **Production is on hold with the site.** The 9 Nov batch brief (`docs/briefs/2026-11-09-next-session-hero-and-meme-batch.md`)
> is a record now. When Krish reopens the site, a creative session starts from section 4 and H1 of A1.

## What "Get going" does

1. Read AGENTS.md to the end (it records Krish's rulings), then docs/NORTH_STAR.md. Say in one line which part of the North Star this run moves.
2. Do the first unticked step of **The build** below, completely: to its checks and one pull request. Tick it in that same pull request, with a one-line note of what it changed in the live report. If a step is blocked on something only Krish can do (a secret, a ruling), say exactly what in the pull request and on his list in Control Center, tick nothing, and go on to the next step.
3. Stop after one step, unless it took under an hour and the next step needs nothing from him.
4. When every step is ticked, "Get going" means: read the engine's latest live report and today's directive, find what most limits tomorrow's report (an unknown objective, a held proposal, a weak go-live, a check-in he declined), fix that, and add it here as a ticked step.

Never ask Krish to paste a prompt or repeat a brief: everything needed is in this repository.

## The brief

Read AGENTS.md first and follow it (it records Krish's rulings of 2026-10-19), then docs/NORTH_STAR.md, docs/CONTROL-CENTER-BRIEF.md and docs/control-center/ENGINE-PROTOCOL.md (a copy of Control Center's protocol; `bundle.json` beside it names the current copy version; this engine speaks up to 1.62.0, reads 1.22.0's AI-answer standing, and sends `withdrawn` (1.10.0) when capabilities serve it). Before you start, say which part of the North Star this work moves.

Where things stand (2026-10-19): this engine runs the Control Center loop live. Every day at 05:10 UTC Control Center writes this engine a directive and wakes `.github/workflows/control-center.yml` (`python3 growth.py cc start`, `cc run`, `cc finish`) with a `cc-growth-directive` repository_dispatch. The first live run on 2026-10-19 succeeded: it journaled its attempt, read the directive, sent a report, read it back by digest and read Krish's decisions. Control Center then spoke protocol 1.1.0 (read `stage`, `amended`, `exact_payload`, `amount_usd` and `amended_sha256` from decisions). It speaks 1.66.0 now (`docs/control-center/bundle.json`), and accepts any 1.x back: the report goes at `1.62.0` when it carries the forecast or the hold for an old reading (Step 11), at `1.20.0` when it carries the engine's state (Step 7), and otherwise at the version its other fields need (`engine/protocol.py`, `version`).

The job now is to make the daily report worth Krish's morning. Every run should leave Control Center with:

1. Every objective measured honestly: a real value with its window and timezone, or `value: null` with a specific reason. Never a zero you did not measure.
2. One best recommendation plus a few alternatives as `proposals[]` (at most 10). Each one names its `objective_key`, says why in plain words, links its evidence (https only), says its `kind` (advice, prepared or autonomous), names the event that proves it done in `close_condition`, and has an `expires_at`. Control Center picks tomorrow's next action by rule: first what Krish approved and you have not done, then a repair if the engine is failing, then the unwalled proposal on the objective with the widest gap. So make the move you most want done unwalled where you can, and aim it at the widest gap.
3. Anything behind a wall (`wall`: send, post, spend or strategy) complete enough that his yes is the whole decision: the exact words in `exact_payload`, the channel, `amount_usd` for spend, and the evidence. It lands on his one list in Control Center, where Clear approves exactly that payload, "Change it first" lets him approve his own version, and Purge declines it. Keep a proposal's `proposal_id` stable across runs: if the words change, the new `payload_sha256` sends it back to him, and his earlier yes and any version of his no longer apply.
4. `events[]` for what closed, with evidence, naming the proposal_id and the event in its close_condition.
5. `holds[]` for anything set aside, each with a reason code and one plain sentence.

Acting on his decisions: this engine is autonomous (AGENTS.md, "Autonomy"), and autonomy is given where it is deserved. Build the whole loop:
- **Plan** (`stage: "plan"`, behind `strategy`, the plan in `exact_payload`): what the engine is going to do, aimed at the objective with the widest gap. Wait for his yes.
- **Go-live** (`stage: "go_live"`, `parent_proposal_id` = the plan, behind `send`, `post` or `spend`): once the plan is approved, build everything up to go-live and propose it for his review, with the exact words, the assets and the amount, and the quality review in its evidence. Nothing goes out yet.
- **The go-live step**: when a decision approves a go-live whose `payload_sha256` matches, publish, send or spend exactly that, once, through the channel it names, then report the closing event with evidence. When `amended` is true, recompute `amended_sha256` (SHA-256 of canonical JSON of exactly `{"amount_usd": ..., "exact_payload": ...}`) and use his version, never yours. Purge means stop. Never go live from an approved plan, an interactive session or a prompt. If a channel needs a credential the runner lacks, report a hold naming the exact secret Krish must add; never ask for a value.
- **Check-ins** (`stage: "check_in"`, behind `strategy`, naming the plan, with how it is going and what comes next in `exact_payload`) at the cadence AGENTS.md sets. His yes keeps the plan going, his amendment redirects it, his no stops it for good.
- **The quality bar** in AGENTS.md holds before any go-live is proposed. Hold work below it, with its reason. Record each of his amendments and declines where the next draft reads it.

Rules that do not move:
- This repository is public. Synthetic fixtures only. No live people, drafts, business figures, tokens or production receipts in code, tests, logs, artifacts or pull requests. Public Actions logs carry counts and codes only.
- Never print or commit `CONTROL_CENTER_ENGINE_TOKEN`. This task has no token and needs none: prove every change against the repository's local protocol stand-in (the local server in `tests/test_protocol.py`). The only live writes are the scheduled Actions run and the workspace runs Krish starts.
- Never retry a write blindly. After a timeout or a 409, read back first.
- Plain English, no em dashes.

Finish with the checks below passing and one pull request whose description says, in plain words, what tomorrow's live report will say that today's did not.

### This engine on 19 October (history; `NOW.md` has the latest report)

The live report of 2026-10-19 was `held`:
- `net_sales_usd` (target 10,000 a London month) read 0 and `stale`: imported Shopify reports stop at 2026-10-16.
- `organic_orders` is missing: store totals do not say which post caused an order.
- Hold: conversion editions wait for the V3 homepage to be public (heartside PR 13).
- Proposals: "Verify the product before a sales campaign" and "Keep measurement evidence current".

## The build

- [x] **Step 0.** Corrected the status line and registry state in `docs/CONTROL-CENTER-BRIEF.md` against the completed 19 October first run and the successful 23 October scheduled run. This documentation correction does not change the live report's numbers.
- [x] **Step 1 (built 26 December, switched off).** The autonomy loop above (plan, go-live, the go-live step, check-ins) on protocol 1.1.0, proved against the stand-in: an approved plan never goes live, an approved go-live goes live once with exactly its payload, an amended one goes live in his words, a declined check-in stops its plan. Then the creative review every go-live passes: the doctrine it was checked against, at least two alternatives made, and why this one wins, in its evidence. Krish has a low tolerance for poor creative output, so a weak go-live is held, not proposed.
  Done against the stand-in: `engine/autonomy.py`, proved by `tests/test_autonomy.py`. One yes on a day's exact batch releases every post in it, once, each with a receipt (Ruling, Krish, 2026-12-26: "Yes, except my network."). It changes nothing in the live report while `config/autonomy.json` is off or the shop is paused. Three things come before it is switched on: Krish reopens the shop; he rules on who writes to Buffer, which `docs/CHANNEL-TASKS.md` gives to the Publishing desk alone; then a session builds the live publisher and the way finished files reach the runner, because the batch gate refuses a file it cannot open.
- [x] **Step 2 (replaced 13 Nov).** Keep sales fresh. No import credential is needed: the runner's own read-only Shopify app (`read_orders`) now stores the London month to date as a third attribution window (`engine/attribution.py` windows `month`), and `protocol.net_sales` reads it, so the report measures `net_sales_usd` within 26 hours of the read (stale after). Proved in `tests/test_attribution.py::test_the_month_window_feeds_net_sales`.
- [x] **Step 3 (live 29 Oct).** Measure `organic_orders`: attribute orders to organic posts (UTM-tagged links, landing site or referrer on the order, or a code per post) in weekly London windows. Build what the data supports, and where it cannot, say exactly what is missing.
  Done: `growth.py attribution` and its `engine.yml` step (`docs/ENGINE.md`, "Organic attribution"). First live read, 29 Oct (branch run 40855...): trailing 28 days, $0 organic of $0 store, one fully refunded order excluded. It runs from `main` on every `engine.yml` run, reading Shopify again at most every six hours. Since 12 Nov the report also carries the North Star number, `organic_net_sales_usd`, from the same reading (Control Center registered it that day and reads it each morning); before then Control Center's refresh read it as unknown.
- [ ] **Step 4 (waits for the reopening).** Nothing is built while the shop is paused, because it proposes posts. It rests on Steps 9, 14 and 15, which are built. Make the daily recommendation the next organic post or format test, chosen by the weekly loop in docs/CHANNEL-TASKS.md (added 2026-10-30) from this week's gap, with its 5 hooks and 5 captions in the creative review, prepared as `wall: post` with the exact copy and the asset reference, tied to `net_sales_usd` or `organic_orders`, with the evidence of what won before.
- [x] **Step 5.** When the V3 homepage goes public, release the conversion hold on the next run on its own and say why, with the evidence link.
  Done 12 Nov: the homepage check reads the journey homepage's marker as well as the 19 Oct chat's (`v3_homepage` in `growth.py`); reading only the chat's had held conversion editions since the homepage became the journey on 29 Oct (heartside `3df57cc`). With every gift live and that homepage public the report carries no conversion hold and says why in an activity line linked to heartside.io (`tests/test_protocol.py`, `tests/test_offers.py`).
- [x] **Step 6 (protocol 1.16.0, added 2026-10-29).** Prepaid credits: read the directive's optional `credits` block, spend up to each pool's `remaining_for_you` on production for approved concepts (stills before video, recorded through the provider ledger), and report each spend in `credits_spent[]` at `schema_version: "1.16.0"`, proved against the stand-in: a report with `credits_spent` validates against `docs/control-center/engine-report.schema.json`, a spend past `remaining_for_you` is refused, and a missing `credits` block spends nothing. Rules and Heartside's pools: `docs/CONTROL-CENTER-BRIEF.md`, "Prepaid credits (protocol 1.16.0)". Posting what it makes still follows concept-level approval and the go-live step.
  Done 29 Oct: the spending runs in one scheduled Claude session (its task disabled on purpose since 5 Nov; it last ran 4 Nov) with the Control Center, Higgsfield, Runway and 21st Dev connectors (`docs/CREDITS-SESSION.md`), reserving and settling every generation through Control Center so it comes off the share. The runner reads `credits` (one activity line per pool; absent is unknown), guards any spend of its own through `engine/credits.py` and the provider ledger, and reports `credits_spent` at 1.16.0 only when it spent (`tests/test_credits.py`). The runner spends nothing itself today.
- [x] **Step 7 (protocol 1.20.0, added 2026-11-11).** Krish's instruction and the engine's state: read the directive's `krish_instruction` and ack it `received` by id only, with its activity line first; report `priorities`, `obsessions` and `next_steps` from this repository's own files, only when the directive says `features.engine_state`, at `schema_version: "1.20.0"`; and make every wake's `run_id` unique with the GitHub run id. Proved against the stand-in (`tests/test_engine_state.py`): an instruction present, absent, held, a second wake the same day, and the words never in a report, an ack, the output or a file.
  Done 11 Nov, at Krish's request in an interactive session ("Get building"). Ruling (Krish, 2026-11-11): every growth engine's priorities, obsessions, next steps and outstanding items feed live across Control Centre, and Krish instructs each engine with his next best action, which starts it.

**Added 26 December 2026** from Krish's build plan for the growth engines: "Build the full plan for everything, all of it." For a paused engine he chose "Readiness behind the holds.": each step below makes the day the shop reopens productive, and none of them ends the pause, posts, sends or spends.

- [x] **Step 8.** The pause the code reads. `config/pause.json` holds his words, the day and the one step that ends the pause; `engine/pause.py` reads it. While it stands the Control Center report says the pause first, proposes only that step and counts the rest behind one hold, and every scheduled pack's headline opens with the pause. An ask whose date passed is marked `lapsed` in `review/queue.json` and is never recorded as his answer. A session sets `paused` to false only with his words under `reopened`. Proved by `tests/test_pause.py`.
- [x] **Step 9 (part of Step 1).** A gate on every batch of posts: `python3 growth.py batch check FILE` (`engine/batch_gate.py`) refuses one whose posts lack a lock or a counted route to an order, or that puts more than five a day on one platform. Proved by `tests/test_batch_gate.py`: it refuses all 105 posts of `docs/social/2026-11-18-buffer-week.json`. It also refuses F01, whose file was edited on 4 November, the day after its lock (`docs/plans/A1.md`, D15).
- [x] **Step 10.** Seven Meta checks, HS-M01 to HS-M07 (`engine/ad_audit.py`), each unknown until someone reads it and unknown again after 7 days, and the Sunday job reads the stored sessions by channel. Proved by `tests/test_ad_audit.py`. The first reading waits for a person signed in to Events Manager.
- [x] **Step 11.** A weekly forecast in the Sunday report (`engine/forecast.py`), from the sum of 13 November, and one hold when a reading is more than 7 days old. An unread factor answers unknown, never zero. Proved by `tests/test_forecast.py`, which holds the sum to the rates and the $0.50 a week the plan prints; the plan's table itself cannot be reproduced, because four of its eight factors were never written down. Today every factor is unread, so the first forecast says unknown.
- [x] **Step 12.** Corrections: account and pixel numbers are out of the boost notes and `growth.py --self-test` refuses new ones; `PLAYBOOK.md` and `STRATEGY.md` follow heartside's canon of 26 December, without the retired host; the $250 test is marked superseded and its ask (D19) lapsed. Found on the way: the copy check passed "a person checks every order", which heartside says is not what happens; it is now refused. Git history still holds the numbers, and rewriting it is Krish's decision.
- [x] **Step 13.** One brief for the shop's own session, `docs/briefs/2026-12-26-shop-follow-through.md`: cart emails, reviews, sharing from the card, a second gift, and proof the till works. All of it is built switched off. `tests/test_shop_brief.py` holds its public words to the copy check and its report example to what this engine imports.
- [x] **Step 14.** Readers proved on made-up posts (`engine/readers.py`, `engine/test_cards.py`, `tests/test_readers.py`): each post at 24 hours, 72 hours and 7 days, shop visits and carts, the till, and the ten test cards the 13 November plan wrote. Unread is never zero. A session can hand in what it read today. Reading unattended waits for a Buffer key, then a small client that uses it; the runner reading carts itself waits for a wider Shopify permission. Both permissions are Krish's.
- [x] **Step 15.** A counted route to an order for every post. `python3 growth.py codes` drafts one code per gift and platform, eight instead of 60 (`engine/codes.py`), and the batch check refuses "Link in bio" where no profile link is on record and any Facebook post without its own tracked link (`engine/paths.py`, `dead_ends`). Proved by `tests/test_paths.py`, `tests/test_codes.py` and `tests/test_batch_gate.py`. Using it waits for Krish to set the profile links and create the codes.
- [ ] **Step 16 (waits for Krish).** The creators, radar and store jobs back on the schedule. Nothing is built until he answers the ask `heartside:ask:d1-creators-by-rule`.

Step 4 is built last, once he reopens the shop.

## Checks

`python growth.py --self-test`, `python -m unittest discover -s tests -v`, the `automations.json` check.
