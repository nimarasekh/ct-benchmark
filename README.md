---
language:
  - en
license: apache-2.0
pretty_name: Category Theory Benchmark
task_categories:
  - question-answering
size_categories:
  - n<1K
tags:
  - mathematics
  - category-theory
  - higher-category-theory
  - algebraic-topology
  - reasoning
  - benchmark
configs:
  - config_name: all
    default: true
    data_files:
      - split: test
        path:
          - data/easy.jsonl
          - data/medium.jsonl
          - data/hard.jsonl
          - data/very_hard.jsonl
  - config_name: easy
    data_files:
      - split: test
        path: data/easy.jsonl
  - config_name: medium
    data_files:
      - split: test
        path: data/medium.jsonl
  - config_name: hard
    data_files:
      - split: test
        path: data/hard.jsonl
  - config_name: very_hard
    data_files:
      - split: test
        path: data/very_hard.jsonl
---

# Category Theory Benchmark

**Category Theory Benchmark** is a model-independent benchmark of mathematical reasoning in category theory, higher category theory, and neighboring areas (homotopy theory, algebraic topology, and homological algebra).

It consists of **40 problems** partitioned into **four difficulty levels** (10 questions each). Every problem has a **single integer gold answer** (with no multiple-choice options), enabling objective, automatic exact-match grading without subjective evaluation.

## Difficulty levels

The difficulty tiers reflect subjective human mathematical background levels chosen in advance:

| Config | Data file | `difficulty` value | IDs | Count | Typical background & topics |
|---|---|---|---:|---:|---|
| `easy` | `data/easy.jsonl` | `"easy"` | `e1`–`e10` | 10 | Bachelor / early Master's — functors between finite ordinals, natural transformations, pullbacks/pushouts in `Set`, categories of elements, nerves, action groupoids, discrete colimits |
| `medium` | `data/medium.jsonl` | `"medium"` | `m1`–`m10` | 10 | Master's — finite posets, coends, Kan extensions, groupoid completion, mapping spaces of classifying spaces, homotopy pullbacks, adjunctions |
| `hard` | `data/hard.jsonl` | `"hard"` | `h1`–`h10` | 10 | Early PhD — left and Cartesian fibrations, ∞-categorical Kan extensions, homotopy pushouts, arrow and twisted-arrow categories, presheaves, derived categories, Eilenberg–Mac Lane spaces |
| `very_hard` | `data/very_hard.jsonl` | `"very hard"` | `v1`–`v10` | 10 | Early / mid-PhD — homotopy fixed points, Grothendieck constructions, stable mapping spectra, sheaf cohomology of local systems, Barratt–Priddy–Quillen, Solomon–Tits, cofiber cohomology |
| `all` *(default)* | all four files above | all four values | `e1`–`v10` | 40 | Full benchmark (`test` split concatenating `easy`, `medium`, `hard`, and `very_hard` without duplicating data files) |

Of the 40 prompts, 37 preserve the exact original wording verbatim and 3 (`e3`, `m4`, `v2`) have minor wording or LaTeX clarifications with no changes to any gold answers (see [`CHANGELOG.md`](CHANGELOG.md)). All prompts retain the final instruction asking for a single integer output. Prompts in `easy`, `medium`, and `hard` use plain text and Unicode notation; prompts in `very_hard` use LaTeX math notation.

## Dataset schema

Each line of the four JSONL files is a JSON object with exactly four fields:

| Field | Type | Description |
|---|---|---|
| `id` | `string` | Unique problem identifier (`e1`–`e10`, `m1`–`m10`, `h1`–`h10`, `v1`–`v10`). |
| `difficulty` | `string` | One of `"easy"`, `"medium"`, `"hard"`, or `"very hard"`. |
| `prompt` | `string` | Exact benchmark prompt text (UTF-8, LF line endings). |
| `answer` | `int64` | Exact integer gold answer (fits in signed 64-bit integer; note that `v10` is `2579890176`, which exceeds 32-bit signed integer range). |

### Example record

```json
{"id":"e1","difficulty":"easy","prompt":"Let [n] denote the category associated to the linearly ordered set\n0 < 1 < ... < n.\n\nHow many functors\n[2] -> [3]\nare there?\n\nGive your final answer as a single integer. Your response must contain nothing else; any additional text will be counted as incorrect.\n","answer":20}
```

## Usage

### With Hugging Face `datasets`

Each configuration (`all`, `easy`, `medium`, `hard`, `very_hard`) exposes a `test` split.

```python
from datasets import load_dataset

# Default configuration ("all", 40 examples)
ds = load_dataset("nimarasekh/ct-benchmark", split="test")  # replace with your HF repo ID if mirrored

# A single difficulty tier (10 examples)
ds_hard = load_dataset("nimarasekh/ct-benchmark", "hard", split="test")
```

### Reading the JSONL files directly

```python
import json
from pathlib import Path

files = [
    "data/easy.jsonl",
    "data/medium.jsonl",
    "data/hard.jsonl",
    "data/very_hard.jsonl",
]
examples = [
    json.loads(line)
    for path in files
    for line in Path(path).read_text(encoding="utf-8").splitlines()
]
assert len(examples) == 40
```

## Grading

Each example has a single exact integer `answer`, and each prompt instructs the respondent to output only that integer. Grading is a direct exact-integer comparison against `answer`.

## Repository structure

```text
.
├── CHANGELOG.md
├── LICENSE
├── README.md
├── data/
│   ├── easy.jsonl
│   ├── medium.jsonl
│   ├── hard.jsonl
│   └── very_hard.jsonl
└── scripts/
    ├── build_jsonl.py
    └── validate.py
```

## Validation and reproducibility

Validate the canonical JSONL files (requires only the Python 3 standard library):

```bash
python3 scripts/validate.py
```

To regenerate `data/*.jsonl` from a local checkout of the original `kolibri-math-benchmark` repository (automatically applying the 3 documented clarifications in [`CHANGELOG.md`](CHANGELOG.md)):

```bash
python3 scripts/build_jsonl.py --source ../kolibri-math-benchmark
python3 scripts/validate.py --source ../kolibri-math-benchmark
```

## Origin

This benchmark was originally developed in the course of evaluating Kolibri-1 (see [`kolibri-math-benchmark`](https://github.com/nimarasekh/kolibri-math-benchmark)). This repository extracts and maintains the **model-independent benchmark dataset itself** without model outputs, inference scripts, or model-specific evaluation results.

## Scope & limitations

This is a small, specialized benchmark (40 questions) focused on category theory, higher category theory, and adjacent areas of algebraic topology and homological algebra. Because answers are single integers, it evaluates final-answer correctness rather than proof exposition directly.

## License

Licensed under the [Apache License 2.0](LICENSE).
