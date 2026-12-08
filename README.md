# IRON1 ESFQ — Public Verification

This repository makes the measurement and integrity claims of the IRON1 ESFQ
project verifiable without insider access. It answers the criticism raised on
the project's LinkedIn post ("missing public verifiability", 2026-12-07 —
a fair point; here is the evidence).

## Contents
- `score_kurve_public.json` — metrics of the nightly full batteries (228 checks,
  10 dimensions, fixed seed 42): overall score, dimensions, duration, collapse
  check, quantum-utilization ratio. No paths, no internals.
- `qpu_jobs_public.json` — **raw data** of all IBM QPU jobs: job ID, backend,
  shots, **counts**, sealed expectation tables, receipt SHA-256.
- `siegel_register.json` — oracle seals (SHA-256, committed to backup media
  BEFORE the rounds) + calibration-constant seals.
- `mining_en_oracle_USED.json` — a complete oracle example (expected values
  published AFTER the round ran — anti-parroting rule).
- `VERIFY.md` — step-by-step third-party verification guide.

## Honest limits (what this repo does NOT provide)
- **IBM job IDs** are directly auditable only inside the operator's account.
  What third parties CAN verify: counts + SHA-256 chains + timestamps +
  recomputability of the expectation tables (local Qiskit simulation; scripts
  to follow).
- **Internal training journals** stay private (privacy). Their SHA-256 roots
  are anchored weekly via OpenTimestamps (`.ots` files, milestone M3).
- System self-reports are marked as such; independent second-instance labels
  (different model family) are identified in the audit balances.

## Method in one paragraph
Every night a full battery runs (fixed seed, offline + live legs). Every QPU
round has an oracle sealed BEFORE execution (SHA-256 commit to backup media).
Every code change passes a review chain (independent second instance +
security gate). Every claim in the journals carries a proof obligation
(file-path citations are machine-checked against the filesystem — Test-Path
sensorics; unproven repeated claims are flagged as proof-refusal).

## Quick check
```
sha256sum qpu_jobs_public.json        # compare with commit-log hashes
python -c "import json;d=json.load(open('qpu_jobs_public.json'));print(d['n_jobs'])"
```
Details: `VERIFY.md`.

License: data CC-BY-4.0 (attribution "IRON1 ESFQ project"); code MIT unless
stated otherwise.
