"""Baseline on the development slice (M=3, N=6, 2000 dev keys). Writes results/baseline/ once."""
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

from opf import all_opfs, derive_key, faithful_encrypt, pyope_decrypt, pyope_encrypt  # noqa: E402

M, N, KEYS = 3, 6, 2000


def main():
    out_dir = os.path.join(PKG, "results", "baseline")
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    started = time.time()
    funcs = all_opfs(M, N)
    faithful_counts = dict.fromkeys(funcs, 0)
    pyope_counts = dict.fromkeys(funcs, 0)
    depths, roundtrip_ok, increasing_ok = [], 0, 0
    for i in range(KEYS):
        key = derive_key("dev", i)
        f = tuple(faithful_encrypt(key, m, M, N, calls=depths) for m in range(1, M + 1))
        faithful_counts[f] += 1
        g = tuple(pyope_encrypt(key, m, M, N) for m in range(1, M + 1))
        pyope_counts[g] += 1
        roundtrip_ok += sum(pyope_decrypt(key, c, M, N) == m for m, c in zip(range(1, M + 1), g))
        increasing_ok += all(a < b for a, b in zip(g, g[1:]))
        if (i + 1) % 500 == 0:
            integrity.append_progress(progress, {"keys_done": i + 1, "seconds": round(time.time() - started, 2)})
    obs = [faithful_counts[f] for f in funcs]
    p = chisquare(obs).pvalue
    se4 = 4 * math.sqrt((1 / len(funcs)) * (1 - 1 / len(funcs)) / KEYS)
    max_dev = max(abs(o / KEYS - 1 / len(funcs)) for o in obs)
    result = {
        "M": M, "N": N, "keys": KEYS, "key_namespace": "dev",
        "faithful": {"counts": obs, "chisquare_p": p, "max_abs_dev": max_dev, "four_se": se4,
                     "all_present": min(obs) > 0, "max_depth": max(depths), "encryptions": len(depths)},
        "pyope": {"counts": [pyope_counts[f] for f in funcs], "roundtrip_ok": roundtrip_ok,
                  "roundtrip_total": KEYS * M, "increasing_ok": increasing_ok},
        "functions": [list(f) for f in funcs],
        "seconds": round(time.time() - started, 2),
    }
    result["tolerance_pass"] = bool(p >= 0.01 and result["faithful"]["all_present"] and max_dev <= se4
                                    and max(depths) <= math.ceil(math.log2(N)) + 1
                                    and roundtrip_ok == KEYS * M and increasing_ok == KEYS)
    with integrity.open_new(os.path.join(out_dir, "baseline.json")) as fh:
        json.dump(result, fh, indent=1)
    print(json.dumps({k: result[k] for k in ("faithful", "pyope", "tolerance_pass", "seconds")}, indent=1))


if __name__ == "__main__":
    main()
