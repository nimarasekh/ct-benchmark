#!/usr/bin/env python3
"""Validate the canonical JSONL files of Category Theory Benchmark."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TIERS: tuple[tuple[str, str, str], ...] = (
    ("e", "easy", "easy.jsonl"),
    ("m", "medium", "medium.jsonl"),
    ("h", "hard", "hard.jsonl"),
    ("v", "very hard", "very_hard.jsonl"),
)
EXPECTED_PER_TIER = 10
EXPECTED_TOTAL = len(TIERS) * EXPECTED_PER_TIER
REQUIRED_FIELDS = ("id", "difficulty", "prompt", "answer")
INT64_MIN = -(1 << 63)
INT64_MAX = (1 << 63) - 1
ANSWER_PATTERN = re.compile(r"^\s*Answer:\s*([+-]?\d+)\s*$", re.MULTILINE)


def validate(data_dir: Path, source_dir: Path | None = None) -> list[str]:
    """Return a list of validation error messages (empty if valid)."""
    errors: list[str] = []

    if not data_dir.is_dir():
        return [f"Data directory does not exist: {data_dir}"]

    expected_filenames = {filename for _, _, filename in TIERS}
    actual_filenames = {p.name for p in data_dir.glob("*.jsonl")}
    unexpected_files = sorted(actual_filenames - expected_filenames)
    if unexpected_files:
        errors.append(f"Unexpected JSONL files in {data_dir}: {unexpected_files}")

    all_ids: list[str] = []
    seen_ids: set[str] = set()
    summary_rows: list[tuple[str, str, int, int, int]] = []
    patched_count = 0
    apply_prompt_patches = None
    if source_dir is not None:
        scripts_dir = str(Path(__file__).resolve().parent)
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        from build_jsonl import apply_prompt_patches  # noqa: PLC0415

    for prefix, expected_difficulty, filename in TIERS:
        path = data_dir / filename
        if not path.is_file():
            errors.append(f"Missing required data file: {path}")
            continue

        raw_bytes = path.read_bytes()
        if raw_bytes.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{filename}: unexpected UTF-8 BOM")
        if b"\r" in raw_bytes:
            errors.append(f"{filename}: contains CR line endings (expected LF)")

        try:
            raw_text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{filename}: invalid UTF-8: {exc}")
            continue

        if not raw_text.endswith("\n"):
            errors.append(f"{filename}: missing trailing newline")
        if raw_text.endswith("\n\n"):
            errors.append(f"{filename}: extra blank line at EOF")

        lines = raw_text.splitlines()
        if len(lines) != EXPECTED_PER_TIER:
            errors.append(
                f"{filename}: expected {EXPECTED_PER_TIER} rows, found {len(lines)}"
            )

        tier_ids: list[str] = []
        tier_answers: list[int] = []

        for line_no, line in enumerate(lines, start=1):
            loc = f"{filename}:{line_no}"
            if not line.strip():
                errors.append(f"{loc}: empty line")
                continue

            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(f"{loc}: invalid JSON: {exc}")
                continue

            if not isinstance(obj, dict):
                errors.append(f"{loc}: expected JSON object, got {type(obj).__name__}")
                continue

            keys = tuple(obj.keys())
            if set(keys) != set(REQUIRED_FIELDS):
                missing = sorted(set(REQUIRED_FIELDS) - set(keys))
                extra = sorted(set(keys) - set(REQUIRED_FIELDS))
                errors.append(
                    f"{loc}: field mismatch (missing={missing}, extra={extra})"
                )
                continue
            if keys != REQUIRED_FIELDS:
                errors.append(
                    f"{loc}: expected field order {list(REQUIRED_FIELDS)}, "
                    f"got {list(keys)}"
                )

            qid = obj["id"]
            difficulty = obj["difficulty"]
            prompt = obj["prompt"]
            answer = obj["answer"]

            if not isinstance(qid, str) or not qid:
                errors.append(f"{loc}: 'id' must be a nonempty string")
            else:
                if qid in seen_ids:
                    errors.append(f"{loc}: duplicate id {qid!r}")
                seen_ids.add(qid)
                all_ids.append(qid)
                tier_ids.append(qid)

            if difficulty != expected_difficulty:
                errors.append(
                    f"{loc}: expected difficulty {expected_difficulty!r}, "
                    f"got {difficulty!r}"
                )

            if not isinstance(prompt, str) or not prompt.strip():
                errors.append(f"{loc}: 'prompt' must be a nonempty string")

            if type(answer) is not int:
                errors.append(
                    f"{loc}: 'answer' must be an integer, got {type(answer).__name__}"
                )
            else:
                if not (INT64_MIN <= answer <= INT64_MAX):
                    errors.append(
                        f"{loc}: 'answer' {answer} outside signed int64 range"
                    )
                tier_answers.append(answer)

            if source_dir is not None and isinstance(qid, str) and qid:
                src_prompt = source_dir / "prompts" / f"{qid}.txt"
                src_solution = source_dir / "solutions" / f"{qid}s.txt"
                if not src_prompt.is_file():
                    errors.append(f"{loc}: source prompt not found: {src_prompt}")
                else:
                    raw_src = src_prompt.read_bytes().decode("utf-8")
                    assert apply_prompt_patches is not None
                    expected_prompt = apply_prompt_patches(qid, raw_src)
                    if expected_prompt != raw_src:
                        patched_count += 1
                    if prompt != expected_prompt:
                        errors.append(
                            f"{loc}: prompt does not match expected text from {src_prompt}"
                        )
                if not src_solution.is_file():
                    errors.append(f"{loc}: source solution not found: {src_solution}")
                else:
                    matches = ANSWER_PATTERN.findall(
                        src_solution.read_bytes().decode("utf-8")
                    )
                    if len(matches) != 1 or int(matches[0]) != answer:
                        errors.append(
                            f"{loc}: answer {answer!r} does not match {src_solution}"
                        )

        expected_tier_ids = [
            f"{prefix}{idx}" for idx in range(1, EXPECTED_PER_TIER + 1)
        ]
        if set(tier_ids) != set(expected_tier_ids):
            missing_ids = sorted(set(expected_tier_ids) - set(tier_ids))
            extra_ids = sorted(set(tier_ids) - set(expected_tier_ids))
            errors.append(
                f"{filename}: ID set mismatch "
                f"(missing={missing_ids}, extra={extra_ids})"
            )
        elif tier_ids != expected_tier_ids:
            errors.append(
                f"{filename}: IDs out of canonical order "
                f"(expected {expected_tier_ids}, got {tier_ids})"
            )

        if tier_answers:
            summary_rows.append(
                (
                    filename,
                    expected_difficulty,
                    len(lines),
                    min(tier_answers),
                    max(tier_answers),
                )
            )

    expected_all_ids = {
        f"{prefix}{idx}"
        for prefix, _, _ in TIERS
        for idx in range(1, EXPECTED_PER_TIER + 1)
    }
    if len(all_ids) != EXPECTED_TOTAL:
        errors.append(
            f"Expected {EXPECTED_TOTAL} total examples, found {len(all_ids)}"
        )
    if len(seen_ids) != len(all_ids):
        errors.append(
            f"Duplicate IDs detected ({len(all_ids)} total, {len(seen_ids)} unique)"
        )
    if seen_ids != expected_all_ids:
        missing_all = sorted(expected_all_ids - seen_ids)
        extra_all = sorted(seen_ids - expected_all_ids)
        errors.append(
            f"Global ID mismatch (missing={missing_all}, extra={extra_all})"
        )

    if not errors:
        print("Validation PASSED.")
        for filename, difficulty, count, min_ans, max_ans in summary_rows:
            print(
                f"  - {filename:<15} difficulty={difficulty:<10} "
                f"rows={count:2d}  answers=[{min_ans}, {max_ans}]"
            )
        print(f"  Total examples: {len(all_ids)} (unique IDs: {len(seen_ids)})")
        if source_dir is not None:
            verbatim_count = len(all_ids) - patched_count
            print(
                f"  Exact source match verified against: {source_dir} "
                f"({verbatim_count} verbatim, {patched_count} patched per CHANGELOG.md)"
            )

    return errors


def parse_args() -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Validate Category Theory Benchmark JSONL data files."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=repo_root / "data",
        help="Directory containing canonical JSONL files (default: ./data).",
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=None,
        help="Optional path to kolibri-math-benchmark to verify exact prompt "
        "and answer parity.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source_dir = args.source.resolve() if args.source is not None else None
    errors = validate(args.data_dir.resolve(), source_dir=source_dir)
    if errors:
        print(f"Validation FAILED with {len(errors)} error(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
