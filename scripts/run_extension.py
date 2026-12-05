"""Sealed extension run (PROTOCOL.md). Checks the seal, refuses to overwrite, writes results/extension/ once."""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.expanduser("~/workspace/Personal/professor-research/toolkit"))

from prt import integrity  # noqa: E402
from scipy.stats import chisquare  # noqa: E402

from opf import (ENCRYPTORS, all_opfs, derive_key, faithful_encrypt,  # noqa: E402
                 pyope_ideal_distribution)

CELLS = [(3, 6), (4, 8), (5, 10)]
KEYS = 20000
NAMESPACE = "eval"
ALPHA = 0.001


def pooled_gof(observed, expected, min_expected=5.0):
    """Chi-square goodness of fit; cells with expected count below min_expected are pooled into one."""
    obs, exp, po, pe = [], [], 0, 0.0
    for o, e in zip(observed, expected):
        if e < min_expected:
            po, pe = po + o, pe + e
        else:
            obs.append(o)
            exp.append(e)
    if pe > 0:
        obs.append(po)
        exp.append(pe)
    scale = sum(obs) / sum(exp)
    return float(chisquare(obs, [e * scale for e in exp]).pvalue), len(obs)


def run_cell(M, N, progress):
    funcs = all_opfs(M, N)
    K = len(funcs)
    ideal = pyope_ideal_distribution(M, N)
    ideal_p = [float(ideal.get(f, 0)) for f in funcs]
    zero_set = {f for f, p in zip(funcs, ideal_p) if p == 0}
    counts = {arm: dict.fromkeys(funcs, 0) for arm in ENCRYPTORS}
    depths = []
    for i in range(KEYS):
        key = derive_key(NAMESPACE, i)
        for arm, enc in ENCRYPTORS.items():
            if arm == "faithful":
                f = tuple(faithful_encrypt(key, m, M, N, calls=depths) for m in range(1, M + 1))
            else:
                f = tuple(enc(key, m, M, N) for m in range(1, M + 1))
            counts[arm][f] += 1
        if (i + 1) % 2000 == 0:
            integrity.append_progress(progress, {"cell": [M, N], "keys_done": i + 1, "t": time.time()})
    out = {"M": M, "N": N, "functions": K, "keys": KEYS, "zero_set_size": len(zero_set),
           "zero_set_uniform_mass": len(zero_set) / K, "arms": {}}
    for arm in ENCRYPTORS:
        obs = [counts[arm][f] for f in funcs]
        nz_obs = [o for o, p in zip(obs, ideal_p) if p > 0]
        nz_exp = [p * KEYS for p in ideal_p if p > 0]
        p_ideal, bins_ideal = pooled_gof(nz_obs, nz_exp)
        p_unif, bins_unif = pooled_gof(obs, [KEYS / K] * K)
        z = sum(counts[arm][f] for f in zero_set)
        out["arms"][arm] = {"counts": obs, "zero_set_count": z, "zero_set_mass": z / KEYS,
                            "gof_vs_ideal_model_p": p_ideal, "gof_vs_ideal_bins": bins_ideal,
                            "gof_vs_uniform_p": p_unif, "gof_vs_uniform_bins": bins_unif}
    se = math.sqrt(out["zero_set_uniform_mass"] * (1 - out["zero_set_uniform_mass"]) / KEYS)
    fa, py, ps = out["arms"]["faithful"], out["arms"]["pyope"], out["arms"]["pyope_sep"]
    out["faithful_depth_max"] = max(depths)
    out["depth_bound"] = math.ceil(math.log2(N)) + 1
    out["faithful_depth_mean"] = sum(depths) / len(depths)
    out["checks"] = {
        "mechanism_zero_set_pyope": py["zero_set_count"] == 0 and ps["zero_set_count"] == 0,
        "mechanism_zero_set_faithful": abs(fa["zero_set_mass"] - out["zero_set_uniform_mass"]) <= 4 * se,
        "faithful_uniform": fa["gof_vs_uniform_p"] >= ALPHA,
        "pyope_sep_fits_ideal": ps["gof_vs_ideal_model_p"] >= ALPHA,
        "pyope_rejects_ideal": py["gof_vs_ideal_model_p"] < ALPHA,
    }
    return out


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    out_dir = os.path.join(PKG, "results", "extension")
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    for M, N in CELLS:
        res = run_cell(M, N, progress)
        with integrity.open_new(os.path.join(out_dir, f"cell-M{M}-N{N}.json")) as fh:
            json.dump(res, fh, indent=1)
        print(json.dumps({"cell": [M, N], "checks": res["checks"]}))


if __name__ == "__main__":
    main()
