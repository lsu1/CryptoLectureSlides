"""Worked examples for Lecture 06: hash functions.

Run this file to check the calculations used in the lecture.

- SHA-1, SHA-256 and SHA3-256 are implemented here in plain Python and checked against
  hashlib, so the message-expansion words and Keccak step examples come from tested code.
- h16(m), the first 16 bits of SHA-256(m), is a toy hash small enough to attack: the slides
  find a preimage and a collision for it by trial.
- The toy compression functions use the Lecture 02 toy S-box as a 4-bit block cipher.
"""
import hashlib
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT.parent / 'lecture02'))
from crypto_examples import TOY_SBOX  # noqa: E402

S = list(TOY_SBOX)
M32, M64 = 2 ** 32 - 1, 2 ** 64 - 1


def hx(v, digits=8):
    return f'{v:0{digits}X}'


def rotl(v, r, w=32):
    r %= w
    return ((v << r) | (v >> (w - r))) & ((1 << w) - 1)


def rotr(v, r, w=32):
    return rotl(v, w - r, w)


# =========================================================== security properties
def h16(m):
    """Toy 16-bit hash: the first 16 bits of SHA-256."""
    return int.from_bytes(hashlib.sha256(m.encode()).digest()[:2], 'big')


PREIMAGE_TARGET_MSG = 'hash'
PREIMAGE_TARGET = h16(PREIMAGE_TARGET_MSG)


def preimage_search(target):
    i = 0
    while True:
        i += 1
        m = f'm{i}'
        if h16(m) == target and m != PREIMAGE_TARGET_MSG:
            return i, m


PREIMAGE_TRIALS, PREIMAGE_FOUND = preimage_search(PREIMAGE_TARGET)


def collision_search():
    seen = {}
    i = 0
    while True:
        i += 1
        m = f'm{i}'
        v = h16(m)
        if v in seen:
            return i, seen[v], m, v
        seen[v] = m


COLLISION_EVALS, COLLISION_A, COLLISION_B, COLLISION_VALUE = collision_search()
DIGEST_SIZES = [(128, 'MD5'), (160, 'SHA-1'), (224, 'SHA-224, SHA3-224'),
                (256, 'SHA-256, SHA3-256'), (384, 'SHA-384, SHA3-384'), (512, 'SHA-512, SHA3-512')]
BIRTHDAY_16 = 1.18 * 2 ** 8          # 1.18 sqrt(M) with M = 2^16
MESSAGES_PER_DIGEST = 512 - 256      # 512-bit messages onto 256-bit digests: 2^256 each on average

# =========================================================== Merkle–Damgård padding
def md_pad(length, block=512, length_bits=64):
    """Return (zeros, padded length, blocks) for Merkle–Damgård padding: 1, zeros, then the length."""
    zeros = (-(length + 1 + length_bits)) % block
    total = length + 1 + zeros + length_bits
    return zeros, total, total // block


PAD_CASES = [1, 447, 448, 510, 512, 960]
PAD_ROWS = [(L,) + md_pad(L) for L in PAD_CASES]

# The two partial blocks of the reference, padded with zeros to an 8-bit block, and with toy MD padding
ZERO_A, ZERO_B = '10101', '10101000'
ZERO_PADDED = (ZERO_A.ljust(8, '0'), ZERO_B.ljust(8, '0'))
TOY_BLOCK, TOY_LEN_BITS = 16, 4


def toy_md_pad(bits):
    zeros, total, _ = md_pad(len(bits), TOY_BLOCK, TOY_LEN_BITS)
    return bits + '1' + '0' * zeros + format(len(bits), f'0{TOY_LEN_BITS}b')


TOY_PADDED = (toy_md_pad(ZERO_A), toy_md_pad(ZERO_B))


def sha_pad(msg, block_bytes=64, len_bytes=8):
    L = len(msg) * 8
    out = msg + b'\x80'
    while (len(out) + len_bytes) % block_bytes:
        out += b'\x00'
    return out + L.to_bytes(len_bytes, 'big')


ABC = b'abc'
ABC_PADDED = sha_pad(ABC)
ABC_WORDS = [int.from_bytes(ABC_PADDED[i:i + 4], 'big') for i in range(0, 64, 4)]

# =========================================================== toy compression functions
TOY_IV = 0x0


def toy_E(k, x):
    """A 4-bit toy block cipher: E_k(x) = S(x XOR k)."""
    return S[x ^ k]


def davies_meyer(h, m):
    return toy_E(m, h) ^ h


def matyas_meyer_oseas(h, m, g=lambda v: v):
    return toy_E(g(h), m) ^ m


def toy_hash(blocks, f, iv=TOY_IV):
    chain = [iv]
    for m in blocks:
        chain.append(f(chain[-1], m))
    return chain


DM_MSG = [0xB, 0x3, 0x7]
DM_CHAIN = toy_hash(DM_MSG, davies_meyer)
DM_EX_MSG = [0x2, 0x9]
DM_EX_CHAIN = toy_hash(DM_EX_MSG, davies_meyer)
MMO_CHAIN = toy_hash(DM_MSG, matyas_meyer_oseas)

# =========================================================== SHA-1 and SHA-256
SHA1_IV = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]
SHA1_K = [0x5A827999, 0x6ED9EBA1, 0x8F1BBCDC, 0xCA62C1D6]


def sha1_expand(words):
    w = list(words)
    for t in range(16, 80):
        w.append(rotl(w[t - 3] ^ w[t - 8] ^ w[t - 14] ^ w[t - 16], 1))
    return w


def sha1_f(t, b, c, d):
    if t < 20:
        return (b & c) ^ (~b & d & M32)          # Ch
    if 40 <= t < 60:
        return (b & c) ^ (b & d) ^ (c & d)        # Maj
    return b ^ c ^ d                              # Parity


def sha1(msg):
    H = list(SHA1_IV); data = sha_pad(msg)
    for i in range(0, len(data), 64):
        W = sha1_expand([int.from_bytes(data[i + j:i + j + 4], 'big') for j in range(0, 64, 4)])
        a, b, c, d, e = H
        for t in range(80):
            T = (rotl(a, 5) + sha1_f(t, b, c, d) + e + SHA1_K[t // 20] + W[t]) & M32
            a, b, c, d, e = T, a, rotl(b, 30), c, d
        H = [(x + y) & M32 for x, y in zip(H, (a, b, c, d, e))]
    return b''.join(x.to_bytes(4, 'big') for x in H)


def first_primes(n):
    out, k = [], 2
    while len(out) < n:
        if all(k % p for p in out):
            out.append(k)
        k += 1
    return out


def frac_root(p, root, bits):
    """First `bits` bits of the fractional part of p**(1/root), exactly, by integer root."""
    scaled = p << (root * bits)
    x = int(round(scaled ** (1 / root))) if root == 2 else int(round(p ** (1 / 3) * 2 ** bits))
    while x ** root > scaled:
        x -= 1
    while (x + 1) ** root <= scaled:
        x += 1
    return x & ((1 << bits) - 1)


def isqrt_frac(p, bits):
    return math.isqrt(p << (2 * bits)) & ((1 << bits) - 1)


def icbrt_frac(p, bits):
    n = p << (3 * bits); x = int(round(n ** (1 / 3)))
    while x ** 3 > n:
        x -= 1
    while (x + 1) ** 3 <= n:
        x += 1
    return x & ((1 << bits) - 1)


PRIMES = first_primes(80)
SHA256_IV = [isqrt_frac(p, 32) for p in PRIMES[:8]]
SHA256_K = [icbrt_frac(p, 32) for p in PRIMES[:64]]


def small_sigma0(x): return rotr(x, 7) ^ rotr(x, 18) ^ (x >> 3)
def small_sigma1(x): return rotr(x, 17) ^ rotr(x, 19) ^ (x >> 10)
def big_sigma0(x): return rotr(x, 2) ^ rotr(x, 13) ^ rotr(x, 22)
def big_sigma1(x): return rotr(x, 6) ^ rotr(x, 11) ^ rotr(x, 25)
def ch(x, y, z): return (x & y) ^ (~x & M32 & z)
def maj(x, y, z): return (x & y) ^ (x & z) ^ (y & z)


def sha256_expand(words):
    w = list(words)
    for t in range(16, 64):
        w.append((small_sigma1(w[t - 2]) + w[t - 7] + small_sigma0(w[t - 15]) + w[t - 16]) & M32)
    return w


def sha256(msg):
    H = list(SHA256_IV); data = sha_pad(msg)
    for i in range(0, len(data), 64):
        W = sha256_expand([int.from_bytes(data[i + j:i + j + 4], 'big') for j in range(0, 64, 4)])
        a, b, c, d, e, f, g, hh = H
        for t in range(64):
            T1 = (hh + big_sigma1(e) + ch(e, f, g) + SHA256_K[t] + W[t]) & M32
            T2 = (big_sigma0(a) + maj(a, b, c)) & M32
            hh, g, f, e, d, c, b, a = g, f, e, (d + T1) & M32, c, b, a, (T1 + T2) & M32
        H = [(x + y) & M32 for x, y in zip(H, (a, b, c, d, e, f, g, hh))]
    return b''.join(x.to_bytes(4, 'big') for x in H)


SHA1_W = sha1_expand(ABC_WORDS)
SHA256_W = sha256_expand(ABC_WORDS)
# Hand-checkable expansion words for 'abc': only W0 and W15 are non-zero.
SHA1_W16 = rotl(ABC_WORDS[13] ^ ABC_WORDS[8] ^ ABC_WORDS[2] ^ ABC_WORDS[0], 1)
SHA1_W18 = rotl(ABC_WORDS[15] ^ ABC_WORDS[10] ^ ABC_WORDS[4] ^ ABC_WORDS[2], 1)
SHA256_W17 = (small_sigma1(ABC_WORDS[15]) + ABC_WORDS[10] + small_sigma0(ABC_WORDS[2]) + ABC_WORDS[1]) & M32
SIGMA1_PARTS = (rotr(0x18, 17), rotr(0x18, 19), 0x18 >> 10)

SAMPLE_MESSAGES = [('"abc"', b'abc'), ('"abd"', b'abd'), ('one million copies of "a"', b'a' * 1_000_000)]
SAMPLE_DIGESTS = [(label, len(m) * 8, hashlib.sha256(m).hexdigest()) for label, m in SAMPLE_MESSAGES]
PREIMAGE_FIRST = [(f'm{i}', h16(f'm{i}')) for i in (1, 2, 3)]
COLLISION_FIRST = PREIMAGE_FIRST


DIGESTS = dict(
    MD5=hashlib.md5(ABC).hexdigest(), SHA1=hashlib.sha1(ABC).hexdigest(), SHA256=hashlib.sha256(ABC).hexdigest(),
    SHA512=hashlib.sha512(ABC).hexdigest(), SHA3_256=hashlib.sha3_256(ABC).hexdigest())

# Generic costs: preimage 2^n, collision 2^(n/2)
STANDARDS = [('MD5', 128), ('SHA-1', 160), ('SHA-224', 224), ('SHA-256', 256), ('SHA-384', 384), ('SHA-512', 512)]

# =========================================================== SHA-3 / Keccak
RHO_TABLE = [  # rows y = 0..4, columns x = 0..4, as in the reference
    [0, 1, 62, 28, 27], [36, 44, 6, 55, 20], [3, 10, 43, 25, 39], [41, 45, 15, 21, 8], [18, 2, 61, 56, 14]]


def rho_offsets():
    r = [[0] * 5 for _ in range(5)]   # r[x][y]
    x, y = 1, 0
    for t in range(24):
        r[x][y] = ((t + 1) * (t + 2) // 2) % 64
        x, y = y, (2 * x + 3 * y) % 5
    return r


RHO = rho_offsets()


def round_constants():
    def rc_bit(t):
        if t % 255 == 0:
            return 1
        R = 1
        for _ in range(t % 255):
            R <<= 1
            if R & 0x100:
                R ^= 0x171
        return R & 1
    out = []
    for i in range(24):
        rc = 0
        for j in range(7):
            if rc_bit(j + 7 * i):
                rc |= 1 << (2 ** j - 1)
        out.append(rc)
    return out


RC = round_constants()


def theta(A):
    C = [A[x][0] ^ A[x][1] ^ A[x][2] ^ A[x][3] ^ A[x][4] for x in range(5)]
    D = [C[(x - 1) % 5] ^ rotl(C[(x + 1) % 5], 1, 64) for x in range(5)]
    return [[A[x][y] ^ D[x] for y in range(5)] for x in range(5)]


def rho_step(A):
    return [[rotl(A[x][y], RHO[x][y], 64) for y in range(5)] for x in range(5)]


def pi_step(A):
    B = [[0] * 5 for _ in range(5)]
    for x in range(5):
        for y in range(5):
            B[y][(2 * x + 3 * y) % 5] = A[x][y]
    return B


def chi(A):
    return [[A[x][y] ^ ((~A[(x + 1) % 5][y]) & M64 & A[(x + 2) % 5][y]) for y in range(5)] for x in range(5)]


def iota(A, i):
    A = [row[:] for row in A]; A[0][0] ^= RC[i]; return A


def keccak_p(A, rounds=24):
    for i in range(rounds):
        A = iota(chi(pi_step(rho_step(theta(A)))), i)
    return A


def sha3(msg, d=256):
    rate = (1600 - 2 * d) // 8
    data = bytearray(msg) + b'\x06'      # suffix 01 and the first pad bit (bits are read low bit first)
    while len(data) % rate:
        data += b'\x00'
    data[-1] |= 0x80                     # the final 1 of pad10*1
    A = [[0] * 5 for _ in range(5)]
    for off in range(0, len(data), rate):
        for i in range(rate // 8):
            x, y = i % 5, i // 5
            A[x][y] ^= int.from_bytes(data[off + 8 * i:off + 8 * i + 8], 'little')
        A = keccak_p(A)
    out = b''.join(A[i % 5][i // 5].to_bytes(8, 'little') for i in range(rate // 8))
    return out[:d // 8]


SHA3 = [(d, 1600 - 2 * d, 2 * d) for d in (224, 256, 384, 512)]

# Where the sponge's parts sit in the lane grid for SHA3-256: lane i is A[i mod 5, i div 5]
LANE_OF = [(i % 5, i // 5) for i in range(25)]
RATE_LANES = LANE_OF[:1088 // 64]                 # 17 lanes, A[0,0] ... A[1,3]
CAP_LANES = LANE_OF[1088 // 64:]                  # 8 lanes
DIGEST_LANES = LANE_OF[:256 // 64]                # 4 lanes, A[0,0] ... A[3,0]
ABC_PAD_LANES = (LANE_OF[3 // 8], LANE_OF[135 // 8])  # lanes of the padding bytes 06 (byte 3) and 80 (byte 135)


def sha3_blocks(L, r=1088):
    """Bits: message L, suffix 01 (2), pad10*1 (1, zeros, 1). Return (zeros, blocks)."""
    zeros = (-(L + 2 + 2)) % r
    return zeros, (L + 4 + zeros) // r


SHA3_CASES = [24, 1084, 1085, 2000]
SHA3_ROWS = [(L,) + sha3_blocks(L) for L in SHA3_CASES]


def chi_row(bits):
    """chi on one 5-bit row: a'[x] = a[x] XOR (NOT a[x+1] AND a[x+2])."""
    return [bits[x] ^ ((1 - bits[(x + 1) % 5]) & bits[(x + 2) % 5]) for x in range(5)]


CHI_IN = [1, 0, 1, 1, 0]
CHI_OUT = chi_row(CHI_IN)
CHI_BIJECTIVE = len({tuple(chi_row([(v >> i) & 1 for i in range(5)])) for v in range(32)}) == 32

# theta illustration with 8-bit toy lanes
THETA_C1, THETA_C3 = 0b10110010, 0b10000001
THETA_ROT = rotl(THETA_C3, 1, 8)
THETA_D2 = THETA_C1 ^ THETA_ROT

RHO_LANE_IN = 0x8000000000000001
RHO_LANE_OUT = rotl(RHO_LANE_IN, RHO[1][0], 64)


def pi_target(x, y):
    return y, (2 * x + 3 * y) % 5


PI_EXAMPLE = pi_target(1, 2)
PI_EXERCISE = pi_target(3, 1)

# =========================================================== applications
CHECK_A, CHECK_B = 'MH6003 Lecture 06', 'MH6003 Lecture 07'
CHECK_DIGESTS = (hashlib.sha256(CHECK_A.encode()).hexdigest(), hashlib.sha256(CHECK_B.encode()).hexdigest())



def bit_difference(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count('1')


CHECK_BITS = bit_difference(*CHECK_DIGESTS)

# Feed-forward by word-by-word addition (SHA-1 and SHA-2)
FEED_WORDS = [('SHA-1', 5, 32), ('SHA-256', 8, 32), ('SHA-512', 8, 64)]   # name, words, bits per word
ADD4 = (0b0110, 0b0011, (0b0110 + 0b0011) % 2 ** 4, 0b0110 ^ 0b0011)     # a, b, a + b mod 16, a XOR b
ADD32 = (0xFFFFFFFF, 0x00000002, (0xFFFFFFFF + 0x00000002) % 2 ** 32)     # a, b, a + b mod 2^32

# Ch and Maj on 4-bit words (the SHA-256 step functions act bitwise, so 4 bits show the rule)
CHMAJ_XYZ = (0b1100, 0b1010, 0b0110)
CH4 = (CHMAJ_XYZ[0] & CHMAJ_XYZ[1]) ^ (~CHMAJ_XYZ[0] & 0xF & CHMAJ_XYZ[2])
MAJ4 = (CHMAJ_XYZ[0] & CHMAJ_XYZ[1]) ^ (CHMAJ_XYZ[0] & CHMAJ_XYZ[2]) ^ (CHMAJ_XYZ[1] & CHMAJ_XYZ[2])


def verify():
    # Toy searches
    assert h16(PREIMAGE_FOUND) == PREIMAGE_TARGET and PREIMAGE_FOUND != PREIMAGE_TARGET_MSG
    assert h16(COLLISION_A) == h16(COLLISION_B) == COLLISION_VALUE and COLLISION_A != COLLISION_B
    # Padding
    assert [r[1] for r in PAD_ROWS] == [446, 0, 511, 449, 447, 511]
    assert [r[3] for r in PAD_ROWS] == [1, 1, 2, 2, 2, 3]
    assert all((L + 1 + z + 64) % 512 == 0 and z == (447 - L) % 512 for L, z, _, _ in PAD_ROWS)
    assert ZERO_PADDED[0] == ZERO_PADDED[1] and TOY_PADDED[0] != TOY_PADDED[1]
    assert all(len(b) == TOY_BLOCK for b in TOY_PADDED)
    assert ABC_WORDS[0] == 0x61626380 and ABC_WORDS[15] == 0x18 and not any(ABC_WORDS[1:15])
    # Toy compression functions
    assert DM_CHAIN == [TOY_IV] + [davies_meyer(DM_CHAIN[i], m) for i, m in enumerate(DM_MSG)]
    assert sorted(toy_E(k, x) for x in range(16) for k in [3]) == list(range(16))
    # SHA-1, SHA-256 and SHA3-256 against hashlib
    for msg in [b'', ABC, b'a' * 100, bytes(range(200))]:
        assert sha1(msg) == hashlib.sha1(msg).digest()
        assert sha256(msg) == hashlib.sha256(msg).digest()
        assert sha3(msg) == hashlib.sha3_256(msg).digest()
        assert sha3(msg, 512) == hashlib.sha3_512(msg).digest()
    assert SHA1_W16 == SHA1_W[16] == 0xC2C4C700 and SHA1_W[17] == 0 and SHA1_W18 == SHA1_W[18] == 0x30
    assert SHA256_W[16] == 0x61626380 and SHA256_W17 == SHA256_W[17] == 0x000F0000
    assert SIGMA1_PARTS == (0x000C0000, 0x00030000, 0)
    assert SHA256_IV[0] == 0x6A09E667 and SHA256_K[0] == 0x428A2F98 and SHA256_K[63] == 0xC67178F2
    # Keccak details quoted from the reference
    assert all(RHO[x][y] == RHO_TABLE[y][x] for x in range(5) for y in range(5))
    assert RC[0] == 1 and RC[1] == 0x8082 and len(set(RC)) == 22   # two values repeat (rounds 5/22 and 6/20)
    assert PI_EXAMPLE == (2, 3) and PI_EXERCISE == (1, 4) and RHO[3][1] == 55
    assert CHI_BIJECTIVE and CHI_OUT == [0, 0, 1, 0, 0]
    assert THETA_ROT == 0b00000011 and THETA_D2 == 0b10110001
    assert RHO_LANE_OUT == 0x3
    assert SHA3 == [(224, 1152, 448), (256, 1088, 512), (384, 832, 768), (512, 576, 1024)]
    assert SHA3_ROWS == [(24, 1060, 1), (1084, 0, 1), (1085, 1087, 2), (2000, 172, 2)]
    assert len(RATE_LANES) * 64 == 1088 and len(CAP_LANES) * 64 == 512 and len(DIGEST_LANES) * 64 == 256
    assert RATE_LANES[-1] == (1, 3) and CAP_LANES == [(2, 3), (3, 3), (4, 3)] + [(x, 4) for x in range(5)]
    assert DIGEST_LANES[-1] == (3, 0) and ABC_PAD_LANES == ((0, 0), (1, 3))
    assert DIGESTS['SHA3_256'] == sha3(ABC).hex()
    assert min(n for n, _ in DIGEST_SIZES if n // 2 >= 128) == 256
    assert DM_CHAIN == [0, 12, 11, 14] and MMO_CHAIN == [0, 7, 1, 12]
    assert CHECK_BITS == 130 and bit_difference(CHECK_A.encode().hex(), CHECK_B.encode().hex()) == 1
    assert tuple(sha256(m.encode()).hex() for m in (CHECK_A, CHECK_B)) == CHECK_DIGESTS
    assert SAMPLE_DIGESTS[0][2] == DIGESTS['SHA256'] and all(len(d) == 64 for _, _, d in SAMPLE_DIGESTS)
    # Word-by-word addition: state sizes, and addition differing from XOR
    assert [w * b for _, w, b in FEED_WORDS] == [160, 256, 512]
    assert ADD4 == (6, 3, 9, 5) and ADD32[2] == 1
    assert (ADD4[2] & 1) == (ADD4[3] & 1)          # the lowest bit of a sum always equals the XOR
    # Ch picks y where x is 1 and z where x is 0; Maj is the bitwise majority
    x, y, z = CHMAJ_XYZ
    assert CH4 == 0b1010 and MAJ4 == 0b1110
    for i in range(4):
        xb, yb, zb = (x >> i) & 1, (y >> i) & 1, (z >> i) & 1
        assert (CH4 >> i) & 1 == (yb if xb else zb) and (MAJ4 >> i) & 1 == int(xb + yb + zb >= 2)
    return True


def summary():
    return dict(
        toy_hash='h16(m) = first 16 bits of SHA-256(m)',
        preimage=dict(target_message=PREIMAGE_TARGET_MSG, target=hx(PREIMAGE_TARGET, 4), trials=PREIMAGE_TRIALS,
                      found=PREIMAGE_FOUND),
        collision=dict(evaluations=COLLISION_EVALS, messages=(COLLISION_A, COLLISION_B), value=hx(COLLISION_VALUE, 4)),
        padding=[dict(length=L, zeros=z, total=t, blocks=b) for L, z, t, b in PAD_ROWS],
        toy_padding=dict(zero_padded=ZERO_PADDED, md_padded=TOY_PADDED),
        abc_words=[hx(w) for w in ABC_WORDS],
        davies_meyer=dict(message=[hx(m, 1) for m in DM_MSG], chain=[hx(v, 1) for v in DM_CHAIN],
                          exercise=[hx(m, 1) for m in DM_EX_MSG], exercise_chain=[hx(v, 1) for v in DM_EX_CHAIN]),
        mmo_chain=[hx(v, 1) for v in MMO_CHAIN],
        sha1_w=dict(w16=hx(SHA1_W16), w17=hx(SHA1_W[17]), w18=hx(SHA1_W18)),
        sha256_w=dict(w16=hx(SHA256_W[16]), w17=hx(SHA256_W17)),
        digests=DIGESTS,
        sha3=dict(parameters=SHA3, blocks=SHA3_ROWS, chi=(CHI_IN, CHI_OUT), pi=(PI_EXAMPLE, PI_EXERCISE),
                  rc0=hx(RC[0], 16)),
        ideal_strength_bits=[dict(digest=n, preimage=n, collision=n // 2) for n, _ in DIGEST_SIZES],
        checksum=dict(messages=(CHECK_A, CHECK_B), digests=CHECK_DIGESTS, bits_different=CHECK_BITS),
        word_addition=dict(words=FEED_WORDS, add4=ADD4, add32=[hx(v) for v in ADD32]),
        ch_maj=dict(x=f'{CHMAJ_XYZ[0]:04b}', y=f'{CHMAJ_XYZ[1]:04b}', z=f'{CHMAJ_XYZ[2]:04b}',
                    ch=f'{CH4:04b}', maj=f'{MAJ4:04b}'),
    )


if __name__ == '__main__':
    verify()
    import json
    print(json.dumps(summary(), indent=1))
    print('All Lecture 06 examples verified.')
