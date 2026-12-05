"""Check an exported evidence file against website/dist/data.json. Usage: python3 website/tools/check_export.py <file>"""
import json
import os
import sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist", "data.json")


def main(path):
    ex = json.load(open(path))
    data = json.load(open(DATA))
    problems = []
    for key in ("schema", "package_version", "data_sha256"):
        if ex.get(key) != data.get(key):
            problems.append(f"{key} does not match data.json")
    ids = {c["id"] for c in data["claims"]}
    if not ex.get("claim_ids") or not set(ex["claim_ids"]) <= ids:
        problems.append("claim_ids missing or unknown")
    s = ex.get("setting", {})
    cell = next((c for c in data["cells"] if c["M"] == s.get("M") and c["N"] == s.get("N")), None)
    if cell is None:
        problems.append("setting not in data.json")
    else:
        if s.get("source") != cell["source"] or s.get("keys") != cell["keys"] or ex.get("uniform_expected") != cell["uniform_expected"]:
            problems.append("setting fields differ from data.json")
        rows = {tuple(r["f"]): r for r in cell["rows"]}
        for part in ("selected", "pinned"):
            item = ex.get(part)
            if item is None and part == "pinned":
                continue
            row = rows.get(tuple(item.get("function", []))) if item else None
            if row is None:
                problems.append(f"{part}: function not in this setting")
                continue
            if item["counts"] != {a: row[a] for a in ("faithful", "pyope", "pyope_sep")} or item["in_zero_set"] != row["zero"] or item["model_expected"] != row["model_expected"]:
                problems.append(f"{part}: values differ from data.json")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
