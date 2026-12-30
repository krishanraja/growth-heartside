# Heartside growth quality manual

Makes organic posts in a dog's voice that sell Heartside gifts: reels, photo posts and carousels with their captions, comments on other accounts, profile pages and AI-answer pages.
11 out of 10: a new film beats F38, F39 and F40 in a blind pairing, beats its channel's median reactions after 72 hours, and brings an order we can trace to it.
Today (24 December 2026) everything is on hold: Krish paused the site on 20 December. Organic sales are $0, no post has a traced order, and the judge agrees with Krish on 13 of 28 recorded answers.

## How to use this

Pick one part and read its entry. Follow [the loop](#the-loop), change one thing, prove it, then write the result back here.
While the pause stands, propose no post, campaign or spend ([NOW.md](../NOW.md)). Free work on the checks, the judge and the scripts can go on.
The marks below were set before the pause, except where they are dated 24 December.

## The parts

### Joke and script

- **Bar.** An intelligent observation, a stupid premise and a slightly cruel payoff, clear in the first second ([humour](HUMOUR.md)).
- **Good.** F38, "Up at 4. Aligned with stakeholders by 5:32", 10 November. Krish on 17 November: "that prior video worked because it was a parody of shameless LinkedIn influencers, but real dog behavior."
- **Bad.** d1-absurd-01, "Rise and grind", 17 November. It scored 9 and copied F38's premise. Krish: "No, it's not funny - the post that is already live on this topic is 10x better".
- **Check.** Blocks the merge: `python -m unittest tests/test_jokelab.py` replays that copy of F38 and rejects it, along with dressed-up dogs and lines that break the copy rules. It cannot tell whether a new joke is funny.
- **Judge.** The tier 2 judge scores the words alone, then Krish decides. `python3 factory/jokelab.py taste` lists his answers on the machine that ran the lab.
- **Last result.** 18 November: about 150 scripts, and every film built from them scored 6 to 8 (`factory/floor.json`, `footage-not-gated-on-judge`).
- **Raise it.** Take one human influencer type no live post has used, and write it as pairs: the ritual in words, the real dog behaviour on screen. The base is his recipe for F38 above.
- **Stop when.** Three cuts carry the same words and the score has not moved. Change the words or drop the idea.

### Dog footage

- **Bar.** A slightly scruffy pet on its owner's phone, doing something a real dog does, with nothing that gives away the generator.
- **Good.** F38's golden retriever, approved on 10 November and the most viewed post of the 18 November inventory (2,314 TikTok views, 2,102 on Instagram).
- **Bad.** cp-besttrained, 18 November. Krish: "No, the food disappears like AI and the dog looks aorund like AI."
- **Check.** Blocks the merge: `python -m unittest tests/test_stills.py` holds an image prompt that asks for a perfect dog, and a still with no independent review or a score below 9. No code watches a clip move: a vanishing bowl is found by eye.
- **Judge.** A reviewer who did not make it, frame by frame at full size, with [the realism list](../.agents/skills/heartside-dog-realism/SKILL.md).
- **Last result.** 18 November: Krish rejected six of eight films cut from generated clips, two of them for how the dog or its food moved (a3d2319).
- **Raise it.** Pin each clip to a start still and an end still of the same dog, and test one clip before any batch (2a95945; floor `pin-both-ends`). No verdict on the pinned clips alone is recorded.
- **Stop when.** One test clip passes a check at every half second. If it fails twice, change the shot.

### Cut, labels and safe area

- **Bar.** Every beat is moving footage, every word stays inside x 120 to 820 and y 330 to 1180, and labels hold one place for the whole reel.
- **Good.** F38 version 4, 11 November: labels fixed just under the middle and no face covered (cfd4a18).
- **Bad.** F48, "Day in the life of a CEO", 10 November: four of its beats were stills with a slow push-in. Krish: "Should be a video, right?"
- **Check.** Blocks the merge: `python -m unittest tests/test_creative_ui.py` holds text outside the area, moving labels, a wrong export and the real F48 timeline. That proves the rules, on kept examples. A new reel is measured only when a person runs the checker on it.
- **Judge.** The person cutting it runs `python3 codex/check_picture.py` on the reel and plays it at phone size inside each app, then the panel reads the contact sheet.
- **Last result.** 12 November: F34 and its three variants and 21 campaign reels passed; F10 and F11 failed; F01 no longer matched its lock; six films and the roasts were not rendered there ([audit](audits/2026-11-12-corpus-audit.md)).
- **Raise it.** Test the opening shot first. Average watch time was 2 to 5 seconds on every channel, and 1.7 seconds on F38 ([15 November](audits/2026-11-15-interest-vs-paid.md)).
- **Stop when.** The check passes and the first shot shows the dog already doing the thing the first label names.

### End card

- **Bar.** The film's own painted picture, unaltered, over a flat slab of the brand's burgundy with the headline, "Link in bio" and the official icon, every word and the mark inside the safe area, held 3 to 4 seconds. The real gift is on screen, whole, for at least 3 seconds just before the card: the card crops its picture, so it never stands in for that shot.
- **Good.** The card drawn by `docs/briefs/2026-11-18-influencer/endcard.py` in Brygada 1918, with its words clear of the app's buttons. Krish approved the look from a rendered picture on 25 December ("The rest you can upgrade") and chose this version on 27 December ("yes to both, the moved end card and CTRL homepage"). It began with his note of 18 November: "a lot more premium and have the heartside icon on it".
- **Bad.** The compile films of 18 November ended on a small painted blanket, off centre on plain cream. The judges called it bolted on for every film.
- **Check.** Blocks the merge: `python -m unittest tests/test_endcard.py` holds the words, the mark, the flat burgundy and the untouched picture, and refuses a card with no named face, a film that does not hold the whole gift for 3 seconds before the card, or sound that stops before the card ends. `python -m unittest tests/test_creative_ui.py` holds a reel whose last shot is not the product for 3 to 4 seconds. Neither knows whether the gift belongs in the joke.
- **Judge.** Krish, on the last frame at full size.
- **Last result.** 27 December: Krish chose the card with its words moved into the safe area, and it is now the only one the code draws. The next film may use it; none has yet, because the site is paused. Still his to answer: whether the card may close on the film's painting or must show the finished gift. A review on 25 December found the card took the place of the held gift shot and cropped the gift; it now always follows that shot. The earlier card went on 22 reels in November, and whether it earned profile visits was never measured.
- **Raise it.** Write why the gift is in the story before cutting. F34 does it: the dog's own face on the blanket is the joke.
- **Stop when.** The script says why the gift is there and the card passes. If the script cannot say it, shelve the script.

### Path from a post to an order

- **Bar.** Every post gives a viewer one way to the shop that works on that app, and any order it brings is counted under that post.
- **Good.** The Facebook reel "Not sponsored. He is the product.", 18 November: its link carries the post's own id.
- **Bad.** The same batch, 18 November: 105 posts, and only those 14 Facebook reels had a counted way to an order. All 70 on TikTok and Instagram had none, and 14 TikTok captions said "Link in bio" when that profile had no clickable link on record.
- **Check.** Run by hand: `python3 growth.py paths docs/social/2026-11-18-buffer-week.json` names the counted path of every post, and exits 1 if one has none or the file is empty. It reads a batch file or a Schedule export. `tests/test_paths.py` proves the counting on each pull request. Nothing records the command being run on the batch above.
- **Judge.** The person scheduling opens the profile on a phone and taps the link.
- **Last result.** 24 December, run over the batch file: 14 of 105 counted. Instagram's 30 days to 19 November: 5,319 views, 6 profile visits, 1 link tap.
- **Raise it.** Set each profile's website to the tracked address `python3 growth.py paths` prints, then record the date in `config/profile-links.json`. Every "Link in bio" on that profile then counts. Wait for the shop's own profile page (`/?view=bio`), which is built and not live: once it is, set the links the shop's own [links tool](https://github.com/krishanraja/heartside/blob/main/tools/bio/README.md) prints, so each profile is set once. Only Krish sets a profile. TikTok had no website field on 11 November; Krish sent TikTok's business verification that day and no decision is recorded ([status](profile-pages/2026-11-11-tiktok-website-eligibility.md)). Until the field appears, no TikTok caption says "Link in bio".
- **Stop when.** Every row in the next batch has a counted path, or its caption makes no promise of a link.

### Approval and release

- **Bar.** The file that goes out is the exact file Krish approved, with its caption and cover, after an independent review and a look inside the app.
- **Good.** F34, 10 November: "9, file it and lock the structure". Its lock is `factory/locks/F34.json`.
- **Bad.** The week of 18 November: 105 posts went to the scheduler through a chat connector on one approval (44e9166). Nothing records a lock, review or path check on any of them, and until 26 December no code asked for one.
- **Check.** Blocks the merge: `python -m unittest tests/test_factory_lock.py` holds an altered line, a wrong product picture and the first five variants of a lock without Krish, `python -m unittest tests/test_batch_gate.py` proves the batch gate, and `python -m unittest tests/test_autonomy.py` proves that one yes releases exactly the batch he saw, once. Run by hand: `python3 growth.py batch check docs/social/2026-11-18-buffer-week.json`, with your own batch file, runs the lock, the finished file's gate, the counted route and the five-a-day limit on every post, and refuses the batch whole.
- **Judge.** Krish, on [the review board](REVIEW-BOARD.md).
- **Last result.** 26 December, the batch gate over the week of 18 November: 0 of 105 ready. None names a lock, and 91 have no counted route. The same gate refuses F01, edited the day after its lock.
- **Raise it.** Before the next batch, run the batch gate and put its result in the approval Krish sees.
- **Stop when.** No row is scheduled without a pass from both.

### The judge

- **Bar.** The tier 2 judge, scoring blind, gives the same yes or no as Krish on at least 80% of finished posts.
- **Good.** F31, the gingerbread corgi, 10 November: two scores of 9, and Krish said yes.
- **Bad.** d1-absurd-01, 17 November: scored 9, and Krish turned it down. F34 is the opposite: its last two scored drafts got 8, and Krish gave the final cut a 9.
- **Check.** Run by hand: `python3 factory/panel.py agreement --frozen` exits 1 below 80% or with nothing to compare. `tests/test_panel.py` proves on each pull request that it can fail and that every case still quotes its record.
- **Judge.** Krish's recorded answers, in `factory/bank/frozen-verdicts.json`.
- **Last result.** 24 December: 13 of 28, or 46%. In 12 of the 15 misses the judge held a post Krish approved. The scores date from November, so this measures the judge as it was then.
- **Raise it.** Rebuild `factory/bank/anchors.json` around the twelve it wrongly held, score the same 28 again without showing the answers, and compare. It uses the sub-agents of a paid plan, so it waits for a session Krish starts.
- **Stop when.** It reaches 23 of 28. Until then a score is advice, and Krish sees the piece.

### Group chat reels

- **Bar.** Three dogs insult each other like old friends, messages build up the screen as they do in WhatsApp, and the last line lands on a real gift.
- **Good.** F34, the face-blanket roast, 10 November. It is the model for every chat post, and its structure is locked.
- **Bad.** The sixth draft of the same post, then called P04, 10 November, with bark sounds and one message at a time. Krish: "I think it's kind of stupid to have a barking noise in it."
- **Check.** Blocks the merge: `python -m unittest tests/test_factory_lock.py` holds a novelty sound and an unapproved line, and `tests/test_creative_ui.py` keeps four messages on screen. Whether the insults are funny is read by a person.
- **Judge.** Krish. The judge held F34 and all three variants at 8, so do not drop a chat post on its score.
- **Last result.** 10 November: four approved. F10, an earlier chat reel, reached 1,098 Instagram views and now fails two of Krish's rules ([audit](audits/2026-11-12-corpus-audit.md)). No reading for F34 is recorded.
- **Raise it.** Change only the cast, the lines by role and the gift ([how](briefs/2026-11-10-F34-chat-structure.md)).
- **Stop when.** Each message is a harsher or stupider answer to the one before it.

### Photo posts

- **Bar.** One picture is the evidence, one flat line is the dog's excuse, and it reads at a glance.
- **Good.** F56, "Guests arrive Wednesday. He has already checked in.", 15 November: 1,620 Instagram views, against 92 to 138 for the rest of its batch.
- **Bad.** Five stills, OG-01 to OG-05, 7 November. Krish: "I actually find 3 and 5 the funniest, but none of them are really hilarious in their execution."
- **Check.** Blocks the merge: `python -m unittest tests/test_stills.py`, as for dog footage. It cannot see whether the picture shows what the line claims.
- **Judge.** Cover the line and look at the picture, then the tier 2 judge, then Krish.
- **Last result.** 15 November: this family earned 68 to 126 reactions per 1,000 views, against medians of 29 on Instagram and 40 on TikTok.
- **Raise it.** Make the evidence more absurd and keep the line flat. On Instagram, make it an 8 second reel: reels drew 99.9% of views (19 November).
- **Stop when.** The picture is funny with the line covered.

### Captions and shop copy

- **Bar.** One short line in the voice of the post. Every price, date and promise is one Heartside's own records state.
- **Good.** "Some days you just have to protect your energy.", 18 November, on a reel approved for that week.
- **Bad.** The profile audit of 19 November offered "posters, ornaments and pillows" and a free preview. The shop did not sell that range, and the preview was not found on the site ([record](strategy/2026-11-19-ig-conversion.md)).
- **Check.** Blocks the merge: `python growth.py --self-test` and `python -m unittest tests/test_claims.py` refuse invented reviews, deals, guarantees, deadlines, health claims and the old product line. A caption typed straight into a scheduler is not read by either.
- **Judge.** The person posting reads the live price with `python3 growth.py store`, then Krish approves the exact words.
- **Last result.** 24 December: all 346 self-test checks pass. No measure of which captions earn a tap exists.
- **Raise it.** Run `python3 growth.py check` on every caption in a batch before it is scheduled.
- **Stop when.** It passes and the line still works with the hashtags removed.

### Music and voices

- **Bar.** The track or the read is part of the joke, fits every beat, and ends on a finished phrase.
- **Good.** F28, the beagle howling to Smalltown Boy, 11 November, remade on Krish's note so the howl holds as long as the sung phrase, then released to its slots.
- **Bad.** Three music beds, 2 November. Krish: "Doesn't match the script." Eighteen voice presets, the same day: "Sounds like a businessman".
- **Check.** Blocks the merge: `python -m unittest tests/test_creative_ui.py` holds a peak above -1 dBTP and a short ending, and `python -m unittest tests/test_voice.py` holds an unpinned voice. Neither hears whether the music is right.
- **Judge.** Krish answers one line per film before any mix (floor `music-defines-humour`).
- **Last result.** 18 November: beds made for eight films, six of which he rejected. No music has been compared on a live post.
- **Raise it.** Use the song people already know where the app licenses it. Keep the silent master so it can be added on the phone.
- **Stop when.** You can say in one line why the music is funny.

### Profile pages

- **Bar.** A stranger knows in one look that these are gifts from their dog, what they cost and where to tap.
- **Good.** Icon option D, 10 November: "D. Make it official and I'll go and implement it as the website favicon, etc."
- **Bad.** The icon and bios before it, 10 November. Krish: "I feel the icon is boring, I'm not convinced the bio descriptions have much personality either."
- **Check.** None yet: a profile is live on each app, so a check needs a signed-in read. It should compare the live bio with today's prices, range and link.
- **Judge.** Read it on a phone, signed out.
- **Last result.** 19 November: a new Instagram bio with prices was set and read back. The 30 days before it brought 6 profile visits and 3 followers.
- **Raise it.** Pin the two reels the plan still lacks: a real dog photo turning into the painted gift, and how it works.
- **Stop when.** One visit in ten taps the link, the plan's own target, over 28 days.

### Comments on other accounts

- **Bar.** The funniest true thing anyone could say about that exact picture, with no link and no mention of Heartside.
- **Good.** Krish's own line on a dog holding a shirt on a hanger, in the pilot of 4 to 7 November: "Bro be wondering how he's ended up in a retail job after chasing his dreams (tennis balls)".
- **Bad.** The monarch line in the same pilot, about a dog in butterfly wings. Krish said it made no sense: the joke was not in the picture.
- **Check.** None yet: the drafts and the accounts stay on the machine that runs the desk. A check there should refuse a link and a fourth comment on one account.
- **Judge.** Krish approves each batch, word for word.
- **Last result.** 19 November: the first four he approved were posted and read back. Likes, replies and visits after it were not recorded.
- **Raise it.** Look at the picture at full size before writing, and use one detail nobody in the thread has used ([skill](../.agents/skills/heartside-audience-comments/SKILL.md)).
- **Stop when.** The line would fail under any other post.

### AI-answer pages

- **Bar.** The first two sentences answer a buyer's question better than the page an assistant cites today, and nothing on the page is unproven.
- **Good.** "What can I get my partner from the dog?", live since 21 October ([batch 1](answers/2026-10-21-batch-1.md)).
- **Bad.** Hidden text for crawlers, asked for on 21 October and turned down in [the plan](GEO-AEO.md): search engines remove sites for it.
- **Check.** Blocks the merge: `python -m unittest tests/test_ai_answers.py` holds a brief whose words break the copy rules and more than five notes a week. It does not check that an assistant cites the page.
- **Judge.** The answers engine, which asks the assistants every fortnight. Its reading is live, on Heartside's tile in Control Center.
- **Last result.** Never measured in this repository. Three pages have been live since 21 October and 25 questions wait in `knowledge/aeo-question-bank.json`.
- **Raise it.** Take the question where another site is cited first, and answer it in the first two sentences.
- **Stop when.** heartside.io is the first citation on one assistant.

## The loop

Films and stills: [the production checklist](../.agents/skills/heartside-video-production/SKILL.md) names each step and its skill, and [factory](../factory/README.md) explains each check.
After Krish answers, in the same commit: his exact words go in `factory/floor.json`, and a scored post also goes in `factory/bank/frozen-verdicts.json`. An entry that says code enforces it must name the test that proves it, or the self-test fails.

## Focus on

- The way to an order. 91 of 105 posts had no counted path, and 6 of 5,319 views became a profile visit.
- The judge. At 46% it is no better than a coin toss, and it held F34, F38, F39 and F40.
- Real dogs doing real things, with the parody in the words. F38 drew 4,416 views on TikTok and Instagram on 18 November, the most of any post.
- The opening shot. Average watch time is 2 to 5 seconds.
- Reading results. Nothing in this repository says what the week of 18 November did.

## Avoid

- Polishing pictures round a weak joke. Two scripts scored 9 as words, then 8 and 7 as films, and were shelved (aecefbf).
- Flat labels over a dog lying still. Krish on 18 November: "It's passable. It's not enjoyable."
- Making many at once. Twelve posts were built on 10 November and none reached 9 (0d01156). Batches 11 to 13 filed none (cbe65b0).
- Paying to boost before a paid visit adds to a cart. 478 Facebook visits brought none in the 45 days to 15 November.
- Holding real footage back because the judge says 8. Krish ruled against it on 18 November.

## Misses that became checks

| Date | What got through | What stops it now |
|---|---|---|
| 10 November | F38's labels sat under Instagram's caption, then under TikTok's (0a84cb8, 692fdbd) | `python -m unittest tests/test_creative_ui.py` |
| 10 November | F48 and F49, half stills (floor `every-beat-moves`) | The same file, on the real F48 timeline, since 24 December |
| 17 November | A copy of a live post scored 9 | `python -m unittest tests/test_jokelab.py` |
| 18 November | Our own rule rejected the format that had worked, as a copy of itself (a3d2319) | The same file: a new influencer type passes |
| 16 to 19 December | The shop was locked and the sync stayed green (02e82f7) | `python -m unittest tests/test_heartside_now.py` |
| 22 December | Two humour tests were skipped, so a broken pin could merge (ea0ae04) | `.github/workflows/check.yml` fails when the package is missing |
| 24 December | The judge was never measured on kept records, and its report could not fail | `python -m unittest tests/test_panel.py` |
| 24 December | Four of Krish's rules claimed code that did not exist | `python growth.py --self-test` |
| 20 to 26 December | The shop was paused and the daily run still put asks on Krish's list | `python -m unittest tests/test_pause.py` |
| 18 November | 105 posts scheduled with no lock, review or path check | `python -m unittest tests/test_batch_gate.py`: `growth.py batch check` refuses that file. A person runs it; the go-live step, still switched off, runs it on every batch |
| 24 December | The copy check passed "a person checks every portrait", which is not what happens | `python -m unittest tests/test_claims.py` |
| 5 November to 26 December | Advertising account and pixel numbers sat in a public note | `python growth.py --self-test` |
| 18 November | Captions said "Link in bio" with no tracked or working link | `python -m unittest tests/test_paths.py`: `growth.py batch check` refuses each one until that profile's link is on record |
| 18 November | Food vanished and heads turned wrongly in finished clips | no check yet: a person watches each clip |

## Open

- Reopening the shop. Krish's move: nothing here can sell while it is locked.
- A tracked link in each profile. Krish's move: a few minutes on his phone, no cost.
- Today's judge has not been scored on the 28. The next session he starts, on the plan already paid for.
- F01 was edited on 4 November, the day after its lock (`factory/specs/F01.json`; A1, D15). Krish's move, only if F01 is to go out again: lock the version now in the file.
