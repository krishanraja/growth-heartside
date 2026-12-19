# 2026-12-19 false-green sweep of the scheduled jobs

Status: The Heartside storefront has been behind its password since 2026-12-16 (between 06:36Z and 18:00Z): heartside's Storefront guard logs 13 of 13 checks broken, every page landing on /password, and the product reads answer HTTP 401. Every engine.yml and sync.yml run since then was green while all four canonical gifts read "public catalog could not be checked", so nothing could be offered for sale and nothing said so. Fixed on branch claude/false-green-sweep: `growth.py sync` now prints its notes (as GitHub warnings), `--strict` exits 3 when the store does not answer, sync.yml uses it, and the Control Center purchase hold names the cause. engine.yml and control-center.yml do produce output (sync and numbers jobs complete, the directive report is delivered with readback "match", status held).

Next: Krish confirms whether the storefront password is meant to be on six days before Christmas and, if not, turns it off in Shopify admin; done when heartside's Storefront guard reports all clear and the next sync.yml run is green.

North Star check (2026-12-19): holds. Recalibration not proposed; organic sales cannot move while the store is locked, which this note and the now-red sync make visible.
