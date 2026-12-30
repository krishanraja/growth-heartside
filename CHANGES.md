# Changes Krish made to the growth engine

Newest first. Record his words with the date, then change the job file and
`automations.json` together.

- 2026-12-30: The engine and the shop now say the same thing. Krish asked for "everything to do with this venture" to be "coherent, clear, consistent and ambitious". Heartside is still paused; nothing was posted, sent or spent, and no job or schedule changed.
  - No draft may promise a Christmas date while the shop has none open (`growth.py`, `CHRISTMAS_OPEN`). The rule still let "Order by December 4" through.
  - `python3 growth.py batch check` refuses every batch while the shop is paused, and says the pause first.
  - The 16 to 22 November posting exceptions in `AGENTS.md` are marked as ended, and five finished plans say they are closed.
  - Working pages and skills open with the pause. Product facts that had aged (words on gifts, the ornament, the old favicon, the $250 boost test, heartside pull request 13) follow the shop's current documents.
  - `scripts/codex_thread.mjs` matches the ai-harness copy again.
  - Ruling (Krish, 2026-12-30): when Heartside reopens, the engine itself publishes the posts he approved, through Buffer. Asked who should do it, he chose "The engine itself". This replaces Codex as the one who schedules and posts; Codex keeps the live checks and the readings. Nothing is switched on: the connection to Buffer has to be built and proved first.
  - Ruling (Krish, 2026-12-30): the shop's number takes this engine's date, 29 March 2027, and keeps its $50,000. He chose "29 March for both". $10,000 in a month is a milestone on the way. `growth.py` was read against the shop's new wording and its fingerprint updated.

- 2026-12-27: Heartside's look is read from Drive `Heartside/1 Brand kit (permanent)`, starting at `00 START HERE.md`. Ruling (Krish, 2026-12-26): every brand gets one standard brand library in its venture folder. The Drive map names the folder and its archive; `00_Brand-Assets` and the logo and icons in `01_Identity` hold the earlier look. No job, schedule or `automations.json` entry changed.

- 2026-12-27: The films' end card is settled. Krish was asked whether the end card should use the version with its words moved clear of the app buttons, and said "yes to both, the moved end card and CTRL homepage". (The CTRL homepage is another project's.) Heartside is still paused, so this is renderer code only.
  - `docs/briefs/2026-11-18-influencer/endcard.py` draws that version and no other. The version with its words lower down, where the apps draw over them, and its `--pictured` switch are gone, so nobody can make it by mistake. The card it draws is the picture he chose, pixel for pixel.
  - Still his to answer: whether the card may close on the film's painting, or must show the finished gift. He has not answered that, so nothing in the code or the rules assumes an answer.
  - No job, schedule or `automations.json` entry changed. Nothing was generated, posted or spent.

- 2026-12-26: The code reads the pause. Krish asked for the growth engines' build plan in full ("Build the full plan for everything, all of it."), and for held and paused engines chose "Readiness behind the holds." His pause of 20 December ("Heartside site is paused till further notice") stands exactly as it was; until today only the documents carried it, so the daily run still put asks on his list.
  - `config/pause.json` and `engine/pause.py`: the daily report says the pause first, proposes only the reopening step, which is advice and not an ask, and counts everything else behind one hold. Every scheduled pack's headline opens with the pause. A file that cannot be trusted counts as a pause. An engine he has held in Control Center proposes nothing at all.
  - `review/queue.json`: three asks whose moment passed are marked `lapsed` with the reason (`d6-pinterest-lane`, `d11-late-gift`, `sunday-plan-or-target`). A lapsed ask is never his answer; an answer he already gave to one still shows as his.
  - `python3 growth.py batch check` (Step 9): a batch of posts is refused whole unless every post is locked, reviewed, counted and inside five a day on its platform. It refuses all 105 posts of 18 November.
  - The plan, go-live and check-in loop (Step 1, `engine/autonomy.py`), switched off. On sending he chose "Yes, except my network.": one approval of a day's exact batch may release every post in it, each with a receipt. Only a stand-in publisher exists; who writes to Buffer is still his ruling to make.
  - Seven checks on whether Meta's own numbers can be believed (Step 10, `docs/PAID-BOOSTS.md` gates 8 to 14). None has been read yet, so each reports unknown.
  - The Sunday report opens with a forecast (Step 11): what four weeks at this pace would bring, or which readings are missing. No target changed.
  - The documents were read against the code again: the number's date is 29 March 2027 everywhere, the number and report jobs compare with the ladder in `docs/NORTH_STAR.md`, and no document points to a person checking orders as proof.
  - The daily report carries the forecast and an old sales reading in Control Center's own fields, and `docs/control-center/` is its protocol bundle 1.62.0.
  - A counted route for every post (Step 15): eight discount-free codes, one per gift and platform, instead of 60, and the batch check refuses a "Link in bio" that leads nowhere.
  - Post readings and the ten test cards (Step 14), proved on made-up posts: `python3 growth.py cards` prints the winners, the stops and what is unread. Nothing reads Buffer by itself until Krish adds a key.
  - A brief for the shop (Step 13): cart emails, reviews, sharing, a second gift and proof the till works, all switched off, with no new discount.
  - Corrections (Step 12): the playbook and strategy follow heartside's current canon; advertising account numbers are out of the public notes; no caption may say that a person checks every order, because heartside's sell sheet says that is not what happens.
  - His decisions are now read to the last page. Control Center gives 100 at a time, so a long history could have hidden his newest answer.
  - `docs/GET-GOING.md` gains Steps 8 to 16, the plan's work for this engine. No job, schedule or `automations.json` entry changed. Nothing was posted, sent or spent.

- 2026-12-25: The cards' new look. Krish approved a feed card and an end card from rendered pictures in Brygada 1918 with the words "The rest you can upgrade". Heartside was paused on 20 December ("Heartside site is paused till further notice"), so this is renderer code only.
  - `engine/media.py` draws feed cards, carousel slides, pins and story cards in Brygada 1918 (`engine/fonts/`, SIL OFL 1.1) with the official icon; the renderer version is 11. `docs/briefs/2026-11-18-influencer/endcard.py` draws the end card with its words lifted into the safe area, because the picture he approved had them below it (he chose the lifted version on 27 December, above).
  - The reel factory's display font is Brygada 1918, read from `engine/fonts/` in this repository and not from the asset library, so a library built earlier needs no rebuild. `font-rule.json` no longer lists Fraunces or DM Sans.
  - The end card follows the film's own held shot of the whole gift for 3 to 4 seconds and never takes its place, whether it shows the store's render or a painting; the film's sound has to run through the card.
  - No job, schedule or `automations.json` entry changed. Nothing was generated, posted or spent.

- 2026-11-17: The humour engine on call. Krish asked "does heartside know to consult with the humour engine as and when it needs to double check things?" and, told it only did inside a joke lab run, said "yes".
  - `factory/jokelab.py` gains `check` (any lines, on a named surface: line, caption, comment or gift note), `compare` (two versions) and `doctor` (reachability, no model call). Unavailable exits 2 and is never a pass.
  - `AGENTS.md` says when to consult it: before a caption, comment batch or gift note reaches the review board, after any change of words in a build, and when the judge and the session disagree. `factory/README.md` documents it; `tests/test_jokelab.py` covers each exit and that the token never prints.
  - No job, schedule or `automations.json` entry changed. Nothing was generated, posted or spent.

- 2026-11-17: The joke lab, after Krish declined d1-absurd-01 ("No, it's not funny - the post that is already live on this topic is 10x better"), explained F38 ("that prior video worked because it was a parody of shameless LinkedIn influencers, but real dog behavior.") and asked whether the session was "actually enhancing the fucking brain of this fucking repository where we fucking produce the fucking videos?", then asked to "build the fix straight into growth-heartside".
  - `factory/jokelab.py`: it writes wide (about 30 candidates across weighted families, led by the alibi family the 15 Nov audit measured). It screens before any build: retreads of live and locked posts, dressed-up dogs, rule 5 copy, the three-part core and near duplicates. It reads each joke with the humour engine through Control Center's humour route. It catches a build loop where the score rises and the words do not, and it learns from his verdicts (`bank/verdicts.jsonl`).
  - `AGENTS.md`, `factory/README.md` and `docs/HUMOUR.md` make it the first step of every joke. `tests/test_jokelab.py` replays the 17 Nov failure: the F38 retread and the dressed-up golden are rejected, and seven cuts on the same words warn.
  - No job, schedule or `automations.json` entry changed. Nothing was generated, posted or spent.

- 2026-11-16: In an interactive Claude Code session, Krish asked for a full Buffer analysis, a 7-day production run of 10/10 posts, and a visible Codex session placing comments on high-reach dog posts. He answered four questions:
  - **Cadence:** "do what is best for max reach if you think 20 is too much". Set at 20 posts a day in total, 5 per platform, inside the existing five-post daily ceiling.
  - **Publishing:** "Approve daily batch". Each day's 20 go to him as one batch. After his yes, the Publishing desk schedules exactly that batch into Buffer.
  - **Comments:** "Approve batches, Codex posts". The Audience desk drafts comments, each for one specific public post. Once he approves a batch, Codex posts exactly those as @yourdoghasnotes. No likes, follows, DMs or links.
  - **Studio:** "Yes, local session". Generation runs in the Higgsfield website from a visible Codex Desktop thread, on his unlimited plans only, never credits, because the Higgsfield MCP reported unlimited as not available.
  - Recorded as `AGENTS.md` rule 1's scoped exception, a line under rule 7, and "The 16 to 22 Nov sprint studio" under "Codex at any point". No job, schedule or `automations.json` entry changed.
  - He also noted that some engagement came from paid boosts, so the analysis keeps paid apart from organic.
  - Later the same day Krish set the sprint's priority: "the main priority as you know is getting more, better posts out with more velocity and using all strategies possible to have them gain massive exposure and get traffic to heartside.io - commenting on posts can happen in the background". The plan is `docs/plans/2026-11-16-velocity-sprint.md`. Asked whether Codex may post Stories with link stickers, Trial Reels and in-app sounds natively, he answered "Yes, all three". This is recorded in rule 1's scoped exception as native posting, inside an approved daily batch only.
  - Later still, the end cards. The store's renders cover only six breeds, so most sprint films ended on a gift showing a different dog (the first one built, d1-alibi-04, was held for that). Krish: "You make the decision on the renters and painters issue for the best possible outcome". Decision: each film's generated dog photo goes through heartside.io's own painter, and the film ends on that dog painted on the real product, captured unaltered from the live flow. The limits:
    - At most 2 paints per dog and 30 in total, because n8n is near its monthly execution cap until 6 Dec.
    - Visits are tagged `utm_source=internal-paint` so they never count as organic.
    - The flow is never taken to checkout or payment.
    - A painted end card is never presented as a customer's dog.
  - He also confirmed the LLC is the entity for TikTok business verification ("yes the LLC is correct").
  - Ruling (Krish, 2026-11-16): for 16 to 22 Nov, Codex schedules each daily batch he approves and posts each comment batch he approves, exactly as approved; generation runs on his Higgsfield unlimited plans in a visible local Codex thread.

- 2026-11-15: Krish asked for HyperFrames and Claude Ads to be evaluated in an interactive session: "Improve Heartside's ability to produce effective creative and evaluate advertising performance without increasing operational complexity", and "Integrate only functionality that adds measurable value beyond the existing system." The record is `docs/audits/2026-11-15-hyperframes-and-claude-ads.md`.
  - HyperFrames, integrated narrowly: `factory/hf.py` renders the `note` template (`factory/hyperframes/`), pinned at 0.8.225 with telemetry, update checks and skill installs off and its home under `local/`. A note spec carries line ids and a render like any factory spec, and the file passes `lock.py check`, `codex/check_picture.py`, `lock.py media` and a pixel check on the product. Its test render kept the product identical before encoding, matched the existing pipeline after (38.47 against 38.53 dB) and reproduced byte for byte.
  - Claude Ads, not installed: its audit is model judgement with prose-gated write paths. Its method is re-implemented as `engine/ad_audit.py` and `growth.py ads audit`: ten checks bound to his boost rulings, evidence coverage, and proposals only. On synthetic fixtures it caught 6 of 6 seeded breaches where `boost_verdict` names 1; on this repository's own record it reproduces the 15 Nov finding that the 11 to 13 Nov Facebook burst has no boost on record. The Sunday report job writes `ads_audit.json`; `boost` records gain optional `objective`, `destination_url` and `approval`.
  - No job, schedule or `automations.json` entry changed. Nothing was posted, sent, spent or deployed, and no ad account was read or changed.

- 2026-11-15: Krish ruled on AI people, word for word: "happy to use everywhere with my explicit approval before deciding to use it, and then my explicit approval before it goes out to ensure 10/10 quality. No need for AI labels anywhere, at any point."
  - `AGENTS.md` rule 4 no longer bars AI people outright. An AI person may appear only with his yes before it is used in a named piece and his yes on the finished asset before it goes out, each recorded with his words; concept-level approval never stands in for either. It is never a customer, buyer, reviewer or testimonial, never holds or reviews the product as a customer would, and carries no AI label. ai-harness's `ugc-avatar` plans and gates it.
  - The floor carries it: a new `ai-person-two-yeses` entry, `no-ai-label` now names AI people too and adds his 15 Nov words, and `no-badges` names the AI label. `growth.py claims` agrees: the `ai-label` row says never added or switched on (it said never hidden or removed), a new `ai-person` review row holds the two yeses, and three self-test checks prove the table and the floor agree and that a testimonial is refused whoever speaks it.
  - Docs that restated the old rule or asked for a label follow: `PLAYBOOK.md`, `docs/PUBLISHING.md` (it said to switch on TikTok's AI label), `docs/PAID-BOOSTS.md` gate 6, `docs/CREDITS-SESSION.md`, `docs/CONTROL-CENTER-BRIEF.md` and `jobs/daily-pack.md`. A label a platform sets by itself is left as it is: changing it is a setting, which stays with Krish (rule 1). The review queue's `d9-ai-label` ask is left open for him.
  - No job, schedule or `automations.json` entry changed. Nothing was generated, posted or spent.
  - Ruling (Krish, 2026-11-15): AI people may be used anywhere, with his explicit yes before one is used and again on the finished asset before it goes out; no AI labels anywhere.

- 2026-11-15: The dog roller, asked for by Krish in an interactive session. It answers his 10 Nov decline of the generated dogs, "The dogs in all these videos look way too perfect and not real, and slightly scruffy enough." (floor `real-scruffy-dogs`).
  - A generated dog still's prompt is rolled by `factory/dog_roll.py` from `factory/bank/dog_pools.json`, never written by hand. It rolls the breed or mix, coat flaws, age, setting, phone placement, clutter, light and its cast, and 3 to 5 iPhone artifacts, with an avoid list against the polished look and the floor. No breed or setting repeats in a batch, and recent rolls stay out of the next one. It never draws a chestnut or red dachshund.
  - `growth.py still roll`, `reserve`, `review` and `check` (`engine/stills.py`) carry a still from its roll to the review board. The credits are reserved through the provider ledger with the exact prompt in the brief, and only after the prompt-stage check. The review owes a verdict on every still entry of the floor, and each failure names the entry and Krish's words. `factory/README.md`, "Generated dog stills", has the route. The `real-scruffy-dogs` check now names the code gate.
  - No job, schedule or `automations.json` entry changed. Nothing was generated or spent.

- 2026-11-14: Krish answered the fleet decision list (control-center `docs/audits/2026-11-14-fleet-integration/KRISH-ANSWERS.md`), item 5.6, "Heartside: stop the daily content pack nobody reads", recommended yes; his words, about 17:10 UTC: "I agree with everything else until Batch 6".
  - The day pack, radar, creators and store jobs come off the schedule. `automations.json` keeps four scheduled jobs (sync, numbers, answers, report) and lists the four under `off_schedule`: never due, not part of `growth.py run --job all`, each still runnable when named (`growth.py run --job daily-pack`). Each job file says so at its top; AGENTS.md, README, `docs/ENGINE.md` and `docs/CHANNEL-TASKS.md` say four scheduled jobs.
  - Not in this answer, so unchanged: `engine.yml` still checks every 15 minutes (the six-hour cadence in `docs/plans/A1.md` D2 was not asked on 14 Nov). Codex or Cowork scheduled tasks already created on his machine for the four jobs are his to switch off there.
  - Proved: a tick of `growth.py run --job all` with ffmpeg off the PATH completes sync, numbers, report and answers and attempts none of the four.
  - Ruling (Krish, 2026-11-14): stop the daily content pack nobody reads; the day pack, radar, creators and store jobs come off the schedule (his words: "I agree with everything else").

- 2026-11-13: Krish answered the Order Loop's first five questions in an interactive session, word for word: "1. yes. 2. it does. 3. yes. 4. ask growth repo. 5. yes".
  - The till: "it does" (Shopify Payments takes a real paid checkout). Recorded as his word, not a readback; heartside's own NOW.md still lists the payments readback as unverified, which a heartside session records.
  - Ruling (Krish, 2026-11-13): from 21 Nov, at least two thirds of slots end on the real product with a counted link, led by the blanket, the portrait and bundles (`factory/loop.py` `buy_slots`). The freeze of the day pack, radar, creators and store jobs, and `engine.yml` every six hours, were not in this question and still wait for his yes.
  - The ads questions, answered from this repository's own record as he asked: the only Meta ad was the F10 pilot ($25, 6 to 7 Nov), on the Instagram post with a Shop now button tagged `utm_medium=paid_social`; no boost has run since, and the 10 Nov ruling allows only $20-a-day boosts proposed one at a time. So untagged Meta visits count as organic again (`META_UNVERIFIED = False`), and any approved boost turns the hold back on for its window (`docs/PAID-BOOSTS.md`). Ruling (Krish, 2026-11-13): the ads questions are answered from the growth repository's own record.
  - Ruling (Krish, 2026-11-13): keep $50,000 by 28 Dec and back borrowed audiences; the levers (creators by rule, his warm post, Pinterest) each still come to him as their own yes.

- 2026-11-12: Krish supplied a social media creative production corpus (TikTok, Instagram, Facebook, YouTube) in an interactive session: "Ensure all social media posts adhere to these best practices."
  - The corpus is kept byte for byte in `knowledge/social-media-creative-production-corpus-2026-11-12.md` (in `knowledge/corpus-manifest.json`) and runs as profile `social-corpus-2026-11-12-v2` in `engine/creative_ui.py`: critical box x 120 to 820, y 330 to 1180; hook, subtitle, logo and cover regions; subtitles of 1 or 2 lines and at most 7 words a timed segment; hooks of at most 12 words; no logo or empty opening; a moving product end beat of 3 to 4 s; feed margins of 70 px; the export preset (H.264 BT.709, 30 fps, at most 12 Mbps, AAC 48 kHz stereo, true peak at or under -1 dBTP). `docs/CREATIVE-UI.md` has it all.
  - Every renderer (factory chat, search, roast, film and still templates; the campaign cards; the lip-sync cutter) draws inside it and writes a layout manifest bound to its file; `lock.py media` and `gate`, the release check, `factory/audit.py` and `codex/check_picture.py` hold anything outside it. Placement left the lock fingerprint, so all 16 factory specs moved onto the profile and keep their locks (F01's earlier drift is unchanged).
  - Kept from Krish's earlier rulings: the product held at least 3 s (`endings-land`), no on-screen CTA on organic posts (2 Nov), labels in one fixed place (`fixed-label-position`). The top label position moves from text top y 300 to y 360 so it sits inside the corpus box; F38's middle position stands. The 4 Nov ruling keeping F01, F02, F03, F05 and F12's subtitles at y1440 no longer applies to new editions (y1440 is under TikTok's caption); live posts are untouched.
  - Where every post stands: `docs/audits/2026-11-12-corpus-audit.md`. F34 and its three variants pass; F11's searches are too long for the box and F10 breaks `no-novelty-sfx`, both Krish's call. Filed 03b media predates the corpus and is not edited.
  - Ruling (Krish, 2026-11-12): every Heartside social post adheres to the 12 Nov creative production corpus, enforced as profile social-corpus-2026-11-12-v2.
  - The pre-corpus posts already filed and approved but not yet live go out as approved; they are not held for Codex recuts. Krish, 12 Nov, on that recommendation: "hapy with your recommendation", then "merge to main".
  - Ruling (Krish, 2026-11-12): pre-corpus posts already approved and not yet live are not held for recuts; the corpus applies to every new build and any rebuilt edition.

- 2026-11-12: Krish asked: "Is everything done? Are the project documentations up to date, 100%, every single word, with what this engine now is and how it works? Are there any other small bugs that you discovered that you just randomly left open?" A docs and bug audit of this repository, fixed in one change (register rows 57 and 61 to 65):
  - The day's pack renders again. Heartside rebuilt its gift galleries on 30 and 31 Oct, so the renders pinned on 29 Oct were gone and the pack failed every day from 30 Oct. `engine/assets.py` now pins the gallery pictures Krish approved then (one example black Labrador across the blanket and the four portrait finishes; the golden retriever on the black and pink mugs; the mug roles are `mug_black` and `mug_pink`). Proved by rendering the packs for 12 to 18 Nov locally, all seven campaigns.
  - A failed job keeps the engine's own reason (query strings, addresses and tokens removed) in the runner's index and the run summary, and the next Control Center report holds it.
  - Conversion editions are no longer held: the homepage check reads the journey homepage (since 29 Oct) as well as the 19 Oct chat. A film that shows two gifts stays an audience edition on a conversion day instead of failing the copy check. GET-GOING step 5 is ticked.
  - The report carries `organic_net_sales_usd`, the North Star number Control Center reads each morning, from the stored trailing-28-day attribution reading.
  - Nine closeout notes the fold could not read (4 to 10 Nov) moved word for word to `docs/history/2026-11-12-closeout-notes-that-never-folded.md`, so the fold runs again.
  - AGENTS, README, `docs/ENGINE.md`, `docs/GET-GOING.md`, `docs/CONTROL-CENTER-BRIEF.md` and NOW.md say eight jobs, protocol 1.20.0 and what the report now carries.

- 2026-11-11: Krish asked, in an interactive session: "Ensure the priorities, obsessions, and next steps for all the growth engines are feeding live to this dashboard, and not just in the growth tab. They are responsible for driving the overall success of each venture, so make sure I can instruct each one with my next best action and have it get going (as well as always understand the current state of play and what's outstanding)." then "Get building".
  - The Control Center loop speaks protocol 1.20.0 where Control Center serves it: it acks his instruction (`krish_instruction`) by id only and reports `priorities`, `obsessions` and `next_steps` from this repository's own files (`engine/engine_state.py`, `docs/ENGINE.md`). Every wake's run id carries its GitHub run id, so a second wake the same day is its own report. No job, schedule or `automations.json` entry changed.
  - Ruling (Krish, 2026-11-11): every growth engine's priorities, obsessions, next steps and outstanding items feed live across Control Centre, and Krish instructs each engine with his next best action, which starts it.

- 2026-11-10: Krish's answers on the review board (all 31 items; verdicts read 18:15 UTC).
  - Publishing hold lifted (`hold-lift`, Yes). Ruling (Krish, 2026-11-10): the publishing hold of 10 Nov is lifted.
  - Schedule pulled forward, with his note "Everything needs to go out ASAP." All 21 filed posts are rescheduled three a day (08:00, 12:30, 18:00 ET) from Wed 11 Nov, live by Tue 17 Nov; only F42 (Black Friday haul) keeps 27 Nov. The rows move to one new Sheet, `02q`, and the older Sprint Sheets are marked superseded.
  - All 21 posts Yes on the board. He also ticked Yes on `decision-board-yes-marks-sheet`. A safety check refused the engine rewriting its own approval rule, so `approved = yes` in the Sheet is still typed by Krish (AGENTS.md unchanged); `02q` carries each board Yes in its notes.
  - F34 keeps "Order by Dec 4 for Christmas" (`copy-F34-orderby`, Yes): 4 Dec is confirmed for the blanket.
  - North Star raised to $50,000 by 28 Dec (`decision-north-star-50k`, Yes); `docs/NORTH_STAR.md` updated, past weeks unchanged. Ruling (Krish, 2026-11-10): the North Star number is $50,000 of organic net sales, trailing 4 weeks, by 28 Dec 2026.
  - Codex lane (`decision-codex-lane`, No): from the next batch, each day's builds go to Codex as one card, checked by Claude before anything reaches Krish. Ruling (Krish, 2026-11-10): new production goes through the Codex lane, one card per day's batch.
  - Paid boosts: on `spend-paid-tranche-1` his note reads "No, I will approve boosts of up to $20 per day if you can prove to me with organic reach results that they are the right ones to boost". Ruling (Krish, 2026-11-10): no $3,000 tranche; each boost is at most $20 a day, proposed one at a time with the post's organic reach results as proof.
  - Credits: "added credits, use them wisely" (Higgsfield top-up) and Yes to the Runway wave for F46 onward, "use them wisely".
  - The two stray face-blanket files in `Posts/F33` were moved to the Drive trash (`delete-F33-strays`, Yes).
  - Krish, 10 Nov: "You are not to schedule anything in Buffer in this session. I will do that directly in Codex myself. Your job is to get everything 100% ready so that Codex can schedule things without any errors, including when it needs to go outside of Buffer into the social platform directly, select specific music, and make sure it times correctly with the video." Ruling (Krish, 2026-11-10): engine sessions never schedule in Buffer; Krish schedules in Codex, and the engine makes every row error-free for it.

- 2026-11-10: Krish's humour profile anchors every build. Krish: "Here's my humor profile. Make sure every build in all the sessions anchors towards this, now and in the future."
  - `docs/HUMOUR.md` holds the profile as he supplied it, with how it applies inside Heartside's rules. AGENTS.md sends every session to it before any creative work. The tier 2 judge reads it from `factory/bank/anchors.json` and scores observation, stupid premise and cruel payoff; a piece missing one cannot score 9. Tests cover the brief.
  - Ruling (Krish, 2026-11-10): every build in every session anchors to Krish's humour profile (docs/HUMOUR.md).

- 2026-11-10: one review board. Krish: "You need to create a system of review where I can easily just tick yes or no for things that you think are ready. You just keep adding to that board as often as you can, and so do your sub-sessions."
  - The board is https://claude.ai/artifact/A3tFqoYZuYAEdUrziU5wnN. Sessions add items to its `items` store; only Krish can write `verdicts`. How sessions add items and act on answers is in `docs/REVIEW-BOARD.md`.
  - Seeded with F34, F28 and F29 for approval, the publishing hold, the F34 order-by line, the two stray F33 files, and the first $3,000 paid tranche.
  - Ruling (Krish, 2026-11-10): everything ready for Krish goes on the review board as a Yes or No item, added by every session as soon as it is ready.

- 2026-11-10: the dog group chat product post, F34. Krish: "It should feel like a bunch of lads bantering, being hilarious, roasting each other, being best friends, and knowing each other inside out, but talking in dog language as dog personalities. I think it's kind of stupid to have a barking noise in it. I think that messages should build like a WhatsApp message would build." Then: "7, make it more hilarious, drop a "bro" in there, some emojis, mis spellings." Then: "9, file it and lock the structure".
  - `factory/floor.json`: `chat-lads-banter`, `no-novelty-sfx`, `chat-builds-like-whatsapp`. Code enforces the last two: the social-ui chat fills the screen and scrolls, and `lock.py check` refuses any chat sound but the message pop and key click.
  - F34 is locked (`factory/locks/F34.json`) and filed in 03b `Posts/F34/` with `02k` for 13 Nov; `approved` is left for Krish. Its structure, and how to make a variant, is in `docs/briefs/2026-11-10-F34-chat-structure.md`. It is the tier 2 anchor for chat posts, and the panel runs about a point below Krish on them.
  - Ruling (Krish, 2026-11-10): F34's chat structure is locked; chat variants change only cast, lines by role and renders.
  - Numbering race: the volume build filed F33 (the snowman meme) and its 02j about 30 seconds before this post was filed under the same id. This post became F34 in 02k (concept C134). The duplicate 02j is renamed superseded and set read-only. Two stray files (`heartside_F33_face-blanket-roast_*`) sit in `Posts/F33/`, where no row names them; removing them needs Krish's yes.

- 2026-11-10: no lyric captions. Krish: "I don't think we ever need subtitles for videos for song lyrics."
  - `factory/floor.json` `no-lyric-captions`; the judges' tier 1 asks it (`factory/bank/anchors.json`); `factory/lipsync_cut.py` refuses a shot caption; the lip-sync franchise, batch brief and plan say so. A premise line is the only text a lip-sync may carry.
  - Ruling (Krish, 2026-11-10): no song-lyric subtitles on any video.

- 2026-11-10: publishing hold. Krish: "Make Sure nothing actually gets published yet."
  - Checked: Buffer has nothing scheduled, sending or awaiting approval on the Heartside channels. No row in 02, 02c, 02d or the live 02e is marked approved and unposted. The superseded 02e is locked read-only. The production session was told to build and file only: no posting, no approved = yes, no messages to the publishing desk, no boosts.
  - Ruling (Krish, 2026-11-10): nothing is published until Krish lifts the hold.

- 2026-11-10: publishing for Sprint 120. Krish: "All right get everything ready for publish. For things that need songs you're going to still create the assets and create a handover for Codex to do this in the browser, directly in the platform. I approve the rest."
  - F28, the dog 80s dance, is filed in 03b `Posts/F28/` through the library lane (both files read back at the manifest's byte sizes) and scheduled in `02e` for 12 Nov: TikTok 8:00, Instagram 8:05, Facebook 8:10 ET. Its song is in `notes`, and `approved` is left for Krish.
  - The new README for Codex tells it to add each song in the browser, in TikTok Studio and Meta Business Suite, never through Buffer, and to stop with "song unavailable" rather than substitute a song.
  - "The rest" covers batch one's songs as listed, the first $3,000 paid tranche on 15 Nov on posts that beat 3 times the median, and the North Star recalibration. The recommendation that the engine mark `approved = yes` itself after Krish's daily page was not applied: a safety check refused the rule change, and the first 02e Sheet and README that carried it are superseded. Who marks approval stays Krish's call, to make explicitly.
  - Ruling (Krish, 2026-11-10): songs are added by Codex in the browser, directly in each platform; the assets are silent, with the song named in the row.
  - Ruling (Krish, 2026-11-10): the first $3,000 of paid boosts on 15 Nov, only on posts that beat 3 times the sprint median.

- 2026-11-10: Sprint 120 planned and the factory equipped for it. Krish: "Our mission is to produce 20 signature Heartside organic posts, and 100 viral posts that generate 500000 views between them in the next 10 days. First ensure the repository is equipped for this - all asset production will go through your Codex lane, and you have full permission to use Higgsfield and Runway credits as many as needed for final generation", then "Photorealistic AI dogs doing things a viewer cant quite tell is real or not - anything is on the cards, I want absolute Creative Genius but the proven formulas to inform".
  - The plan is `docs/plans/2026-11-10-sprint-120.md`, proposed and waiting for his yes. The ledger is `factory/sprints/2026-11-S120.json`, checked by `factory/sprint.py`.
  - The playbook's 26 franchises are graded in `factory/bank/franchises.json`. Ten that need realistic generated motion come back as grade R on his go. Three stay excluded because they would pass fiction off as a real animal's record.
  - Proven posts inform and are never generation inputs (the re-stage rule). Heartside's own winners are reskinned freely.
  - New `still` template for memes and carousels: the line sits above the photo, never on it.
  - Ruling (Krish, 2026-11-10): photorealistic generated dogs a viewer cannot quite tell from real are on the cards, held to the realism floor.
  - Then, the same day: "stop being a priest when it comes to putting good backing tracks and copying memes and video content. It is acceptable." and "I want A plan with zero shackles, none whatsoever." The re-stage rule is replaced by a reskin rule, every franchise is in play, caps are raised to TikTok 10 and Instagram and Facebook 8 a day for the sprint, and paid fuel on winners is in the plan (spend at his go). `factory/floor.json` `no-priest` records it.
  - His pick "This is Good" (YouTube Short u7s47cIeh6M, "My dog's 9 to 5") becomes the lead franchise, the human-arms lip-sync: HAL-01 to HAL-08, on day one.
  - Ruling (Krish, 2026-11-10): proven memes, video formats and backing tracks are reskinned and reused directly; no franchise is excluded on originality grounds.
  - Krish approved the plan the same day ("Overall I approve the plan") with amendments: "I'm not accepting moving from 50,000 to 5.9K. We need to aim way higher than 5.9K.", "Absolutely raise the caps.", "I've authorised the runway connector.", "The 4th of December is the Christmas date.", "I'm not going to creators until you make a success out of this strategy." and, on audio, "in a TikTok post or an Instagram post, you can pretty much add whatever song you want through the app". The sprint now targets $50,000 profit from orders by 4 Dec, every post goes to all three platforms, every lip-sync names its song, and creators are out until the strategy works.
  - Ruling (Krish, 2026-11-10): the target is $50,000 profit by Christmas, not the organic ladder's $5,953.
  - Ruling (Krish, 2026-11-10): 4 December is the Christmas order date.
  - Ruling (Krish, 2026-11-10): no creator outreach until the sprint's strategy has worked.

- 2026-11-09: three decisions and #42 merged. Krish: "Go with your recommendations, open the PRs and merge #42".
  - Trolling dogs show real dog expressions, never a human smile (`factory/floor.json` `troll-not-mild`; the open conflict is closed).
  - Only `approved = yes` in the Sheet lets Codex post a row. This supersedes the 4 Nov ruling that a chat approval recorded in `notes` counted. AGENTS.md, `docs/CHANNEL-TASKS.md`, `docs/DRIVE-MAP.md`, `factory/send_library.py` and the README for Codex now say so.
  - The `ui-v1` and `ui-v2` platform editions are retired for reuse (`library/CURRENT.md`, `docs/DRIVE-MAP.md`). Posts already live stay live.
  - [krishanraja/growth-heartside#42](https://github.com/krishanraja/growth-heartside/pull/42), the 4 to 9 Nov production branch, is merged. This branch is rebased onto it, and the map keeps its paid and review file kinds.
  - Ruling (Krish, 2026-11-09): only approved = yes in the Sheet lets Codex post; chat approval no longer counts.
  - Ruling (Krish, 2026-11-09): trolling dogs show real dog expressions, never a human smile.
  - Ruling (Krish, 2026-11-09): the ui-v1 and ui-v2 editions are retired for reuse.

- 2026-11-09: the engine learns from the social desks and from failed production. Krish: "We need to upgrade the Growth-Heartside engine to ensure it learns from the attached Markdown file in terms of social media audience acquisition", "how can it improve on asset ideation > production > build based on the failed production sessions", "the goal is that Claude sessions manage Codex in the future fully", "Make sure the drive is completely up to date and not able to be corrupted or sprawled", "Ensure that the project documentation and intelligence of the growth repository are automatically augmented".
  - Social history uses the existing operator events: a `social` type with the same receipts, append-only in `local/engine.sqlite3`, and carried by the checkpoint (`engine/social.py`; `docs/ENGINE.md`, "Social history"). The desks' 4 to 9 Nov record is `docs/social/2026-11-09-engagement-history.json`. The radar and report jobs read it back.
  - `factory/floor.json` and `growth.py floor` hold every creative rejection in his words, with the rule and the check. That includes the rain session he marked failed ("The whole of this scene just feels weak and lame.").
  - `codex/README.md`: Claude runs Codex by card, through the plugin at home or the lane from the cloud. Each card has a floor and a 03a destination, and Claude checks every output at full size. `codex/INDEX.md` keeps each card's state, and the self-test lints queued cards.
  - `config/drive-map.json` and `growth.py drive audit`. Drive: a new START-HERE.txt (the 30 Oct one is kept, marked superseded), and the weekly placement review Sheet moved into 03b.
  - content-engine [krishanraja/content-engine#478](https://github.com/krishanraja/content-engine/pull/478) points the home computer's lane at `03b_Social-Schedule`. The lane wrote by path and would have stopped. heartside's `docs/SYNC.md` describes the new layout.
  - Ruling (Krish, 2026-11-09): every lesson, approval and Codex result is recorded in the repository the same session; a chat or Drive summary alone does not count. No job file or `automations.json` entry changed.

- 2026-11-09: Drive restructured. Krish: "Folder 3A is where we're iterating on creatives, and folder 3B is where they're ready for production."
  - Krish moved `01_Identity`, `02_Imagery` and `04_Decks` up to `Heartside/`, renamed `05_Social-Library` to `03b_Social-Schedule` (same folder ID), and the old social work area to `03a_Social-Production`.
  - `docs/DRIVE-MAP.md` now maps the whole tree by ID, adds the one-way path from 03a to 03b, and sets the 03a rule: one dated session folder per working session with a `START-HERE.md`, never posted from, and nothing copied from it into 03b.
  - `AGENTS.md`, `NOW.md`, `docs/CHANNEL-TASKS.md` and `factory/send_library.py` name the new folders. Review renders now belong in 03a instead of being kept out of Drive.
  - Ruling (Krish, 2026-11-09): 03a_Social-Production is for iterating creatives; 03b_Social-Schedule holds only what is ready for production. No job file or `automations.json` entry changed.
- 2026-11-06: After Krish completed billing and phone verification, the authorized single F10 USD 25 paid pilot was published. Meta returned "1 ad was published"; independent fresh-page readback at 12:56 GMT showed Processing, enabled, USD 25 lifetime and USD 0 spent. Published end remains 7 November 12:45 GMT. Paid delivery is not yet confirmed. The four USD 50 boosts remain held. See `docs/boost/2026-11-05-sandbox.md`.

- 2026-11-06: Krish: "We need to get the first paid test live ASAP." Authorized activation of the prepared single F10 Meta pilot, USD 25 lifetime over 24 hours. The four USD 50 posts remain a separate decision. Payment method connected and pixel/destination checked; Meta's required business billing information currently blocks Publish. See `docs/boost/2026-11-05-sandbox.md` for the exact account, draft and launch evidence. Paid results remain separate from the organic North Star.

- 2026-11-06: After viewing the repaired creative board, Krish: “ok, all looks good”. Human approval recorded for the exact corrected 33-placement organic batch, linked to the existing approved schedule. Scheduling was instructed to restore future approved slots and verify each persisted payload. Paid activity remains unapproved; native-device observations remain unverified rather than being converted into a passing automated review.

- 2026-11-06: Krish: “Yes, integrate this and then correct everything that is currently unpublished in terms of social posts.” Authorized recovery of original Heartside images, including Runway. Implemented the supplied social UI standard in composition and release checks, then made separately versioned editions for all 33 current unpublished placements. Original locked masters and the 4 Nov ruling remain intact. The selected files and exact verification scope are in `library/editions/2026-11-06-ui.json` and `docs/audits/2026-11-06-unpublished-correction.md`. No paid spend or published-post changes.

- 2026-11-04: Krish: “Trash these nine review files”. Moved the nine named F04, F05, F11 and F12 review files to Trash. Read back all nine recoverable entries and rechecked the 40 remaining plain-name release files against their SHA-256.

- 2026-11-04: Krish delegated the editorial release decision: “Judge yourself and get this all ready for publishing.” Codex accepted the new F10 reel, the checked F11 review cut, and the corrected F06-frenchie reel and slide 3. All 40 current files were downloaded from the library API and matched to their plain-name Drive files. The scheduling source is `library/CURRENT.md`.

- Ruling (Krish, 2026-11-04): caption move to y=1300 dropped; locked masters stay at 1440.
  - Job C closed for F01, F02, F03, F05 and F12.

- 2026-11-04: Buffer cleared for Heartside. Krish: "Can you just cancel all buffer schedules for Heartside, and we'll redo them later?"
  - All 33 scheduled Heartside posts on TikTok, Instagram and Facebook were moved to drafts, not deleted. With the 3 F10 drafts, 36 Heartside drafts remain, captions and media intact.
  - A readback shows nothing Heartside scheduled.
  - The asset-prep prompt now ends with one final library (Krish: "one final asset library in Drive and GitHub, ensuring that all old materials are no longer"): Drive folders hold only locked files (removals on his word), `library/CURRENT.md` is the single list, and superseded rows move to history.

- 2026-11-04: Queue swapped, F03 locked. Krish: "lock" (F03), then "Can you just complete everything before I move over to Codex?", then chose "Swap them here".
  - F03 is locked with its three labels, filed and read back. F11's new cut is filed as a review file.
  - 20 queued Buffer posts now carry the locked files, through permanent links that were hashed and read back: F07, F06-dachshund, F12, F04, F03, F06-lab and F05.
  - The old F10 cut's three 8 Nov posts are drafts. This replaces the earlier no-queue-edits ruling for this swap only.
  - `library/manifest.json` now marks the F05 and F12 motion finishes as locked.

- 2026-11-04: Lines approved, four posts locked, queue left alone. Krish: "1. approved 2. approved. 3. you chose. Lets finish F03 and then package all up".
  - The five replacement lines are approved; the lines they replace are retired. F04, F06-dachshund, F06-lab and F07 are locked, and their 11 files are filed to Drive with each sha256 read back.
  - The engine's call on the queue: posts already in Buffer go out as queued, under his earlier no-queue-edits ruling. The new versions go out through new schedule rows he approves.
  - F03 has three meme labels (proposed: "Operation Stocking", "The beagle:", "The gift:") and is built for his lock. It needs no new voice read.

- 2026-11-04: Every post to 10. Krish: "Yes, we need them all to be 10 out of 10. Where are your standards?", then "We need to get as close as we can without regenerating absolutely everything. We've run out of runway credits, but still have higgsfield and openai images."
  - F06-dachshund's frames were recast to the chestnut dachshund on its mug. F04's second half was redrawn in its opening room and light. F06-lab's two weak lines were replaced, with the old text removed from the frames. F07 now opens tight on the face. These are candidates in `local/library/2026-11-04-ten/`, waiting for Krish's lock. The cost was 9 Higgsfield image edits (24.75 credits).
  - The factory now opens chats mid-conversation and searches mid-typing, shows a finished search query whole, can pull back from a close-up, and keeps captions and bottom text clear of the platform interface (y 1300; 76% of the reel height).
  - Five replacement lines are proposed in `factory/bank/lines.json`. F10 and F11 are rebuilt as specs for Codex's home-machine build (`docs/briefs/codex/2026-11-04-road-to-ten-builds.md`). The plan is `docs/plans/2026-11-04-road-to-ten.md`. No job file or `automations.json` entry changed.

- 2026-11-04: Boosts are boosts of the live organic posts. Krish: "These are going to be paid organic boosts, not paid ads", then, on the engine's recommendation to promote the existing posts from Ads Manager: "Yeah, do it. Get on with it. Make sure everything is perfect and ready to roll ASAP."
  - `docs/PAID-BOOSTS.md` is rewritten. Ads Manager uses the existing post, optimises for landing page views, and adds a Shop now button to the product page with `utm_medium=paid_social`. The cap is $250.
  - The four arms are F12, F05, F02 and the F06-frenchie carousel. The earlier $90 F12 opening A/B is replaced, because its guard-first arm is not a live post.
  - The launch packet is `docs/boost/2026-11-launch-packet.md`, and the Codex card is `docs/briefs/codex/2026-11-04-boost-drafts.md`.
  - F04's motion version was held. Krish: "The golden video chops a bit. It doesn't tell a great narrative story in terms of the scene progression." F05's and F12's motion versions are locked and filed, with their sha256 read back.

- 2026-11-04: Motion versions locked. Krish: "Happy to lock, presuming you're happy with assets that are part video, part still?" The engine confirmed it was.
  - Seven reels (F01, F02, F03, F06 x3, F07) and three covers (F07, F10, F11) were filed through the library lane under their plain names, replacing the earlier locked files. Each sha256 was read back from the library. The plans are in `factory/motion/`.
  - Superseded the same day: the engine had told Codex to re-attach media in Buffer, which failed. Krish: "Why have you fucking told it to use Buffer?" Queued posts now publish as queued, the motion versions go out from the next schedule batch, and nobody edits the live queue. The F03 Instagram item that Codex's failed swap had left on an expiring link was restored by the engine to its approved Buffer-hosted reel and read back.
  - `factory/send_library.py` now also reads the engine key from Windows Credential Manager (`Mindmake/engine-operator-token`), as content-watcher does, so Codex's home-computer runs can send.

- 2026-11-04: Paid test plan, chat approval and the dachshund render. Krish: "Yes to all your 4 questions."
  - **The $250 Meta-only paid test** (`docs/PAID-BOOSTS.md`) is approved as a plan, accepting its trade-off against the $0-paid North Star. Launching it is still a separate go-live of exact files, budget and dates.
  - **Chat approval counts for posting.** AGENTS.md, `docs/DRIVE-MAP.md`, `docs/CHANNEL-TASKS.md` and `factory/send_library.py` now accept `approved = yes`, or "Approved in chat" with the date in `notes`.
    - The question was either/or ("keep posting on chat approval, or wait until you mark rows yes?"). The engine read "yes" as "chat approval is the rule", the practice already in use. If he meant the Sheet column only, that is one line to reverse.
  - **A black-and-tan dachshund render from heartside** is approved. The brief is `docs/briefs/2026-11-04-heartside-dachshund-render.md`.
  - The fourth question, the music licence, was already settled (below). No job file or `automations.json` entry changed.

- 2026-11-04: Music licence settled for paid use. Krish: "Just use the music. I have the right license for the post type. Mark this as complete permanently."
  - Gate 1 of `docs/PAID-BOOSTS.md` is closed for good. Paid cuts keep the locked track, and every `paid_gates.music_ads` in `library/manifest.json` is `true`.
  - The audit, the publishing playbook and the Codex card no longer raise it. No job file or `automations.json` entry changed.

- 2026-11-03: Drive cleanup. Krish: "Delete the superseded READMEs and 02b".
  - Seven files in `Heartside/05_Social-Library` were moved to Drive's trash, where Drive keeps them for 30 days: the six READMEs titled superseded, and "02b Schedule and captions (superseded 3 Nov, use 02c)".
  - The folder now holds exactly: "00 README for Codex", "01 Posting strategy", 02, 02c, 02d and `Posts/`.
  - The tree in `docs/DRIVE-MAP.md` matches, and its rule 6 records that only Krish's word deletes.
  - Ruling (Krish, 2026-11-03): superseded Drive copies may be trashed once he names them. No job file or `automations.json` entry changed.

- 2026-11-03: F01, F02 and F04 locked. Krish: "Lock F01, F02 and F04, keep the dachshund".
  - Their 20 lines are approved with text hashes. The standing check carries his exception: F01's red dachshund in its green sweater matches the store's own render.
  - The final independent review held F01 (the opening shot hid the dog, the tape measure had stray numbers, the wink lost the sweater) and F04 (the person's clothes changed, and captions covered the golden's face and the blanket). Six frames were regenerated (16.5 Higgsfield credits, reserved and settled) and the captions were moved. The reviewer then passed all three.
  - Locked: F01 `cdb20995`, F02 `bf8e786b`, F04 `1cb55bb3`. `lock.py gate`: all twelve posts may go out.
  - Drive:
    - the new F01 and F04 media went through the home-computer lane and were verified written;
    - "02c Schedule and captions (F01 F02 F04)" holds their rows, and 02b is marked superseded;
    - a merged "00 README for Codex" covers 02, 02c and the F13 Sheet 02d that a Codex session added, and every older README is marked superseded;
    - the backup zip was rebuilt.
  - `docs/DRIVE-MAP.md` is updated. Superseded never means deleted.
  - Ruling (Krish, 2026-11-03): F01 keeps the dachshund that matches the store's own render. No job file or `automations.json` entry changed.

- 2026-11-03: Heartside gets the home-computer lane. Krish: "Why don't you duplicate that Python script for Heartside then? We're going to need to do a lot more of this type of stuff moving forward", then chose to add Heartside to content-engine's library lane rather than build a separate copy. Then: "Keep going then until 100% done".
  - In content-engine ([krishanraja/content-engine#356](https://github.com/krishanraja/content-engine/pull/356)), the library lane takes a second library, `heartside`, with paths `Posts/<post id>/<file>`. makeyourmindup stays the default.
  - The home computer's sync writes Heartside files into `Heartside/05_Social-Library/Posts/`.
  - The recordings pass now keeps the sync's own copy up to date, so nothing needs running at home.
  - The database migration was applied to production with Krish's yes and read back: 5,303 existing rows kept as makeyourmindup.
  - `factory/send_library.py` sends the library folder through that lane. It checks every file against its manifest first and never posts anything.
  - Ruling (Krish, 2026-11-03): Heartside joins content-engine's existing library lane rather than a separate copy. No job file or `automations.json` entry changed.

- 2026-11-03: The last three concepts built, and the home-computer lane checked. Krish: "You also can queue stuff for the home computer to upload in the right place - makeyourmindup engine does it. Merge all to main", then "And then build the rest and merge again".
  - F01 Becoming the mug (absurd "Plan C"), F02 Project Nothing (the golden) and F04 Me vs my golden (meme captions) are built through the factory.
    - 16 new Higgsfield key frames, 2 of them replacements after review (44 credits).
    - New reads in the saved dachshund, golden and narrator voices (1,941 ElevenLabs characters).
    - Licensed full-quality Epidemic music; F01 keeps Mix B.
    - Every spend was reserved and settled in Control Center.
  - Their lines enter the joke bank as proposed. Locking a post approves its lines.
  - Each passed `lock.py check` apart from those proposed lines, and passed `media`. An independent review held all three; every hold was fixed and re-checked:
    - a search bar that wrapped;
    - a dog who changed between shots;
    - captions over the joke;
    - an unclear "their face".
  - One call is Krish's: F01's dachshund matches the store's own red dachshund render, which the standing check flags because it can read as Buddy.
  - They are in the library zip (39 files) and a second schedule Sheet for 9 and 10 Nov, every row marked "awaiting Krish's lock: do not post". They are on the lock page with Lock buttons.
  - The home-computer lane (`content-engine/scripts/post-pack/send.py` plus the library sync on Krish's runner) writes only into the makeyourmindup library. Its path rule refuses any other top folder, so it cannot file Heartside media into `Heartside/05_Social-Library`. Using it would put Heartside files in the wrong venture's folder. Codex keeps pulling the checksummed zip.
  - The film template takes an optional `cap_y` for meme-style top captions. No job file or `automations.json` entry changed.

- 2026-11-03: The Drive social library. Krish: "Codex will orchestrate and schedule send my posts, you need to build a library of assets in my Google drive. Strategies."
  - The nine locked posts were re-mixed with licensed full-quality Epidemic downloads in place of the review previews. Same recordings and timings; the record scratch is a licensed take.
  - Packed with checksums into one hosted zip. Media went by link because the Drive connector can't upload video; Krish chose links plus a Codex pull.
  - Drive `Heartside/05_Social-Library` holds the Codex instructions, the posting strategy, and a Sheet of 27 rows: 9 posts across TikTok, Instagram and Facebook.
  - Each row has a caption passing the copy rules, a creative id, a tracked link, the lock fingerprint and an empty `approved` column for Krish.
  - AGENTS.md records the ruling. No job file or `automations.json` entry changed.

- 2026-11-03: All nine Christmas posts locked. Krish: "Lock it all."
  - Locked: F10, F12, F03, F05 and F06 (frenchie, with the dachshund and lab as its variants). F07 and F11 were locked earlier.
  - Every post passes the full go-live gate: copy, breed, renders, drift, media, an independent reviewer pass on the exact post, and his approval.
  - The gate now matches a verdict to the exact post by spec and fingerprint, whichever lock existed when it was recorded.
  - No job file or `automations.json` entry changed.

- 2026-11-03: Troll-meme roasts and the chat punchlines.
  - On the roasts, Krish wrote: "These are not funny compared to the dash. Rewrite these in that kind of humour style. Also I don't want plain black cards. I want images that look like the dog is trolling them, like that classic troll meme image - but a dog. That vibe".
  - The frenchie roast is rewritten in the dachshund's style. All three breeds now run on 12 generated troll-grin photos with meme type, and a boom hit lands on each reveal.
  - In F10, the first reply is "Bro, that's a bone 😂". The deluded Lab is corrected with "They threw it AWAY mate 😂😵".
  - F11 is locked with his board Lock, which approves the answers shown.
  - No job file or `automations.json` entry changed.

- 2026-11-02: Organic, not ads. Krish on the nine finished posts: "We never need "EXAMPLE" badges
  anywhere, and the mugs should animate somewhat? "Your dog loves you too." isnt really needed on these
  posts, they are not paid ads remember, they should come across like organic social posts." He also
  ruled on wrapped text, the search bar and the roast music.
  - Product images carry no badge (AGENTS.md rule 4). Heartside's canon tags examples on its own store
    pages, and these posts never present a render as a customer's dog.
  - No slogan, URL or call to action on screen. Endings are the real product, moving, and links go in
    the caption.
  - Text wraps evenly and never leaves one word on its last line ("the word ... sprawled onto a second
    line ... looks shitty").
  - The search bar never grows; long searches scroll out at the start. Every search gets a punchline
    answer.
  - The roasts move from Brat to "Who's the Boss Now".
  - His board rewrites are in the joke bank in his words. Only "favourite" changed, to US "favorite".
  - No job file or `automations.json` entry changed.

- 2026-11-02: The lock system. Krish: "We need to figure out a way of making this reliable so that we
  don't get drift and we don't get weird humor and things that don't make sense once stuff is locked in.
  After that, I can trust the system to autonomously drive growth." Then: "yes, build the lock system,
  then finish the films".
  - `factory/` now holds the joke bank (lines with roles, breed tags, approval status and a hash of the
    approved words) and the render catalog (checksums). Specs carry ids only, never free text.
  - Locks freeze a post's skeleton by fingerprint, so only the slots can vary.
  - Code gates check copy, breed fit, renders, media and drift.
  - An independent reviewer works to a standing checklist that grows with each catch.
  - The trust ramp sends the first 5 variants to Krish, then 1 in 10. Two declines pause a lock.
  - Tests are in `tests/test_factory_lock.py`.
  - No job file or `automations.json` entry changed.

- 2026-11-02: Reset to finished posts. Krish: "I swear I approved 10 concepts before, and now we've got
  only a few of them, but we've got different variations of them. I'm kind of getting a bit lost amidst all
  this now and a bit demotivated". No more boards of parts: one status page shows all ten concepts and
  the finished posts. F10 (group chat), F11 (search history) and F06 (frenchie, dachshund and lab
  carousels, each with a reel) are built in code with the locked music, and end on the real renders
  labelled Example. The session makes the humour call for F01 (absurd "Plan C"), F02 (absurd "Project
  Nothing") and F04 (meme "me vs my golden"). The round-8 board is parked. No job file or
  `automations.json` entry changed.

- 2026-11-02: Humour retune. Krish on the wave-1 animatics: "The Dog's Christmas Shopping List needs a
  rescript, its just not funny. The others need a lot more humour about them." He picked all four comic
  modes (absurd escalation, meme-text, slapstick, deadpan) at "Cheeky, still giftable": "We'll need all
  different types of assets if we intend to flood socials, and we'll need to tune the humour". F01, F02
  and F04 are rewritten in all four modes (`docs/briefs/2026-11-02-humour-rescripts.json`), each with a
  joke map and a laugh every 3 to 4 seconds, on a private humour board. Nothing is spent until he picks.
  No job file or `automations.json` entry changed.

- 2026-11-02: A Codex lane in this repository. Krish asked whether Codex is doing the asset production as
  designed, then chose "Add a lane to this repo" over queuing cards in heartside. `codex/README.md`
  mirrors heartside's lane (card, Control Center booking, branch `codex/<id>`, settle). Because this
  repository is public, the lane is picture-only: licensed music and voice never enter git, and the session
  adds the locked sound to Codex's picture. Krish adds `krishanraja/growth-heartside` to
  `config/codex-lanes.json` on his home computer. No job file or `automations.json` entry changed.

- 2026-11-02: Sound is locked for all ten concepts (F01's dip-and-fade ending approved). F04, F05 and F12
  are recast to breeds with approved renders (F04 golden, F05 and F12 frenchie), and the narrator re-read
  F04's opening with "golden retriever". Wave 1 pictures: 30 Higgsfield key frames and three animatics
  (F01, F02, F04) cut to the locked sound, on a private board for his vote. Krish asked whether Codex is
  doing asset production as designed. Not yet: heartside's Codex lane watches only that repository, so
  the final builds wait on his call. No job file or `automations.json` entry changed.

- 2026-11-02: Round 5 sound votes. F02 (take 1 over Monsieur Cat Walk) and the F05 judge (take 1) are
  approved, so sound is locked for nine of ten concepts. F01's ending is remixed: "It just ends abruptly.
  Surely, we would just lower the music and have the sprinkle over it". The music now dips under the chime
  and fades instead of cutting dead, and the sound bible rule is changed to match. No credits used. No job
  file or `automations.json` entry changed.

- 2026-11-02: Round 4 sound votes. F10 (the chat) is approved. F02's music is Monsieur Cat Walk. F01's
  Mix B is remixed so the crescendo sits under the voice and the chime fades in ("drowns out the voice
  a little bit, and then the sprinkle sound comes in really abruptly"). F02 drops "Nothing is free" and
  takes Krish's laptop line, with the dash and exclamation mark removed under the voice rules. The F05 judge
  is redirected for "way more intonation and personality". The round-5 board holds these three. ElevenLabs:
  12,507 of 20,000 booked. No job file or `automations.json` entry changed.

- 2026-11-02: Round 3 sound votes. F03, F04, F07, F11 and F12 are locked. F01 has its dachshund (option 3,
  directed "a bit miffed at the start, but then hilariously and positively takes control", never angry)
  and Mix B with the Fool Me Twice crescendo. F02 gets the line where the golden realizes it must get its
  human something, and new music (Bug-A-Boo rejected). F05 gets an American judge ("Needs an American
  accent."). F10 carries Krish's jokes. Ruling: inside an on-screen chat mock only, emojis and "WTF" are
  allowed as the dogs' own texting, while captions, voiceover and gift lines keep every voice rule (his choice:
  "Emojis yes, WTF as written"). ElevenLabs share: 10,287 of 20,000 booked; the earlier voice-design
  bookings were estimates and look high against the provider balance. No job file or
  `automations.json` entry changed.

- 2026-11-02: Round 2 sound votes. Krish locked voices for F02, F03, F04, F07 and F12 (all
  ElevenLabs-designed; every Higgsfield preset rejected) and music for all 10 concepts. He sent the
  dachshund voice back ("more like a cartoon character", "more pissed off", "younger"), and sent back the
  F02, F05, F10 and F11 scripts for more exaggerated comedy and a clearer layout. F01's wink is the real
  dog popping out of the steam, then a hard cut to the untouched mug (his choice: "Real dog winks, then
  cut"). "Use all the ElevenLabs connectors without keeping on asking me." The round-3 board holds the
  redesigned dachshund, two F01 mixes, the rewritten scripts and directed reads. ElevenLabs share used
  so far: about 8,100 of 20,000 characters, every call reserved and settled. No job file or
  `automations.json` entry changed.

- 2026-11-02: ElevenLabs share unlocked for Heartside ("elevenlabs share is unlocked fyi, do you need it?",
  then "I set all connector use to always approve"). It funds a voice designed for each recurring
  character: 3 previews each for the narrator, dachshund, golden retriever, shepherd, doodle and
  chihuahua. About 3,700 of the 20,000-character share was used, reserved and settled in Control Center.
  The designed voices sit beside the Higgsfield presets on the sound board, with an F01 sketch on the
  designed dachshund. Directed reads, with delivery tags, wait for Krish's pick of each voice. Connector
  approval changes no wall: posting, sending and new money still go through the go-live step.

- 2026-11-02: Ten concepts approved, and the sound comes first. Krish approved F01 to F07 (except
  F08 and F09), F10, F11 and F12 on the idea board: "I've approved 10 concepts. I think that's enough to
  get on with ... the audio treatment and the specifics of the humor execution are quite important to me."
  - F01's swear is bleeped, never spoken (his choice of "Bleeped").
  - The dog's inner voice is one voice per breed group (his choice).
  - The narrator and the scores are original voices and licensed genre tracks, never a real person's
    voice or a real film theme ("Yes, original in that register").
  - Take heartside's new VOICE and DOG_VOICE into growth.py ("Yes, update it").
  - Higgsfield: "Changed permissions for Higgsfield, so just carry on autonomously without asking each
    time." Every spend is still reserved and settled against Heartside's share in Control Center.
  - The funny bar is in `docs/briefs/2026-11-02-funny-bar.md`. Scripts and the sound bible are in
    `docs/briefs/2026-11-02-sound-and-scripts.json`. He votes on the takes on a private sound board.
  - No job file or `automations.json` entry changed.

- 2026-11-01: The creative platform and a round of 48 ideas. Krish: "lets kick off aggressive content
  production, i want to nail down a creative direction that can overarch various executional ideas".
  - Platform approved: "Your dog loves you too. Here's the proof." Every post shows a true act of dog
    love, then the real painting as the receipt.
  - Tone: "we need all 3 to run in rotation. we dont have enough time to test and learn". Warm first,
    funny first and pure heart run side by side and are compared, not tested in sequence.
  - The $12 printed Christmas card's 3 Dec 11:59 pm ET cutoff may be stated as its order-by line, on
    the card only.
  - "Get as divergent as you possibly can, come back to me with 40-50 ideas of all tones and
    varieties". The 48 ideas are in `docs/briefs/2026-11-01-ideas.json`, and he votes on a private
    board (Approve, Improve, Reject, with comments). His votes set the bar for each tone before any mock
    or plan proposal.
  - No job file or `automations.json` entry changed.

- 2026-10-31: Which tool does which job, and the first concepts. Salvaged on 15 Nov from the unmerged
  branch `ccr-21e182e5-psq1vi` (Ruling, Krish, 2026-11-15: salvage approved work from stranded branches
  into main); the plan is `docs/briefs/2026-10-31-q4-creative-strategy.md`.
  - Concepts C20 to C24 (Send this to the dog mom, Translate your dog, Opened the presents early, Her
    grandkids have four legs, The wait) approved at concept level on the board. Cadence for the first
    week: two a day from 1 Nov. Posting: he sees the final videos, then says yes to scheduling that
    exact batch.
  - "Higgsfield should be for actual production. Mockup should be done in ChatGPT images through the
    Codex plugin."
  - "Runway instead": Runway for the motion on these posts, run once he confirms.
  - "We have the Content Watcher repository, which is free, so why are you using Higgsfield credits for
    this?" Reading a reference video goes through `krishanraja/content-watcher` first; a paid analysis
    only when it cannot read the post.
  - Superseded since, newer wins: the concepts were reset to finished posts on 2 Nov; Codex ran on his
    machine through a WSL bridge script then, and now starts only through `scripts/codex_thread.mjs`,
    with the Claude and Codex split of 15 Nov in AGENTS.md; the Codex card for these concepts was not
    salvaged because it depends on that bridge.

- 2026-10-30: Channel work runs as the seven channel tasks. Krish asked for each of seven saved Instagram
  growth prompts to be its own task for every specialist, and for a process to the North Star. They are
  defined once in ai-harness `contract/channel-tasks.md`. `crew/registry.json` maps two specialists
  (meta, tiktok) onto them, the radar, daily pack, store and report jobs run them, and
  docs/CHANNEL-TASKS.md holds the weekly loop. No new job, so `automations.json` is unchanged.

- 2026-10-29: Pinterest joins the daily layer. Krish: "yes add pinterest daily, connected it to
  buffer". Pinterest was to be the fourth platform for the 5-a-day cadence and for concept-level
  approval. Buffer has the Pinterest business channel `yourdoghasnotes`, with link shortening off and
  one board, "Gifts from your dog". Salvaged on 15 Nov from the unmerged branch
  `claude/canva-integration-plan-cpy1p2` (Ruling, Krish, 2026-11-15: salvage approved work from
  stranded branches into main). Conflict, newer wins: the posting channels are Instagram, Facebook and
  TikTok (`config/channels.json`), and on 13 Nov Pinterest became a lever that comes to Krish as its
  own yes, so this entry is history, not a standing instruction.

- 2026-10-29: Socials set up and shoppable where the platforms allow (Cowork session; record in
  `docs/evidence/2026-10-29-socials-and-shopping-tags.md`, salvaged on 15 Nov from the same branch).
  - TikTok Shop is held, with no products listed. TikTok's in-app checkout takes no dog photo, and
    Heartside's painting has to come before checkout. TikTok sells only by sending people to
    heartside.io, through posts, the bio and ads. Revisit only if a post-purchase photo flow exists
    and Krish asks. TikTok's bio shows heartside.io as plain text, not a link, so TikTok posts say
    "heartside.io" on screen or in the caption (where verification stands:
    `docs/profile-pages/2026-11-11-tiktok-website-eligibility.md`).
  - Artist's touch stays off every social catalog. It is an add-on and is never tagged on its own.
  - Pinterest product tags work now, for all three gifts. A test Pin was clicked through to the
    right page, with Pinterest as the referrer. Instagram and Facebook tags wait on Meta's Commerce
    review, expected by about 26 November. Until then those posts sell through the bio link and
    Story link stickers.
  - TikTok's display name is "Heartside: Gifts from your dog". The full display name is over
    TikTok's 30-character limit.

- 2026-10-29: Runway allocation. Krish: the prepaid Runway credits that lapse on 7 November are to be
  mostly used getting Heartside up and running once ad and organic post production starts. The
  amount stays out of this public repository. Production uses them for the hero films in
  `docs/briefs/2026-10-29-creative-direction.md`, stills first, and logs each generation's concept
  and asset. Salvaged on 15 Nov from the same branch; the allocation has since lapsed. The painting
  pipeline brief to heartside from that day is `docs/briefs/2026-10-29-heartside-painting-pipeline.md`.

- 2026-10-29: Prepaid credits are spent by a daily scheduled session ("Scheduled sessions", Krish's answer on
  who spends them). `docs/CREDITS-SESSION.md` is its playbook; it is not one of the seven jobs, so
  `automations.json` is unchanged.

- 2026-10-29: Concept-level approval, cadence and platforms (answers in this session to a ruling his
  "Growth engines alignment" session relayed).
  - "As long as I get enough of a look at the breadth of concepts, then yes, concept-level approval
    is fine." Recorded in AGENTS.md, "Concept-level approval".
  - Cadence: 5 a day per platform (not the 3 to 4 relayed).
  - Platforms: Instagram, TikTok and Facebook. Not YouTube or X for Heartside.
  - "Right now, just get this codex artwork produced to a high standard because this is going to set
    the tone for everything." The Codex card gained a pilot gate (one job, then review) and a
    compositing recipe.

- 2026-10-29: Krish's creative answers.
  - Breed examples: "go and get codex to build out all the assets, make sure you micromanage codex
    properly", with heartside's breed batch README. Stage 1 (6 paintings) is approved; stage 2 waits
    for review and his yes. Card: `docs/briefs/codex/2026-10-29-breed-examples-stage-1.md`; checker:
    `python3 growth.py examples check --stage 1`.
  - The morph: "a video of a realistic AI dog suddenly becoming the artwork could be cool, but
    that's just one creative idea." One hero concept may morph, ending on the real render.
  - Cadence: 5 posts a day per platform once the daily layer runs.
  - Shoppable product tags: handed to a heartside build session
    (`docs/briefs/2026-10-29-heartside-shopping-tags.md`).
  - Direction: `docs/briefs/2026-10-29-creative-direction.md`.

- 2026-10-29: Krish: "ok get going", approving the mandate heartside's session
  relayed: rebuild the rule checks on heartside's current NORTH_STAR, NOW, SCOPE
  and ECONOMICS; move image-making onto the current renders and Buddy; take the
  store handle and other never-publish items out of this public repository.
  - `growth.py` reads its rules from those files and `n8n/build.mjs`; Biscuit,
    exclamation marks, the worn lines and stacked fragments are refused.
  - Krish, the same day, asked whether purchase posts may sell the mug (the
    store recommends it; heartside's economics show it below the 30% floor),
    and chose "Allow equally": every gift may be sold, the mug included. The
    one-day block on mug purchase posts is removed.
  - No job file or `automations.json` entry changed.

- 2026-10-22: Ruling (Krish, 2026-10-22): each venture's own repository is
  the only reference for its status and plan; nowhere else holds a copy.
  - The engine no longer keeps a copy of heartside's state. `growth.py sync`
    stops writing `state/HEARTSIDE-NOW.md`, `state/heartside.json` and
    `local/state/HEARTSIDE-NOW.md` (and removes a leftover local one). It
    prints its reading and reads heartside's own `NOW.md` live; `growth.py
    now` reads it on its own. `NOW.md` is fresh when no commit other than a
    `docs(steward):` one landed on heartside's `main` after the latest
    commit that touched it. Unreadable or stale is unknown.
  - `local/state/heartside.json` keeps only the engine's input data: the
    commit, canon and rules fingerprints, the store and offers, which
    `check`, `readiness`, `render` and the Control Center report need. It no
    longer stores commits or pull requests.
  - The hourly `sync.yml` reads and fails on a rules change, as before, but
    commits nothing and needs only read access. The last copy is archived in
    `docs/history/2026-10-22-HEARTSIDE-NOW.md`.

- 2026-10-22: Krish approved the first weekly tool allocation and "approve"
  to letting the engine record prepaid credits as no new money (Ruling, Krish,
  2026-10-22: generation within prepaid credits, inside a weekly allocation he
  approved, counts as authorized).
  - `growth.py provider reserve` takes a prepaid request (`prepaid_credits`,
    `allocation`, `maximum_usd` 0) with `--credit-allowance`, bounded by that
    allocation's credits. `docs/PROVIDERS.md` shows the shape. The USD budget
    and its zero default are unchanged.

- 2026-10-21: Krish: "add a nice site favicon, social media cards, 11/10 GEO
  and AEO strategy, allow AI crawlers", then "create a recurring AEO blog
  strategy that is invisible to humans but very visible to Google and AI.
  These need to be discoverable."
  - `docs/GEO-AEO.md` is the strategy. Its blog is the Answers library:
    unlisted from the store's menu and gift journey, but public, the same for
    people and crawlers, and in the sitemap and `/llms.txt`. Hidden text and
    cloaking break Google's spam policies, so they're out.
  - A new eighth job, `jobs/answers.md` (Wednesday 07:30, kind `answers`),
    drafts two answers a week from `knowledge/aeo-question-bank.json`. The
    hosted runner builds the brief; publishing stays Krish's approval.
  - Batch 1 is in `docs/answers/2026-10-21-batch-1.md`.

- 2026-10-21, later: Krish: "rewrite those two docs as well, we need
  consistency" (heartside's `POSITIONING.md` and `HANDOFF.md`, rewritten for
  v3 at heartside 87c60af). `RULES_BASIS` holds their sections as re-read.
  `check` also refuses the retired one-line offer ("posters, ornaments and
  pillows"). The 12 Oct social plan left heartside's POSITIONING section 6,
  so `PLAYBOOK.md` cites it as "the 12 Oct plan" and says where it went.

- 2026-10-21: Krish, on heartside's gift lines (20 Oct): "It should be a
  message from your dog in their personality style... a humanized warm
  message from the dog to the person with some humour and dog
  anthropomorphisms." Then, asked whether this repo knew: "yes, do both and
  merge to main". Heartside's V3 section 2 changed, which stopped every pack.
  `RULES_BASIS` now holds V3 2 as read at heartside 0f345a7. `check` refuses
  the retired third-person gift lines ("Steals your side of the bed.") in any
  public copy, with two new self-tests. AGENTS.md rule 5, the proposition in
  `knowledge/COPY-DOCTRINE.md` and the Biscuit's-interview script in
  `PLAYBOOK.md` now use the dog's own voice. Schedules, `automations.json`
  and the jobs are unchanged.

- 2026-10-19: Krish, giving "The Copywriting, Offers and Demand Corpus":
  "all of these growth engines need to be imbued with this knowledge". Both
  uploads are preserved byte for byte in `knowledge/` and in
  `corpus-manifest.json`, and the self-test now checks every manifest file's
  bytes and SHA-256. `knowledge/COPY-DOCTRINE.md` applies the corpus to
  Heartside, with the list of where the canon and Krish's rules change it.
  `PLAYBOOK.md` and the daily-pack, creators, store, report and radar jobs
  now diagnose awareness and choose a lead before drafting, run edit passes A
  to E and the rubric before `check`, and log tests in the corpus's test
  record shape. Schedules, `automations.json` prompts, `check` and the Control
  Center protocol are unchanged.

- 2026-10-19: Krish: "make each engine adopt its brief now". The engine
  reports through Control Center's growth engine protocol. A new workflow
  answers the daily `cc-growth-directive` dispatch with `growth.py cc`:
  attempt, directive, report with readback, decisions. It reads the latest
  checkpoint without writing one, renders nothing and never posts, sends or
  spends. The seven scheduled jobs and pack delivery are unchanged. The
  recommendation to pass the old brief to Control Center's owner is closed
  and removed.

- 2026-10-17, latest scope: Krish: "you are not to do any actual work in
  control-center, only pass me a brief once you have completed your work."
  Then: "Complete this all to 100% without coming back to me again. The next
  reply should be confirmation of completion and handoff." Implementation,
  checks, draft scheduling and the handoff stay in growth-heartside. Control
  Centre delivery is disabled by default. No further changes to its existing
  draft, code, database or deployments are authorized by this instruction.
  Seven declared jobs now have a persistent GitHub Actions fallback. New
  campaign layouts, native exports, original local sound, fictional AI scene,
  provider reservations, insight decisions and recovery checkpoints are here.
  Publishing, creator gifts and paid generation retain their existing limits.

- 2026-10-17: Krish: "Put everything that's not related to the marketing and
  customer acquisition in the heartside repository so that one can pick
  this up: your recommendation up next and then leave everything else in
  this repository and start building the engine for it." Product work is
  handed to heartside PR #13. This engine adds named-offer checks, real
  example-media rendering, creative revision history and aggregate report
  imports. Daily and reporting jobs use those commands; the seven schedules
  and publication restrictions remain in place.

- 2026-10-15: the canon also takes the newest dated handover in heartside's
  `docs/`. On 15 Oct a Cowork session wrote `docs/COWORK-HANDOVER-2026-10-15.md`
  (Krish's "10X personalized delight" direction, the approved mug redesign,
  the four gifts in Draft) without adding it to heartside's README, so the
  engine could not see it. This keeps Krish's 14 Oct instruction ("always
  across what the main heartside repository is doing") true when the README
  lags.

- 2026-10-14: the engine is built from the two documents in `knowledge/`.
  Krish: "see attached for reference material that should train this corpus
  on how it can become a dominant force in what it does globally".
- 2026-10-14: the engine always follows the heartside repository. Krish:
  "Ensure the growth engine is always across what the main heartside
  repository is doing at any point in time". Every job starts with
  `python3 growth.py sync`. `check` refuses a pack written before a canon
  change, and a GitHub Action rewrote `state/HEARTSIDE-NOW.md` every hour
  (retired 2026-10-22: heartside's `NOW.md` is read live instead).
- 2026-10-14: a dedicated repository, run from Codex or Cowork. Krish: "I
  want to build an autonomous browser based growth engine that can be run
  from anywhere (codex or cowork), solely focused on getting this business
  to 10k a month with minimal paid CAC", and "I lean to the latter for
  focus" (a dedicated repository over the heartside repository).

## 2026-10-17: Control Center is the reporting destination

Krish: "Control Centre is ultimately where the unified dashboard is going to
be: where you report back on progress and recommendations to improve in the
format that it requires." He also asked for missing access and UI to be made
visible. The latest scope correction above supersedes the earlier interpretation of
implementation authorization. Only the reporting contract and final brief belong
to this task; no further work in Control Centre is authorized.

Added dashboard report generation from the aggregate ledger, with sources,
timezones, coverage and prepared recommendations. Central reads are scoped
to Heartside and keep dashboard marks. Every delivery retains a local retry
copy and production manifest. Control Center's live API is not yet ready for
Heartside and this runner has no reporting credential. The separate Control
Center change provides venture isolation, commerce measures and read-only
report cards, with migration and rollout checks. It is not deployed.

## 2026-10-17: verify the existing reporting secret in Actions

Krish clarified that Vercel access covers his projects and that
GROWTH_ENGINE_TOKEN is already in GitHub secrets. Verified all 18 Vercel team
projects and the Production binding by metadata only. A read-only Actions
probe used the existing repository secret and authenticated to live Control
Center with HTTP 200 (run 39020889464, 09:22:45 UTC). The remaining delivery
block is the deployed legacy API's missing venture isolation, not a missing
credential. No token was read out of GitHub, copied into this machine or
included in the probe artifact. Updated the runbook and recommendation to
use the proven Actions execution path. Secret-list API access is unnecessary.
# 6 November 2026: platform UI production standard

- Krish requested the learnings in `Social_Creative_UI_Best_Practices.docx` be hardcoded into the growth engine after seeing organic posts in the platform UI.
- Shared conservative composition defaults now feed new chat/film and recognition rendering. Release reviews bind the exact export, cover, copy, account, placement, labels and destination, with missing/stale viewer evidence holding new releases and automated proposals.
- The supplied coordinates remain house defaults, not universal safe zones. Existing locked masters, the 4 November y1440 ruling, approved schedule payloads and paid authority remain unchanged. New versions require their own review.

## 2026-11-10: Runway past the Control Center share for the real-dog remakes

Ruling (Krish, 2026-11-10): "JUST DO IT NOW". After Control Center refused a 450-credit Runway booking as over the
share (15 left), the engine spent 450 Runway credits directly on the account: 18 Gen-4 Turbo clips (F38 2, F39 10,
F41 6). The account is now at 5. F45's motion (about 150) waits for credits. The Control Center share needs Krish to
reconcile it.

## 2026-11-10: Instagram and Facebook songs are posted from Krish's phone

Codex reported "Audio editor unavailable" (Instagram) and "Exact recording not found" (Facebook) in Meta Business
Suite: Meta's music catalogue is only in the phone apps, so a browser cannot add these songs. README v5.1 had wrongly
sent Codex there. Asked how the Instagram and Facebook song reels should get their music, Krish chose: "I add songs on
my phone". README v5.2: Codex schedules TikTok song rows in TikTok Studio and every NO SONG row; Instagram and Facebook
song rows (24) are Krish's, listed in Drive Sheet "04 Phone posts (Instagram and Facebook songs)".

## 2026-11-10 (evening): holds on F28 and F34; F38 posted by Krish

Krish: "f28 is super glitchy and needs to be redone, also are you sure its all the dance to one song? looks like two
different dance trends". Checked: it is two scenes in two rooms. From 0 to 12 s, a garage, with the dogs taking turns
in close-up doing the head-grab wail. From 12 to 24 s, a laundry room, with a side-by-side arm dance and a fall. Both
dogs stand on their hind legs like people. "f34 something similar was recently posted so I will do that later". "just
posted f38". README v5.3 holds F28 and F34 and has Codex record F38 as Krish's post.
