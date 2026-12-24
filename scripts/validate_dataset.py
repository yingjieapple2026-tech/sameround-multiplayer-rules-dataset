#!/usr/bin/env python3
"""Validate data/games-rules.json using only the Python 3 standard library.

Offline checks (default):
- Top-level schema keys, date format, and summary counter consistency
- Non-empty dataset, unique slugs, and stable (play_mode, slug) ordering
- Public fields only, valid play_mode enum, and first-party verification for every game
- Non-null HTTPS-only official_rules_url and play_url with zero third-party directory contamination

Optional live check (--check-live):
- Concurrently sends read-only HTTP requests to each sameround_url and verifies HTTP 200.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

VALID_PLAY_MODES = ("same-daily-challenge", "share-results", "live-rooms")
PLAY_MODE_ORDER = {mode: idx for idx, mode in enumerate(VALID_PLAY_MODES)}
VALID_VERIFICATION_STATUSES = ("verified", "pending_official_verification")
DISALLOWED_DOMAINS = ("dailiesgames.app",)
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

REQUIRED_TOP_LEVEL_KEYS = (
    "schema_version",
    "updated_at",
    "source_site",
    "summary",
    "games",
)

REQUIRED_GAME_KEYS = (
    "slug",
    "name",
    "play_mode",
    "category",
    "play_url",
    "sameround_url",
    "no_account_required",
    "round_minutes",
    "reset_schedule",
    "verification_status",
    "official_rules_url",
    "checked_at",
    "notes",
)


def is_https_url(value: object) -> bool:
    if not isinstance(value, str) or re.search(r"\s", value):
        return False
    try:
        url = urlsplit(value)
        return url.scheme == "https" and bool(url.hostname) and url.username is None
    except ValueError:
        return False


def is_date(value: object) -> bool:
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def validate_offline(dataset_path: Path) -> tuple[list[str], dict | None]:
    errors: list[str] = []

    if dataset_path == Path("-"):
        raw_text = sys.stdin.read()
    elif dataset_path.is_file():
        raw_text = dataset_path.read_text(encoding="utf-8")
    else:
        return [f"Dataset file not found: {dataset_path}"], None

    lower_raw = raw_text.lower()
    for banned in DISALLOWED_DOMAINS:
        if banned in lower_raw:
            errors.append(f"Disallowed domain found in dataset text: {banned}")

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        return [f"Invalid JSON in {dataset_path}: {exc}"], None

    if not isinstance(data, dict):
        return ["Top-level JSON value must be an object."], None

    if set(data) != set(REQUIRED_TOP_LEVEL_KEYS):
        errors.append("Top-level fields do not match the public schema.")

    if data.get("schema_version") != "1.0.0":
        errors.append("Unsupported schema version.")
    if not is_date(data.get("updated_at")):
        errors.append("updated_at must match YYYY-MM-DD.")
    if data.get("source_site") != "https://sameroundgames.com/":
        errors.append("source_site must be 'https://sameroundgames.com/'.")

    games = data.get("games")
    if not isinstance(games, list):
        errors.append("games must be a JSON array.")
        return errors, data

    if not games:
        errors.append("No games in dataset.")

    seen_slugs: set[str] = set()
    mode_counts = {mode: 0 for mode in VALID_PLAY_MODES}
    verified_count = 0
    pending_count = 0
    no_account_confirmed = 0
    no_account_unknown = 0
    sort_keys: list[tuple[int, str]] = []

    for idx, entry in enumerate(games):
        prefix = f"games[{idx}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix}: entry must be a JSON object.")
            continue

        missing = [k for k in REQUIRED_GAME_KEYS if k not in entry]
        if missing:
            errors.append(f"{prefix}: missing required keys: {', '.join(missing)}")
            continue
        if set(entry) != set(REQUIRED_GAME_KEYS):
            errors.append(f"{prefix}: unexpected fields outside the public schema.")
        if re.search(r"[\w.+-]+@[\w.-]+\.\w+", json.dumps(entry, ensure_ascii=False)):
            errors.append(f"{prefix}: possible email address in public data.")

        slug = entry["slug"]
        if not isinstance(slug, str) or not SLUG_RE.match(slug):
            errors.append(f"{prefix}: invalid slug {slug!r}")
        else:
            prefix = f"games[{idx}:{slug}]"
            if slug in seen_slugs:
                errors.append(f"{prefix}: duplicate slug {slug!r}")
            seen_slugs.add(slug)

        if not isinstance(entry["name"], str) or not entry["name"].strip():
            errors.append(f"{prefix}: name must be a non-empty string.")

        play_mode = entry["play_mode"]
        if play_mode not in VALID_PLAY_MODES:
            errors.append(f"{prefix}: invalid play_mode {play_mode!r}")
        else:
            mode_counts[play_mode] += 1
            if isinstance(slug, str):
                sort_keys.append((PLAY_MODE_ORDER[play_mode], slug))

        if not isinstance(entry["category"], str) or not entry["category"].strip():
            errors.append(f"{prefix}: category must be a non-empty string.")

        if not is_https_url(entry["play_url"]):
            errors.append(f"{prefix}: play_url must be an https:// URL: {entry['play_url']!r}")

        expected_sr_url = f"https://sameroundgames.com/games/{slug}/"
        if entry["sameround_url"] != expected_sr_url:
            errors.append(
                f"{prefix}: sameround_url must be {expected_sr_url!r}, got {entry['sameround_url']!r}"
            )

        no_acct = entry["no_account_required"]
        if isinstance(no_acct, bool):
            if no_acct is True:
                no_account_confirmed += 1
        elif no_acct == "unknown":
            no_account_unknown += 1
        else:
            errors.append(
                f"{prefix}: no_account_required must be boolean or 'unknown', got {no_acct!r}"
            )

        round_minutes = entry["round_minutes"]
        if round_minutes is not None:
            if isinstance(round_minutes, bool) or not isinstance(round_minutes, int) or round_minutes <= 0:
                errors.append(f"{prefix}: round_minutes must be a positive integer or null.")

        reset_schedule = entry["reset_schedule"]
        if reset_schedule is not None and (not isinstance(reset_schedule, str) or not reset_schedule.strip()):
            errors.append(f"{prefix}: reset_schedule must be a non-empty string or null.")

        vstatus = entry["verification_status"]
        rules_url = entry["official_rules_url"]
        checked_at = entry["checked_at"]

        if vstatus not in VALID_VERIFICATION_STATUSES:
            errors.append(f"{prefix}: invalid verification_status {vstatus!r}")
        elif vstatus == "verified":
            verified_count += 1
            if not is_https_url(rules_url):
                errors.append(f"{prefix}: verified entry must have a non-null https:// official_rules_url.")
            if not is_date(checked_at):
                errors.append(f"{prefix}: verified entry must have YYYY-MM-DD checked_at.")
            elif is_date(data.get("updated_at")) and checked_at > data["updated_at"]:
                errors.append(f"{prefix}: checked_at is later than updated_at.")
        else:
            pending_count += 1
            errors.append(
                f"{prefix}: expected verification_status='verified', got {vstatus!r}"
            )

        if not isinstance(entry["notes"], str) or not entry["notes"].strip():
            errors.append(f"{prefix}: notes must be a non-empty string.")

    if sort_keys != sorted(sort_keys):
        errors.append("games array is not stably sorted by (play_mode, slug).")

    summary = data.get("summary")
    if not isinstance(summary, dict):
        errors.append("summary must be a JSON object.")
    else:
        expected_summary = {
            "total_games": len(games),
            "by_play_mode": mode_counts,
            "verified_count": verified_count,
            "pending_official_verification_count": pending_count,
            "no_account_required_confirmed_count": no_account_confirmed,
            "no_account_required_unknown_count": no_account_unknown,
        }
        if set(summary) != set(expected_summary):
            errors.append("Summary fields do not match the public schema.")
        for key, expected_val in expected_summary.items():
            if json.dumps(summary.get(key), sort_keys=True) != json.dumps(expected_val, sort_keys=True):
                errors.append(f"summary.{key} mismatch: expected {expected_val!r}.")

    return errors, data


def probe_url(url: str, timeout: float) -> tuple[str, int | None, str | None]:
    req = urllib.request.Request(
        url,
        method="GET",
        headers={"User-Agent": "sameround-rules-dataset-validator/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return url, resp.status, None
    except urllib.error.HTTPError as exc:
        return url, exc.code, str(exc)
    except Exception as exc:  # noqa: BLE001
        return url, None, str(exc)


def check_live_urls(games: list[dict], timeout: float, workers: int) -> list[str]:
    errors: list[str] = []
    urls = [g["sameround_url"] for g in games]
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for url, status, err in pool.map(lambda u: probe_url(u, timeout), urls):
            if status != 200:
                errors.append(f"Live check failed for {url}: status={status}, error={err}")
    return errors


def main() -> int:
    default_path = Path(__file__).resolve().parent.parent / "data" / "games-rules.json"
    parser = argparse.ArgumentParser(description="Validate SameRound multiplayer rules dataset.")
    parser.add_argument("--file", type=Path, default=default_path, help="Path to games-rules.json or - for stdin")
    parser.add_argument(
        "--check-live",
        action="store_true",
        help="Concurrently verify HTTP 200 on every sameround_url.",
    )
    parser.add_argument("--timeout", type=float, default=10.0, help="HTTP timeout in seconds for --check-live")
    parser.add_argument("--workers", type=int, default=6, help="Concurrent workers for --check-live")
    args = parser.parse_args()

    errors, data = validate_offline(args.file)
    if errors:
        print(f"FAIL: {len(errors)} validation error(s) in {args.file}", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    assert data is not None
    summary = data["summary"]
    print(
        "PASS (offline): "
        f"total={summary['total_games']}, "
        f"verified={summary['verified_count']}, "
        f"pending={summary['pending_official_verification_count']}, "
        f"no_account_confirmed={summary['no_account_required_confirmed_count']}, "
        f"no_account_unknown={summary['no_account_required_unknown_count']}, "
        "disallowed_domains=0"
    )

    if args.check_live:
        live_errors = check_live_urls(data["games"], timeout=args.timeout, workers=args.workers)
        if live_errors:
            print(f"FAIL (live): {len(live_errors)} URL check(s) failed", file=sys.stderr)
            for err in live_errors:
                print(f"  - {err}", file=sys.stderr)
            return 1
        print(f"PASS (live): all {len(data['games'])} sameround_url pages returned HTTP 200")

    return 0


if __name__ == "__main__":
    sys.exit(main())
