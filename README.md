# growth-heartside

**Paused: "Heartside site is paused till further notice" (Krish, 2026-12-20).** The store
is behind its password, so nothing here can earn until Krish reopens it. Propose no post, campaign or spend
before then. [NOW.md](NOW.md) holds today's reading and the one step that reopens the work.

The organic acquisition engine for [Heartside](https://heartside.io), gifts from
your dog. It exists to move one number: **Heartside net sales from organic posts over the trailing four weeks,
with $0 of paid ads behind them**. The target and the deadline are in [docs/NORTH_STAR.md](docs/NORTH_STAR.md).
Every daily report to Control Center carries it as `organic_net_sales_usd`. The day the pause ends, the first
job is the first order from an organic post, and work that does not bring one waits.

The operating goal beside it: **$10,000 of Shopify net sales in a calendar month**, with low
paid acquisition cost. This is an operating target, not a revenue guarantee or
an unconfirmed Christmas delivery promise.

The engine syncs real product truth, produces native marketing media, packages
reviewable drafts, keeps creative/evidence history and makes conservative
experiment recommendations. It never publishes social posts, sends outreach,
places gifts, confirms printing, changes the store or schedules paid AI requests.

## Where everything is

Read these first, in this order: [NOW.md](NOW.md) for today, [the North Star](docs/NORTH_STAR.md),
[AGENTS.md](AGENTS.md) for the rules, then [A1](docs/plans/A1.md), the one plan.
Before you make or judge a post, read [the quality manual](docs/QUALITY_MANUAL.md): each part, the bar for it,
what checks it and where it stands.

| For | Read |
|---|---|
| Making a film or a still | [Video production skill](.agents/skills/heartside-video-production/SKILL.md) (it names the other video skills), [humour](docs/HUMOUR.md), [factory](factory/README.md), [motion templates](factory/hyperframes/README.md), [creative inside the platform](docs/CREATIVE-UI.md) |
| Codex and generators | [Codex lane](codex/README.md), [card state](codex/INDEX.md), [providers and provenance](docs/PROVIDERS.md), [voice licences](docs/VOICE-LICENSES.md), [prepaid credits session](docs/CREDITS-SESSION.md) |
| Writing copy | [Copy doctrine](knowledge/COPY-DOCTRINE.md), [playbook](PLAYBOOK.md), [reference corpus](knowledge/README.md) |
| Krish's yes, filing and publishing | [Review board](docs/REVIEW-BOARD.md), [publishing checklist](docs/PUBLISHING.md), [Drive map](docs/DRIVE-MAP.md), [current library](library/CURRENT.md), [boost library and naming](docs/BOOST-LIBRARY.md), [brand assets](docs/brand/README.md) |
| Channels and money | [Channel tasks](docs/CHANNEL-TASKS.md), [comments on other accounts](.agents/skills/heartside-audience-comments/SKILL.md), [order loop](LOOP.md), [strategy](STRATEGY.md), [Instagram conversion](docs/strategy/2026-11-19-ig-conversion.md), [paid boosts](docs/PAID-BOOSTS.md), [creators](docs/CREATORS.md), [AI answers and search](docs/GEO-AEO.md) |
| Running the engine | [Runbook and limits](docs/ENGINE.md), [Control Center brief](docs/CONTROL-CENTER-BRIEF.md) and [protocol](docs/control-center/ENGINE-PROTOCOL.md), [get going](docs/GET-GOING.md), [browser boundary](BROWSER.md), [failure register](docs/REGISTER.md), job prompts in `jobs/`, [harness context](docs/HARNESS_CONTEXT.md) |
| Heartside's own state | [Its NOW.md](https://github.com/krishanraja/heartside/blob/main/NOW.md), read live with `python3 growth.py now` |

Records, kept as they were written: [CHANGES.md](CHANGES.md), `docs/history/`, `docs/audits/`, `docs/briefs/`, `docs/boost/`,
`docs/social/`, [the 17 October handoff](docs/HANDOFF.md) and [the November schedule](docs/SCHEDULE.md).

## Produce and review

```sh
# Use Python 3.12 for the full media runtime.
python3 -m pip install -r requirements-media.txt
# Install FFmpeg and ffprobe through your system package manager.
python3 growth.py sync
python3 growth.py readiness
python3 growth.py render campaigns/waits-at-the-door.json
```

Use the printed draft path with `growth.py check`, then `growth.py bundle` to
create a review ZIP. Unzip and open `review.html` for native videos, cover,
carousel, Stories, Pins, captions, subtitles and source/revision evidence.
`growth.py post` stores an internal pack; it does not publish a social post.
Every revision needs human review. Purchase claims stay gated to the actual
public gift range. The first campaigns are price-free audience materials.

## Scheduled operation

[Heartside draft engine](https://github.com/krishanraja/growth-heartside/actions/workflows/engine.yml)
checks these four scheduled jobs every 15 minutes on GitHub Actions (the day pack, radar, creators and store jobs are off the schedule since 14 Nov, Krish's ruling, and run only when named):

| Job | Due in America/New_York |
|---|---|
| Sync | Daily 05:45 |
| Numbers | Daily 06:00 |
| Answers library | Wednesday 07:30 |
| Weekly report | Sunday 07:00 |

IANA timezone conversion handles daylight saving. GitHub may run late. Completed
jobs are idempotent; failures remain retryable, and a failed job keeps the
engine's own reason in the run summary and in the next Control Center report's
holds. Checkpoints restore verified
state between machines and runs. The separate product sync reads heartside and fails when its rules
change or the store does not answer; it commits nothing. Its hourly schedule is off while the store is
paused, so it runs only by hand. Heartside's
status is read live from its own `NOW.md` (`python3 growth.py now`), never
copied here.

The fallback uses reusable approved assets, imported aggregate observations and
public-source research. It has no signed-in social browser or inherited private
Shopify connector. It does not pretend that missing analytics, creator evidence
or paid provider access is available. Connected Codex/Cowork authoring sessions
can follow the richer `jobs/` prompts and use their own connected AI tools.

Download `heartside-review` from the latest successful engine run to inspect the
current bundle. Download `heartside-state` to restore the whole hot workspace.
Read the runbook for retention, privacy, recovery and exact commands. No customer
data, named creator lists or credentials belong in public-repository artifacts.

## Repository boundaries

Product and fulfillment recommendations live in the separate heartside handoff.
This build makes no further changes there. Nothing here edits, merges, migrates or
deploys Control Center. Progress reaches it through the growth engine protocol:
the [Control Center directive](https://github.com/krishanraja/growth-heartside/actions/workflows/control-center.yml)
workflow answers its daily dispatch with one report (see the runbook). Pack
delivery stays disabled by default even when `GROWTH_ENGINE_TOKEN` exists, so
central UI work does not block creative production.
