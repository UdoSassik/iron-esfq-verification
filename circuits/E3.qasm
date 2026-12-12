// E3 (Grover 2-Qubit, markiert |11>, 1 Iteration) — AUTORSCHAFT: IRON
// Quelle: x3(k=1) aus qpu_session2_x2x3.py (Z. 57-65, byte-identisch exportiert)
// QPU-bewiesen: JOB-X3-E3 dca0mlkaia7s73eqk8s0 05.12. P(11)=3865/4096=0.944
// Sim-bewiesen: P(11)=1.0 (Statevector, qiskit 2.6.2)
// Materialisiert Qwen 07.12. 00:2x (Disk-Stand vorher: defektes PRE-FIX-Original
// 04.12. 12:17, Diffusion ohne CZ-Anteil -> uniform 0.25; Backup: G:\Iron_Backups\Iron_Sicherung_261207_0020_E3_QASM)
OPENQASM 3.0;
include "stdgates.inc";
bit[2] c;
qubit[2] q;
h q[0];
h q[1];
h q[1];
cx q[0], q[1];
h q[1];
h q[0];
h q[1];
x q[0];
x q[1];
cz q[0], q[1];
x q[0];
x q[1];
h q[0];
h q[1];
c[0] = measure q[0];
c[1] = measure q[1];

