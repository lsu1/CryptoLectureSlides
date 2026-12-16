"""Lecture 06 slide content: hash functions.

Based on Wu Hongjun’s MH4311 Lecture 10. The class adds practical decisions,
a comparison of SHA-256 and SHA3-256, and a closing quiz. Worked examples
are computed in hash_examples.py.
"""
from copy import deepcopy

from deck_schema import Note, slide, P, B, C, M, T, Two, D
import hash_examples as X
from hash_examples import hx

slides, SESSION_PLAN = [], []
HEX16 = [f'{x:X}' for x in range(16)]
SBOX_TABLE = T(['x'] + HEX16, [['S(x)'] + [f'{v:X}' for v in X.S]], [100] + [47.25] * 16, mono=tuple(range(1, 17)))


def s(title, blocks, **kw):
    kw.setdefault('section', 'HASH FUNCTIONS')
    return slide(title, blocks, **kw)


def divider(title, lines, take, section, notes, minutes=.5):
    return slide(title, [P(t) for t in lines], section=section, kind='divider', take=take, minutes=minutes, notes=notes)


def short(digest, n=16):
    return ' '.join(digest[i:i + 8] for i in range(0, n, 8)) + ' …'


def spaced(digest):
    return ' '.join(digest[i:i + 8] for i in range(0, len(digest), 8))


def dm_lines(chain, msg, mmo=False):
    out = []
    for i, m in enumerate(msg):
        hprev, hnew = chain[i], chain[i + 1]
        if mmo:
            sv = X.S[m ^ hprev]
            out.append(f'H{"₁₂₃₄"[i]} = S({m:X} ⊕ {hprev:X}) ⊕ {m:X} = S({m ^ hprev:X}) ⊕ {m:X} = {sv:X} ⊕ {m:X} = {hnew:X}')
        else:
            sv = X.S[hprev ^ m]
            out.append(f'H{"₁₂₃₄"[i]} = S({hprev:X} ⊕ {m:X}) ⊕ {hprev:X} = S({hprev ^ m:X}) ⊕ {hprev:X} = {sv:X} ⊕ {hprev:X} = {hnew:X}')
    return '\n'.join(out)


def power(exponent):
    return '2' + str(exponent).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))


PRE = X.PREIMAGE_FIRST
COL_A, COL_B = X.COLLISION_A, X.COLLISION_B

# ======================================================================== PART 1
cover = slide('Hash functions', section='LECTURE 06', kind='cover', minutes=1,
              notes='Lecture 05 ended with the birthday attack, which finds collisions in about √M evaluations. '
                    'Today’s object is the function whose collisions matter most: the cryptographic hash function. '
                    'The cover shows the 5 × 5 lanes of the SHA-3 state, which Part 2 explains.')

intro = [
    s('Today: hash functions', [
        T(['Part', 'Material'], [
            ['1', 'What a hash function is · preimage, second-preimage and collision resistance · the iterative '
                  'structure, Merkle–Damgård padding and two compression functions'],
            ['Break', '10 minutes'],
            ['2', 'MD5, SHA-1 and SHA-2 · SHA-3: the sponge construction and KECCAK-p · applications']], [120, 736]),
        P('How does the birthday attack from Lecture 05 limit the security of a 256-bit digest?')],
        take='A hash function turns any message into a short digest of fixed length.', minutes=2,
        notes='Show the two-part structure and the break. In the reference’s course outline, hash functions sit with '
              'the birthday attack and message authentication codes, after symmetric-key encryption.'),
]

# ------------------------------------------------------------------ 01 properties
properties = [
    divider('01 / What a hash function must do', [
        'Any message in, a fixed-length digest out',
        'Three security properties, and the generic attack on each'],
        'Collisions must exist. How hard is it to find one?', 'HASH FUNCTIONS',
        'This part follows the first ten pages of the reference.'),
    s('Any length in, fixed length out', [
        B('A hash function maps a message of arbitrary length to an output of fixed length. In computer science, hash '
          'functions are widely used for fast lookup and indexing, for example in hash tables.'),
        B('A <b>cryptographic hash function</b> produces a fingerprint called a <b>message digest</b>. '
          'Finding two different messages with the same digest should be computationally infeasible.'),
        T(['Message', 'Length', 'SHA-256 digest: the first 64 of its 256 bits'],
          [[label, f'{bits:,} bits', short(d)] for label, bits, d in X.SAMPLE_DIGESTS], [300, 160, 396], mono=(2,)),
        P('In this course, “hash function” always means a cryptographic hash function.')],
        section='HASH FUNCTIONS', mode='Properties',
        take='Every digest has the same length, however long the message.', minutes=2,
        notes='The three digests were computed with SHA-256, which Part 2 opens up. Point out that "abc" and "abd" '
              'differ in one letter but their digests look unrelated, and that eight million bits still give 256.'),
    s('Can a digest stand for one message?', [
        B('There are 2⁵¹² possible 512-bit messages. SHA-256 has only 2²⁵⁶ possible outputs.'),
        M(r'\frac{2^{512}\ \text{messages}}{2^{256}\ \text{digest values}}=2^{256}\ '
          r'\text{messages per digest value on average}'),
        B('Two different messages that produce the same digest form a <b>collision</b>. Counting proves '
          'that collisions exist, but gives us no particular pair.'),
        P('How much work would it take to find such a pair?')],
        section='HASH FUNCTIONS', mode='Properties',
        take='A digest is a fingerprint. It cannot guarantee uniqueness.', minutes=2.5,
        notes='The pigeonhole principle guarantees collisions. The average follows from counting alone, even '
              'if some outputs are more frequent than others. Ask which part of this argument finds a pair.'),
    s('Three security properties', [
        P('A strong cryptographic hash function h with an n-bit digest has three properties:'),
        T(['Property', 'The attacker is given', 'and must find'], [
            ['1  Preimage resistance', 'a digest y', 'any message m with h(m) = y'],
            ['2  Second-preimage resistance', 'a message m', 'a different m′ with h(m′) = h(m)'],
            ['3  Collision resistance', 'no fixed target', 'any m ≠ m′ with h(m) = h(m′)']], [330, 220, 306]),
        P('For h(x) = x mod 10 on nonnegative integers, the <b>image</b> is {0, 1, …, 9}. '
          'The <b>preimages of 3</b> are the inputs {3, 13, 23, …}.')],
        section='SECURITY PROPERTIES', mode='Properties',
        take='The three properties differ in how much the attacker is given.', minutes=2.5,
        notes='The x mod 10 example is only there to fix the words image and preimage; it is of course not a '
              'cryptographic hash function. Ask which input or output is fixed in each task.'),
    s('Property 1: preimage resistance', [
        B('Given a digest y, it is computationally infeasible to find a message m with h(m) = y.'),
        B('For an ideal n-bit hash and a uniformly random target, generic search takes about 2ⁿ trials on average.'),
        C('HOW: TRY MESSAGES UNTIL ONE HITS y',
          'for i = 1, 2, 3, …\n'
          '    if h(mᵢ) = y: return mᵢ\n\n'
          'Each trial hits y with probability 2⁻ⁿ, so about 2ⁿ trials are needed.', 18)],
        section='SECURITY PROPERTIES', mode='Properties',
        take='The generic preimage attack costs about 2ⁿ hash computations.', minutes=2.5,
        notes='This answers the reference’s question “How can a preimage be found using about 2ⁿ computations?”. '
              'For a strong hash function nothing better than this generic search is known.'),
    s('A toy preimage search', [
        P('Our toy hash h₁₆(m) keeps the first 16 bits of SHA-256(m). '
          f'Find any message that gives the target digest <b>{hx(X.PREIMAGE_TARGET, 4)}</b>. '
          'The messages are the actual text strings "m1", "m2", "m3", …; any SHA-256 tool confirms these digests.'),
        C('TRY THE MESSAGES m1, m2, m3, …',
          '\n'.join(f'h16("{m}")     = {hx(v, 4)}   ≠ {hx(X.PREIMAGE_TARGET, 4)}' for m, v in PRE) + '\n'
          '…\n'
          f'h16("{X.PREIMAGE_FOUND}") = {hx(X.PREIMAGE_TARGET, 4)}   found after {X.PREIMAGE_TRIALS:,} trials', 18),
        P(f'This run needed {X.PREIMAGE_TRIALS:,} trials. Each trial hits with probability 1/2¹⁶, so a search needs '
          '2¹⁶ = 65,536 trials on average; for an ideal 256-bit hash, 2²⁵⁶.')],
        section='SECURITY PROPERTIES', mode='Properties',
        take='Only the digest is given. Any input that produces it solves the preimage problem.', minutes=2.5,
        notes=f'Keep the original message hidden until the next slide. The count {X.PREIMAGE_TRIALS:,} is one run. Another '
              'target would need a different number, about 65,536 on average.'),
    s('Property 2: second-preimage resistance', [
        B('Given an input m, it is difficult to find a different input m′ with h(m) = h(m′).'),
        B('For a strong n-bit hash function this takes about 2ⁿ computations, for most messages met in practice.'),
        T(['', 'Preimage resistance', 'Second-preimage resistance'], [
            ['The attacker is given', 'only the output y', 'one input m, and so also y = h(m)'],
            ['Generic attack', 'try messages until h(m′) = y', 'the same search, with y = h(m)']], [220, 300, 336]),
        P(f'The original message was "{X.PREIMAGE_TARGET_MSG}". Its digest is h₁₆("{X.PREIMAGE_TARGET_MSG}") = {hx(X.PREIMAGE_TARGET, 4)}. '
          f'Our earlier answer "{X.PREIMAGE_FOUND}" is a <b>second preimage</b> for "{X.PREIMAGE_TARGET_MSG}".')],
        section='SECURITY PROPERTIES', mode='Properties',
        take='Knowing one input does not help against a strong hash: the search still costs about 2ⁿ.', minutes=2,
        notes='The difference, as the reference puts it: in preimage resistance only the output is given; in '
              'second-preimage resistance one input is given.'),
    s('Property 3: collision resistance', [
        B('It is difficult to find two different inputs m and m′ with h(m) = h(m′).'),
        B('For a strong n-bit hash function this takes about 2ⁿᐟ² computations, using the birthday attack of '
          'Lecture 05: hash about 1.18√M messages, with M = 2ⁿ, and look for two equal digests.'),
        M(r'1.18\sqrt{2^n}=1.18\cdot 2^{n/2}\ \text{evaluations: for } n=256,\ \text{about } 2^{128}'),
        T(['', 'Second-preimage resistance', 'Collision resistance'], [
            ['Inputs', 'one input is given', 'both inputs can be chosen freely'],
            ['Generic cost', 'about 2ⁿ', 'about 2ⁿᐟ²']], [220, 300, 336])],
        section='SECURITY PROPERTIES', mode='Properties',
        take='Collisions are the easiest target: about 2ⁿᐟ² work instead of 2ⁿ.', minutes=2.5,
        notes='This answers the reference’s question “How can a collision be found using the birthday attack?”. '
              'The memory problem of the direct attack, and Pollard’s rho method, carry over unchanged from '
              'Lecture 05.'),
    s('A toy collision search', [
        P('Attack the same 16-bit toy hash h₁₆ with the birthday attack: hash m1, m2, m3, … and store every digest.'),
        C('STORE EVERY DIGEST · STOP AT THE FIRST REPEAT',
          '\n'.join(f'h16("{m}")   = {hx(v, 4)}' for m, v in PRE[:2]) + '   …\n'
          f'h16("{COL_A}")  = {hx(X.COLLISION_VALUE, 4)}   …\n'
          f'h16("{COL_B}") = {hx(X.COLLISION_VALUE, 4)}   a repeat after {X.COLLISION_EVALS} evaluations', 18),
        P(f'Lecture 05’s rule: 1.18 × √(2¹⁶) = 1.18 × 256 ≈ {round(X.BIRTHDAY_16)} evaluations give a 50% chance. '
          f'The preimage took {X.PREIMAGE_TRIALS:,}.')],
        section='SECURITY PROPERTIES', mode='Properties',
        take=f'Same toy hash: a collision after {X.COLLISION_EVALS} evaluations, a preimage after {X.PREIMAGE_TRIALS:,}.',
        minutes=2.5,
        notes=f'{X.COLLISION_EVALS} is earlier than the 50% point of about {round(X.BIRTHDAY_16)}: a single run varies, '
              'as in Lecture 05. The contrast with the preimage search is the point: about 2⁸ against 2¹⁶.'),
    s('Exercise: how long should a digest be?', [
        P('A system needs <b>128 bits of collision security</b>. What is the minimum digest length n?'),
        T(['Digest bits n', 'Example', 'Preimage work', 'Collision work'],
          [[str(n), name, '?', '?'] for n, name in X.DIGEST_SIZES], [170, 276, 205, 205]),
        P('Estimate the generic costs for an ideal hash of each length. Which rows meet the target?')],
        section='SECURITY PROPERTIES', mode='Properties',
        take='Individual · 2 minutes. Only n matters: the names (Part 2) show where each length is used.', minutes=2,
        notes='Ask how many bits of collision security 224 bits of output buy. The exercise compares ideal '
              'output lengths. The names identify familiar digest sizes only.'),
    s('Solution: how long should a digest be?', [
        M(r'2^{n/2}\geq 2^{128}\qquad\Longrightarrow\qquad n/2\geq128\qquad\Longrightarrow\qquad n\geq256'),
        T(['Digest bits n', 'Example', 'Ideal preimage work', 'Ideal collision work'],
          [[str(n), name, power(n), power(n // 2)] for n, name in X.DIGEST_SIZES],
          [164, 268, 216, 208], hi=((1, 3), (2, 3)), emphasis=(4,))],
        section='SECURITY PROPERTIES', mode='Properties',
        take='256 bits is the minimum here. Actual MD5 and SHA-1 collisions cost far less than the ideal estimates '
             '(see Part 2).', minutes=2,
        notes='The 224-bit row falls short at 112 bits of collision security. The bold row is the first '
              'to reach the target. The larger digests qualify too. A sufficiently long output alone cannot '
              'make a poorly designed hash secure.'),
]

# ------------------------------------------------------------------ 02 Merkle–Damgård
md = [
    divider('02 / Building a hash function', [
        'Compress a long message one block at a time',
        'Pad the last block safely: the Merkle–Damgård structure',
        'Build the compression function from a block cipher'],
        'Hashing any length reduces to one fixed-size compression function.', 'MERKLE–DAMGÅRD STRUCTURE',
        'This part follows pages 11 to 20 of the reference.'),
    s('The iterative structure', [
        P('To compress an arbitrarily long message, a hash function is normally built iteratively. Divide the message '
          'into blocks and process them one after another:'),
        M(r'm=m_1\,\|\,m_2\,\|\,m_3\,\|\,\cdots,\qquad H_0=IV,\qquad H_i=f(H_{i-1},\,m_i)'),
        D('chain', blocks=['m₁', 'm₂', 'm₃'], final=False),
        P('The <b>compression function</b> f updates the chaining value Hᵢ for each block. The fixed initial '
          'value IV starts the chain.')],
        section='MERKLE–DAMGÅRD STRUCTURE', mode='Merkle–Damgård',
        take='One fixed-size function f, applied once per block, handles any message length.', minutes=2,
        notes='The chaining value summarizes the blocks processed so far. The final Hᵢ, or a value derived '
              'from it, is the digest.'),
    s('The problem with the last block', [
        P('A message rarely fills a whole number of blocks. Suppose that we just append zeros to the last, partial '
          'block. With 8-bit blocks:'),
        D('bits', rows=[('m', [(X.ZERO_A, 'msg', 'message'), ('000', 'zero', 'zeros')]),
                        ('m′', [(X.ZERO_B, 'msg', 'message')])], label_w=60),
        P(f'Both become the full block {X.ZERO_PADDED[0]}, so h(m) = h(m′) for two different messages: a collision, '
          f'found with no work at all.')],
        section='MERKLE–DAMGÅRD STRUCTURE', mode='Merkle–Damgård',
        take='The simple iterative structure is not enough: zero padding alone gives collisions for free.', minutes=2,
        notes='Compare the partial block 10101 with the full block 10101000. Ask the class how to tell '
              'the two messages apart after padding: they need to know where the real message ended.'),
    s('Merkle–Damgård padding', [
        P('The Merkle–Damgård structure solves the padding problem by padding every message, even one that already '
          'fills its last block:'),
        D('flow', items=[('Append 1', 'a single 1 bit'), ('Append zeros', 'as few as needed'),
                         ('Append the length', 'of the message, in bits'), ('Result', 'a multiple of\nthe block size')],
          accent=(0, 2)),
        B('Finalization then generates the digest from the last compression-function output; in some hash functions '
          'that output is the digest.'),
        B('Historically, one of the most widely used hash function structures.')],
        section='MERKLE–DAMGÅRD STRUCTURE', mode='Merkle–Damgård',
        take='Append 1, then zeros, then the length.', minutes=2.5,
        notes='The 1 bit marks the end of the message. SHA-224 and SHA-256 encode the bit length in 64 bits. '
              'SHA-384 and SHA-512 use 128 bits.'),
    s('Padding fixes the example', [
        P(f'Repeat the example with toy Merkle–Damgård padding: {X.TOY_BLOCK}-bit blocks, whose last '
          f'{X.TOY_LEN_BITS} bits hold the message length.'),
        D('bits', rows=[('m', [(X.ZERO_A, 'msg', 'message'), ('1', 'one', '1'),
                               (X.TOY_PADDED[0][6:12], 'zero', 'zeros'), (X.TOY_PADDED[0][12:], 'len', 'length 5')]),
                        ('m′', [(X.ZERO_B, 'msg', 'message'), ('1', 'one', '1'),
                                (X.TOY_PADDED[1][9:12], 'zero', 'zeros'), (X.TOY_PADDED[1][12:], 'len', 'length 8')])],
          label_w=60),
        P('The padded blocks now differ, both in the zeros and in the length field, so the trick no longer gives a '
          'collision.')],
        section='MERKLE–DAMGÅRD STRUCTURE', mode='Merkle–Damgård',
        take='The length field records exactly how many bits were real message.', minutes=2,
        notes=f'The padded blocks are {X.TOY_PADDED[0]} and {X.TOY_PADDED[1]}. A 4-bit length field only allows '
              'messages of up to 15 bits. SHA-256 uses a 64-bit length field.'),
    s('The Merkle–Damgård structure', [
        D('chain', blocks=['block 1', 'block 2', '…', 'block n', 'padding'], last='length'),
        B('Message blocks enter one by one; the padding, ending with the length, completes the last block (or fills a '
          'block of its own).'),
        B('f is the compression function; IV is a fixed constant; finalization turns the last output into the digest.'),
        B('Each hash function defines its own finalization: SHA-256 uses none (the last output is the digest); '
          'SHA-224 and SHA-384 truncate a longer internal value.')],
        section='MERKLE–DAMGÅRD STRUCTURE', mode='Merkle–Damgård',
        take='Merkle–Damgård = the iterative structure + padding with the length + finalization.', minutes=2,
        notes='This redraws the reference’s figure. Ask: when does the padding need a block of its own? The next '
              'exercise answers it.'),
    s('Exercise: padding with 512-bit blocks', [
        P('Blocks of 512 bits; 64 bits store the length. How many zeros are appended, and how many blocks result? '
          'Hint: message + 1 + zeros + 64 must be a multiple of 512.'),
        T(['Message length (bits)', 'Zeros appended', 'Padded length', 'Blocks'],
          [[str(L), '?', '?', '?'] for L in X.PAD_CASES], [260, 200, 200, 196])],
        section='MERKLE–DAMGÅRD STRUCTURE', mode='Merkle–Damgård',
        take='Pairs · 3 minutes. Watch the boundary between 447 and 448 bits.', minutes=3,
        notes='These are the six cases of the reference’s two exercise slides.'),
    s('Solution: padding with 512-bit blocks', [
        M(r'L+1+z+64\equiv 0 \pmod{512}\qquad\Longrightarrow\qquad z=(447-L)\bmod 512'),
        T(['Message length (bits)', 'Zeros appended', 'Padded length', 'Blocks'],
          [[str(L), str(z), f'{t:,}', str(b)] for L, z, t, b in X.PAD_ROWS], [260, 200, 200, 196],
          hi=((3, 1), (3, 3))),
        Note('A 448-bit message leaves no room for the 64-bit length after the 1 bit, so the padding fills a second '
             'block: 511 zeros.')],
        section='MERKLE–DAMGÅRD STRUCTURE', mode='Merkle–Damgård',
        take='Up to 447 message bits fit in one block; from 448 bits, the padding needs another block.', minutes=2.5,
        notes='A 512-bit message needs a full extra block. At 960 bits the remainder is 448 bits, so the '
              'same spill as in the 448-bit case brings the total to three blocks.'),
    s('Padding "abc" for SHA-256', [
        P('SHA-256 uses exactly this padding, with 512-bit blocks and a 64-bit length. The message "abc" is the three '
          'bytes 61 62 63: 24 bits, so (447 − 24) mod 512 = 423 zeros are appended.'),
        C('THE PADDED BLOCK AS SIXTEEN 32-BIT WORDS M₀ … M₁₅',
          f'M₀        = {hx(X.ABC_WORDS[0])}   "abc", then the 1 bit (80 = 1000 0000)\n'
          f'M₁ … M₁₄  = {hx(0)}   zeros\n'
          f'M₁₅       = {hx(X.ABC_WORDS[15])}   the length: 24 = 18 in hexadecimal', 18),
        P('These sixteen words are the input to SHA-1 and SHA-256 in Part 2.')],
        section='MERKLE–DAMGÅRD STRUCTURE', mode='Merkle–Damgård',
        take='Real padding is the same three steps, written in bytes.', minutes=2,
        notes='The byte 80 holds the 1 bit followed by seven of the zeros. SHA-1 pads in exactly the same way.'),
]

# ------------------------------------------------------------------ compression functions
compression = [
    s('The compression function', [
        B('In a Merkle–Damgård hash function, the compression function Hᵢ = f(Hᵢ₋₁, mᵢ) is the main cryptographic '
          'component. Secure padding, the IV and any finalization must also be specified correctly.'),
        B('There are many compression-function structures; we study two built from a block cipher E:'),
        T(['Structure', 'Key of the block cipher', 'Block that is encrypted', 'Fed forward'], [
            ['Davies–Meyer', 'the message block mᵢ', 'the chaining value Hᵢ₋₁', 'Hᵢ₋₁'],
            ['Matyas–Meyer–Oseas', 'g(Hᵢ₋₁), from the chaining value', 'the message block mᵢ', 'mᵢ']],
          [196, 290, 240, 130]),
        B('g turns the chaining value into a valid key for E. When the key and block sizes match, g can be the '
          'identity; otherwise the hash function’s specification fixes a simple rule, which may also avoid weak keys '
          '(keys for which the cipher behaves badly).')],
        section='COMPRESSION FUNCTIONS', mode='Compression',
        take='Both use a block cipher plus a feed-forward XOR.', minutes=1.5,
        notes='In both diagrams the input block also goes directly to the final XOR. Trace that path first.'),
    s('Davies–Meyer', [
        Two([B('The message block mᵢ is used as the <b>key</b> of the block cipher, which encrypts Hᵢ₋₁.'),
             M(r'H_i=E_{m_i}(H_{i-1})\oplus H_{i-1}'),
             B('XOR the cipher output with the old chaining value Hᵢ₋₁. This feed-forward step prevents '
               'simple reversal by decryption.'),
             B('SHA-1 and SHA-2 use a variant with word-by-word addition in the feed-forward step (next slide).')],
            [D('compression', kind='dm')], .62)],
        section='COMPRESSION FUNCTIONS', mode='Compression',
        take='Davies–Meyer: the message is the key, and Hᵢ₋₁ is fed forward.', minutes=2,
        notes='Without the feed-forward XOR, anyone could choose mᵢ, decrypt a target Hᵢ and so step backwards; the '
              'XOR removes this direct inversion. Security also depends on the cipher and the state size.'),
    s('Feed-forward by word-by-word addition', [
        B('<b>Without it</b>, decryption plus meet-in-the-middle (Lecture 05) finds a preimage in 2ⁿᐟ².'),
        B('<b>With it</b>, going back means solving E(x) ⊕ x = Hᵢ: no decryption shortcut, as for S(x) ⊕ x.'),
        T(['Hash function', 'Chaining value', 'Feed-forward: new H[j] ='],
          [[name, f'{w} words of {bits} bits', f'old H[j] + output word j  (mod 2{"³²" if bits == 32 else "⁶⁴"})']
           for name, w, bits in X.FEED_WORDS], [190, 250, 416]),
        C('ADDITION IS NOT XOR',
          f'{X.ADD4[0]:04b} + {X.ADD4[1]:04b} = {X.ADD4[2]:04b} ({X.ADD4[2]})     but     '
          f'{X.ADD4[0]:04b} ⊕ {X.ADD4[1]:04b} = {X.ADD4[3]:04b} ({X.ADD4[3]})\n'
          f'{hx(X.ADD32[0])} + {hx(X.ADD32[1])} = {hx(X.ADD32[2])}   the carry out of the top bit is dropped', 14)],
        section='COMPRESSION FUNCTIONS', mode='Compression',
        take='SHA-1 and SHA-2 keep Davies–Meyer, but add word by word modulo 2³² (2⁶⁴ in SHA-512) instead of XOR.',
        minutes=2,
        notes='The meet-in-the-middle preimage ignores padding: compute E(IV) under about 2ⁿᐟ² first blocks, decrypt the '
              'target under about 2ⁿᐟ² last blocks, and look for a match. Addition and XOR agree only in the lowest '
              'bit; above it the carries make them differ, so SHA-256 with XOR would be a different hash function. '
              'For the reversal argument the two behave the same, because the old chaining value is combined in after '
              'the cipher. The cipher inside SHA-256 even has its own name, SHACAL-2. The SHA-256 step function and '
              'its final addition come in Part 2.'),
    s('A toy Davies–Meyer hash', [
        P('A 4-bit toy: the block cipher is Eₖ(x) = S(x ⊕ k) with the Lecture 02 S-box, the IV is 0, and the '
          'message blocks are 4 bits. So Hᵢ = S(Hᵢ₋₁ ⊕ mᵢ) ⊕ Hᵢ₋₁.'),
        SBOX_TABLE,
        C('THE MESSAGE ' + ' '.join(f'{m:X}' for m in X.DM_MSG), dm_lines(X.DM_CHAIN, X.DM_MSG), 17),
        P(f'The digest of the message {" ".join(f"{m:X}" for m in X.DM_MSG)} is {X.DM_CHAIN[-1]:X}. Padding is left '
          f'out of the toy.')],
        section='COMPRESSION FUNCTIONS', mode='Compression',
        take='Each step: XOR, look up S, then XOR the old chaining value back in.', minutes=3,
        notes='With a 4-bit chaining value this toy has no security at all: it shows the data flow only. Trace '
              'the two XOR operations in the first row before advancing.'),
    s('Exercise: run the toy hash', [
        P('Compute the toy Davies–Meyer digest of the two-block message '
          + ' '.join(f'{m:X}' for m in X.DM_EX_MSG) + ', starting from H₀ = 0:'),
        SBOX_TABLE,
        M(r'H_i=S(H_{i-1}\oplus m_i)\oplus H_{i-1}')],
        section='COMPRESSION FUNCTIONS', mode='Compression',
        take='Individual · 2 minutes.', minutes=2,
        notes='Two lookups and four XORs of hexadecimal digits.'),
    s('Solution: run the toy hash', [
        C('THE MESSAGE ' + ' '.join(f'{m:X}' for m in X.DM_EX_MSG), dm_lines(X.DM_EX_CHAIN, X.DM_EX_MSG), 18),
        P(f'The digest is {X.DM_EX_CHAIN[-1]:X}.'),
        SBOX_TABLE],
        section='COMPRESSION FUNCTIONS', mode='Compression',
        take='Toy Davies–Meyer: 0 → ' + ' → '.join(f'{v:X}' for v in X.DM_EX_CHAIN[1:]) + '.', minutes=1.5,
        notes='A common slip is to forget the final XOR with Hᵢ₋₁.'),
    s('Davies–Meyer and Matyas–Meyer–Oseas', [
        Two([P('<b>Davies–Meyer</b>'),
             D('compression', kind='dm'),
             M(r'H_i=E_{m_i}(H_{i-1})\oplus H_{i-1}')],
            [P('<b>Matyas–Meyer–Oseas</b>'),
             D('compression', kind='mmo'),
             M(r'H_i=E_{g(H_{i-1})}(m_i)\oplus m_i')])],
        section='COMPRESSION FUNCTIONS', mode='Compression',
        take='For B 3 7 with g(H) = H, Davies–Meyer gives 0 → C → B → E. Matyas–Meyer–Oseas gives 0 → 7 → 1 → C.',
        minutes=3,
        notes='Trace the orange key input. Davies–Meyer uses the message as key and feeds the chaining value '
              'forward. Matyas–Meyer–Oseas adapts the chaining value to the key size with g, encrypts the '
              'message and feeds the message forward. For the toy, g is the identity and Hᵢ = S(mᵢ ⊕ Hᵢ₋₁) ⊕ mᵢ. '
              'The first step gives S(B) ⊕ B = C ⊕ B = 7. Ask students to check the other two.'),
]

# ======================================================================== PART 2
SHA1_REGISTERS = D('registers', names=['a', 'b', 'c', 'd', 'e'], new=['T', 'a', 'ROTL³⁰(b)', 'c', 'd'], height=86,
    caption='Read down from the old words to the new words. The old b rotates left by 30 bits.')

SHA256_REGISTERS = D('registers', names=['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'],
    new=['T₁ + T₂', 'a', 'b', 'c', 'd + T₁', 'e', 'f', 'g'], height=86,
    caption='The arrows track the old words. The highlighted positions receive computed values.')

sha2 = [
    divider('03 / Hash functions in use', [
        'MD4 and MD5', 'The SHA family: SHA-0, SHA-1, SHA-2 and SHA-3', 'Inside SHA-1 and SHA-256'],
        'All of MD4, MD5, SHA-1 and SHA-2 use Merkle–Damgård with Davies–Meyer.', 'MD5, SHA-1 AND SHA-2',
        'This part follows pages 21 to 35 of the reference.'),
    s('MD4 and MD5', [
        T(['Hash function', 'Year', 'Digest', 'Status'], [
            ['MD4', '1990', '128 bits', 'Now considered extremely weak'],
            ['MD5', '1991', '128 bits', 'Collisions published by Wang et al. in 2004']], [210, 120, 160, 366]),
        B('Both were designed by Ron Rivest.'),
        B(f'Even a perfect 128-bit hash would give only about 2⁶⁴ collision resistance.'),
        C('MD5 DIGEST OF "abc" (128 BITS)', spaced(X.DIGESTS['MD5']), 18)],
        section='MD5, SHA-1 AND SHA-2', mode='SHA-1 / SHA-2',
        take='MD5 is broken: do not use it where collisions matter.', minutes=1,
        notes='MD5 is still seen as a checksum for accidental errors; the point is that it gives no protection '
              'against a deliberate collision.'),
    s('The SHA family of standards', [
        T(['Standard', 'Published', 'Digest', 'Status'], [
            ['SHA-0', '1993 (NSA design)', '160 bits', 'Insecure: withdrawn shortly afterwards, replaced by SHA-1'],
            ['SHA-1', '1995 (NSA design)', '160 bits', '2005 collision estimate of 2⁶⁹ operations. First public collision in 2017.'],
            ['SHA-2', '2002 (NSA design)', '224, 256, 384, 512', 'SHA-224 is based on SHA-256; SHA-384 is based on SHA-512'],
            ['SHA-3', '2015', '224, 256, 384, 512', 'Based on Keccak; a different design']], [130, 200, 190, 336]),
        P('SHA stands for “Secure Hash Algorithm”. These are NIST hash function standards. Naming: SHA-256 is the '
          'SHA-2 version with a 256-bit digest; the SHA-3 versions are written SHA3-256, and so on.')],
        section='MD5, SHA-1 AND SHA-2', mode='SHA-1 / SHA-2',
        take='SHA-1 has practical collisions. Choose SHA-2 or SHA-3 for new designs.', minutes=1.5,
        notes='2⁶⁹ is well below the generic 2⁸⁰ for a 160-bit digest: a cryptanalytic attack, not a birthday '
              'search. SHA-3’s designers are named on the SHA-3 slides.'),
    s('Inside a SHA compression function', [
        D('steps'),
        B('<b>State:</b> the chaining value is split into words called registers: a to e (SHA-1), a to h (SHA-2).'),
        B('<b>Step:</b> one update of the state, using one expanded word Wₜ and one constant Kₜ: a block-cipher '
          'round with Wₜ as round key. Together, the steps form the E of Davies–Meyer.'),
        B('<b>Per block:</b> 80 steps in SHA-1 and 64 in SHA-256, so the block is expanded into one word per step. '
          'The feed-forward addition then gives Hᵢ.')],
        section='MD5, SHA-1 AND SHA-2', mode='SHA-1 / SHA-2',
        take='Expand the block into words, run one step per word, then add the result to Hᵢ₋₁.', minutes=2,
        notes='This is the picture behind the next five slides: the table gives the sizes, the two expansion slides '
              'show where Wₜ comes from, and the register and step-function slides show what one step does. Point '
              'back to Davies–Meyer: the chain of steps is the block cipher E, keyed by the message words, and the '
              'final addition is the feed-forward from the word-by-word addition slide.'),
    s('SHA-1, SHA-256 and SHA-512 side by side', [
        T(['', 'SHA-1', 'SHA-256 (SHA-2)', 'SHA-512 (SHA-2)'], [
            ['Digest', '160 bits', '256 bits', '512 bits'], ['Message block', '512 bits', '512 bits', '1024 bits'],
            ['Word size', '32 bits', '32 bits', '64 bits'], ['Steps per block', '80', '64', '80'],
            ['Additions', 'modulo 2³²', 'modulo 2³²', 'modulo 2⁶⁴'],
            ['Digest of "abc" begins', short(X.DIGESTS['SHA1']), short(X.DIGESTS['SHA256']),
             short(X.DIGESTS['SHA512'])]], [236, 206, 207, 207]),
        P('All three use the Merkle–Damgård construction with a Davies–Meyer compression function, in which the '
          'feed-forward XOR becomes addition of words modulo 2³² (2⁶⁴ in SHA-512).')],
        section='MD5, SHA-1 AND SHA-2', mode='SHA-1 / SHA-2',
        take='Same plan, different sizes: expand the block into words, then run many steps on the state.', minutes=2,
        notes='Compare the word sizes before comparing the number of steps. Appendix A1 gives SHA-512 details. '
              'Appendices A3 and A4 show the SHA-1 step in two stages.'),
    s('SHA-1 message expansion', [
        P('A 512-bit block is split into sixteen 32-bit words M₀, …, M₁₅ and expanded into 80 words W₀, …, W₇₉, one '
          'for each step, so that every message bit affects many steps:'),
        M(r'W_t=\begin{cases}M_t, & 0\le t\le 15\\[2pt] \mathrm{ROTL}^1\!\left(W_{t-3}\oplus W_{t-8}\oplus W_{t-14}'
          r'\oplus W_{t-16}\right), & 16\le t\le 79\end{cases}'),
        C('WORKED: THE "abc" BLOCK, WHERE ONLY M₀ AND M₁₅ ARE NON-ZERO',
          f'W₁₆ = ROTL¹(W₁₃ ⊕ W₈ ⊕ W₂ ⊕ W₀)  = ROTL¹({hx(X.ABC_WORDS[0])}) = {hx(X.SHA1_W16)}\n'
          f'W₁₇ = ROTL¹(W₁₄ ⊕ W₉ ⊕ W₃ ⊕ W₁)  = ROTL¹({hx(0)}) = {hx(X.SHA1_W[17])}\n'
          f'W₁₈ = ROTL¹(W₁₅ ⊕ W₁₀ ⊕ W₄ ⊕ W₂) = ROTL¹({hx(X.ABC_WORDS[15])}) = {hx(X.SHA1_W18)}', 15),
        Note(f'ROTL¹ rotates a 32-bit word left by one bit; the top bit wraps around to the bottom. For "abc", padding '
             f'gives M₀ = {hx(X.ABC_WORDS[0])} (the letters, then the 1 bit) and M₁₅ = {hx(X.ABC_WORDS[15])} (the '
             f'length, 24 bits); all other words are zero.')],
        section='MD5, SHA-1 AND SHA-2', mode='SHA-1 / SHA-2',
        take='Each new word is the XOR of four earlier words, rotated left by one bit.', minutes=2,
        notes='ROTL¹ rotates a 32-bit word left by one bit: 6 = 0110 becomes C = 1100, and so on. Check W₁₆ digit by '
              'digit with the class: 61626380 → C2C4C700. SHA-0 used exactly this expansion without the ROTL¹; adding '
              'that one-bit rotation is the only difference between SHA-0 and SHA-1. Without it, each bit position of '
              'the expanded words depends only on the same bit position of the message words.'),
    s('SHA-256 message expansion', [
        M(r'W_t=\begin{cases}M_t, & 0\le t\le 15\\[2pt] \sigma_1(W_{t-2})+W_{t-7}+\sigma_0(W_{t-15})+W_{t-16}, & '
          r'16\le t\le 63\end{cases}'),
        M(r'\sigma_0(x)=\mathrm{ROTR}^{7}(x)\oplus\mathrm{ROTR}^{18}(x)\oplus\mathrm{SHR}^{3}(x),\qquad'
          r'\sigma_1(x)=\mathrm{ROTR}^{17}(x)\oplus\mathrm{ROTR}^{19}(x)\oplus\mathrm{SHR}^{10}(x)'),
        C('WORKED: THE "abc" BLOCK (ALL ADDITIONS MODULO 2³²)',
          f'W₁₆ = σ₁(W₁₄) + W₉ + σ₀(W₁) + W₀  = 0 + 0 + 0 + {hx(X.ABC_WORDS[0])} = {hx(X.SHA256_W[16])}\n'
          f'W₁₇ = σ₁(W₁₅) + W₁₀ + σ₀(W₂) + W₁ = σ₁({hx(X.ABC_WORDS[15])})\n'
          f'    = {hx(X.SIGMA1_PARTS[0])} ⊕ {hx(X.SIGMA1_PARTS[1])} ⊕ {hx(X.SIGMA1_PARTS[2])} = {hx(X.SHA256_W17)}', 16)],
        section='MD5, SHA-1 AND SHA-2', mode='SHA-1 / SHA-2',
        take='SHA-256 expands 16 words to 64, mixing rotations (ROTR), shifts (SHR) and additions.', minutes=3.5,
        notes='ROTR rotates right; SHR shifts right and drops bits. For W₁₇: 18 = bits 3 and 4; ROTR¹⁷ moves them to '
              'bits 18 and 19 (000C0000), ROTR¹⁹ to bits 16 and 17 (00030000), and SHR¹⁰ drops them.'),
    s('One SHA-256 step: register updates', [
        P('Zoom into one step box of slide ⟦Inside a SHA compression function⟧: the registers a to h start as Hᵢ₋₁.'),
        SHA256_REGISTERS,
        Two([C('ONE STEP, t = 0, 1, …, 63',
               'T₁ = h + Σ₁(e) + Ch(e, f, g) + Kₜ + Wₜ\n'
               'T₂ = Σ₀(a) + Maj(a, b, c)\n'
               'h = g, g = f, f = e, e = d + T₁\n'
               'd = c, c = b, b = a, a = T₁ + T₂', 15)],
            [B('Six words are copied; only a and e need arithmetic.'),
             B('Where does the old h go? Find it in T₁.'),
             Note('Ch, Maj, Σ₀ and Σ₁ are explained on the next slide.')], .56)],
        section='MD5, SHA-1 AND SHA-2', mode='SHA-1 / SHA-2',
        take='A single step updates eight 32-bit words. All right-hand sides use the old values.', minutes=3.5,
        notes='Start from the arrows: six words move down one place unchanged, and only the highlighted a and e are '
              'computed. Ask a student to trace old e to new f. Then read T₁ and T₂: the old h is not lost, it is '
              'the first term of T₁. The expanded word Wₜ and the constant Kₜ enter only through T₁.'),
    s('The four functions in a SHA-256 step', [
        T(['Function', 'Definition', 'What it does'], [
            ['Ch (choose)', 'Ch(x, y, z) = (x ∧ y) ⊕ (¬x ∧ z)', 'picks y where x is 1, z where x is 0'],
            ['Maj (majority)', 'Maj(x, y, z) = (x ∧ y) ⊕ (x ∧ z) ⊕ (y ∧ z)', 'majority vote of the three bits'],
            ['Σ₀', 'Σ₀(x) = ROTR²(x) ⊕ ROTR¹³(x) ⊕ ROTR²²(x)', 'three rotations of a, XORed'],
            ['Σ₁', 'Σ₁(x) = ROTR⁶(x) ⊕ ROTR¹¹(x) ⊕ ROTR²⁵(x)', 'three rotations of e, XORed']],
          [140, 380, 336]),
        C(f'WORKED ON 4 BITS: x = {X.CHMAJ_XYZ[0]:04b}, y = {X.CHMAJ_XYZ[1]:04b}, z = {X.CHMAJ_XYZ[2]:04b}',
          f'Ch(x, y, z)  = {X.CH4:04b}   the bits of x (1, 1, 0, 0) pick y, y, z, z\n'
          f'Maj(x, y, z) = {X.MAJ4:04b}   bit columns (1,1,0) (1,0,1) (0,1,1) (0,0,0)', 15),
        Note('Wₜ is the expanded word from slide ⟦SHA-256 message expansion⟧ and Kₜ a fixed constant. Σ₀ and Σ₁ here '
             'are not the σ₀ and σ₁ of the expansion. After step 63, a to h are added to Hᵢ₋₁ word by word.')],
        section='MD5, SHA-1 AND SHA-2', mode='SHA-1 / SHA-2',
        take='(a₀, …, h₀) = Hᵢ₋₁; all additions are modulo 2³²; a round constant Kₜ is used in each step.',
        minutes=3,
        notes='Ch chooses: each bit of x selects y or z. Maj takes the majority of three bits. Work the 4-bit '
              'examples with the class, one bit column at a time. Σ₀ and Σ₁ (capital sigma) act on a and e in every '
              'step; σ₀ and σ₁ (small sigma) appear only in the message expansion. After 64 steps, add the eight '
              'words back to the incoming chaining value modulo 2³².'),
]

sha3 = [
    divider('04 / SHA-3 and the sponge construction', [
        'Permutation-based hash functions and extendable-output functions',
        'Absorb, then squeeze: rate and capacity',
        'Inside KECCAK-p: θ, ρ, π, χ and ι'],
        'SHA-3 is not Merkle–Damgård: it is built on a fixed permutation.', 'SHA-3',
        'This part follows pages 36 to 56 of the reference.'),
    s('Keccak and SHA-3', [
        D('flow', items=[('2007', 'competition\nopens'), ('2008', '64 submitted\n51 accepted'),
                         ('2012', 'Keccak\nselected'), ('2015', 'FIPS 202\npublished')], h=88, accent=(2,)),
        B('Keccak is the winning algorithm family. SHA-3 is the standardized family based on Keccak.'),
        B('Designers: Guido Bertoni, Joan Daemen, Michaël Peeters and Gilles Van Assche.'),
        B('SHA-3 supplements SHA-2; the two families use different designs.')],
        section='SHA-3', mode='SHA-3',
        take='SHA-3 came from an open, public competition.', minutes=1,
        notes='The point of a different design: an attack on the structure of SHA-2 need not carry over to SHA-3.'),
    s('The SHA-3 family in FIPS 202', [
        P('Six functions share one common core, KECCAK-p[1600,24]: a public, keyless permutation of 1600-bit states, '
          'meaning an invertible function that thoroughly mixes all 1600 bits (like AES with a fixed, known key, '
          'Lecture 05). Its inside comes on slides ⟦One round: θ, ρ, π, χ, ι⟧–⟦ι (iota): XOR a round constant⟧.'),
        T(['Fixed-output SHA-3 hash functions', 'Extendable-output functions (XOFs)'], [
            ['SHA3-224, SHA3-256, SHA3-384, SHA3-512', 'SHAKE128, SHAKE256'],
            ['The digest length is fixed by the function.', 'The caller chooses the output length.']], [428, 428]),
        P('Different suffixes and parameters distinguish the six FIPS 202 functions. Today we follow the fixed-output '
          'functions; SHAKE is a brief note.')],
        section='SHA-3', mode='SHA-3',
        take='One permutation, six functions.', minutes=1,
        notes='The suffix is the domain-separation tag explained a few slides later.'),
    s('Rate and capacity', [
        P('SHA-3 keeps a single 1600-bit state S, split into a rate of r bits and a capacity of c bits.'),
        D('rate_capacity', r=1088, c=512),
        M(r'b=r+c=1600'),
        T(['Rate r', 'Capacity c'], [
            ['• receives each message block<br/>• releases each output block<br/>• a larger r gives higher throughput',
             '• never directly receives or releases data<br/>• provides the generic security margin<br/>'
             '• a larger c leaves a smaller rate']], [428, 428])],
        section='SHA-3', mode='SHA-3',
        take='The state width is fixed at 1600 bits; SHA3-256 splits it as 1088 + 512.', minutes=2,
        notes='The bar is drawn to scale for SHA3-256. These symbols are used on the next slide, the sponge diagram.'),
    s('The sponge: absorb, then squeeze', [
        D('sponge', blocks=['P₀', 'P₁'], final_label='Sₙ'),
        M(r'S_0=0^{1600},\qquad S_{i+1}=\textsc{Keccak-p}[1600,24]\bigl(S_i\oplus(P_i\,\|\,0^{c})\bigr)'),
        B('<b>Absorbing:</b> XOR each padded block Pᵢ into the rate r, then permute all 1600 bits.'),
        B('<b>Squeezing:</b> after n blocks, read d bits from the rate of Sₙ. For fixed-output SHA-3, d &lt; r.'),
        Note('Sᵢ: state after i blocks (S₀ = 0). Pᵢ: i-th padded r-bit block (slide ⟦Domain separation and pad10*1 '
             'padding⟧). ∥ 0ᶜ: c zeros, only the rate changes. d: digest length.')],
        section='SHA-3', mode='SHA-3',
        take='Each message block enters the rate alone. The permutation mixes the rate and capacity together.', minutes=3,
        notes='SHAKE may continue squeezing for a longer output. Pᵢ ∥ 0ᶜ is the block padded with c zeros, so the XOR leaves the capacity untouched. The state after one '
              'block is the input state for the next.'),
    s('SHA-3 parameters and generic security', [
        T(['Function', 'Digest d', 'Rate r', 'Capacity c', 'Collision strength', 'Preimage strength'],
          [[f'SHA3-{d}', str(d), str(r), str(c), f'{d // 2} bits', f'{d} bits'] for d, r, c in X.SHA3],
          [160, 120, 120, 140, 160, 156], hi=((2, 0),)),
        B('c = 2d and r = 1600 − 2d: a larger digest uses a larger capacity and a smaller rate.'),
        B('For a d-bit fixed-output hash, generic collision search costs about 2ᵈᐟ² and generic preimage search about '
          '2ᵈ, the costs of Part 1.')],
        section='SHA-3', mode='SHA-3',
        take='SHA3-256: 1088-bit rate, 512-bit capacity, 128-bit collision strength.', minutes=1.5,
        notes='The strengths are the generic costs of Part 1, written as bit counts: a collision strength of 128 bits '
              'means about 2¹²⁸ work.'),
    s('Domain separation and pad10*1 padding', [
        D('flow', items=[('Message M', ''), ('Append suffix 01', 'fixed-output\nSHA-3'),
                         ('Append pad10*1', '1, zeros, 1'), ('Divide', 'into r-bit\nblocks')], accent=(1, 2), h=80),
        B('The suffix 01 separates fixed-output SHA-3 from other functions that use the same permutation.'),
        B('pad10*1: append 1, then zero or more 0 bits, and finally another 1, so that the padded length is a '
          'multiple of r.'),
        C('WORKED: "abc" FOR SHA3-256 (r = 1088)',
          f'24 message bits + 2 suffix bits + 1 + {X.SHA3_ROWS[0][1]} zeros + 1 = 1088 bits: one block P₀', 17)],
        section='SHA-3', mode='SHA-3',
        take='Suffix, then pad10*1: at least 4 bits are always added.', minutes=2,
        notes='Compare Merkle–Damgård padding: SHA-3 needs no length field, because pad10*1 alone can be undone '
              '(drop the final 1, the zeros and the first 1), so no two messages pad to the same blocks.'),
    s('Exercise: how many blocks?', [
        P('For SHA3-256 (r = 1088), how many 0 bits does pad10*1 add, and how many blocks result?'),
        T(['Message length (bits)', 'Zeros in pad10*1', 'Blocks'],
          [[f'{L:,}', '?', '?'] for L in X.SHA3_CASES], [330, 300, 226]),
        P('Hint: message + 2 + 1 + zeros + 1 must be a multiple of 1088.')],
        section='SHA-3', mode='SHA-3', take='Individual · 2 minutes.', minutes=2,
        notes='The same reasoning as the Merkle–Damgård exercise, with 4 bits of overhead instead of 65.'),
    s('Solution: how many blocks?', [
        M(r'L+2+1+z+1\equiv 0\pmod{1088}\qquad\Longrightarrow\qquad z=(-L-4)\bmod 1088'),
        T(['Message length (bits)', 'Zeros in pad10*1', 'Blocks'],
          [[f'{L:,}', str(z), str(b)] for L, z, b in X.SHA3_ROWS], [330, 300, 226], hi=((2, 1), (3, 2))),
        P('1,084 bits fill one block exactly, with no zeros. One more bit leaves no room, and the padding spills into '
          'a second block.')],
        section='SHA-3', mode='SHA-3',
        take='Up to 1,084 message bits fit in one SHA3-256 block.', minutes=2,
        notes='The pad10*1 rule allows zero 0 bits; it always adds the two 1 bits.'),
    s('The Keccak state: 5 × 5 lanes', [
        Two([D('keccak_box')],
            [B('The 1600-bit state is a 5 × 5 × 64 box: 25 lanes of 64 bits each.'),
             B('Three coordinates: x and y (each 0 to 4) pick the lane; z (0 to 63) picks the bit inside it. '
               'Example: A[3, 0, 10] is bit 10 of the highlighted lane A[3, 0].'),
             B('A <b>row</b> fixes y (five lanes); a <b>column</b> fixes x (five lanes); a <b>slice</b> fixes z '
               '(25 bits, the front face for z = 0).')], .5)],
        section='SHA-3', mode='SHA-3',
        take='25 lanes × 64 bits = 1600 bits.', minutes=1.5,
        notes='The starred lane A[0, 0] returns in the ι step. Coordinates are taken modulo 5, so x − 1 and x + 1 wrap '
              'around.'),
    s('Rate, capacity and digest in the lane grid', [
        P('The sponge treats the state as a 1600-bit string S, filled lane by lane: bit 64·(5y + x) + z of S is '
          'A[x, y, z]. The numbers in the grid are the lane order 5y + x.'),
        Two([D('lane_roles', rate=X.RATE_LANES, cap=X.CAP_LANES, digest=X.DIGEST_LANES, cell=38)],
            [B(f'<b>Rate</b> (SHA3-256): the first {len(X.RATE_LANES)} lanes, A[0,0] to A[1,3]: '
               f'{len(X.RATE_LANES)} × 64 = 1088 bits. Message blocks are XORed in here.'),
             B(f'<b>Capacity</b>: the last {len(X.CAP_LANES)} lanes, {len(X.CAP_LANES)} × 64 = 512 bits. '
               'Never written or read directly.'),
             B(f'<b>Digest</b>: read from the first {len(X.DIGEST_LANES)} lanes, A[0,0] to A[3,0]: '
               f'{len(X.DIGEST_LANES)} × 64 = 256 bits.')], .42)],
        section='SHA-3', mode='SHA-3',
        take='For SHA3-256: 17 rate lanes, 8 capacity lanes; the digest is the first 4 lanes.', minutes=1,
        notes='Lane order counts across each row, then down. For "abc", the padding byte 06 lands in lane A[0,0] and '
              'the final 80 in A[1,3], the last rate lane. The permutation is what mixes the 8 capacity lanes with '
              'the rest; nothing outside the permutation touches them.'),
    s('KECCAK-p is a permutation, not a bit shuffle', [
        P('Mathematically, KECCAK-p is a bijection: each 1600-bit input state maps to one unique 1600-bit output '
          'state, and vice versa.'),
        T(['', 'What it does'], [
            ['Classical transposition', 'Reorders symbols; the symbol values themselves do not change'],
            ['DES IP, FP and P', 'Fixed bit wiring: every output bit is copied from one input bit'],
            ['KECCAK-p[1600,24]', 'A 24-round bijection on complete 1600-bit states. XOR, rotations, lane moves, the '
                                  'nonlinear χ and constants mix the state']], [260, 596]),
        P('KECCAK-p is invertible. The SHA-3 hash function is not: it maps messages of arbitrary length to a '
          'fixed-length digest, and exposes only d bits of the final state.')],
        section='SHA-3', mode='SHA-3',
        take='“Permutation” here means an invertible mixing function, not a rearrangement.', minutes=1.5,
        notes='Students meet the word permutation for the transposition ciphers of Lecture 01 and the DES '
              'permutations of Lecture 02; this slide separates the two meanings.'),
    s('One round: θ, ρ, π, χ, ι', [
        D('flow', items=[('θ  Theta', 'mix column\nparities'), ('ρ  Rho', 'rotate\neach lane'),
                         ('π  Pi', 'move lanes'), ('χ  Chi', 'nonlinear\nrow mixing'), ('ι  Iota', 'add a round\nconstant')],
          accent=(3,), h=86),
        B('KECCAK-p[1600,24] repeats this five-step round 24 times.'),
        B('Each round step is invertible, so the 24 rounds compose to one invertible 1600-bit permutation.'),
        B('Each step acts on whole 64-bit lanes, so on all 64 values of z at once; ρ (and the 1-bit rotation in θ) '
          'is what moves bits along z.')],
        section='SHA-3', mode='SHA-3',
        take='Five simple steps, 24 rounds.', minutes=0.5,
        notes='Follow the five operations in order. Ask students to distinguish rotating bits from moving whole lanes.'),
    s('θ (theta): mix column parities', [
        Two([C('THREE STEPS, FOR x = 0, …, 4',
               '1. C[x] = A[x,0] ⊕ A[x,1] ⊕ A[x,2] ⊕ A[x,3] ⊕ A[x,4]\n'
               '2. D[x] = C[x−1] ⊕ ROTL₁(C[x+1])\n'
               '3. A′[x,y] = A[x,y] ⊕ D[x]', 15),
             C('EXAMPLE x = 2, WITH TOY 8-BIT LANES',
               f'C[1]          = {X.THETA_C1:08b}\n'
               f'C[3]          = {X.THETA_C3:08b}\n'
               f'ROTL₁(C[3])   = {X.THETA_ROT:08b}\n'
               f'D[2]          = {X.THETA_D2:08b}', 15)],
            [D('columns', x=2, x0=6)], .7),
        P('D[2] is XORed into all five lanes of column 2. Real lanes have 64 bits; the rule is the same.')],
        section='SHA-3', mode='SHA-3',
        take='Effect: every lane is influenced by the parities of two neighbouring columns.', minutes=1.5,
        notes='C[x] is the parity of column x, lane by lane. The 8-bit lanes are only to keep the numbers short.'),
    s('ρ (rho): rotate each 64-bit lane', [
        M(r"A'[x,y]=\mathrm{ROTL}_{r(x,y)}\bigl(A[x,y]\bigr)"),
        Two([T(['y \\ x', '0', '1', '2', '3', '4'], [[str(y)] + [str(v) for v in X.RHO_TABLE[y]] for y in range(5)],
               [80, 60, 60, 60, 60, 60], hi=((1, 2),))],
            [D('keccak_state', lane=(1, 0), cell=22),
             C('EXAMPLE: LANE A[1,0] ROTATES BY 1 BIT',
               f'A[1,0]          = {hx(X.RHO_LANE_IN, 16)}\nROTL₁(A[1,0])   = {hx(X.RHO_LANE_OUT, 16)}', 15)], .45)],
        section='SHA-3', mode='SHA-3',
        take='The highlighted entry gives the rotation for A[1,0]. Its bits rotate within the lane.', minutes=1,
        notes='The table is indexed by row y and column x. The leading bit 8 = 1000 wraps round to bit 0, so 8…01 '
              'becomes 0…03.'),
    s('π (pi): move lanes to new positions', [
        M(r'B\bigl[y,\,(2x+3y)\bmod 5\bigr]=A[x,y]'),
        D('pi_move', src=(1, 2), dst=X.PI_EXAMPLE),
        P('A[1,2] moves to B[2,3] because (2 × 1 + 3 × 2) mod 5 = 3.')],
        section='SHA-3', mode='SHA-3',
        take='π moves whole lanes; it does not change their contents.', minutes=1,
        notes='ρ moves bits within a lane; π moves lanes within the state. Together they spread the effect of θ.'),
    s('Exercise: follow one lane', [
        P('Use the ρ table and the π rule. Read row y first, then column x.'),
        B('By how many bits does ρ rotate the lane A[3,1]?'),
        B('Where does π then move it?'),
        Two([T(['y \\ x', '0', '1', '2', '3', '4'], [[str(y)] + [str(v) for v in X.RHO_TABLE[y]] for y in range(5)],
               [80, 60, 60, 60, 60, 60])],
            [M(r'B\bigl[y,\,(2x+3y)\bmod 5\bigr]=A[x,y]')], .45)],
        section='SHA-3', mode='SHA-3', take='Individual · 1 minute.', minutes=1,
        notes='Watch the table orientation: row y = 1, column x = 3.'),
    s('Solution: follow one lane', [
        C('LANE A[3,1]',
          f'ρ: row y = 1, column x = 3 of the table      → rotate left by {X.RHO[3][1]} bits\n'
          f'π: (y, (2x + 3y) mod 5) = (1, 9 mod 5) = (1, 4) → B[{X.PI_EXERCISE[0]},{X.PI_EXERCISE[1]}]', 17),
        D('pi_move', src=(3, 1), dst=X.PI_EXERCISE)],
        section='SHA-3', mode='SHA-3', take='Rotated by 55 bits, then moved to position [1, 4].', minutes=0.75,
        notes='A common slip is to read the table as row x, column y.'),
    s('χ (chi): the only nonlinear step', [
        M(r"A'[x,y]=A[x,y]\oplus\bigl((\neg A[x+1,y])\wedge A[x+2,y]\bigr)"),
        Two([D('keccak_state', row=0, cell=32, caption='Row y = 0')],
            [P('For each bit position, combine a bit with its two neighbours to the right. Wrap around at x = 4.'),
             C('ONE BIT POSITION ACROSS THE HIGHLIGHTED ROW',
               'x          0  1  2  3  4\n'
               f'a[x]       {"  ".join(str(b) for b in X.CHI_IN)}\n'
               f'a′[x]      {"  ".join(str(b) for b in X.CHI_OUT)}\n'
               'a′[0] = 1 ⊕ (¬0 ∧ 1) = 0', 17)], .32)],
        section='SHA-3', mode='SHA-3',
        take='χ = XOR with an AND of two neighbours: the source of nonlinearity in KECCAK-p.', minutes=1.5,
        notes='The 3-bit S-box of Lecture 05’s algebraic attack used this same rule on three bits. On five bits χ is '
              'invertible: all 32 rows give different outputs, which hash_examples.py checks.'),
    s('ι (iota): XOR a round constant', [
        Two([D('keccak_state', star=True, cell=32, x0=48)],
            [B('Only lane A[0,0] changes:'),
             M(r"A'[0,0]=A[0,0]\oplus RC_i"),
             B(f'RCᵢ is a fixed 64-bit constant for round i. For round 0, RC₀ = {hx(X.RC[0], 16)}.'),
             B('Injecting a round-dependent constant into A[0,0] breaks symmetries.')], .4)],
        section='SHA-3', mode='SHA-3',
        take='Without ι, every round would be the same function.', minutes=0.75,
        notes='The constant depends on the round index. Two pairs of rounds share a constant, so avoid '
              'claiming that all 24 values are unique.'),
    s('SHA3-256("abc") from start to finish', [
        M(r'\text{SHA3-256}(M)=\textsc{Keccak}[512]\bigl(M\,\|\,01,\ 256\bigr),\qquad r=1088,\ c=512,\ d=256'),
        D('flow', items=[('1  Suffix', 'N = M ∥ 01\n26 bits'), ('2  pad10*1', f'1, {X.SHA3_ROWS[0][1]} zeros, 1\n1088 bits'),
                         ('3  Absorb', 'one block P₀:\nS₁ = KECCAK-p(…)'), ('4  Output', 'first 256 bits\nof the rate')],
          accent=(3,), h=86),
        C('SHA3-256("abc")', spaced(X.DIGESTS['SHA3_256']), 17),
        P('Because 256 &lt; 1088, no additional squeezing permutation is required.')],
        section='SHA-3', mode='SHA-3',
        take='One block, one permutation call, 256 bits read out.', minutes=2,
        notes='The digest was computed both with hashlib and with the plain KECCAK-p implementation in the source, '
              'which follows the five steps exactly as on the slides.'),
    s('SHA-256 and SHA3-256 compared', [
        T(['Property', 'SHA-256', 'SHA3-256'], [
            ['Construction', 'Merkle–Damgård', 'Sponge'],
            ['Input per block', '512 bits', '1,088 bits (rate)'],
            ['Internal state', '256-bit chaining value', '1,600 bits, including 512 capacity bits'],
            ['Core operation', 'Compression function', 'Permutation'],
            ['Digest length', '256 bits', '256 bits'],
            ['Ideal collision / preimage strength', '128 bits / 256 bits', '128 bits / 256 bits'],
            ['Classical length extension', 'Yes', 'No']], [277, 235, 344]),
        P('With SHA-256, the digest and message length let you continue hashing after the padding. SHA3-256 reveals only 256 of its 1,600 state bits.')],
        section='SHA-3', mode='SHA-3', minutes=2,
        take='Equal digest lengths and generic security levels can come from very different constructions.',
        notes='Length extension means continuing from a digest to hash the padded message plus an extra suffix '
              'given the original length. SHA-256 exposes the needed state. SHA3-256 hides most of it. '
              'Neither digest alone authenticates a sender. Lecture 07 develops this distinction.'),
]

applications = [
    divider('05 / Applications', ['What changes when one bit flips?', 'Whose checksum can we trust?',
                                  'Which construction fits the task?'],
            'Start by identifying what the verifier needs to know.', 'APPLICATIONS',
            'Ask whether a matching hash alone proves who sent the file. Revisit the answer after the example.'),
    s('What hash functions are used for', [
        B('<b>Digital signatures.</b> A signature scheme can hash a long document before signing. Why would '
          'it be dangerous if someone could prepare two documents with the same digest?'),
        B('<b>Keys and random bits.</b> Cryptographic constructions use hashes to condition randomness or '
          'derive keys from a secret. Hashing alone cannot create entropy.'),
        B('<b>File integrity.</b> Compare the hash of a download with a digest obtained from a trusted source. '
          'What would a mismatch tell you?')],
        section='APPLICATIONS', mode='Uses', minutes=1.5,
        take='A signature can authenticate a document. A plain digest by itself cannot identify its author.',
        notes='For a signature over a digest, a colliding pair could allow substitution after signing. '
              'For a fixed published file, finding a replacement with the same digest is a second-preimage task. '
              'Random-bit generation also needs a sufficiently unpredictable seed.'),
    s('The avalanche effect in SHA-256', [
        P('Changing 6 to 7 flips one input bit. Each square shows one SHA-256 digest bit.'),
        D('avalanche')],
        section='APPLICATIONS', mode='Uses', minutes=1.5,
        take='About half the bits changed in this example. Other one-bit edits can give different counts.',
        notes='The ASCII bytes 36 and 37 in hexadecimal differ at the low bit. Read each grid left to right, '
              'top to bottom, starting with the most significant bit of the first byte. XOR the two grids '
              'to obtain the third. One example illustrates diffusion but cannot establish collision resistance.'),
    s('Can you trust a file checksum?', [
        P('A publisher signs a list of file digests. You verify the signature with a trusted public key. '
          'Each file here contains just the text shown, with no trailing newline.'),
        C('TRUSTED SHA-256 DIGEST FOR "' + X.CHECK_A + '"', spaced(X.CHECK_DIGESTS[0]), 16),
        C('DOWNLOADED FILE CONTAINING "' + X.CHECK_B + '"', spaced(X.CHECK_DIGESTS[1]), 16),
        P('<b>What if someone replaces both the file and its unsigned checksum?</b>')],
        section='APPLICATIONS', mode='Uses', minutes=2,
        take='A mismatch proves the bytes differ. A match with a trusted digest gives strong evidence of integrity.',
        notes='The digests differ, so reject this download. A mismatch does not establish why the file changed. '
              'If both an unsigned list and the file can be replaced, the replacement can pass the comparison. '
              'A verified signature binds the list to the publisher.'),
    s('Which construction fits the task?', [
        T(['Task', 'One suitable choice', 'What matters'], [
            ['Verify a download', 'SHA-256 or SHA3-256', 'A trusted reference digest'],
            ['Authenticate a message', 'HMAC-SHA-256', 'A secret shared by sender and verifier'],
            ['Store a password verifier', 'Argon2id', 'A unique salt and tuned memory and time costs'],
            ['Sign a document', 'Ed25519', 'A private signing key and a trusted public key'],
            ['Derive keys from a secret', 'HKDF-SHA-256', 'A strong secret and a label for each use']],
          [243, 218, 395]),
        P('<b>Why is a single SHA-256 hash a poor way to store a password?</b>')],
        section='APPLICATIONS', mode='Uses', minutes=2.5,
        take='Password hashing should make each guess expensive. Argon2id uses both memory and computation.',
        notes='Ordinary hashes are fast and human passwords are often predictable. Argon2id raises the cost '
              'of each guess. A unique random salt prevents reuse of the same computations across accounts. '
              'HKDF assumes suitable secret input. For signatures, use the standard scheme as specified.'),
    s('Five questions about hash functions', [
        P('<b>1.</b> Why must collisions exist even for a secure hash function?', size=20),
        P('<b>2.</b> Why does SHA-256 offer about 128 bits of collision security?', size=20),
        P('<b>3.</b> Why can two different messages become identical after zero padding?', size=20),
        P('<b>4.</b> How can SHA-3 be one-way if its permutation is invertible?', size=20),
        P('<b>5.</b> Can a hash alone authenticate a message? What else would you need?', size=20)],
        section='SUMMARY', minutes=5,
        take='Next in Lecture 07, we will use a shared secret to authenticate messages.',
        notes='Give pairs a minute to choose a question. Take brief answers and leave time for questions. '
              'Use the answer key in this guide. End with the unsigned checksum and ask what a shared key changes.'),
]

# ------------------------------------------------------------------ pacing
PART1 = [cover] + intro + properties + md + compression
PART2 = sha2 + sha3 + applications


def add_part(items, label, minutes, start):
    """Add a teaching part. Its length is the sum of its slide timings, within 3 minutes of the target."""
    first = len(slides) + 1; items = deepcopy(items)
    raw = sum(x['minutes'] for x in items)
    assert abs(raw - minutes) <= 3, (label, raw, minutes)
    minutes = raw
    slides.extend(items)
    SESSION_PLAN.append(dict(kind='teaching', start=start, minutes=minutes, label=label, slides=[first, len(slides)],
                             raw_minutes=raw))


def add_break(start, nxt):
    n = len(slides) + 1
    slides.append(slide('Break / 10 minutes', [P(nxt)], section='BREAK', kind='divider',
                        take='The lecture continues after the break.', minutes=10, notes='Ten-minute break.'))
    SESSION_PLAN.append(dict(kind='break', start=start, minutes=10, label='Break', slides=[n, n]))


add_part(PART1, 'What a hash function is, its security properties, and how it is built', 60, '0:00')
add_break('1:00', 'Next: MD5, SHA-1 and SHA-2, then SHA-3 and the sponge construction.')
add_part(PART2, 'MD5, SHA-1, SHA-2, SHA-3 and applications', 60, '1:10')
MAIN_COUNT = len(slides)


def _fill_refs(obj):
    """Replace ⟦slide title⟧ in slide text with that slide's number, so references survive renumbering."""
    if isinstance(obj, str):
        while '⟦' in obj:
            a = obj.index('⟦'); b = obj.index('⟧', a)
            title = obj[a + 1:b]
            obj = obj[:a] + str([x['title'] for x in slides].index(title) + 1) + obj[b + 1:]
        return obj
    if isinstance(obj, tuple):
        return tuple(_fill_refs(x) for x in obj)
    if isinstance(obj, list):
        return [_fill_refs(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _fill_refs(v) for k, v in obj.items()}
    return obj


slides[:] = [_fill_refs(x) for x in slides]

missing_notes = [x['title'] for x in slides if not x['notes']]
assert not missing_notes, missing_notes

# ============================================================== APPENDIX
appendix = [
    slide('SHA-512 in detail', [
        P('SHA-512 has the structure of SHA-256 with 64-bit words, additions modulo 2⁶⁴, 1024-bit blocks, 80 steps '
          'and different rotation amounts:'),
        M(r'W_t=\begin{cases}M_t, & 0\le t\le 15\\[2pt] \sigma_1(W_{t-2})+W_{t-7}+\sigma_0(W_{t-15})+W_{t-16}, & '
          r'16\le t\le 79\end{cases}'),
        C('THE FUNCTIONS OF SHA-512',
          'σ₀(x) = ROTR¹(x)  ⊕ ROTR⁸(x)  ⊕ SHR⁷(x)       σ₁(x) = ROTR¹⁹(x) ⊕ ROTR⁶¹(x) ⊕ SHR⁶(x)\n'
          'Σ₀(x) = ROTR²⁸(x) ⊕ ROTR³⁴(x) ⊕ ROTR³⁹(x)    Σ₁(x) = ROTR¹⁴(x) ⊕ ROTR¹⁸(x) ⊕ ROTR⁴¹(x)\n'
          'Ch and Maj as in SHA-256; the step function is the same, with a 64-bit round constant Kₜ', 15)],
        section='APPENDIX', minutes=0,
        notes='From pages 32 to 35 of the reference.'),
    slide('Test values: the digests of "abc"', [
        T(['Function', 'Digest of "abc" (hexadecimal)'], [
            ['MD5', spaced(X.DIGESTS['MD5'])], ['SHA-1', spaced(X.DIGESTS['SHA1'])],
            ['SHA-256', spaced(X.DIGESTS['SHA256'])],
            ['SHA-512', spaced(X.DIGESTS['SHA512'][:64]) + '<br/>' + spaced(X.DIGESTS['SHA512'][64:])],
            ['SHA3-256', spaced(X.DIGESTS['SHA3_256'])]], [150, 706], mono=(1,)),
        P('Use these values to check an implementation. "abc" is the three bytes 61 62 63.')],
        section='APPENDIX', minutes=0,
        notes='Computed with Python’s hashlib; SHA-1, SHA-256 and SHA3-256 also with the plain implementations in '
              'hash_examples.py.'),
    slide('SHA-1 register updates', [
        SHA1_REGISTERS,
        P('Trace the copies from a to b, c to d and d to e. Which two words need more work?'),
        B('The new c is a rotation of the old b. The new a receives the computed word T.'),
        B('Where does the old e enter the calculation?')],
        section='APPENDIX', minutes=0,
        notes='Pause on the arrows, then reveal the equations on the following page.'),
    slide('SHA-1 step equations', [
        SHA1_REGISTERS,
        Two([C('ONE STEP, t = 0, 1, …, 79',
               'T = ROTL⁵(a) + fₜ(b, c, d) + e + Kₜ + Wₜ\n'
               'e = d,  d = c,  c = ROTL³⁰(b)\n'
               'b = a,  a = T', 16)],
            [T(['Steps t', 'fₜ(x, y, z)'], [
                ['0–19', 'Ch = (x ∧ y) ⊕ (¬x ∧ z)'], ['20–39', 'Parity = x ⊕ y ⊕ z'],
                ['40–59', 'Maj = (x ∧ y) ⊕ (x ∧ z) ⊕ (y ∧ z)'], ['60–79', 'Parity = x ⊕ y ⊕ z']], [100, 300])], .5)],
        section='APPENDIX',
        take='(a₀, b₀, c₀, d₀, e₀) = Hᵢ₋₁; all additions are modulo 2³²; Kₜ is one of four fixed constants.',
        minutes=0,
        notes='Kₜ is chosen from four fixed 32-bit constants according to t, one for each group of 20 steps. After 80 '
              'steps the result is added word by word to Hᵢ₋₁: the Davies–Meyer feed-forward.'),
]
for i, x in enumerate(appendix, 1):
    x['title'] = f'A{i} / ' + x['title']
    slides.append(x)

assert abs(sum(x["minutes"] for x in slides[:MAIN_COUNT]) - sum(r["minutes"] for r in SESSION_PLAN)) < 1e-6
