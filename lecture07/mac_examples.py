"""Worked examples for Lecture 07: message authentication codes and authenticated encryption.

Every number on the slides comes from this file. Run it directly to check them all.

- The toy block cipher E_K is the 16-bit Lecture 02 cipher used in Lecture 04 and Tutorial 3.
  Toy CBC-MAC, both CBC-MAC forgeries and a toy CMAC birthday forgery use it.
- AES-128 comes from Lecture 03 (aes_trace.py). AES-CMAC and AES-GCM are built on it here and
  checked against the `cryptography` package; HMAC is checked against Python's hmac module.
- The length-extension example continues SHA-256 from a known digest, using the compression
  function of Lecture 06 (hash_examples.py).
- The toy GHASH works in GF(2^8) with the AES polynomial of Lecture 03.
"""
import hashlib
import hmac as hmac_lib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for lecture in ('lecture02', 'lecture03', 'lecture06'):
    sys.path.append(str(ROOT.parent / lecture))
from crypto_examples import toy_encrypt  # noqa: E402
from aes_trace import encrypt_trace, gf_product  # noqa: E402
import hash_examples as H6  # noqa: E402


def hx(v, digits=4):
    return f'{v:0{digits}X}'


def E(x):
    return toy_encrypt(x)


def blocks(text):
    data = text.encode('ascii')
    assert len(data) % 2 == 0
    return [int.from_bytes(data[i:i + 2], 'big') for i in range(0, len(data), 2)]


# ================================================================ tag guessing
def guess_probability(n, tries=1):
    return tries * 2.0 ** -n


GUESS_ROWS = [(n, guess_probability(n), guess_probability(n, 10 ** 6)) for n in (32, 64, 128)]


# ================================================================ toy CBC-MAC
def cbc_mac(msg, trace=False):
    v, rows = 0, []
    for m in msg:
        x = v ^ m
        v = E(x)
        rows.append((m, x, v))
    return (v, rows) if trace else v


CBC_MSG = blocks('OKGO')
CBC_TAG, CBC_ROWS = cbc_mac(CBC_MSG, trace=True)

# Attack 1: splice two tagged messages
A1_M = blocks('OKGO')                 # m0 m1
A1_M2 = blocks('NONOGO')              # m'0 m'1 m'2
A1_T, A1_T2 = cbc_mac(A1_M), cbc_mac(A1_M2)
A1_FORGED = A1_M + [A1_M2[0] ^ A1_T] + A1_M2[1:]
A1_FORGED_TAG = cbc_mac(A1_FORGED)

# Attack 2: with length padding (one block holding the length in bits, appended)
def length_pad(msg):
    return msg + [16 * len(msg)]


A2_M1, A2_M2 = blocks('OK'), blocks('NO')
A2_T1, A2_T2 = cbc_mac(length_pad(A2_M1)), cbc_mac(length_pad(A2_M2))
A2_A0 = blocks('GO')[0]
A2_M3 = length_pad(A2_M1) + [A2_A0]                  # the message M3 (its padded form ends with a1)
A2_M3P = length_pad(A2_M3)
A2_A1 = A2_M3P[-1]
A2_T3 = cbc_mac(A2_M3P)
A2_M4 = length_pad(A2_M2) + [A2_A0 ^ A2_T1 ^ A2_T2]
A2_M4P = length_pad(A2_M4)
A2_T4 = cbc_mac(A2_M4P)

# ================================================================ toy CMAC birthday forgery
TOY_K1 = 0x3C5A          # a secret 16-bit subkey for the toy; its derivation does not affect the attack


def toy_cmac(msg):
    v = 0
    for m in msg[:-1]:
        v = E(v ^ m)
    return E(v ^ msg[-1] ^ TOY_K1)


B_SUFFIX = blocks('OK')[0]


def birthday_forgery():
    seen = {}
    i = 0
    while True:
        i += 1
        msg = [i, i, B_SUFFIX]
        t = toy_cmac(msg)
        if t in seen:
            return i, seen[t], msg, t
        seen[t] = msg


B_QUERIES, B_M, B_M2, B_TAG = birthday_forgery()
B_X, B_Y = blocks('GO')[0], blocks('!!')[0]
B_REQ = [B_M[0], B_M[1] ^ B_X, B_Y]
B_FORGE = [B_M2[0], B_M2[1] ^ B_X, B_Y]
B_REQ_TAG, B_FORGE_TAG = toy_cmac(B_REQ), toy_cmac(B_FORGE)
B_INNER = (E(B_M[0]) ^ B_M[1], E(B_M2[0]) ^ B_M2[1])
RATE = 10 ** 6
YEAR = 365.25 * 24 * 3600
CMAC_BOUND = [(n, 2 ** (n // 2), 2 ** (n // 2) / RATE) for n in (64, 128)]


# ================================================================ AES-128, AES-CMAC
def aes(key, block):
    return bytes.fromhex(encrypt_trace(block, key)[-1]['end'])


def dbl(v, bits=128):
    """Multiply by x in GF(2^bits): shift left; if a 1 falls off, XOR 0x87 (128) or 0x1B (64)."""
    carry = v >> (bits - 1)
    v = (v << 1) & ((1 << bits) - 1)
    return v ^ ((0x87 if bits == 128 else 0x1B) if carry else 0)


def i128(b):
    return int.from_bytes(b, 'big')


def b128(v):
    return v.to_bytes(16, 'big')


CMAC_KEY = bytes.fromhex('2b7e151628aed2a6abf7158809cf4f3c')
CMAC_W = i128(aes(CMAC_KEY, bytes(16)))
CMAC_K1 = dbl(CMAC_W)
CMAC_K2 = dbl(CMAC_K1)


def aes_cmac(key, msg):
    W = i128(aes(key, bytes(16))); K1 = dbl(W); K2 = dbl(K1)
    n = max(1, -(-len(msg) // 16))
    chunks = [msg[16 * i:16 * i + 16] for i in range(n)]
    last = chunks[-1]
    if len(last) == 16:
        last_v = i128(last) ^ K1
    else:
        last_v = i128((last + b'\x80').ljust(16, b'\x00')) ^ K2
    v = 0
    for c in chunks[:-1]:
        v = i128(aes(key, b128(v ^ i128(c))))
    return aes(key, b128(v ^ last_v))


CMAC_MSG = bytes.fromhex('6bc1bee22e409f96e93d7e117393172a')
CMAC_TAG_16 = aes_cmac(CMAC_KEY, CMAC_MSG)
CMAC_TAG_0 = aes_cmac(CMAC_KEY, b'')
CMAC_MASKED = i128(CMAC_MSG) ^ CMAC_K1

# ================================================================ hash-based MACs
SECRET_KEY = bytes.fromhex('8f3a91c2d04e7b65a1f0c3e29b7d4a16')   # unknown to the attacker
LE_MSG = b'amount=100'
LE_TAG = hashlib.sha256(SECRET_KEY + LE_MSG).digest()


def md_padding(length_bytes):
    zeros = (55 - length_bytes) % 64
    return b'\x80' + b'\x00' * zeros + (8 * length_bytes).to_bytes(8, 'big')


def sha256_continue(digest, suffix, total_before):
    """Continue SHA-256 from a known digest, as if `total_before` bytes had already been processed."""
    state = [int.from_bytes(digest[i:i + 4], 'big') for i in range(0, 32, 4)]
    data = suffix + md_padding(total_before + len(suffix))
    for off in range(0, len(data), 64):
        W = H6.sha256_expand([int.from_bytes(data[off + j:off + j + 4], 'big') for j in range(0, 64, 4)])
        a, b, c, d, e, f, g, h = state
        for t in range(64):
            T1 = (h + H6.big_sigma1(e) + H6.ch(e, f, g) + H6.SHA256_K[t] + W[t]) & H6.M32
            T2 = (H6.big_sigma0(a) + H6.maj(a, b, c)) & H6.M32
            h, g, f, e, d, c, b, a = g, f, e, (d + T1) & H6.M32, c, b, a, (T1 + T2) & H6.M32
        state = [(x + y) & H6.M32 for x, y in zip(state, (a, b, c, d, e, f, g, h))]
    return b''.join(x.to_bytes(4, 'big') for x in state)


LE_KEYLEN = 16
LE_PAD = md_padding(LE_KEYLEN + len(LE_MSG))
LE_X = b'&amount=999'
LE_FORGED_MSG = LE_MSG + LE_PAD + LE_X
LE_FORGED_TAG = sha256_continue(LE_TAG, LE_X, LE_KEYLEN + len(LE_MSG) + len(LE_PAD))
LE_TRUE_TAG = hashlib.sha256(SECRET_KEY + LE_FORGED_MSG).digest()

HMAC_KEY, HMAC_MSG = b'Jefe', b'what do ya want for nothing?'
K_PRIME = HMAC_KEY.ljust(64, b'\x00')
K_IPAD = bytes(b ^ 0x36 for b in K_PRIME)
K_OPAD = bytes(b ^ 0x5C for b in K_PRIME)
HMAC_INNER = hashlib.sha256(K_IPAD + HMAC_MSG).digest()
HMAC_TAG = hashlib.sha256(K_OPAD + HMAC_INNER).digest()
HMAC_EX_KEY = bytes.fromhex('000102030405060708090a0b0c0d0e0f')
HMAC_EX_IPAD = bytes(b ^ 0x36 for b in HMAC_EX_KEY[:4])
HMAC_EX_OPAD = bytes(b ^ 0x5C for b in HMAC_EX_KEY[:4])

# ================================================================ authenticated encryption
FLIP_P, FLIP_P2 = b'PAY 100', b'PAY 900'
FLIP_DELTA = bytes(a ^ b for a, b in zip(FLIP_P, FLIP_P2))

R = 0xE1 << 120


def gf128_mul(x, y):
    """GHASH multiplication in GF(2^128) modulo x^128 + x^7 + x^2 + x + 1 (GCM bit order)."""
    z, v = 0, x
    for i in range(127, -1, -1):
        if (y >> i) & 1:
            z ^= v
        v = (v >> 1) ^ R if v & 1 else v >> 1
    return z


def ghash(h, data_blocks):
    y, ys = 0, []
    for xblk in data_blocks:
        y = gf128_mul(y ^ xblk, h)
        ys.append(y)
    return y, ys


def pad16(b):
    return b + b'\x00' * (-len(b) % 16)


def gcm(key, iv, plaintext, aad=b''):
    h = i128(aes(key, bytes(16)))
    j0 = i128(iv + b'\x00\x00\x00\x01')
    mask = i128(aes(key, b128(j0)))
    c = b''
    for i in range(0, len(plaintext), 16):
        ctr = (j0 & ~0xFFFFFFFF) | ((j0 + 1 + i // 16) & 0xFFFFFFFF)
        z = aes(key, b128(ctr))
        c += bytes(p ^ k for p, k in zip(plaintext[i:i + 16], z))
    x = pad16(aad) + pad16(c) + (8 * len(aad)).to_bytes(8, 'big') + (8 * len(c)).to_bytes(8, 'big')
    xs = [i128(x[i:i + 16]) for i in range(0, len(x), 16)]
    s, ys = ghash(h, xs)
    return dict(H=h, J0=j0, M=mask, CTR1=j0 + 1, C=c, X=xs, Y=ys, S=s, T=b128(mask ^ s))


GCM_KEY, GCM_IV, GCM_P = bytes(16), bytes(12), bytes(16)
GCM = gcm(GCM_KEY, GCM_IV, GCM_P)

# IV reuse: confidentiality
REUSE_KEY = bytes.fromhex('feffe9928665731c6d6a8f9467308308')
REUSE_IV = bytes.fromhex('cafebabefacedbaddecaf888')
REUSE_P, REUSE_P2 = b'MEET AT THE DOCK', b'SEND MORE MONEY!'
REUSE_C = gcm(REUSE_KEY, REUSE_IV, REUSE_P)['C']
REUSE_C2 = gcm(REUSE_KEY, REUSE_IV, REUSE_P2)['C']
REUSE_XOR = bytes(a ^ b for a, b in zip(REUSE_C, REUSE_C2))
REUSE_RECOVERED = bytes(a ^ b for a, b in zip(REUSE_XOR, REUSE_P))

# Toy GHASH in GF(2^8) with the AES polynomial: GHASH = X1·H^2 ⊕ X2·H, tag = mask ⊕ GHASH
TOY_H, TOY_MASK = 0x57, 0xA3
TOY_X, TOY_X2, TOY_X3 = (0x4F, 0x4B), (0x4E, 0x4F), (0x47, 0x4F)


def toy_ghash(h, x):
    return gf_product(x[0], gf_product(h, h)) ^ gf_product(x[1], h)


TOY_T, TOY_T2, TOY_T3 = (TOY_MASK ^ toy_ghash(TOY_H, x) for x in (TOY_X, TOY_X2, TOY_X3))
TOY_CANDIDATES = [h for h in range(256) if toy_ghash(h, TOY_X) ^ toy_ghash(h, TOY_X2) == TOY_T ^ TOY_T2]
TOY_CANDIDATES_2 = [h for h in TOY_CANDIDATES if toy_ghash(h, TOY_X) ^ toy_ghash(h, TOY_X3) == TOY_T ^ TOY_T3]
TOY_FORGE_X = (0x41, 0x42)


def verify():
    from cryptography.hazmat.primitives import cmac as c_cmac
    from cryptography.hazmat.primitives.ciphers import algorithms
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    # toy CBC-MAC attacks
    assert A1_FORGED_TAG == A1_T2 and len(A1_FORGED) == 5
    assert A2_T4 == A2_T3 and A2_M4P != A2_M3P and A2_A1 == 48
    # toy CMAC birthday forgery: an internal collision, then a forgery accepted without the key
    assert B_INNER[0] == B_INNER[1] and B_M != B_M2 and B_REQ_TAG == B_FORGE_TAG and B_REQ != B_FORGE
    # AES and AES-CMAC (FIPS 197 C.1 and the 800-38B example values, checked with cryptography)
    assert aes(bytes(range(16)), bytes.fromhex('00112233445566778899aabbccddeeff')).hex() == \
        '69c4e0d86a7b0430d8cdb78070b4c55a'
    for msg in (b'', CMAC_MSG, bytes(range(40)), bytes(range(64))):
        ref = c_cmac.CMAC(algorithms.AES(CMAC_KEY)); ref.update(msg)
        assert aes_cmac(CMAC_KEY, msg) == ref.finalize()
    assert hx(CMAC_K1, 32) == 'FBEED618357133667C85E08F7236A8DE' and hx(CMAC_K2, 32) == 'F7DDAC306AE266CCF90BC11EE46D513B'
    assert CMAC_TAG_16.hex() == '070a16b46b4d4144f79bdd9dd04a287c' and CMAC_TAG_0.hex() == 'bb1d6929e95937287fa37d129b756746'
    # length extension and HMAC
    assert LE_FORGED_TAG == LE_TRUE_TAG and len(LE_PAD) == 38
    assert hmac_lib.new(HMAC_KEY, HMAC_MSG, hashlib.sha256).digest() == HMAC_TAG
    assert HMAC_TAG.hex().startswith('5bdcc146bf60754e')
    # AES-GCM against cryptography
    for key, iv, p, a in [(GCM_KEY, GCM_IV, GCM_P, b''), (REUSE_KEY, REUSE_IV, REUSE_P, b'header'),
                          (REUSE_KEY, REUSE_IV, bytes(range(37)), b'')]:
        g = gcm(key, iv, p, a)
        assert AESGCM(key).encrypt(iv, p, a or None) == g['C'] + g['T']
    assert hx(GCM['H'], 32) == '66E94BD4EF8A2C3B884CFA59CA342B2E'
    assert GCM['T'].hex() == 'ab6e47d42cec13bdf53a67b21257bddf'
    assert REUSE_RECOVERED == REUSE_P2
    # toy GHASH: H is among the candidates, and the second record pins it down
    assert TOY_H in TOY_CANDIDATES and TOY_CANDIDATES_2 == [TOY_H]
    assert all(FLIP_DELTA[i] == 0 for i in (0, 1, 2, 3, 5, 6)) and FLIP_DELTA[4] == 0x08
    return True


def summary():
    return dict(
        guess=[dict(n=n, one=p1, million=pm) for n, p1, pm in GUESS_ROWS],
        cbc_mac=dict(message='OKGO', rows=[[hx(v) for v in r] for r in CBC_ROWS], tag=hx(CBC_TAG)),
        attack1=dict(t=hx(A1_T), t2=hx(A1_T2), forged=[hx(v) for v in A1_FORGED], tag=hx(A1_FORGED_TAG)),
        attack2=dict(t1=hx(A2_T1), t2=hx(A2_T2), t3=hx(A2_T3), m3=[hx(v) for v in A2_M3P], m4=[hx(v) for v in A2_M4P]),
        birthday=dict(queries=B_QUERIES, pair=(hx(B_M[0]), hx(B_M2[0])), tag=hx(B_TAG), request=[hx(v) for v in B_REQ],
                      forged=[hx(v) for v in B_FORGE], forged_tag=hx(B_FORGE_TAG)),
        cmac=dict(W=hx(CMAC_W, 32), K1=hx(CMAC_K1, 32), K2=hx(CMAC_K2, 32), tag16=CMAC_TAG_16.hex(), tag0=CMAC_TAG_0.hex()),
        length_extension=dict(tag=LE_TAG.hex(), padding_bytes=len(LE_PAD), forged_tag=LE_FORGED_TAG.hex()),
        hmac=dict(inner=HMAC_INNER.hex(), tag=HMAC_TAG.hex()),
        gcm={k: (hx(v, 32) if isinstance(v, int) else v.hex() if isinstance(v, bytes) else [hx(u, 32) for u in v])
             for k, v in GCM.items()},
        reuse=dict(C=REUSE_C.hex(), C2=REUSE_C2.hex(), xor=REUSE_XOR.hex(), recovered=REUSE_RECOVERED.decode()),
        toy_ghash=dict(H=hx(TOY_H, 2), tags=[hx(TOY_T, 2), hx(TOY_T2, 2), hx(TOY_T3, 2)],
                       candidates=[hx(h, 2) for h in TOY_CANDIDATES], after_third=[hx(h, 2) for h in TOY_CANDIDATES_2]),
    )


if __name__ == '__main__':
    verify()
    import json
    print(json.dumps(summary(), indent=1))
    print('All Lecture 07 examples verified.')
