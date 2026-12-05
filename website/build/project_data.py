"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed.

Model expectations come from the independent validator's closed-form model (validate/validate_extension.py),
which passed 87 of 87 checks; it imports scipy, so run this with environment/.venv/bin/python.
"""
import hashlib
import importlib.util
import json
import os
from itertools import combinations
from math import comb

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
CELLS = [(3, 6), (4, 8), (5, 10)]
ARMS = ["faithful", "pyope", "pyope_sep"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def validator():
    spec = importlib.util.spec_from_file_location("validator", os.path.join(PKG, "validate", "validate_extension.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cell_record(M, N, model_fn):
    rel = f"results/extension/cell-M{M}-N{N}.json"
    d = json.load(open(os.path.join(PKG, rel)))
    funcs = list(combinations(range(1, N + 1), M))
    assert d["functions"] == len(funcs) == comb(N, M)
    mdl = model_fn(1, M, 1, N)
    keys = d["keys"]
    rows = []
    for i, f in enumerate(funcs):
        p = mdl.get(f, 0)
        rows.append({"f": list(f), "zero": p == 0, "model_expected": round(float(p) * keys, 1),
                     **{a: d["arms"][a]["counts"][i] for a in ARMS}})
    arms = {a: {k: d["arms"][a][k] for k in ("zero_set_count", "gof_vs_ideal_model_p", "gof_vs_uniform_p")} for a in ARMS}
    return {"M": M, "N": N, "source": rel, "keys": keys, "functions": len(funcs), "zero_set_size": d["zero_set_size"],
            "uniform_expected": round(keys / len(funcs), 1), "arms": arms, "rows": rows}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    model_fn = validator().model
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "cells": [cell_record(M, N, model_fn) for M, N in CELLS]}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
