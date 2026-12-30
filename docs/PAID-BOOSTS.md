# Paid boosts: boost the live organic posts, through Ads Manager

**Current rule (Krish, 10 Nov 2026, on the review board):** "No, I will approve boosts of up to $20 per day if you can prove to me with organic reach results that they are the right ones to boost". There is no $3,000 tranche. Each boost is proposed on the board one post at a time, at no more than $20 a day, with that post's organic reach results (views, shares and saves against the sprint median, read on the platform) as the proof. Nothing is boosted without his Yes on that item.

**Status:** paused with the shop (Krish, 2026-12-20), so no boost is proposed. The way a boost runs was ruled by Krish on 4 Nov 2026.

His approvals, in order:
1. "Yes to all your 4 questions": approved a $250 Meta-only test, replaced by the 10 November rule above and never run.
2. "These are going to be paid organic boosts, not paid ads."
3. "Yeah, do it. Get on with it. Make sure everything is perfect and ready to roll ASAP": answering the engine's recommendation to promote the existing posts from Ads Manager.

What this covers, and what it does not:
- **It covers** the plan below. Codex may prepare the campaign as a draft.
- **It does not** launch anything. Under AGENTS.md "Autonomy", an approved plan never authorises spend. The launch packet (`docs/boost/2026-11-launch-packet.md`) goes to Krish with every gate true. He presses go, and Codex publishes exactly that, once.

## The ruling

**Promote the live organic posts, unchanged, from Meta Ads Manager with "Use existing post". Do not run separate ads, and do not use the app's Boost button.**

Why boosts of the live posts:
- The post is the creative Krish approved. Its likes, comments and shares build on the real post.
- Native-looking posts generally do better for a small brand than polished ads. This is a general pattern, not a promise.

Why Ads Manager and not the Boost button:
- The Boost button mostly buys likes and reach.
- Ads Manager adds:
  - a landing-page-views objective;
  - a "Shop now" button to the exact product page;
  - a paid tracking link;
  - a fixed budget per post;
  - the same audience for every post.
- The auction price is the same either way. What changes the result is the objective and the controls.

Why not separate ads yet:
- Optimising for purchases needs about 50 purchases a week, which $250 cannot feed.
- Build one proper ad only after a boosted post clearly wins on taps and add-to-cart.

Why not TikTok yet: Spark Ads (TikTok's boost of an existing post) can follow, once a Meta winner exists.

**The North Star trade-off still applies:**
- Sales from boosted traffic never count in the $0-paid number (`engine/attribution.py`: `utm_medium=paid_social` is always paid).
- Every paid sale raises the bar organic has to beat.

That is why a boost is small, and proposed one post at a time.

## Gates before money moves

- **Hold Meta visits as unverified for the boost's window** (`META_UNVERIFIED = True` in `engine/attribution.py`), set in the same change that records Krish's yes to the boost, and back to False after its end. A boost reuses the post's own link, so its paid clicks can arrive with organic tags (13 Nov 2026).

All must be true in the launch packet.

1. **Music: closed, permanently.** Ruling (Krish, 2026-11-04): "Just use the music. I have the right license for the post type. Mark this as complete permanently." Never raised again.
2. **The post is live and is the approved file.**
   - The Instagram post exists, and its media is the locked file for that post.
   - It is boosted exactly as posted: no edits, and nothing re-uploaded as an ad.
3. **The destination is the product shown in the post's ending**, with paid tracking:

   `https://heartside.io/products/<product>?utm_source=meta&utm_medium=paid_social&utm_campaign=hs_boost_<YYYYMM>&utm_content=<post's creative_id>`

   It is set as the "Shop now" button's website URL. The shop also has a page made for a visitor from a post: the same
   address with `?view=social`, and `&hook=love`, `roast`, `file` or `christmas` to match the post's opening (heartside `docs/SELLING.md`,
   "Where social posts link"). Use it once a session has seen it work on the open shop; `christmas` only when a date is open.
4. **The Meta pixel is live.** Checked 4 Nov: heartside.io loads a `facebook_pixel` through Shopify's Facebook & Instagram app.
5. **Attribution kept apart.**
   - Boost traffic arrives as `paid_social` and is reported under paid.
   - Residual: someone who sees a boost and later taps the bio link is counted as organic. That cannot be separated, so the Sunday report names it as a limit.
6. **AI labelling.** No AI label is switched on or added (floor `no-ai-label`, `AGENTS.md` rule 4). A label Meta sets by itself is left as Meta sets it: removing it is a setting change, which stays with Krish (rule 1).
7. **A named spend.** Krish says go on the exact packet immediately before launch. The engine never spends (AGENTS.md rule 1).

Gates 8 to 14 ask whether Meta's own numbers can be believed. The boost audit checks them as HS-M01 to HS-M07
(`engine/ad_audit.py`). Each is unknown until a person signed in to Meta reads it, and unknown again after 7 days.

8. **The Meta pixel receives events** from heartside.io. Gate 4 found it on the page; this one is read in Events Manager.
9. **Events also arrive from the server**, through Meta's Conversions API.
10. **One sale is counted once.** Where the browser and the server both report it, Meta treats them as one event.
11. **Meta can match events to people.** Its event match quality reads good or great.
12. **heartside.io is a verified domain in Meta.**
13. **The campaign has left its learning phase**, or the record says why it has not. Read once the boost is running.
14. **Sales after a click are kept apart from sales Meta claims after a view only.** A view-only sale is never counted as
    buying intent. Read once the boost has a sale to claim.

## The test of 4 November (superseded, never run)

**Do not run this.** Krish's ruling of 10 November, at the top of this file, replaced the four-post $250 test: each boost is
proposed by itself, at most $20 a day, with organic results as proof. It stays here as the record of what was planned.

- **Cap:** $250 in total. It replaces the earlier $90 F12 opening A/B, whose guard-first arm is not a live post.
- **Platform and placements:** Meta. Instagram Reels and Feed, plus Facebook Reels and Feed. Each arm promotes the Instagram post, so it shows natively on Instagram and runs across Facebook too.
- **Audience:** US, ages 25 to 64, Advantage+ audience off, the same for every arm.
- **Objective:** Traffic, optimised for landing page views.
- **Budget per arm:** $10 a day for 5 days ($50).
- **Reserve:** $50, held for extending the winner by 5 days, on Krish's word only.

| Arm | Post (Instagram) | Goes live | Product page | Why |
|---|---|---|---|---|
| 1 | F12 head of security | 6 Nov, 14:20 UTC | your-dogs-portrait | 9/10. Best reveal ("Oh. It's me.") and 18.5 s long |
| 2 | F05 court of the couch | 8 Nov, 14:20 UTC | your-dogs-personality-blanket | 9/10. Strongest concept, ends on the frenchie blanket |
| 3 | F02 project nothing | 5 Nov, 17:45 UTC | your-dogs-illustrated-mug | 8/10. Best product line ("It's me, on a mug") |
| 4 | F06-frenchie roast (carousel) | 5 Nov, 20:15 UTC | your-dogs-illustrated-mug | 8/10. A different format: tests a carousel against the films |

How the test runs:
- **Start:** the original plan called for a boost within 24 hours. The updated launch packet proposes one approval and a 72-hour organic baseline for each arm. Krish decides the timing before activation. Each arm runs for five days.
- **What is read, per arm:**
  - cost per landing page view;
  - outbound click-through;
  - 3-second view rate and ThruPlay rate (videos only);
  - add-to-cart.
- **When:** day 2 is a delivery check only; day 5 is the verdict. Purchases are reported but not used to judge.
- **Kill rule:** an arm stops on day 3 if its cost per landing page view is more than twice the best arm's, after 1,000 impressions.
- **The decision:**
  - The winning concept gets 3 new organic breed versions through the factory, and the $50 reserve if Krish says so.
  - A losing opener is rebuilt.
  - Nothing scales until organic posts in the winning format have run for a week.

## Who does what

- **The engine:** this plan, the launch packet, the readings and the Sunday report.
- **Codex:** builds each approved boost as a draft in Ads Manager, reports its ID, and publishes it only after Krish's go.
- **Krish:** says go on the packet.

Nobody edits the posts or the Buffer queue.

## Captions a boost may promote

A boost carries the live post unchanged, caption included, so every caption is written as if money may one day sit
behind it. `python3 growth.py check` holds each one to three things:

- **The claims table.** What a caption may claim, one row a claim, with what holds each row: `python3 growth.py claims`.
  Most rows are the checks this engine already ran; the new ones refuse a caption that suggests it knows the reader's
  personal circumstances, states a guarantee heartside's canon does not, claims a gift helps a dog's health, names or
  beats another brand, or presents a customer, review or testimonial Heartside does not have. The table keeps no ad
  field lengths: the caption's own platform limit is the only length until Krish opens a paid test with separate ad
  fields.
- **No copied ad words.** Long-running ads gathered by paste, or from at most about ten public ad library pages read
  signed out, go in `local/swipe/swipe.jsonl`, one entry a line, each with an id like `SW-001` and the ad's copy. It is
  never committed (`local/` is ignored). A caption that shares an eight-word run with any entry is flagged as a warning, never refused (Krish, 15
  November: warn only): borrow the
  pattern, never the words. Proven formats, memes and tracks stay free to reuse (the floor's `no-priest`); this holds
  the words only. With no swipe file the check is skipped, and `check` says so.
- **Variations that really differ.** Captions written as variations of one post carry
  `"variation": {"set", "angle", "hook", "reader", "borrowed"}`. A set holds three, and each differs from the others in
  angle, hook and first line, reader and length (at least a quarter longer or shorter), with no eight-word run in
  common. `borrowed` names the swipe entry whose pattern it used, by id only, never by the advertiser's name.

## Reading a boost's results (Ruling, Krish, 2026-11-15)

No API or connector reaches Meta Ads Manager, the Instagram and Facebook Boost history or TikTok Promote from this
engine, so Codex reads them in Krish's signed-in browser, in a session he can watch in his Codex Desktop app, and
changes nothing there. For every boost or promotion since 1 Oct 2026, on every Heartside account, it records one
`boost` record (`engine/social.py`): the post's public URL, the platform (`meta` or `tiktok`), the window, the
spend and the results Ads Manager shows (`impressions`, `reach`, `video_views_3s`, `thruplays`, `link_clicks`,
`landing_page_views`, `add_to_cart`, `checkouts`, `purchases`, `purchase_value_usd`, `follows`, `shares`,
`saves`), and the post's organic readings before the boost in `organic_before`. A number it cannot see is left
out and the record says so; an unreadable boost is `unavailable`, never zero. Claude checks the file and imports
it (`growth.py events import`). The Sunday report judges each boost by `boost_verdict`: buying intent per paid
visit, never reach. Paid results never count toward the organic North Star.

With the results Codex also records, where Ads Manager shows them, the campaign `objective` (`landing_page_views`,
`link_clicks`, `engagement`, `reach`, `video_views`, `sales`, `boost_button` or `other`), the Shop now button's
`destination_url`, and the `approval` (Krish's words, by, date, where and scope, shaped like an engagement test's).
`python3 growth.py ads audit [--traffic <sessions file>]` then checks every boost against the rulings above: his
Yes, $20 a day, Meta first, the landing-page-views objective, a paid-tagged product link, organic proof, the
`META_UNVERIFIED` hold while it runs, and buying intent; and, from Shopify's sessions by channel, any traffic burst
with no boost on record (`engine/ad_audit.py`, `docs/audits/2026-11-15-hyperframes-and-claude-ads.md`). A missing
field is unknown, never a pass, and lowers the audit's evidence coverage; below 60% it shows no score at all. It
reads records only and prints proposals for Krish's Yes.

For gates 8 to 12 the reader also records one `measurement` a week while a boost is planned or running: `pixel_receiving`,
`server_events`, `deduplicated` and `domain_verified` (each true or false), and `match_quality` in Meta's own word (`poor`,
`ok`, `good` or `great`). What was not shown is left out, and no account, pixel or event number is written down. For gates
13 and 14 the `boost` record gains `learning_phase`, `learning_reason`, `purchases_click` and `purchases_view`. The
week's sessions by channel go in as an operator event of type `traffic`, which the Sunday job reads.
