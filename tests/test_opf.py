import json
import math
import os
import subprocess
import sys
from fractions import Fraction

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

from opf import (ENCRYPTORS, Tape, _uniform_halving, all_opfs, derive_key,  # noqa: E402
                 hg_exact, pyope_decrypt, pyope_ideal_distribution)
from run_extension import pooled_gof  # noqa: E402


def test_every_arm_is_order_preserving():
    for name, enc in ENCRYPTORS.items():
        for i in range(30):
            key = derive_key("test", i)
            f = [enc(key, m, 5, 10) for m in range(1, 6)]
            assert all(1 <= c <= 10 for c in f), name
            assert all(a < b for a, b in zip(f, f[1:])), name


def test_pyope_round_trip():
    key = derive_key("test", 0)
    for m in range(1, 5):
        assert pyope_decrypt(key, ENCRYPTORS["pyope"](key, m, 4, 8), 4, 8) == m


def test_ideal_model_sums_to_one_and_has_hg_zero_hole():
    d = pyope_ideal_distribution(3, 6)
    assert sum(d.values()) == 1
    assert d.get((4, 5, 6), 0) == 0
    assert set(d) <= set(all_opfs(3, 6))


def test_halving_is_not_uniform_on_three():
    assert _uniform_halving(1, 3) == {1: Fraction(1, 4), 2: Fraction(1, 4), 3: Fraction(1, 2)}


def test_hg_exact_support():
    t = Tape(b"k" * 32, b"x")
    for _ in range(200):
        k = hg_exact(t, 3, 6, 3)
        assert 0 <= k <= 3


def test_faithful_depth_bound():
    calls = []
    for i in range(50):
        ENCRYPTORS["faithful"](derive_key("test", i), 2, 3, 6, calls=calls)
    assert max(calls) <= math.ceil(math.log2(6)) + 1


def test_pooled_gof_pools_small_cells():
    p, bins = pooled_gof([10, 10, 1, 1], [10, 10, 1, 1])
    assert bins == 3 and p > 0.9


def test_seal_covers_runner():
    freeze = os.path.join(PKG, "results", "freeze.json")
    out = os.path.join(PKG, "results", "extension")
    if not os.path.exists(freeze) or os.path.exists(out):
        return
    with open(freeze) as f:
        sealed = json.load(f)["files"]
    assert "scripts/run_extension.py" in sealed


def test_runner_refuses_to_overwrite():
    src = open(os.path.join(PKG, "scripts", "run_extension.py")).read()
    assert "refusing to overwrite" in src and "check_seal" in src
    base = open(os.path.join(PKG, "scripts", "run_baseline.py")).read()
    assert "refusing to overwrite" in base


def test_baseline_runner_exits_when_output_exists():
    if not os.path.exists(os.path.join(PKG, "results", "baseline")):
        return
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_baseline.py")], capture_output=True, text=True)
    assert r.returncode != 0 and "refusing to overwrite" in r.stderr
