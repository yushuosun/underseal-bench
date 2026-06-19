# Datasheet — UnderSeal‑Bench

A datasheet (Gebru et al. style) documenting the benchmark's construction so it is reproducible **without** redistributing the raw, sensitivity‑constrained data (see `MANIFEST.md`).

## Motivation
Read the **under‑seal document text** (excluding seal‑face text) on real stamped Chinese documents — invoices, financial statements, capital‑verification/audit reports, legal opinions — across red / blue / black seals, under deployment conditions where the seal color is unknown, the read may fail, and no human GT exists for occluded text.

## Composition (three sources)
- **`cninfo` (automatic, OOD red official seals).** From public capital‑verification / audit PDFs (cninfo.com.cn), locate signature blocks, take the **PDF text layer as gold**, and crop the signature‑seal block (a red circular official seal semi‑transparently over the firm name = a genuine under‑seal case). Funnel: **1372 PDFs → 450 text‑layer gold → 248 QC‑pass → QC‑retry → 371 valid** (35 firms). A legal‑opinion variant adds **130** law‑firm crops (32 firms).
- **Manually verified set** — 19 images / **89** under‑seal segments (red / black / blue) with human‑curated gold; the only set exercising black and same‑color seals at exact‑match.
- **Human‑adjudicated evaluation set** — 50 pages → **249** under‑seal text units, 100% human‑adjudicated; used for character‑recall and the multi‑view study.

## Collection pipeline (automatic + auditable)
PDF text‑layer gold (deterministic, no human read) → per‑image VLM/codex visual QC (rejects text‑layer contamination, e.g. prefix bleed) → cluster‑disjoint splits by stock‑code → frozen test‑time‑augmentation family before any conformal calibration → CP calibration/test/selection kept disjoint.

## Gold grading (three tiers, reported per segment)
- **T1** — PDF text‑layer (deterministic but contamination‑prone → QC‑filtered).
- **T2** — human‑verified (manually verified set + evaluation set).
- **T3** — OCR‑visibility (cross‑reader confirmation).

**T1 validity check:** an independent heterogeneous‑VLM cross‑read of 60 QC‑passed crops agreed with the text‑layer gold 60/60 (100%, distribution‑free CP‑upper 0.049 — below the 5% target), evidence that for the recoverable (semi‑transparent) regime the text‑layer gold equals the optically‑surviving text. Occluded glyphs are marked `[occluded]`, never read.

## Splits
Cluster‑disjoint dev/test by stock‑code (a company and its filing never straddle the split); near‑duplicate filings de‑duplicated; a **deployment‑hard split** (QC‑rejected crops re‑adjudicated and confirmed usable‑but‑hard) is reported as a separate operating point. Label skew (largest firm ≈35%) is mitigated by co‑reporting macro‑firm accuracy.

## Metrics
Phrase exact‑match (LCS‑ratio = 1.0) and character recall (LCS recall); for the official protocol, IoU≥0.5 layout matching + per‑block exact‑block accuracy. A content‑level normalizer (strip markup → NFKC → casefold → keep letters/digits/CJK) makes scoring format‑invariant.

## Uses & limitations
The OOD axis is dominated by red circular official seals; black/same‑color evidence is small (n=12) with wide CIs. Same‑color *solid* overlap is information‑theoretically unrecoverable (refused, never read). `cninfo` gold is T1 (text‑layer, QC‑filtered, cross‑read‑validated); the manually verified and evaluation sets are human. See the paper §7.

## Distribution
See `MANIFEST.md`. Code + documentation are released; raw data is withheld (vendor/third‑party proprietary) or pending a privacy/license review (public‑filing‑derived crops with individual signatures).
