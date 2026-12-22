# SameRound Multiplayer Rules Dataset

A small, MIT-licensed JSON dataset and zero-dependency Python validator documenting 30 browser games that friends can play together, either asynchronously on the same daily set or live in a shared room.

I maintain [SameRound](https://sameroundgames.com/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) and publish this companion repository so researchers, directory builders, and game creators can inspect the underlying verification records directly instead of scraping HTML pages.

## What this dataset covers

Every game in `data/games-rules.json` is grouped into one of three friend-play mechanics:

| Play mode | Live collection | Total | Verified rules | Pending official check | Confirmed no-account |
| --- | --- | ---: | ---: | ---: | ---: |
| `same-daily-challenge` | [Same Daily Challenge](https://sameroundgames.com/same-daily-challenge/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) | 10 | 10 | 0 | 9 |
| `share-results` | [Share Results](https://sameroundgames.com/share-results/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) | 10 | 10 | 0 | 7 |
| `live-rooms` | [Live Rooms](https://sameroundgames.com/live-rooms/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) | 10 | 10 | 0 | 9 |
| **Total** | [All 30 games on SameRound](https://sameroundgames.com/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) | **30** | **30** | **0** | **25** |

Of the 25 confirmed no-account titles, 24 state or demonstrate in browser that no signup is required to play the main mode, and 1 (`arena`) supports guest room play with optional sign-in for cross-device score sync. Browse that subset directly on the [No-Account Browser Games](https://sameroundgames.com/no-account-browser-games/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) page. The remaining 5 entries (`daily-lock`, `nerdle`, `majority`, `up-down-up-time`, and `geogrid`) stay marked `"unknown"` until a direct guest browser check confirms the current login flow.

## First-party verification status

As of 2026-12-22, all 30 entries carry `verification_status: "verified"` with a non-null first-party `official_rules_url` (an official game page, FAQ, instructions guide, changelog, or publisher press page) and `checked_at: "2026-12-22"`.

Direct browser checks completed the remaining six daily titles (`wordle`, `connections`, `strands`, `globle`, `quordle`, and `framed`), confirming guest play without an account prompt on each official host. Third-party aggregator URLs remain excluded so every `official_rules_url` resolves to a first-party source.

## Sample records

Eight representative entries from `data/games-rules.json` across all three play modes:

| Slug | Mode | Category | Minutes | No account | Status | Official rules URL |
| --- | --- | --- | ---: | --- | --- | --- |
| `cosmillion` | `same-daily-challenge` | trivia | 3 | `true` | `verified` | `https://cosmillion.com/play-with-friends` |
| `wordle` | `same-daily-challenge` | word | 4 | `true` | `verified` | `https://www.nytimes.com/games/wordle/index.html` |
| `globle` | `same-daily-challenge` | geography | 5 | `true` | `verified` | `https://globle-game.com/faq` |
| `rarest-answer` | `share-results` | trivia | 3 | `true` | `verified` | `https://rarestanswer.com/` |
| `quordle` | `share-results` | word | 7 | `true` | `verified` | `https://www.merriam-webster.com/games/quordle/#/` |
| `framed` | `share-results` | movies | 4 | `true` | `verified` | `https://framed.wtf/instructions` |
| `jinxed` | `live-rooms` | trivia | `null` | `true` | `verified` | `https://jinxed.party/` |
| `gartic-phone` | `live-rooms` | drawing | `null` | `true` | `verified` | `https://garticphone.com/` |

## Schema fields

Each object inside the top-level `games` array contains 13 fields:

- `slug`, `name`, `play_mode`, and `category` identify the game and its mechanic bucket (`same-daily-challenge`, `share-results`, or `live-rooms`).
- `play_url` links directly to the official game domain, and `sameround_url` links to the corresponding detail page on SameRound.
- `no_account_required` is `true` when first-party sources or direct browser checks confirm guest or no-signup play, or `"unknown"` when unverified.
- `round_minutes` and `reset_schedule` store stated session duration and daily reset cadence, or `null` when not published.
- `verification_status`, `official_rules_url`, `checked_at`, and `notes` record the first-party source, audit date, and any remaining caveats such as unexecuted share-card clicks.

## Local validation

The validator uses only the Python 3 standard library. Run the offline schema and hygiene check from the repository root:

```bash
python3 scripts/validate_dataset.py
```

It checks JSON structure, required keys, unique slugs, stable `(play_mode, slug)` sorting, 30/30 `verified` coverage, non-null HTTPS `official_rules_url` values, summary counter accuracy, and zero third-party directory links.

To also send read-only HTTP requests to all 30 `sameround_url` entries and verify HTTP 200 responses:

```bash
python3 scripts/validate_dataset.py --check-live
```

## License

Data and validation code in this repository are released under the [MIT License](LICENSE). Third-party game names and external domains belong to their respective creators.
