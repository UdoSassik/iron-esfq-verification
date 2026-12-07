# VERIFY — Nachprüfung für Dritte (Quickstart)

## 1. Datei-Integrität
```
certutil -hashfile qpu_jobs_public.json SHA256      # Windows
sha256sum qpu_jobs_public.json                      # Linux/Mac
```
Vergleiche mit den Hashes im Repo-Commit-Log (jeder Commit nennt die Hashes
der enthaltenen Dateien — Änderungshistorie ist damit selbst die Hash-Kette).

## 2. Score-Kurve-Konsistenz
`score_kurve_public.json`: jede Nacht = 228 Checks, 10 Dimensionen (0-100),
fixer Seed 42, gates_ok nur bei Bestehen aller Hart-Gates. Prüfe: dims-Werte
× Check-Zahlen der Dimensionen ergeben gesamt (z.B. C_code 95.5 = 21/22).

## 3. QPU-Rohdaten
`qpu_jobs_public.json`: je Job counts (Summe = shots), Erwartungs-Tabellen
(erwartung) und Urteil. Die Erwartung war VOR dem Job versiegelt (SHA-256 im
siegel_register.json, Commit-Zeitstempel auf Backup-Medium). Job-IDs sind im
IBM-Quantum-Konto des Betreibers auditierbar.

## 4. Orakel-Beispiel
`orakel_mining_en_VERBRAUCHT.json`: sha256 = 2e4971f9...c4c3 — identisch zum
SIEGEL-Eintrag (Commit VOR der Runde). Die Runde lief am 07.12.; Publikation
der Erwart-Werte erst danach (Anti-Papagei).

## 5. Lokale Simulation (nachbaubar)
Die Sim-Kontrolle (Statevector, Qiskit 2.x, E1-E4 + 9-Basis-Tomographie,
Fidelität ~1.0) ist deterministisch nachbaubar; Schaltkreis-Beschreibungen
folgen in einem künftigen Update (Open-Source-Teil).

## Ehrliche Grenzen
- Interne Journale/Guard-Logs sind privat; wöchentliche OpenTimestamps-
  Anker (.ots) ihrer SHA-256-Wurzeln folgen (Meilenstein M3).
- System-Selbstberichte sind markiert; unabhängige Zweitinstanz-Labels
  (anderes Modell-Familie) sind in Bilanzen gekennzeichnet.
