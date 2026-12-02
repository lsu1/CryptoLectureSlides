"""Worked examples for Lecture 04: block-cipher modes of operation.

E_K is the Lecture 02 toy cipher (16-bit block, four fixed round keys). It is used
only as a black box, so every mode calculation on the slides is a table lookup
followed by XOR. The ECB picture uses the Lecture 03 AES-128 implementation.
Run this file directly to check every example.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Appended (not prepended) so this folder's own modules always win name lookups.
sys.path.append(str(ROOT.parent / 'lecture02'))
sys.path.append(str(ROOT.parent / 'lecture03'))
from crypto_examples import toy_encrypt, toy_decrypt, TOY_PLAINTEXT, TOY_CIPHERTEXT  # noqa: E402

BLOCK_BITS = 16
MASK = (1 << BLOCK_BITS) - 1


def E(x):
    return toy_encrypt(x)


def D(y):
    return toy_decrypt(y)


def h(x, digits=4):
    return f'{x:0{digits}X}'


def text_blocks(text):
    """Two ASCII characters per 16-bit block."""
    data = text.encode('ascii')
    assert len(data) % 2 == 0
    return [int.from_bytes(data[i:i + 2], 'big') for i in range(0, len(data), 2)]


# ---------------------------------------------------------------- the five modes
def ecb(blocks):
    return [E(p) for p in blocks]


def ecb_dec(blocks):
    return [D(c) for c in blocks]


def cbc(blocks, iv):
    out, prev, rows = [], iv, []
    for p in blocks:
        x = p ^ prev
        c = E(x)
        rows.append(dict(p=p, prev=prev, x=x, c=c))
        out.append(c)
        prev = c
    return out, rows


def cbc_dec(blocks, iv):
    out, prev = [], iv
    for c in blocks:
        out.append(D(c) ^ prev)
        prev = c
    return out


def cfb(blocks, iv):
    out, prev, rows = [], iv, []
    for p in blocks:
        o = E(prev)
        c = o ^ p
        rows.append(dict(p=p, inp=prev, o=o, c=c))
        out.append(c)
        prev = c
    return out, rows


def cfb_dec(blocks, iv):
    out, prev = [], iv
    for c in blocks:
        out.append(E(prev) ^ c)
        prev = c
    return out


def ofb_stream(iv, n):
    o, rows = iv, []
    for _ in range(n):
        prev = o
        o = E(o)
        rows.append(dict(inp=prev, o=o))
    return rows


def ofb(blocks, iv):
    rows = ofb_stream(iv, len(blocks))
    for r, p in zip(rows, blocks):
        r.update(p=p, c=p ^ r['o'])
    return [r['c'] for r in rows], rows


def ctr_block(nonce, i):
    """Toy counter block: 8-bit nonce || 8-bit counter (scaled from 64 || 64)."""
    assert 0 <= nonce < 256 and 0 <= i < 256
    return (nonce << 8) | i


def ctr(blocks, nonce):
    rows = []
    for i, p in enumerate(blocks):
        t = ctr_block(nonce, i)
        o = E(t)
        rows.append(dict(t=t, o=o, p=p, c=p ^ o))
    return [r['c'] for r in rows], rows


# ------------------------------------------------------------- the running example
MESSAGE_TEXT = 'NONOGO'                       # blocks "NO" "NO" "GO"
MESSAGE = text_blocks(MESSAGE_TEXT)            # 4E4F 4E4F 474F
IV = 0x5A3C
NONCE = 0x7C

ECB_C = ecb(MESSAGE)
CBC_C, CBC_ROWS = cbc(MESSAGE, IV)
CFB_C, CFB_ROWS = cfb(MESSAGE, IV)
OFB_C, OFB_ROWS = ofb(MESSAGE, IV)
CTR_C, CTR_ROWS = ctr(MESSAGE, NONCE)

# ----------------------------------------------------------------- IV misuse
# CBC, same key and same IV, two messages that share a first block.
CBC_REUSE_TEXT = 'NOGOGO'
CBC_REUSE_C, _ = cbc(text_blocks(CBC_REUSE_TEXT), IV)

# CBC with a predictable next IV: the attacker tests a guess G for the hidden P1.
PRED_IV_NEXT = IV + 1                          # the attacker predicts IV' = IV + 1
PRED_SECRET = text_blocks('NO')[0]             # the hidden first block
PRED_C1 = E(PRED_SECRET ^ IV)
PRED_TESTS = []
# The sender increments the IV for every message, so each test uses the next IV:
# test 1 gets IV' = IV + 1, test 2 gets IV'' = IV + 2.
for k, guess_text in enumerate(['GO', 'NO'], 1):
    g = text_blocks(guess_text)[0]
    iv_k = IV + k
    chosen = g ^ IV ^ iv_k
    inp = chosen ^ iv_k
    c1n = E(inp)
    PRED_TESTS.append(dict(guess=guess_text, g=g, iv=iv_k, chosen=chosen, inp=inp, c=c1n, match=c1n == PRED_C1))

# The same trick tests any block i: aim the CBC input at G xor C_{i-1}, which the attacker
# can read. Target P2 here, with the next IV after the two tests above (IV + 3).
PRED_ANY_IV = IV + 3
PRED_ANY_G = text_blocks('NO')[0]
PRED_ANY_CHOSEN = PRED_ANY_G ^ CBC_C[0] ^ PRED_ANY_IV
PRED_ANY_INP = PRED_ANY_CHOSEN ^ PRED_ANY_IV
PRED_ANY_C = E(PRED_ANY_INP)


def test_block(i, guess, iv_next, ciphertext=None, iv=IV):
    """Return True if the chosen-plaintext test says block i (1-based) equals guess."""
    ciphertext = CBC_C if ciphertext is None else ciphertext
    prev = iv if i == 1 else ciphertext[i - 2]
    chosen = guess ^ prev ^ iv_next
    return E(chosen ^ iv_next) == ciphertext[i - 1]


# CFB with a reused IV: C1 XOR C1' = P1 XOR P1'.
CFB_REUSE_TEXT = 'GONOGO'
CFB_REUSE_C, _ = cfb(text_blocks(CFB_REUSE_TEXT), IV)
# Shared first block: C1 = C1', so block 2 also shares its mask Ek(C1) and leaks P2 xor P2'.
CFB_PREFIX_TEXT = 'NOGOGO'
CFB_PREFIX_C, _ = cfb(text_blocks(CFB_PREFIX_TEXT), IV)

# OFB and CTR with a reused IV / nonce: the same keystream masks both messages.
STREAM_REUSE_TEXT = 'GOGONO'
OFB_REUSE_C, _ = ofb(text_blocks(STREAM_REUSE_TEXT), IV)
CTR_REUSE_C, _ = ctr(text_blocks(STREAM_REUSE_TEXT), NONCE)

# ---------------------------------------------------------------- partial blocks
def bit_pad(bits, block_bits):
    """Append one 1 bit, then 0 bits up to a block boundary (always at least one bit)."""
    k = block_bits - (len(bits) % block_bits)
    return bits + '1' + '0' * (k - 1)


def bit_unpad(bits):
    stripped = bits.rstrip('0')
    assert stripped.endswith('1')
    return stripped[:-1]


def pkcs7_pad(data, block_bytes):
    k = block_bytes - (len(data) % block_bytes)
    return data + bytes([k]) * k


def pkcs7_unpad(data, block_bytes):
    k = data[-1]
    if not 1 <= k <= block_bytes or data[-k:] != bytes([k]) * k:
        raise ValueError('invalid padding')
    return data[:-k]


PKCS_TEXT = b'MEET AT NOON.'                    # 13 bytes in a 16-byte block
PKCS_PADDED = pkcs7_pad(PKCS_TEXT, 16)
PKCS_FULL_PAD = pkcs7_pad(b'X' * 16, 16)[16:]

# ECB with bit padding: one final byte X becomes the 16-bit block X || 80.
ECB_PAD_BYTE = 0x47                            # 'G'
ECB_PAD_BLOCK = (ECB_PAD_BYTE << 8) | 0x80
ECB_PAD_C = E(ECB_PAD_BLOCK)
ECB_DICTIONARY = {E((x << 8) | 0x80): x for x in range(256)}

# Partial final block in CTR: XOR with the leading bits of the keystream block.
CTR_PARTIAL_BYTE = 0x47
CTR_PARTIAL_O = E(ctr_block(NONCE, 2))
CTR_PARTIAL_C = CTR_PARTIAL_BYTE ^ (CTR_PARTIAL_O >> 8)

# ------------------------------------------------------------ ciphertext stealing
# Plaintext 'NO' + 'G': one full block and an 8-bit partial block (M = 8).
CTS_P1 = text_blocks('NO')[0]
CTS_PN = 0x47
CTS_M = 8


def ecb_cts(p1, pn, m=CTS_M):
    e = E(p1)
    head, tail = e >> (16 - m), e & ((1 << (16 - m)) - 1)
    d = (pn << (16 - m)) | tail
    return dict(e=e, head=head, tail=tail, d=d, c_prev=E(d), c_last=head)


def ecb_cts_dec(c_prev, c_last, m=CTS_M):
    d = D(c_prev)
    pn, tail = d >> (16 - m), d & ((1 << (16 - m)) - 1)
    return D((c_last << (16 - m)) | tail), pn


def cbc_cts(p1, pn, iv, m=CTS_M):
    x = E(p1 ^ iv)
    b, cc = x >> (16 - m), x & ((1 << (16 - m)) - 1)
    a_pad = pn << (16 - m)                       # A || zero padding
    y = E(a_pad ^ x)
    return dict(x=x, b=b, c=cc, a_pad=a_pad, y_in=a_pad ^ x, y=y, c_prev=y, c_last=b)


def cbc_cts_dec(c_prev, c_last, iv, m=CTS_M):
    z = D(c_prev)                                # (A || 0) XOR (B || C)
    a = (z >> (16 - m)) ^ c_last
    cc = z & ((1 << (16 - m)) - 1)
    x = (c_last << (16 - m)) | cc
    return D(x) ^ iv, a, z


ECB_CTS = ecb_cts(CTS_P1, CTS_PN)
CBC_CTS = cbc_cts(CTS_P1, CTS_PN, IV)


# ------------------------------------------------------------------ ECB picture
def ecb_picture(path_plain, path_ecb, path_cbc):
    """Draw a flat-colour padlock, then encrypt its RGB bytes with AES-128.

    Each 16-byte block covers 5 1/3 pixels. A flat colour region repeats the same
    plaintext block, so ECB repeats the same ciphertext block there.
    """
    from PIL import Image, ImageDraw
    from aes_trace import encrypt_trace
    w, hgt = 192, 144
    paper, navy, coral = (246, 244, 238), (19, 43, 60), (216, 92, 54)
    img = Image.new('RGB', (w, hgt), paper)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([56, 14, 136, 96], radius=38, outline=coral, width=16)
    d.rectangle([36, 60, 156, 134], fill=navy)
    d.ellipse([84, 78, 108, 102], fill=paper)
    d.rectangle([91, 92, 101, 120], fill=paper)
    data = img.tobytes()
    key = bytes(range(16))

    def enc(block):
        return bytes.fromhex(encrypt_trace(block, key)[-1]['end'])

    blocks = [data[i:i + 16] for i in range(0, len(data), 16)]
    cache, ecb_out = {}, bytearray()
    for b in blocks:
        if b not in cache:
            cache[b] = enc(b)
        ecb_out += cache[b]
    prev, cbc_out = bytes.fromhex('5A3C' * 8), bytearray()
    for b in blocks:
        prev = enc(bytes(u ^ v for u, v in zip(b, prev)))
        cbc_out += prev
    img.save(path_plain)
    Image.frombytes('RGB', (w, hgt), bytes(ecb_out)).save(path_ecb)
    Image.frombytes('RGB', (w, hgt), bytes(cbc_out)).save(path_cbc)
    return dict(blocks=len(blocks), distinct_plain=len(cache))


# ------------------------------------------------------------------- self-check
def verify():
    assert E(TOY_PLAINTEXT) == TOY_CIPHERTEXT == 0xD9F0
    assert all(D(E(x)) == x for x in range(1 << 16))
    assert MESSAGE == [0x4E4F, 0x4E4F, 0x474F]
    assert ECB_C[0] == ECB_C[1] != ECB_C[2]
    assert ecb_dec(ECB_C) == MESSAGE
    assert cbc_dec(CBC_C, IV) == MESSAGE and len(set(CBC_C)) == 3
    assert cfb_dec(CFB_C, IV) == MESSAGE and len(set(CFB_C)) == 3
    o, _ = ofb(OFB_C, IV)
    assert o == MESSAGE and len(set(OFB_C)) == 3
    c, _ = ctr(CTR_C, NONCE)
    assert c == MESSAGE and len(set(CTR_C)) == 3
    # CBC equations
    for i, r in enumerate(CBC_ROWS):
        prev = IV if i == 0 else CBC_C[i - 1]
        assert r['c'] == E(r['p'] ^ prev) and D(r['c']) ^ prev == r['p']
    # IV misuse
    assert CBC_REUSE_C[0] == CBC_C[0] and CBC_REUSE_C[1] != CBC_C[1]
    assert [t['match'] for t in PRED_TESTS] == [False, True]
    assert [t['iv'] for t in PRED_TESTS] == [IV + 1, IV + 2]
    assert PRED_ANY_INP == PRED_ANY_G ^ CBC_C[0] and PRED_ANY_C == CBC_C[1]
    for i, block in enumerate(MESSAGE, 1):                 # any block, any next IV
        for nxt in (IV + 1, IV + 7, 0x0000, 0xFFFF):
            assert test_block(i, block, nxt)
            assert not test_block(i, block ^ 0x0100, nxt)
    assert all(t['inp'] == t['chosen'] ^ t['iv'] == t['g'] ^ IV for t in PRED_TESTS)
    p2 = text_blocks(CFB_REUSE_TEXT)
    assert CFB_C[0] ^ CFB_REUSE_C[0] == MESSAGE[0] ^ p2[0]
    assert CFB_C[1] ^ CFB_REUSE_C[1] != MESSAGE[1] ^ p2[1]   # later blocks differ
    q = text_blocks(CFB_PREFIX_TEXT)
    assert CFB_PREFIX_C[0] == CFB_C[0]                                   # shared block visible
    assert CFB_C[1] ^ CFB_PREFIX_C[1] == MESSAGE[1] ^ q[1]                # first differing block leaks
    assert CFB_C[2] ^ CFB_PREFIX_C[2] != MESSAGE[2] ^ q[2]                # then the masks diverge
    p3 = text_blocks(STREAM_REUSE_TEXT)
    for a, b, pa, pb in zip(OFB_C, OFB_REUSE_C, MESSAGE, p3):
        assert a ^ b ^ pa == pb
    for a, b, pa, pb in zip(CTR_C, CTR_REUSE_C, MESSAGE, p3):
        assert a ^ b ^ pa == pb
    # padding
    assert bit_pad('1' * 123, 128).endswith('1' * 123 + '10000') and len(bit_pad('1' * 123, 128)) == 128
    assert bit_pad('0' * 128, 128)[128:] == '1' + '0' * 127
    for n in range(0, 40):
        for bits in ['0' * n, '1' * n, ('10' * 40)[:n]]:
            assert bit_unpad(bit_pad(bits, 16)) == bits
    assert PKCS_PADDED[13:] == b'\x03\x03\x03' and PKCS_FULL_PAD == b'\x10' * 16
    for n in range(0, 40):
        msg = bytes(range(n))
        assert pkcs7_unpad(pkcs7_pad(msg, 16), 16) == msg
    assert len(ECB_DICTIONARY) == 256 and ECB_DICTIONARY[ECB_PAD_C] == ECB_PAD_BYTE
    assert (CTR_PARTIAL_C ^ (CTR_PARTIAL_O >> 8)) == CTR_PARTIAL_BYTE
    # ciphertext stealing
    assert ecb_cts_dec(ECB_CTS['c_prev'], ECB_CTS['c_last']) == (CTS_P1, CTS_PN)
    p1, a, _ = cbc_cts_dec(CBC_CTS['c_prev'], CBC_CTS['c_last'], IV)
    assert (p1, a) == (CTS_P1, CTS_PN)
    for x in range(0, 65536, 97):
        for y in range(0, 256, 13):
            assert ecb_cts_dec(**{k: v for k, v in ecb_cts(x, y).items() if k in ('c_prev', 'c_last')}) == (x, y)
            r = cbc_cts(x, y, IV)
            assert cbc_cts_dec(r['c_prev'], r['c_last'], IV)[:2] == (x, y)
    return True


def summary():
    return dict(
        message=[h(x) for x in MESSAGE], iv=h(IV), nonce=h(NONCE, 2),
        ecb=[h(x) for x in ECB_C], cbc=[h(x) for x in CBC_C], cfb=[h(x) for x in CFB_C],
        ofb=[h(x) for x in OFB_C], ctr=[h(x) for x in CTR_C],
        ofb_keystream=[h(r['o']) for r in OFB_ROWS], ctr_keystream=[h(r['o']) for r in CTR_ROWS],
        cbc_reuse=[h(x) for x in CBC_REUSE_C], cfb_reuse=[h(x) for x in CFB_REUSE_C],
        ofb_reuse=[h(x) for x in OFB_REUSE_C], ctr_reuse=[h(x) for x in CTR_REUSE_C],
        predictable_iv=dict(iv=h(IV), next_iv=h(PRED_IV_NEXT), observed_c1=h(PRED_C1),
                            tests=[{k: (h(v) if isinstance(v, int) and not isinstance(v, bool) else v)
                                    for k, v in t.items()} for t in PRED_TESTS]),
        predictable_iv_any_block=dict(target='P2', next_iv=h(PRED_ANY_IV), chosen=h(PRED_ANY_CHOSEN),
                                      cbc_input=h(PRED_ANY_INP), returned=h(PRED_ANY_C), c2=h(CBC_C[1])),
        pkcs7=PKCS_PADDED.hex(' ').upper(),
        ecb_bit_pad=dict(block=h(ECB_PAD_BLOCK), c=h(ECB_PAD_C)),
        ctr_partial=dict(byte=h(CTR_PARTIAL_BYTE, 2), keystream=h(CTR_PARTIAL_O), c=h(CTR_PARTIAL_C, 2)),
        ecb_cts={k: h(v, 2 if k in ('head', 'tail', 'c_last') else 4) for k, v in ECB_CTS.items()},
        cbc_cts={k: h(v, 2 if k in ('b', 'c', 'c_last') else 4) for k, v in CBC_CTS.items()},
    )


if __name__ == '__main__':
    verify()
    import json
    print(json.dumps(summary(), indent=1))
    print('All Lecture 04 examples verified.')
