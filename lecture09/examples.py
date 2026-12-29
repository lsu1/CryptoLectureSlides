"""Check the classroom arithmetic for Lecture 09. The arithmetic uses public toy values. The HPKE check generates a separate key in memory.
These routines tabulate the diagrams. Use a standard encryption library for real data.
"""
import json
from functools import lru_cache
from math import ceil

P, Q, G, X, Y = 23, 11, 2, 6, 18
ORBIT = [pow(G, i, P) for i in range(Q)]
CASES = [
    # p, g, x, k, m, expected tuple (y, c1, s, c2, inverse)
    (23, 2, 6, 3, 9, (18, 8, 13, 2, 16)),
    (23, 2, 6, 5, 12, (18, 9, 3, 13, 8)),
    (23, 2, 6, 4, 9, (18, 16, 4, 13, 6)),
    (2357, 2, 1751, 1520, 2035, (1185, 1430, 2084, 697, 872)),
]


def trace(p, g, x, k, m, expected):
    """Check each party's computation separately, including message recovery."""
    y, c1 = pow(g, x, p), pow(g, k, p)
    s = pow(y, k, p)
    c2 = m * s % p
    shared = pow(c1, x, p)
    assert shared == s
    inv = pow(shared, -1, p)
    assert c2 * inv % p == m
    assert (y, c1, s, c2, inv) == expected
    return dict(p=p, g=g, x=x, k=k, m=m, y=y, c1=c1, c2=c2,
                sender_factor=s, receiver_factor=shared, inverse=inv, recovered=c2 * inv % p)


@lru_cache(maxsize=1)
def check_hpke():
    """Single-shot base mode. The Suite API accepts info and uses empty AAD."""
    from cryptography.hazmat.primitives import hpke
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
    from cryptography.exceptions import InvalidTag
    suite = hpke.Suite(hpke.KEM.X25519, hpke.KDF.HKDF_SHA256, hpke.AEAD.AES_128_GCM)
    private = X25519PrivateKey.generate()
    public = private.public_key()
    info = b"MH6003 lab report v1"
    report = bytes(range(256))*4
    packet = suite.encrypt(report, public, info)
    assert suite.decrypt(packet, private, info) == report
    assert hpke.KEM.X25519.enc_length() == 32
    assert len(packet)==1072
    try:
        suite.decrypt(packet, private, b"MH6003 lab report v2")
    except InvalidTag:
        pass
    else:
        raise AssertionError('The receiver accepted different setup information')
    return dict(enc=32, plaintext=len(report), tag=16, transmitted=len(packet),
                matching_context_accepted=True, different_context_rejected=True)


def verify():
    assert set(ORBIT) == {1, 2, 3, 4, 6, 8, 9, 12, 13, 16, 18}
    assert len(set(ORBIT)) == Q and pow(G, Q, P) == 1 and pow(G, X, P) == Y
    assert ORBIT == [1, 2, 4, 8, 16, 9, 18, 13, 3, 6, 12]
    assert [pow(2, j, 7) for j in range(1, 4)] == [2, 4, 1]
    assert [pow(3, j, 7) for j in range(1, 7)] == [3, 2, 6, 4, 5, 1]
    assert [pow(4, j, 7) for j in range(1, 4)] == [4, 2, 1]
    assert [pow(5, j, 7) for j in range(1, 7)] == [5, 4, 6, 2, 3, 1]
    assert [pow(6, j, 7) for j in range(1, 3)] == [6, 1]
    assert pow(3, 17, 7) == pow(3, 5, 7) == 5
    assert pow(2, 17, P) == Y and pow(13, -1, P) == 16
    assert pow(2, 11, P) == 1 and pow(5, 11, P) == P - 1
    for case in CASES:
        trace(*case)
    for m in ORBIT:
        for x in range(1, Q):
            for k in range(1, Q):
                s = pow(pow(G, x, P), k, P)
                c1, c2 = pow(G, k, P), m * s % P
                assert c1 in ORBIT and c2 in ORBIT
                assert c2 * pow(pow(c1, x, P), -1, P) % P == m
    assert ceil(P.bit_length() / 8) == 1
    assert 32 + 1024 + 16 == 1072
    check_hpke()
    return True


def summary():
    verify()
    return dict(powers_of_two_mod_23=ORBIT,
                powers_mod_7={str(b): [pow(b, j, 7) for j in range(1, 7)]
                              for b in range(1, 7)},
                traces=[trace(*case) for case in CASES],
                subgroup_roundtrips_checked=Q * (Q - 1) ** 2,
                hpke_one_shot_bytes=check_hpke())


if __name__ == '__main__':
    print(json.dumps(summary(), indent=2))
