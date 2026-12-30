# Running the Heartside growth engine

Implementation lives here. Product, purchase and print work belongs to the
heartside repository; its own `NOW.md`, read live by `python3 growth.py sync`,
holds its current state (the 17 Oct handoff was
[heartside PR #13](https://github.com/krishanraja/heartside/pull/13), now history).
Progress reaches Control Center through the growth engine protocol
([brief](CONTROL-CENTER-BRIEF.md), [loop](#control-center-protocol-loop)); packs stay
for media and copy review.
No social publisher, customer-record reader or paid-generation scheduler exists.

## Channel tasks and the weekly loop

Which specialist runs which of the seven channel tasks, and the loop from this week's gap to the North Star: docs/CHANNEL-TASKS.md.

## Production

New/revised production follows [CREATIVE-UI.md](CREATIVE-UI.md): shared house
composition defaults, per-placement metadata and exact-file viewer evidence.
`engine/protocol.py` holds automated post proposals without a current matching
placement review, regardless of a concept's approved status. Rendering and
recording historical delivery remain separate from release clearance.

```sh
python3 -m pip install -r requirements-media.txt
# Install FFmpeg and ffprobe through the system package manager.
python3 growth.py sync
python3 growth.py readiness
python3 growth.py render campaigns/waits-at-the-door.json
```

Use the printed draft path with `growth.py check` and `growth.py post`. `post`
means internal pack storage. Central delivery is disabled unless a later
integration session explicitly sets `HEARTSIDE_ENABLE_CC_DELIVERY=1`.
`growth.py library` builds the complete seven-concept library; the manual
`handoff.yml` workflow attaches its verified output to the owner-only draft
completion release. It uses the GitHub runner identity for binary uploads and
does not change any autonomous schedule.

`growth.py bundle <pack-path> local/review/campaign.zip` creates a portable review
artifact. Unzip and open `review.html`. No web account or second dashboard is needed.

The seven checked concepts with 28 prewritten hook experiments cover three reusable families: recognition, product
proof and a question to the audience. They show only the live store's own gallery pictures, blanket and
portrait in most concepts and the mug in one; any of them may be sold. The pictures were re-pinned on 12 Nov to the
galleries Krish approved on 30 and 31 Oct: the blanket and the four portrait finishes show one example black
Labrador, and the two mugs (black and pink) the store's lead example dog. Each has native captions, hook
metadata, a declared mechanism and an audience intent. Selection falls back to a
stable seven-day rotation, never an invented trend. An eligible observed
replication candidate gets a changed opening and hook ID, holding its mechanism
constant. It is an exploratory test, not an automatically established winner.

Every pack has a 1080x1920 Instagram film, distinct Facebook/TikTok opening
editions, a cover, three Story frames, two 1000x1500 Pins, three 1080x1350 carousel
slides, SRT subtitles, checked alt text, downloadable narration and an original locally synthesized score. Restrained
push-ins preserve the actual approved product imagery. Narration imports are
supported with an approved transcript, exact source SHA, checksum and duration.
See [the AI provider contract](PROVIDERS.md). The default films combine local Kokoro neural narration with the original
score and captions. All narration remains a draft requiring human listening
review; it uses no metered provider API. See [voice provenance](VOICE-LICENSES.md). Nothing is approved or published by rendering.

The mark and the typeface are this repository's own files (`engine/assets.py`, `REPO_SOURCES`): the official icon
(`docs/brand/official/heartside-icon-master.png`) and Brygada 1918 (`engine/fonts/`, SIL OFL 1.1, its licence beside
it), copied into the render's asset folder with their checksums. They are the card look Krish approved from rendered
pictures on 25 December 2026 ("The rest you can upgrade"): the headline in ink at weight 700, the line under it in
burgundy, the dog mark, and the real gift. On a feed card or a pin the gift's picture fills the width under the words
and may run off the bottom edge. A mug, which that would cut, is shown across the full width too, in the band of
its picture that holds the whole mug (`engine/media.py`, `FEED_KEEP`, a top and a bottom); when the words leave less
room than that band, a studio picture is drawn as large as the room holds it on its own backdrop, and any other
picture whole inside the margins. On a vertical card everything stays inside the critical box and the gift is shown
whole, never smaller than before this look (its two-line headline stops at 74 px). The line under the headline is
broken evenly, so it never ends on one stray word. Copy that does not fit stops the render; words are never cut. A brand file that must come from heartside still can (`SOURCES`, read at the synced
commit; `--heartside-dir /path/to/heartside` reads via `git show SHA:path` without
executing its code). Product images are the live store's own gallery renders,
named role by role in `engine/assets.py` (`PRODUCT_IMAGES`), each recorded with
its source URL and checksum; a blank template or checkout tile is refused. A
role whose picture has left the live gallery stops the render rather than
falling back to anything else: that stopped every day's pack from 30 Oct to
12 Nov, after the galleries were rebuilt. No Example badge is added (Krish, 2 Nov). The retired fictional Biscuit entryway
scene was removed on 29 October 2026 (Biscuit is retired). Each output has file checksums, native copy digests,
product SHA and a content-addressed revision. Modified copy/files fail checking;
failed renders preserve previous output. Renderer source and FFmpeg/Pillow/zlib versions also participate in revision
identity, so different production runtimes cannot silently share an approval.
A new revision needs fresh human review.

## Autonomous draft scheduling

The `Heartside draft engine` GitHub Actions workflow checks the four scheduled
jobs in `automations.json` every 15 minutes. The day pack, radar, creators and store
jobs are under `off_schedule` since 14 Nov (Krish's ruling): never due, not in `--job all`,
run only when named. It is a single serialized writer
per branch. All scheduling uses `America/New_York`, including daylight saving;
GitHub can start late. The separate public product sync (`sync.yml`)
ran hourly until 22 December and is started by hand while the store is paused.

```sh
python3 growth.py run                 # only due jobs, idempotent per day/job
python3 growth.py run --job all       # prove all declared job types now
python3 growth.py run --job numbers   # a declared job, still idempotent
```

Every job syncs current product canon first. Failed jobs remain retryable, with
at least 15 minutes between attempts. Independent jobs continue. A two-hour local
writer lease recovers after a crash; the GitHub job timeout is one hour. Completed
jobs do not regenerate the same day's creative. Run results are under
`local/automation/`, with checked packs and review ZIPs under
`local/automation/runs/YYYY-MM-DD/`. A failed job keeps its type and, for the
engine's own checks (a `ValueError`), its reason, cut to the engine's own words
with any query string, address or token removed (`failure_reason` in
`engine/runner.py`). The reason shows in the run's summary, and the next
Control Center report holds the job with it. The runner never contacts Control Center. A changed product/catalog fingerprint
or corrected metrics refreshes affected completed jobs; unchanged inputs do not
repeat production. `run --job NAME --force` is an explicit operator rebuild.
Previous pack revisions remain in per-job history. The checkpoint excludes
duplicate review ZIP bytes; the latest review is rebuilt from verified media
after restore.

The GitHub workflow restores a validated checkpoint from its own previous
trusted same-branch run. It checks the workflow path, source repository, regular
file paths, size bounds, checksums and SQLite integrity before replacing state.
Checkpoint version two stores identical bytes once, including assets reused
across product commits; restore creates independent files after verifying every
internal duplicate. Original version-one checkpoints remain readable. Both the
engine and manual library export share one writer group and one authoritative
ledger, so any exported campaign can receive a later publication/insight record.
A missing/expired checkpoint after a previous successful run fails closed rather
than silently starting a second campaign history. The latest three checkpoints
and standalone review artifacts are kept with 90-day expiration. Hot media
and per-run files retain seven days; permanent creative/evidence ledger
metadata remains. Compressed checkpoints are capped at 100 MB. Save publication
masters separately for longer retention; this is not unlimited storage. A workflow run after restore proves idempotency.

Download `heartside-state`, extract `state.tgz`, then restore to another checkout:

```sh
python3 growth.py snapshot restore /path/to/state.tgz --replace
```

Close engine processes first. Existing state is retained in a local recovery
folder. `snapshot export local/backups/new-state.tgz` produces a consistent SQLite
backup including committed WAL records. Lists, raw customer files, tokens and
arbitrary local directories are excluded. Public-repository Actions artifacts are
not confidential storage: they contain only approved marketing/example material
and allowlisted aggregates. Never put customer or creator identities in them.
Raw creator research stays under `local/lists/` and is not checkpointed.

The runner has no private social browser or inherited connected-Shopify token.
Its numbers job uses imported aggregate evidence and names its actual windows;
its radar reads public search suggestions and labels them as suggestions, not
volume or trends. Its creator job reports the research boundary and operating
brief, without pretending it has sent gifts or verified profiles it cannot read.
Connected authoring sessions can carry out the richer research in `jobs/`.
This fallback runs unattended; fresh multi-provider generation and private
analytics collection are not silently claimed as deployed capabilities.

## Offer readiness

`readiness` binds canonical gift IDs, approved prices, available public variants
and landing-page readiness to a current catalog snapshot. The retired public
range does not establish readiness for the new range. Initial campaigns are
price-free audience materials. Purchase copy must name exact structured `offers`
and match that gift's actual live price and destination. A bundle discount needs
current confirmation that the store applies it, not merely a canon price table.
No Christmas order-by deadline is promised without current confirmation.

## Aggregate measurement

Use connected Shopify analytics after verifying Heartside and its IANA timezone.
Read reports, never order/customer records. Schema: `platform: shopify`,
`scope: store`, `currency: USD`, `source`, offset `observed_at`, `period` with
inclusive `start`, exclusive `end`, verified `timezone`, and the tool's `result`
(`shopDomain`, `columns`, one ungrouped `rows` entry), or explicit allowlisted
aggregate `values`. The verified store's Shopify handle is never published: it is the
`HEARTSIDE_SHOP_DOMAIN` repository variable, and `heartside.io` is always accepted. The shop's
IANA timezone was verified as `Europe/London`; a display abbreviation such as
BST must not replace that zone. Source reporting days are independent of New
York job times.

```sh
python3 growth.py metrics import local/metrics/report.json
python3 growth.py metrics report --start 2026-10-01 --end 2026-10-17 --timezone Europe/London
python3 growth.py dashboard --start 2026-10-01 --end 2026-10-17 --timezone Europe/London
```

Only finite allowlisted totals/rates are imported. Customer fields, grouped
rows, wrong stores and invalid counts fail. Null stays missing. Corrected windows
replace prior observations; rates and overlapping windows are never summed.
Partial coverage remains explicit. Refunds can make net sales negative.
Month-to-date corrections are needed even when daily imports already exist.

`dashboard` prepares numbers and progress packs in the existing central format,
with source observations, timezone, coverage and prepared recommendations. It
works without central credentials. Store totals are never allocated to the
latest creative. The actual October 1–16 audit showed one order and zero net
sales; it is not proof of current V3 conversion or organic attribution.

## Publication and creative insights

```sh
python3 growth.py creatives mark CREATIVE_ID FULL_REVISION approved
python3 growth.py creatives mark CREATIVE_ID FULL_REVISION published --url REAL_PLATFORM_URL
python3 growth.py insights import local/metrics/creative-observation.json
python3 growth.py insights decisions
```

Only an operator may record a real publication after it happens. An insight
requires that exact published revision, matching platform, an allowlisted HTTPS
report surface, offset publication/retrieval timestamps, an attribution field
and allowlisted aggregate values. See `examples/creative-observation.json` for
the schema; it is illustrative data, never imported as evidence. Native attention
cannot carry orders/net sales. Shopify attribution requires an explicit filter
to the exact `utm_content` creative ID. Observations replace lifetime snapshots;
they are not additive and do not change the whole-store revenue ledger.

A pilot replication candidate needs current native evidence, at least 2,000
reach, 48 hours, observed sends, two same-platform peers in the same 48-hour
age band, at least 10 sends/1,000 reach and twice their median rate. These are
experimental thresholds, not validated benchmarks or statistical significance.
Sparse, stale or absent metrics stay inconclusive. No command scales spend or
publishes. Unattributed sales and unknown costs remain unknown.

## Recovery and verification

```sh
python3 growth.py --self-test
python3 -m unittest discover -s tests -v
python3 growth.py ledger backup local/backups/new-ledger.sqlite3
```

Checks cover copy/offer gates, current source binding, real FFmpeg exports,
cache/tamper/failure behavior, publication evidence, aggregate corrections,
overlap, provider budgets and uncertain submissions, conservative insights,
DST schedules, idempotent/retryable jobs, archive traversal and checkpoint
recovery. CI installs the media runtime. No test calls a paid provider, social
publisher or production database.

## Feed human records back into hosted state

The hosted ledger can accept bounded operator evidence without publishing
anything or using Control Center. Use the engine workflow's `operator_events`
input with a JSON array, and choose the declared `report` job to refresh the
progress/decision pack. The same array works locally with:

```sh
python3 growth.py events import local/operator-events.json
```

Local imports stay local. To update scheduled runs, supply the evidence to the
GitHub workflow; do not assume another checkout automatically syncs its SQLite
file. An eventual central UI can use this same typed contract.

## Social history: engagement tests and first followers

Krish, 2026-11-09: the engine must keep and learn from what the social desks do,
inside the existing system. A third operator event type, `social`, carries it:

```json
{"event_id": "social:<subject>:<what>", "type": "social", "record": {...}}
```

`record` is one of three exact shapes (`engine/social.py`):

- `engagement`: one stage of one test (`test_id`), in order `proposed`,
  `approved` (with Krish's exact words and scope), `handed_off`,
  `live_verified` (with the permalink evidence and the real publication time),
  `evaluated` (with the outcome and decision), or `held`/`cancelled`. The exact
  text cannot change under the same `test_id`: a new wording is a new test.
- `follower_check`: one channel's count at one time, `counted` with a whole
  number or `unavailable` with none. Unavailable is unknown, never zero, and
  never replaces the last successful count.
- `monitor`: the first-follower monitor's state per channel: `watching`,
  `delivered` (its test was brought for review) or `retired`.

Times are UTC. A time known only to the day is the date at 00:00 with
`at_precision: "day"`, never a guessed hour. Records are append-only; a
correction is a new record whose `supersedes` names the event it corrects.
Only public brand facts go in: brand-authored text, public brand post URLs and
aggregate counts. No commenter, follower or customer identity.

Read it back with `python3 growth.py social status` (`--json` for the full
record): every open test with its owner and next action, the 48-hour window
counted from verified publication only, and each channel's last successful
count kept apart from its latest attempt. The radar pack carries the same lines
and the report writes `social.json` beside `decisions.json`. The history the
desks built from 4 to 9 November is
`docs/social/2026-11-09-engagement-history.json`; a fresh session restores it
with `python3 growth.py events import docs/social/2026-11-09-engagement-history.json`,
and replaying it changes nothing. Its runtime copy travels in the existing
checkpoint like the rest of `local/engine.sqlite3`.

`creative_status` events contain exactly `event_id`, `type`, `creative_id`, full
`revision`, `status` and `url` (null except a real publication permalink).
`insight` events contain exactly `event_id`, `type`, `observation`, using the
creative aggregate schema above. See `examples/operator-events.json`. Its
placeholders are deliberately invalid; never import illustrative observations
as real evidence. Approval/publication validates the exact stored media first.

Event IDs are stable. A replay is a no-op; reusing an ID for changed evidence
fails. Partial batches retain per-event receipts, so a retry skips the applied
prefix. The workflow checkpoints even when a later event fails. Unknown fields,
customer records, unsupported statuses and ambiguous or modified media fail.
A status record asserts what the human actually did; it never posts, sends,
orders or generates media on their behalf. Report fingerprints include creative
status and insight observations, so importing evidence refreshes the learning
report without replacing a completed day's creative.

## Reading the posts back

`engine/readers.py` keeps each sent post's numbers at 24 hours, 72 hours and 7 days. They feed the winners and stops of
`factory/loop.py`, the test cards (`engine/test_cards.py`), the forecast, the check-in after a go-live's first results, and
the report's `post_metrics` where Control Center takes them. See them with `python3 growth.py cards`.

- **How they arrive.** As operator events (`growth.py events import`), counts only:
  - `posts`: `reading` is `source` (`buffer`), `since`, `observed_at` and `posts`, Buffer's own Post objects with their metrics;
  - `shop_report`: `report` is the store-wide aggregate `growth.py metrics import` takes;
  - `till`: `reading` is the payments readback of `docs/briefs/2026-12-26-shop-follow-through.md`, 5a;
  - `card`: `reading` is `name`, `value`, `as_of` and `source`, for a number only a person can read.
- **Unread is never zero.** Buffer prints 0 for a post it never measured, so a post with no reach and no views is unread.
- **Only this engine's channels** count (`HEARTSIDE_BUFFER_CHANNELS`), because the Buffer account is shared. Unset, nothing is read.
- **Nothing reads by itself yet.** The runner has no Buffer key, which is Krish's to add, and this repository has no client
  that opens a connection to Buffer. `readers.pull` takes such a client once there is a key.

## The weekly forecast

`engine/forecast.py` works out what four weeks at the present pace would bring, from the sum in
`docs/plans/2026-11-13-order-loop.md`, and compares it with the step four weeks on. The Sunday report opens its items with
it and writes `forecast.json`. It reads dollars per order from the attribution reading and orders per visit from the
imported reports; the other factors arrive as operator events of type `forecast`. One factor unread, or read more than
7 days ago, makes the answer unknown. A reading that has gone too old is one hold in the daily report.

Where Control Center serves `features.forecast` and `features.reading_stale` (protocol 1.62.0), the daily report also puts
the forecast on `organic_net_sales_usd`: this week's step, the newest four weeks of sales, and whether the present pace
reaches the step. Any number not read is null and the answer is unknown. Its words name no amount of money. Sales read more
than 7 days ago, or never, become the hold `reading_stale`, which sits after the pause hold and never replaces it.

## Boost audit

`python3 growth.py ads audit [--traffic FILE] [--boosts FILE] [--json]` checks every imported `boost` record
(`engine/social.py`) against Krish's boost rulings and an optional aggregate sessions file (sessions and cart adds by
channel and period, read in Shopify analytics), and the Sunday report job writes the same as `ads_audit.json`. Each
check ends pass, fail, unknown or not applicable, weighted by severity; unknowns lower evidence coverage, never the
score, and below 60% coverage no score is shown (the method of Claude Ads, re-implemented as code;
`docs/audits/2026-11-15-hyperframes-and-claude-ads.md`). Diagnostics compare a boost only with Heartside's own other
boosts. It reads and proposes; it never reaches an ad account. Seven more checks, HS-M01 to HS-M07, ask whether Meta's
numbers can be believed; each stays unknown until a `measurement` record less than 7 days old answers it
(`docs/PAID-BOOSTS.md`, gates 8 to 14). The sessions file arrives as an operator event of type `traffic`.

## Motion templates (HyperFrames)

`factory/hf.py` renders the factory's HTML motion templates with HyperFrames, pinned and without telemetry
(`factory/hyperframes/README.md`): words from the bank by id, the store render byte for byte, PNG frames into the
corpus export preset, then `codex/check_picture.py` and `lock.py media` like any post.

## Control Center protocol loop

Control Center wakes this repository once a day, at 05:10 UTC (05:10 London in
winter, 06:10 in summer), with a `repository_dispatch` of type
`cc-growth-directive`, and again the same day when Krish gives this engine an
instruction. The
[Control Center directive](../.github/workflows/control-center.yml) workflow
then runs the protocol in
[docs/control-center/ENGINE-PROTOCOL.md](control-center/ENGINE-PROTOCOL.md).
A manual run from the Actions tab does the same, as `live` or `synthetic`.

1. `growth.py cc start` records the attempt as `started` before any source is read.
2. The workflow restores the engine's latest trusted checkpoint, read only. This
   loop never writes a checkpoint, so `engine.yml` stays the only writer of engine state.
3. `growth.py cc run` reads today's directive, syncs product truth, reads the
   ledger, builds the report, sends it with `Idempotency-Key: <run_id>`, reads it
   back and compares `payload_sha256`, reads Krish's decisions from the last
   seven days and closes the attempt as `succeeded`, `failed` with a lower_snake
   code, or `unknown` when a write's outcome cannot be read back.
   While `config/pause.json` says the shop is paused, the report opens with that, proposes only the reopening step
   and holds the rest, asks included; while Krish holds the engine in Control Center it proposes nothing (`engine/pause.py`).
   Before the report it reads Krish's decisions on `review/queue.json`'s asks (I-24): the open asks go first,
   behind their wall, in priority order; an ask he answered on its current words is not sent again and is
   listed as "Answers to apply" by id; decisions it cannot read hold `decisions_unread`. `growth.py cc queue`
   is the same read for a session's start.
4. If a step between them fails, `growth.py cc finish` closes the attempt as
   failed with `checkpoint_restore_failed`.

It renders no media and calls no paid provider. It never posts, sends,
publishes or spends.

**The autonomy loop (`engine/autonomy.py`), switched off.** A plan or a day's posts arrive in `engine.yml` as an
operator event of type `autonomy`, pass the batch gate and the creative review, and are kept in the ledger. The daily
report then shows Krish the plan, the day's batch once the plan is approved, and a check-in every other day. The go-live
step in `engine.yml` releases a batch he approved: each post once, within 90 minutes of its time, claimed in the ledger
before the publisher is called and read back after. Its run fails, so that he is told, when a post's outcome is
unknown or when one was already scheduled before his no; it never unschedules. `python3 growth.py autonomy status`
says where it stands. `config/autonomy.json` is off, only a stand-in publisher exists, and the pause blocks it.

| Part of the report | What the engine sends |
|---|---|
| `net_sales_usd` | Imported Shopify net sales for the London month to date (on the 1st, the month that closed). `measured` only when imported windows cover every day, `stale` when they stop earlier (the window says where), `missing` with a reason otherwise. Overlapping windows are never added together |
| `organic_orders` | Orders attributed to organic posts over the trailing 28 London days, from the latest stored reading of `growth.py attribution` ("Organic attribution" below). `measured` for 26 hours after the read, then `stale`; `missing` with the reason until the read-only Shopify app has been read |
| `organic_net_sales_usd` | The North Star number (`docs/NORTH_STAR.md`): net sales attributed to organic posts over the same trailing 28 London days, from the same reading, in USD, `measured`, `stale` or `missing` exactly as `organic_orders`. Control Center registered it as this engine's objective on 12 Nov and reads it from the latest live report each morning (`docs/control-center/ENGINE-PROTOCOL.md`, "Your own number") |
| `proposals` | Each recommendation in `recommendations.json` (its `id` is the stable `proposal_id`, `close_event` its close), and each approved creative whose media and caption still match its render manifest as `wall: post`. The caption is `exact_payload`, the platform is `channel`, and `payload_sha256` is the SHA-256 of canonical `{caption, channel, creative_id, revision}`. It expires when the hot media is pruned. No `spend` proposal: the budget is $0 and the engine recommends no boost |
| `events` | `creative_published` with the permalink, for each publication recorded in the last 14 days |
| `holds` | The product constraint from heartside PR 13, read from current product truth: purchase claims while the catalog differs from the canon, then conversion editions until the V3 homepage is public (the 19 Oct chat or the 29 Oct journey, `v3_homepage` in `growth.py`). With neither held, an activity line says so, linked to heartside.io. Also approved creatives that could not be verified, and each scheduled draft job whose latest run, today or yesterday (New York), failed, with the runner's reason and whether that day runs again (a later completed run of the same job clears it) |
| `status` | `degraded` when product sync failed or no checkpoint was available, otherwise `held` when anything is held, otherwise `ready` |
| `priorities` (1.20.0) | Only when the directive says `features.engine_state`. First this repository's North Star (`docs/NORTH_STAR.md`: the metric, the target and its deadline, this week's rung, and Control Center's own reading and urgency when the directive carries `north_star.own`), then each product constraint the report holds, then each standing recommendation in `recommendations.json`, at most 5 |
| `obsessions` (1.20.0) | Only Krish's own quoted aims, from `OBSESSIONS` in `engine/engine_state.py`: the North Star sentence (18 Oct) and his two lines of 14 Oct in `AGENTS.md`. Each is sent only while its quote is still in its file, so none is invented or left stale |
| `next_steps` (1.20.0) | The first unticked step of `docs/GET-GOING.md` (waits on the engine), then each bullet of NOW.md's "What is next and what is waiting on Krish": one that names Krish or asks for a ruling waits on him, a dated `Next (YYYY-MM-DD)` keeps its date, at most 5 |
| `instruction_acks` (1.20.0) | When the directive carries `krish_instruction` and no earlier live report of this engine received it (`GET reports?recent=10`): one `received` ack, and the first activity line names the instruction by id. This run reads and reports only and acts on no words, so it never sends `started` or `done`; an instruction that reaches a held engine is also acked `blocked` ("Engine held"). The words never leave `engine_state.instruction`: the Actions output shows the id and a SHA-256 digest only |

Every 1.20.0 line is one plain line of at most 200 characters (an ack's 280), cut at a whole sentence where it can be, and a line with an address or a phone number is left out (Control Center's own check), so one line never refuses the report. The report is sent at `schema_version` `1.20.0` only when it carries one of these fields; before Control Center serves `features.engine_state`, nothing new is sent. Ruling (Krish, 2026-11-11): every growth engine's priorities, obsessions, next steps and outstanding items feed live across Control Center, and Krish instructs each engine with his next best action, which starts it.

The run id is `heartside:<London date>:directive-<GitHub run id>` for a
dispatch (the daily push, or a second wake the same day when Krish gives an
instruction), `manual-<GitHub run id>` for a manual run, with `-a<n>` on a
rerun and `synthetic-` in front in synthetic mode, so no wake or rerun ever
collides with another report. The attempt id is the same string.
A 409 is read back, never retried. A decision binds to its `payload_sha256`:
a declined payload is not proposed again, a changed payload goes back to Krish,
and an approved post still waits for him to post it by hand and record the
permalink through the engine workflow's `operator_events`, after which the next
report carries the `creative_published` event.

The bearer is the `CONTROL_CENTER_ENGINE_TOKEN` secret, given only to the
`growth.py cc` steps of `control-center.yml` and, when the switch below is on, the kits step of
`engine.yml`; `CONTROL_CENTER_URL` is a repository variable. The
client uses HTTPS only, follows no redirect and times out after 20 seconds. It
never prints, logs or stores the token; failures are codes. With no secret the
step fails with "CONTROL_CENTER_ENGINE_TOKEN is not set" and makes no request.
`python3 growth.py cc kits` reads Heartside's AI-answer standing on its own
(`GET answers`) and keeps answers-engine's (formerly AEO-Engine's) win kits (1.26.0,
`features.ai_answers_detail`) under the gitignored `local/control-center/`,
outside the checkpoint, for the Wednesday Answers brief. It is read only, prints
counts. `engine.yml` runs it on Wednesdays, before the Answers brief, when the
repository variable that step names is `yes`. Krish answered that ask on
14 November (`docs/plans/A1.md`, D21); whether the variable is set is read live
in the repository's Actions variables. While it is not, the brief says it is
held, and a session can run `cc kits` first (`jobs/answers.md` step 2).
`python3 -m unittest tests.test_protocol` proves the loop against an in-process
stand-in; the CLI's default `--mode synthetic` never touches Krish's numbers or list.

### What Krish already decided

Before a report goes, the engine asks Control Center what Krish already decided about each question in it that needs him, by its title (`POST earlier`, only where the capabilities say `features.earlier_answers: true`). The answer is codes, dates and this engine's own proposal ids, never his words. A strategy question goes unasked only when his newest answer to the same title was No ("not now" does not count) or when the same title is already waiting for him under another id. A send, a post, a spend, a go-live and a check-in always go, because the title is not the whole of what he would be approving; a close match is counted and never decides anything. One activity line says what was left out by id and date, and how many could not be checked: a failed read sends every question as before and is never taken as "nothing found". An earlier answer is never a permission. The rule is `engine/earlier.py`, called by `checked` in `engine/protocol.py`; the tests are `tests/test_earlier.py`.

### Consulting divergent-thinker (dormant until Control Center serves it)

divergent-thinker, now named divergence-engine, is the fleet's divergent thinking engine; the engine's own lines still print the old name. Control Center serves it to this engine on one route,
`POST /api/growth/engines/heartside/divergent`, on the same bearer as the report (control-center PR 963). Every use
below first reads `GET capabilities` and does nothing until `features.divergent` is `true`: no call, no error, one
quiet line ("divergent-thinker is not served"). So this ships before Control Center merges the route, and it switches
itself on when Control Center does. All of it is in `engine/divergent.py`.

| Where | When | What it asks | Cost |
|---|---|---|---|
| `growth.py cc run` | Live mode only, the report would carry no proposal, the engine is not held, and its own urgency is U4 or U5 (the directive's `north_star.own`, else NOW.md's state line) | `diverge`: `target: strategy`, three sparks, the problem from live store truth and the North Star line (never a customer's details), the U5 plays of the newest `docs/plans/*order-loop*.md` plus four generic moves as cliches, and `growth.py`'s `BANNED` and `SLOP` as banned words | About 25 model calls, about $1.30, on Control Center's side. Once a day: a marker under `local/control-center/`, Control Center's own cap (429), and none while a spark plan proposed in the last 7 days still waits on Krish |
| `factory/jokelab.py screen` | After the retread and duplicate gates | `score`: the kept candidates against the live posts and floor lines as the obvious, namespace `growth-heartside:jokes`. `rejected_gravity` and `rejected_archive` are rejected and labelled | Zero model calls |
| `growth.py events import` | After an import that applied new events | `record`: newly live public brand words (a live engagement's text, a published creative's caption when its pack is on this machine), namespace `growth-heartside:jokes` | Zero model calls |

The walls. A spark is held, with its reason in the report's activity, when it fails this engine's own copy and claims
checks (`growth.problems`, as for an email draft) or a wall in `WALLS`: other people's photos or dogs without their
recorded permission and AI-made art taken into a community (the two plays of the 18 Nov live run that read well and
could not go out), outreach in bulk, a spend, an AI person as a customer, or customers' details. The best spark that
passes becomes one plan behind `strategy` (`stage: plan`, the plan in `exact_payload`), shaped as
`recommendations.json`'s plans are. On Krish's list it is titled "A new route to the number: <the spark's title>". The
plan says where the number stands before anything else: the reading with the day Control Center read it, this week's
target and the distance between them, from the directive's `north_star.own` (`standing` in `engine/divergent.py`). With
no reading it says "not measured yet". When either figure did not come as a number it says no distance is given, and
gives the level. Then it gives the first step. Neither the plan nor any line of the report grades the number or the
work with a word such as "recovery" or "stalled" (`tests/test_divergent.py`, `PlainWords`). The plan carries one
evidence item `{ "label": "divergent-thinker spark <rank>, run
<runId>", "url": null }` so Control Center can count his approvals of engine-made ideas. One ask per engine at a time
holds on his list, so the other sparks stay in the activity, by title, in reserve. A 429, 503 or any other refusal is
one activity line and never fails the run. Nothing here posts, sends or spends: a plan he approves is built up to
go-live and goes back to him ("Autonomy" in `AGENTS.md`). `python3 -m unittest tests.test_divergent` proves it
against stubs and the local stand-in.

**At will.** Any session can consult it directly with `python3 growth.py divergent <op> [options]` (`consult` in
`engine/divergent.py`), on the same served check and bearer:

| Op | Options | Cost |
|---|---|---|
| `map` | `--problem`, `--context` | 1 model call |
| `provoke` | `--problem`, `--context`, `--count`, `--cliche` (repeatable), `--target`, `--temperament` | 2 calls, about $0.15 |
| `challenge` | `--problem`, `--idea`, `--context` | 3 calls |
| `diverge` | as `provoke` | About 25 calls, about $1.30, one a day for this engine (it writes the daily marker, so the report skips that day) |
| `score` | `--problem`, `--ideas-file` (JSON list or one per line, up to 100), `--obvious-file`, `--judge` | Free with `--obvious-file` |
| `record` | `--items-file` | Free |

`--lane <name>` sets the namespace to `growth-heartside:<name>` (default `growth-heartside`). `bannedWords` is always
`growth.py`'s `BANNED` and `SLOP`. It prints Control Center's JSON and exits 0, or 1 when `score` flags any idea
(status not `accepted`), or 2 when the route is not served, the engine is held (only `score` and `record` run then;
the directive is read first, and an unread directive never generates), Control Center is unreachable, a cap (429) or
the embedder (503) refuses, or the command is misused, with the reason on stderr. It never retries and never writes
to Krish's list: a spark becomes a proposal only through the normal path and its walls. Control Center caps this engine
at 20 quick calls and $5 a day.

## Verified conversion media

The renderer also accepts `intent: buy` with one declared unit of a live gift,
the exact live product `destination`, and current gift `offers`, when the film
shows that gift. Every gift qualifies, the mug included (Ruling, Krish,
2026-10-29). The same copy, price, availability, source, subtitle, narration and
media checks apply. Put `{link}` in native captions; rendering supplies a separate
tracked destination for every creative ID. Structured offers are included in
purchase-copy digests. A different gift, wrong price, unavailable product or
missing link fails before production. No discount, delivery deadline or checkout
result is invented.

When the gifts and the homepage are public and the catalog is current, the
scheduled fallback tests a conversion edition every third day for the gift the
film ends on, when the film shows only that gift; a film that also shows
another gift stays an audience edition that day, because its alt text names
the other gift and purchase copy may not name a gift it does not declare. It reads the canon's configured price and the live destination;
the remaining days keep recognition and sharing hypotheses. An authoring session can prepare its own verified purchase spec using
these same boundaries. For Instagram/TikTok, place the prepared URL in the
appropriate link surface by hand; a shared bio link does not establish which
Reel caused an order. Direct Story/Pin links provide more specific evidence.

## Organic attribution

`python3 growth.py attribution` reads which store orders came from organic posts
and stores aggregates only (`engine/attribution.py`). It runs in `engine.yml`
before the draft jobs, at most every six hours.

- **Tags.** Every tracked link carries `utm_source` (the platform),
  `utm_medium` (`organic_video`, `organic_social`, `organic_search`,
  `product_listing` or `email`), `utm_campaign` (`hs_growth_YYYYMM`) and the
  creative id in `utm_content`. The post family is the creative id's platform,
  pillar and concept, for example `IG_EMO_C90`.
- **Tiers.** `engine` (this engine's tags), `organic_social` (a social
  referrer or organic tags), `organic_search`, `paid` (a paid medium or an ad
  click id, never counted even when tagged), `pending` (Shopify's journey not
  ready, up to 72 hours) and `direct`. Organic posts are `engine` plus
  `organic_social`. Test, cancelled and `hs-internal` orders never count.
- **Windows.** The trailing 28 days and the last full Monday-to-Monday week,
  by the London day each order was created. Net sales are each order's
  current subtotal after discounts and refunds, before shipping and tax.
- **Privacy.** The query reads an exact field list (a test holds it). No
  order id, customer field, line item or note is read. Landing pages and
  referrers are used only to classify an order and are never stored; their
  query strings can hold a buyer's dog and person names.
- **Access.** A Shopify Dev Dashboard app with exactly `read_orders`, whose
  client id and secret are repository secrets (names in `engine.yml`), plus
  the store handle variable. A token with any other scope is refused. Without
  them the step prints a hold naming what is missing, and the Control Center
  report keeps `organic_orders` and `organic_net_sales_usd` missing, never zero.

