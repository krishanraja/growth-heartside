> **Live since 2026-10-19.** The first Control Center loop completed its directive, report readback and decision read on 19 October. The scheduled workflow still ran successfully on 23 October ([run 39904322191](https://github.com/krishanraja/growth-heartside/actions/runs/39904322191)). This is the original setup brief; use `docs/control-center/ENGINE-PROTOCOL.md` for the current protocol.

# Control Center brief: growth-heartside

Written 2026-10-18 by Control Center. This brief **supersedes `docs/CONTROL-CENTRE-BRIEF.md`** as the reporting contract. Krish ruled that every growth engine reports through one protocol (ADR-038 in Control Center). Packs stay for media and copy review, now kept apart per venture (PR 472, merged 2026-10-18), so `HEARTSIDE_ENABLE_CC_DELIVERY` and the `ventures` probe gate your media delivery only. Progress goes through the protocol.

## What Control Center now does for you

- **Pushes you one next action every day, chosen by rule.**
- **Puts every post and every spend that only Krish can approve on his one list on Home.** It returns his decision bound to the exact payload, which here means the `(creative_id, revision)` you hash into `payload_sha256`.
- **Shows your health, objectives, today's push and what you did** on Growth > Engines.

## Your registry row

| | |
|---|---|
| Slug in the path | `heartside` |
| `engine_id` | `growth-heartside` |
| `product_slug` | `heartside` |
| Aim | Organic posts sell more Heartside gifts than paid ads ever have, and every winning format was found by this engine and approved by Krish in one press. By 2026-12-31 as registered; Krish moved the date to 29 March 2027 on 25 December (`docs/NORTH_STAR.md`) |
| Objectives | `net_sales_usd`: target 10,000 USD per month (Europe/London, Shopify net sales); `organic_orders`: no target set yet; `organic_net_sales_usd`: net sales attributed to organic posts, trailing 4 weeks (Europe/London), registered on 29 Oct 2026 (Control Center migration `20261112200000`) with a target of 25,000 USD, the North Star's target before Krish raised it to 50,000 USD on 10 Nov (`docs/NORTH_STAR.md`). Since 12 Nov the directive takes this objective's target from this repository's own `north-star-metric` block, read by Control Center's morning North Star refresh, so a change Krish makes there needs no migration (krishanraja/control-center#718); Control Center corrected its stored copy to 50,000 the same day (read back 12 Nov). It is the North Star number Control Center reads from each live report |
| Cadence | daily |
| State | Live loop enabled. The first run completed on 2026-10-19; the scheduled 2026-10-23 run succeeded. Use the current protocol and repository workflow for operating details |

## The protocol, in short

The full spec is `docs/control-center/ENGINE-PROTOCOL.md`, with the report and directive schemas and a worked example beside it. In short:

**Base URL and auth.**
- Base: `CONTROL_CENTER_URL`, which is `https://controlcenter.krishraja.com`.
- Bearer: `Authorization: Bearer $CONTROL_CENTER_ENGINE_TOKEN`. This is a `gen1_` token issued for this engine alone. Control Center keeps only its SHA-256, and it opens this engine's routes and no others.
- Transport: HTTPS only. Follow no redirects, use bounded timeouts, and read back before retrying any write.

**Every run, in this order:**
1. `POST {base}/api/growth/engines/heartside/attempts` with `status: started`, before reading any source.
2. `GET {base}/api/growth/engines/heartside/directive` returns today's `next_action`, your objectives with their targets and latest values, his decisions of the last seven days, and the walls.
3. Do the work, inside the walls. The rule, word for word: "Nothing sends, posts, spends, deletes or changes a permission without a decision from Krish whose payload_sha256 matches what you are about to do."
4. `POST {base}/api/growth/engines/heartside/reports` with header `Idempotency-Key: {run_id}`. The body is the report envelope:
   - `schema_version` (`"1.0.0"` in this original brief; the engine now sends `1.62.0` when the report carries the forecast or the hold for an old reading, `1.20.0` when it carries its state, and otherwise the version its other fields need), `engine_id`, `product_slug`, `run_id`, `mode`, `observed_at`, `source`, `status`
   - `objectives[]`, `activity[]`, `proposals[]`, `events[]`, `holds[]`
   - `payload_sha256`: the SHA-256 of the canonical JSON without that field, with keys sorted at every depth and no whitespace

   An unknown field is refused, never dropped. Then `GET .../reports/{run_id}` and compare the digest.
5. `POST .../attempts` again with the terminal state (`succeeded`, `failed` with a lower_snake `error_code`, or `unknown`) and `finished_at`. A terminal record never changes.
6. `GET {base}/api/growth/engines/heartside/decisions?since={last run}` returns his yes and no, each with the `payload_sha256` it was made on. Act on a yes only when that digest equals the payload you are about to use. A changed payload is a new ask, and it goes back to him by itself when you report it.

**How proposals and readings are judged.**
- A proposal behind a wall (`spend` with its `amount_usd`, `send` or `post` with its `exact_payload`, or `strategy`) goes on Krish's one list on Home, where Clear approves it, Purge declines it and Bump defers it a day.
- A proposal inside the walls is yours to do. Control Center may pick it as your next push.
- Unknown is `value: null` with a `reason`, never zero. A measured zero is `0`.
- `mode: synthetic` is stored and read back but never touches his numbers or his list. Use it to prove your client before Krish switches you on. A live report is refused (409 `engine_inactive`) until he does.

**The wake-up.** Control Center wakes you once a day at 05:10 UTC (05:10 London in winter, 06:10 in summer), and again the same day when Krish gives you an instruction (1.20.0), with `repository_dispatch` of type `cc-growth-directive`, whose `client_payload` is `{ directive_id, engine_id }` and nothing else. Add that trigger to your workflow. If you do not run on GitHub Actions, pull the directive at the start of your own run instead; it is the same directive.

## How your old brief maps

| Your contract | In the protocol |
|---|---|
| `numbers` pack rows (one platform per row, null means missing, 0 means measured) | `objectives[]`, with the same rule. Net sales go in `net_sales_usd`, with `window_start`, `window_end` and `timezone: Europe/London`. Do not add overlapping windows together |
| `recommendations.json` (`title`, `why`, `next_action`, `closes_when`) | A proposal: `title`, `why`, and `close_condition.event` for `closes_when`. Give each a stable `proposal_id`, the id the brief asked Control Center to show |
| `creative_status` approved and published | A post proposal: `wall: post`, `channel`, `exact_payload` (the caption), and `payload_sha256` over `creative_id`, `revision` and the caption. Krish's Clear is the approval. Report `events[]` `creative_published` with the permalink once he has posted |
| `operator_events` into your workflow | `GET decisions`. Nothing needs to call your workflow input any more |
| The product constraint (heartside PR 13) | A `holds[]` entry with the reason. Control Center shows it without turning it into a task |
| `production.manifest` | Stays local. Name the creative and revision in `activity[]` |

## What you build now

1. The client for the six calls, behind a flag that defaults off.
2. The `cc-growth-directive` trigger on the growth workflow.
3. Proposals for posts and paid boosts. A paid boost is `wall: spend` with `amount_usd`. Your default budget stays $0, so propose a spend only when you would recommend Krish to approve it.
4. A synthetic report, read back by digest.

## What you stop

- Using packs for progress. Packs are now kept apart per venture (PR 472, merged 2026-10-18), so `venture=heartside` works for media and copy review. Progress, proposals and holds go through this protocol.
- Expecting a Posted action on report cards.

## Acceptance

- A measured zero and a missing value show differently on Growth > Engines.
- A post proposal reaches Krish's list. Clear appears in `GET decisions` with your digest. A changed caption asks him again.
- A stale run (no report for 36 hours) shows as stale, never green.

## Krish's instruction and the engine's state (protocol 1.20.0)

Ruling (Krish, 2026-11-11): every growth engine's priorities, obsessions, next steps and outstanding items feed live across Control Centre, and Krish instructs each engine with his next best action, which starts it. Krish: "They are responsible for driving the overall success of each venture, so make sure I can instruct each one with my next best action and have it get going (as well as always understand the current state of play and what's outstanding)." The full spec is `docs/control-center/ENGINE-PROTOCOL.md`, "Krish's instruction and the engine's state (1.20.0)"; what this engine sends is `docs/ENGINE.md`, "Control Center protocol loop".

- He instructs the engine from Control Center (the Engine drawer's Instruct, through the one door). Control Center carries it in the directive as `krish_instruction` and wakes this repository with the same `cc-growth-directive` dispatch, ids only.
- This run acks it `received`, by id only, and names it in the first activity line. It reads and reports and acts on no words, so a working session on this repository has to take the instruction up; the ack says so.
- An instruction never authorises a post, send, spend, delete or permission change. Walled work still goes to Krish as a proposal he approves by its `payload_sha256`.
- His words are never printed, logged, committed or reported: this repository and its Actions logs are public.

## Prepaid credits (protocol 1.16.0)

Ruling (Krish, 2026-10-29): a growth engine may spend up to its placement share of a tool's prepaid credits each cycle with no per-batch approval, and reports what it made. Krish: "Ultimately, we should be maxing out everything we can possibly max out that we're already paying for." Credits a vendor wipes at its reset are money already lost. The full spec is `docs/control-center/ENGINE-PROTOCOL.md`, "Prepaid credits: spend your share before it is wiped (1.16.0)".

**Heartside's pools** (Krish's placements in Control Center; the directive's numbers win over these):

| Pool | Placement | Your share | Resets |
|---|---|---|---|
| Higgsfield | main | about 2,400 of 3,000 credits a month | the 24th |
| Runway | main | about 1,800 of 2,250 credits a month | the 7th |
| 21st Dev | some | about 50 of 500 a month | the 1st |

Measured Higgsfield unit costs: a GPT Image still 2.75 credits, a Seedance clip 210.

**Who spends it.** The runner holds no generator keys, so the credits session spends the share when its scheduled task is on (disabled on purpose since 5 Nov; `docs/CREDITS-SESSION.md`; Krish, 2026-10-29: "Scheduled sessions"). It is one scheduled Claude session with the Control Center, Higgsfield, Runway and 21st Dev connectors. It reads the share with `get_engine_credits`, and reserves and settles each generation with `reserve_credit_spend` and `settle_credit_spend`, so Control Center takes it off the share without a report. The runner reads the block and reports `credits_spent` only for a spend of its own (`engine/credits.py`), never one the session already recorded.

**What to do, every run:**

1. Read the directive's optional `credits` block: `{ rule, pools[] }`, each pool with `share`, `share_amount`, `spent_this_cycle`, `remaining_for_you`, `pool_balance`, `resets_on`, `days_left` and `unit_costs[]`, soonest wipe first. A missing block means the read failed, never a share of zero: spend nothing from it that run.
2. Spend up to `remaining_for_you` of each pool on work that moves this engine's objectives (`net_sales_usd`, `organic_orders`, `organic_net_sales_usd`), with no proposal. Production for an approved concept comes first. Never invent work to use credits up.
3. Stills before video. Render motion only for a concept that earned it (a concept Krish approved, or a still that tested well).
4. Record each generation through the provider ledger (`docs/PROVIDERS.md`, "Prepaid credits inside an approved allocation"): `maximum_usd` stays `"0"`, `allocation` names the pool and its cycle under this ruling, and `--credit-allowance` is the pool's `remaining_for_you` from today's directive.
5. Report each spend in the report's `credits_spent[]`: `{ pool, amount, asset, objective_key }`, at most 40, with `schema_version` `"1.16.0"`. `asset` says in words what was made, never an address. Control Center takes it off the share in the next directive.

**The walls do not move:**

- Never past `remaining_for_you`. Never a top-up, a plan change or new money. Any `maximum_usd` above zero is new money and goes through the USD budget and Krish's yes as before.
- Making is not publishing. Nothing made with credits is posted, published or sent except through this repository's own rules: a post derived from a concept Krish approved goes through the go-live step under concept-level approval (`AGENTS.md`, "Autonomy"), and anything else keeps its own `go_live` proposal behind `post`. The creative bar holds; weak work is held, not proposed.
- The product on screen is always the real design (`AGENTS.md`, rule 4). Credits buy dogs, rooms and motion, never a drawn product, and an AI person only with Krish's two yeses under rule 4.
- This replaces the per-batch spend plan in `docs/briefs/2026-10-22-media-credits.md` for spend inside the share. Spend beyond it still needs his yes.
