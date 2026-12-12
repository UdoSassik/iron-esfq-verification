# IRON1 ESFQ — Public Verification

This repository makes the measurement and integrity claims of the IRON1 ESFQ project verifiable without insider access. It answers the criticism raised on the project's LinkedIn post ("missing public verifiability", 2026-12-07 — a fair point; here is the evidence).

## Contents

- `verify_qpu.py` — **executable audit tool** (Python stdlib only, no installs): recomputes every published verdict from the raw data (hashes, counts↔shots, Bell/GHZ probabilities, tomography fidelity, Rabi/delayed-choice/Grover RMSE, GHZ monotony, seal timing, oracle seal match). Run: `python verify_qpu.py`.
- `qpu_jobs_public.json` — **raw data** of 10 IBM QPU jobs: job ID, experiment, backend, shots, **counts (unchanged originals, two schemas)**, pre-registered expectations (`erwartung`, sealed BEFORE execution), **recomputed verdicts** (`urteil`, method + source attributed), circuit provenance hashes (`schaltung`), receipt SHA-256.
- `qpu_siegel.json` — session seals: full SHA-256 commitments + **timestamps BEFORE the jobs ran** + pre-registered expectations + sealed QASM hashes (internal paths removed).
- `circuits/` — byte-exact sealed QASM3 circuits (E1 Bell, E2 GHZ-3, E3 Grover; E1/E2 file hashes match the pre-run seals) + `TEMPLATES.md` for the session-2 experiments (X1 Rabi, X2 delayed-choice, X3 Grover curve, E4 tomography bases, GHZ-n).
- `mitigation_summary.json` — aggregate results of the error-mitigation session, including the **honest negative result** (ZNE landed below raw; the pre-registered kill-condition fired correctly; readout self-matrix correction was circular and is reported as an overfit artifact).
- `score_kurve_public.json` — metrics of the nightly full batteries (228 checks, 10 dimensions, fixed seed 42) + `dim_checks` (per-dimension check counts, so third parties can recompute the totals). No paths, no internals.
- `siegel_register.json` — oracle seals (SHA-256, committed to backup media BEFORE the rounds) + calibration-constant seals.
- `mining_en_oracle_USED.json` — a complete oracle example (expected values published AFTER the round ran — anti-parroting rule).
- `HASHES.md` — SHA-256 of every published file (the hash reference; updated with each data commit).
- `VERIFY.md` — step-by-step third-party verification guide (formulas included).

## Honest limits (what this repo does NOT provide)

- **IBM job IDs** are directly auditable only inside the operator's account. What third parties CAN verify: counts + SHA-256 chains + seal timestamps + **recomputable physics** (closed-form, `verify_qpu.py`, no simulation framework needed).
- **`receipt_sha256`** anchors the PRIVATE original receipt files (operator-verifiable). Third parties verify internal consistency and recomputed verdicts instead.
- **GHZ "F"** is a pre-registered population-overlap metric (P(0ⁿ)+P(1ⁿ))/shots, NOT full state fidelity (no coherence term). Labeled as such everywhere.
- **Mitigation per-job receipts** are not yet published; aggregates come from the session result file (attributed in `mitigation_summary.json`).
- **Internal training journals** stay private (privacy). Their SHA-256 roots are anchored weekly (journal-root manifest in `journal_anchors/`; OpenTimestamps `.ots` files follow, milestone M3).
- System self-reports are marked as such; independent second-instance labels (different model family) are identified in the audit balances.
- E3 (Grover) was excluded from session 1 (simulation control red at the time); it ran successfully in session 2 after the fix — both facts are documented, not hidden.

## Method in one paragraph

Every night a full battery runs (fixed seed, offline + live legs). Every QPU round has an oracle sealed BEFORE execution (SHA-256 commit to backup media, timestamps published here). Every code change passes a review chain (independent second instance + security gate). Every claim in the journals carries a proof obligation (file-path citations are machine-checked against the filesystem; unproven repeated claims are flagged as proof-refusal).

## Quick check

```
python verify_qpu.py            # recomputes ALL checks from raw data (stdlib only)
sha256sum qpu_jobs_public.json  # compare with HASHES.md (the hash reference)
```

Details and formulas: `VERIFY.md`.

License: data CC-BY-4.0 (attribution "IRON1 ESFQ project"); code MIT unless stated otherwise.
