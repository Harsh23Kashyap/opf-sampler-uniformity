"""Order-preserving function samplers on D = [1..M], R = [1..N].

faithful_*: Figure 1 / Figure 2 of ePrint 2012/624 (LazySample with TapeGen keyed on (D, R, bit, value),
exact hypergeometric and exact uniform draws by rejection from the tape).
pyope_*: the pyope 0.2.2 library, unchanged.
pyope_ideal_distribution: pyope's control flow with exact HG and ideal coins, computed in closed form.
"""
import hashlib
import hmac
import math
from fractions import Fraction
from itertools import combinations

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
from cryptography.hazmat.primitives.ciphers.modes import CTR


def derive_key(namespace, index):
    return hashlib.sha256(f"{namespace}|{index}".encode()).digest()


class Tape:
    """HMAC-SHA256 derives a per-input AES key; AES-CTR on zeros gives the coin stream."""

    def __init__(self, key, label):
        sub = hmac.new(key, label, hashlib.sha256).digest()
        self._enc = Cipher(algorithms.AES(sub), CTR(b"\x00" * 16)).encryptor()
        self._buf = 0
        self._bits = 0

    def bits(self, k):
        while self._bits < k:
            self._buf = (self._buf << 128) | int.from_bytes(self._enc.update(b"\x00" * 16), "big")
            self._bits += 128
        self._bits -= k
        out = self._buf >> self._bits
        self._buf &= (1 << self._bits) - 1
        return out

    def below(self, n):
        """Uniform integer in [0, n) by rejection."""
        k = max(1, (n - 1).bit_length())
        while True:
            v = self.bits(k)
            if v < n:
                return v


def hg_exact(tape, M, N, y):
    """Number of the M chosen points among the first y of N, drawn exactly (equation (1))."""
    total = math.comb(N, M)
    u = tape.below(total)
    acc = 0
    for k in range(max(0, M - (N - y)), min(M, y) + 1):
        acc += math.comb(y, k) * math.comb(N - y, M - k)
        if u < acc:
            return k
    raise AssertionError("cumulative count did not reach C(N, M)")


def _label(d, M, r, N, bit, value):
    return f"{d},{M},{r},{N},{bit},{value}".encode()


def faithful_encrypt(key, m, M, N, d=0, r=0, calls=None):
    """Figure 2 EncHG on D = [d+1..d+M], R = [r+1..r+N]."""
    depth = 0
    while True:
        depth += 1
        if M == 1:
            if calls is not None:
                calls.append(depth)
            return r + 1 + Tape(key, _label(d, M, r, N, 1, m)).below(N)
        y = r + math.ceil(N / 2)
        x = d + hg_exact(Tape(key, _label(d, M, r, N, 0, y)), M, N, y - r)
        if m <= x:
            M, N = x - d, y - r
        else:
            M, N, d, r = d + M - x, r + N - y, x, y


def pyope_encrypt(key, m, M, N):
    from pyope.ope import OPE, ValueRange
    return OPE(key, ValueRange(1, M), ValueRange(1, N)).encrypt(m)


def pyope_decrypt(key, c, M, N):
    from pyope.ope import OPE, ValueRange
    return OPE(key, ValueRange(1, M), ValueRange(1, N)).decrypt(c)


def _separated_cls():
    from pyope.ope import OPE

    class SeparatedOPE(OPE):
        """pyope with one change: leaf and inner-node tapes get distinct labels, so a plaintext m and a midpoint m
        no longer share coins."""

        def encrypt_recursive(self, plaintext, in_range, out_range):
            self._tag = "L" if in_range.size() == 1 else "I"
            return OPE.encrypt_recursive(self, plaintext, in_range, out_range)

        def tape_gen(self, data):
            return OPE.tape_gen(self, self._tag + str(data))

    return SeparatedOPE


def pyope_sep_encrypt(key, m, M, N):
    from pyope.ope import ValueRange
    return _separated_cls()(key, ValueRange(1, M), ValueRange(1, N)).encrypt(m)


ENCRYPTORS = {"pyope": pyope_encrypt, "pyope_sep": pyope_sep_encrypt, "faithful": faithful_encrypt}


def sample_opf(name, key, M, N):
    enc = ENCRYPTORS[name]
    return tuple(enc(key, m, M, N) for m in range(1, M + 1))


def all_opfs(M, N):
    return list(combinations(range(1, N + 1), M))


def _hg_pmf(M, N, y):
    total = math.comb(N, M)
    return {k: Fraction(math.comb(y, k) * math.comb(N - y, M - k), total)
            for k in range(max(0, M - (N - y)), min(M, y) + 1)}


def _uniform_halving(lo, hi):
    """pyope stat.sample_uniform with ideal coins: floor-midpoint halving, one coin per split."""
    if lo == hi:
        return {lo: Fraction(1)}
    mid = (lo + hi) // 2
    out = {}
    for half in (_uniform_halving(lo, mid), _uniform_halving(mid + 1, hi)):
        for v, p in half.items():
            out[v] = out.get(v, 0) + p / 2
    return out


def pyope_ideal_distribution(M, N):
    """Exact distribution over OPFs of pyope's recursion, assuming exact HG and independent ideal coins."""

    def rec(d_lo, d_hi, r_lo, r_hi):
        size_in, size_out = d_hi - d_lo + 1, r_hi - r_lo + 1
        if size_in == 1:
            return {(v,): p for v, p in _uniform_halving(r_lo, r_hi).items()}
        mid = r_lo - 1 + math.ceil(size_out / 2)
        if size_in == size_out:
            branches = {mid - r_lo + 1: Fraction(1)}
        else:
            branches = _hg_pmf(size_in, size_out, mid - r_lo + 1)
        out = {}
        for k, pk in branches.items():
            x = d_lo if k == 0 else d_lo + k - 1
            left = rec(d_lo, x, r_lo, mid)
            right = rec(x + 1, d_hi, mid + 1, r_hi) if x < d_hi else {(): Fraction(1)}
            for a, pa in left.items():
                for b, pb in right.items():
                    out[a + b] = out.get(a + b, 0) + pk * pa * pb
        return out

    return rec(1, M, 1, N)
