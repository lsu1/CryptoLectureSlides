"""Lecture 07 slide content: message authentication codes and authenticated encryption.

Scope follows the supplied reference deck (MH4311 Lecture 11, Message Authentication Code,
Wu Hongjun), in its order, as a 2-hour lecture with one 10-minute break. Every number is
taken from mac_examples.py, which computes and checks it.
"""
from copy import deepcopy

from deck_schema import Note, slide, P, B, C, M, T, Two, D
import mac_examples as X
from mac_examples import hx

slides, SESSION_PLAN = [], []


def s(title, blocks, **kw):
    kw.setdefault('section', 'MESSAGE AUTHENTICATION')
    return slide(title, blocks, **kw)


def divider(title, lines, take, section, notes, minutes=.5):
    return slide(title, [P(t) for t in lines], section=section, kind='divider', take=take, minutes=minutes, notes=notes)


def words(b, n=None):
    v = b.hex().upper() if isinstance(b, bytes) else hx(b, 32)
    v = v if n is None else v[:n]
    return ' '.join(v[i:i + 8] for i in range(0, len(v), 8))


def blk(v):
    return hx(v)


def sci(v):
    m, e = f'{v:.1e}'.split('e')
    return f'{m} × 10{str(int(e)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))}'


def chain_text(msg):
    _, rows = X.cbc_mac(msg, trace=True)
    out, prev = [], 0
    for i, (m, x, v) in enumerate(rows, 1):
        out.append(f'block {i}: {blk(prev)} ⊕ {blk(m)} = {blk(x)}  →  Eₖ({blk(x)}) = {blk(v)}')
        prev = v
    return '\n'.join(out)


GF = X.gf_product
TOY_DIFF = (X.TOY_X[0] ^ X.TOY_X2[0], X.TOY_X[1] ^ X.TOY_X2[1])
TOY_MASK_FOUND = X.TOY_T ^ X.toy_ghash(X.TOY_H, X.TOY_X)
TOY_FORGE_T = TOY_MASK_FOUND ^ X.toy_ghash(X.TOY_H, X.TOY_FORGE_X)
assert TOY_MASK_FOUND == X.TOY_MASK

# ======================================================================== PART 1
cover = slide('Message authentication codes', section='LECTURE 07', kind='cover', minutes=1,
              notes='Lecture 06 built hash functions; Lecture 04 built CBC mode. Today both return as MACs, and the '
                    'lecture ends with authenticated encryption, which gives confidentiality and integrity together. '
                    'The cover shows a CBC-MAC chain ending in its tag.')

intro = [
    s('Today: message authentication', [
        T(['Part', 'Material'], [
            ['1', 'What a MAC is and how strong it must be · CBC-MAC and two forgeries on it · CMAC, its subkeys and '
                  'its birthday bound'],
            ['Break', '10 minutes'],
            ['2', 'MACs from hash functions and HMAC · authenticated encryption, Encrypt-then-MAC and AEAD · AES-GCM '
                  'and why its IV must never repeat']], [120, 736]),
        P('Old friends return: CBC mode from Lecture 04, hash functions from Lecture 06, the birthday attack from '
          'Lecture 05, and the GF(2⁸) arithmetic of Lecture 03.')],
        take='Encryption hides a message; a MAC proves that nobody has changed it.', minutes=2,
        notes='Show the two-part structure and the break. In the reference’s course outline this lecture completes the '
              'part on hash functions and message authentication codes; digital signatures come later.'),
]

# ------------------------------------------------------------------ 01 MACs
macs = [
    divider('01 / Message authentication codes', [
        'Message authentication and data integrity',
        'Two security parameters: key size and tag size',
        'Two security requirements'],
        'A MAC is the symmetric-key way to authenticate a message.', 'MESSAGE AUTHENTICATION',
        'This part follows pages 4 to 9 of the reference.'),
    s('Message authentication and data integrity', [
        B('<b>Message authentication</b> checks whether the received message was sent by the claimed sender. It '
          'provides data integrity.'),
        B('<b>Data integrity</b> is the assurance that the message has not been modified without authorization.'),
        T(['Approach', 'How it works', 'In this course'], [
            ['Symmetric key: message authentication code (MAC)', 'Combine the message with a secret key to produce an '
             'authentication tag. Anyone who knows the key can verify.', 'Today'],
            ['Public key: digital signatures', 'Sign with a private key; verify with a public key', 'A later lecture']],
          [270, 446, 140])],
        section='MESSAGE AUTHENTICATION', mode='MAC',
        take='Two approaches: MACs share one secret key; signatures use a key pair.', minutes=2,
        notes='Stress the difference from encryption: authentication is about who sent the message and whether it '
              'changed, not about hiding it.'),
    s('What a MAC is', [
        B('A MAC is an algorithm that combines a secret key and a message to produce a fixed-length output called an '
          '<b>authentication tag</b>.'),
        D('mac_flow'),
        B('<b>Verification:</b> compute a tag from the received message and the key, and compare it with the received '
          'tag. If the two match, the message is accepted.'),
        Note('The abbreviation MAC also means a Media Access Control address: each network interface card has a unique '
             '48-bit MAC address. That MAC has nothing to do with cryptography.')],
        section='MESSAGE AUTHENTICATION', mode='MAC',
        take='The receiver recomputes the tag; equal tags mean the message is accepted.', minutes=3,
        notes='The sender and the receiver must share the key in advance; key establishment is a later topic.'),
    s('Two security parameters', [
        T(['Parameter', 'Requirement'], [
            ['Size of the secret key', 'Large enough to resist brute-force attacks: at least 128 bits'],
            ['Size of the tag, n bits', 'For a strong MAC, a forged or modified message is accepted with probability '
                                       '2⁻ⁿ. The tag should not be too short: 64 or 128 bits are typical']],
          [260, 596]),
        P('Why is the forgery probability 2⁻ⁿ? Think about it for a moment: the next slide asks the question.')],
        section='MESSAGE AUTHENTICATION', mode='MAC',
        take='Key size stops key search; tag size stops guessing.', minutes=2.5,
        notes='The two parameters protect against different attacks, so a long key does not make up for a short tag.'),
    s('Exercise: why 2⁻ⁿ?', [
        B('An attacker without the key sends a modified message with a guessed n-bit tag. Why is it accepted with '
          'probability 2⁻ⁿ for a strong MAC?'),
        B('Find the success probability of one guess, and of one million guesses, for n = 32, 64 and 128.'),
        T(['Tag size n', 'One guess', 'One million guesses'], [[str(n), '?', '?'] for n, _, _ in X.GUESS_ROWS],
          [260, 298, 298])],
        section='MESSAGE AUTHENTICATION', mode='MAC',
        take='Individual · 2 minutes.', minutes=1.5,
        notes='The question is the reference’s own: “Why is it 2⁻ⁿ?”'),
    s('Solution: why 2⁻ⁿ?', [
        B('Without the key, the tag of a new message looks random to the attacker: each of the 2ⁿ values is equally '
          'likely. One guess is right with probability 2⁻ⁿ; q guesses with about q × 2⁻ⁿ.'),
        T(['Tag size n', 'One guess', 'One million guesses'],
          [[str(n), sci(p1), sci(pm)] for n, p1, pm in X.GUESS_ROWS], [260, 298, 298], hi=((1, 2),)),
        P('A 32-bit tag gives a forger a real chance once many attempts are possible; 64 or 128 bits do not.')],
        section='MESSAGE AUTHENTICATION', mode='MAC',
        take='Each extra tag bit halves the forger’s chance.', minutes=1.5,
        notes='A guessed tag must be tried against the receiver, so the attacker cannot test guesses offline; the '
              'receiver can also limit or notice repeated failures.'),
    s('Two security requirements', [
        T(['Requirement', 'What it means'], [
            ['1  The key stays secret', 'Even after it has been used to generate many tags. The key must resist '
                                       'brute force, and the MAC must resist other key-recovery attacks: attempts '
                                       'to find the key from messages and tags.'],
            ['2  No forgery', 'Without the key, a forged or modified message passes verification only with negligible '
                              'probability, even after the attacker has obtained tags for many messages of their '
                              'choice.']], [250, 606])],
        section='MESSAGE AUTHENTICATION', mode='MAC',
        take='A MAC must survive an attacker who has seen many valid tags.', minutes=2,
        notes='Requirement 2 is the one that the CBC-MAC forgeries in the next section break: the key stays secret, '
              'but new valid tags appear anyway.'),
    s('MAC constructions', [
        T(['Built from', 'Examples', 'Status'], [
            ['A block cipher', 'CBC-MAC, CMAC and other constructions', 'CBC-MAC is insecure; CMAC is recommended by '
                                                                      'NIST'],
            ['A hash function', 'HMAC', 'A NIST standard'],
            ['Nothing else: dedicated designs', 'Dedicated MAC algorithms', 'Not covered in this lecture']],
          [270, 320, 266])],
        section='MESSAGE AUTHENTICATION', mode='MAC',
        take='Part 1: block-cipher MACs. Part 2: hash-function MACs.', minutes=1.5,
        notes='This is the reference’s overview slide; it fixes the order of the lecture.'),
]

# ------------------------------------------------------------------ 02 CBC-MAC
cbcmac = [
    divider('02 / CBC-MAC', ['CBC mode, keeping only the last block', 'Two forgeries that need no key'],
            'CBC-MAC is the natural first idea, and it is insecure.', 'CBC-MAC',
            'This part follows pages 10 to 15 of the reference.'),
    s('CBC-MAC: a MAC from CBC mode', [
        D('cbc_rows', rows=[dict(blocks=['m₁', 'm₂', 'm₃', 'mₓ'], tag='tag')]),
        T(['', 'CBC-MAC', 'CBC encryption (Lecture 04)'], [
            ['Purpose', 'authentication', 'encryption'], ['IV', 'fixed and public: 0', 'random and public'],
            ['Output', 'the last block only: the tag', 'every block: the ciphertext']], [200, 328, 328])],
        section='CBC-MAC', mode='CBC-MAC',
        take='CBC-MAC runs CBC mode with IV 0 and keeps only the final output.', minutes=3,
        notes='The chain is exactly CBC encryption; all intermediate outputs are thrown away.'),
    s('A toy CBC-MAC', [
        P('Use the toy block cipher Eₖ of Lectures 02 and 04: 16-bit blocks, two ASCII characters per block. The '
          'message "OKGO" is the two blocks 4F4B and 474F.'),
        C('CBC-MAC OF "OKGO", IV = 0000', chain_text(X.CBC_MSG) + f'\ntag = {blk(X.CBC_TAG)}', 17),
        P(f'Every lookup is in appendix A1, which lists Eₖ for all values used in Part 1. Eₖ(4F4B) = EC4E is the value '
          f'from Tutorial 3.')],
        section='CBC-MAC', mode='CBC-MAC',
        take=f'tag("OKGO") = {blk(X.CBC_TAG)}: two lookups and one XOR.', minutes=2.5,
        notes='The first XOR with the IV 0000 does nothing; it is drawn to keep the chain uniform.'),
    s('Attack 1: splice two tagged messages', [
        C('THE ATTACKER KNOWS TWO MESSAGES AND THEIR TAGS',
          'M  = m₀ ∥ m₁           CBC-MAC(M)  = t\n'
          'M′ = m′₀ ∥ m′₁ ∥ m′₂    CBC-MAC(M′) = t′\n'
          'forged message: m₀ ∥ m₁ ∥ (m′₀ ⊕ t) ∥ m′₁ ∥ m′₂      forged tag: t′', 16),
        D('cbc_rows', rows=[dict(blocks=['m₀', 'm₁', 'm′₀ ⊕ t', 'm′₁', 'm′₂'], taps={1: 't'}, hi=(2,), tag='t′')]),
        P('After m₀ ∥ m₁ the chaining value is t. The next XOR gives t ⊕ (m′₀ ⊕ t) = m′₀, exactly as when M′ starts '
          'from the IV 0, so the rest of the chain repeats M′ and ends in t′.')],
        section='CBC-MAC', mode='CBC-MAC',
        take='Given tags of two messages, a valid tag for a new message, without the key.', minutes=3.5,
        notes='The reference states the attack and draws both chains; the forged chain is drawn here with the '
              'chaining value t marked.'),
    s('Attack 1 on the toy CBC-MAC', [
        C('KNOWN TAGS',
          f'M  = "OKGO"   = {" ".join(map(blk, X.A1_M))}           t  = {blk(X.A1_T)}\n'
          f'M′ = "NONOGO" = {" ".join(map(blk, X.A1_M2))}      t′ = {blk(X.A1_T2)}', 17),
        C('FORGED MESSAGE',
          f'{" ".join(map(blk, X.A1_FORGED))}    the third block is {blk(X.A1_M2[0])} ⊕ {blk(X.A1_T)} = '
          f'{blk(X.A1_FORGED[2])}\n'
          f'the key holder computes its CBC-MAC: {blk(X.A1_FORGED_TAG)} = t′   accepted', 17),
        P('The attacker used only the two known tags and one XOR; the key was never needed.')],
        section='CBC-MAC', mode='CBC-MAC',
        take='The forged five-block message carries the valid tag 2822.', minutes=2.5,
        notes='Check the third block live: 4E4F ⊕ E117 = AF58. The forged message is meaningless text, but a MAC '
              'must reject every message that was not tagged by the key holder.'),
    s('Attack 2: appending the length does not help', [
        P('M₁′ and M₂′ are M₁ and M₂ with length padding, where M₁ and M₂ have the same length, and '
          'M₃′ = M₁′ ∥ a₀ ∥ a₁. Knowing the tags t₁, t₂ and t₃ of M₁, M₂ and M₃, the attacker forms '
          '<b>M₄′ = M₂′ ∥ (a₀ ⊕ t₁ ⊕ t₂) ∥ a₁, whose tag is t₃</b>.'),
        D('cbc_rows', gap=10, rows=[
            dict(blocks=['M′₁,₀', 'M′₁,₁', 'a₀', 'a₁'], taps={1: 't₁'}, tag='t₃', caption='M₃′', compact=True),
            dict(blocks=['M′₂,₀', 'M′₂,₁', 'a₀ ⊕ t₁ ⊕ t₂', 'a₁'], taps={1: 't₂'}, hi=(2,), tag='t₃', caption='M₄′',
                 compact=True)])],
        section='CBC-MAC', mode='CBC-MAC',
        take='Block 3 receives t₁ ⊕ a₀ in both chains, so both end in t₃.', minutes=3.5,
        notes='In M₄′ the third XOR gives t₂ ⊕ (a₀ ⊕ t₁ ⊕ t₂) = t₁ ⊕ a₀, the same value as in M₃′. Because M₁ and M₂ '
              'have the same length, M₃ and M₄ do too, so the final block a₁, which holds the length, is shared.'),
    s('Attack 2 on the toy CBC-MAC', [
        P('Toy length padding: append one block holding the message length in bits (0010 = 16 bits, 0030 = 48 bits).'),
        C('KNOWN TAGS',
          f'M₁′ = "OK" ∥ length  = {" ".join(map(blk, X.length_pad(X.A2_M1)))}             t₁ = {blk(X.A2_T1)}\n'
          f'M₂′ = "NO" ∥ length  = {" ".join(map(blk, X.length_pad(X.A2_M2)))}             t₂ = {blk(X.A2_T2)}\n'
          f'M₃′ = M₁′ ∥ a₀ ∥ a₁  = {" ".join(map(blk, X.A2_M3P))}   t₃ = {blk(X.A2_T3)}', 16),
        C('FORGED MESSAGE',
          f'a₀ ⊕ t₁ ⊕ t₂ = {blk(X.A2_A0)} ⊕ {blk(X.A2_T1)} ⊕ {blk(X.A2_T2)} = {blk(X.A2_M4P[2])}\n'
          f'M₄′ = {" ".join(map(blk, X.A2_M4P))}   its CBC-MAC: {blk(X.A2_T4)} = t₃   accepted', 16)],
        section='CBC-MAC', mode='CBC-MAC',
        take='Length padding does not stop the splice: the forged tag is DBFC again.', minutes=2.5,
        notes='M₃ is the three-block message M₁′ ∥ a₀ with a₀ = "GO"; its length block a₁ = 0030 is shared with M₄.'),
]

# ------------------------------------------------------------------ 03 CMAC
cmac = [
    divider('03 / CMAC', ['A second subkey for the final block', 'Deriving K₁ and K₂ by doubling in GF(2¹²⁸)',
                           'The birthday bound'],
            'CMAC repairs CBC-MAC by treating the final block differently.', 'CMAC',
            'This part follows pages 16 to 20 of the reference.'),
    s('CMAC strengthens CBC-MAC', [
        P('CMAC (Cipher-based Message Authentication Code) is recommended by NIST. It changes CBC-MAC in four ways:'),
        B('An additional subkey, K₁ or K₂, is XORed into the final message block. This prevents the attacks on '
          'CBC-MAC.'),
        B('The final block is treated differently, so there is no ambiguity about whether it is complete and, if '
          'partial, how many bits it holds: K₁ for a complete final block, K₂ for a partial one, padded with a 1 bit '
          'and then 0 bits.'),
        B('K₁ and K₂ are derived from the secret key K.'),
        B('If the tag is shorter than the block, the least significant bits are truncated.')],
        section='CMAC', mode='CMAC',
        take='Complete final block: K₁. Partial final block: pad with 10…0, then K₂.', minutes=2.5,
        notes='Splicing fails because the attacker cannot predict how K₁ or K₂ change the last block of a message '
              'that is later extended.'),
    s('CMAC: the two cases for the final block', [
        D('cbc_rows', gap=4, rows=[
            dict(blocks=['m₁', 'm₂', 'mₓ (complete)'], subkey='K₁', tag='tag', caption='No partial final block',
                 left=240),
            dict(blocks=['m₁', 'm₂', 'mₓ* ∥ 10…0'], subkey='K₂', hi=(2,), tag='tag',
                 caption='With a partial final block', left=240)])],
        section='CMAC', mode='CMAC',
        take='The subkey enters at the last XOR, before the final encryption.', minutes=2,
        notes='CMAC without tag truncation, as in the reference’s figure. The padding 10…0 is added only when the last '
              'block is partial.'),
    s('Deriving K₁ and K₂', [
        M(r'W=E_K(0),\qquad K_1=W\cdot x \bmod p(x),\qquad K_2=K_1\cdot x \bmod p(x)'),
        T(['Block size', 'Field', 'Polynomial p(x)', 'Doubling: shift left, then if a 1 fell off'], [
            ['128 bits', 'GF(2¹²⁸)', 'x¹²⁸ + x⁷ + x² + x + 1', 'XOR 87 into the last byte'],
            ['64 bits', 'GF(2⁶⁴)', 'x⁶⁴ + x⁴ + x³ + x + 1', 'XOR 1B into the last byte']], [140, 130, 290, 296]),
        P('Multiplying by x is the xtime operation of Lecture 03 on a longer word: 87 = 1000 0111 encodes '
          'x⁷ + x² + x + 1, just as AES’s 1B = 0001 1011 encodes x⁴ + x³ + x + 1.')],
        section='CMAC', mode='CMAC',
        take='Two doublings of W = Eₖ(0) give both subkeys.', minutes=3,
        notes='Dropping the top bit and XORing the low terms is reduction modulo p(x), because x¹²⁸ ≡ x⁷ + x² + x + 1.'),
    s('CMAC with AES-128: subkeys and a tag', [
        C('SUBKEYS FOR THE KEY K = 2B7E1516 28AED2A6 ABF71588 09CF4F3C',
          f'W  = AESₖ(0)  = {words(X.CMAC_W)}   top bit 0\n'
          f'K₁ = W << 1   = {words(X.CMAC_K1)}   top bit 1\n'
          f'K₂ = (K₁ << 1) ⊕ 87 = {words(X.CMAC_K2)}', 15),
        C('ONE COMPLETE BLOCK, SO K₁ IS USED',
          f'M      = {words(X.CMAC_MSG)}\n'
          f'M ⊕ K₁ = {words(X.CMAC_MASKED)}\n'
          f'tag    = AESₖ(M ⊕ K₁) = {words(X.CMAC_TAG_16)}', 15),
        P(f'The empty message is a partial block: it is padded to 8000…00 and uses K₂; its tag is '
          f'{words(X.CMAC_TAG_0, 16)} … .')],
        section='CMAC', mode='CMAC',
        take='Real numbers: one AES call for W, two doublings, one AES call for the tag.', minutes=3,
        notes='The key and message are NIST’s example values for AES-CMAC; the numbers were computed with the '
              'Lecture 03 AES and checked against an independent library.'),
    s('The birthday bound of CMAC', [
        P('After about 2ⁿᐟ² tags under one key, an attacker may forge a tag for a new message without the key:'),
        C('A BIRTHDAY FORGERY',
          '1. find two messages with the same tag t (a birthday collision):\n'
          '   M = m₀ ∥ m₁ ∥ m₂ ∥ m₃ ∥ m₄      M′ = m′₀ ∥ m′₁ ∥ m₂ ∥ m₃ ∥ m₄\n'
          '   then Eₖ(m₀) ⊕ m₁ = Eₖ(m′₀) ⊕ m′₁\n'
          '2. request the tag of M″ = m₀ ∥ (m₁ ⊕ x) ∥ y   (any x and y)\n'
          '3. the same tag is valid for M‴ = m′₀ ∥ (m′₁ ⊕ x) ∥ y', 15),
        P('Why step 1 works: the last three blocks are equal, and every later step is a permutation of the chaining '
          'value, so equal tags force equal chaining values after m₁.')],
        section='CMAC', mode='CMAC',
        take='CMAC is secure only up to about 2ⁿᐟ² tags per key, for an n-bit block.', minutes=3.5,
        notes='M″ and M‴ have the same chaining value after their second block, Eₖ(m₀) ⊕ m₁ ⊕ x = Eₖ(m′₀) ⊕ m′₁ ⊕ x, '
              'and the same remaining block y, so their tags agree. The key holder never tagged M‴.'),
    s('A toy birthday forgery', [
        P(f'Toy CMAC: the toy cipher Eₖ with a secret 16-bit subkey K₁. Request the tags of the messages '
          f'(i, i, "OK") for i = 1, 2, 3, …; the internal value Eₖ(i) ⊕ i behaves like a random function.'),
        C('THE ATTACK',
          f'query {X.B_QUERIES}: ({blk(X.B_M[0])}, {blk(X.B_M[1])}, 4F4B) and ({blk(X.B_M2[0])}, {blk(X.B_M2[1])}, '
          f'4F4B) both have tag {blk(X.B_TAG)}\n'
          f'request  M″ = ({blk(X.B_REQ[0])}, {blk(X.B_REQ[1])}, {blk(X.B_REQ[2])})    tag {blk(X.B_REQ_TAG)}\n'
          f'forge    M‴ = ({blk(X.B_FORGE[0])}, {blk(X.B_FORGE[1])}, {blk(X.B_FORGE[2])})    tag {blk(X.B_FORGE_TAG)}'
          f'   accepted', 15),
        P(f'Here x = "GO" = 474F and y = "!!" = 2121. Lecture 05’s rule predicts 1.18 × 2⁸ ≈ 302 queries for a 50% '
          f'chance; this run needed {X.B_QUERIES}.')],
        section='CMAC', mode='CMAC',
        take='A collision among about 2ⁿᐟ² tags turns into a forgery.', minutes=3.5,
        notes='The toy uses three-block messages instead of the reference’s five; the argument is the same. How K₁ '
              'is derived does not matter for this attack, so the toy simply fixes a secret K₁.'),
    s('Exercise: when must a CMAC key be replaced?', [
        B('For a block cipher with n = 64 and with n = 128, about how many tags under one key make the birthday '
          'forgery likely?'),
        B('A server computes 10⁶ tags per second. How long does it take to produce that many?'),
        T(['Block size n', 'Tags: about 2ⁿᐟ²', 'Time at 10⁶ tags per second'], [['64', '?', '?'], ['128', '?', '?']],
          [260, 298, 298])],
        section='CMAC', mode='CMAC', take='Individual · 2 minutes.', minutes=2,
        notes='DES and other 64-bit block ciphers make this question practical.'),
    s('Solution: when must a CMAC key be replaced?', [
        T(['Block size n', 'Tags: about 2ⁿᐟ²', 'Time at 10⁶ tags per second'],
          [[str(n), f'2{"³²" if n == 64 else "⁶⁴"} ≈ {sci(q)}',
            f'{q / X.RATE:,.0f} s ≈ {q / X.RATE / 60:.0f} minutes' if n == 64 else
            f'{sci(q / X.RATE)} s ≈ {q / X.RATE / X.YEAR:,.0f} years']
           for n, q, _ in X.CMAC_BOUND], [260, 298, 298], hi=((1, 2),)),
        B('With a 64-bit block cipher, one key can safely tag far fewer than 2³² messages: change the key long before.'),
        B('With a 128-bit block cipher such as AES, the bound is out of reach.')],
        section='CMAC', mode='CMAC',
        take='A 64-bit block reaches its birthday bound in about an hour.', minutes=2,
        notes=f'2³² / 10⁶ = {2 ** 32 / 10 ** 6:,.0f} seconds. The conclusion matches Lecture 05: halve the exponent.'),
]

# ======================================================================== PART 2
hashmacs = [
    divider('04 / MACs from hash functions', [
        'Three simple ways to key a hash function, and what goes wrong',
        'HMAC: the secure construction'],
        'Putting a key into a hash function is harder than it looks.', 'MACS FROM HASH FUNCTIONS',
        'This part follows pages 21 to 30 of the reference.'),
    s('Four ways to key a hash function', [
        T(['Method', 'MACₖ(M)', 'Verdict'], [
            ['1  Key prefix', 'Hash(K ∥ M)', 'Insecure'], ['2  Key suffix', 'Hash(M ∥ K)', 'Not very strong'],
            ['3  Envelope', 'Hash(K ∥ M ∥ K)', 'Not very strong'],
            ['HMAC', 'Hash((K′ ⊕ opad) ∥ Hash((K′ ⊕ ipad) ∥ M))', 'Secure: a NIST standard']], [200, 456, 200],
          hi=((4, 2),)),
        P('“∥” means concatenation. The first three methods are natural guesses; each fails for a reason rooted in the '
          'iterative structure of Lecture 06.')],
        section='MACS FROM HASH FUNCTIONS', mode='Hash MACs',
        take='Some ways to build a MAC from a hash function are insecure; HMAC is the safe one.', minutes=1.5,
        notes='Keep this table visible in mind: the next slides go through it row by row.'),
    s('Method 1: the key prefix is insecure', [
        P('MACₖ(M) = Hash(K ∥ M). With an iterative hash function such as MD5, SHA-1 or SHA-256, an attacker can extend '
          'the message and produce a valid tag for the extended message.'),
        D('extension'),
        B('After padding, K ∥ M becomes K ∥ M ∥ p. The tag Hash(K ∥ M ∥ p) is the last chaining value.'),
        B('So the attacker can compute Hash(K ∥ M ∥ p ∥ x) for any x, by continuing the iteration from the tag.')],
        section='MACS FROM HASH FUNCTIONS', mode='Hash MACs',
        take='Length extension: the tag of a message gives the tag of its extensions.', minutes=2.5,
        notes='Recall Merkle–Damgård padding: p is 1, zeros and the length, so the attacker can compute it knowing '
              'only the total length of K ∥ M.'),
    s('Length extension on SHA-256, worked', [
        C('WHAT THE ATTACKER KNOWS',
          f'M = "amount=100" (10 bytes); the key has 16 bytes, but its value is unknown\n'
          f'tag = SHA-256(K ∥ M) = {words(X.LE_TAG, 32)} …', 15),
        C('WHAT THE ATTACKER COMPUTES WITHOUT K',
          f'p = 80, then 29 zero bytes, then the length 208 bits:   {len(X.LE_PAD)} bytes, so K ∥ M ∥ p is one block\n'
          f'forged message:  "amount=100" ∥ p ∥ "&amount=999"\n'
          f'forged tag:      continue SHA-256 from the tag = {words(X.LE_FORGED_TAG, 32)} …', 15),
        P('The key holder computes SHA-256(K ∥ forged message) and gets the same value, so the forgery is accepted.')],
        section='MACS FROM HASH FUNCTIONS', mode='Hash MACs',
        take='One known tag, one compression-function call: a valid tag for a longer message.', minutes=3,
        notes='The continuation treats the eight words of the tag as the chaining value and hashes one more block, '
              '"&amount=999" with padding for a total length of 75 bytes. Both tags were computed and compared.'),
    s('Method 2: the key suffix is not very strong', [
        P('MACₖ(M) = Hash(M ∥ K). A forgery can be found with about 2ⁿᐟ² hash computations, for an n-bit digest:'),
        C('A FORGERY BY THE BIRTHDAY ATTACK',
          '1. find two messages M and M′ of the same length with Hash(M) = Hash(M′)\n'
          '   (no key is needed: this is a collision of the hash function itself)\n'
          '2. request the tag of M\n'
          '3. the same tag is valid for M′, because the key is processed after equal states', 15),
        P('The forgery succeeds because the key holder never generated a tag for M′. If n is not large enough, the '
          'birthday attack of Lecture 05 makes this practical.')],
        section='MACS FROM HASH FUNCTIONS', mode='Hash MACs',
        take='With the key at the end, any hash collision is also a MAC forgery.', minutes=2,
        notes='The collision must be an internal one, reached after whole blocks, so that appending K and padding '
              'keeps the two computations equal; equal lengths make the padding equal.'),
    s('Method 3: the envelope is not very strong', [
        P('MACₖ(M) = Hash(K ∥ M ∥ K), with the key as prefix and suffix. Assume an n-bit key and an n-bit digest.'),
        B('If n is not large enough, an attacker can request tags for more than 2ⁿᐟ² messages and then recover the '
          'n-bit key.'),
        B('The reason: depending on the message length, the suffix key may be split into two parts that fall into two '
          'different compression-function inputs. The parts can then be attacked one at a time.')],
        section='MACS FROM HASH FUNCTIONS', mode='Hash MACs',
        take='A key that straddles two blocks can be recovered piece by piece.', minutes=2,
        notes='This is a key-recovery attack, so it breaks requirement 1, not just requirement 2.'),
    s('The envelope: recovering 32 key bits', [
        T(['Step', 'What the attacker does'], [
            ['1  Split the key', 'Choose message lengths so that, after padding, the final block holds only n − 32 bits '
                                 'of the key; the block before it ends with the first 32 key bits, K₃₂.'],
            ['2  Find a collision', 'Request tags for about 2ⁿᐟ²⁺⁰ᐧ⁵ messages x that differ but share the same final '
                                    'padded block. A collision MAC(x) = MAC(x′) happens before the final block: '
                                    'hash(K ∥ x ∥ K₃₂) = hash(K ∥ x′ ∥ K₃₂).'],
            ['3  Test 32-bit guesses', 'For each 32-bit r, request MAC(x ∥ r ∥ y) and MAC(x′ ∥ r ∥ y) for a fixed y. If '
                                       'the two tags are equal, then with high probability r = K₃₂.']],
          [200, 656])],
        section='MACS FROM HASH FUNCTIONS', mode='Hash MACs',
        take='The collision only survives when r equals the hidden key bits K₃₂.', minutes=2.5,
        notes='If r = K₃₂, the two internal states are equal after x ∥ r and stay equal through y ∥ K, so the tags match. '
              'For a wrong r they differ. Repeating the idea on the remaining bits recovers the rest of the key.'),
    s('HMAC', [
        Two([B('HMAC, the keyed-hash MAC, is a NIST standard (FIPS 198a, 2002).'),
             B('K′ is the key padded with zero bits to one block: a 128-bit key and a 512-bit block need 384 zeros.'),
             B('ipad = 3636…36 and opad = 5C5C…5C, one block each.')],
            [C('TWO HASH CALLS', 'w    = Hash((K′ ⊕ ipad) ∥ M)\nHMAC = Hash((K′ ⊕ opad) ∥ w)', 15)], .56),
        D('hmac')],
        section='MACS FROM HASH FUNCTIONS', mode='Hash MACs',
        take='HMACₖ(M) = Hash((K′ ⊕ opad) ∥ Hash((K′ ⊕ ipad) ∥ M)).', minutes=2.5,
        notes='The reference assumes the key is no longer than one block. The outer hash is what stops length '
              'extension: the attacker never sees the inner chaining value.'),
    s('HMAC-SHA-256, worked', [
        P('Key K = "Jefe" (4A 65 66 65), message M = "what do ya want for nothing?". SHA-256 has 64-byte blocks.'),
        C('THE TWO HASH CALLS',
          f'K′        = {X.K_PRIME[:4].hex().upper()} 00000000 …          (4 key bytes, 60 zero bytes)\n'
          f'K′ ⊕ ipad = {X.K_IPAD[:4].hex().upper()} 36363636 …\n'
          f'K′ ⊕ opad = {X.K_OPAD[:4].hex().upper()} 5C5C5C5C …\n'
          f'w         = SHA-256((K′ ⊕ ipad) ∥ M) = {words(X.HMAC_INNER, 32)} …\n'
          f'HMAC      = SHA-256((K′ ⊕ opad) ∥ w) = {words(X.HMAC_TAG, 32)} …', 14),
        P('Check one byte: 4A ⊕ 36 = 0100 1010 ⊕ 0011 0110 = 0111 1100 = 7C.')],
        section='MACS FROM HASH FUNCTIONS', mode='Hash MACs',
        take='Two SHA-256 calls; the full 256-bit tag is in appendix A2.', minutes=3,
        notes='This key and message are a standard HMAC test case; the result was checked with Python’s hmac module.'),
    s('Exercise: prepare an HMAC key', [
        P('The key is the 128-bit value 00 01 02 03 … 0F, and the hash function is SHA-256 with 512-bit blocks.'),
        B('How many zero bits are appended to form K′?'),
        B('Write the first four bytes of K′ ⊕ ipad and of K′ ⊕ opad.')],
        section='MACS FROM HASH FUNCTIONS', mode='Hash MACs', take='Individual · 1 minute.', minutes=1.5,
        notes='Byte-wise XOR with 36 and with 5C.'),
    s('Solution: prepare an HMAC key', [
        C('K′ AND THE TWO PADS',
          '512 − 128 = 384 zero bits (48 zero bytes)\n'
          f'K′ ⊕ ipad begins {" ".join(f"{b:02X}" for b in X.HMAC_EX_IPAD)}   (00 ⊕ 36, 01 ⊕ 36, 02 ⊕ 36, 03 ⊕ 36)\n'
          f'K′ ⊕ opad begins {" ".join(f"{b:02X}" for b in X.HMAC_EX_OPAD)}   (00 ⊕ 5C, 01 ⊕ 5C, 02 ⊕ 5C, 03 ⊕ 5C)', 16)],
        section='MACS FROM HASH FUNCTIONS', mode='Hash MACs',
        take='After the key bytes, K′ ⊕ ipad is all 36 and K′ ⊕ opad is all 5C.', minutes=1,
        notes='02 ⊕ 36 = 0000 0010 ⊕ 0011 0110 = 0011 0100 = 34.'),
]

ae = [
    divider('05 / Authenticated encryption', [
        'Why encryption alone is not enough', 'Associated data', 'Encrypt-then-MAC and standardized AEAD'],
        'Secure communication normally needs both confidentiality and integrity.', 'AUTHENTICATED ENCRYPTION',
        'This part follows pages 31 to 36 of the reference.'),
    s('Why encryption alone is not enough', [
        D('flow', items=[('Encryption', 'hides the plaintext,\nbut does not detect\ntampering'),
                         ('Attacker', 'modifies C'),
                         ('Receiver', 'decrypts the\nmodified C without\nwarning'), ('Changed plaintext', '')],
          accent=(1, 3), h=88),
        M(r"\text{CTR mode: } C=P\oplus Z,\qquad C'=C\oplus\Delta\quad\Longrightarrow\quad P'=P\oplus\Delta"),
        C('EXAMPLE: CHANGE "PAY 100" TO "PAY 900" WITHOUT THE KEY',
          f'Δ = "PAY 100" ⊕ "PAY 900" = {" ".join(f"{b:02X}" for b in X.FLIP_DELTA)}     ("1" = 31, "9" = 39)\n'
          'the receiver decrypts C ⊕ Δ to "PAY 900"', 15)],
        section='AUTHENTICATED ENCRYPTION', mode='AEAD',
        take='Encryption hides P but does not stop an attacker from changing it.', minutes=2.5,
        notes='The attacker needs to know or guess the plaintext at the changed position, not the key. This is the '
              'bit-flipping property of counter mode from Lecture 04.'),
    s('Associated data', [
        Two([B('Associated data, A, is authenticated but not encrypted. It stays visible in transit.'),
             B('It must be authenticated so that unauthorized changes are detected; both parties must use identical '
               'associated data.'),
             B('Examples: source and destination addresses that must stay visible for network communication, '
               'protocol identifiers and sequence numbers.')],
            [P('<b>Example: a protected network record</b>'),
             D('segments', segs=[('Header', 3, 'hdr', 'associated data A'), ('Encrypted payload', 5, 'ct', 'ciphertext C'),
                                 ('Tag', 2, 'tag', '')])], .52)],
        section='AUTHENTICATED ENCRYPTION', mode='AEAD',
        take='Associated data is visible, but cryptographically bound to the ciphertext and the tag.', minutes=1.5,
        notes='A router must read the addresses, so they cannot be encrypted; but nobody may change them unnoticed.'),
    s('Encrypt-then-MAC', [
        D('flow', items=[('Plaintext P', ''), ('Encrypt with Kₑ', 'C = Encₖₑ(N, P)'), ('Ciphertext C', ''),
                         ('MAC with Kₘ', 'T = MACₖₘ(A, N, C)'), ('Tag T', '')], accent=(4,), h=74, gap=24),
        T(['Sender', 'Receiver'], [
            ['• Use separate keys Kₑ and Kₘ<br/>• The MAC covers A, N and C',
             '• Verify T before decrypting<br/>• Invalid tag: FAIL']], [428, 428]),
        P('Encrypt-then-MAC is a safe generic composition: encrypt first, then authenticate the resulting ciphertext.')],
        section='AUTHENTICATED ENCRYPTION', mode='AEAD',
        take='Prefer standardized AEAD over composing encryption and a MAC by hand.', minutes=2,
        notes='Verifying before decrypting means a forged ciphertext is never decrypted at all.'),
    s('Why standardized AEAD is preferred', [
        T(['Risks of manual composition', 'A standard AEAD defines'], [
            ['The wrong order may be used', 'One encryption and one decryption interface'],
            ['The nonce or metadata may be left out of the MAC', 'How the nonce, associated data, ciphertext and tag '
                                                                   'are processed'],
            ['Encryption and MAC keys may be reused incorrectly', 'The required verification behaviour'],
            ['Error handling may leak information', 'Well-studied security and interoperability rules']], [428, 428]),
        P('Examples: AES-GCM, ChaCha20–Poly1305, AES-CCM and Ascon-AEAD128.')],
        section='AUTHENTICATED ENCRYPTION', mode='AEAD',
        take='AEAD = authenticated encryption with associated data, as one standardized primitive.', minutes=1,
        notes='Each risk on the left has caused real breaks; a standard removes the choices that lead to them.'),
    s('AEAD: inputs and outputs', [
        D('aead'),
        M(r'(C,T)=\mathrm{AEAD.Enc}_K(N,A,P),\qquad \mathrm{AEAD.Dec}_K(N,A,C,T)=P\ \text{or}\ \mathrm{FAIL}'),
        P('Decryption returns P only when the tag is valid. TLS 1.3 record protection uses AEAD algorithms.')],
        section='AUTHENTICATED ENCRYPTION', mode='AEAD',
        take='Four inputs, two outputs; decryption returns the plaintext or FAIL.', minutes=1,
        notes='TLS 1.3 protects web traffic, so AEAD runs every time a browser loads an https page.'),
]

gcm = [
    divider('06 / AES-GCM', ['Counter-mode encryption plus GHASH authentication', 'A worked example with real numbers',
                             'Why the IV must never repeat'],
            'AES-GCM is the most widely used AEAD.', 'AES-GCM',
            'This part follows pages 37 to 52 of the reference.'),
    s('AES-GCM at a glance', [
        D('flow', items=[('1  Encrypt', 'AES counter mode\nturns P into C;\nparallelizable'),
                         ('2  Authenticate', 'GHASH processes\nA and C and\nproduces S'),
                         ('3  Tag', 'AES derives a mask M\nfrom the IV;\nT = M ⊕ S')], accent=(2,), h=98),
        P('Output: the ciphertext C and the authentication tag T. One AES key is used; the GHASH subkey H, the block '
          'J₀ and the tag mask are derived internally.')],
        section='AES-GCM', mode='AES-GCM',
        take='GCM = counter mode + GHASH + a masked tag.', minutes=2,
        notes='We follow one standard test case through every step: key 0, IV 0 and one block of zero plaintext.'),
    s('Setup: H, J₀, M and CTR₁', [
        P('Worked example: the AES key K = 0¹²⁸ and the 96-bit IV = 0⁹⁶.'),
        C('FROM THE KEY AND FROM THE IV',
          f'H    = AESₖ(0¹²⁸)      = {words(X.GCM["H"])}   the GHASH subkey\n'
          f'J₀   = IV ∥ 0³¹ ∥ 1    = {words(X.GCM["J0"])}\n'
          f'M    = AESₖ(J₀)        = {words(X.GCM["M"])}   the tag mask\n'
          f'CTR₁ = inc32(J₀)       = {words(X.GCM["CTR1"])}', 14),
        P('J₀ generates the tag mask M; plaintext encryption starts from CTR₁, not J₀. inc32 adds 1 to the last 32 bits.')],
        section='AES-GCM', mode='AES-GCM',
        take='Two AES calls prepare H and M before any plaintext is touched.', minutes=2.5,
        notes='This is the reference’s setup slide with the test-case values filled in.'),
    s('Counter-mode encryption', [
        D('ctr'),
        M(r'C_i=P_i\oplus \mathrm{AES}_K(\mathrm{CTR}_i)'),
        B('No padding is needed, and the blocks are parallelizable.'),
        B(f'Worked: P₁ = 0¹²⁸, so C₁ = AESₖ(CTR₁) = {words(X.GCM["C"])}.')],
        section='AES-GCM', mode='AES-GCM',
        take='Encryption is Lecture 04’s CTR mode, starting from CTR₁.', minutes=2,
        notes='With a zero plaintext the ciphertext is the keystream itself. A partial final block uses only the '
              'keystream bits it needs.'),
    s('Forming the GHASH input', [
        D('segments', segs=[('A', 3, 'ad', 'associated data'), ('0ᵛ', 1, 'pad', 'zeros'), ('C', 4, 'ct', 'ciphertext'),
                            ('0ᵘ', 1, 'pad', 'zeros'), ('[len(A)]₆₄', 2, 'len', ''), ('[len(C)]₆₄', 2, 'len', '')]),
        B('A and C are padded separately with zeros to 128-bit boundaries; this padding exists only inside GHASH and '
          'is not transmitted.'),
        B('A final length block holds len(A) and len(C) in bits, as two 64-bit integers, which removes ambiguity.'),
        B(f'Worked: A is empty and C is one block, so X₁ = C₁ and X₂ = {words(X.GCM["X"][1])} (len(C) = 128 = 80 in '
          f'hexadecimal).')],
        section='AES-GCM', mode='AES-GCM',
        take='GHASH authenticates the associated data and the ciphertext, not the plaintext directly.', minutes=2,
        notes='Compare Merkle–Damgård padding: the length block plays the same role as the length field.'),
    s('Computing GHASH', [
        D('ghash', xs=['X₁', 'X₂', 'Xₘ'], last_len=True),
        M(r'Y_0=0^{128},\qquad Y_i=(Y_{i-1}\oplus X_i)\cdot H,\qquad S=\mathrm{GHASH}_H(X)=Y_m'),
        P('Multiplication is in GF(2¹²⁸) modulo x¹²⁸ + x⁷ + x² + x + 1: the field of CMAC, now with multiplication by '
          'H instead of by x.'),
        C('WORKED: TWO BLOCKS',
          f'Y₁ = X₁ · H          = {words(X.GCM["Y"][0])}\n'
          f'S  = (Y₁ ⊕ X₂) · H   = {words(X.GCM["S"])}', 15)],
        section='AES-GCM', mode='AES-GCM',
        take='GHASH is efficient, but it is not secure as a standalone MAC.', minutes=2.5,
        notes='The products were computed by the program; a full GF(2¹²⁸) multiplication by hand is not expected. '
              'The structure, XOR then multiply by H, is what matters.'),
    s('Generating the tag', [
        M(r'T=\mathrm{MSB}_t\bigl(\mathrm{AES}_K(J_0)\oplus\mathrm{GHASH}_H(X)\bigr)'),
        C('WORKED',
          f'M = AESₖ(J₀)  = {words(X.GCM["M"])}\n'
          f'S             = {words(X.GCM["S"])}\n'
          f'T = M ⊕ S     = {words(X.GCM["T"])}', 15),
        T(['Tag length t', 'Transmitted or shared'], [
            ['• The protocol selects t<br/>• Shorter tags increase the forgery risk',
             '• Send the ciphertext C and the tag T<br/>• The IV and the associated data are also available']],
          [428, 428])],
        section='AES-GCM', mode='AES-GCM',
        take='A unique IV gives a fresh tag mask M under the same key.', minutes=2,
        notes='Check the first byte: 58 ⊕ F3 = AB. The test case uses the full tag, t = 128.'),
    s('AES-GCM: the complete data flow', [
        D('gcm_flow'),
        P('X₁, …, Xₙ are the padded associated-data blocks, the ciphertext blocks and the length block. '
          'M = AESₖ(J₀), T = M ⊕ S, and the output is (C, T).')],
        section='AES-GCM', mode='AES-GCM',
        take='Encryption runs in parallel; authentication runs in sequence over A, C and the lengths.', minutes=1,
        notes='A recap of the last four slides on one page, as in the reference. Point out that GHASH reads the '
              'ciphertext, so the receiver can verify before decrypting anything.'),
    s('Authenticated decryption and verification', [
        D('branch'),
        B('Recompute T′ from N, A and C; do not trust P yet.'),
        B('Compare T′ and T in constant time; a mismatch gives FAIL.'),
        B('Only a valid tag releases P. The result is either the plaintext P or FAIL.')],
        section='AES-GCM', mode='AES-GCM',
        take='Verify first, release later.', minutes=2,
        notes='Constant time: the comparison must not stop at the first differing byte, or the time taken would leak '
              'how many bytes of a guessed tag were right.'),
    s('AES-GCM: security properties and limits', [
        T(['', 'AES-GCM provides or requires'], [
            ['Confidentiality', 'Hides P when the key is secret and the IV is unique. A and the message length remain '
                                'visible'],
            ['Integrity and authenticity', 'Protects A and C from modification. A blind tag guess succeeds with '
                                           'probability about 2⁻ᵗ'],
            ['Protocol responsibilities', 'Generate unique IVs and manage keys; enforce traffic limits and rekey when '
                                          'required'],
            ['Not provided by GCM alone', 'Replay protection, protection after key compromise, nonce-misuse '
                                          'resistance']], [270, 586], hi=((4, 0),))],
        section='AES-GCM', mode='AES-GCM',
        take='All of GCM’s guarantees depend critically on the IV being unique.', minutes=1.5,
        notes='Replay: an old valid record sent again still verifies; the protocol must number records to catch it.'),
    s('Why GCM masks the GHASH result', [
        Two([P('<b>If GHASH were sent directly,</b> Tag = S = GHASH(H, X):'),
             B('GHASH(H, X) is a polynomial in H, so a known (X, Tag) gives an equation F(H) = GHASH(H, X) ⊕ Tag = 0 whose '
               'root is the true H.'),
             B('Factoring F over GF(2¹²⁸), with the randomized Cantor–Zassenhaus algorithm, gives candidate roots in '
               'polynomial time; more message–tag pairs narrow them down.')],
            [P('<b>What GCM actually sends:</b>'),
             M(r'T=\mathrm{AES}_K(J_0)\oplus S'),
             B('AESₖ(J₀) is a mask derived from the IV. A fresh IV gives a fresh mask, which hides the raw GHASH value.')],
            .55)],
        section='AES-GCM', mode='AES-GCM',
        take='Reusing an IV reuses the mask: one reason nonce reuse is catastrophic.', minutes=2.5,
        notes='The cost of Cantor–Zassenhaus is O(d³ + d² log q) operations in GF(q) for a polynomial of degree d; with '
              'q = 2¹²⁸ that is O(d³ + 128 d²), polynomial time. Students only need the conclusion: roots are easy to '
              'find.'),
    s('The IV must never repeat', [
        T(['Recommended practice', 'Common failure modes'], [
            ['Use the recommended 96-bit IV format', 'A counter resets after a reboot'],
            ['Follow the protocol-defined construction', 'Two senders share the same nonce space'],
            ['Use a unique prefix ∥ counter, and protect it across restarts',
             'Random-IV collisions or key reuse across contexts are ignored']], [428, 428]),
        P('For a fixed AES key, every encryption must use a different IV.')],
        section='AES-GCM', mode='AES-GCM',
        take='The IV may be public: uniqueness, not secrecy, is essential.', minutes=1,
        notes='Random 96-bit IVs collide by the birthday bound after about 2⁴⁸ encryptions under one key, another '
              'reason for traffic limits.'),
    s('IV reuse breaks confidentiality', [
        M(r"C=P\oplus Z,\quad C'=P'\oplus Z\quad\Longrightarrow\quad C\oplus C'=P\oplus P'"),
        C('WORKED: ONE AES-GCM KEY, ONE IV, TWO MESSAGES',
          f'C        = {words(X.REUSE_C)}   from P = "MEET AT THE DOCK" (known)\n'
          f'C′       = {words(X.REUSE_C2)}   from an unknown P′\n'
          f'C ⊕ C′   = {words(X.REUSE_XOR)}\n'
          f'⊕ P      → "{X.REUSE_RECOVERED.decode()}"', 14),
        P('If P is known, P′ = C ⊕ C′ ⊕ P. Predictable formats and repeated phrases leak information too. The attack '
          'does not need the AES key.')],
        section='AES-GCM', mode='AES-GCM',
        take='Same key and same IV: the same keystream, and the plaintexts leak.', minutes=2.5,
        notes='These are real AES-GCM ciphertexts computed for the slide. The same keystream Z encrypts both messages, '
              'exactly as in a reused one-time pad.'),
    s('IV reuse breaks authentication', [
        M(r"T=M\oplus \mathrm{GHASH}_H(A,C),\quad T'=M\oplus\mathrm{GHASH}_H(A',C')\quad\Longrightarrow\quad "
          r"T\oplus T'=\mathrm{GHASH}_H(A,C)\oplus\mathrm{GHASH}_H(A',C')"),
        T(['Step', 'What happens'], [
            ['1  The mask cancels', 'The same IV gives the same M, and T ⊕ T′ removes it'],
            ['2  Factor F(H)', 'F(H) = GHASH(H, A, C) ⊕ GHASH(H, A′, C′) ⊕ T ⊕ T′ = 0 over GF(2¹²⁸); Cantor–Zassenhaus gives '
                               'the candidate values of H'],
            ['3  Forge tags', 'Use additional records to identify H, recover M, and forge tags for this IV']],
          [220, 636])],
        section='AES-GCM', mode='AES-GCM',
        take='A polynomial-time forgery; the AES key itself is not recovered.', minutes=2,
        notes='The next slide runs exactly these three steps at toy size, where trying every H replaces factoring.'),
    s('Toy: recover H after an IV repeat', [
        P(f'Toy GHASH over GF(2⁸) with the Lecture 03 polynomial: two blocks X₁, X₂ give GHASH = X₁·H² ⊕ X₂·H, and '
          f'T = mask ⊕ GHASH. Two records reuse one IV:'),
        C('THE THREE STEPS AT TOY SIZE',
          f'X = ({hx(X.TOY_X[0], 2)}, {hx(X.TOY_X[1], 2)}), T = {hx(X.TOY_T, 2)};   X′ = ({hx(X.TOY_X2[0], 2)}, '
          f'{hx(X.TOY_X2[1], 2)}), T′ = {hx(X.TOY_T2, 2)}\n'
          f'1. T ⊕ T′ = {hx(X.TOY_T ^ X.TOY_T2, 2)} = {hx(TOY_DIFF[0], 2)}·H² ⊕ {hx(TOY_DIFF[1], 2)}·H   '
          f'(the mask cancels)\n'
          f'2. try all 256 values of H: the roots are {" and ".join(hx(h, 2) for h in X.TOY_CANDIDATES)}; a third record '
          f'({hx(X.TOY_X3[0], 2)}, {hx(X.TOY_X3[1], 2)}) leaves H = {hx(X.TOY_H, 2)}\n'
          f'3. mask = T ⊕ GHASH(X) = {hx(TOY_MASK_FOUND, 2)}; forged tag for ({hx(X.TOY_FORGE_X[0], 2)}, '
          f'{hx(X.TOY_FORGE_X[1], 2)}) = {hx(TOY_FORGE_T, 2)}', 14),
        P('In GF(2¹²⁸) trying every H is impossible, but factoring F(H) finds the roots just as surely.')],
        section='AES-GCM', mode='AES-GCM',
        take='A repeated IV hands the attacker an equation in H.', minutes=2.5,
        notes='The toy field and polynomial are those of AES in Lecture 03, so students can check a product such as '
              '57 · 57 with xtime. The roots 53 and 57 differ by 04, because H² ⊕ 04·H is linear over GF(2).'),
    s('CAESAR and Ascon', [
        T(['', 'Authenticated-encryption competitions and standards'], [
            ['CAESAR, 2014–2019', 'Competition for Authenticated Encryption: Security, Applicability, and Robustness. 56 '
                                  'submissions; selected portfolio: ACORN, AEGIS, ASCON, COLM, Deoxys-II, OCB v3'],
            ['Ascon, 2023', 'Selected by NIST for lightweight cryptography'],
            ['NIST SP 800-232, August 2025', 'Ascon-AEAD128 standardized: a permutation-based, lightweight AEAD for '
                                             'constrained and embedded devices. The family also includes hash and XOF '
                                             'functions']], [270, 586])],
        section='AES-GCM', mode='AES-GCM',
        take='Ascon complements AES-GCM where AES acceleration is unavailable.', minutes=1.5,
        notes='Ascon, like SHA-3 in Lecture 06, is built on a permutation rather than a block cipher.'),
    s('Summary', [
        T(['Topic', 'Key points'], [
            ['MAC', 'A secret key and a message give a fixed-length tag; forgery succeeds with probability about 2⁻ⁿ'],
            ['From a block cipher', 'CBC-MAC is insecure; CMAC adds the subkeys K₁ and K₂ and is secure up to about '
                                    '2ⁿᐟ² tags'],
            ['From a hash function', 'Key prefix, key suffix and envelope are weak; HMAC is the secure construction'],
            ['Authenticated encryption', 'Prefer a standardized AEAD over a custom composition; associated data is '
                                         'authenticated but not encrypted'],
            ['AES-GCM', 'Counter-mode encryption plus GHASH authentication; never reuse an IV with the same key']],
          [260, 596], hi=((5, 1),))],
        section='SUMMARY', take='Never reuse an IV with the same AES-GCM key.', minutes=2,
        notes='The summary follows the reference’s final slide, with CBC-MAC and the birthday bound added.'),
]

# ------------------------------------------------------------------ pacing
PART1 = [cover] + intro + macs + cbcmac + cmac
PART2 = hashmacs + ae + gcm


def add_part(items, label, minutes, start):
    first = len(slides) + 1; items = deepcopy(items)
    raw = sum(x['minutes'] for x in items)
    for x in items:
        x['minutes'] = x['minutes'] * minutes / raw
        slides.append(x)
    SESSION_PLAN.append(dict(kind='teaching', start=start, minutes=minutes, label=label, slides=[first, len(slides)],
                             raw_minutes=raw))


def add_break(start, nxt):
    n = len(slides) + 1
    slides.append(slide('Break / 10 minutes', [P(nxt)], section='BREAK', kind='divider',
                        take='The lecture continues after the break.', minutes=10, notes='Ten-minute break.'))
    SESSION_PLAN.append(dict(kind='break', start=start, minutes=10, label='Break', slides=[n, n]))


add_part(PART1, 'What a MAC is; CBC-MAC and its forgeries; CMAC and its birthday bound', 60, '0:00')
add_break('1:00', 'Next: MACs from hash functions and HMAC, then authenticated encryption and AES-GCM.')
add_part(PART2, 'MACs from hash functions, HMAC, authenticated encryption and AES-GCM', 60, '1:10')
MAIN_COUNT = len(slides)

missing_notes = [x['title'] for x in slides if not x['notes']]
assert not missing_notes, missing_notes

# ============================================================== APPENDIX
LOOKUPS = sorted({(x, v) for msg in [X.CBC_MSG, X.A1_M2, X.A1_FORGED, X.length_pad(X.A2_M1), X.length_pad(X.A2_M2),
                                      X.A2_M3P, X.A2_M4P] for _, x, v in X.cbc_mac(msg, trace=True)[1]})
half = (len(LOOKUPS) + 1) // 2
appendix = [
    slide('The toy cipher lookups used in Part 1', [
        P('Every value of the toy block cipher Eₖ (Lectures 02 and 04) used in the CBC-MAC examples, sorted by the '
          'input x. To find a decryption, locate the output and read the input.'),
        Two([T(['x', 'Eₖ(x)'], [[blk(a), blk(b)] for a, b in LOOKUPS[:half]], [150, 150], mono=(0, 1))],
            [T(['x', 'Eₖ(x)'], [[blk(a), blk(b)] for a, b in LOOKUPS[half:]], [150, 150], mono=(0, 1))], .5)],
        section='APPENDIX', minutes=0,
        notes='The table covers the toy CBC-MAC of "OKGO", both forgeries and the length-padded messages.'),
    slide('Test values: CMAC, HMAC and AES-GCM', [
        T(['Example', 'Value (hexadecimal)'], [
            ['AES-CMAC, 16-byte message', words(X.CMAC_TAG_16)], ['AES-CMAC, empty message', words(X.CMAC_TAG_0)],
            ['HMAC-SHA-256, key "Jefe"', words(X.HMAC_TAG)[:35] + '<br/>' + words(X.HMAC_TAG)[36:]],
            ['AES-GCM, key 0, IV 0: C', words(X.GCM['C'])], ['AES-GCM, key 0, IV 0: T', words(X.GCM['T'])]],
          [300, 556], mono=(1,)),
        P('Use these values to check an implementation. The CMAC key is 2B7E1516 28AED2A6 ABF71588 09CF4F3C and the '
          '16-byte message is 6BC1BEE2 2E409F96 E93D7E11 7393172A.')],
        section='APPENDIX', minutes=0,
        notes='Computed with the Lecture 03 AES and the Lecture 06 SHA-256 code, and checked against Python’s hmac '
              'module and the cryptography package.'),
]
for i, x in enumerate(appendix, 1):
    x['title'] = f'A{i} / ' + x['title']
    slides.append(x)

assert abs(sum(x['minutes'] for x in slides[:MAIN_COUNT]) - 130) < 1e-6
