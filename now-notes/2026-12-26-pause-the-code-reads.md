Status: The daily report now reads the pause from `config/pause.json`: it says the pause first, proposes only the reopening step and holds every other ask. Steps 9 to 16 of `docs/GET-GOING.md` are the readiness work Krish asked for on 26 December, built behind the pause.
Next: Once the site reopens by Krish's explicit decision, manually dispatch sync and verify a successful live catalog read, then restore the hourly schedule (`17 * * * *`). Preserve the other existing reopening checks.
North Star check (2026-12-26): holds.
Changed: The shop has been paused since 20 December, but no code read the pause, so the daily run still asked Krish for work that cannot sell.
