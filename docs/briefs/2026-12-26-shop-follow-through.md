# After the first visit: cart emails, reviews, sharing, a second gift, and proof the till works

A brief for the session that builds the shop (`krishanraja/heartside`). Written on 26 December 2026 against that
repository's canon at `dd5b1a8`. Its own `NOW.md` and open pull requests could not be read that day, so **read them
first: where they or the canon disagree with this page, they win.**

**The shop is paused** ("Heartside site is paused till further notice", Krish, 20 December 2026). Everything here is
built switched off. Nothing is sent, installed, published or switched on. Krish installs any app and turns each part on.

**What it moves:** the North Star number. A visitor from a post who leaves a cart, or a buyer whose gift is loved, is
the cheapest next order there is, and today neither is followed up or counted.

Two things already have a brief and are not repeated here: the profile-link page and the thank-you survey
(`docs/briefs/2026-11-10-codes-biolink-survey.md`, sections 2 to 4).

## Before any of it goes on: one untrue sentence

heartside's sell sheet says, since 24 December, that nobody looks at an ordinary order before it prints, while the
shop's pages, `llms.txt`, the help chat and the published answers still say a person checks every order. Krish decides
before the shop reopens: put a person back, or change the words. No email or page below makes that claim. This
engine's copy check refuses it.

## Rules for all five parts

- **Words.** Each line below that starts with `Copy:` or `Headline:` has passed `python3 growth.py check`'s rules
  (`tests/test_shop_brief.py`). Change a line, and run the check again. No exclamation marks, no countdown, no "only a few left".
- **No discount.** The $45 mug is already below the 30% profit floor in every case heartside modeled on 27 October.
  The two-gift and three-gift savings apply by themselves and are the only saving any line may mention.
- **Prices and dates** come from the live shop when the email is built, never from this page. No delivery date is
  promised.
- **Privacy.** Names, emails, photos, paintings and typed answers stay in the shop. This repository is public and gets counts only.
- **Permission.** Marketing email goes only to someone who agreed to it, with a working unsubscribe link and a postal
  address. An order's own emails (confirmation, tracking) stay free of selling.

## 1. Emails to someone who left a cart

**Build:** two emails, off. The first about an hour after the cart is left, the second a day later. Never a third.
Both stop the moment an order is placed. Show the buyer's own painting, as the order emails already do. If the painting
cannot be loaded, send no picture: never another dog's.

First email:

Headline: Your dog's painting is still here.
Copy: You were partway through a gift from your dog. The painting is saved, and so is the note.
Copy: Standard shipping is free to US addresses.
Copy: Pick up where you left off.

Second email:

Headline: Your dog loves you too.
Copy: The gift you started is still in your cart. The note from your dog comes in the box.
Copy: Write to krish@heartside.io with any question and a person will answer.

**Check before showing Krish:** that a saved painting really is still there after a day. If it is not, the first
headline is untrue and has to change.

**Links:** `utm_source=cart_email&utm_medium=email`, with no `hs_growth_` campaign and no creative id. An order's first
visit keeps the post that brought the buyer, so the post is still credited.

**Done when:** a test cart on the unpublished set-up gets exactly the two emails, a finished order gets none, and an
address with no permission gets none.

## 2. Reviews

**Today:** the homepage carries nine quotes Krish chose, from people he confirmed are real and agreed to be quoted.
They stay word for word, with no stars and no count.

**Build:** one request, off, a week after the parcel is marked delivered. If delivery is unknown, nothing is sent.
Ask every buyer in the same words. No reward for a review. Never ask only the happy ones, and never hide a poor review
for being poor: the FTC's 2024 rule covers both. A photo is used outside the shop only with that person's written yes,
kept by Krish.

Headline: How did the gift land?
Copy: You sent someone a gift from their dog. We would like to know how it went, good or bad.
Copy: If anything arrived misprinted, damaged or wrong, reply within 30 days of delivery with a photo. We refund in full, shipping included, or remake it free.

**Who decides:** which review app, if any. Installing one is Krish's. Until he picks, replies to the email are enough.

**Done when:** a test order gets one request after its delivery mark and none before it.

## 3. Sharing, from the free digital card

The person who receives the gift has a dog and friends with dogs. Every gift already comes with a free digital card, and
nothing on it leads back to the shop in a way that can be counted.

**Build:** one quiet line under the card, linking to the homepage. No reward, no code, no "refer a friend" scheme:
each would cost profit and need its own sums and Krish's yes.

Copy: Made at heartside.io from one photo of the dog.

**Link:** `utm_source=heartside_card&utm_medium=referral`. **Do not use an `hs_growth_` campaign or a creative id.** A
card is not a post, and either would credit its orders to one.

**Count:** visits and orders with that source, each week. New visits for each order is the figure to watch
(`PLAYBOOK.md`, "The moat to test").

**Done when:** a visit from a test card shows that source in Shopify, and the card itself shows no name, photo or
answer in its web address.

## 4. A second gift, or the Artist's touch

The cart drawer already offers one more gift with the real saving (Krish, 5 November), and the Artist's touch sits on
the product page. **So this adds no new offer.** It asks for two things:

- **Counts, each week:** orders with one gift, two gifts, three or more, and with the Artist's touch. Nobody can say
  today whether either offer is used.
- **One check of the sums.** heartside's own model has two mugs at 15% off falling below the 30% floor. If the counts
  show two mugs is what people buy, that goes to Krish as a pricing question. Nobody changes a price or a saving here.

If the drawer's words are ever rewritten, start from this line:

Copy: The same dog on a second gift. Two gifts save 15%, three or more save 20%.

## 5. Proof the till works, and the counts this engine is blind to

This comes first in usefulness. Payments have been switched off for tests before, and no reading on record here shows a
real card going through since the 28 October test orders.

**5a. The till.** One small file, written by the shop's session and holding nothing about a buyer:

```json
{"schema": "till-readback/1", "observed_at": "2027-01-04T15:00:00+00:00",
 "accepting_payments": true, "test_mode": false, "paid_checkouts_7d": 0}
```

Leave out a field that could not be read. Left out means unknown, and `0` means somebody looked and saw none.

**5b. Visits and carts.** The report this engine already imports with `python3 growth.py metrics import <file>`:

```json
{"platform": "shopify", "scope": "store", "currency": "USD", "source": "shop-session-readback",
 "observed_at": "2027-01-04T15:00:00+00:00",
 "period": {"start": "2026-12-28", "end": "2027-01-04", "timezone": "America/New_York"},
 "values": {"sessions": 0, "sessions_with_cart_additions": 0,
            "sessions_that_reached_checkout": 0, "sessions_that_completed_checkout": 0}}
```

The end day is not included. The zeros show the shape and are not readings. Any other field is refused, which is what keeps a buyer's details out.

**Why a file:** this engine's own Shopify key may read orders and nothing else, and refuses to run with more. Widening
it is a permission change, and Krish's.

**Done when:** both files import here, and the weekly report names the cart step with a number instead of "blind".

## What waits on Krish

1. Whether a person goes back in front of the printer, or the words change.
2. Which app sends the cart emails and the review request, if the shop's built-in emails cannot, and installing it.
3. Switching each part on, one at a time, once the shop is open again.

None of these is filed as an ask today. They matter only when the shop reopens, and the pause stays until he ends it.
