"""Verify the classroom arithmetic and a file round trip with standard library APIs.

The small integer examples only demonstrate correctness. The file example uses
fresh keys and randomness on each run. Only lengths and test outcomes are saved.
"""
from math import gcd
from functools import lru_cache
from os import urandom
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag


def totient(n):
    return sum(gcd(a,n)==1 for a in range(1,n+1))


def arithmetic():
    assert pow(2,27,15)==8 and pow(7,5,15)==7
    assert pow(11,3,33)==11 and pow(27,7,33)==3
    assert 19*19-45*8 == 1
    assert pow(19,-1,45)==19 and pow(5,-1,18)==11
    assert (totient(15),pow(2,8,15),8%3,8%5)==(8,1,2,3)
    assert (totient(21),pow(2,16,21),16%3,16%7)==(12,16,1,2)
    assert 61*53==3233 and totient(3233)==3120
    assert 2*3120-367*17==1 and pow(17,-1,3120)==2753
    assert [pow(37,i,3233) for i in (1,2,4,8,16,17)]==[37,1369,2254,1473,386,1350]
    assert pow(1350,2753,3233)==37
    assert 3*11==33 and totient(33)==20 and pow(3,-1,20)==7
    assert (pow(4,3,33),pow(31,2,33),pow(31,4,33),pow(3,3,33))==(31,4,16,27)
    cases=[]
    for n,e,d in [(33,3,7),(3233,17,2753)]:
        assert all(pow(pow(m,e,n),d,n)==m for m in range(n))
        cases.append(dict(n=n,e=e,d=d,representatives_checked=n))
    rows=[]
    product=1
    for i in range(12):
        exponent=2**i
        residue=pow(1350,exponent,3233)
        if exponent & 2753:
            product=product*residue%3233
            rows.append((exponent,residue,product))
    assert sum(t[0] for t in rows)==2753 and product==37
    return {'round_trips':cases,'selected_powers':rows}


@lru_cache(maxsize=1)
def envelope():
    """In-memory AES-GCM and RSA-OAEP example with a fixed external context."""
    recipient=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    public=recipient.public_key()
    oaep=padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=None)
    key=AESGCM.generate_key(bit_length=256)
    nonce=urandom(12)
    context=b'MH6003|08|file-v1'
    plaintext=b'A'*(2**20)
    wrapped=public.encrypt(key,oaep)
    second=public.encrypt(key,oaep)
    assert wrapped!=second
    assert recipient.decrypt(second,oaep)==key
    sealed=AESGCM(key).encrypt(nonce,plaintext,context)
    ciphertext,tag=sealed[:-16],sealed[-16:]
    recovered=recipient.decrypt(wrapped,oaep)
    assert recovered==key
    assert AESGCM(recovered).decrypt(nonce,ciphertext+tag,context)==plaintext
    try:
        AESGCM(recovered).decrypt(nonce,sealed,b'MH6003|08|file-v2')
    except InvalidTag:
        pass
    else:
        raise AssertionError('Unexpected acceptance of a different context')
    k=recipient.key_size//8
    h=hashes.SHA256().digest_size
    limit=k-2*h-2
    assert limit==190 and limit-len(key)==158 and k-h-1==223
    at_limit=public.encrypt(bytes(limit),oaep)
    assert recipient.decrypt(at_limit,oaep)==bytes(limit)
    try:
        public.encrypt(bytes(limit+1),oaep)
    except ValueError:
        pass
    else:
        raise AssertionError('Unexpected acceptance of an oversized OAEP input')
    lengths=list(map(len,(wrapped,nonce,ciphertext,tag)))
    assert lengths==[256,12,1048576,16] and sum(lengths)==1048860
    return {'W_N_C_T_bytes':lengths,'envelope_bytes':sum(lengths),
            'max_input_bytes':limit,'fresh_OAEP_encodings_differ':True,
            'recovered_file_matches':True,'changed_context_rejected':True,
            'oversized_input_rejected':True}


def summary():
    return {**arithmetic(), **envelope()}


def verify():
    summary()
    return True


if __name__ == '__main__':
    print(summary())
