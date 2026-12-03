"""Lecture 04 slide content: block-cipher modes of operation.

Scope follows the supplied reference deck (MH4311 Lecture 7, Block Cipher Modes of
Operation, Wu Hongjun) and adds no topics beyond it. Every number is taken from
modes_examples.py, which computes and checks it.
"""
from copy import deepcopy
from deck_schema import slide, P, B, C, M, T, Two, D, Space
import modes_examples as X
from modes_examples import h, E, D as Dk
from crypto_examples import TOY_SBOX

ROOT = X.ROOT
p, iv, nonce = X.MESSAGE, X.IV, X.NONCE


def hx(v): return [h(x) for x in v]


def bits(x, n=16):
    s = f'{x:0{n}b}'; return ' '.join(s[i:i + 4] for i in range(0, n, 4))


def aligned(rows, gap=4):
    """Two-column code text: pad labels so every value starts in the same column."""
    rows = [(label.replace('∥', '||'), value) for label, value in rows]   # drawn as || in the mono font
    width = max(len(label) for label, _ in rows) + gap
    return '\n'.join(label.ljust(width) + value for label, value in rows)


PH = hx(p)
ECB, CBC, CFB, OFB, CTR = hx(X.ECB_C), hx(X.CBC_C), hx(X.CFB_C), hx(X.OFB_C), hx(X.CTR_C)
COVER_CHAIN = [h(iv)] + CBC
CBC_X = [h(r['x']) for r in X.CBC_ROWS]
CFB_O = [h(r['o']) for r in X.CFB_ROWS]
OFB_O = [h(r['o']) for r in X.OFB_ROWS]
CTR_T = [h(r['t']) for r in X.CTR_ROWS]
CTR_O = [h(r['o']) for r in X.CTR_ROWS]
D_C2 = Dk(X.CBC_C[1])
PRED = X.PRED_TESTS
P_CFB2 = X.text_blocks(X.CFB_REUSE_TEXT); P_CFB_PREFIX = X.text_blocks(X.CFB_PREFIX_TEXT); P_STREAM2 = X.text_blocks(X.STREAM_REUSE_TEXT)
ECTS, BCTS = X.ECB_CTS, X.CBC_CTS
A_DEC = Dk(BCTS['y'])

slides, SESSION_PLAN = [], []

# ============================================================== PART 1
cover = slide('Block cipher modes of operation', section='LECTURE 04', kind='cover', minutes=1,
              notes='Lectures 02 and 03 encrypted exactly one block. Today: long messages and many messages under one key.')

intro = [
    slide('Today: from one block to whole messages', [
        T(['Part', 'Material'], [
            ['1', 'Why modes are needed · ECB and its weakness · CBC and the rules for its IV'],
            ['', 'CFB: a second way to feed back the ciphertext'],
            ['Break', '15 minutes'],
            ['2', 'OFB and CTR · comparing the five modes'],
            ['', 'A final partial block: bit padding, PKCS#7 padding, ciphertext stealing']], [120, 736]),
        P('For each mode we write the equations, follow one worked example, and ask what goes wrong when the '
          '<b>initialization vector (IV)</b> is reused or predictable.')],
        section='FROM BLOCKS TO MESSAGES', take='The block cipher stays the same all evening; only the way we use it changes.',
        minutes=2),
    slide('A block cipher encrypts one fixed-size block', [
        T(['Block cipher', 'Block size'], [['DES', '64 bits'], ['AES', '128 bits']], [300, 556]),
        P('In Lectures 02 and 03 we encrypted exactly one block. Two practical questions remain:'),
        B('How can a <b>long message</b> be encrypted?'),
        B('How can <b>multiple messages</b> be encrypted securely under one key?')],
        section='FROM BLOCKS TO MESSAGES', take='Therefore, a block cipher must be used in a mode of operation.', minutes=3),
    slide('Five confidentiality modes', [
        P('NIST Special Publication 800-38A (2001) specifies five confidentiality modes:'),
        T(['Abbreviation', 'Mode', 'Today'], [
            ['ECB', 'Electronic Codebook', 'Part 1'], ['CBC', 'Cipher Block Chaining', 'Part 1'],
            ['CFB', 'Cipher Feedback', 'Part 1'], ['OFB', 'Output Feedback', 'Part 2'],
            ['CTR', 'Counter', 'Part 2']], [180, 476, 200], mono=(0,)),
        P('The strip at the top right of each slide shows which mode we are studying.')],
        section='FROM BLOCKS TO MESSAGES', take='All five modes use the same block cipher Eₖ with the same key K.', minutes=2),
    slide('Our running example', [
        Two([P('<b>Eₖ is the Lecture 02 toy cipher:</b> 16-bit blocks, four fixed round keys. '
               f'You traced Eₖ(1234) = {h(X.TOY_CIPHERTEXT)} by hand.'),
             P('Today Eₖ is a black box: each value Eₖ(x) is given on the slide, as a lookup. '
               'The appendix lists every lookup.')],
            [T(['Character', 'ASCII (hex)'], [['N', '4E'], ['O', '4F'], ['G', '47']], [190, 210], mono=(1,))],
            .52),
        C('MESSAGE  “NONOGO”  ·  TWO ASCII CHARACTERS PER 16-BIT BLOCK',
          f'P₁ = {PH[0]}   P₂ = {PH[1]}   P₃ = {PH[2]}\nIV = {h(iv)}        CTR nonce = {h(nonce, 2)}')],
        section='FROM BLOCKS TO MESSAGES', take='P₁ = P₂ on purpose: watch what each mode does with a repeated block.', minutes=3,
        notes='Choose a short message with a repeated block so that the ECB weakness is visible immediately.'),
]

ecb = [
    slide('01 / Electronic Codebook (ECB)', [
        P('A message is divided into many plaintext blocks.'),
        P('Each plaintext block is encrypted independently.')],
        section='ECB', kind='divider', take='The simplest mode: no IV and no chaining.', minutes=.5),
    slide('ECB: encrypt every block independently', [
        D('chain', mode='ecb_enc'),
        M(r'C_i = E_K(P_i), \qquad P_i = D_K(C_i)')],
        section='ECB', mode='ECB', take='Decryption applies Dₖ to each ciphertext block in the same way.', minutes=3),
    slide('ECB example: encrypt “NO NO GO”', [
        T(['Block', 'Plaintext Pᵢ', 'Lookup Eₖ(Pᵢ)', 'Ciphertext Cᵢ'],
          [[str(i + 1), f'{PH[i]}  “{X.MESSAGE_TEXT[2*i:2*i+2]}”', f'Eₖ({PH[i]}) = {ECB[i]}', ECB[i]] for i in range(3)],
          [120, 250, 286, 200], mono=(3,), hi=((1, 3), (2, 3))),
        P(f'P₁ and P₂ are both “NO”, so C₁ and C₂ are both {ECB[0]}. An observer learns that the first two blocks '
          'are equal without knowing the key.')],
        section='ECB', mode='ECB', take='Same plaintext block + same key ⇒ always the same ciphertext block.', minutes=3),
    slide('Weakness of ECB mode', [
        Two([P('The same plaintext block with the same key always gives the same ciphertext block.'),
             P('If this property is undesirable in an application, <b>ECB mode should not be used</b>.'),
             P('Identical plaintext blocks are more likely in highly redundant data:'),
             B('uncompressed image files'),
             B('ASCII-encoded English text: each character is one byte')],
            [T(['Text', 'ASCII bytes'], [['space', '20'], ['A', '41'], ['E', '45'], ['N  O', '4E 4F'],
                                          ['T', '54'], ['.', '2E']], [150, 230], mono=(1,))], .56)],
        section='ECB', mode='ECB', take='One AES block holds 16 ASCII characters; one toy block holds two.', minutes=3),
    slide('An uncompressed image under ECB', [
        D('images', items=[(str(ROOT / 'assets/ecb_plain.png'), 'Plaintext image'),
                           (str(ROOT / 'assets/ecb_ecb.png'), 'AES-128 in ECB mode'),
                           (str(ROOT / 'assets/ecb_cbc.png'), 'AES-128 in CBC mode')], size=250),
        P('Every flat colour region repeats one plaintext block, so ECB repeats one ciphertext block there. '
          'CBC, the next mode, hides the outline.')],
        section='ECB', mode='ECB', take='The encrypted pixels are random-looking, yet the shape survives ECB encryption.', minutes=3,
        notes='The picture is generated by build_lecture.py: 3 bytes per pixel, 5,184 AES-128 blocks, key 00 01 … 0F.'),
]

cbc = [
    slide('02 / Cipher Block Chaining (CBC)', [
        P('Each plaintext block is XORed with the previous ciphertext block before it is encrypted.'),
        P('The first block is XORed with an initialization vector (IV).')],
        section='CBC', kind='divider', take='Chaining makes each ciphertext block depend on all earlier plaintext.', minutes=.5),
    slide('CBC encryption', [
        D('chain', mode='cbc_enc'),
        M(r'C_0 = IV, \qquad C_i = E_K(P_i \oplus C_{i-1})')],
        section='CBC', mode='CBC', take='Each ciphertext block is fed into the XOR of the next block.', minutes=3),
    slide('CBC decryption', [
        D('chain', mode='cbc_dec'),
        M(r'C_0 = IV, \qquad P_i = D_K(C_i) \oplus C_{i-1}')],
        section='CBC', mode='CBC', take='Decrypt, then XOR with the previous ciphertext block (the IV for block 1).', minutes=2.5),
    slide('The initialization vector (IV)', [
        T(['Requirement', 'Detail'], [
            ['Size', 'In CBC mode the IV is one block of bits.'],
            ['Not secret', 'It may be transmitted or stored together with the ciphertext.'],
            ['Different', 'Use a different IV for each message encrypted under the same key. '
                          '(Using the same IV under different keys is secure.)'],
            ['Unpredictable', 'For any given plaintext, an attacker should not be able to predict the IV before it '
                              'is generated. This prevents a chosen-plaintext attack.'],
            ['Nonce', 'An IV may be called a nonce: a value used only once under a given key.']], [190, 666])],
        section='CBC', mode='CBC', take='CBC needs an IV that is fresh for every message and unpredictable.', minutes=4),
    slide('CBC example: encrypt “NO NO GO”', [
        C('BLOCK 1 · P₁ XOR IV', f'P₁        {PH[0]}   {bits(p[0])}\nIV        {h(iv)}   {bits(iv)}\n'
                                 f'P₁ ⊕ IV   {CBC_X[0]}   {bits(X.CBC_ROWS[0]["x"])}', 17),
        T(['i', 'Pᵢ', 'Cᵢ₋₁', 'Pᵢ ⊕ Cᵢ₋₁', 'Cᵢ = Eₖ(…)'],
          [[str(i + 1), PH[i], h(r['prev']), CBC_X[i], CBC[i]] for i, r in enumerate(X.CBC_ROWS)],
          [70, 170, 200, 210, 206], mono=(1, 2, 3, 4), hi=((1, 4), (2, 4)))],
        section='CBC', mode='CBC', take=f'P₁ = P₂, but C₁ = {CBC[0]} and C₂ = {CBC[1]}: the repetition is hidden.', minutes=3),
    slide('Exercise: decrypt block 2', [
        P('Individual calculation · 3 minutes'),
        C('GIVEN', f'C₁ = {CBC[0]}     C₂ = {CBC[1]}\nDₖ(C₂) = {h(D_C2)}', 20),
        P('1. Which formula recovers P₂?'),
        P('2. Compute P₂ in hexadecimal and read it as two ASCII characters.'),
        P('3. Which ciphertext blocks did you need? Could block 3 be decrypted at the same time?')],
        section='CBC', mode='CBC', take='Use the decryption diagram from two slides ago.', minutes=3),
    slide('Solution: decrypt block 2', [
        M(r'P_2 = D_K(C_2) \oplus C_1'),
        C('XOR', f'Dₖ(C₂)  {h(D_C2)}   {bits(D_C2)}\nC₁      {CBC[0]}   {bits(X.CBC_C[0])}\n'
                 f'P₂      {PH[1]}   {bits(p[1])}   = “NO”', 17),
        P('Only C₁ and C₂ are needed. Every Pᵢ needs only Cᵢ and Cᵢ₋₁, which the receiver already has, '
          'so CBC decryption can process all blocks in parallel.')],
        section='CBC', mode='CBC', take='CBC encryption is serial; CBC decryption is parallel.', minutes=2),
    slide('The security of CBC mode', [
        B('With a fresh, unpredictable IV, identical plaintext blocks at different positions generally produce '
          'different ciphertext blocks.'),
        B('CBC has historically been widely used.'),
        B('However, if the IV is <b>reused</b> under the same key, or if an attacker can <b>predict</b> the IV before '
          'choosing the plaintext, CBC mode may lose its intended semantic security.'),
        P('The next three slides show both failures with our example.')],
        section='CBC', mode='CBC', take='The IV rules are part of the security of CBC, not an optional detail.', minutes=2.5),
    slide('Reused IV in CBC: equal first blocks show', [
        P(f'Same key, same IV = {h(iv)}. Two messages begin with the same block “NO”.'),
        T(['Message', 'P₁', 'P₂', 'P₃', 'C₁', 'C₂', 'C₃'], [
            ['“NONOGO”'] + PH + CBC, ['“NOGOGO”'] + hx(X.text_blocks(X.CBC_REUSE_TEXT)) + hx(X.CBC_REUSE_C)],
          [150, 110, 110, 110, 125, 125, 126], mono=(1, 2, 3, 4, 5, 6), hi=((1, 4), (2, 4))),
        B('This leaks the equality of the first plaintext blocks.'),
        B('If the first plaintext block of one message is known and two messages have the same first ciphertext '
          'block, the attacker knows the first plaintext block of the other message.')],
        section='CBC', mode='CBC', take='Therefore, IV reuse must be avoided.', minutes=3.5),
    slide('Recall: the chosen-plaintext attack', [
        P('From Lecture 01: Eve knows the cipher algorithm, but not the key. In a <b>chosen-plaintext attack</b>, '
          'she can obtain the encryptions of messages she selects.'),
        D('cpa'),
        B('Eve chooses the inputs and reads the outputs. The sender, who holds K, does every encryption.'),
        B('Example: Eve uses the same voting server as the victim. The server encrypts every message under one key K.')],
        section='CBC', mode='CBC', take='Eve never learns K, yet she can see how K encrypts any block she picks.', minutes=2),
    slide('Predictable IV: the attacker controls P₁ ⊕ IV', [
        P('If the IV is known before the attacker chooses P₁, the attacker controls the value P₁ ⊕ IV.'),
        B('The attacker observes C₁ = Eₖ(P₁ ⊕ IV) and wants to test whether the unknown P₁ equals a guess G.'),
        B('The attacker predicts the next IV, IV′, chooses the next first block P₁′, and has the sender encrypt it '
          'under the same key K:'),
        M(r"P_1' = G \oplus IV \oplus IV', \qquad C_1' = E_K(P_1' \oplus IV') = E_K(G \oplus IV)"),
        B("The attacker observes C₁′. If C₁′ = C₁, then P₁ = G, and K was never revealed.")],
        section='CBC', mode='CBC', take='This is a chosen-plaintext attack. Therefore, the CBC IV must be unpredictable.', minutes=4),
    slide('Predictable IV: test two guesses', [
        P(f'Observed: C₁ = {h(X.PRED_C1)} with IV = {h(iv)}. The sender increments the IV for every message, so '
          f'the next IVs are {h(PRED[0]["iv"])}, then {h(PRED[1]["iv"])}. The hidden first block is a vote: “GO” or “NO”.'),
        T(['Test', 'Guess G', 'Next IV', 'Chosen G ⊕ IV ⊕ next IV', 'Returned', 'Equals C₁?'],
          [[str(k), f'{t["guess"]}  {h(t["g"])}', h(t['iv']), h(t['chosen']), h(t['c']), 'Yes ⇒ P₁ = G' if t['match'] else 'No']
           for k, t in enumerate(PRED, 1)], [70, 140, 120, 250, 120, 156], mono=(2, 3, 4), hi=((2, 4), (2, 5))),
        C('TEST 2 · G = “NO” · NEXT IV = IV″',
          f'Attacker: P₁″ = G ⊕ IV ⊕ IV″ = {h(PRED[1]["g"])} ⊕ {h(iv)} ⊕ {h(PRED[1]["iv"])} = {h(PRED[1]["chosen"])}\n'
          f'CBC:      P₁″ ⊕ IV″ = {h(PRED[1]["chosen"])} ⊕ {h(PRED[1]["iv"])} = {h(PRED[1]["inp"])}'
          f'   (= G ⊕ IV, the victim’s input)\n'
          f'          C₁″ = Eₖ({h(PRED[1]["inp"])}) = {h(PRED[1]["c"])} = C₁', 18)],
        section='CBC', mode='CBC',
        take='The attacker never learns K: the sender encrypts each chosen block, re-targeted to the next IV.', minutes=4),
    slide('Predictable IV: any block can be tested', [
        P('The attacker’s chosen block is always the first block of a new message: only its IV can be predicted. '
          'The target can be any victim block i, encrypted as Eₖ(Pᵢ&nbsp;⊕&nbsp;Cᵢ₋₁), with Cᵢ₋₁ public.'),
        P('<b>Notation:</b> primed = attacker’s new message; unprimed (Pᵢ, Cᵢ) = victim’s message.'),
        M(r"P_1' = G \oplus C_{i-1} \oplus IV' \;\Rightarrow\; P_1' \oplus IV' = G \oplus C_{i-1}, \qquad "
          r"C_1' = E_K(G \oplus C_{i-1})"),
        B('If C₁′ = Cᵢ, then Pᵢ = G. The first-block attack is the case i = 1, with C₀ = IV.'),
        C(f'VICTIM’S TARGET P₂ · ATTACKER’S BLOCK P₁′ · G = “NO” · NEXT IV, IV′ = {h(X.PRED_ANY_IV)} (AFTER THE TWO TESTS)',
          f'Attacker: P₁′ = G ⊕ C₁ ⊕ IV′ = {h(X.PRED_ANY_G)} ⊕ {CBC[0]} ⊕ {h(X.PRED_ANY_IV)} = {h(X.PRED_ANY_CHOSEN)}\n'
          f'CBC:      P₁′ ⊕ IV′ = {h(X.PRED_ANY_CHOSEN)} ⊕ {h(X.PRED_ANY_IV)} = {h(X.PRED_ANY_INP)}   (= G ⊕ C₁)\n'
          f'          C₁′ = Eₖ({h(X.PRED_ANY_INP)}) = {h(X.PRED_ANY_C)} = C₂  ⇒  P₂ = “NO”', 18)],
        section='CBC', mode='CBC',
        take='Any block can be tested, so every CBC message needs an unpredictable IV.', minutes=3),
]

cfb = [
    slide('03 / Cipher Feedback (CFB)', [
        P('The previous ciphertext block is encrypted, and the result is XORed with the plaintext.'),
        P('We study the full-block CFB mode.')],
        section='CFB', kind='divider', take='CFB, like CBC, feeds each ciphertext block into the next step.', minutes=.5),
    slide('Full-block CFB encryption', [
        D('chain', mode='cfb_enc'),
        M(r'C_0 = IV, \qquad C_i = E_K(C_{i-1}) \oplus P_i')],
        section='CFB', mode='CFB', take='The plaintext never enters the block cipher; it is XORed with Eₖ’s output.', minutes=3),
    slide('CFB decryption also uses Eₖ', [
        D('chain', mode='cfb_dec'),
        M(r'P_i = E_K(C_{i-1}) \oplus C_i')],
        section='CFB', mode='CFB', take='Both directions use the block cipher’s encryption function Eₖ.', minutes=2),
    slide('CFB example: encrypt “NO NO GO”', [
        T(['i', 'Input Cᵢ₋₁', 'Eₖ(Cᵢ₋₁)', 'Pᵢ', 'Cᵢ'],
          [[str(i + 1), h(r['inp']), h(r['o']), h(r['p']), h(r['c'])] for i, r in enumerate(X.CFB_ROWS)],
          [70, 200, 200, 190, 196], mono=(1, 2, 3, 4), hi=((1, 4), (2, 4))),
        Two([C('BLOCK 1', f'Eₖ(IV)  {CFB_O[0]}\nP₁      {PH[0]}\nC₁      {CFB[0]}', 18)],
            [P('The output C₁ becomes the next input to Eₖ. As in CBC, the repeated “NO” gives different ciphertext '
               'blocks.')], .42)],
        section='CFB', mode='CFB', take='Encryption is serial: Eₖ(C₁) cannot be computed before C₁ exists.', minutes=2.5),
    slide('Compare CBC with CFB', [
        T(['', 'CBC', 'CFB'], [
            ['Feedback', 'Each ciphertext block is used as feedback in the encryption of the next block.', 'The same.'],
            ['Where the plaintext goes', 'XORed with feedback, then into Eₖ.', 'XORed with the output of Eₖ.'],
            ['Decryption uses', 'Dₖ', 'Eₖ'],
            ['Encryption / decryption', 'Serial / parallel', 'Serial / parallel']], [218, 392, 246]),
        D('cbc_cfb_mini')],
        section='CFB', mode='CFB', take='Similarity: ciphertext feedback. Difference: CFB XORs the plaintext with Eₖ’s output.', minutes=2),
    slide('Reused IV in CFB', [
        P('If the IV is reused under the same key, both messages start with the same mask Eₖ(IV):'),
        M(r"C_1 = E_K(IV) \oplus P_1, \quad C_1' = E_K(IV) \oplus P_1' \quad\Longrightarrow\quad C_1 \oplus C_1' = P_1 \oplus P_1'"),
        Two([C('DIFFERENT FIRST BLOCKS · “NONOGO”, “GONOGO”',
               f'C₁ ⊕ C₁′ = {CFB[0]} ⊕ {h(X.CFB_REUSE_C[0])} = {h(X.CFB_C[0] ^ X.CFB_REUSE_C[0])}\n'
               f'P₁ ⊕ P₁′ = {PH[0]} ⊕ {h(P_CFB2[0])} = {h(p[0] ^ P_CFB2[0])}', 17)],
            [C('SAME FIRST BLOCK · “NONOGO”, “NOGOGO”',
               f'C₁ = C₁′ = {CFB[0]}\n'
               f'C₂ ⊕ C₂′ = {CFB[1]} ⊕ {h(X.CFB_PREFIX_C[1])} = {h(X.CFB_C[1] ^ X.CFB_PREFIX_C[1])}\n'
               f'P₂ ⊕ P₂′ = {PH[1]} ⊕ {h(P_CFB_PREFIX[1])} = {h(p[1] ^ P_CFB_PREFIX[1])}', 17)]),
        P('<b>In general:</b> if two messages share their first j blocks, the leak extends to block j + 1, the first '
          'block where they differ (C₁ = C₁′ gives block 2 the same mask). After that, nothing more leaks.'),
        P('A known plaintext block reveals the matching leaked block of the other message.')],
        section='CFB', mode='CFB',
        take='IV reuse in CFB leaks the shared start and the first differing block; later blocks diverge.', minutes=3),
]

# ============================================================== PART 2
ofb = [
    slide('04 / Output Feedback (OFB)', [
        P('The block cipher output is fed back as the next input.'),
        P('The plaintext only meets the cipher output through XOR.')],
        section='OFB', kind='divider', take='We study the full-block OFB mode.', minutes=.5),
    slide('Full-block OFB', [
        D('chain', mode='ofb', iv_label='IV'),
        M(r'O_0 = IV, \qquad O_i = E_K(O_{i-1}), \qquad C_i = P_i \oplus O_i')],
        section='OFB', mode='OFB', take='Decryption is the same computation: Pᵢ = Cᵢ ⊕ Oᵢ, using Eₖ.', minutes=3),
    slide('OFB example: encrypt “NO NO GO”', [
        T(['i', 'Input Oᵢ₋₁', 'Oᵢ = Eₖ(Oᵢ₋₁)', 'Pᵢ', 'Cᵢ = Pᵢ ⊕ Oᵢ'],
          [[str(i + 1), h(r['inp']), h(r['o']), h(r['p']), h(r['c'])] for i, r in enumerate(X.OFB_ROWS)],
          [70, 200, 220, 170, 196], mono=(1, 2, 3, 4)),
        P(f'The sequence O₁, O₂, O₃ = {", ".join(OFB_O)} depends only on K and the IV, not on the plaintext.'),
        P(f'C₁ = {OFB[0]} matches CFB’s C₁: both compute Eₖ(IV) ⊕ P₁. The two modes differ from block 2.')],
        section='OFB', mode='OFB', take='The Oᵢ blocks can be computed before the message arrives.', minutes=3),
    slide('OFB vs CFB: what is fed back?', [
        T(['', 'CFB', 'OFB'], [
            ['Next input to Eₖ', 'The ciphertext block Cᵢ', 'The output block Oᵢ'],
            ['Depends on the plaintext?', 'Yes, through Cᵢ', 'No'],
            ['Block 1', 'C₁ = Eₖ(IV) ⊕ P₁', 'C₁ = Eₖ(IV) ⊕ P₁'],
            ['Block 2', 'C₂ = Eₖ(C₁) ⊕ P₂', 'C₂ = Eₖ(O₁) ⊕ P₂']], [250, 303, 303]),
        P('OFB generates its output blocks serially, but because they never involve the plaintext they are '
          '<b>precomputable</b>.')],
        section='OFB', mode='OFB', take='CFB feeds back ciphertext; OFB feeds back the block-cipher output.', minutes=2),
    slide('Reused IV in OFB', [
        P('Same key and same IV ⇒ the same O₁, O₂, O₃ mask every message. Suppose “NONOGO” is known:'),
        T(['i', 'Cᵢ (known msg)', 'Cᵢ′ (other msg)', 'Cᵢ ⊕ Cᵢ′ ⊕ Pᵢ', 'Recovered'],
          [[str(i + 1), OFB[i], h(X.OFB_REUSE_C[i]), h(X.OFB_C[i] ^ X.OFB_REUSE_C[i] ^ p[i]),
            f'“{X.STREAM_REUSE_TEXT[2*i:2*i+2]}”'] for i in range(3)],
          [70, 200, 210, 220, 156], mono=(1, 2, 3)),
        P('This is the Lecture 02 lesson: a pad segment must never be reused.')],
        section='OFB', mode='OFB',
        take='Knowing one plaintext recovers the corresponding portions of the other plaintexts.', minutes=2.5),
]

ctr = [
    slide('05 / Counter (CTR)', [
        P('Encrypt a counter block for each position, then XOR the result with the plaintext.'),
        P('No block depends on another block.')],
        section='CTR', kind='divider', take='Fully parallel and precomputable.', minutes=.5),
    slide('Counter (CTR) mode', [
        D('chain', mode='ctr'),
        M(r'C_i = P_i \oplus E_K(IV \,\|\, i), \qquad P_i = C_i \oplus E_K(IV \,\|\, i)')],
        section='CTR', mode='CTR', take='Decryption recomputes the same Eₖ outputs and XORs them with Cᵢ.', minutes=3),
    slide('One possible counter block format', [
        D('ctr_format'),
        B('<b>IV (nonce):</b> different for each message; it remains the same within a message.'),
        B('<b>Counter:</b> starts from 0 for every message and is incremented by 1 after each block, computed the '
          'same way for each message.')],
        section='CTR', mode='CTR', take='For AES-CTR the block-cipher input is a 64-bit IV (nonce) and a 64-bit counter.', minutes=3),
    slide('CTR example: encrypt “NO NO GO”', [
        T(['i', 'Counter block IV ∥ i', 'Eₖ(counter block)', 'Pᵢ', 'Cᵢ'],
          [[str(i + 1), h(r['t']), h(r['o']), h(r['p']), h(r['c'])] for i, r in enumerate(X.CTR_ROWS)],
          [70, 240, 220, 160, 166], mono=(1, 2, 3, 4)),
        P('The three encryptions are independent: they can run at the same time, and before the plaintext is known.')],
        section='CTR', mode='CTR', take='The repeated “NO” is hidden because each position uses a different counter block.', minutes=2.5),
    slide('For each message, the counter must not repeat', [
        P('A 64-bit counter has 2⁶⁴ values (0 to 2⁶⁴ − 1). One block more and a counter block would repeat, so an '
          'AES-CTR message must not exceed <b>2⁶⁴ blocks</b>. How long is that?'),
        T(['Step', 'Calculation', 'Rule (exponents)'], [
            ['1  Blocks → bytes', '2⁶⁴ blocks × 16 bytes = 2⁶⁴ × 2⁴ = 2⁶⁸ bytes', '16 bytes = 2⁴; multiply: add'],
            ['2  Bytes → terabytes', '2⁶⁸ ÷ 2⁴⁰ = 2²⁸ TB', '1 TB = 2⁴⁰ bytes; divide: subtract'],
            ['3  Read the number', '2²⁸ = 2⁸ × 2²⁰ = 256 × 2²⁰ ≈ 256 million TB', '2²⁰ = 1,048,576 ≈ one million']],
          [196, 380, 280]),
        P('No practical message comes close: safely assume a message is shorter than 2⁶⁴ blocks.'),
        P('Toy: an 8-bit counter allows at most 2⁸ = 256 blocks (512 bytes) per message.')],
        section='CTR', mode='CTR', take='The counter limit bounds the length of one message, not the number of messages.', minutes=2),
    slide('Reused IV in CTR', [
        P(f'If two messages use the same nonce {h(nonce, 2)} under the same key, they use the same counter blocks '
          f'{", ".join(CTR_T)}, and therefore the same Eₖ outputs.'),
        M(r"C_i \oplus C_i' = \bigl(P_i \oplus E_K(IV\|i)\bigr) \oplus \bigl(P_i' \oplus E_K(IV\|i)\bigr) = P_i \oplus P_i'"),
        P('As in OFB, knowing one plaintext allows the corresponding portions of the other plaintexts to be recovered.')],
        section='CTR', mode='CTR', take='IV reuse in CTR mode leaks information about the plaintexts.', minutes=2.5),
    slide('Exercise: recover the second message', [
        P('Pairs · 3 minutes. Both messages were encrypted in CTR mode with the same key and the same nonce.'),
        T(['', 'Block 1', 'Block 2', 'Block 3'], [
            ['Known plaintext P', *PH], ['Its ciphertext C', *CTR], ['Other ciphertext C′', *hx(X.CTR_REUSE_C)]],
          [270, 195, 195, 196], mono=(1, 2, 3)),
        P('1. Compute P′ block by block and read it as ASCII.'),
        P('2. Did you need the key, or any value of Eₖ?')],
        section='CTR', mode='CTR', take='Hint: XOR the two ciphertext blocks first.', minutes=3),
    slide('Solution: recover the second message', [
        T(['i', 'Cᵢ ⊕ Cᵢ′', '⊕ Pᵢ = Pᵢ′', 'ASCII'],
          [[str(i + 1), h(X.CTR_C[i] ^ X.CTR_REUSE_C[i]), h(P_STREAM2[i]), f'“{X.STREAM_REUSE_TEXT[2*i:2*i+2]}”']
           for i in range(3)], [80, 290, 290, 196], mono=(1, 2)),
        P(f'The second message is “{X.STREAM_REUSE_TEXT}”. Neither the key nor any lookup of Eₖ was used: '
          'the repeated counter blocks cancelled.')],
        section='CTR', mode='CTR', take='For the same key, all the IVs must be different, in every mode except ECB.', minutes=1.5),
    slide('Comparison of the five modes', [
        T(['Mode', 'IV under one key', 'Encryption', 'Decryption'], [
            ['ECB', 'No IV. Not strong.', 'Parallel', 'Parallel'],
            ['CBC', 'All IVs different; unpredictable', 'Serial', 'Parallel'],
            ['CFB', 'All IVs different', 'Serial', 'Parallel'],
            ['OFB', 'All IVs different', 'Keystream serial but precomputable', 'Same as encryption'],
            ['CTR', 'All IVs different', 'Fully parallel and precomputable', 'Same as encryption']],
          [110, 300, 260, 186], mono=(0,))],
        section='COMPARISON', take='CTR combines parallel computation with precomputation; ECB is the only mode without an IV.', minutes=3,
        notes='Ask students to justify each “serial” and “parallel” entry from the equations before revealing the table.'),
]

final = [
    slide('06 / The partial block problem', [
        P('A message length need not be a multiple of the block size.'),
        P('What happens to the last block?')],
        section='PARTIAL BLOCKS', kind='divider', take='Three answers: bit padding, byte padding, ciphertext stealing.', minutes=.5),
    slide('When the last block is not full', [
        D('partial'),
        P('If the message length is not a multiple of the block size, the last block is called a <b>partial block</b>.'),
        T(['Modes', 'Does the last block pass through the block cipher?', 'Partial-block problem?'], [
            ['CFB, OFB, CTR', 'No: the last block is only XORed with a block-cipher output.', 'No'],
            ['ECB, CBC', 'Yes: Eₖ needs a full block as input.', 'Yes']], [180, 476, 200], hi=((2, 2),))],
        section='PARTIAL BLOCKS', mode='Final block', take='Only ECB and CBC need a way to handle the final partial block.', minutes=3),
    slide('CTR: a final partial block needs no padding', [
        P(f'Suppose the message “NONOG” ends with one byte, 47. CTR uses only the leading byte of Eₖ(IV ∥ 2) = '
          f'{h(X.CTR_PARTIAL_O)}.'),
        C('LAST BLOCK · 8 BITS', aligned([('P₃ (partial)', '47'),
                                          (f'leading byte of {h(X.CTR_PARTIAL_O)}', h(X.CTR_PARTIAL_O >> 8, 2)),
                                          (f'C₃ = 47 ⊕ {h(X.CTR_PARTIAL_O >> 8, 2)}', h(X.CTR_PARTIAL_C, 2))]), 18),
        P('The ciphertext has the same length as the plaintext. CFB and OFB handle a partial block in the same way.')],
        section='PARTIAL BLOCKS', mode='Final block', take='The unused bits of the last Eₖ output are discarded.', minutes=2),
    slide('ECB and CBC: three ways to finish', [
        P('In ECB and CBC the last block passes through the block cipher. There are several ways to handle the final '
          'partial block in applications:'),
        T(['Technique', 'Idea', 'Ciphertext length'], [
            ['Bit padding', 'Append a 1 bit, then 0 bits', 'Rounded up to whole blocks'],
            ['Byte padding (PKCS#7, RFC 5652)', 'Append bytes that state the padding length', 'Rounded up to whole blocks'],
            ['Ciphertext stealing', 'Borrow bits from the previous ciphertext block', 'Equal to the plaintext length']],
          [290, 336, 230])],
        section='PADDING', mode='Final block', take='Padding always adds at least something; stealing adds nothing.', minutes=2),
    slide('Bit padding: append 1, then 0s', [
        B('Bit padding can be applied to messages of any size.'),
        B('A single 1 bit is always appended, then as many 0 bits as needed to form a full block.'),
        C('128-BIT BLOCK, 123-BIT PARTIAL BLOCK', 'partial block ∥ 10000        (5 padding bits; ∥ is concatenation)', 18),
        C('MESSAGE ALREADY A MULTIPLE OF 128 BITS', 'last full block ∥ 1 followed by 127 zeros   (an extra block)', 18)],
        section='PADDING', mode='Final block', take='A full extra block is added when the message already fills its last block.', minutes=2.5),
    slide('Removing bit padding', [
        P('After decryption, examine the end of the recovered message. Starting from the last bit:'),
        B('remove all trailing 0 bits;'),
        B('remove the first 1 bit encountered.'),
        C('TOY 16-BIT LAST BLOCK', 'decrypted       0100 0111 1000 0000\ndrop the 0s     0100 0111 1\n'
                                   'drop the 1      0100 0111   = 47 = “G”', 18)],
        section='PADDING', mode='Final block', take='A 1 bit is always appended, so the padding can be removed unambiguously.', minutes=2),
    slide('Bit padding with ECB: a 256-entry dictionary', [
        P('Suppose the last partial block holds one byte X. After bit padding it is X ∥ 1000 0000, so in ECB there '
          'are only 256 possible last ciphertext blocks.'),
        Two([T(['Padded block', 'ECB ciphertext'],
               [[f'{x:02X}80', h(E((x << 8) | 0x80))] for x in (0x00, 0x01, 0x47)] + [['…', '…'],
                [f'FF80', h(E(0xFF80))]], [200, 210], mono=(0, 1), hi=((3, 0), (3, 1)))],
            [P('Under the known-plaintext attack, the attacker builds this table once and uses it to decrypt '
               f'last ciphertext blocks: seeing {h(X.ECB_PAD_C)} reveals X = 47, “G”.'),
             P('In <b>CBC</b> this bit padding is secure: the padded block is XORed with the previous ciphertext '
               'block, which appears random.')], .5)],
        section='PADDING', mode='Final block', take='Insecure for ECB mode, which is weak anyway; secure for CBC mode.', minutes=3),
    slide('Byte padding: PKCS#7', [
        P('Messages sent over the Internet and files stored on computers normally consist of whole bytes. PKCS#7 '
          'padding is commonly used for secure Internet communication.'),
        B('<b>Partial last block:</b> pad to a full block; each padding byte equals the number of padding bytes.'),
        C('16-BYTE BLOCK, 13-BYTE PARTIAL BLOCK  ·  “MEET AT NOON.”', X.PKCS_PADDED.hex(' ').upper(), 17,
          marks=[(0, 3 * 13, 3 * 16 - 1, '3 padding bytes')]),
        B('<b>Full last block:</b> append an extra full block; each of its 16 bytes is 0x10.'),
        C('EXTRA BLOCK AFTER A FULL 16-BYTE BLOCK', ' '.join(['10'] * 16), 17,
          marks=[(0, 0, 3 * 16 - 1, '16 padding bytes')])],
        section='PADDING', mode='Final block', take='Padding length 1 to 16 is written into every padding byte.', minutes=3),
    slide('Removing PKCS#7 padding', [
        P('The receiver must validate all padding bytes: every padding byte must equal the padding length.'),
        T(['Last byte of the decrypted message', 'Meaning'], [
            ['0x10', 'The last plaintext block was a full block; 16 bytes were padded.'],
            ['0x01 to 0x0F', 'The last plaintext block was a partial block; the byte gives the number of padded bytes.']],
          [330, 526], mono=()),
        P('With PKCS#7 padding, the plaintext is recovered exactly after decryption.')],
        section='PADDING', mode='Final block', take='Check every padding byte, not only the last one.', minutes=2.5),
    slide('Exercise: remove the padding', [
        P('Individual · 2 minutes. Each line is the end of a decrypted message (16-byte blocks). '
          'Is the PKCS#7 padding valid? If so, how many bytes are removed?'),
        C('LAST BYTES', '(a)  … 4F 4E 05 05 05 05 05\n(b)  … 4F 4E 2E 02 03\n(c)  10 10 10 10 10 10 10 10 10 10 10 10 10 10 10 10\n'
                        '(d)  … 4F 4E 2E 01', 19)],
        section='PADDING', mode='Final block', take='Read the last byte first, then check that many bytes.', minutes=2.5),
    slide('Solution: remove the padding', [
        T(['Case', 'Last byte', 'Check', 'Result'], [
            ['(a)', '05', 'The last five bytes are all 05', 'Valid · remove 5 bytes'],
            ['(b)', '03', 'The last three bytes are 2E 02 03, not 03 03 03', 'Invalid · reject'],
            ['(c)', '10', 'A full block of sixteen 10 bytes', 'Valid · remove the whole block'],
            ['(d)', '01', 'One byte, 01', 'Valid · remove 1 byte']], [90, 140, 386, 240], mono=(1,), hi=((2, 3),))],
        section='PADDING', mode='Final block', take='Case (c) is the padding block added after a message that filled its last block.', minutes=1.5),
    slide('Ciphertext stealing', [
        P('Ciphertext stealing encrypts a final partial block while keeping the <b>ciphertext length equal to the '
          'plaintext length</b>.'),
        T(['Variant', 'Requirement'], [
            ['ECB ciphertext stealing', 'The plaintext should be more than one block.'],
            ['CBC ciphertext stealing', 'The NIST standard requires the plaintext to be more than one block.']],
          [330, 526]),
        P('Idea: the last full ciphertext block has more bits than the partial block needs. Some of those bits are '
          '“stolen” to fill the partial block before it is encrypted.')],
        section='CIPHERTEXT STEALING', mode='Final block', take='No padding bits are added to the ciphertext.', minutes=1.5),
    slide('Ciphertext stealing for ECB mode', [
        D('cts_ecb')],
        section='CIPHERTEXT STEALING', mode='Final block',
        take='The Tail of Eₖ(Pₙ₋₁) fills Pₙ; the Head is sent as the short last block.', minutes=2.5),
    slide('ECB stealing example: “NOG”', [
        P('P₁ = 4E4F is the full block (Pₙ₋₁), P₂ = 47 is the 8-bit final block (Pₙ).'),
        C('ENCRYPT', aligned([(f'Eₖ(4E4F) = {h(ECTS["e"])}', f'Head = {h(ECTS["head"], 2)}, Tail = {h(ECTS["tail"], 2)}'),
                              (f'Dₙ = Pₙ ∥ Tail = {h(ECTS["d"])}', f'Cₙ₋₁ = Eₖ({h(ECTS["d"])}) = {h(ECTS["c_prev"])}'),
                              (f'Cₙ = Head = {h(ECTS["head"], 2)}', f'ciphertext: {h(ECTS["c_prev"])} {h(ECTS["c_last"], 2)}')]), 17),
        C('DECRYPT', f'Dₖ({h(ECTS["c_prev"])}) = {h(ECTS["d"])}  →  Pₙ = 47, Tail = {h(ECTS["tail"], 2)}\n'
                     f'Dₖ(Head ∥ Tail) = Dₖ({h(ECTS["e"])}) = 4E4F  →  Pₙ₋₁', 17)],
        section='CIPHERTEXT STEALING', mode='Final block', take='Three plaintext bytes, three ciphertext bytes.', minutes=2.5),
    slide('Ciphertext stealing for CBC mode', [
        D('cts_cbc')],
        section='CIPHERTEXT STEALING', mode='Final block',
        take='X = B ∥ C; A ∥ 0 is XORed with X and encrypted; Y and B are sent.', minutes=2.5),
    slide('CBC stealing example: “NOG”', [
        P(f'IV = {h(iv)} plays the role of Cₙ₋₂. Pₙ₋₁ = 4E4F, A = 47 (8-bit final block).'),
        C('ENCRYPT', f'X = Eₖ(4E4F ⊕ {h(iv)}) = Eₖ({CBC_X[0]}) = {h(BCTS["x"])}   B = {h(BCTS["b"], 2)}, C = {h(BCTS["c"], 2)}\n'
                     f'Y = Eₖ((A ∥ 00) ⊕ X) = Eₖ({h(BCTS["a_pad"])} ⊕ {h(BCTS["x"])}) = Eₖ({h(BCTS["y_in"])}) = {h(BCTS["y"])}\n'
                     f'ciphertext: Cₙ₋₁ = Y = {h(BCTS["y"])}, Cₙ = B = {h(BCTS["b"], 2)}', 16),
        C('DECRYPT', f'Dₖ(Y) = {h(A_DEC)} = (A ⊕ B) ∥ C  →  A = {h(A_DEC >> 8, 2)} ⊕ {h(BCTS["b"], 2)} = 47, C = {h(BCTS["c"], 2)}\n'
                     f'X = B ∥ C = {h(BCTS["x"])}   Pₙ₋₁ = Dₖ(X) ⊕ IV = {CBC_X[0]} ⊕ {h(iv)} = 4E4F', 16)],
        section='CIPHERTEXT STEALING', mode='Final block', take='Decrypting Y returns C, the stolen bits needed to rebuild X.', minutes=3),
    slide('Padding or stealing? Pros and cons', [
        T(['Approach', 'Advantages', 'Disadvantages'], [
            ['Bit padding', '• Works for messages of any bit length<br/>• Removal is unambiguous: a 1 bit is always appended',
             '• Adds 1 bit up to a full extra block<br/>• With ECB, a short final block can be looked up in a dictionary'],
            ['Byte padding (PKCS#7)', '• Simple for whole-byte data<br/>• The last byte gives the padding length'
             '<br/>• Commonly used for secure Internet communication',
             '• Adds 1 to 16 bytes (a full block if the last block is full)<br/>• The receiver must check every padding byte'],
            ['Ciphertext stealing', '• Ciphertext length = plaintext length<br/>• Nothing to add, check or remove',
             '• Needs more than one block of plaintext<br/>• The last two blocks are handled in swapped order, so it is '
             'more complex<br/>• Sender and receiver must agree on the exact variant']],
          [180, 338, 338])],
        section='FINAL BLOCK', mode='Final block',
        take='CFB, OFB and CTR need none of these. For ECB and CBC: padding is simple; stealing keeps the length.', minutes=2.5),
    slide('Summary', [
        T(['Mode', 'IV rule under one key', 'Final partial block'], [
            ['ECB', 'No IV. Not strong; parallel computation is possible', 'Padding or ciphertext stealing'],
            ['CBC', 'All IVs different and unpredictable', 'Padding or ciphertext stealing'],
            ['CFB', 'All IVs different', 'Not a problem'],
            ['OFB', 'All IVs different', 'Not a problem'],
            ['CTR', 'All IVs different. Parallel computation is possible; widely used', 'Not a problem']],
          [110, 466, 280], mono=(0,))],
        section='SYNTHESIS', take='A block cipher is secure only within a mode, and a mode only with the right IVs.', minutes=2.5),
]


def add_part(items, label, minutes, start):
    first = len(slides) + 1; items = deepcopy(items)
    raw = sum(s['minutes'] for s in items)
    for s in items:
        s['minutes'] = s['minutes'] * minutes / raw
        slides.append(s)
    SESSION_PLAN.append(dict(kind='teaching', start=start, minutes=minutes, label=label, slides=[first, len(slides)],
                             raw_minutes=raw))


add_part([cover] + intro + ecb + cbc + cfb, 'Why modes, ECB, CBC and its IV, CFB', 60, '0:00')
n = len(slides) + 1
slides.append(slide('Break / 15 minutes', [P('Next: OFB and CTR, a comparison of the five modes, and the final partial block.')],
                    section='BREAK 01', kind='divider', take='Part 2 starts after the break', minutes=15,
                    notes='Fifteen-minute break.'))
SESSION_PLAN.append(dict(kind='break', start='1:00', minutes=15, label='Break', slides=[n, n]))
add_part(ofb + ctr + final, 'OFB, CTR, comparison, padding and ciphertext stealing', 60, '1:15')
MAIN_COUNT = len(slides)

from teaching_notes import NOTES
for s_ in slides:
    s_['notes'] = NOTES.get(s_['title'], s_['notes'])
missing_notes = [s_['title'] for s_ in slides if not s_['notes']]
assert not missing_notes, missing_notes
assert set(NOTES) <= {s_['title'] for s_ in slides}, set(NOTES) - {s_['title'] for s_ in slides}

# ============================================================== APPENDIX
lookups = sorted({(x, E(x)) for x in
                  [*p, X.CBC_ROWS[0]['x'], X.CBC_ROWS[1]['x'], X.CBC_ROWS[2]['x'],
                   *[r['inp'] for r in X.CFB_ROWS], *[r['inp'] for r in X.OFB_ROWS], *[r['t'] for r in X.CTR_ROWS],
                   PRED[0]['inp'], PRED[1]['inp'], 0x0080, 0x0180, 0x4780, 0xFF80, ECTS['d'], BCTS['y_in']]})
half = (len(lookups) + 1) // 2
appendix = [
    slide('The toy block cipher from Lecture 02', [
        P('Eₖ: XOR K₀, substitute, permute; XOR K₁, substitute, permute; XOR K₂, substitute; XOR K₃.'),
        T(['x', *'0123456789ABCDEF'], [['S(x)', *[f'{v:X}' for v in TOY_SBOX]]],
          [70] + [49] * 16, mono=tuple(range(1, 17))),
        C('ROUND KEYS K₀ … K₃', '3A94   A94D   94D6   4D63', 18),
        P('Bit i of the S-box output moves to position 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15, 4, 8, 12, 16 '
          '(the Lecture 02 permutation). The toy cipher is a teaching example, not a secure cipher.')],
        section='APPENDIX', minutes=0),
    slide('Every Eₖ lookup used in this lecture', [
        Two([T(['x', 'Eₖ(x)'], [[h(a), h(b)] for a, b in lookups[:half]], [200, 214], mono=(0, 1))],
            [T(['x', 'Eₖ(x)'], [[h(a), h(b)] for a, b in lookups[half:]], [200, 214], mono=(0, 1))])],
        section='APPENDIX', minutes=0, take='Each Dₖ value on the slides is the inverse of a row in this table.'),
    slide('The running example in all five modes', [
        P(f'Plaintext “NONOGO” = {" ".join(PH)}; IV = {h(iv)}; CTR nonce = {h(nonce, 2)}.'),
        T(['Mode', 'C₁', 'C₂', 'C₃', 'Repeated block visible?'], [
            ['ECB', *ECB, 'Yes: C₁ = C₂'], ['CBC', *CBC, 'No'], ['CFB', *CFB, 'No'], ['OFB', *OFB, 'No'],
            ['CTR', *CTR, 'No']], [110, 160, 160, 160, 266], mono=(0, 1, 2, 3), hi=((1, 1), (1, 2)))],
        section='APPENDIX', minutes=0),
    slide('How the ECB picture was made', [
        B('A 192 × 144 padlock in three flat colours, stored as RGB: 3 bytes per pixel, 82,944 bytes.'),
        B('Split into 5,184 AES-128 blocks of 16 bytes. Only 55 of them are distinct.'),
        B('Key 00 01 02 … 0F (the Lecture 03 key). CBC uses the IV 5A3C repeated to 16 bytes.'),
        B('The encrypted bytes are drawn back as pixels, without any further processing.'),
        P('Regenerate it with <font face="Mono">python build_lecture.py</font>; the code is ecb_picture() in modes_examples.py.')],
        section='APPENDIX', minutes=0),
]
for i, s in enumerate(appendix, 1):
    s['title'] = f'A{i} / ' + s['title']
    slides.append(s)

assert abs(sum(s['minutes'] for s in slides[:MAIN_COUNT]) - 135) < 1e-6
