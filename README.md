# Trustworthy Reading of Stamped Documents

Code and manuscript for **trustworthy, refusal‑capable reading of stamped Chinese documents** — a benchmark, a destamper‑agnostic conformal abstention layer, and multi‑view under‑seal recognition.

> Official seals overlaid on invoices, financial statements, and legal documents occlude the text beneath them, breaking OCR. When ink is opaque the under‑text is information‑theoretically unrecoverable, so a system that always outputs *something* is a liability. We reframe the task from pixel‑level *restoration* to **recognize what is recoverable, refuse the rest with a guarantee, and measure both on a real benchmark.**

## Contributions

- **C1 — UnderSeal‑Bench.** The first real‑seal Chinese under‑text benchmark, built by a fully automatic + auditable pipeline (PDF text‑layer gold + per‑image VLM/codex QC) plus a human‑verified set, with three‑tier gold grading, cluster‑disjoint splits, and a deployment‑hard split. See `DATASHEET.md`.
- **C2 — Group‑fair destamper re‑estimation.** Under one leak‑free protocol (stock‑cluster bootstrap CIs + paired McNemar) **no single destamper dominates across seal colors**; the gain is **domain‑dependent**; a classic red‑channel baseline is a strong, overlooked method; a color‑agnostic model is the only black‑seal winner and is never catastrophic.
- **C3 — Destamper‑agnostic conformal abstention.** A deterministic test‑time self‑consistency signal that wraps *any* destamper, reproduces across seal types and destampers, and — fused with a per‑crop token‑confidence signal — yields a clean zero‑tuning **α=0.1 (err=0)** certificate on a held‑out legal domain (a tighter α=0.05 operating point is reported as developmental). Plus a reliability finding: **VLM‑OCR is confidently wrong on occluded text**, so the abstention signal must be external (cross‑engine agreement), not the engine's self‑confidence.
- **C4 — Multi‑view under‑seal recognition.** A recognition‑only multi‑view re‑OCR procedure lifting character recall from **0.863 → 0.975 deployable / 0.989 oracle**, establishing multi‑view re‑reading as the larger, overlooked recognition lever (complementary to destamping).

A **data‑requirement bound** (`n ≥ ln δ / ln(1−α)`) turns "we need more data" into a certifiable target, and is validated against the empirical CP trajectory.

## What's here

```
paper/PAPER.md     # the manuscript (v1.1)
code/              # methodology + evaluation scripts (see MANIFEST.md)
REPRODUCE.md       # what can and cannot be reproduced from this repo, and how
requirements.txt   # environment
DATASHEET.md       # UnderSeal-Bench datasheet
MANIFEST.md        # what is / is NOT included, and why
LICENSE            # MIT (code + docs)
```

**Start with `REPRODUCE.md`.** It states the reproduction bound honestly: one
tier runs with nothing but this repository, one runs on your own corpus in the
documented formats, and the manuscript's headline numbers are *not* re-derivable
here because the evaluation data is withheld. All data paths come from
environment variables; there are no defaults pointing at a local machine.

The `code/` scripts are the reproducibility artifacts for the evaluation protocol: the official exact‑block eval replication (`_eval_official_faithful.py`), the same‑set dual‑caliber comparison (`_eval_calibers.py`), the cross‑engine consensus (`_consensus_b.py`, `_consensus_b2.py`), the multi‑view recognition (`_mv_crop.py`, `_mv_ocr_rec.py`, `_mv_analyze.py`), the red‑channel front‑end (`make_redch.py`), the PP‑OCRv6 runner/eval (`_run_ppocrv6.py`, `_eval_ppocrv6.py`), and the citation audit (`_cite_audit.py`).

## Honesty contract

Every number in the paper traces to a logged run; occluded‑under‑solid‑ink is treated as information‑theoretically unrecoverable and is **never** "read through" (it is marked `[occluded]`); negative results are reported as negative.

## Data availability

**No raw evaluation data is included in this release** — see `MANIFEST.md` for the per‑source policy. The vendor‑proprietary evaluation set and any third‑party real‑seal data are withheld; the public‑filing‑derived benchmark is pending a privacy/license review before any data release.
