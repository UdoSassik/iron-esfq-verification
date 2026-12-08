# VERIFY — Third-Party Verification Guide (Quickstart)

How to independently verify the claims published in this repository.
Note: internal source documents of the project are in German (working
language); published raw-data fields are unmodified originals.

## 1. File integrity
```
certutil -hashfile qpu_jobs_public.json SHA256      # Windows
sha256sum qpu_jobs_public.json                      # Linux/Mac
```
Compare against the hashes listed in the commit log — every commit names the
SHA-256 of the files it contains, so the change history itself is the hash chain.

## 2. Score-curve consistency
`score_kurve_public.json`: each night = 228 checks across 10 dimensions (0–100),
fixed seed 42, `gates_ok` only true when ALL hard gates pass. Cross-check:
dimension values × per-dimension check counts must sum to `gesamt`
(e.g. C_code 95.5 = 21/22).

## 3. QPU raw data
`qpu_jobs_public.json`: per job the counts (sum = shots), the sealed expectation
tables (`erwartung_iron`) and the verdict. Expectations were sealed (SHA-256,
committed to backup media) BEFORE the jobs ran — see `siegel_register.json`.
Job IDs are auditable inside the operator's IBM Quantum account.

## 4. Oracle example (anti-parroting timing)
`mining_en_oracle_USED.json`: sha256 = 2e4971f9...c4c3 — identical to the seal
entry (committed before the round). The round ran on 2026-12-07; the expected
values were published only AFTER it finished.

## 5. Local simulation (reproducible)
The simulation control (statevector, Qiskit 2.x, E1–E4 + 9-basis tomography,
fidelity ~1.0) is deterministic and rebuildable; circuit descriptions will
follow in a future update (open-source part).

## Honest limits
- Internal training journals stay private; weekly OpenTimestamps anchors (.ots)
  of their SHA-256 roots will be added (milestone M3).
- System self-reports are marked as such; independent second-instance labels
  (different model family) are identified in the audit balances.
