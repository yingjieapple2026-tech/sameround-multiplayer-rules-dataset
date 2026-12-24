# SameRound Multiplayer Rules Dataset

[games-rules.json](data/games-rules.json) records how friends play browser games together, from sharing daily results to joining live rooms. The file starts with a `summary` of the games, play modes, verification status and guest access in this snapshot.

I maintain [SameRound](https://sameroundgames.com/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) and publish this companion repository so researchers, directory builders, and game creators can inspect the underlying verification records directly instead of scraping HTML pages.

## What this dataset covers

Every game in `data/games-rules.json` is grouped into one of three friend-play mechanics.

| Play mode | Live collection |
| --- | --- |
| `same-daily-challenge` | [Same Daily Challenge](https://sameroundgames.com/same-daily-challenge/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) |
| `share-results` | [Share Results](https://sameroundgames.com/share-results/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) |
| `live-rooms` | [Live Rooms](https://sameroundgames.com/live-rooms/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) |

A game can support guest play even if it offers sign-in for score sync or extra modes. The [No-Account Browser Games](https://sameroundgames.com/no-account-browser-games/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme) collection lists confirmed guest options. Check each record’s `notes` for limits on what was tested.

The live directory can change between snapshots. Browse by format in [Daily Geography Games](https://sameroundgames.com/daily-geography-games/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme), [Daily Word Games](https://sameroundgames.com/daily-word-games/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme), [Daily Trivia Games](https://sameroundgames.com/daily-trivia-games/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme), [Games Like GeoGuessr](https://sameroundgames.com/games-like-geoguessr/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme), [Games Like Connections](https://sameroundgames.com/games-like-connections/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme), [Games Like Gartic Phone](https://sameroundgames.com/games-like-gartic-phone/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme), [Games Like Wordle With Friends](https://sameroundgames.com/games-like-wordle-with-friends/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme), [Games Like Skribbl.io](https://sameroundgames.com/games-like-skribbl-io/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme), and [Games to Play on Zoom and Discord](https://sameroundgames.com/games-to-play-on-zoom-discord/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme). Independent game builders can submit or update their own entry via [For Creators](https://sameroundgames.com/for-creators/?utm_source=github&utm_medium=referral&utm_campaign=rules_dataset_readme).

## First-party verification status

The snapshot date in `updated_at` is the most recent `checked_at` date. Each verified record links to an official game page, FAQ, instructions guide, changelog or publisher page. The validator checks data consistency offline. It cannot establish who runs a site or whether the game rules have since changed.

## Sample records

Examples from the December 24, 2026 snapshot cover all three play modes.

| Slug | Mode | Category | Minutes | No account | Status | Official rules URL |
| --- | --- | --- | ---: | --- | --- | --- |
| `bidtrivia` | `same-daily-challenge` | trivia | 4 | `true` | `verified` | `https://bidtrivia.com/how-to-play` |
| `cosmillion` | `same-daily-challenge` | trivia | 3 | `true` | `verified` | `https://cosmillion.com/play-with-friends` |
| `wordle` | `same-daily-challenge` | word | 4 | `true` | `verified` | `https://www.nytimes.com/games/wordle/index.html` |
| `rarest-answer` | `share-results` | trivia | 3 | `true` | `verified` | `https://rarestanswer.com/` |
| `quordle` | `share-results` | word | 7 | `true` | `verified` | `https://www.merriam-webster.com/games/quordle/#/` |
| `framed` | `share-results` | movies | 4 | `true` | `verified` | `https://framed.wtf/instructions` |
| `jinxed` | `live-rooms` | trivia | `null` | `true` | `verified` | `https://jinxed.party/` |
| `gartic-phone` | `live-rooms` | drawing | `null` | `true` | `verified` | `https://garticphone.com/` |

## Schema fields

Each object inside the top-level `games` array contains the following fields.

- `slug`, `name`, `play_mode`, and `category` identify the game and its mechanic bucket (`same-daily-challenge`, `share-results`, or `live-rooms`).
- `play_url` links directly to the official game domain, and `sameround_url` links to the corresponding detail page on SameRound.
- `no_account_required` is `true` when first-party sources or direct browser checks confirm guest or no-signup play, `false` when sign-in is required and `"unknown"` when unverified.
- `round_minutes` and `reset_schedule` store stated session duration and daily reset cadence, or `null` when not published.
- `verification_status`, `official_rules_url`, `checked_at`, and `notes` record the first-party source, audit date, and any remaining caveats such as unexecuted share-card clicks.

## Local validation

The validator uses only the Python 3 standard library. Run the offline schema and hygiene check from the repository root.

```bash
python3 scripts/validate_dataset.py
```

It checks the public schema, unique slugs, stable `(play_mode, slug)` sorting, verification dates and status, HTTPS links, blocked domains and summary counts. To validate a proposed snapshot without writing a file, pipe its JSON to `python3 scripts/validate_dataset.py --file -`.

The optional live check requests every `sameround_url` and expects HTTP 200.

```bash
python3 scripts/validate_dataset.py --check-live
```

## License

Data and validation code in this repository are released under the [MIT License](LICENSE). Third-party game names and external domains belong to their respective creators.
