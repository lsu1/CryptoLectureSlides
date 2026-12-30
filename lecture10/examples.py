"""Reproduce Lecture 10 using public classroom inputs and fresh in-memory library keys.

The toy calculations illustrate correctness only. No application should use those keys.
The practical demonstration calls the cryptography package and retains no private data.
"""
from functools import lru_cache
from hashlib import sha256
from math import gcd
from struct import pack
from secrets import token_bytes
import hmac
import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def record(version=1, payload=b'APPROVED'):
    """Fixed-width tag, report ID, version and payload length, then the payload."""
    return pack('>4sHHI', b'LAB1', 74, version, len(payload)) + payload


def classroom_rsa():
    n, e, d = 55, 3, 27
    assert n == 5*11 and e*d == 1 + 2*40
    table = []
    for a, powers, expected in [(7,[7,49,36,31,26],28),(3,[3,9,26,16,36],42)]:
        assert [pow(a,j,n) for j in [1,2,4,8,16]] == powers
        sig = pow(a,d,n)
        assert sig == expected and pow(sig,e,n) == a
        table.append(dict(a=a, squares=powers, signature=sig, check=pow(sig,e,n)))
    assert all(pow(pow(a,d,n),e,n)==a for a in range(n))
    return table


def classical_elgamal():
    """Two fixed, classroom-only signing examples over the full group modulo 23."""
    p, g, x = 23, 5, 6
    assert {pow(g,t,p) for t in range(p-1)} == set(range(1,p))
    y = pow(g,x,p)
    assert y == 8
    traces = []
    for h,k,expected in [(13,7,(17,3,13,14,21)),(9,3,(10,5,3,19,11))]:
        assert gcd(k,p-1)==1
        r = pow(g,k,p)
        inv = pow(k,-1,p-1)
        s = (h-x*r)*inv % (p-1)
        assert 0 < r < p and 0 < s < p-1
        a, b = pow(y,r,p), pow(r,s,p)
        assert (r,s,a,b,a*b%p) == expected
        assert a*b%p == pow(g,h,p)
        traces.append(dict(h=h,k=k,inverse=inv,r=r,s=s,y_to_r=a,r_to_s=b,verified_value=a*b%p))
    return traces


@lru_cache(maxsize=1)
def library_demo():
    """A, B and C here represent separate users. Trust in the public key is assumed."""
    message = record()
    revised = record(2)
    assert message.hex() == '4c414231004a000100000008415050524f564544'
    assert len(message)==20 and sum(x!=y for x,y in zip(message,revised))==1
    assert sha256(message).hexdigest() == 'c93042e88692b404880e9e6f66f514ec5c16d9e8f2ac9e3efba96650be8299d9'
    assert sha256(revised).hexdigest() == 'e5269b30b0746046addccc9035ef74cfe20a33be58e860ecde6e1d6dac1f0b12'
    alice = rsa.generate_private_key(public_exponent=65537,key_size=2048)
    public_der = alice.public_key().public_bytes(serialization.Encoding.DER,
                                                serialization.PublicFormat.SubjectPublicKeyInfo)
    bob = serialization.load_der_public_key(public_der)
    carol = serialization.load_der_public_key(public_der)
    pss = padding.PSS(mgf=padding.MGF1(hashes.SHA256()),salt_length=32)
    signature = alice.sign(message,pss,hashes.SHA256())
    another = alice.sign(message,pss,hashes.SHA256())
    assert signature != another
    checks=[]
    for version, which, signed, supplied in [
        ('Version 1','First',signature,message),
        ('Version 1','Second',another,message),
        ('Version 2','First',signature,revised),
    ]:
        votes=[]
        for verifier in [bob,carol]:
            try:
                verifier.verify(signed,supplied,pss,hashes.SHA256())
            except InvalidSignature:
                votes.append('Reject')
            else:
                votes.append('Accept')
        assert votes==(['Accept','Accept'] if supplied==message else ['Reject','Reject'])
        checks.append((version,which,votes))
    em_bits = alice.key_size - 1
    em_len = (em_bits+7)//8
    hlen, salt_len = hashes.SHA256().digest_size, 32
    db_len = em_len-hlen-1
    assert (len(signature),em_len,db_len,db_len-salt_len-1)==(256,256,223,190)
    aes_key = token_bytes(32)
    assert len(aes_key)==32
    AESGCM(aes_key)
    return dict(record_hex=message.hex(' '),v1_digest=sha256(message).hexdigest(),
                v2_digest=sha256(revised).hexdigest(),signature_bytes=len(signature),
                distinct_pss_signatures=(signature != another),verifiers=['Bob','Carol'],
                verification_checks=checks,aes_key_bytes=len(aes_key))


def hmac_blocks():
    """Count HMAC calls for one already-initialised request without additional input.

    Fixed public values make this a classroom trace, not a generator or seed procedure.
    No real DRBG state is collected or printed.
    """
    k, v0 = bytes(range(32)), bytes(range(32,64))
    v1 = hmac.digest(k,v0,'sha256')
    v2 = hmac.digest(k,v1,'sha256')
    out = (v1+v2)[:48]
    new_k = hmac.digest(k,v2+b'\x00','sha256')
    new_v = hmac.digest(new_k,v2,'sha256')
    assert len(out)*8==384 and out[32:]==v2[:16]
    assert len(new_k)==len(new_v)==32
    assert 2**8==256 and len({0b00000000,0b11111111})==2
    return dict(request_bits=384,block_bits=256,output_bytes=len(out),
                bytes_from_each_block=[len(v1),len(out)-len(v1)],
                output_calls=2,update_calls=2,output_hex=out.hex())


def summary():
    return dict(rsa=classroom_rsa(),elgamal=classical_elgamal(),
                report=library_demo(),hmac=hmac_blocks())


def verify():
    summary()
    return True


def demonstration():
    """Project the acceptance decisions without displaying secret material."""
    result = library_demo()
    lines = [
        'LAB1   |   Report 074   |   APPROVED',
        'SHA-256 of each record (first 16 hex digits)',
        '  version 1    ' + result['v1_digest'][:16].upper(),
        '  version 2    ' + result['v2_digest'][:16].upper(),
        '',
        'RSA-PSS   |   SHA-256   |   32-byte salt',
        f"Signature size        {result['signature_bytes']} bytes",
        f"Signatures differ     {result['distinct_pss_signatures']}",
        '',
        'Record      Signature on v1       Bob       Carol',
    ]
    for version, which, votes in result['verification_checks']:
        lines.append(f"{version:<12}{which:<22}{votes[0]:<10}{votes[1]}")
    return '\n'.join(lines)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demo',action='store_true',help='Display the LAB1 demonstration for slides 27–28.')
    args=parser.parse_args()
    print(demonstration() if args.demo else json.dumps(summary(),indent=2))
