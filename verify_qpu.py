#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_qpu.py — Independent third-party verification (stdlib only, no installs).

Verifies the public claims of this repository by RECOMPUTING them from raw data:
  H  file integrity vs HASHES.md
  S  score-curve consistency (dims x dim_checks == gesamt)
  J  counts sum == shots (both raw schemas)
  C  circuit files vs pre-run sealed QASM hashes (E1/E2 byte-exact)
  P  physics: E1 Bell / E2 GHZ-3 / E4 tomography fidelity / X1 Rabi RMSE /
     X2 delayed-choice / X3 Grover curve / GHZ-n population overlap + monotony
  T  seal timing: every session seal timestamp BEFORE its jobs ran
  O  EN-mining oracle file hash == sealed hash (published post-round)
  U  published verdicts match recomputed values (rounding tolerance 1e-3)

Usage:  python verify_qpu.py            (run in repo root)
        python verify_qpu.py --json     (machine-readable)
        python verify_qpu.py --selftest (synthetic fixtures, no repo needed)

Honest limits: receipt_sha256 anchors the PRIVATE original receipts (operator-
verifiable). IBM job IDs are auditable inside the operator's IBM Quantum account.
GHZ 'F' is a pre-registered population-overlap metric, not full state fidelity.
"""
import hashlib, io, json, math, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
RESULTS = []

def check(cid, name, ok, detail=""):
    RESULTS.append({"id": cid, "name": name, "pass": bool(ok), "detail": detail})
    print("%s [%s] %s%s" % ("PASS" if ok else "FAIL", cid, name, (" — " + detail) if detail else ""))
    return ok

def load(rel):
    return json.load(io.open(os.path.join(ROOT, rel), encoding="utf-8"))

def fsha(rel):
    return hashlib.sha256(io.open(os.path.join(ROOT, rel), "rb").read()).hexdigest()

def counts_norm(counts):
    if isinstance(counts, dict):
        if all(isinstance(v, dict) for v in counts.values()):
            return list(counts.items())
        return [("all", counts)]
    if isinstance(counts, list):
        return [(str(i), c) for i, c in enumerate(counts)]
    return []

def p_event(cd, bits):
    tot = sum(cd.values())
    return cd.get(bits, 0) / tot if tot else 0.0

def pauli(cd):
    tot = sum(cd.values())
    return sum((1 - 2 * (sum(int(b) for b in bits) % 2)) * n for bits, n in cd.items()) / tot if tot else 0.0

def rmse(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))

def close(a, b, tol=1e-3):
    return abs(a - b) <= tol

# ---------------- H: hashes ----------------
def verify_hashes():
    txt = io.open(os.path.join(ROOT, "HASHES.md"), encoding="utf-8").read()
    rows = re.findall(r"^\|\s*([^|]+?)\s*\|\s*([0-9a-f]{64})\s*\|", txt, re.M)
    ok = True
    for rel, h in rows:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            ok = check("H", "hash " + rel, False, "file missing") and ok
            continue
        actual = hashlib.sha256(io.open(p, "rb").read()).hexdigest()
        ok = check("H", "hash " + rel, actual == h, actual[:16]) and ok
    check("H", "HASHES.md rows found", len(rows) >= 5, "%d files" % len(rows))
    return ok

# ---------------- S: score curve ----------------
def verify_scores():
    j = load("score_kurve_public.json")
    dc = j.get("dim_checks") or {}
    ok = True
    for n in j["nights"]:
        num = int(str(n["gesamt"]).split("/")[0])
        den = int(str(n["gesamt"]).split("/")[1])
        s = sum(int(round(n["dims"][d] / 100.0 * dc[d])) for d in dc if d in n["dims"])
        ok = check("S", "score consistency " + n["datum"], abs(s - num) <= 2 and den == sum(dc.values()),
                   "sum=%d gesamt=%d/%d" % (s, num, den)) and ok
        ok = check("S", "gates_ok bool " + n["datum"], isinstance(n["gates_ok"], bool)) and ok
    return ok

# ---------------- J/C/P/T/U: jobs ----------------
def verify_jobs():
    j = load("qpu_jobs_public.json")
    seals = load("qpu_siegel.json")["seals"]
    jobs = {x["experiment"]: x for x in j["jobs"]}
    ok = True
    # J: counts sum == shots
    for x in j["jobs"]:
        for label, cd in counts_norm(x["counts"]):
            s = sum(cd.values())
            ok = check("J", "counts==shots %s/%s" % (x["experiment"], label), s == x["shots"],
                       "%d==%d" % (s, x["shots"])) and ok
    # C: circuit hashes (E1/E2 byte-exact vs job provenance + session-1 seal)
    s1 = next((s for s in seals if "Session-1" in str(s.get("run", ""))), {})
    qmap = s1.get("qasm3_sha256") or {}
    for exp, fn in [("E1", "circuits/E1.qasm"), ("E2", "circuits/E2.qasm")]:
        if exp in jobs and os.path.exists(os.path.join(ROOT, fn)):
            h = fsha(fn)
            prov = ((jobs[exp].get("schaltung") or {}).get(exp) or {}).get("qasm3_sha256")
            ok = check("C", "circuit seal " + exp, h == prov and (not qmap.get(exp) or h == qmap[exp]),
                       h[:16]) and ok
    # P+U: physics per experiment
    if "E1" in jobs:
        cd = dict(counts_norm(jobs["E1"]["counts"]))["E1"]
        p = p_event(cd, "00") + p_event(cd, "11")
        u = jobs["E1"]["urteil"]
        ok = check("P", "E1 Bell P(00)+P(11)>=0.90", p >= 0.90, "%.4f" % p) and ok
        ok = check("U", "E1 urteil matches", close(p, u["wert"]) and u["gruen"] == (p >= 0.90)) and ok
    if "E2" in jobs:
        cd = dict(counts_norm(jobs["E2"]["counts"]))["E2"]
        p = p_event(cd, "000") + p_event(cd, "111")
        u = jobs["E2"]["urteil"]
        ok = check("P", "E2 GHZ-3 P(000)+P(111)>=0.80", p >= 0.80, "%.4f" % p) and ok
        ok = check("U", "E2 urteil matches", close(p, u["wert"]) and u["gruen"] == (p >= 0.80)) and ok
    if "E4" in jobs:
        cds = dict(counts_norm(jobs["E4"]["counts"]))
        bases = ["XX", "XY", "XZ", "YX", "YY", "YZ", "ZX", "ZY", "ZZ"]
        pa = {b: pauli(cds["E4-T%d" % (i + 1)]) for i, b in enumerate(bases)}
        F = (1 + pa["XX"] - pa["YY"] + pa["ZZ"]) / 4
        u = jobs["E4"]["urteil"]
        ok = check("P", "E4 fidelity F=(1+XX-YY+ZZ)/4>=0.80", F >= 0.80,
                   "F=%.4f XX=%.3f YY=%.3f ZZ=%.3f" % (F, pa["XX"], pa["YY"], pa["ZZ"])) and ok
        ok = check("U", "E4 urteil matches", close(F, u["wert"]) and u["gruen"] == (F >= 0.80)) and ok
    if "X1" in jobs:
        cn = counts_norm(jobs["X1"]["counts"])
        measured = [c.get("1", 0) / sum(c.values()) for _, c in cn]
        erw = jobs["X1"]["erwartung"]
        theory = [e for _, e in erw]
        # theory must equal sin^2(theta/2) on the exact pi/8 grid (published
        # theta/theory values are rounded to 3 decimals; snapping to the grid
        # avoids rounding artifacts, tolerance 5e-4 covers theory rounding)
        th_ok = True
        for t, e in erw:
            k = round(t / (math.pi / 8))
            exact = k * math.pi / 8
            if abs(t - exact) > 1e-3 or abs(e - math.sin(exact / 2) ** 2) > 5e-4:
                th_ok = False
        ok = check("P", "X1 theory==sin^2(theta/2) on pi/8 grid", th_ok) and ok
        r = rmse(measured, theory)
        u = jobs["X1"]["urteil"]
        ok = check("P", "X1 Rabi RMSE<0.08", r < 0.08, "RMSE=%.4f" % r) and ok
        ok = check("U", "X1 urteil matches", close(r, u["wert"], 2e-3) and u["gruen"] == (r < 0.08)) and ok
    if "X2" in jobs:
        cn = [c for _, c in counts_norm(jobs["X2"]["counts"])]
        x2seal = next((s for s in seals if "X2A" in json.dumps(s.get("erwartungen", {}))), {})
        erwA = (x2seal.get("erwartungen") or {}).get("X2A")
        if len(cn) == 16 and erwA:
            pA = [c.get("1", 0) / sum(c.values()) for c in cn[:8]]
            pB = [c.get("1", 0) / sum(c.values()) for c in cn[8:]]
            rA = rmse(pA, erwA)
            rB = rmse(pB, [0.5] * 8)
            vis = (max(pA) - min(pA)) / (max(pA) + min(pA))
            u = jobs["X2"]["urteil"]
            ok = check("P", "X2A interference RMSE<0.10", rA < 0.10, "RMSE=%.4f" % rA) and ok
            ok = check("P", "X2B which-path flat RMSE<0.05", rB < 0.05, "RMSE=%.4f" % rB) and ok
            ok = check("U", "X2 urteil matches", close(rA, u["X2A_RMSE"], 2e-3)
                       and close(rB, u["X2B_RMSE_gegen_0.5"], 2e-3)
                       and close(vis, u["X2B_Sichtbarkeit_X"], 2e-2),
                       "visibility=%.4f" % vis) and ok
        else:
            ok = check("P", "X2 structure (16 counts + seal curve)", False, "cannot recompute") and ok
    if "X3" in jobs:
        cn = counts_norm(jobs["X3"]["counts"])
        p11 = [c.get("11", 0) / sum(c.values()) for _, c in cn]
        r = rmse(p11, [0.25, 1.0, 0.25, 0.25])
        u = jobs["X3"]["urteil"]
        ok = check("P", "X3 Grover RMSE<0.12 + E3(k=1)>=0.55", r < 0.12 and p11[1] >= 0.55,
                   "P11=%s RMSE=%.4f" % ([round(p, 4) for p in p11], r)) and ok
        ok = check("U", "X3 urteil matches", close(r, u["wert"], 2e-3) and u["gruen"]) and ok
    ghz = [(int(x["experiment"].split("-")[1]), x) for x in j["jobs"] if x["experiment"].startswith("GHZ")]
    if ghz:
        Fs = []
        for n, x in sorted(ghz):
            cd = dict(counts_norm(x["counts"]))["all"]
            F = (cd.get("0" * n, 0) + cd.get("1" * n, 0)) / sum(cd.values())
            Fs.append(F)
            ok = check("U", "GHZ-%d F matches urteil" % n, close(F, x["urteil"]["wert"]), "%.4f" % F) and ok
        ok = check("P", "GHZ monotony (decoherence form)", all(a >= b for a, b in zip(Fs, Fs[1:])),
                   str([round(f, 4) for f in Fs])) and ok
    # T: seal timing BEFORE jobs
    def before(seal_id_prefix, exps):
        s = next((s for s in seals if str(s.get("siegel_id", "")).startswith(seal_id_prefix)), None)
        if not s:
            return check("T", "seal %s found" % seal_id_prefix, False)
        for e in exps:
            if e in jobs:
                ok = check("T", "seal %s before %s" % (seal_id_prefix, e),
                           s["zeit_utc"] < jobs[e]["zeit_utc"],
                           "%s < %s" % (s["zeit_utc"][:19], jobs[e]["zeit_utc"][:19]))
        return ok
    before("7c2cc41c", ["E1", "E2", "E4"])
    before("111bdbcf", ["X1"])
    before("7c0b43d9", ["X2", "X3"])
    before("caf4405b", ["GHZ-4", "GHZ-6", "GHZ-8", "GHZ-12"])
    # receipt hashes: format + honest limit
    for x in j["jobs"]:
        ok = check("J", "receipt_sha256 format " + x["experiment"],
                   bool(re.fullmatch(r"[0-9a-f]{64}", x.get("receipt_sha256", ""))),
                   "private anchor (operator-verifiable)") and ok
    return ok

# ---------------- O: oracle seal ----------------
def verify_oracle():
    reg = load("siegel_register.json")
    en = next((s for s in reg["seals"] if s.get("commit") == "M1_Orakel_EN"), None)
    if not en:
        return check("O", "EN seal entry exists", False)
    declared = re.findall(r"[0-9a-fA-F]{64}", en.get("inhalt", ""))
    actual = fsha("mining_en_oracle_USED.json")
    return check("O", "EN oracle hash == sealed hash (post-round publication)",
                 actual.lower() in [d.lower() for d in declared], actual[:16])

# ---------------- selftest ----------------
def selftest():
    assert counts_norm({"E1": {"00": 3, "11": 1}}) == [("E1", {"00": 3, "11": 1})]
    assert counts_norm([{"0": 1, "1": 3}]) == [("0", {"0": 1, "1": 3})]
    assert counts_norm({"00": 2, "11": 2}) == [("all", {"00": 2, "11": 2})]
    assert close(p_event({"00": 3, "11": 1}, "00"), 0.75)
    assert close(pauli({"00": 1, "11": 1, "01": 0, "10": 0}), 1.0)
    assert close(pauli({"01": 1, "10": 1}), -1.0)
    assert close(rmse([0.0, 1.0], [0.0, 1.0]), 0.0)
    assert close(rmse([0.1, 0.9], [0.0, 1.0]), 0.1)
    F = (1 + 0.8638 - (-0.8652) + 0.874) / 4
    assert close(F, 0.9008, 1e-4)
    print("SELFTEST OK (counts_norm/p_event/pauli/rmse/E4-formel)")

def main():
    if "--selftest" in sys.argv:
        selftest()
        return 0
    print("=== IRON1 ESFQ public verification (recomputed from raw data) ===")
    verify_hashes()
    verify_scores()
    verify_jobs()
    verify_oracle()
    failed = [r for r in RESULTS if not r["pass"]]
    print("\n=== %d checks, %d FAIL ===" % (len(RESULTS), len(failed)))
    if "--json" in sys.argv:
        print(json.dumps(RESULTS, indent=1))
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
