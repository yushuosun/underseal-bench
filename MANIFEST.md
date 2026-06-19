# Release Manifest — what is included, what is withheld, and why

This release intentionally contains **code, the manuscript, and documentation only — no raw evaluation data.** The data‑withholding is deliberate and per‑source:

## Included
| Item | Notes |
|---|---|
| `paper/PAPER.md` | The manuscript (v1.1). |
| `code/*.py` | Evaluation + methodology scripts. Verified credential‑free; one cluster path was genericized to the `MINERU_MODEL_PATH` env var. Scripts reference local paths as defaults — adapt to your environment. |
| `DATASHEET.md` | Full documentation of how UnderSeal‑Bench is constructed (collection funnel, three‑tier gold grading, splits), so the methodology is reproducible. |

## Withheld (and why)
| Data | Status | Reason |
|---|---|---|
| **Vendor evaluation set** (50‑page official GT) | **Not released** | Proprietary third‑party (company) ground truth — not ours to release. |
| **Third‑party real‑seal test set** | **Not released** | Used under an inference‑only agreement; never redistributed. |
| **`cninfo` benchmark crops + gold** | **Pending review** | Derived from public regulatory filings (cninfo.com.cn). The underlying documents are public, but the crops contain individual signatures and firm seals; a **privacy/license review** is required before any data release. |
| **Model weights** | **Not in this release** | The destamp weights are trained on *synthetic* data (real seal layers composited over clean pages); they may be released separately. |
| **Credentials / API keys / cluster configs** | **Never** | No secrets are committed. |

## Reproducibility without the withheld data
The evaluation protocol, the collection funnel, the gold‑grading tiers, and the metrics are fully documented in `DATASHEET.md` and the paper, and the `code/` scripts implement them. A user can reconstruct an equivalent benchmark from public cninfo filings using the documented pipeline, and run the released evaluation code against it.

## Integrity note
The evaluation set's gold was validated by an independent heterogeneous cross‑read (60/60 agreement on a readable‑regime sample, distribution‑free CP‑upper 0.049); occluded‑under‑solid‑ink is never "read through." See the paper §3.3 / §7.
