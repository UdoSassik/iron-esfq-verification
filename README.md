# IRON1 ESFQ — Öffentliche Verifizierung (Public Verification)

Dieses Repo macht die Mess- und Integritäts-Behauptungen des IRON1-ESFQ-Projekts
ohne Insider-Zugang nachprüfbar. Es ergänzt den LinkedIn-Post (Kritik-Punkt
„fehlende öffentliche Verifizierbarkeit", 07.12.2026 — berechtigt, hier ist die Antwort).

## Was hier liegt
- `score_kurve_public.json` — Kennzahlen der nächtlichen Voll-Batterien (228 Checks,
  10 Dimensionen, fixer Seed 42): Gesamtscore, Dimensionen, Dauer, Kollaps-Check,
  Quanten-Auslastung. Keine Pfade, keine Interna.
- `qpu_jobs_public.json` — **Rohdaten** aller IBM-QPU-Jobs: Job-ID, Backend, Shots,
  **Counts**, versiegelte Erwartungs-Tabellen, Receipt-SHA-256.
- `siegel_register.json` — Orakel-Siegel (SHA-256, VOR den Runden auf Backup-Commit
  geschrieben) + Kalibrier-Konstanten-Siegel.
- `orakel_mining_en_VERBRAUCHT.json` — Beispiel eines vollständigen Orakels
  (Erwart-Werte publiziert NACHDEM die Runde gelaufen ist — Anti-Papagei-Regel).
- `VERIFY.md` — Schritt-für-Schritt-Nachprüfung für Dritte (in Arbeit).

## Ehrliche Grenzen (was dieses Repo NICHT leistet)
- **IBM-Job-IDs** sind nur im Konto des Betreibers direkt auditierbar. Für Dritte
  prüfbar sind: Counts + SHA-256-Ketten + Zeitstempel + Nachrechenbarkeit der
  Erwartungs-Tabellen (lokal per Qiskit-Simulation, Skripte folgen).
- **Interne Trainings-Journale** bleiben privat (Privacy). Ihre SHA-256-Wurzeln
  werden wöchentlich via OpenTimestamps blockchain-verankert (`.ots`-Dateien hier).
- Selbstberichte des Systems sind als solche markiert; unabhängige Instanzen
  (Zweitmodell-Labels, SH-Reviews) sind in den Bilanzen gekennzeichnet.

## Methodik in einem Absatz
Jede Nacht läuft eine Voll-Batterie (fester Seed, offline + live), jede QPU-Runde
hat ein VOR der Ausführung versiegeltes Orakel (SHA-256-Commit auf Backup-Medium),
jede Code-Änderung durchläuft Review-Kette (unabhängige Zweitinstanz + Security-Gate)
und jede Behauptung im Journal trägt Beleg-Pflicht (Pfad-Zitate werden maschinell
gegen den Dateisystem-Status geprüft — Test-Path-Sensorik).

## Nachprüfen (Quickstart)
```
sha256sum qpu_jobs_public.json        # gegen Commit-Hashes im Repo-Log
python -c "import json;d=json.load(open('qpu_jobs_public.json'));print(d['n_jobs'])"
```
Details: VERIFY.md (in Arbeit).

Kontakt/Lizenz-Hinweis: Daten CC-BY-4.0 (Namensnennung „IRON1 ESFQ Projekt"),
Code im Repo MIT, soweit nicht anders vermerkt.
