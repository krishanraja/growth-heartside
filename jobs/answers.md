# Job: the Answers library (Wednesday)

**Paused: "Heartside site is paused till further notice" (Krish, 2026-12-20).** Until Krish reopens it, nothing here that posts, sends, sells or spends starts. [NOW.md](../NOW.md) holds the step that reopens the work.

Kind `answers`. `docs/GEO-AEO.md` sections 4 and 6. Time for Krish: about 10 minutes to approve two answers. You draft; you never publish, change the store, or edit the heartside repository.

answers-engine (AEO-Engine until its rename, and AEO below) is the one AI-answers specialist (Ruling, Krish, 2026-11-12). It asks the AI assistants and says where Heartside is not cited first; this job never asks an assistant itself and only writes the answers. Heartside's daily Control Center run asks AEO to track the bank's questions and reads the standing back (`engine/ai_answers.py`).

1. `python3 growth.py sync`. Use the `heartside_sha` it prints. If the canon changed a price, product or promise, set every published answer that mentions it to `refresh` in `knowledge/aeo-question-bank.json`, and draft its update first.
2. Take two questions, AEO's first (`engine/ai_answers.py`):
   - **AEO's win kits first**, once Control Center serves them (`features.ai_answers_detail`, protocol 1.26.0; Ruling, Krish, 2026-11-13: AEO's win kits reach him through each venture's own growth engine).
     - `python3 growth.py cc kits` reads them and keeps them under the gitignored `local/control-center/` (it needs `CONTROL_CENTER_ENGINE_TOKEN`). The daily Control Center run keeps them the same way, on the machine it runs on.
     - **The scheduled Wednesday run** (`engine.yml`) reads the kits itself when the repository variable that step names is `yes` (`docs/plans/A1.md`, D21, answered 14 November). While it is not, its brief says it is held. The kits never ride the checkpoint, which is public. In a session, run `python3 growth.py cc kits` first.
     - `python3 growth.py run --job answers --force` then briefs the top two kits by priority (the highest number first, as answers-engine ranks them), before bank order. Each brief carries the kit's title, its H2s, its capsule rules, the pages to beat (hosts only), its site fixes for a heartside build session, and the tracked link.
     - A new page's `target_url` is always in the Answers blog (step 5): AEO suggests `/answers/<slug>`, which the store cannot serve, so the brief uses `https://heartside.io/blogs/answers/<handle>` with this job's own handle.
     - A kit line the copy check refuses is dropped with a count, never rewritten. A kit for another site only (`off_site_only`) is not an Answers page and is passed over.
     - A kit is a brief, never copy: draft in Heartside's own words, and leave each site fix to a heartside build session.
     - The same run writes two files under the gitignored `local/answers/`, from every saved kit, and the brief names them in one counts-only line (Ruling, Krish, 2026-12-15):
       - `off-site-targets.md`: each third-party page a kit says is cited for a question Heartside loses (`off_site`), once, under its `docs/GEO-AEO.md` section 8 lever: comparison inclusion, listing, gift-guide editor pitch, correction or disclosed forum answer. AEO's `route` picks the lever where Control Center serves it, with its `url` and `why`; an older kit without them falls back to the host and its source type. Route `none` is passed over, counted. It is a target list, and nothing is sent; a forum answer stays Krish's decision.
       - `off-site-notes.md` (Ruling, Krish, 2026-12-15, rule 7): one note per page for the named editor or writer of each gift guide or listicle, comparison page, directory listing or page to correct that has its own address, at most 5 new pages a week (a rebuild in the same week counts none twice; a page noted in an earlier week is never noted again). Each note cites the page and the buyer question, offers nothing and links nothing but the page it cites, and is checked whole by the copy check as an `email` draft or held, never rewritten. The person's name, where AEO serves one, is only on the note's To line in this file; otherwise the To line says to read it from the page today. Each note is also an `email` item in the Answers pack (creative id `EM_UTIL_NOTE_C<question number>_H<n>_V1_<YYYYMMDD>`, concept 0 for a question the bank lacks), without the name. Krish sends each one himself from krish@heartside.io; this engine sends nothing.
       - `heartside-build-brief.md`: every kit's site fix that is heartside's to make, once, grouped as Markdown alternates (`page_markdown_alternate`, `page_markdown_same_words`), llms.txt (`page_in_llms_txt`, `llms_txt_present`) and other gates, for a heartside build session (rule 9: this engine never edits heartside).
       - With no saved kits the files are removed, so last week's list is never read as this week's (the notes ledger, which pages were noted when, stays: it is `local/state/answers-notes-ledger.json`, carried by the recovery checkpoint so a scheduled run never notes last week's pages again).
     - A kit's words never go into a committed file, a commit message or a log.
   - **Then AEO's reading**, in the latest directive's `ai_answers` (`misses_and_moves`, kits first): the questions another site is cited first on, then AEO's moves.
   - Match each question to its entry in `knowledge/aeo-question-bank.json` (add it, status `todo`, when the bank does not have it). Only while AEO has neither kits nor a reading for Heartside, take the two highest-priority questions with status `todo` (or `refresh`) instead.
3. For each, read the public search suggestions for its seed query. They are evidence of how people phrase it, never volumes.
4. Draft each answer to the format in `docs/GEO-AEO.md` section 4:
   - **the question as the title**, in the words people use;
   - **a short answer of 40 to 60 words** that stands alone if quoted;
   - **a body of 400 to 800 words:**
     - concrete options or steps;
     - two to four example lines in the dog's own voice (I is the dog, you is the person), taken from or true to the example notes in heartside's `docs/SELLING.md`;
     - one honest mention of Heartside, linking with `python3 growth.py link https://heartside.io/ WEB_UTIL_ARTICLE_C<question number>_H01_V1_<YYYYMMDD>`;
     - two or three related questions;
   - **a handle:** the question in lowercase, joined by hyphens.

   Use only facts from heartside's canon: prices, gifts, promises. No statistics, surveys, reviews, dates that aren't confirmed, or claims about other brands. Run edit passes A to E (`knowledge/COPY-DOCTRINE.md`).
5. Build the pack:
   - kind `answers`, one `store` item per answer;
   - `target_url` = `https://heartside.io/blogs/answers/<handle>`;
   - every public line starts with `Title:` (the question), `Copy:` (the short answer and each paragraph) or `Headline:` (each subheading), so `python3 growth.py check` holds it to the copy rules.
6. Run `python3 growth.py check` on the pack and fix everything it reports. Set each question to `drafted`, with the pack date.
7. Final message: the two questions, their short answers, and the publishing steps for whoever publishes once Krish says yes:
   - create the article in the Shopify blog "Answers" (handle `answers`): template suffix `answers`, author "Heartside", title = the question, excerpt = the short answer, tag = its tier;
   - publish it;
   - set the question to `published`, with the URL and date.

   That row is how AEO learns the answer shipped: once Control Center serves the detail, the daily run sends each `published` row with its URL and date to AEO as `shipped`, once per change, so AEO can check the win. Mark a row `published` only once its page is live, and never invent its URL or date.
