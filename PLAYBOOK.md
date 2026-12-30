# The playbook: the organic commerce engine, applied to Heartside

> **Heartside's canon wins over this file.** Rewritten on 26 December 2026 against heartside `dd5b1a8`. Prices, products, dates and claims change: read them from `python3 growth.py sync` on the day, never from here. While the shop is paused, propose nothing from this file (`config/pause.json`).

Source: the two documents Krish gave this engine on 14 October 2026, kept in
`knowledge/` ("The Organic Pet Commerce Engine" and "Organic Pet Commerce
Growth Corpus"). They were written for a generic UK pet-accessories store.
This file is how the engine applies them to Heartside. `knowledge/README.md`
lists every place where Heartside's canon or Krish's rules change them.
How copy and offers are written and reviewed comes from a third source, the
Copywriting, Offers and Demand Corpus (19 October 2026), applied in
`knowledge/COPY-DOCTRINE.md`.

**Order of authority, highest first:**
1. The heartside repository's canon, as `python3 growth.py sync` reads it
   today.
2. Krish's words in `CHANGES.md`.
3. This playbook.
4. `knowledge/COPY-DOCTRINE.md`, for how copy and offers are drafted and
   reviewed.
5. The documents in `knowledge/`.

If this file disagrees with heartside's canon, the canon wins. Say so in the
pack's headline so the playbook gets fixed.

## The goal

Krish, 14 October 2026: "solely focused on getting this business to 10k a
month with minimal paid CAC", and "how it can become a dominant force in what
it does globally".

- **The number** is in `docs/NORTH_STAR.md`, with its weekly steps: net sales
  from organic posts over the trailing four weeks. Shopify is the ledger.
  Platform numbers explain attention. They never stand in for orders.
- **Sales come from occasions and evergreen search** (see "The calendar"),
  then from everywhere else (see "Becoming the category leader").
- **Minimal paid.** Agents never spend. A boost is proposed one post at a
  time, at most $20 a day, with that post's organic results as proof
  (`docs/PAID-BOOSTS.md`). Paid sales never count toward the number.

## The one idea

**"Your dog loves you too."** A dog gets the person it loves a gift. The buyer
adds one photo, picks a look and a feel, and answers a few taps about the dog.
The painter paints that dog onto a mug, a blanket or a portrait, and the buyer
sees it before paying. No words are printed on any gift: a short note in the
dog's own voice, signed "Love, [dog]" with a paw, comes in the box and on a
free digital card. The note comes from the buyer's own answers, which is what
nobody else in the category can show. Every piece of content shows that idea.
Every link goes to the gift it shows.

"This year, the dog's buying." is the Christmas line. Use it in season only.

The documents' operating principle, made Heartside's:

> One idea. One Reel a day that a person would send to someone. Native
> editions for each platform. Every link tracked to an order. Every winner
> multiplied within 24 hours. Every leak in the store reported within 24
> hours.

## The equation

    net sales = qualified sessions x store conversion x average order value

**This is arithmetic, not a forecast.** The baskets are heartside's prices as
its sell sheet read them on 21 December 2026, and the conversion rates are
assumptions. The Sunday forecast uses real readings (`engine/forecast.py`).

| Basket | Order value | Orders for $10,000 | Visits at 1.5 in 100 buying | Visits at 2.5 in 100 |
|---|---|---|---|---|
| Mug | $45 | 223 | 14,867 | 8,920 |
| Portrait, unframed | $59 | 170 | 11,334 | 6,800 |
| Portrait, framed | $119 | 85 | 5,667 | 3,400 |
| Blanket | $129 | 78 | 5,200 | 3,120 |

What follows from it:
- **The order value matters as much as reach.** One blanket order brings what
  nearly three mug orders do. The bundle saving (two gifts, or three or more)
  is permanent and applies by itself; report how often it is used.
- **Judge by contribution, not revenue.** Heartside prices for the most total
  profit with at least a 30% net margin after every cost
  (its `docs/ECONOMICS.md`). Read product costs there, never from here.

## Where the documents meet Heartside

"The 12 Oct plan" is the social plan Krish approved on 12 Oct 2026. It was
section 6 of heartside's `docs/POSITIONING.md` until that file was rewritten
on 21 Oct; heartside's git history keeps the wording.

| The documents assume | Heartside is | So the engine |
|---|---|---|
| UK first, UK spelling | US buyers only; Krish posts from London (the 12 Oct plan) | Writes US English. Never targets the UK unless Krish opens it (see "Becoming the category leader") |
| A personalized collar, one hero product | Three gifts painted from one photo: the mug, the portrait and the blanket | Treats "a gift from your dog" as the hero. The blanket, the portrait and bundles lead the posts that sell (Krish, 13 Nov) |
| Film the making, engraving and packing | Printful prints and ships; nobody at Heartside touches the product | Proof comes from the photo becoming the painting on a phone, and the store's own product pictures. Claims about physical quality wait until the sample order is inspected |
| Real pets and real customers on camera | AI may make dogs and rooms, never the product, never "customers". Heartside's nine homepage quotes may be used word for word as published and no other way. AI people only with Krish's two yeses, never as customers, with no AI label (AGENTS.md rule 4, Krish 15 Nov) | Shows real people only through disclosed creators or permissioned buyers |
| Three master videos a day on five platforms | At most five posts a day on each platform, only from concepts Krish approved | Adds more of a format only when the report shows a winner worth multiplying |
| TikTok is the fastest test bed | TikTok shows a London account's posts mostly to the UK (the 12 Oct plan) | Puts Meta first; TikTok gets copies with low expectations |
| Paid creator seeding is out of a zero-spend plan | 20 gifted US creators are approved (the 12 Oct plan) | The job is off the schedule until Krish restarts it. When it runs, it shortlists and drafts each note; Krish approves every gift and sends every message |
| Memorial products as a separate lane | Not offered, and no sad-dog content (AGENTS.md rule 5) | Never makes memorial or grief content (the checker refuses it) |
| Cats and dogs | Dogs | Dogs only |
| Personalization error control | The buyer sees the painting on the gift and confirms it is their dog before it goes in the cart. A misprinted, damaged or wrong gift is refunded in full or remade free, within 30 days of delivery and with a photo | Uses these two as proof. Never says a person checks every order: heartside's sell sheet of 24 December says that is not what happens, and `growth.py check` refuses it |

## The seven parts and the job that runs each

| Part | What it means here | Job |
|---|---|---|
| 1. Demand and the buyer's words | Search demand (Pinterest, TikTok search, Google suggestions), the comments on Heartside's own posts, never anything a buyer typed in the shop | `radar` (off the schedule) |
| 2. The offer | The gift, the permanent bundle saving, the Artist's touch, free US shipping, and an order-by date only once Krish has confirmed it. Never discounts that make tests unreadable, never false scarcity | `report` proposes; Krish decides; `conversion` drafts the store copy |
| 3. Creative | One concept a day: hook, beat sheet, shot list, on-screen text, captions and native editions for each platform | `daily` (off the schedule) |
| 4. The store is part of the engine | The journey on a phone, trust, the order-by date, tracking, Google and Pinterest listings, email capture and recovery | `conversion` (off the schedule) |
| 5. Borrowed reach | The 20 gifted US creators, and later collaborators | `partners` (off the schedule) |
| 6. The loops | The free digital card, "Comment your dog's name", the gift recipient becoming the next buyer | `daily` adds the prompts; `conversion` drafts the settings and copy |
| 7. Measurement and decisions | Daily numbers from the places themselves; a weekly scale, iterate, hold or kill decision | `numbers` (daily), `report` (Sunday) |

## Each channel's job

| Channel | Job | What the engine drafts | Where the link goes |
|---|---|---|---|
| Instagram | Sends and trust. Sends per reach decides a test | The Reel caption with the search phrase in the first line, a 3-to-6-word cover, a Story sequence (question poll, the photo becoming the painting on a phone, link sticker), a weekly carousel | Bio link and Story link sticker, tracked. Never "Link in bio" while `config/profile-links.json` has no date for that channel |
| Facebook | The gift buyer aged 30 to 49 (the 12 Oct plan: Facebook reaches 80 in 100 US adults that age) | A native Reel caption, a weekly photo post, replies to comments | The Page's button and post links, tracked |
| TikTok | Copies, low expectations, until audience country says otherwise | Caption with the search phrase first, 2 to 5 specific hashtags, an on-screen hook of 3 to 7 words | Bio says heartside.io; a clickable link comes at 1,000 followers |
| Pinterest | Gift planning and catalog search; slower but lasting | Pins from each Reel's stills: product pins, gift-idea pins and seasonal pins. Each pin changes the picture, the promise and the search intent | Each pin links to the most specific page, tracked |
| Google free listings | Buyers already searching | Merchant Center fixes: titles in buyers' words, the custom-product setting, shipping and returns matching the store | Product pages (the feed carries its own tracking) |
| YouTube Shorts | Lasting video search | A searchable title per Short, once Krish adds the channel | Description link, tracked |
| Email | The deadline push (the 12 Oct plan) | The sign-up offer, welcome, browse, cart and checkout recovery, and a push before each occasion | Tracked links |
| Reddit | Listening only | Nothing to post. The radar reads what dog owners say about gifts | None |

Installing an app (Google and YouTube, Pinterest, Shopify Forms) needs
Krish's yes. The engine drafts the steps. It never installs.

## The content system

**The editorial brief (internal, not copy).** The account is about the bond
between a dog and the person it loves most: waiting at the door, the side of
the bed, the morning walk, the couch. It should be worth watching even for
someone who never buys. Business headlines stay plain, warm and true.
The lead line is "Your dog loves you too."

**What the buyer is asked is the content.** Each question is a comment prompt
and a series, asked on the post and never by quoting a buyer's own answer:

| What the shop asks | Series and comment prompt |
|---|---|
| A photo of the dog | "Comment your dog's name" |
| Who the gift is for | "Send this to the person your dog loves most" |
| The feel, from sentimental to roast | "Would your dog write a love letter or a complaint?" |
| Where the dog rules the house | "Whose side of the bed is it now?" |
| What the dog does | "What does your dog do when you come home?" |

**Pillars** (the documents' mix, judged by evidence after the first week):

| Pillar | Share | Here |
|---|---|---|
| Emotion and identity | 30 in 100 | The reveal, the note in the box, "my dog got me a gift" |
| Entertainment | 20 in 100 | The dog's own view of the household (`docs/HUMOUR.md`), dog habits every owner knows |
| Utility and search | 20 in 100 | Gift guides by person (partner, mom, dad), "what to get the person who has everything" |
| Proof and process | 20 in 100 | One photo becoming a painting on a real phone, the same dog on three gifts, the buyer seeing it before paying, a wrong gift refunded or remade |
| Offer | 10 in 100 | The gift range, the bundle saving, free US shipping |

**The formats bank** (recurring shows; the joke lab writes the words):
1. "My dog got me a gift": a partner unwraps the gift and reads the note aloud.
2. The photo to the painting: one phone photo becomes the painted dog, ending on the real gift.
3. "Which gift would your dog pick?": the three gifts, with the dog's reasons.
4. "What does your dog do when you come home?": comment answers become the next video.
5. The same dog, three gifts.
6. The note: the box opens and the dog's note is read.
7. The roast: the dog teases the person it loves, warm first and funny second.
8. For the person who signs the dog's name on the card.
9. The gift for the person who says they want nothing.
10. One question answered: shipping, timing, "what if the photo is bad", "what if I don't know what to write".
11. You see your dog painted before you pay.
12. Creators: a partner opens a gift from their dog (disclosed).
13. Gift guides by person: partner, mom, dad, a friend.
14. "Comment your dog's name": a reply in a dog's voice (drafted, Krish posts).

**Hooks** (US spelling, nothing invented; the first frame works muted):
- "Your dog loves you too."
- "Your dog would get you something if it could."
- "For the person whose camera roll is mostly dog."
- "Send this to the person your dog loves most."
- "The gift for someone who says they need nothing."
- "Whose side of the bed is it now?"
- "What does your dog do when you come home?"
- "One photo. See your dog painted before you pay."
- "This year, the dog's buying." (Christmas only)

Never: "written by your dog", words shown on a gift, a line saying a person
checks every order, invented reactions, reviews, counts or scarcity.

**Copy doctrine.** Before drafting, name the surface's awareness level and
pick the lead type that fits it (`knowledge/COPY-DOCTRINE.md`, sections 1 and
9): cold Reels open with a Story or Proclamation, search with a Promise or
Problem-Solution, followers and the store with the offer. Before `check`, run
edit passes A to E and score the rubric there; put `Rubric: total/48,
weakest link: <link>` as a note line in the brief. Every test is logged in
its test record shape (section 8).

**Calls to action** (one per post, matched to the viewer):

| Intent | Call to action |
|---|---|
| Comment | "Comment your dog's name." |
| Send | "Send this to the person your dog loves most." |
| Save | "Save this for their birthday." |
| Visit | "See your dog painted, free, before you buy." |
| Buy | "Find yours at heartside.io." |
| Proof | "You see the painting before you pay." |

**Script templates** (adapted from the documents):

*Reveal.* 0:00 a wrapped box in hands, on-screen "Your dog loves you too."
0:02 the mug comes out. 0:04 the painting, close up. 0:07 the note from the
box: "I hear your car long before anyone else." 0:10 "Love, Kuku" and the paw
on the note. 0:11 the dog. Call to action: "Send this to the person your dog
loves most."

*The photo to the painting.* 0:00 an ordinary phone photo of a dog. 0:02 it
goes in on a phone screen. 0:04 the look and the feel are tapped. 0:06 the
painting appears. 0:08 the real gift, from the store's own picture. Call to
action: "See your dog painted, free, before you buy."

*The objection.* 0:00 on-screen question: "What if I don't know what to
write?" 0:02 the taps about the dog. 0:06 the note appears. 0:09 "You see the
painting before you pay." Call to action: "Find yours at heartside.io."

**Production truth.** The product on screen is always the real design: the
live store's own pictures, unaltered (AGENTS.md rule 4). AI may make
rooms and dogs, never the product, and never "customers" holding or
reviewing it. AI people only under rule 4: Krish's yes before and on the
finished asset, never as customers, and no AI label. Biscuit, the first host,
is retired; no picture of Buddy is used until heartside approves one.
Higgsfield credits are Krish's. Within this engine's share of a prepaid pool, as the
Control Center directive's `credits` block states it, generation needs no per-batch
yes (Ruling, Krish, 2026-10-29; `docs/CONTROL-CENTER-BRIEF.md`, "Prepaid credits");
beyond that share, any generation that spends them needs his yes.

## Measurement

**Shopify is the revenue ledger.** Platform analytics explain attention.
They never overrule orders.

**Creative ids.** Every draft that leads somewhere gets one:

    {PLATFORM}_{PILLAR}_{FORMAT}_C{concept}_H{hook}_V{version}_{YYYYMMDD}
    e.g. IG_EMO_REEL_C03_H07_V2_20261019

- **Platform:** IG, FB, TT, YT, PIN, GG (Google), EM (email), WEB, CR (creator).
- **Pillar:** EMO, ENT, UTIL, PROOF, OFFER.
- **Format:** REEL, STORY, POST, CAROUSEL, PIN, SHORT, VIDEO, LIVE, REPLY, BIO, LISTING, ARTICLE, EMAIL, NOTE.

Concept numbers run on through the whole engine. C900 to C999 are reserved: C900 is
a profile's own link, and C910 to C913 are the gift codes (`engine/codes.py`). The same concept keeps its
number across platforms.

**Every tracked link.** Build it with `python3 growth.py link <url>
<creative_id>`:

    ?utm_source=<platform>&utm_medium=<organic_video|organic_social|organic_search|product_listing|email>
     &utm_campaign=hs_growth_<YYYYMM>&utm_content=<creative_id>

Shopify's marketing reports group sessions, orders and sales by these tags.
The checker refuses an untracked heartside.io link.

**The creative record** is now `local/engine.sqlite3`, kept across runs on
the same machine with portable backups (`docs/ENGINE.md`). The old
`local/creatives.csv`, if present, is legacy history. Record: creative_id, concept, pillar, format,
hook, promise, proof, call to action, search phrase, source assets, rights,
landing url, approval (posted or skipped), published url, and the 24-hour,
72-hour and 7-day reach, sends, saves, profile visits, link taps, sessions,
add-to-carts and orders, then the learning and the next action.

**What counts, in order:**
1. Contribution margin by creative.
2. Orders per 1,000 reached.
3. Sessions per 1,000 reached.
4. Journeys started and finished, and gifts added to the cart.
5. Sends per reach (the judge for the A/B test), then saves.
6. Profile visits and link taps per 1,000 reached.
7. Watch time and completion.
8. Likes and follows.

A video with 5,000 views and five orders beats one with 500,000 views and none.

**Funnel diagnosis** (the documents' table, on Heartside's journey). Name
the weakest link in the persuasion chain for each row before proposing a fix
(`knowledge/COPY-DOCTRINE.md`, section 7):

| What the numbers show | Likely cause | Next test |
|---|---|---|
| Low reach, good orders per reach | The hook or packaging | Ten new openings on the same body |
| High reach, few profile visits or link taps | Entertaining but no reason to act | Show the gift and the painting sooner |
| Link taps but few journeys started | The landing page or the in-app browser | Check the gift's social page inside Instagram's browser; one clear button to the photo |
| Journeys started but few finished | A step that stalls | Find the step in the events; report it to a heartside build session |
| Finishes but few carts | The gift choice, the price or trust | Clearer gift choice, the refund or remake promise in the policy's own words |
| Carts but few orders | Shipping surprise, checkout or trust | A mobile test order; check every cost shows before checkout |
| Orders with a small basket | The offer of a second gift in the cart | Report how often the bundle is used; propose a copy test |
| Orders waiting to print | An order held for a person: an Artist's touch, an unknown line or an address that cannot be used | Count them; tell Krish before a promise is missed |

**Decisions.** Each creative gets one call at 24 and 72 hours, measured
against the platform's own rolling 14-day median: SCALE, ITERATE, HOLD or KILL.
- **A winner:** brings orders at a margin worth having, or brings sessions
  per 1,000 reached at least one and a half times that median, with enough
  views to trust.
- **Scale within 24 hours:** keep the original as it is and write its
  mechanism in one sentence. Make five new hooks, three audience or occasion
  versions (partner, mom, dad), a carousel, a Pin and a proof block for the
  store page.
- **Kill:** a concept after three clearly different hooks fail to move the
  signal it was meant to move, unless it brings search traffic or answers a
  real question.
- **The mix:** 70 in 100 drafts on what has worked, 20 on close variations,
  10 on new formats. Before the first week ends, "what has worked" means
  this account's own first week, not internet advice.
- **Test one thing at a time:** the same body with three hooks, the same
  video with two calls to action, the same concept for a partner and for a
  mom.

## Readiness gates

The documents say not to start the sprint until eight gates pass. The
`conversion` job checks the ones it can see and reports the rest. While the
gifts are not on sale (`python3 growth.py store`), packs carry no "buy" call
to action.

| Gate | Passes when | Who |
|---|---|---|
| Product | A stranger understands "a gift from your dog" in three seconds | The engine tests hooks; Krish judges |
| Margin | Contribution is known for every gift and basket (heartside `docs/ECONOMICS.md`) | Krish re-reads Printful costs before any paid spend |
| Fulfillment | Orders reach Printful and ship, and any held for a person are seen the same day | heartside |
| Delivery | An order-by date is confirmed per product in Printful before it is said | Krish; the engine reads it, never invents it |
| Personalization | The photo, the painting, the note and the cart work on a phone inside Instagram and Facebook | heartside build sessions |
| Trust | Real images, policies, krish@heartside.io, free US shipping and the refund or remake promise, all visible and true | `conversion` reports gaps |
| Tracking | A test order keeps its utm tags from the link to the order | Krish places the order; `conversion` reads the result |
| Rights | Every clip, image, voice and music track can be used; creator and buyer content has recorded permission | The engine flags; Krish keeps the permissions, outside this repository |

## The calendar (US)

Order-by dates come only from Printful's current production and shipping
times, confirmed by Krish. Never print one that isn't confirmed.

| Occasion | Date | Content starts | Push |
|---|---|---|---|
| Valentine's Day | Sun 14 Feb 2027 | Early January | The partner gift |
| Mother's Day | Sun 9 May 2027 | Late March | For the mom whose dog follows her everywhere ("dog mom" is fine in the US) |
| Father's Day | Sun 20 Jun 2027 | Early May | Dad and the dog |
| The dog's birthday, gotcha day, a new dog | Any day | Always on | Pinterest and search |
| Christmas | 25 Dec 2027; the 2026 order-by date has passed | September | Thanksgiving, Black Friday, Cyber Monday, then the final week before the confirmed order-by date |
| Memorial | Not offered | Never | Never |

## Becoming the category leader

Krish asked for "a dominant force in what it does globally". In measurable
terms, being the leader means four things:
1. **Owning the phrase.** When someone searches or asks an AI assistant for
   "a gift from the dog", Heartside is the answer: Google, Pinterest, TikTok
   search and AI answers. answers-engine asks the assistants for Heartside
   (`docs/GEO-AEO.md`).
2. **Owning the season.** Heartside's share of US dog-gift buying around
   Christmas, Valentine's Day, Mother's Day and Father's Day.
3. **Repeat occasions.** A buyer who gave a mug once comes back for
   Mother's Day. Repeat customers are tracked from the first order.
4. **More markets,** once the US works.

**Stages, each with a gate:**

| Stage | When | Gate to move on |
|---|---|---|
| 1. Prove one repeatable content-to-order path in the US | From the day the shop reopens | At least one creative family brings orders again and again, attributed in Shopify |
| 2. The $10,000 month, a milestone, from occasions and evergreen search | After stage 1 | Two calendar months at $10,000 with positive contribution |
| 3. New markets | After stage 2 | Evidence of demand from outside the US (Instagram's audience by country, buyers asking for shipping, search demand), and Printful printing locally in that market. Printful has a facility in Birmingham for the UK (the 12 Oct plan); check any other market in Printful before proposing it. **Changing markets is Krish's decision** |

**The moat to test: the share loop.** If each order brings visitors who also
order (through the digital card, the recipient and sends), growth compounds
without spend. That is the metric worth owning: new sessions per order that
come from shares. Today the card has no counted path
back to the shop; section 3 of `docs/briefs/2026-12-26-shop-follow-through.md` asks for one.

## The assumption ledger

| Belief | Confidence | Evidence | What changes it |
|---|---|---|---|
| Instagram and Facebook reach US viewers from a London account | Medium | the 12 Oct plan | After 10 Reels, Instagram's top audience country. If the UK is more than half, the report puts the choice to Krish |
| Gifted creators post | Low | the 12 Oct plan: surveys say under half do | Pass mark: 8 of 20 post within two weeks of delivery |
| The journey converts inside the Instagram app | Unknown | No order from a stranger is on record; heartside counts one paid order so far (its sell sheet, 24 December) | Journeys started to carts over the first 200 starts |
| A bundle saving lifts the basket | Unknown | heartside's bundle economics | How often it is used over the first 30 orders |
| Visitors from posts will add to a cart | Low | 478 Facebook visits brought none in the 45 days to 15 November | The first 300 counted visits after the shop reopens |

The Sunday report updates this table with what the week showed.

## What the engine never does

AGENTS.md has the full rules. In short: it never posts, sends, comments,
likes, follows, DMs, orders, confirms a Printful order, installs an app,
changes a setting or spends. It never invents a number, a review, a date or
a reaction. It never puts a customer's details in this public repository.
It never changes the heartside repository or the store. Fixes go to Krish as
drafts for a heartside build session.
