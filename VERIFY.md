# VERIFY — Third-Party Verification Guide

How to independently verify the claims published in this repository.
Everything below is recomputable from the published raw data with **Python stdlib only** (`python verify_qpu.py` runs all checks automatically). Internal source documents of the project are in German (working language); published raw-data fields are unmodified originals.

## 1. File integrity (hash reference: HASHES.md)

```
certutil -hashfile qpu_jobs_public.json SHA256      # Windows
sha256sum qpu_jobs_public.json                      # Linux/Mac
```

Compare against **`HASHES.md`** — it lists the SHA-256 of every published file and is updated with each data commit. (Correction: VERIFY.md v1 claimed the commit messages embed per-file hashes; they do not. `HASHES.md` is the authoritative hash reference, and each commit that changes data updates it — the commit history anchors the versions of this file.)

## 2. Score-curve consistency

`score_kurve_public.json`: each night = 228 checks across 10 dimensions, fixed seed 42, `gates_ok` only true when ALL hard gates pass. `dim_checks` gives the per-dimension check counts (A=12, B=96, C=22, D=33, E=10, F=24, G=10, H=8, I=8, U=5; sum=228). Recompute: `sum(round(dim_score/100 * dim_checks))` must equal the `gesamt` numerator (±2 rounding tolerance; e.g. C_code 95.5% × 22 = 21).

## 3. QPU raw data and recomputed verdicts

`qpu_jobs_public.json`: per job the **unchanged counts** (two raw schemas: dict-of-circuits for sessions 1/E4, list-of-circuits for sweeps), `shots` (counts must sum to shots per circuit), `erwartung` (pre-registered, sealed BEFORE execution — see `qpu_siegel.json`), and `urteil` (recomputed from counts; method + source attributed). Physics you can recompute by hand:

- **E1 Bell (2q):** P(00)+P(11) ≥ 0.90 (ideal 1.0; shot noise at 4096 shots ≈ ±0.007). Published: 0.9341 → GREEN.
- **E2 GHZ-3:** P(000)+P(111) ≥ 0.80 (ideal 1.0). Published: 0.9263 → GREEN.
- **E4 tomography (Bell, 9 Pauli bases XX,XY,XZ,YX,YY,YZ,ZX,ZY,ZZ):** ⟨AB⟩ = Σ (−1)^parity(bits) · P(bits); **F(ρ,Φ⁺) = (1 + ⟨XX⟩ − ⟨YY⟩ + ⟨ZZ⟩)/4** ≥ 0.80 (ideal 1.0). Published: XX=0.8638, YY=−0.8652, ZZ=0.874 → F=0.9008 → GREEN.
- **X1 Rabi (ry(θ), 8 angles):** P(1) = sin²(θ/2); RMSE(measured, theory) < 0.08. Published RMSE 0.0055 → GREEN. The published expectation pairs themselves are checked against sin²(θ/2) (≤5e-4).
- **X2 delayed-choice:** X2A = h·rz(φ)·h → P(1)=sin²(φ/2), RMSE < 0.10; X2B = h·rz(φ) (which-path, no final h) → P(1)=0.5 flat, RMSE < 0.05. Visibility = (max−min)/(max+min) of the X2A curve. Published: RMSE 0.0104 / 0.0085, visibility 0.9795 vs flat 0.5085 → GREEN. (Counts list = 16 entries: 8 phases × A then B.)
- **X3 Grover 2q (k=0..3):** P(11) theory [0.25, 1.0, 0.25, 0.25]; RMSE < 0.12; E3 (k=1) ≥ 0.55. Published [0.2551, 0.9436, 0.2488, 0.2412], RMSE 0.0287 → GREEN.
- **GHZ-n (n=4,6,8,12; 1024 shots):** pre-registered metric **F = (P(0ⁿ)+P(1ⁿ))/shots** (population overlap, NOT full fidelity — no coherence term). Acceptance: monotonically decreasing with n. Published 0.918/0.824/0.774/0.723 vs pre-registered model 0.894/0.824/0.754/0.614 → form GREEN.

`urteil` values are reproduced by `verify_qpu.py` within 1e-3 (rounding of published 4-decimal values).

## 4. Circuit seals (byte-exact where published)

`circuits/E1.qasm` and `circuits/E2.qasm` are byte-exact: their SHA-256 equals the `schaltung.<E>.qasm3_sha256` provenance hash in the job records AND the pre-run session-1 seal (`qpu_siegel.json`). E3.qasm is published as designed; session-2 instantiations are anchored by the sealed QASM hashes in `qpu_siegel.json` (exact instantiation texts live in the operator archive — honest limit). `circuits/TEMPLATES.md` describes every session-2 circuit with its theory curve.

## 5. Seal timing (pre-registration, not hindsight)

For every session seal in `qpu_siegel.json`: `seal.zeit_utc` < `job.zeit_utc` of the corresponding jobs (compare the published timestamps). Expectations were committed BEFORE execution; `verify_qpu.py` checks this automatically. Oracle seals in `siegel_register.json` were committed to backup media before the rounds (operator-side timestamps; the EN oracle example below is third-party checkable).

## 6. Oracle example (anti-parroting timing)

`mining_en_oracle_USED.json`: its SHA-256 equals the hash declared in the `M1_Orakel_EN` seal entry (`siegel_register.json`, committed before the round). The round ran on 2026-12-07; expected values were published only AFTER it finished. `verify_qpu.py` recomputes the file hash and matches it against the seal.

## 7. Local recomputation (no simulation framework needed)

All ideal expectations are **closed-form** (Bell/GHZ populations, sin² Rabi/interference curves, Grover theory curve, Pauli-fidelity formula) — `verify_qpu.py` recomputes them with stdlib math, no Qiskit/PennyLane install required. (The project's internal simulation control uses its own QLS framework with PennyLane as an independent calibration oracle, parity ≤1e-10; that is operator-side methodology, not needed for third-party verification of the published data.) Shot-noise honesty: acceptance thresholds were pre-registered with NISQ bands, not chosen after seeing results.

## Honest limits

- `receipt_sha256` anchors PRIVATE original receipts (operator-verifiable); third parties verify counts↔shots, physics, seals, and internal consistency instead.
- IBM job IDs are auditable inside the operator's IBM Quantum account only.
- Mitigation per-job receipts are not yet published; `mitigation_summary.json` carries the aggregates (including the honest negative ZNE result and the circular-readout finding) with source attribution.
- Internal training journals stay private; weekly SHA-256 root anchors are in `journal_anchors/` (OpenTimestamps `.ots` proofs follow, milestone M3).
- System self-reports are marked as such; independent second-instance labels (different model family) are identified in the audit balances.
