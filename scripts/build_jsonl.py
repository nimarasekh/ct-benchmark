#!/usr/bin/env python3
"""Import the 40 Category Theory Benchmark questions from kolibri-math-benchmark.

Reads raw prompt files from ``<source>/prompts/`` and gold integer answers from
``<source>/solutions/`` (without modifying the source repository) and writes the
four canonical JSONL files into ``<output-dir>/``:

- easy.jsonl      (e1-e10, difficulty="easy")
- medium.jsonl    (m1-m10, difficulty="medium")
- hard.jsonl      (h1-h10, difficulty="hard")
- very_hard.jsonl (v1-v10, difficulty="very hard")
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

TIERS: tuple[tuple[str, str, str], ...] = (
    ("e", "easy", "easy.jsonl"),
    ("m", "medium", "medium.jsonl"),
    ("h", "hard", "hard.jsonl"),
    ("v", "very hard", "very_hard.jsonl"),
)
QUESTIONS_PER_TIER = 10
ANSWER_PATTERN = re.compile(r"^\s*Answer:\s*([+-]?\d+)\s*$", re.MULTILINE)

# Minor wording/LaTeX clarifications applied on top of the raw prompts from
# kolibri-math-benchmark. All 40 gold integer answers are unchanged.
# See CHANGELOG.md for exact before/after diffs and rationales.
PROMPT_PATCHES: dict[str, tuple[tuple[str, str], ...]] = {
    "e3": (
        (
            "In Set, let\nX -> Z <- Y\nwith Z = {0,1}. Suppose",
            "In Set, let\nf : X -> Z and g : Y -> Z\nbe maps with Z = {0,1}. Suppose",
        ),
    ),
    "m4": (
        (
            "with the evident composites. Let j : C -> D be the inclusion.",
            "such that the resulting square commutes. Let j : C -> D be the inclusion.",
        ),
    ),
    "v2": (
        (
            r"F:C\longrightarrow \Cat_\infty",
            r"F:C\longrightarrow \mathrm{Cat}_\infty",
        ),
        (
            "F(*)=B\\mathbb Z^4.\n\\]\nThe actions of \\(p\\) and \\(q\\) on \\(\\mathbb Z^4\\) are given respectively by the commuting automorphisms",
            "F(*)=B\\mathbb Z^4,\n\\]\ninduced via \\(B(-)\\) from the group action \\(\\mathbb Z^2\\to\\operatorname{Aut}(\\mathbb Z^4)\\) in which the actions of \\(p\\) and \\(q\\) on \\(\\mathbb Z^4\\) are given respectively by the commuting automorphisms",
        ),
    ),
}


def apply_prompt_patches(qid: str, text: str) -> str:
    """Apply documented minor prompt clarifications (see CHANGELOG.md)."""
    for old, new in PROMPT_PATCHES.get(qid, ()):
        count = text.count(old)
        if count != 1:
            raise ValueError(
                f"Prompt patch for {qid!r} expected 1 occurrence of target "
                f"substring, found {count}"
            )
        text = text.replace(old, new, 1)
    return text


def extract_answer(solution_path: Path) -> int:
    """Extract the unique ``Answer: INTEGER`` line from a solution file."""
    text = solution_path.read_bytes().decode("utf-8")
    matches = ANSWER_PATTERN.findall(text)
    if len(matches) != 1:
        raise ValueError(
            f"Expected exactly 1 'Answer: INTEGER' line in {solution_path}, "
            f"found {len(matches)}"
        )
    return int(matches[0])


def import_benchmark(source_dir: Path, output_dir: Path) -> None:
    """Regenerate canonical JSONL benchmark files from ``source_dir``."""
    prompts_dir = source_dir / "prompts"
    solutions_dir = source_dir / "solutions"

    if not prompts_dir.is_dir():
        raise FileNotFoundError(f"Missing prompts directory: {prompts_dir}")
    if not solutions_dir.is_dir():
        raise FileNotFoundError(f"Missing solutions directory: {solutions_dir}")

    expected_prompt_files = {
        f"{prefix}{idx}.txt"
        for prefix, _, _ in TIERS
        for idx in range(1, QUESTIONS_PER_TIER + 1)
    }
    actual_prompt_files = {p.name for p in prompts_dir.glob("*.txt")}
    unexpected = sorted(actual_prompt_files - expected_prompt_files)
    missing = sorted(expected_prompt_files - actual_prompt_files)
    if missing:
        raise FileNotFoundError(f"Missing expected prompt files: {missing}")
    if unexpected:
        raise ValueError(f"Unexpected prompt files in {prompts_dir}: {unexpected}")

    output_dir.mkdir(parents=True, exist_ok=True)

    total_written = 0
    for prefix, difficulty, filename in TIERS:
        lines: list[str] = []
        for idx in range(1, QUESTIONS_PER_TIER + 1):
            qid = f"{prefix}{idx}"
            prompt_path = prompts_dir / f"{qid}.txt"
            solution_path = solutions_dir / f"{qid}s.txt"

            if not solution_path.is_file():
                raise FileNotFoundError(f"Missing solution file: {solution_path}")

            # Preserve exact prompt text, plus any documented patches in CHANGELOG.md.
            prompt_text = apply_prompt_patches(
                qid, prompt_path.read_bytes().decode("utf-8")
            )
            if not prompt_text.strip():
                raise ValueError(f"Empty prompt file: {prompt_path}")

            answer = extract_answer(solution_path)

            record = {
                "id": qid,
                "difficulty": difficulty,
                "prompt": prompt_text,
                "answer": answer,
            }
            lines.append(
                json.dumps(record, ensure_ascii=False, separators=(",", ":"))
            )

        out_path = output_dir / filename
        out_path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
        total_written += len(lines)
        print(f"Wrote {len(lines):2d} records to {out_path}")

    print(f"Done. Total records written: {total_written}")


def parse_args() -> argparse.Namespace:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description=(
            "Regenerate data/*.jsonl from the original "
            "kolibri-math-benchmark repository."
        )
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=repo_root.parent / "kolibri-math-benchmark",
        help="Path to the source kolibri-math-benchmark repository "
        "(default: ../kolibri-math-benchmark).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=repo_root / "data",
        help="Destination directory for canonical JSONL files "
        "(default: ./data).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    import_benchmark(args.source.resolve(), args.output_dir.resolve())


if __name__ == "__main__":
    main()
