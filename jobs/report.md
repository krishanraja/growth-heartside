# Job: the weekly report (Sunday 07:00)

Kind `report`. Part 7 in `PLAYBOOK.md`. Time for Krish: about 15 minutes.

1. `python3 growth.py sync`. Use the `heartside_sha` it prints. Note every
   canon change this week, read live from heartside's history
   (https://github.com/krishanraja/heartside/commits/main), and what
   heartside's own `NOW.md` says, from the sync's reading or
   `python3 growth.py now`. If that status is unknown, the report says so.
2. Read `python3 growth.py read --days 8`, `growth.py creatives list`,
   `growth.py social status`, and `growth.py metrics report` with explicit
   dates and timezone. Summarize each engagement test: its stage, owner and
   next action, and for evaluated tests the measured outcome with its window,
   the uncertainty and the decision. Follower counts are milestones, not
   sales; aggregate engagement is never reported as follower behavior.
   Check coverage before calling anything a full-period total. The ledger
   distinguishes rendered, approved and actually published. Reconcile any
   legacy `local/creatives.csv` evidence without counting it twice.
3. Work out, from real numbers only:
   - orders, net sales, the average order value and the multi-gift share,
     against last week, the month's $10,000 milestone and the canon's checkpoints;
   - contribution, from the canon's per-gift figures (heartside `docs/ECONOMICS.md`);
   - orders and sessions per 1,000 reached, per channel and per creative
     family;
   - sends per reach for the A/B angles;
   - where buyers drop in the journey (PLAYBOOK, "Funnel diagnosis");
   - the share loop, if it can be counted yet.
   Then, for Instagram, Facebook and TikTok (docs/CHANNEL-TASKS.md):
   - **platform-truth**: what the platform's own pages say this week about
     ranking and formats, each line `official` (its link and the date read)
     or `speculation`, and 5 tests to run next week;
   - **channel-plan**: the next 30 days, with each week's target worked back
     from the North Star ladder and this week's gap, sized to Krish's 20
     minutes a day. Propose it as a plan behind the strategy wall.
4. Write the report as items (`platform: other`), one short section each,
   answering the documents' ten questions:
   1. Which buyer (partner, mom, dad, friend) brought the most contribution?
   2. Which promise brought the most sessions per 1,000 reached?
   3. Which proof removed the biggest objection?
   4. Which format earned the most sends or saves?
   5. Which step in the journey loses the most buyers?
   6. Which channel helped sales that last-click hides?
   7. Which creative family deserves ten derivatives?
   8. Which work took time and moved nothing?
   9. Is any order waiting on a person, and since when?
   10. What single constraint limits growth now: attention, traffic, offer,
       conversion, trust, economics or fulfillment?
4b. **What worked, what did not, and why** (Ruling, Krish, 2026-11-15: "this full closed loop autonomous
   system must exist where I am shown every week what's working and what's not, but the system automatically
   incorporates what analyzes why things are working better than others").
   - Read the week's `post_check` and `boost` records and the 24 h, 72 h and 7 day readings Codex handed in
     (`growth.py social status`), and `python3 factory/loop.py`'s candidates, winners and kills. `python3 growth.py cards`
     prints them with the test cards (`engine/test_cards.py`); the job writes both to `order_loop.json`. Unread is never zero:
     name what was not read. A session whose Buffer tools can read hands in the sent posts as a `posts` event first.
   - Name the three posts that earned the most genuine interest (sends, saves, follows, comments and average
     watch time per 1,000 reached, like with like) and the three that earned the least, each with why, in one
     line, against `docs/HUMOUR.md`'s three parts and the post's opening shot.
   - Split paid from organic: every boost with its `boost_verdict` (buying intent per paid visit, never reach),
     and any reach outlier with no boost record named as "paid or not unknown: Codex reads Ads Manager".
   - Run the boost audit, `python3 growth.py ads audit --traffic <the week's sessions by channel>` (the job also
     writes `ads_audit.json` from the newest sessions file imported as a `traffic` event): each boost against Krish's boost rulings, its evidence coverage, and any traffic
     burst with no boost on record. Its failures and unknowns go in as proposals, never as actions.
   - Feed it back with no extra press: winners and kills go to next week's concept ranking through the loop's
     existing rules; any change to a rule, a channel's share of effort or a boost is written as a proposal.
   - Show Krish: the report's headline carries the week's one winner and one loser, and the Control Center run
     proposes it as a `check_in` behind `strategy` ("On track?"), with the strategy changes in `exact_payload`.
   - What needs his browser is read by Codex in a session he can watch, and named as unread until it is.
4c. **The forecast** (`engine/forecast.py`; the job writes `forecast.json` and puts it first in the report). It is the
   sum of 13 November (`docs/plans/2026-11-13-order-loop.md`, "The model") on this week's readings, against the step
   four weeks on.
   - A factor nobody read, or read more than 7 days ago, makes the answer unknown. Name it; never fill it.
   - Record a factor you read today as an operator event of type `forecast`: `factor`, `value`, `as_of`, `source`.
   - When the sales reading itself is more than 7 days old, its age opens the report, after the pause while there is one.
   - Say which one factor, moved to a figure this engine has already reached once, brings the step closest.
5. Then:
   - **Scale, iterate, hold or kill**, for each creative family, channel and
     job, with the evidence. Write each test as a test record and name each
     family's weakest persuasion link (`knowledge/COPY-DOCTRINE.md`,
     sections 7 and 8).
   - **The assumption ledger** (PLAYBOOK): update each row's confidence and
     say which one moved.
   - **Next week**: the targets, the one concept family to lead with, and any
     job to change, for Krish to keep or kill.
   - **Once a month**:
     - what the engine is not doing (paid retargeting, more platforms, a new
       market), with the evidence for each in a sentence, and that it is
       Krish's call;
     - any offer or money model proposal (Value Equation, basket,
       next occasion, referral), with its evidence, for Krish to decide
       (`knowledge/COPY-DOCTRINE.md`, section 4);
     - the stage in PLAYBOOK, "Becoming the category leader", and what the
       next gate needs.
6. The current Shopify adapter supplies store totals, not per-creative
   revenue. Keep attribution unavailable until a real source links it.
   A shared bio link cannot identify which Reel caused a visit. Keep
   low-volume results inconclusive. First-party event and purchase-flow
   fixes go back to the Heartside product handoff as evidence and a brief.
7. End with one call and one counterpoint. Headline: the week in one plain
   line, against this week's step on the ladder in `docs/NORTH_STAR.md`, for
   example "11 orders this week; organic posts are at $604 of this week's $654
   step, and the partner reveal sold most". While the shop is paused, say that
   first. Check, then post.

Control Center is the unified reporting destination. `growth.py dashboard`
prepares numbers and progress packs with reporting windows, coverage and
prepared recommendation links. Use it as the evidence basis, then complete
this job's analysis from sources actually read. Check and post both packs.
If authentication or venture support is absent, state that they were stored
locally and name the missing capability. Never say a report landed centrally
until the API acknowledged the correct venture, date, kind and product SHA.
