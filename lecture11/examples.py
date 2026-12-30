"""Recompute the whiteboard examples. Demonstrate ML-KEM with a fresh in-memory key."""
from functools import lru_cache
from math import comb
from cryptography.hazmat.primitives.asymmetric import mlkem


def classroom(a,b):
    p,g=23,2
    x,y=pow(g,a,p),pow(g,b,p)
    left,right=pow(y,a,p),pow(x,b,p)
    assert left==right
    return dict(shares=[x,y],shared=left)


@lru_cache(maxsize=1)
def summary():
    client=mlkem.MLKEM768PrivateKey.generate()
    public_key=client.public_key()
    server_secret,ciphertext=public_key.encapsulate()
    client_secret=client.decapsulate(ciphertext)
    # Retain lengths and a single test result. Do not log any key material.
    return dict(pairwise=[comb(i,2) for i in (12,13)],
                dh=[classroom(4,5),classroom(2,5)],
                kem=dict(public_key=len(public_key.public_bytes_raw()),ciphertext=len(ciphertext),
                         total=len(public_key.public_bytes_raw())+len(ciphertext),
                         shared_bytes=len(client_secret),agree=client_secret==server_secret))


def verify():
    results=summary()
    assert results['pairwise']==[66,78]
    assert results['dh']==[dict(shares=[16,9],shared=6),dict(shares=[4,9],shared=12)]
    assert results['kem']==dict(public_key=1184,ciphertext=1088,total=2272,shared_bytes=32,agree=True)
    assert 800+768==1568 and 1568*2==3136
    return True


def demonstration():
    v=summary()['kem']
    return '\n'.join([f"Encapsulation key        {v['public_key']:,} bytes",
                      f"Ciphertext               {v['ciphertext']:,} bytes",
                      f"Total public fields      {v['total']:,} bytes",
                      f"Local secret length         {v['shared_bytes']} bytes",
                      "Shared secrets agree       "+('Yes' if v['agree'] else 'No')])


if __name__=='__main__':
    import json,sys
    verify()
    print(demonstration() if '--demo' in sys.argv else json.dumps(summary(),indent=2))
