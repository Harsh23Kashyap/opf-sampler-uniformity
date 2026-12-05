"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys
from itertools import combinations

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    for cell in data["cells"]:
        d = json.load(open(os.path.join(PKG, cell["source"])))
        funcs = [list(f) for f in combinations(range(1, cell["N"] + 1), cell["M"])]
        if [r["f"] for r in cell["rows"]] != funcs:
            problems.append(f"{cell['source']}: function order differs")
        for arm, rec in cell["arms"].items():
            if [r[arm] for r in cell["rows"]] != d["arms"][arm]["counts"]:
                problems.append(f"{cell['source']}: {arm} counts differ")
            for k, v in rec.items():
                if d["arms"][arm][k] != v:
                    problems.append(f"{cell['source']}: {arm} {k} differs")
        if sum(r["zero"] for r in cell["rows"]) != d["zero_set_size"] or cell["keys"] != d["keys"]:
            problems.append(f"{cell['source']}: zero set size or keys differ")
        if abs(sum(r["model_expected"] for r in cell["rows"]) - d["keys"]) > 0.05 * len(funcs):
            problems.append(f"{cell['source']}: model expectations do not sum to the key count")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
