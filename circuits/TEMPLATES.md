# Circuit templates (Session 2 experiments)

Byte-exact sealed circuits for E1/E2/E3 are in this directory (E1/E2 hashes match
the pre-run seals in qpu_siegel.json and the job provenance hashes). Session-2
circuits were instantiated from these templates by the operator harness; the
sealed QASM hashes for the exact instantiations are in qpu_siegel.json
(qasm_shas / qasm_shas_saniert) and anchor the operator's archive.

## X1 Rabi sweep (single qubit, 8 angles)
theta in [0, pi/8, pi/4, pi/2, 3pi/4, pi, 5pi/4, 3pi/2]
```
OPENQASM 3.0;
include "stdgates.inc";
qubit[1] q; bit[1] c;
ry(THETA) q[0];
c[0] = measure q[0];
```
Theory: P(1) = sin^2(theta/2). Acceptance: RMSE < 0.08.

## X2A Delayed-choice interference (8 phases)
phi in [0, pi/4, pi/2, 3pi/4, pi, 5pi/4, 3pi/2, 7pi/4]
```
h q[0]; rz(PHI) q[0]; h q[0]; c[0] = measure q[0];
```
Theory: P(1) = sin^2(phi/2). Acceptance: RMSE < 0.10.

## X2B Which-path (no final h)
```
h q[0]; rz(PHI) q[0]; c[0] = measure q[0];
```
Theory: P(1) = 0.5 flat. Acceptance: RMSE vs 0.5 < 0.05.

## X3 Grover 2-qubit curve (k = 0..3)
Oracle: h-cx-h pattern; Diffusion: xx-cz-xx (per Iron's stated design; the
round-archive fence/comment discrepancy is disclosed in the session report §6
and was instantiated per his stated design).
Theory: P(11) = [0.25, 1.0, 0.25, 0.25] for k = 0,1,2,3.
Acceptance: RMSE < 0.12; E3 (k=1) >= 0.55.

## E4 State tomography (Bell state, 9 Pauli bases)
Bell pair (E1 circuit) measured in bases XX, XY, XZ, YX, YY, YZ, ZX, ZY, ZZ
(basis rotations before measurement: X -> h, Y -> sdg+h, Z -> identity).
F(rho, Phi+) = (1 + <XX> - <YY> + <ZZ>) / 4. Acceptance: F >= 0.80.

## GHZ-n (n = 4, 6, 8, 12)
```
h q[0]; cx q[0],q[1]; cx q[1],q[2]; ... cx q[n-2],q[n-1];
measure all qubits;
```
Metric (pre-registered): population overlap F = (P(0^n) + P(1^n)) / shots.
NOTE: this is a population-overlap metric, NOT full state fidelity (no
coherence term). Acceptance: monotonically decreasing with n.
