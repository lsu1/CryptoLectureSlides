"""Worked examples for Lecture 05: attacks on block ciphers and the birthday attack.

Every number on the slides comes from this file. Run it directly to check them all.

Toy ciphers
- T_k: an 8-bit block cipher with a 4-bit key, built from the Lecture 02 toy S-box.
  It is a teaching stand-in for DES in the brute-force and meet-in-the-middle examples.
- g(x) = S(x) XOR x on 4-bit values: the toy analogue of AES_a(x) XOR x in the birthday attack.
"""
import itertools
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT.parent / 'lecture02'))
sys.path.append(str(ROOT.parent / 'lecture03'))
from crypto_examples import TOY_SBOX  # noqa: E402
from aes_trace import SBOX as AES_SBOX  # noqa: E402

S = list(TOY_SBOX)
S_INV = [S.index(v) for v in range(16)]


def h(x, digits=2):
    return f'{x:0{digits}X}'


# ------------------------------------------------------------------ 8-bit toy cipher
def rotl8(v, r):
    return ((v << r) | (v >> (8 - r))) & 0xFF


def rotr8(v, r):
    return ((v >> r) | (v << (8 - r))) & 0xFF


def sub_byte(u, box=S):
    return box[u >> 4] << 4 | box[u & 15]


def round_keys(k):
    """Three 8-bit round keys from one 4-bit key k."""
    k0 = k << 4 | k
    return k0, k0 ^ 0x5A, rotl8(k0, 3)


def T(k, x):
    """Two-round toy SPN: XOR, S-boxes, rotate by 3, XOR, S-boxes, XOR."""
    k0, k1, k2 = round_keys(k)
    return sub_byte(rotl8(sub_byte(x ^ k0), 3) ^ k1) ^ k2


def T_inv(k, y):
    k0, k1, k2 = round_keys(k)
    return sub_byte(rotr8(sub_byte(y ^ k2, S_INV) ^ k1, 3), S_INV) ^ k0


def double(k1, k2, x):
    return T(k2, T(k1, x))


# The running example: Double-T with K1 = A, K2 = 6; plaintexts are the ASCII letters N and O.
K1, K2 = 0xA, 0x6
P1, P2 = 0x4E, 0x4F                      # "N", "O"
C1, C2 = double(K1, K2, P1), double(K1, K2, P2)

# Brute force on single T: how many of the 16 keys pass one pair (P1, T_k(P1))?
SINGLE_KEY = 0xA
SINGLE_C = T(SINGLE_KEY, P1)
SINGLE_PASS = [k for k in range(16) if T(k, P1) == SINGLE_C]

# Meet-in-the-middle tables for (P1, C1).
TABLE1 = [(k, T(k, P1)) for k in range(16)]          # (key guess, A = T_k(P1))
TABLE2 = [(k, T_inv(k, C1)) for k in range(16)]      # (key guess, B = T_k^{-1}(C1))
CANDIDATES = sorted((a, b) for a, A in TABLE1 for b, B in TABLE2 if A == B)
SURVIVORS = [(a, b) for a, b in CANDIDATES if double(a, b, P2) == C2]
# The same candidates found by brute force over all 256 key pairs.
BRUTE_PASS_1 = [(a, b) for a in range(16) for b in range(16) if double(a, b, P1) == C1]
BRUTE_PASS_2 = [(a, b) for a, b in BRUTE_PASS_1 if double(a, b, P2) == C2]


def average_false_keys():
    """Exhaustive averages over keys and plaintexts, compared with the random-cipher estimate."""
    single = sum(1 for k in range(16) for p in range(256) for kk in range(16)
                 if kk != k and T(kk, p) == T(k, p)) / (16 * 256)
    tot = n = 0
    for a, b in itertools.product(range(16), repeat=2):
        for p in range(0, 256, 51):
            c = double(a, b, p)
            tot += sum(1 for x in range(16) for y in range(16) if (x, y) != (a, b) and double(x, y, p) == c)
            n += 1
    return single, tot / n


# ------------------------------------------------------- brute-force and MITM counting
CIPHERS = [('DES', 56, 64), ('AES-128', 128, 128), ('AES-192', 192, 128), ('AES-256', 256, 128)]


def false_key_exponent(k, n, t):
    """log2 of the expected number of wrong keys passing t pairs: about 2^(k - n t)."""
    return k - n * t


def pairs_needed(k, n):
    t = 1
    while false_key_exponent(k, n, t) >= 0:
        t += 1
    return t


DOUBLE_DES = dict(k=56, n=64, table=56, pairs=112, candidates=112 - 64, after_second=112 - 128)
DOUBLE_AES = dict(k=128, n=128, candidates=256 - 128, after_second=256 - 256, after_third=256 - 384)

# ------------------------------------------------------------------ algebraic example
PRIME = 17
EQUATIONS = [  # coefficients of (x^2, xy, y^2, x, y) and the right-hand side, from the reference deck
    ((1, 1, 0, 0, 1), 16),
    ((1, 0, 1, 1, 1), 1),
    ((2, 3, 0, 0, 1), 9),
    ((1, 0, 1, 4, 1), 16),
    ((1, 2, 0, 0, 5), 11),
]


def monomials(x, y, p=PRIME):
    return ((x * x) % p, (x * y) % p, (y * y) % p, x % p, y % p)


def satisfies(x, y, eqs=EQUATIONS, p=PRIME):
    z = monomials(x, y, p)
    return all(sum(a * b for a, b in zip(coef, z)) % p == rhs for coef, rhs in eqs)


BRUTE_SOLUTIONS_2 = [(x, y) for x in range(PRIME) for y in range(PRIME) if satisfies(x, y, EQUATIONS[:2])]
BRUTE_SOLUTIONS_5 = [(x, y) for x in range(PRIME) for y in range(PRIME) if satisfies(x, y)]


def solve_mod(eqs, p=PRIME):
    """Gaussian elimination mod p for a square system with a unique solution."""
    n = len(eqs)
    m = [list(c) + [r] for c, r in eqs]
    for col in range(n):
        piv = next(r for r in range(col, n) if m[r][col] % p)
        m[col], m[piv] = m[piv], m[col]
        inv = pow(m[col][col], -1, p)
        m[col] = [v * inv % p for v in m[col]]
        for r in range(n):
            if r != col and m[r][col]:
                f = m[r][col]
                m[r] = [(a - f * b) % p for a, b in zip(m[r], m[col])]
    return tuple(row[-1] for row in m)


Z = solve_mod(EQUATIONS)
# The hand elimination shown on the slide.
HAND = dict(
    z4=(16 - 1) * pow(3, -1, PRIME) % PRIME,            # (9) - (7): 3 z4 = 15
    a=(9 - 2 * 16) % PRIME,                             # (8) - 2(6): z2 - z5 = a
    b=(11 - 16) % PRIME,                                # (10) - (6): z2 + 4 z5 = b
)
HAND['z5'] = (HAND['b'] - HAND['a']) * pow(5, -1, PRIME) % PRIME   # subtract: 5 z5 = b - a
HAND['z2'] = (HAND['a'] + HAND['z5']) % PRIME
HAND['z1'] = (16 - HAND['z2'] - HAND['z5']) % PRIME
HAND['z3'] = (1 - HAND['z1'] - HAND['z4'] - HAND['z5']) % PRIME


def adder(a1, a0, b1, b0):
    """The reference deck's two-bit adder written with XOR and AND."""
    d0 = a0 ^ b0
    d1 = a1 ^ b1 ^ (a0 & b0)
    d2 = (a1 & b1) ^ ((a0 & b0) & (a1 ^ b1))
    return d2, d1, d0


ADDER_EXAMPLE = dict(a=3, b=2, bits=adder(1, 1, 1, 0))


def gf2_monomials(variables, degree):
    """Number of distinct monomials of degree 1..degree in GF(2) variables (x^2 = x)."""
    return sum(math.comb(variables, i) for i in range(1, degree + 1))


# ------------------------------------------------------------ toy algebraic attack
# A 3-bit cipher c = S3(p XOR k) XOR k with a degree-2 S-box. Bits are written x2 x1 x0 (x2 leftmost).
S3 = [0, 3, 6, 1, 5, 4, 2, 7]       # y0 = x0+x2+x1x2, y1 = x1+x0+x2x0, y2 = x2+x1+x0x1 over GF(2)
ALG_KEY = 0b110
ALG_PLAINTEXTS = [0b000, 0b001, 0b111]


def bit(v, i):
    return (v >> i) & 1


def s3_anf(x):
    x0, x1, x2 = bit(x, 0), bit(x, 1), bit(x, 2)
    return (x0 ^ x2 ^ (x1 & x2)) | (x1 ^ x0 ^ (x2 & x0)) << 1 | (x2 ^ x1 ^ (x0 & x1)) << 2


def alg_encrypt(k, p):
    return S3[p ^ k] ^ k


ALG_PAIRS = [(p, alg_encrypt(ALG_KEY, p)) for p in ALG_PLAINTEXTS]
# Unknowns in order: k0, k1, k2, u = k0k1, v = k0k2, w = k1k2.
UNKNOWNS = ['k₀', 'k₁', 'k₂', 'u', 'v', 'w']


def alg_equations(p, c):
    """The three linear equations (coefficients over the unknowns, right-hand side) from one known pair."""
    p0, p1, p2 = bit(p, 0), bit(p, 1), bit(p, 2)
    c0, c1, c2 = bit(c, 0), bit(c, 1), bit(c, 2)
    return [  # c_i = S_i(p XOR k) XOR k_i, expanded; the k_i from the last XOR cancels
        ((0, p2, 1 ^ p1, 0, 0, 1), c0 ^ p0 ^ p2 ^ (p1 & p2)),
        ((1 ^ p2, 0, p0, 0, 1, 0), c1 ^ p1 ^ p0 ^ (p0 & p2)),
        ((p1, 1 ^ p0, 0, 1, 0, 0), c2 ^ p2 ^ p1 ^ (p0 & p1)),
    ]


ALG_SYSTEM = [eq for p, c in ALG_PAIRS for eq in alg_equations(p, c)]


def gf2_rank(rows):
    rows = [list(r) for r in rows]; rank = 0
    for col in range(len(rows[0])):
        piv = next((i for i in range(rank, len(rows)) if rows[i][col]), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(len(rows)):
            if i != rank and rows[i][col]:
                rows[i] = [a ^ b for a, b in zip(rows[i], rows[rank])]
        rank += 1
    return rank


def alg_values(k):
    k0, k1, k2 = bit(k, 0), bit(k, 1), bit(k, 2)
    return (k0, k1, k2, k0 & k1, k0 & k2, k1 & k2)


def eq_text(coef, rhs):
    terms = [n for n, a in zip(UNKNOWNS, coef) if a]
    return ' ⊕ '.join(terms) + f' = {rhs}'


ALG_SOLUTIONS = [v for v in itertools.product((0, 1), repeat=6)
                 if all(sum(a & b for a, b in zip(coef, v)) % 2 == rhs for coef, rhs in ALG_SYSTEM)]
TWO_PAIR_RANKS = sorted({gf2_rank([eq[0] for a in pair for eq in alg_equations(a, alg_encrypt(ALG_KEY, a))])
                         for pair in itertools.combinations(range(8), 2)})


DEGREE_ROWS = [(d, gf2_monomials(128, d)) for d in (1, 2, 4, 8, 12)]


# ---------------------------------------------------------------- statistical attacks
def ddt(box, size):
    table = [[0] * size for _ in range(size)]
    for x in range(size):
        for d in range(size):
            table[d][box[x] ^ box[x ^ d]] += 1
    return table


def parity(v):
    return bin(v).count('1') & 1


def lat_count(box, a, b, size):
    """Number of inputs x with a.x = b.S(x)."""
    return sum(1 for x in range(size) if parity(a & x) == parity(b & box[x]))


TOY_DDT = ddt(S, 16)
TOY_DIFF_IN = 0xB
TOY_DIFF_ROW = TOY_DDT[TOY_DIFF_IN]
TOY_DIFF_OUT = TOY_DIFF_ROW.index(max(TOY_DIFF_ROW))
TOY_DIFF_MAX = max(max(r) for r in TOY_DDT[1:])
TOY_DIFF_PAIRS = [x for x in range(16) if S[x] ^ S[x ^ TOY_DIFF_IN] == TOY_DIFF_OUT]
TOY_LIN = max(((abs(lat_count(S, a, b, 16) - 8), a, b) for a in range(1, 16) for b in range(1, 16)))
TOY_LIN_A, TOY_LIN_B = TOY_LIN[1], TOY_LIN[2]
TOY_LIN_COUNT = lat_count(S, TOY_LIN_A, TOY_LIN_B, 16)


def aes_sbox_extremes():
    dmax = 0
    for d in range(1, 256):
        counts = [0] * 256
        for x in range(256):
            counts[AES_SBOX[x] ^ AES_SBOX[x ^ d]] += 1
        dmax = max(dmax, max(counts))
    lmax = 0
    for a in range(1, 256):
        for b in range(1, 256):
            lmax = max(lmax, abs(lat_count(AES_SBOX, a, b, 256) - 128))
    return dmax, lmax


AES_DIFF_EXAMPLE = (0x01, 0x1F, [x for x in range(256) if AES_SBOX[x] ^ AES_SBOX[x ^ 0x01] == 0x1F])
TOY_LIN_BEST = [(a, b) for a in range(1, 16) for b in range(1, 16) if abs(lat_count(S, a, b, 16) - 8) == TOY_LIN[0]]


def parity(v):
    return bin(v).count('1') & 1


def one_round_linear_counts():
    """c = S(p xor k0) xor k1: how many of the 16 plaintexts satisfy
    k0_3 + k1_3 + k1_2 + k1_1 + k1_0 + 1 = p_3 + c_3 + c_2 + c_1 + c_0, for each of the 256 keys."""
    counts = set()
    for k0 in range(16):
        for k1 in range(16):
            left = (k0 >> 3 & 1) ^ parity(k1) ^ 1
            counts.add(sum(left == ((p >> 3 & 1) ^ parity(S[p ^ k0] ^ k1)) for p in range(16)))
    return counts


DES_CHARACTERISTIC = [  # from the reference deck's figure (Biham and Shamir's 3-round characteristic)
    ('Plaintext difference', '00808200 60000000', ''),
    ('Round 1: F input 60000000', 'F output 00808200', '14/64'),
    ('Round 2: F input 00000000', 'F output 00000000', 'always'),
    ('Round 3: F input 60000000', 'F output 00808200', '14/64'),
    ('Ciphertext difference', '00808200 60000000', ''),
]
DES_CHAR_PROB = (14 / 64) ** 2
LINEAR_DES_P = 0.519

# --------------------------------------------------------------------- birthday problem
def no_match(q, m):
    p = 1.0
    for i in range(1, q):
        p *= (1 - i / m)
    return p


def birthday(q, m=365):
    return 1 - no_match(q, m)


def birthday_approx(q, m=365):
    return 1 - math.exp(-q * (q - 1) / (2 * m))


def q_for(p, m):
    return math.sqrt(2 * m * math.log(1 / (1 - p)))


BIRTHDAY_Q = [10, 20, 23, 30, 40, 50, 57, 70, 100]
BIRTHDAY_ROWS = [(q, birthday(q), birthday_approx(q)) for q in BIRTHDAY_Q]
FIRST_HALF = next(q for q in range(1, 366) if birthday(q) >= 0.5)
FIRST_99 = next(q for q in range(1, 366) if birthday(q) >= 0.99)
PAIRS_23 = math.comb(23, 2)
FOUR_PEOPLE = no_match(4, 365)
HALF_FACTOR = math.sqrt(2 * math.log(2))           # 1.177...

# -------------------------------------------------------------- birthday attack (toy)
G = [S[x] ^ x for x in range(16)]                    # g(x) = S(x) XOR x


def direct_attack(f, inputs):
    seen = {}
    for count, x in enumerate(inputs, 1):
        y = f(x)
        if y in seen:
            return dict(evaluations=count, x1=seen[y], x2=x, value=y, trace=[(i, f(i)) for i in inputs[:count]])
        seen[y] = x


DIRECT = direct_attack(lambda x: G[x], list(range(16)))


def sequence(f, x0, length):
    xs = [x0]
    for _ in range(length - 1):
        xs.append(f(xs[-1]))
    return xs


def tortoise_hare(f, x0):
    """Return the three steps of the algorithm on the slides, with their traces."""
    tortoise, hare, i, trace = f(x0), f(f(x0)), 1, []
    trace.append((i, tortoise, hare))
    while tortoise != hare:
        tortoise, hare, i = f(tortoise), f(f(hare)), i + 1
        trace.append((i, tortoise, hare))
    meet = i
    p, q, j, entry_trace = x0, sequence(f, x0, meet + 1)[-1], 0, []
    entry_trace.append((j, p, q))
    while p != q:
        p, q, j = f(p), f(q), j + 1
        entry_trace.append((j, p, q))
    a = j
    entry = p
    u, y = 1, f(entry)
    while y != entry:
        y, u = f(y), u + 1
    xs = sequence(f, x0, a + u + 1)
    return dict(meet=meet, trace=trace, a=a, entry=entry, entry_trace=entry_trace, u=u, xs=xs,
                collision=(xs[a - 1], xs[a + u - 1]) if a else None)


# The reference deck's example sequence 2, 0, 6, 3, 1, 6, 3, 1, ... (x0 = 2).
WIKI_F = {2: 0, 0: 6, 6: 3, 3: 1, 1: 6}
WIKI = tortoise_hare(lambda x: WIKI_F[x], 2)
RHO = tortoise_hare(lambda x: G[x], 1)


# ------------------------------------------------------------------------- self-check
def verify():
    assert all(T_inv(k, T(k, x)) == x for k in range(16) for x in range(256))
    assert len({tuple(T(k, x) for x in range(256)) for k in range(16)}) == 16
    single, dbl = average_false_keys()
    assert abs(single - 15 / 256) < 0.02 and abs(dbl - 255 / 256) < 0.05, (single, dbl)
    assert SINGLE_PASS == [SINGLE_KEY]
    assert CANDIDATES == BRUTE_PASS_1 and SURVIVORS == BRUTE_PASS_2 == [(K1, K2)] and len(CANDIDATES) == 3
    assert len({A for _, A in TABLE1}) == 16 and len({B for _, B in TABLE2}) == 16
    assert [pairs_needed(k, n) for _, k, n in CIPHERS] == [1, 2, 2, 3]
    assert DOUBLE_DES['candidates'] == 48 and DOUBLE_DES['after_second'] == -16
    # algebraic
    assert BRUTE_SOLUTIONS_2 == BRUTE_SOLUTIONS_5 == [(5, 7)]
    assert Z == monomials(5, 7) == (8, 1, 15, 5, 7)
    assert (HAND['z1'], HAND['z2'], HAND['z3'], HAND['z4'], HAND['z5']) == Z
    assert (HAND['a'], HAND['b']) == (11, 12)
    for a in range(4):
        for b in range(4):
            d2, d1, d0 = adder(a >> 1, a & 1, b >> 1, b & 1)
            assert 4 * d2 + 2 * d1 + d0 == a + b
    assert ADDER_EXAMPLE['bits'] == (1, 0, 1)
    assert all(S3[x] == s3_anf(x) for x in range(8)) and sorted(S3) == list(range(8))
    for k in range(8):                       # the expanded equations hold for every key and plaintext
        for p in range(8):
            for coef, rhs in alg_equations(p, alg_encrypt(k, p)):
                assert sum(a & b for a, b in zip(coef, alg_values(k))) % 2 == rhs
    assert ALG_PAIRS == [(0b000, 0b100), (0b001, 0b001), (0b111, 0b101)]
    assert gf2_rank([eq[0] for eq in ALG_SYSTEM]) == 6 and ALG_SOLUTIONS == [alg_values(ALG_KEY)]
    assert max(TWO_PAIR_RANKS) == 5          # two pairs never determine all six unknowns
    assert [round(math.log2(n), 1) for _, n in DEGREE_ROWS] == [7.0, 13.0, 23.4, 40.5, 54.6]
    assert DEGREE_ROWS[1][1] == math.comb(128, 1) + math.comb(128, 2) == 128 + 8128
    # statistical
    assert TOY_DIFF_MAX == 8 and TOY_DIFF_OUT == 0x2 and TOY_DIFF_ROW[TOY_DIFF_OUT] == 8
    assert sum(TOY_DIFF_ROW) == 16 and len(TOY_DIFF_PAIRS) == 8
    assert abs(TOY_LIN_COUNT - 8) == 6
    dmax, lmax = aes_sbox_extremes()
    assert dmax == 4 and lmax == 16          # 4/256 = 2^-6 and 0.5 +- 16/256 = 0.5 +- 2^-4
    assert AES_DIFF_EXAMPLE[2] == [0x00, 0x01, 0xBC, 0xBD] and AES_SBOX[0] == 0x63 and AES_SBOX[1] == 0x7C
    assert (TOY_LIN_A, TOY_LIN_B, TOY_LIN_COUNT) == (8, 15, 2) and len(TOY_LIN_BEST) == 4
    assert one_round_linear_counts() == {14}           # holds for 14 of 16 plaintexts under every key
    assert 2 * (3 / 8) ** 2 == 9 / 32 and 24 - 4 * 25 == -76
    assert 25 * 6 == 150
    # birthday
    assert FIRST_HALF == 23 and FIRST_99 == 57 and PAIRS_23 == 253
    assert round(birthday(23), 3) == 0.507 and abs(1 - (364 / 365) ** 253 - 0.500) < 0.001
    assert abs(PAIRS_23 / 365 - 0.693) < 0.001
    assert [round(100 * birthday(q), 1) for q in (10, 20, 23, 30, 50, 57)] == [11.7, 41.1, 50.7, 70.6, 97.0, 99.0]
    assert abs(HALF_FACTOR - 1.18) < 0.005 and abs(q_for(0.5, 365) - 22.49) < 0.01
    assert len(set(G)) == 14 and G[2] == G[7] == 0xF and G[0] == G[0xE] == 0xE
    assert len(set(S)) == 16                  # the S-box alone is a permutation: no collision
    assert DIRECT['evaluations'] == 8 and (DIRECT['x1'], DIRECT['x2'], DIRECT['value']) == (2, 7, 0xF)
    assert WIKI['xs'] == [2, 0, 6, 3, 1, 6] and (WIKI['meet'], WIKI['a'], WIKI['u']) == (3, 2, 3)
    assert WIKI['collision'] == (0, 1) and WIKI_F[0] == WIKI_F[1] == 6
    assert RHO['xs'][:12] == [1, 5, 0xA, 0xC, 9, 3, 2, 0xF, 8, 0xB, 7, 0xF]
    assert (RHO['meet'], RHO['a'], RHO['u'], RHO['entry']) == (8, 7, 4, 0xF)
    assert RHO['collision'] == (2, 7) and G[2] == G[7]
    for r in (WIKI, RHO):                      # the meeting index is a multiple of the cycle length
        assert r['meet'] % r['u'] == 0
    return True


def summary():
    return dict(
        toy_cipher=dict(keys='K0 = k||k, K1 = K0 xor 5A, K2 = K0 rotated left by 3', k1=h(K1, 1), k2=h(K2, 1),
                        p1=h(P1), c1=h(C1), p2=h(P2), c2=h(C2)),
        single_brute_force=dict(key=h(SINGLE_KEY, 1), c=h(SINGLE_C), keys_passing=[h(k, 1) for k in SINGLE_PASS]),
        mitm_table1=[(h(k, 1), h(a)) for k, a in TABLE1], mitm_table2=[(h(k, 1), h(b)) for k, b in TABLE2],
        mitm_candidates=[(h(a, 1), h(b, 1)) for a, b in CANDIDATES], mitm_survivors=[(h(a, 1), h(b, 1)) for a, b in SURVIVORS],
        pairs_needed={name: pairs_needed(k, n) for name, k, n in CIPHERS},
        algebraic=dict(solution=BRUTE_SOLUTIONS_5, z=Z, hand=HAND),
        toy_algebraic=dict(sbox=S3, key=format(ALG_KEY, '03b'), pairs=[(format(p, '03b'), format(c, '03b')) for p, c in ALG_PAIRS],
                           equations=[eq_text(c, r) for c, r in ALG_SYSTEM]),
        toy_differential=dict(input=h(TOY_DIFF_IN, 1), output=h(TOY_DIFF_OUT, 1), count=TOY_DIFF_ROW[TOY_DIFF_OUT],
                              row=TOY_DIFF_ROW),
        toy_linear=dict(input_mask=h(TOY_LIN_A, 1), output_mask=h(TOY_LIN_B, 1), count=TOY_LIN_COUNT),
        birthday=[(q, round(100 * p, 2), round(100 * a, 2)) for q, p, a in BIRTHDAY_ROWS],
        g=[h(v, 1) for v in G], direct=dict(evaluations=DIRECT['evaluations'], inputs=(DIRECT['x1'], DIRECT['x2'])),
        rho=dict(xs=[h(v, 1) for v in RHO['xs']], meet=RHO['meet'], a=RHO['a'], u=RHO['u'], collision=RHO['collision']),
        wiki=dict(xs=WIKI['xs'], meet=WIKI['meet'], a=WIKI['a'], u=WIKI['u'], collision=WIKI['collision']),
    )


if __name__ == '__main__':
    verify()
    import json
    print(json.dumps(summary(), indent=1))
    print('All Lecture 05 examples verified.')
