# SameRound Multiplayer Rules Dataset

A small, MIT-licensed JSON dataset and zero-dependency Python validator documenting 30 browser games that friends can play together, either asynchronously on the same daily set or live in a shared room.

I maintain [SameRound](https://sameroundgames.com/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) and publish this companion repository so researchers, directory builders, and game creators can inspect the underlying verification records directly instead of scraping HTML pages.

## What this dataset covers

Every game in `data/games-rules.json` is grouped into one of three friend-play mechanics:

| Play mode | Live collection | Total | Verified rules | Pending official check | Confirmed no-account |
| --- | --- | ---: | ---: | ---: | ---: |
| `same-daily-challenge` | [Same Daily Challenge](https://sameroundgames.com/same-daily-challenge/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) | 10 | 6 | 4 | 5 |
| `share-results` | [Share Results](https://sameroundgames.com/share-results/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) | 10 | 8 | 2 | 5 |
| `live-rooms` | [Live Rooms](https://sameroundgames.com/live-rooms/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) | 10 | 10 | 0 | 9 |
| **Total** | [All 30 games on SameRound](https://sameroundgames.com/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) | **30** | **24** | **6** | **19** |

Of the 19 confirmed no-account titles, 18 state that no signup is needed to play the main mode and 1 (`arena`) supports guest room play with optional sign-in for cross-device score sync. The remaining 11 entries stay marked `"unknown"` until a direct guest browser check confirms the current login flow.

## Verification policy and pending entries

As of 2026-12-22, 24 entries have `verification_status: "verified"` with a direct first-party `official_rules_url` (an official homepage, FAQ, play guide, changelog, or publisher press page).

Six well-known daily games (`wordle`, `connections`, `strands`, `globle`, `quordle`, and `framed`) are recorded as `pending_official_verification` with `official_rules_url: null` and `checked_at: null`. During the 2026-12-22 review pass, direct fetches to their official hosts either timed out or returned an empty client shell. Third-party aggregator URLs are excluded on purpose so every populated `official_rules_url` points only to a first-party domain.

## Sample records

Eight representative entries from `data/games-rules.json` across all three play modes:

| Slug | Mode | Category | Minutes | No account | Status | Official rules URL |
| --- | --- | --- | ---: | --- | --- | --- |
| `cosmillion` | `same-daily-challenge` | trivia | 3 | `true` | `verified` | `https://cosmillion.com/play-with-friends` |
| `playpindrop` | `same-daily-challenge` | geography | 2 | `true` | `verified` | `https://playpindrop.app/faq` |
| `wordle` | `same-daily-challenge` | word | 4 | `"unknown"` | `pending_official_verification` | `null` |
| `rarest-answer` | `share-results` | trivia | 3 | `true` | `verified` | `https://rarestanswer.com/` |
| `farflung` | `share-results` | geography | 5 | `true` | `verified` | `https://farflung.game/how-to-play` |
| `quordle` | `share-results` | word | 7 | `"unknown"` | `pending_official_verification` | `null` |
| `jinxed` | `live-rooms` | trivia | `null` | `true` | `verified` | `https://jinxed.party/` |
| `gartic-phone` | `live-rooms` | drawing | `null` | `true` | `verified` | `https://garticphone.com/` |

## Schema fields

Each object inside the top-level `games` array contains 13 fields:

- `slug`, `name`, `play_mode`, and `category` identify the game and its mechanic bucket (`same-daily-challenge`, `share-results`, or `live-rooms`).
- `play_url` links directly to the official game domain, and `sameround_url` links to the corresponding detail page on SameRound.
- `no_account_required` is `true` when first-party sources confirm guest or no-signup play, or `"unknown"` when unverified.
- `round_minutes` and `reset_schedule` store stated session duration and daily reset cadence, or `null` when not published.
- `verification_status`, `official_rules_url`, `checked_at`, and `notes` separate first-party verified rules from pending items without fabricating missing facts.

## Local validation

The validator uses only the Python 3 standard library. Run the offline schema and hygiene check from the repository root:

```bash
python3 scripts/validate_dataset.py
```

It checks JSON structure, required keys, unique slugs, stable `(play_mode, slug)` sorting, summary counter accuracy, HTTPS-only URLs, and absence of third-party directory links in `official_rules_url`.

To also send read-only HTTP requests to all 30 `sameround_url` entries and verify HTTP 200 responses:

```bash
python3 scripts/validate_dataset.py --check-live
```

## License

Data and validation code in this repository are released under the [MIT License](LICENSE). Third-party game names and external domains belong to their respective creators.
