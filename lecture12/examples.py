"""Reproduce small group calculations and check standard library operations offline."""
from functools import lru_cache
from cryptography.hazmat.primitives.asymmetric import ec, mldsa
from cryptography.hazmat.primitives import hashes

# Hand calculations on a classroom curve only. Use a library for real keys.
P,Q,G=(3,10),(18,3),(17,3)
p=23
def on_curve(point):
    if point is None: return True
    x,y=point
    return (y*y-x**3-x-1)%p==0


def add(A,B):
    assert on_curve(A) and on_curve(B)
    if A is None: return B
    if B is None: return A
    x,y=A
    u,v=B
    if x==u and (y+v)%p==0: return None
    slope=((3*x*x+1)*pow(2*y,-1,p) if x==u else (v-y)*pow(u-x,-1,p))%p
    a=(slope*slope-x-u)%p
    C=(a,(slope*(x-a)-y)%p)
    assert on_curve(C)
    return C


def times(n,A=G):
    point=None
    for i in range(n):
        point=add(point,A)
    return point


def trace(a,b):
    A,B=times(a),times(b)
    joint=times(a,B)
    assert joint==times(b,A)
    return [A,B,joint]


def teaching_signature():
    # All inputs are supplied on the slides.
    n,d,k,e=7,5,2,4
    Y=times(d)
    r=times(k)[0]%n
    s=pow(k,-1,n)*(e+r*d)%n
    w=pow(s,-1,n)
    u,v=e*w%n,r*w%n
    point=add(times(u),times(v,Y))
    return dict(public=Y,signature=(r,s),inverse=w,scalars=(u,v),point=point,verified=point[0]%n==r)


@lru_cache(maxsize=1)
def summary():
    alice=ec.generate_private_key(ec.SECP256R1())
    bob=ec.generate_private_key(ec.SECP256R1())
    ok=alice.exchange(ec.ECDH(),bob.public_key())==bob.exchange(ec.ECDH(),alice.public_key())
    # Separate signing key and fixed, public demonstration message.
    record=b'LAB1\x00\x4a\x00\x01\x00\x00\x00\x08APPROVED'
    signer=ec.generate_private_key(ec.SECP256R1())
    sig=signer.sign(record,ec.ECDSA(hashes.SHA256()))
    signer.public_key().verify(sig,record,ec.ECDSA(hashes.SHA256()))
    key=mldsa.MLDSA65PrivateKey.generate()
    signature=key.sign(record)
    key.public_key().verify(signature,record)
    return dict(addition=add(P,Q),doubling=add(P,P),cycle=[times(i) for i in range(1,8)],
                exchanges=[trace(2,3),trace(3,4)],ecdsa=teaching_signature(),
                demo=dict(p256_match=ok,record_bytes=len(record),ecdsa='Accept',
                          public_bytes=len(key.public_key().public_bytes_raw()),
                          signature_bytes=len(signature),ml_dsa='Accept'))


def verify():
    t=summary()
    assert t['addition']==(6,19) and t['doubling']==(7,12) and times(4,P)==G
    assert t['cycle']==[(17,3),(13,16),(5,4),(5,19),(13,7),(17,20),None]
    assert sum(on_curve((u,v)) for u in range(p) for v in range(p))+1==28
    assert [row[2] for row in t['exchanges']]==[(17,20),(13,7)]
    assert t['ecdsa']==dict(public=(13,7),signature=(6,3),inverse=5,scalars=(6,2),point=(13,16),verified=True)
    assert t['demo']==dict(p256_match=True,record_bytes=20,ecdsa='Accept',
                            public_bytes=1952,signature_bytes=3309,ml_dsa='Accept')
    assert t["demo"]["signature_bytes"] <= 4096 < 16224
    assert 4096-3309==787 and 3309*1000==3309000
    assert 3309+900-4096==113
    return True


def demonstration():
    d=summary()['demo']
    return '\n'.join(['P-256 shared secrets agree    '+('Yes' if d['p256_match'] else 'No'),
                       f"Approval record               {d['record_bytes']} bytes",
                       f"ECDSA verification            {d['ecdsa']}",
                       f"ML-DSA-65 public key          {d['public_bytes']:,} bytes",
                       f"ML-DSA-65 signature           {d['signature_bytes']:,} bytes",
                       f"ML-DSA-65 verification        {d['ml_dsa']}"])


if __name__=='__main__':
    import json,sys
    verify()
    print(demonstration() if '--demo' in sys.argv else json.dumps(summary(),indent=2))
