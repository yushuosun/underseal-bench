# Reproduction

This repository ships **no evaluation data** (see `MANIFEST.md`). That bounds
what can honestly be reproduced from it, so this file states the bound plainly
rather than implying a one-command replication that does not exist.

## Three tiers

| Tier | Needs | What you get |
|---|---|---|
| **T1 — runs as-is** | this repository only | citation audit of the manuscript; the data-requirement bound |
| **T2 — runs on your data** | your own stamped-document corpus in the documented formats | the full evaluation protocol: dual-caliber scoring, cross-engine consensus, multi-view recognition |
| **T3 — not reproducible here** | the withheld evaluation sets | the exact headline numbers in `paper/PAPER.md` |

Anyone claiming T3 from this repository alone would be wrong, and the numbers in
the manuscript should be read as measurements we logged, not as claims this
repository lets you re-derive.

## Environment

```bash
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`requirements.txt` covers T1 and the scoring scripts. The OCR runners need heavy
optional backends, listed separately at the bottom of that file; install them
only if you are running tier T2 inference.

## T1 — reproducible with nothing but this repository

```bash
python code/_cite_audit.py
```

Extracts every arXiv identifier from the manuscript's reference list, queries the
arXiv API, and prints the real title against the cited one. This is the check
that catches a hallucinated or mis-attributed citation. It needs network access
and no data.

## T2 — run the protocol on your own corpus

Every data path comes from an environment variable. There are no defaults
pointing at a local machine; a missing variable exits with instructions.

```bash
export UNDERSEAL_EVAL50_GT=/path/to/your/eval_50.jsonl
export UNDERSEAL_EVAL50_IMG=/path/to/your/images
export MINERU_MODEL_PATH=/path/to/MinerU2.5-Pro-1.2B   # only for the OCR runners
```

### Expected input formats

- **Ground truth** (`UNDERSEAL_EVAL50_GT`), one JSON object per line:
  `images[0]` is the page image path, and `messages[1].content` is a JSON string
  holding the block list. Each block carries a `bbox`, a `category`, and its gold
  `text`.
- **Page predictions** (`--pagedir`), one `{stem}.json` per page, holding a list
  of `{bbox, category, text}`.
- **Block predictions** (`--blocks`), one JSON object per line:
  `{page, bbox, category, gold, pred, under_seal}`.

### The scoring path

```bash
# faithful replication of the official OCR_Eval metric, both input modes
python code/_eval_official_faithful.py --pagedir /path/to/page/predictions
python code/_eval_official_faithful.py --blocks  /path/to/blocks.jsonl

# same block set, two calibers side by side: exact-block and character recall
python code/_eval_calibers.py

# end-to-end scoring with explicit detection recall, both headline and strict
python code/_eval_e2e.py /path/to/e2e_blocks.jsonl
```

`_eval_official_faithful.py` reports the overall set and the under-seal subset
separately, each under both the official per-image mean and a pooled mean. Those
two calibers are not interchangeable, and mixing them is the single easiest way
to produce a number that cannot be compared to anything.

### The method path

```bash
python code/make_redch.py       <in_dir> <out_dir>     # red-channel front end
python code/_run_ppocrv6.py     <out_dir> [<img_dir>]  # PP-OCRv6 inference
python code/_eval_ppocrv6.py    <pagedir>              # its evaluation

python code/_consensus_b.py                            # cross-engine consensus
python code/_consensus_b2.py                           # confidence-weighted vote

python code/_mv_crop.py     <...>                      # multi-view crops
python code/_mv_ocr_rec.py  <cropdir> <out.jsonl>      # recognition-only re-OCR
python code/_mv_analyze.py  <...>                      # multi-view analysis
```

## Caliber discipline

The manuscript reports several numbers that look comparable and are not. When
citing any of them, carry the caliber with the number:

- **exact-block** (every character in a block must match) is far stricter than
  **character recall** (LCS-based). A block-level 0.84 and a character-level 0.96
  can describe the same run.
- **Per-image mean** (the official headline) is not the **pooled** mean over
  blocks. Pages with few blocks are weighted equally with dense ones.
- **Overall** is not the **under-seal subset**. The subset is the part the work
  is about; the overall number is diluted by unoccluded text.

## What is deliberately not here

Model weights, the vendor evaluation set, third-party real-seal images, and the
public-filing-derived benchmark, which is pending a privacy and license review.
`MANIFEST.md` gives the per-source policy and the reason for each exclusion.
