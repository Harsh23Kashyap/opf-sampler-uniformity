"""Independent validator for results/extension/ (does not import src/ or scripts/).

Inputs: the three cell files, PROTOCOL.md and results/freeze.json. The closed-form model is rebuilt here from
the PROTOCOL.md description and the pyope 0.2.2 source (exact HG, HG draw of 0 sent to in_range.start,
floor-midpoint leaf halving, independent coins per node). Chi-square uses the PROTOCOL.md pooling rule.
Usage: python validate/validate_extension.py [results_dir] [out_json]
"""
import copy
import hashlib
import json
import math
import os
import sys
from fractions import Fraction
from itertools import combinations
from math import comb

from scipy.stats import chi2

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELLS = [(3, 6), (4, 8), (5, 10)]
KEYS = 20000
ALPHA = 0.001
ARMS = ["pyope", "pyope_sep", "faithful"]


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def leaf_dist(lo, hi):
    """pyope sample_uniform: halve [lo, hi] at floor((lo+hi)/2) with one fair coin per step."""
    if lo == hi:
        return {lo: Fraction(1)}
    mid = (lo + hi) // 2
    out = {}
    for half in (leaf_dist(lo, mid), leaf_dist(mid + 1, hi)):
        for c, p in half.items():
            out[c] = out.get(c, 0) + p / 2
    return out


def model(in_lo, in_hi, out_lo, out_hi):
    """Distribution over ciphertext tuples for plaintexts in_lo..in_hi, independent ideal coins per node."""
    m = in_hi - in_lo + 1
    n = out_hi - out_lo + 1
    if m == 0:
        return {(): Fraction(1)}
    if m == 1:
        return {(c,): p for c, p in leaf_dist(out_lo, out_hi).items()}
    y = (n + 1) // 2
    mid = out_lo - 1 + y
    if m == n:
        splits = {y: Fraction(1)}
    else:
        splits = {}
        for k in range(0, min(m, y) + 1):
            if m - k > n - y:
                continue
            p = Fraction(comb(y, k) * comb(n - y, m - k), comb(n, m))
            kk = max(k, 1)  # HG draw of 0 returns in_range.start
            splits[kk] = splits.get(kk, 0) + p
    out = {}
    for k, pk in splits.items():
        left = model(in_lo, in_lo + k - 1, out_lo, mid)
        right = model(in_lo + k, in_hi, mid + 1, out_hi)
        for lt, pl in left.items():
            for rt, pr in right.items():
                t = lt + rt
                out[t] = out.get(t, 0) + pk * pl * pr
    return out


def pooled_p(obs, exp, min_expected=5.0):
    o2, e2, po, pe = [], [], 0, 0.0
    for o, e in zip(obs, exp):
        if e < min_expected:
            po, pe = po + o, pe + e
        else:
            o2.append(o)
            e2.append(e)
    if pe > 0:
        o2.append(po)
        e2.append(pe)
    scale = sum(o2) / sum(e2)
    e2 = [e * scale for e in e2]
    stat = sum((o - e) ** 2 / e for o, e in zip(o2, e2))
    return float(chi2.sf(stat, len(o2) - 1)), len(o2)


def p_close(a, b):
    if a < 1e-300 and b < 1e-300:
        return True
    return math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-12)


def check_cell(d, M, N, mdl):
    """Return a list of (name, ok, detail) for one cell record."""
    res = []
    funcs = list(combinations(range(1, N + 1), M))
    K = len(funcs)
    probs = [float(mdl.get(f, 0)) for f in funcs]
    zero = [i for i, p in enumerate(probs) if p == 0]
    res.append(("identity M N keys", d["M"] == M and d["N"] == N and d["keys"] == KEYS, f"M={d['M']} N={d['N']} keys={d['keys']}"))
    res.append(("functions = C(N,M)", d["functions"] == K == comb(N, M), f"{d['functions']} vs {K}"))
    res.append(("model sums to 1", sum(mdl.values()) == 1 and set(mdl) <= set(funcs), "exact Fraction sum"))
    res.append(("zero_set_size", d["zero_set_size"] == len(zero), f"{d['zero_set_size']} vs {len(zero)}"))
    res.append(("zero_set_uniform_mass", math.isclose(d["zero_set_uniform_mass"], len(zero) / K), f"{len(zero)}/{K}"))
    res.append(("arm labels", sorted(d["arms"]) == sorted(ARMS), str(sorted(d["arms"]))))
    rec = {}
    for arm in ARMS:
        a = d["arms"][arm]
        c = a["counts"]
        ok_len = len(c) == K and all(isinstance(x, int) and x >= 0 for x in c)
        res.append((f"{arm} counts length and type", ok_len, f"len {len(c)}"))
        res.append((f"{arm} counts sum to keys", sum(c) == KEYS, f"{sum(c)} of {KEYS}"))
        z = sum(c[i] for i in zero)
        res.append((f"{arm} zero_set_count", a["zero_set_count"] == z, f"{a['zero_set_count']} vs {z}"))
        res.append((f"{arm} zero_set_mass", math.isclose(a["zero_set_mass"], z / KEYS), f"{z}/{KEYS}"))
        nz_o = [x for x, p in zip(c, probs) if p > 0]
        nz_e = [p * KEYS for p in probs if p > 0]
        pi, bi = pooled_p(nz_o, nz_e)
        pu, bu = pooled_p(c, [KEYS / K] * K)
        res.append((f"{arm} gof_vs_ideal_model_p", p_close(a["gof_vs_ideal_model_p"], pi) and a["gof_vs_ideal_bins"] == bi,
                    f"reported {a['gof_vs_ideal_model_p']:.6g} bins {a['gof_vs_ideal_bins']}, recomputed {pi:.6g} bins {bi}"))
        res.append((f"{arm} gof_vs_uniform_p", p_close(a["gof_vs_uniform_p"], pu) and a["gof_vs_uniform_bins"] == bu,
                    f"reported {a['gof_vs_uniform_p']:.6g} bins {a['gof_vs_uniform_bins']}, recomputed {pu:.6g} bins {bu}"))
        rec[arm] = {"zero_set_count": z, "p_ideal": pi, "p_uniform": pu}
    # Mechanism: pyope never outputs a model-zero OPF (independent of the model, a check on the HG zero branch).
    se = math.sqrt((len(zero) / K) * (1 - len(zero) / K) / KEYS)
    fz = rec["faithful"]["zero_set_count"] / KEYS
    checks = {
        "mechanism_zero_set_pyope": rec["pyope"]["zero_set_count"] == 0 and rec["pyope_sep"]["zero_set_count"] == 0,
        "mechanism_zero_set_faithful": abs(fz - len(zero) / K) <= 4 * se,
        "faithful_uniform": rec["faithful"]["p_uniform"] >= ALPHA,
        "pyope_sep_fits_ideal": rec["pyope_sep"]["p_ideal"] >= ALPHA,
        "pyope_rejects_ideal": rec["pyope"]["p_ideal"] < ALPHA,
    }
    res.append(("reported checks match recomputed", d["checks"] == checks, json.dumps(checks)))
    bound = math.ceil(math.log2(N)) + 1
    res.append(("depth_bound = ceil(log2 N)+1", d["depth_bound"] == bound, f"{d['depth_bound']} vs {bound}"))
    res.append(("faithful depth within bound", 1 <= d["faithful_depth_mean"] <= d["faithful_depth_max"] <= bound,
                f"max {d['faithful_depth_max']}, mean {d['faithful_depth_mean']} (per-key depths not in raw output; not recomputable)"))
    return res, rec, checks


def validate(cells, models):
    allres, recomputed = [], {}
    for (M, N), d in zip(CELLS, cells):
        res, rec, checks = check_cell(d, M, N, models[(M, N)])
        allres += [(f"M{M}N{N} {n}", ok, det) for n, ok, det in res]
        recomputed[f"M{M}-N{N}"] = {
            "pyope_in_Z": rec["pyope"]["zero_set_count"], "pyope_sep_in_Z": rec["pyope_sep"]["zero_set_count"],
            "faithful_in_Z": rec["faithful"]["zero_set_count"], "keys": KEYS,
            "pyope_p_vs_model": rec["pyope"]["p_ideal"], "pyope_sep_p_vs_model": rec["pyope_sep"]["p_ideal"],
            "faithful_p_vs_uniform": rec["faithful"]["p_uniform"],
            "H1_supported": checks["mechanism_zero_set_pyope"] and checks["mechanism_zero_set_faithful"],
            "H2_supported": checks["pyope_sep_fits_ideal"] and checks["pyope_rejects_ideal"],
            "control_failure": not checks["faithful_uniform"],
        }
    return allres, recomputed


def corruptions(cells):
    """Planted corruptions; each must make validate() report at least one failed check."""
    out = []

    def mk(name, fn):
        c = copy.deepcopy(cells)
        fn(c)
        out.append((name, c))

    def reorder(c):  # swap the largest and smallest pyope_sep counts at (5,10)
        x = c[2]["arms"]["pyope_sep"]["counts"]
        i, j = x.index(max(x)), x.index(min(x))
        x[i], x[j] = x[j], x[i]
    mk("reorder: swap two pyope_sep counts at (5,10)", reorder)
    mk("score change: pyope_sep model p at (3,6) set to 0.0005",
       lambda c: c[0]["arms"]["pyope_sep"].__setitem__("gof_vs_ideal_model_p", 0.0005))

    def membership(c):  # move 50 keys from a nonzero function into a model-zero function for pyope at (4,8)
        x = c[1]["arms"]["pyope"]["counts"]
        funcs = list(combinations(range(1, 9), 4))
        mdl = MODELS[(4, 8)]
        zi = next(i for i, f in enumerate(funcs) if mdl.get(f, 0) == 0)
        nz = max(range(len(x)), key=lambda i: x[i])
        x[nz] -= 50
        x[zi] += 50
    mk("membership change: 50 pyope keys moved into Z at (4,8)", membership)
    mk("membership change: one key dropped from faithful at (3,6)",
       lambda c: c[0]["arms"]["faithful"]["counts"].__setitem__(0, c[0]["arms"]["faithful"]["counts"][0] - 1))

    def flip(c):  # swap the pyope and pyope_sep labels at (3,6)
        a = c[0]["arms"]
        a["pyope"], a["pyope_sep"] = a["pyope_sep"], a["pyope"]
    mk("label flip: pyope and pyope_sep swapped at (3,6)", flip)
    mk("check flip: pyope_rejects_ideal set false at (5,10)",
       lambda c: c[2]["checks"].__setitem__("pyope_rejects_ideal", False))
    return out


MODELS = {}


def main():
    rdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results", "extension-validation.json")
    for M, N in CELLS:
        MODELS[(M, N)] = model(1, M, 1, N)
    paths = [os.path.join(rdir, f"cell-M{M}-N{N}.json") for M, N in CELLS]
    cells = [json.load(open(p)) for p in paths]
    inputs = {os.path.relpath(p, PKG): sha256(p) for p in paths}
    checks, recomputed = validate(cells, MODELS)
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    for rel, digest in sorted(freeze["files"].items()):
        cur = sha256(os.path.join(PKG, rel))
        checks.append((f"seal hash {rel}", cur == digest, cur[:16]))
    inputs["results/freeze.json"] = sha256(os.path.join(PKG, "results", "freeze.json"))
    ctests = []
    for name, bad in corruptions(cells):
        r, _ = validate(bad, MODELS)
        failed = [n for n, ok, _ in r if not ok]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})
    rec = {
        "validator": "validate/validate_extension.py",
        "inputs": inputs,
        "passed": all(ok for _, ok, _ in checks) and all(t["rejected"] for t in ctests),
        "checks": [{"name": n, "ok": bool(ok), "detail": det} for n, ok, det in checks],
        "corruption_tests": ctests,
        "recomputed": {"primary_endpoint": recomputed},
        "not_recomputed": ["faithful_depth_max and faithful_depth_mean: per-key depths are not in the raw output; only bound consistency checked"],
    }
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "checks": len(checks), "failed": [n for n, ok, _ in checks if not ok],
                      "corruptions_rejected": sum(t["rejected"] for t in ctests), "of": len(ctests)}))


if __name__ == "__main__":
    main()
