"""Lecture 05 slide content: attacks on block ciphers and the birthday attack.

Scope follows the two supplied reference decks (MH4311 Lecture 8, Attacks on Block
Ciphers, and Lecture 9, Birthday Attack, Wu Hongjun), combined into one 3-hour lecture.
Every number is taken from attack_examples.py, which computes and checks it. Statistical
attacks are marked * and are not tested, as in the reference.
"""
from copy import deepcopy
import math

from deck_schema import Note, slide, P, B, C, M, T, Two, D
import attack_examples as X
from attack_examples import h

slides, SESSION_PLAN = [], []
COVER_RHO = ([h(v, 1) for v in X.RHO['xs'][:X.RHO['a']]], [h(v, 1) for v in X.RHO['xs'][X.RHO['a']:X.RHO['a'] + X.RHO['u']]])
G_LINE = ('x      ' + ' '.join(f'{x:X}' for x in range(16)) + '\n'
          'g(x)   ' + ' '.join(f'{v:X}' for v in X.G))
HEX16 = [f'{x:X}' for x in range(16)]


def s(title, blocks, **kw):
    kw.setdefault('section', 'ATTACKING BLOCK CIPHERS')
    return slide(title, blocks, **kw)


def divider(title, lines, take, section, notes, minutes=.5):
    return slide(title, [P(t) for t in lines], section=section, kind='divider', take=take, minutes=minutes, notes=notes)


# ======================================================================== PART 1
cover = slide('Attacks on block ciphers and the birthday attack', section='LECTURE 05', kind='cover', minutes=1,
              notes='Lectures 02 to 04 built block ciphers and used them. Today we ask how much work it takes to break '
                    'them, and how collisions are found. The picture on the cover is the Pollard’s rho sequence that '
                    'students will trace by hand at the end of the lecture.')

intro = [
    s('Today: how much work does an attacker need?', [
        T(['Part', 'Material'], [
            ['1', 'Brute force on DES and AES · the meet-in-the-middle attack on Double DES'],
            ['Break', '15 minutes'],
            ['2', 'Algebraic attacks and linearization · statistical attacks*: differential and linear cryptanalysis'],
            ['Break', '15 minutes'],
            ['3', 'The birthday problem · the birthday attack on collisions · Pollard’s rho method']], [120, 736]),
        P('<b>*</b> Statistical attacks are covered for understanding and <b>will not be tested</b> in this course.')],
        take='Every attack is measured by its cost: computation, memory and data.', minutes=2,
        notes='Show the three-part structure and the two breaks. The asterisk convention follows the reference deck: '
              'the statistical attacks are there to explain why S-boxes and diffusion matter, not for assessment.'),
    s('Four ways to attack a block cipher', [
        T(['Approach', 'Idea', 'Today'], [
            ['Brute force', 'Try every key until one fits the known pairs', 'Part 1'],
            ['Meet in the middle', 'Attack double encryption from both ends at once', 'Part 1'],
            ['Algebraic', 'Write the cipher as equations, then solve them', 'Part 2'],
            ['Statistical*', 'Find a statistical link between plaintext and ciphertext, then recover the key',
             'Part 2, not tested']], [210, 466, 180]),
        P('The statistical approaches, differential and linear cryptanalysis, are the most powerful of these.')],
        take='Part 3 turns from recovering keys to finding collisions: the birthday attack.', minutes=2,
        notes='The reference lists brute force, meet in the middle, algebraic approaches and statistical approaches. '
              'Point out the strip at the top right of later slides: it marks the current attack.'),
    s('Recall: what the attacker knows', [
        T(['Setting', 'The attacker has', 'Used today by'], [
            ['Known plaintext', 'Some plaintext–ciphertext pairs (P, C) under the secret key',
             'Brute force, meet in the middle, linear cryptanalysis*'],
            ['Chosen plaintext', 'The ciphertexts of plaintexts that she chooses', 'Differential cryptanalysis*']],
          [200, 360, 296]),
        P('In every setting the attacker knows the cipher algorithm but not the key, as Kerckhoffs’ principle assumes.')],
        take='An attack is judged by the time, the memory and the data that it needs.', minutes=2,
        notes='Recall the attack settings from Lectures 01 and 04: known plaintext and chosen plaintext. Data '
              'complexity counts pairs; time complexity counts cipher operations; memory counts stored entries.'),
]

brute = [
    divider('01 / Brute-force attack', ['Try every possible key.', 'The question is not only how long it takes, '
            'but how the attacker recognises the right key.'], 'Known plaintext lets the attacker test each guess.',
            'BRUTE FORCE', 'Brute force is the baseline every other attack is compared with.'),
    s('Brute force on DES: guess and test', [
        P('DES has a 64-bit block and a 56-bit key. The attacker knows one plaintext–ciphertext pair (P, C) and wants '
          'to recover the secret key K.'),
        B('Guess a key value kₓ and encrypt P with it.'),
        M(r'C_x = E_{k_x}(P):\qquad C_x\neq C\ \Rightarrow\ k_x\ \text{is a wrong key};\qquad '
          r'C_x = C\ \Rightarrow\ k_x\ \text{may be correct}'),
        B('Repeat with the next guess until the correct key is found.')],
        section='BRUTE FORCE', mode='Brute force', take='Each guess costs one block encryption.', minutes=2.5,
        notes='Read the test aloud. Ask why the second case says “may be”: a wrong key can map P to C by chance. '
              'The next slide counts how often that happens.'),
    s('A wrong key can pass the test', [
        B('If the key is guessed correctly, it always passes: the correct key K encrypts P to C.'),
        B('If the guess is wrong, treat its output as a random 64-bit value. It equals C with probability 2⁻⁶⁴.'),
        M(r'\underbrace{(2^{56}-1)}_{\text{wrong keys}}\times\underbrace{2^{-64}}_{\text{each passes}}'
          r'\approx 2^{-8}\ \text{wrong keys pass}'),
        P('On average far fewer than one wrong key passes, so one known pair identifies the DES key.')],
        section='BRUTE FORCE', mode='Brute force',
        take='Expected false keys = (number of wrong keys) × (probability that one wrong key passes).', minutes=3,
        notes='This expectation argument is used again and again today: brute force, meet in the middle and the '
              'birthday problem. Stress that 2⁻⁸ is an average count, not a probability bound.'),
    s('How much work is brute force?', [
        T(['Cipher', 'Key bits', 'At most', 'On average'], [
            ['DES', '56', '2⁵⁶ encryptions', '2⁵⁵ encryptions'],
            ['AES-128', '128', '2¹²⁸ encryptions', '2¹²⁷ encryptions'],
            ['AES-256', '256', '2²⁵⁶ encryptions', '2²⁵⁵ encryptions']], [200, 160, 248, 248]),
        P('On average the correct key turns up halfway through the search.'),
        P('Lecture 02 put a number on it: at 10¹² tests per second, the 2⁵⁵ DES average takes about 10 hours.')],
        section='BRUTE FORCE', mode='Brute force', take='Brute force always works; a good cipher leaves it as the best attack.',
        minutes=2, notes='Recall the Lecture 02 time table, which assumed 10¹² key tests per second. The same rate gives '
                         'about 5.4 × 10¹⁸ years for AES-128.'),
    s('AES-256: the key is longer than the block', [
        P('AES-256 has a 128-bit block and a 256-bit key. Suppose the attacker knows two pairs (P₁, C₁) and (P₂, C₂).'),
        B('Encrypt P₁ with the guess. If the result is not C₁, the guess is a wrong key.'),
        B('Otherwise encrypt P₂ with the guess. If the result is not C₂, the guess is wrong; if it is C₂, the guess '
          'may be correct.'),
        P('The correct key always passes both tests. Why does AES-256 need a second pair, when DES needed only one?')],
        section='BRUTE FORCE', mode='Brute force', take='The second pair is checked only for the guesses that pass the first.',
        minutes=2.5, notes='Let students guess the answer before the next slide: there are 2²⁵⁶ keys but only 2¹²⁸ '
                           'possible ciphertext blocks, so one block cannot single out one key.'),
    s('Count the wrong keys that survive', [
        M(r'\text{expected wrong keys passing } t \text{ pairs}\;\approx\;(2^{k}-1)\times 2^{-nt}\;\approx\;2^{\,k-nt}'),
        P('Here k is the number of key bits and n the number of block bits. For AES-256, k = 256 and n = 128:'),
        T(['Pairs used, t', 'Expected wrong keys passing', 'Conclusion'], [
            ['1', '(2²⁵⁶ − 1) × 2⁻¹²⁸ ≈ 2¹²⁸', 'Cannot identify the key'],
            ['2', '(2²⁵⁶ − 1) × 2⁻²⁵⁶ ≈ 1', 'About one wrong key survives on average'],
            ['3', '≈ 2⁻¹²⁸', 'The key is identified with overwhelming probability']], [200, 330, 326],
          hi=((3, 2),))],
        section='BRUTE FORCE', mode='Brute force', take='Each extra pair divides the number of false keys by 2ⁿ.',
        minutes=3, notes='A wrong key passes one pair with probability 2⁻¹²⁸ and two independent pairs with probability '
                         '2⁻²⁵⁶. The reference deck: a third pair makes unique identification overwhelmingly likely.'),
    s('Exercise: how many pairs are enough?', [
        P('Individual · 3 minutes. For each cipher, find the smallest number of known pairs t for which the expected '
          'number of wrong keys, about 2ᵏ⁻ⁿᵗ, is below 1.'),
        T(['Cipher', 'Key bits k', 'Block bits n', 'Pairs needed t'], [
            ['DES', '56', '64', '?'], ['AES-128', '128', '128', '?'], ['AES-192', '192', '128', '?'],
            ['AES-256', '256', '128', '?']], [220, 210, 210, 216])],
        section='BRUTE FORCE', mode='Brute force', take='Hint: you need k − nt < 0.', minutes=3,
        notes='AES-128 is the interesting case: k = n, so one pair leaves about one wrong key, just as two pairs did '
              'for AES-256.'),
    s('Solution: how many pairs are enough?', [
        T(['Cipher', 'After t = 1', 'After t = 2', 'After t = 3', 'Pairs needed'], [
            ['DES', '2⁻⁸', '', '', '1'], ['AES-128', '2⁰ = 1', '2⁻¹²⁸', '', '2'],
            ['AES-192', '2⁶⁴', '2⁻⁶⁴', '', '2'], ['AES-256', '2¹²⁸', '2⁰ = 1', '2⁻¹²⁸', '3']],
          [180, 170, 170, 170, 166], hi=((1, 4), (2, 4), (3, 4), (4, 4))),
        P('A count of about 1 is not enough: on average one wrong key would still be mixed in with the right one.')],
        section='BRUTE FORCE', mode='Brute force', take='The rule: use t > k/n pairs. DES 1, AES-128 2, AES-192 2, AES-256 3.',
        minutes=2, notes='The table entries are 2^(k − nt). Blank cells were not needed. For AES-128 with one pair the '
                         'expected count is (2¹²⁸ − 1)·2⁻¹²⁸, just under 1.'),
    s('The same counts at toy size', [
        P(f'Our toy cipher T has an 8-bit block and a 4-bit key (appendix A1). Double T encrypts twice with two keys, '
          f'so its key has 8 bits, as long as its block.'),
        T(['Toy search', 'Keys tried', 'Expected wrong keys', 'What we found'], [
            [f'T, one pair ({h(X.P1)}, {h(X.SINGLE_C)})', '16', '15 × 2⁻⁸ ≈ 0.06',
             f'Only key {h(X.SINGLE_KEY, 1)} passes'],
            [f'Double T, one pair ({h(X.P1)}, {h(X.C1)})', '256 key pairs', '255 × 2⁻⁸ ≈ 1',
             '3 pairs pass: ' + ', '.join(f'({h(a, 1)}, {h(b, 1)})' for a, b in X.BRUTE_PASS_1)],
            [f'Double T, second pair ({h(X.P2)}, {h(X.C2)})', 'those 3', '2 × 2⁻⁸ ≈ 0.01',
             'Only ' + ', '.join(f'({h(a, 1)}, {h(b, 1)})' for a, b in X.BRUTE_PASS_2) + ' passes']],
          [260, 150, 196, 250], mono=()),
        P('Double T has k = n, like AES-128: one pair leaves about one wrong key, and a second pair removes it. '
          'Here two wrong pairs survived the first test, which is a little more than the average.')],
        section='BRUTE FORCE', mode='Brute force', take='The toy numbers follow the same rule: wrong keys × 2⁻ⁿ for each pair.',
        minutes=3, notes='Plaintexts 4E and 4F are the ASCII letters N and O. Averaged over every key and plaintext, the '
                         'toy cipher passes 0.065 wrong keys per pair and Double T passes 0.99 wrong key pairs, close to '
                         'the random-cipher estimates 0.059 and 0.996. The 2 × 2⁻⁸ in the last row counts the two wrong '
                         'survivors.'),
]

mitm_rows = [[f'({h(a, 1)}, {h(b, 1)})', h(X.double(a, b, X.P2)), 'Yes: the key' if (a, b) in X.SURVIVORS else 'No']
             for a, b in X.CANDIDATES]
A_ROW = [h(a) for _, a in X.TABLE1]; B_ROW = [h(b) for _, b in X.TABLE2]
SORTED_LINES = ['T₁ values   ' + ' '.join(sorted(A_ROW)), 'T₂ values   ' + ' '.join(sorted(B_ROW))]
SORTED_TEXT = '\n'.join(SORTED_LINES)
SORTED_MARKS = [(ln, SORTED_LINES[ln].index(' ' + h(X.T(a, X.P1))) + 1, SORTED_LINES[ln].index(' ' + h(X.T(a, X.P1))) + 3, '')
                for ln in (0, 1) for a, _ in X.CANDIDATES]
match_cells = tuple((1, a + 1) for a, _ in X.CANDIDATES) + tuple((2, b + 1) for _, b in X.CANDIDATES)

mitm = [
    divider('02 / Meet-in-the-middle attack on Double DES', ['Double DES encrypts twice with two independent keys.',
            'Does a 112-bit key give 112-bit security?'], 'No: an attack that meets in the middle needs about 2⁵⁷ operations.',
            'MEET IN THE MIDDLE', 'Lecture 02 sketched this idea in one slide. Today we count every step.'),
    s('Double DES', [
        D('double'),
        M(r'C=E_{K_2}\bigl(E_{K_1}(P)\bigr),\qquad K_1,\ K_2\ \text{independent 56-bit keys}'),
        P('Brute force over both keys would need 2¹¹² Double DES operations. Lecture 02 sketched a faster idea; today we '
          'count its cost exactly.')],
        section='MEET IN THE MIDDLE', mode='MITM', take='Two 56-bit keys give 112 key bits, but not 112-bit security.',
        minutes=2, notes='Recall the Lecture 02 Double DES slide. The middle value is never seen by the attacker; the '
                         'attack computes it from both ends.'),
    s('Rewrite the equation to meet in the middle', [
        M(r'C=E_{K_2}\bigl(E_{K_1}(P)\bigr)\quad\Longleftrightarrow\quad E^{-1}_{K_2}(C)=E_{K_1}(P)'),
        D('mitm'),
        P('The left side needs only K₂ and C; the right side needs only K₁ and P. The two keys can be searched '
          'separately.')],
        section='MEET IN THE MIDDLE', mode='MITM', take='Each key is guessed on its own side: 2⁵⁶ + 2⁵⁶ instead of 2¹¹².',
        minutes=3, notes='Apply E⁻¹ with K₂ to both sides of the equation. Point to the two arrows that end at the dashed '
                         'line: each side is computed with only one key guess.'),
    s('Build one table from each side', [
        T(['Table', 'For every guess', 'Entry stored', 'Size'], [
            ['T₁', 'guess g₁ of K₁: encrypt P with key g₁', '(A, g₁), where A is the result', '2⁵⁶ entries'],
            ['T₂', 'guess g₂ of K₂: decrypt C with key g₂', '(B, g₂), where B is the result', '2⁵⁶ entries']],
          [100, 280, 296, 180]),
        P('Now compare the two tables. If an entry A of T₁ equals an entry B of T₂, then the two guesses (g₁, g₂) '
          'form a candidate key.'),
        P('The correct key (K₁, K₂) is always a candidate, because it makes the two middle values equal.')],
        section='MEET IN THE MIDDLE', mode='MITM', take='A match means that the two guesses agree on the middle value.',
        minutes=3, notes='The reference writes the guesses as GK₁,ₓ and GK₂,ᵧ; we write g₁ and g₂. Both tables store the '
                         'guess next to the computed value so that a match can be traced back to its keys.'),
    s('Find the matches by sorting', [
        B('Comparing every A with every B would take 2⁵⁶ × 2⁵⁶ = 2¹¹² comparisons, no better than brute force.'),
        B('Instead, sort both tables by their middle values, then scan them together once, as when merging two sorted '
          'lists.'),
        B('Sorting n elements takes O(n log n) time: about 2 × 56 × 2⁵⁶ simple operations for the two tables.'),
        C('TOY TABLES SORTED BY THEIR MIDDLE VALUES · ONE PASS FINDS THE VALUES IN BOTH LISTS', SORTED_TEXT, 15,
          marks=SORTED_MARKS)],
        section='MEET IN THE MIDDLE', mode='MITM', take='Sorting turns the comparison into one pass through both tables.',
        minutes=3, notes='The toy lists are the 16 middle values from each side of the Double T example; the matches '
                         '13, 5B and 8E appear in both sorted lists. A hash table also works; the reference uses sorting.'),
    s('How many candidates does one pair leave?', [
        B('Treat A and B as two random 64-bit numbers: the probability that A = B is 2⁻⁶⁴.'),
        B('There are 2⁵⁶ × 2⁵⁶ = 2¹¹² pairs (A, B).'),
        M(r'2^{112}\times 2^{-64}=2^{48}\ \text{expected pairs with}\ A=B'),
        P('One plaintext–ciphertext pair therefore leaves about 2⁴⁸ candidate keys, including the correct key.')],
        section='MEET IN THE MIDDLE', mode='MITM', take='The same rule as brute force: 2¹¹² key pairs × 2⁻⁶⁴ = 2⁴⁸ survivors.',
        minutes=3, notes='The candidates are exactly the key pairs that brute force with one pair would accept. The meet-in-'
                         'the-middle attack finds them without trying all 2¹¹² pairs.'),
    s('A second pair finds the key', [
        P('Test each of the 2⁴⁸ candidate keys with a second, independent plaintext–ciphertext pair (P′, C′).'),
        M(r'2^{48}\times 2^{-64}=2^{-16}\ \text{expected false survivors}'),
        P('The second pair identifies the correct key with overwhelming probability, although not with mathematical '
          'certainty.')],
        section='MEET IN THE MIDDLE', mode='MITM', take='The attack needs only two known plaintext–ciphertext pairs.',
        minutes=2, notes='Contrast “overwhelming probability” with certainty, as the reference does. A third pair would '
                         'reduce the expected false survivors to 2⁻⁸⁰.'),
    s('The cost of the meet-in-the-middle attack', [
        T(['Step', 'Work'], [
            ['Build T₁', '2⁵⁶ DES encryptions'],
            ['Build T₂', '2⁵⁶ DES decryptions'],
            ['Sort and match', 'about 2 × 56 × 2⁵⁶ simple operations'],
            ['Test 2⁴⁸ candidates with (P′, C′)', '2⁴⁸ Double DES operations'],
            ['<b>Total</b>', '<b>about 2⁵⁷ DES operations</b>, and memory for 2⁵⁶ table entries']], [380, 476]),
        P('Data: just two plaintext–ciphertext pairs. Brute force on both keys would need 2¹¹² Double DES operations.')],
        section='MEET IN THE MIDDLE', mode='MITM', take='Double DES is only about twice as hard to break as DES.',
        minutes=3, notes='2⁵⁶ + 2⁵⁶ = 2⁵⁷, and the 2⁴⁸ tests are negligible in comparison. The memory, 2⁵⁶ entries that each hold '
                         'a 64-bit value and a 56-bit key, is the practical obstacle. This is why Triple DES, not Double DES, was used.'),
    s('Toy meet in the middle: build the tables', [
        P(f'Double T with unknown keys K₁ and K₂ encrypts P = {h(X.P1)} (“N”) to C = {h(X.C1)}. '
          'Each table has 16 entries, one for each guess.'),
        T(['Guess g'] + HEX16, [[f'A: encrypt {h(X.P1)}'] + A_ROW, [f'B: decrypt {h(X.C1)}'] + B_ROW],
          [184] + [42] * 16, mono=tuple(range(1, 17)), hi=match_cells),
        P('Three values appear in both rows: ' + ', '.join(
            f'A({h(a, 1)}) = B({h(b, 1)}) = {h(X.T(a, X.P1))}' for a, b in X.CANDIDATES) +
          '. Each match gives a candidate (g₁, g₂).')],
        section='MEET IN THE MIDDLE', mode='MITM', take='3 candidates from 32 toy cipher operations, not from trying all 256 key pairs.',
        minutes=3, notes='Each table needs 16 operations of T or T⁻¹. Expected matches: 16 × 16 × 2⁻⁸ = 1 false match, plus '
                         'the correct one; here there were two false matches. The values come from attack_examples.py.'),
    s('Toy meet in the middle: test the candidates', [
        P(f'A second known pair: P′ = {h(X.P2)} (“O”) encrypts to C′ = {h(X.C2)}.'),
        T(['Candidate (g₁, g₂)', f'Double T on P′ = {h(X.P2)}', f'Equals C′ = {h(X.C2)}?'], mitm_rows, [300, 300, 256],
          mono=(0, 1), hi=((3, 0), (3, 1), (3, 2))),
        P(f'Only ({h(X.K1, 1)}, {h(X.K2, 1)}) survives: K₁ = {h(X.K1, 1)} and K₂ = {h(X.K2, 1)}. These are exactly the three key '
          'pairs that brute force accepted.')],
        section='MEET IN THE MIDDLE', mode='MITM', take='Work: 16 + 16 table entries and 3 tests, against 256 for brute force.',
        minutes=2, notes='Compare with the toy brute-force slide: the same three candidates and the same survivor, found '
                         'with 35 operations instead of 256.'),
    s('Exercise: count the attack in general', [
        P('Pairs · 4 minutes. A double cipher has two independent k-bit keys and an n-bit block. Count the candidate keys '
          'that the meet-in-the-middle attack leaves after one and after two known pairs.'),
        T(['Double cipher', 'k', 'n', 'Table size', 'After 1 pair', 'After 2 pairs'], [
            ['Double DES', '56', '64', '?', '?', '?'], ['Double T (toy)', '4', '8', '?', '?', '?'],
            ['Double AES-128', '128', '128', '?', '?', '?']], [220, 80, 80, 156, 160, 160])],
        section='MEET IN THE MIDDLE', mode='MITM', take='Hint: there are 2²ᵏ key pairs, and each pair is passed with probability 2⁻ⁿ.',
        minutes=3, notes='Double AES-128 is not used in practice; it is here because k = n changes how many pairs are '
                         'needed, exactly as for AES-128 brute force.'),
    s('Solution: count the attack in general', [
        M(r'\text{candidates after } t \text{ pairs}\;\approx\;2^{2k}\times 2^{-nt}=2^{\,2k-nt}'),
        T(['Double cipher', 'Table size', 'After 1 pair', 'After 2 pairs', 'Work'], [
            ['Double DES', '2⁵⁶', '2⁴⁸', '2⁻¹⁶', '≈ 2⁵⁷'], ['Double T (toy)', '2⁴ = 16', '2⁰ = 1 wrong', '2⁻⁸', '≈ 2⁵'],
            ['Double AES-128', '2¹²⁸', '2¹²⁸', '2⁰ = 1: use a third pair', '≈ 2¹²⁹']], [220, 140, 160, 216, 120])],
        section='MEET IN THE MIDDLE', mode='MITM', take='Double encryption costs the attacker about 2ᵏ⁺¹ operations, not 2²ᵏ.',
        minutes=2, notes='In every row the work is two tables of 2ᵏ entries. A third pair for Double AES-128 leaves 2⁻¹²⁸ '
                         'false candidates.'),
]

# ======================================================================== PART 2
ARR = r'\begin{array}{r@{\;\equiv\;}l@{\quad}l@{\qquad\qquad}r@{\;\equiv\;}l@{\quad}l}'
eq_lines = (ARR + r'x^2+xy+y&16&(1)&x^2+y^2+4x+y&16&(4)\\'
            r'x^2+y^2+x+y&1&(2)&x^2+2xy+5y&11&(5)\\'
            r'2x^2+3xy+y&9&(3)&\multicolumn{3}{l}{\pmod{17}}\end{array}')
lin_lines = (ARR + r'z_1+z_2+z_5&16&(6)&z_1+z_3+4z_4+z_5&16&(9)\\'
             r'z_1+z_3+z_4+z_5&1&(7)&z_1+2z_2+5z_5&11&(10)\\'
             r'2z_1+3z_2+z_5&9&(8)&\multicolumn{3}{l}{\pmod{17}}\end{array}')
x5, y7 = X.BRUTE_SOLUTIONS_5[0]

ALG_ROWS = []
for i, (pt, ct) in enumerate(X.ALG_PAIRS):
    eqs = X.alg_equations(pt, ct)
    ALG_ROWS.append([f'({pt:03b}, {ct:03b})'] + [f'({3 * i + j + 1}) ' + X.eq_text(c, r) for j, (c, r) in enumerate(eqs)])
assert [cell.split(') ', 1)[1] for row in ALG_ROWS for cell in row[1:]] == [X.eq_text(c, r) for c, r in X.ALG_SYSTEM]


def sup(n):
    return str(n).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))


DEGREE_TABLE = []
for d, n in X.DEGREE_ROWS:
    e = math.log2(n); t = round(2.37 * e)
    shown = f'{n:,}' if n < 10 ** 6 else f'{n / 10 ** math.floor(math.log10(n)):.1f} × 10{sup(math.floor(math.log10(n)))}'
    DEGREE_TABLE.append([str(d), f'{shown} {"=" if n & (n - 1) == 0 else "≈"} 2{sup(round(e))}', f'≈ 2{sup(t)}',
                         'more work' if t > 128 else 'less work'])


algebraic = [
    divider('03 / Algebraic attacks', ['Write the cipher as equations in the key.', 'Then try to solve them.'],
            'Brute force is one way to solve equations; linearization is another.', 'ALGEBRAIC ATTACKS',
            'This part needs only arithmetic modulo a prime and the GF(2) operations from Lecture 03.'),
    s('Equations over a field', [
        P('Algebraic equations are equations over a field. Here are two equations in two variables over GF(p), the '
          'integers modulo a prime p:'),
        M(r'x^2+xy+y\equiv16\pmod p,\qquad x^2+y^2+x+y\equiv1\pmod p'),
        P('How can we solve them? With p = 17, brute force tries all 17² = 289 candidate pairs (x, y).')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Brute force works here only because p and the number of variables are small.',
        minutes=2, notes='GF(17) is arithmetic modulo 17, as in Lecture 03. These are the reference deck’s equations.'),
    s('Brute force finds the solution', [
        C(f'CHECK (x, y) = ({x5}, {y7}) MODULO 17',
          '(1)   25 + 35 + 7      = 67 = 3 × 17 + 16    ✓\n(2)   25 + 49 + 5 + 7  = 86 = 5 × 17 + 1     ✓', 18),
        P(f'Of the 289 pairs, only ({x5}, {y7}) satisfies both equations.'),
        B('With many variables, or with a large p, trying every value is impractical.'),
        B('If the equations are <b>overdetermined</b>, with more equations than variables, linearization becomes possible.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Linearization trades nonlinear equations for a larger linear system.',
        minutes=2.5, notes='The brute-force search is in attack_examples.py. Ask what happens with 100 variables: 17¹⁰⁰ '
                           'candidates.'),
    s('An overdetermined system: five equations', [
        M(eq_lines),
        P('Two variables and five equations. Each nonlinear term will become a new variable.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='More equations than variables: the system is overdetermined.',
        minutes=2, notes='Equations (1) and (2) are the pair from before. All five hold for (5, 7); students check (3) to (5) '
                         'in the exercise.'),
    s('Linearization: rename every monomial', [
        M(r'z_1=x^2,\qquad z_2=xy,\qquad z_3=y^2,\qquad z_4=x,\qquad z_5=y'),
        M(lin_lines),
        P('Each equation is now linear: no variable is multiplied by another.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Five linear equations in five unknowns z₁ to z₅, modulo 17.',
        minutes=2, notes='The trick forgets that z₁ = z₄². That is why linearization needs at least as many equations as '
                         'monomials.'),
    s('Solve the linear system modulo 17', [
        C('ELIMINATE STEP BY STEP · ALL ARITHMETIC MODULO 17',
          f'(9) − (7):      3z₄ = 15                 →  z₄ = {X.HAND["z4"]}\n'
          f'(8) − 2·(6):    z₂ − z₅ = 9 − 32 ≡ {X.HAND["a"]}\n'
          f'(10) − (6):     z₂ + 4z₅ = 11 − 16 ≡ {X.HAND["b"]}\n'
          f'subtract:       5z₅ ≡ 1                  →  z₅ = {X.HAND["z5"]}   (5 × 7 = 35 ≡ 1)\n'
          f'back-substitute: z₂ = {X.HAND["z2"]},  z₁ = {X.HAND["z1"]},  z₃ = {X.HAND["z3"]}', 17),
        P(f'Check: z₁ = 5² = 25 ≡ 8, z₂ = 5 × 7 = 35 ≡ 1 and z₃ = 7² = 49 ≡ 15, as required. So x = z₄ = {x5} and '
          f'y = z₅ = {y7}.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Linear algebra replaced the search over all 289 pairs.',
        minutes=3.5, notes='Work the first line on the board: (9) − (7) cancels z₁, z₃ and z₅. Division by 5 means '
                           'multiplying by its inverse 7 modulo 17. For z₃, use (7): 1 − 8 − 5 − 7 = −19 ≡ 15.'),
    s('Exercise: check the other three equations', [
        P('Individual · 2 minutes. Substitute x = 5 and y = 7 into equations (3), (4) and (5), and reduce modulo 17.'),
        M(r'(3)\ 2x^2+3xy+y\equiv9\qquad(4)\ x^2+y^2+4x+y\equiv16\qquad(5)\ x^2+2xy+5y\equiv11'),
        P('Why did we need five equations, when there are only two original variables?')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Hint: x² = 25, xy = 35 and y² = 49.', minutes=2,
        notes='The second question is the point: linearization created five unknowns, so it needs five equations.'),
    s('Solution: check the other three equations', [
        C('SUBSTITUTE x = 5, y = 7',
          '(3)   50 + 105 + 7       = 162 = 9 × 17 + 9     ✓\n'
          '(4)   25 + 49 + 20 + 7   = 101 = 5 × 17 + 16    ✓\n'
          '(5)   25 + 70 + 35       = 130 = 7 × 17 + 11    ✓', 18),
        P('Linearization turned 2 variables into 5 unknowns, one for each monomial, so it needed 5 equations.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Linearization needs as many equations as there are distinct monomials.',
        minutes=1.5, notes='All arithmetic is in attack_examples.py, which also confirms that (5, 7) is the only solution '
                           'of the five equations.'),
    s('A cipher is a system of equations', [
        B('Any cipher can be expressed as algebraic equations involving the plaintext, the ciphertext and the key.'),
        B('These equations are normally overdetermined: an attacker may obtain many plaintext–ciphertext pairs for one '
          'key, and each pair gives more equations.'),
        B('A cipher should be designed to withstand at least the linearization attack: its cost should be higher than '
          'brute force.'),
        B('For a block cipher, we may consider its equations over GF(2).')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='The key bits are the unknowns; every known pair adds equations.',
        minutes=2.5, notes='For DES, each known pair gives 64 equations, one per ciphertext bit, in 56 unknown key bits.'),
    s('Arithmetic over GF(2)', [
        T(['Operation', '0, 0', '0, 1', '1, 0', '1, 1', 'In C, C++ and Python'], [
            ['Addition (XOR, ⊕)', '0', '1', '1', '0', 'x ^ y'],
            ['Multiplication (AND)', '0', '0', '0', '1', 'x & y']], [240, 90, 90, 90, 90, 256], mono=(5,)),
        P('Recall Lecture 03: GF(2) has the two elements 0 and 1. Its addition is XOR and its multiplication is AND.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='XOR and AND are enough to express any digital computation.',
        minutes=1.5, notes='The column headings are the two inputs. The programming operators make the link to how '
                           'ciphers are implemented.'),
    s('Every digital computation is GF(2) arithmetic', [
        P('George Boole (1815–1864) studied this algebra; it is the foundation of digital computers. For example, add '
          'two 2-bit numbers A = A₁A₀ and B = B₁B₀ to get a 3-bit D = D₂D₁D₀:'),
        M(r'\begin{aligned}D_0&=A_0\oplus B_0\\D_1&=A_1\oplus B_1\oplus(A_0\,\&\,B_0)\\'
          r'D_2&=(A_1\,\&\,B_1)\oplus\bigl((A_0\,\&\,B_0)\,\&\,(A_1\oplus B_1)\bigr)\end{aligned}'),
        P('A₀ & B₀ is the carry out of the lowest bit. The AND terms make the equations nonlinear.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Products of variables, from AND, are what make cipher equations nonlinear.',
        minutes=2.5, notes='The reference cites the Wikipedia page on adders. D₂ is the carry out of the top bit: either '
                           'both top bits are 1, or the lower carry meets exactly one top 1.'),
    s('Exercise: add 3 + 2 with the equations', [
        P('Individual · 2 minutes. Write A = 3 and B = 2 in binary, compute D₀, D₁ and D₂ with the GF(2) equations, and '
          'check that D = 5.'),
        M(r'D_0=A_0\oplus B_0,\quad D_1=A_1\oplus B_1\oplus(A_0\,\&\,B_0),\quad '
          r'D_2=(A_1\,\&\,B_1)\oplus\bigl((A_0\,\&\,B_0)\,\&\,(A_1\oplus B_1)\bigr)')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Hint: A₁A₀ = 11 and B₁B₀ = 10.', minutes=2,
        notes='Students who finish early can try 3 + 3, which needs both carries.'),
    s('Solution: add 3 + 2 with the equations', [
        C('A = 11, B = 10',
          'D₀ = 1 ⊕ 0                        = 1\n'
          'D₁ = 1 ⊕ 1 ⊕ (1 & 0)              = 0\n'
          'D₂ = (1 & 1) ⊕ ((1 & 0) & (1 ⊕ 1)) = 1 ⊕ 0 = 1', 18),
        P('D = D₂D₁D₀ = 101, which is 5. The same equations give the correct sum for all 16 pairs of 2-bit inputs.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='A whole cipher can be written this way, one output bit at a time.',
        minutes=1.5, notes='For 3 + 3: D₀ = 0, D₁ = 1 ⊕ 1 ⊕ 1 = 1, D₂ = 1 ⊕ (1 & 0) = 1, giving 110 = 6.'),
    s('A toy cipher written as GF(2) equations', [
        P('Now put the pieces together on a cipher small enough to break by hand. It has a 3-bit block p = p₂p₁p₀ and '
          'a 3-bit key k = k₂k₁k₀, and one S-box with the key added before and after it:'),
        M(r'c=S(p\oplus k)\oplus k'),
        T(['x'] + [format(x, '03b') for x in range(8)], [['S(x)'] + [format(v, '03b') for v in X.S3]],
          [152] + [88] * 8, mono=tuple(range(1, 9))),
        M(r'S:\quad y_0=x_0\oplus x_2\oplus x_1x_2,\qquad y_1=x_1\oplus x_0\oplus x_0x_2,\qquad '
          r'y_2=x_2\oplus x_1\oplus x_0x_1')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Each S-box output bit has degree 2: it contains one AND of two input bits.',
        minutes=2.5, notes='As in the adder, x₁x₂ means x₁ AND x₂. Check one column with the equations: x = 001 gives '
                           'y₀ = 1, y₁ = 1 and y₂ = 0, so S(001) = 011. Brute force would need only 8 trials here; the '
                           'toy shows the method, whose cost grows in a different way.'),
    s('One known pair gives three equations in the key', [
        P('The attacker knows the pair p = 000, c = 100. With p = 000 the S-box input is x = k, so c = S(k) ⊕ k. Bit by bit:'),
        C('SUBSTITUTE x = k INTO THE S-BOX EQUATIONS, THEN XOR WITH k',
          'c₀ = (k₀ ⊕ k₂ ⊕ k₁k₂) ⊕ k₀  =  k₂ ⊕ k₁k₂  =  0\n'
          'c₁ = (k₁ ⊕ k₀ ⊕ k₀k₂) ⊕ k₁  =  k₀ ⊕ k₀k₂  =  0\n'
          'c₂ = (k₂ ⊕ k₁ ⊕ k₀k₁) ⊕ k₂  =  k₁ ⊕ k₀k₁  =  1', 18),
        P('These are three equations in the key bits. They contain the products k₁k₂, k₀k₂ and k₀k₁, so they are '
          'not linear.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Every known pair adds three more equations in the same three key bits.',
        minutes=2.5, notes='The final XOR with k cancels one key bit in each line. For other plaintexts, substitute '
                           'x = p ⊕ k with the known p; the next slide lists the results.'),
    s('Linearize: three pairs, nine equations, six unknowns', [
        M(r'u=k_0k_1,\qquad v=k_0k_2,\qquad w=k_1k_2'),
        T(['Known pair (p, c)', 'From bit c₀', 'From bit c₁', 'From bit c₂'], ALG_ROWS, [220, 212, 212, 212],
          mono=(0, 1, 2, 3)),
        P('Why three pairs? With the key added just before a degree-2 S-box, any two pairs give six equations that '
          'never pin down all six unknowns. Nine equations for six unknowns: the system is overdetermined.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Each product becomes a new unknown, just like z₁ to z₅ modulo 17.',
        minutes=2.5, notes='For every pair of plaintexts, two pairs leave only 5 independent equations; '
                           'attack_examples.py checks this. The rows for 001 and 111 come from the same substitution '
                           'with x = p ⊕ k. Equation (4) repeats (1): overdetermined systems often contain such repeats.'),
    s('Solve over GF(2), then check', [
        C('SOLVE IN ORDER · EACH STEP USES ONE EQUATION',
          '(6)  u = 0\n'
          '(3)  k₁ ⊕ u = 1         →  k₁ = 1\n'
          '(9)  k₀ ⊕ u = 0         →  k₀ = 0\n'
          '(2)  k₀ ⊕ v = 0         →  v = 0\n'
          '(5)  k₀ ⊕ k₂ ⊕ v = 1    →  k₂ = 1\n'
          '(1)  k₂ ⊕ w = 0         →  w = 1', 17),
        P('Check: (4), (7) and (8) also hold, and the products agree with the key bits: u = k₀k₁ = 0, v = k₀k₂ = 0 and '
          'w = k₁k₂ = 1. So the key is k = k₂k₁k₀ = 110.')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='Linearization found the key from three known pairs, without trying keys.',
        minutes=3, notes='Re-encrypt to confirm: S(000 ⊕ 110) ⊕ 110 = S(110) ⊕ 110 = 010 ⊕ 110 = 100, the known c. A real '
                         'cipher needs the same steps with vastly more monomials, which the next two slides count.'),
    s('Defending against linearization', [
        B('Linearization turns every distinct monomial into a new unknown, so the attacker needs about as many equations '
          'as there are monomials.'),
        B('Defence: increase the number of monomials in the equations, through a <b>high algebraic degree</b> and '
          '<b>many distinct monomials</b>.'),
        B('Solving a system of n linear equations in n variables needs'),
        M(r'O(n^2)\ \text{memory},\qquad O(n^{2.80})\ \text{time (Strassen)},\qquad '
          r'O(n^{2.37})\ \text{time (Coppersmith–Winograd)}')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic', take='A strong cipher makes the linearized system too large to solve.',
        minutes=2.5, notes='Our toy systems had 5 and 6 monomials. A cipher with 128 key bits and high degree has '
                           'so many monomials that the linear system is out of reach; the next slide counts them.'),
    s('Why the degree matters: count the monomials', [
        P('Over GF(2), x² = x, so a monomial of degree d is a product of d different key bits. Suppose that a cipher with '
          '128 key bits had equations using every monomial up to degree d:'),
        T(['Degree d', 'Monomials N (unknowns)', 'Solving time (N to the 2.37)', 'Versus 2¹²⁸'], DEGREE_TABLE,
          [120, 320, 270, 146], hi=((5, 2), (5, 3))),
        Note('How N is counted: a degree-i monomial picks i of the 128 key bits, so N = C(128, 1) + C(128, 2) + … + '
             'C(128, d). For d\u00a0=\u00a02: N\u00a0=\u00a0128 + (128 × 127)/2 = 128 + 8,128 = 8,256. (Our toy: C(3,\u00a01) + C(3,\u00a02) = 6.)')],
        section='ALGEBRAIC ATTACKS', mode='Algebraic',
        take='The number of monomials explodes with the degree: high degree and dense equations are the defence.',
        minutes=2, notes='A strong cipher must push N so high that the linear system costs more than brute force. This '
                         'is an illustration, not a claim about a particular cipher: it assumes a dense system using every '
                         'monomial up to degree d, and the Coppersmith–Winograd exponent. A real attack would also need '
                         'about N independent equations, which for high degree means an enormous number of known pairs.'),
]

ddt_cells = tuple((1, j + 1) for j in range(16) if X.TOY_DIFF_ROW[j] == max(X.TOY_DIFF_ROW))
lin_rows = []
for x in range(16):
    lin_rows.append((x >> 3) & 1)
par = [X.parity(X.TOY_LIN_B & X.S[x]) for x in range(16)]
lin_eq = [1 if (x >> 3 & 1) != par[x] else 0 for x in range(16)]

statistical = [
    divider('04 / Statistical attacks*', ['Find a statistical correlation between plaintext and ciphertext, then recover '
            'the key.', '* This part is covered for understanding and will not be tested.'],
            'Differential and linear cryptanalysis explain why S-boxes and diffusion matter.',
            'STATISTICAL ATTACKS · NOT TESTED', 'Tell the class clearly that this part is not assessed. It motivates the '
            'design choices of DES and AES that they have already studied.'),
    s('Two powerful statistical attacks', [
        T(['Attack', 'History'], [
            ['Differential cryptanalysis', 'The NSA discovered it in the 1970s and kept it secret. IBM knew it as early '
             'as 1974 and also kept it secret. Eli Biham and Adi Shamir published it in 1990.'],
            ['Linear cryptanalysis', 'Mitsuru Matsui published it in 1993.']], [270, 586]),
        P('Basic idea: find a statistical correlation between the plaintext and the ciphertext, then use it to recover '
          'the key.')],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='IBM designed the DES S-boxes to resist an attack the public learned about only in 1990.', minutes=2,
        notes='The history explains why DES resists differential cryptanalysis so well: its designers knew the attack.'),
    s('Differential cryptanalysis: follow a difference', [
        D('pair'),
        B('Choose pairs of plaintexts with a fixed XOR difference ΔP = Pᵢ ⊕ Pᵢ′, where Pᵢ is chosen at random.'),
        B('If the output differences are not randomly distributed, differential cryptanalysis can be launched.')],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='It is a chosen-plaintext attack: the attacker chooses both plaintexts of each pair.', minutes=2.5,
        notes='For a strong cipher with n-bit blocks, every output difference should appear with probability about 2⁻ⁿ, '
              'for any input difference. The key cancels in ΔP when it is XORed into both inputs.'),
    s('A difference through one toy S-box', [
        P(f'Take the Lecture 02 toy S-box and the input difference Δx = {h(X.TOY_DIFF_IN, 1)}. For all 16 inputs x, count '
          f'the output differences S(x) ⊕ S(x ⊕ {h(X.TOY_DIFF_IN, 1)}):'),
        T(['Output difference'] + HEX16, [['Count (of 16)'] + [str(v) for v in X.TOY_DIFF_ROW]], [208] + [40.5] * 16,
          mono=tuple(range(1, 17)), hi=ddt_cells),
        P(f'Δy = {h(X.TOY_DIFF_OUT, 1)} occurs for 8 of the 16 inputs: probability 8/16 = 2⁻¹. A random 4-bit function '
          'would give each output difference with probability about 1/16.')],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='A large count like this is the weakness that differential cryptanalysis exploits.', minutes=3,
        notes=f'The counts always sum to 16 and are even, because x and x ⊕ Δx give the same output difference. The inputs '
              f'with output difference 2 are {", ".join(h(x, 1) for x in X.TOY_DIFF_PAIRS)}.'),
    s('From one S-box to the whole cipher', [
        M(r'\Delta P\to\Delta_1\to\Delta_2\to\Delta_3\to\cdots\to\Delta_{r-1}\to\Delta C\qquad'
          r'\text{with probability }p>2^{-n}'),
        B('A right pair follows the path. The key cancels from a difference, (x ⊕ k) ⊕ (x′ ⊕ k) = x ⊕ x′, so for a '
          'right pair we know every difference inside the cipher, but not the values.'),
        B('About 1/p chosen pairs give one right pair. Its difference entering the last round is Δᵣ₋₁.'),
        C('RECOVER LAST-ROUND KEY BITS',
          '1. Guess the key bits entering the active last-round S-boxes\n'
          '2. Undo the last round on both ciphertexts C and C′\n'
          '3. Keep the guess that most often gives the difference Δᵣ₋₁', 17)],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='Right pairs all vote for the correct guess; wrong pairs scatter. The first round works the same way from the plaintexts.',
        minutes=3,
        notes='The probability of a multi-round path is roughly the product of the S-box probabilities along it. That is '
              'why both the S-box and the number of S-boxes matter. Only the key bits entering the active S-boxes are '
              'guessed, for example 6 bits per DES S-box, so the search is small. We do not know which pairs are right; '
              'counting handles that, because right pairs always vote for the correct guess and wrong pairs spread their '
              'votes. The same test with a guessed first-round key starts from the plaintexts and checks for Δ₁.'),
    s('Example: a 3-round DES characteristic', [
        T(['Step', 'Difference', 'Probability'], [[a, b, c] for a, b, c in X.DES_CHARACTERISTIC], [330, 356, 170],
          mono=(1,)),
        P(f'Round 2 receives a zero difference, so its F output difference is zero with certainty. The whole path holds '
          f'with probability (14/64)² ≈ {X.DES_CHAR_PROB:.3f}.')],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='A good characteristic leaves some rounds with no active S-box at all.', minutes=2.5,
        notes='This is the characteristic in the reference deck’s figure, due to Biham and Shamir. Differences are in hex: '
              'left half, then right half. Round 1’s XOR with the left half cancels 00808200, so round 2 sees zero.'),
    s('How DES and AES resist differential cryptanalysis', [
        T(['Cipher', 'Against differential cryptanalysis'], [
            ['DES', 'Designed to resist the attack. It still needs 2⁴⁷ chosen plaintexts (a 3-round characteristic is in '
             'appendix A3).'],
            ['AES', 'Strong against the attack']], [180, 676]),
        T(['Defence', 'In AES'], [
            ['Strong S-box: a small maximal differential probability', '4/256 = 2⁻⁶ (the toy S-box: 8/16 = 2⁻¹)'],
            ['Diffusion: force the difference through many S-boxes', 'ShiftRows + MixColumns: at least 25 S-boxes in 4 '
             'rounds']], [430, 426]),
        Note('Where 4/256 comes from: using the AES S-box of Lecture 03, for each input difference Δx and output '
             'difference Δy count the inputs x (of 256) with S(x) ⊕ S(x ⊕ Δx) = Δy. The largest count, over all '
             'Δx ≠ 0 and all Δy, is 4. Example: Δx\u00a0=\u00a001, Δy\u00a0=\u00a01F holds for x = 00, 01, BC, BD, since '
             'S(00) ⊕ S(01) = 63 ⊕ 7C = 1F.')],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='So every 4-round AES path has probability at most (2⁻⁶)²⁵ = 2⁻¹⁵⁰.', minutes=3,
        notes='The AES maximum 4/256 is computed from the Lecture 03 S-box in attack_examples.py. The 25 S-boxes come from '
              'the MixColumns branch number of 5 (Lecture 03): two rounds activate at least 5 S-boxes, four rounds at '
              'least 25. 2⁻¹⁵⁰ is far below the 2⁻¹²⁸ of a random 128-bit block.'),
    s('Linear cryptanalysis: approximate with XOR', [
        P('Look for some input bits and output bits that are statistically correlated: a linear approximation that '
          'involves plaintext bits, ciphertext bits and key bits.'),
        M(r'k_a\oplus k_b\oplus\cdots=p_i\oplus p_j\oplus\cdots\oplus c_{i^\prime}\oplus c_{j^\prime}\oplus\cdots'
          r'\quad\text{with probability }p=0.5+x'),
        B('Here x is a small bias. After collecting about 1/x² plaintext–ciphertext pairs, the attacker can detect the '
          'bias and infer whether the key-bit XOR on the left is 0 or 1.'),
        B('This is another way to solve overdetermined nonlinear equations.')],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='Linear cryptanalysis is a known-plaintext attack: no chosen inputs are needed.', minutes=3,
        notes='The textbook’s version of the attack differs a little from this description, as the reference notes. '
              'A bias of x below 0.5 works too: then the parity is the opposite.'),
    s('A linear approximation of the toy S-box', [
        P('Write x = x₃x₂x₁x₀ and y = S(x) = y₃y₂y₁y₀. Compare the single input bit x₃ with the XOR of all four output '
          'bits, over the 16 inputs:'),
        T(['x'] + HEX16, [['x₃'] + [str(v) for v in lin_rows], ['y₃ ⊕ y₂ ⊕ y₁ ⊕ y₀'] + [str(v) for v in par],
                         ['x₃ ⊕ (y₃ ⊕ y₂ ⊕ y₁ ⊕ y₀)'] + [str(v) for v in lin_eq]],
          [256] + [37.5] * 16, mono=tuple(range(1, 17))),
        P(f'The last row is 1 for {sum(lin_eq)} of the 16 inputs: x₃ ⊕ y₃ ⊕ y₂ ⊕ y₁ ⊕ y₀ = 1 with probability '
          f'{sum(lin_eq)}/16 = 0.5 + 0.375. For the AES S-box, every linear approximation holds with probability within '
          '0.5 ± 2⁻⁴.')],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='The toy S-box has a huge bias of 0.375; the AES S-box keeps every bias within 2⁻⁴.', minutes=3,
        notes=f'This is one of the four strongest approximations of the toy S-box (each holds for 2 or 14 of the 16 '
              f'inputs): input mask {h(X.TOY_LIN_A, 1)}, output mask {h(X.TOY_LIN_B, 1)}. The attacker would search all '
              f'15 × 15 choices of input and output bits. The S-box values are those of Lecture 02. The AES bound, at '
              f'most 16 of 256 away from 128, is computed in attack_examples.py.'),
    s('From the S-box to a cipher equation', [
        P('Put the toy S-box in a one-round cipher with two 4-bit keys:'),
        M(r'c=S(p\oplus k^0)\oplus k^1,\qquad x=p\oplus k^0,\qquad y=c\oplus k^1'),
        C('THREE STEPS · THE S-BOX STEP IS FROM THE PREVIOUS SLIDE',
          '1. S-box       x₃ ⊕ y₃ ⊕ y₂ ⊕ y₁ ⊕ y₀ = 1     (14 of 16 inputs)\n'
          '2. Substitute  (p₃ ⊕ k⁰₃) ⊕ (c₃ ⊕ k¹₃) ⊕ (c₂ ⊕ k¹₂) ⊕ (c₁ ⊕ k¹₁) ⊕ (c₀ ⊕ k¹₀) = 1\n'
          '3. Sort        k⁰₃ ⊕ k¹₃ ⊕ k¹₂ ⊕ k¹₁ ⊕ k¹₀ ⊕ 1 = p₃ ⊕ c₃ ⊕ c₂ ⊕ c₁ ⊕ c₀', 16),
        P('Key bits on the left, known bits on the right: probability 14/16 = 0.5 + 3/8, under every one of the 256 '
          'keys. The key bits separate because the key is only ever XORed in.'),
        Note('Over many rounds, intermediate bits cancel (z ⊕ z = 0) and the biases multiply: m S-boxes give '
             '2ᵐ⁻¹ x₁x₂⋯xₘ. For AES, 25 S-boxes with bias at most 2⁻⁴ give at most 2²⁴ × 2⁻¹⁰⁰ = 2⁻⁷⁶, so 1/x² ≈ 2¹⁵².')],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='Approximate each S-box and let the XORs do the rest: the key bits collect on one side.', minutes=2,
        notes='Check step 2 against the slide before: x₃ = p₃ ⊕ k⁰₃ and yᵢ = cᵢ ⊕ k¹ᵢ. In GF(2), moving a term to the '
              'other side is the same as XORing it onto both sides. The bias rule (the piling-up lemma) treats the S-box '
              'approximations as independent, which is an assumption. Two toy S-boxes would give 2 × (3/8)² = 9/32. '
              '2¹⁵² pairs is more than brute force needs. attack_examples.py checks that the equation '
              'holds for exactly 14 of the 16 plaintexts under each of the 256 keys.'),
    s('Example: linear cryptanalysis of DES', [
        P('A 5-round DES linear approximation, holding with probability p = 0.519:'),
        C('PH, PL, CH, CL: LEFT AND RIGHT HALVES OF P AND C · Kᵢ: ROUND KEY i · BIT POSITIONS IN BRACKETS',
          'PH[15] ⊕ PL[7,18,24,27,28,29,30,31] ⊕ CH[15] ⊕ CL[7,18,24,27,28,29,30,31]\n'
          '   = K₁[42,43,45,46] ⊕ K₂[22] ⊕ K₄[22] ⊕ K₅[42,43,45,46]', 15),
        T(['Cipher', 'Against linear cryptanalysis'], [
            ['DES', '2⁴³ known plaintexts: less than exhaustive key search, although still extremely data-intensive'],
            ['AES', 'Strong against the attack']], [180, 676])],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='With p = 0.519 the bias is x = 0.019, so about 1/x² ≈ 2,800 pairs reveal this key parity.', minutes=2.5,
        notes='The approximation is from the reference deck, after Matsui. The full attack on 16-round DES needs 2⁴³ known '
              'plaintexts.'),
    s('How DES and AES resist linear cryptanalysis', [
        T(['Cipher', 'Against linear cryptanalysis'], [
            ['DES', '2⁴³ known plaintexts: less than exhaustive key search, although still extremely data-intensive (a '
             '5-round approximation is in appendix A4)'],
            ['AES', 'Strong against the attack']], [180, 676]),
        T(['Defence', 'In AES'], [
            ['Strong S-box: every approximation probability close to 0.5', 'Within 0.5 ± 2⁻⁴'],
            ['Diffusion: force the approximation through many S-boxes', 'At least 25 S-boxes in every 4-round linear '
             'approximation']], [456, 400])],
        section='STATISTICAL ATTACKS · NOT TESTED', mode='Statistical*',
        take='Important for block cipher design: the S-box (confusion) and diffusion.', minutes=2,
        notes='Both statistical attacks are resisted in the same way: a strong S-box gives confusion, and good diffusion '
              'spreads it over many S-boxes. Connect back to Lecture 02’s confusion and diffusion, and to the Lecture 03 '
              'MixColumns branch number.'),
    s('Attacks on block ciphers: summary', [
        T(['Attack', 'Data', 'Cost and lesson'], [
            ['Brute force', 't > k/n known pairs', 'At most 2ᵏ encryptions: the key must be long enough'],
            ['Meet in the middle', 'Two known pairs', 'About 2⁵⁷ for Double DES: two keys do not double the key length'],
            ['Algebraic', 'Known pairs give equations', 'Linearization; resist with high degree and many monomials'],
            ['Statistical*', 'Many chosen or known pairs', 'Differential and linear; resist with strong S-boxes and '
             'diffusion']], [220, 270, 366])],
        section='STATISTICAL ATTACKS · NOT TESTED', take='* Statistical attacks will not be tested.', minutes=2,
        notes='Close the block-cipher half of the lecture. After the break the target changes from a key to a collision.'),
]

# ======================================================================== PART 3
birthday_rows = [[str(q), f'{100 * p:.1f}%'] for q, p, _ in X.BIRTHDAY_ROWS if q in (10, 20, 23, 30, 50, 57)]
birthday_rows += [['100', '99.99997%'], ['366', '100%']]
approx_rows = [[str(q), f'{100 * p:.1f}%', f'{100 * a:.1f}%'] for q, p, a in X.BIRTHDAY_ROWS if q <= 57]
four = X.FOUR_PEOPLE

birthday = [
    divider('05 / The birthday problem', ['How many people must be in a room before two of them probably share a '
            'birthday?', 'The answer is surprisingly small.'], 'The same counting gives the cost of finding collisions.',
            'BIRTHDAY PROBLEM', 'Ask the room for a guess before revealing any numbers.'),
    s('How many people until two share a birthday?', [
        P('Choose people at random. Assume that birthdays are independent and uniformly distributed over 365 days. What '
          'is the probability that at least two of them share a birthday?'),
        T(['People', 'Probability of a shared birthday', 'Reason'], [
            ['366', '100%', 'Pigeonhole principle: 366 people, but only 365 days'],
            ['57', 'about 99%', 'Why so few?'], ['23', 'about 50%', 'Why so few?']], [160, 340, 356], hi=((3, 1),))],
        section='BIRTHDAY PROBLEM', mode='Birthday', take='Our intuition counts people; the right thing to count is pairs.',
        minutes=2, notes='This is also called the birthday paradox, although it is a surprise rather than a contradiction. '
                         'With 50 to 60 students in the room, a shared birthday is almost certain.'),
    s('Count pairs, not people', [
        M(r'\binom{23}{2}=\frac{23\times22}{2}=253\ \text{pairs of people}'),
        B('For each pair, the probability that their birthdays are the same is 1/365.'),
        B('The expected number of matching pairs is 253/365 ≈ 0.693, so even 23 people make a shared birthday '
          'reasonably likely.'),
        B(f'0.693 is an average count, not a probability: some groups have two or more matching pairs. The probability '
          f'of at least one match is {X.birthday(23):.3f} (computed on the next slides).')],
        section='BIRTHDAY PROBLEM', mode='Birthday', take='The number of pairs grows like n², which is why matches come early.',
        minutes=3, notes='The expected-count argument is the same one used for brute force and the meet-in-the-middle '
                         'attack. For the exact probability we need a different calculation. A group with two matching '
                         'pairs adds 2 to the average but counts only once in the probability, so the average is larger. '
                         'If asked about dependence: the pair events are not independent (if A = B and B ≠ C, then A ≠ C '
                         'with probability 1), but treating them as independent still gives 1 − (364/365)²⁵³ ≈ 0.500, '
                         'close to the exact value.'),
    s('Compute the probability that all birthdays differ', [
        P('It is easier to compute the probability p′ that all n birthdays are distinct. Then p = 1 − p′.'),
        T(['People', 'The newest person must avoid', 'p′, all birthdays distinct'], [
            ['2', '1 earlier birthday', '(365 − 1)/365'],
            ['3', '2 earlier birthdays', '(365 − 1)/365 × (365 − 2)/365'],
            ['n ≤ 365', 'n − 1 earlier birthdays', '(365 − 1)/365 × (365 − 2)/365 × ⋯ × (365 − n + 1)/365']],
          [150, 300, 406])],
        section='BIRTHDAY PROBLEM', mode='Birthday', take='Multiply, because each new birthday is chosen independently.',
        minutes=2.5, notes='Build the product one person at a time on the board. Each factor is the probability that the new '
                           'person avoids every birthday already taken.'),
    s('Exercise: four people', [
        P('Individual · 2 minutes. Four people are chosen at random. Compute the probability p′ that their birthdays are '
          'all different, and then the probability p that at least two of them share a birthday.'),
        C('USE', "p′ = (365 − 1)/365 × (365 − 2)/365 × (365 − 3)/365", 19)],
        section='BIRTHDAY PROBLEM', mode='Birthday', take='Hint: write each factor as a decimal first.', minutes=2,
        notes='A calculator helps. Students should get a p close to 1.6%.'),
    s('Solution: four people', [
        C('THREE FACTORS',
          f'364/365 × 363/365 × 362/365\n= 0.99726 × 0.99452 × 0.99178\n= {four:.5f}', 19),
        P(f'So p′ ≈ {four:.4f} and p = 1 − p′ ≈ {100 * (1 - four):.1f}%. With 23 people the same product gives '
          f'p′ ≈ {X.no_match(23, 365):.3f}, so p ≈ {100 * X.birthday(23):.1f}%.')],
        section='BIRTHDAY PROBLEM', mode='Birthday', take='Each new person adds more ways to match, so the product falls ever faster.',
        minutes=1.5, notes='The 23-person value is the product of 22 factors, computed in attack_examples.py.'),
    s('The general birthday problem', [
        P('There are M possible values. We generate Q values independently and uniformly at random. What is the '
          'probability p that at least two of them are identical?'),
        M(r"p'=\Bigl(1-\frac1M\Bigr)\Bigl(1-\frac2M\Bigr)\cdots\Bigl(1-\frac{Q-1}{M}\Bigr)="
          r"\prod_{i=1}^{Q-1}\Bigl(1-\frac iM\Bigr),\qquad p=1-p'"),
        P('Birthdays are the case M = 365. In cryptography the values are bit strings: M = 2ⁿ for n-bit values.')],
        section='BIRTHDAY PROBLEM', mode='Birthday', take='Replace 365 by M and the number of people by Q.', minutes=2,
        notes='Each factor 1 − i/M is (M − i)/M, the same as in the birthday table.'),
    s('Values of p for M = 365', [
        Two([T(['Q', 'p'], birthday_rows, [90, 200], mono=(1,), hi=((3, 0), (3, 1), (6, 0), (6, 1)))],
            [D('birthday_curve', height=300)], .32)],
        section='BIRTHDAY PROBLEM', mode='Birthday', take='The probability passes 50% at Q = 23 and 99% at Q = 57.',
        minutes=2.5, notes='The values are exact products, computed in attack_examples.py, and match the reference deck’s '
                           'table. The curve rises steeply between 10 and 50 people.'),
    s('An approximation for large M', [
        P('In cryptography M may be 2¹²⁸, 2²⁵⁶ or 2⁵¹², so the product is hard to compute directly. When Q ≪ M, '
          'every i/M is small, and for small x:'),
        M(r'1-x\approx e^{-x},\qquad\text{because}\qquad e^{-x}=1-x+\frac{x^2}{2!}-\frac{x^3}{3!}+\cdots'),
        M(r"\prod_{i=1}^{Q-1}\Bigl(1-\frac iM\Bigr)\approx\prod_{i=1}^{Q-1}e^{-i/M}=e^{-\sum_{i=1}^{Q-1}i/M}"
          r"=e^{-Q(Q-1)/(2M)}"),
        M(r'p\approx1-e^{-Q(Q-1)/(2M)}')],
        section='BIRTHDAY PROBLEM', mode='Birthday',
        take='For M = 365 it stays within about one percentage point of the exact p (appendix A5).',
        minutes=3, notes='The higher terms x²/2! and smaller are negligible when i/M is tiny, which is the case for every '
                         'factor when Q ≪ M.'),
    s('How close is the approximation?', [
        T(['Q', 'Exact p', 'Approximation 1 − e^(−Q(Q−1)/730)'], approx_rows, [180, 260, 416], mono=(1, 2)),
        P('Even for M = 365 the approximation stays within about one percentage point. For cryptographic sizes of M it '
          'is far more accurate.')],
        section='BIRTHDAY PROBLEM', mode='Birthday', take='The approximation slightly underestimates p, but has the right shape.',
        minutes=2, notes='730 = 2 × 365. Both columns are computed in attack_examples.py.'),
    s('Solve for Q: the square-root rule', [
        P('For a given probability p, solve the approximation for Q (using Q(Q − 1) ≈ Q²):'),
        M(r'Q\approx\sqrt{2M\ln\frac{1}{1-p}}'),
        M(r'p=0.5:\qquad Q\approx\sqrt{2\ln2}\,\sqrt M\approx1.18\sqrt M'),
        P(f'Check with birthdays: 1.18 × √365 ≈ {X.q_for(.5, 365):.1f}, close to the exact answer of 23.')],
        section='BIRTHDAY PROBLEM', mode='Birthday', take='About √M random samples already give an even chance of a repeat.',
        minutes=2.5, notes='Set 1 − p = e^(−Q²/(2M)) and take logarithms. √(2 ln 2) = 1.177.'),
    s('Birthday bounds for cryptographic sizes', [
        T(['Value size', 'M', 'Q for p = 0.5'], [
            ['64 bits', '2⁶⁴', '≈ 1.18 × 2³²'], ['128 bits', '2¹²⁸', '≈ 1.18 × 2⁶⁴'],
            ['256 bits', '2²⁵⁶', '≈ 1.18 × 2¹²⁸'], ['512 bits', '2⁵¹²', '≈ 1.18 × 2²⁵⁶']], [280, 260, 316]),
        P('Finding a repeat among n-bit values takes about 2^(n/2) samples, not 2ⁿ.')],
        section='BIRTHDAY PROBLEM', mode='Birthday', take='Halve the exponent: a repeat among n-bit values costs about 2^(n/2).',
        minutes=2, notes='These are the output-space sizes that the reference mentions: 2¹²⁸, 2²⁵⁶ and 2⁵¹².'),
]

attack = [
    divider('06 / The birthday attack', ['Use the birthday problem to find collisions of a function.'],
            'A collision costs about 1.18√M evaluations, far less than M.', 'BIRTHDAY ATTACK',
            'Hash functions, next in the course, are the main use of this attack.'),
    s('What is a collision?', [
        P('Consider a function f with three properties:'),
        B('f is easy to compute;'), B('f is difficult to invert;'),
        B('f is non-injective: different inputs can give the same output.'),
        P('A birthday attack seeks distinct inputs s₁ and s₂ such that f(s₁) = f(s₂). Such a pair is a <b>collision</b> '
          'for f.')],
        section='BIRTHDAY ATTACK', mode='Birthday', take='Collisions must exist when there are more inputs than outputs.',
        minutes=2, notes='“Difficult to invert” rules out the trivial method of choosing an output and computing two '
                         'inputs for it.'),
    s('Which functions have collisions?', [
        T(['Function, with a fixed and known 128-bit AES key a', 'Collision?'], [
            ['Example 1: f(x) = AES-128(a, x), for a 128-bit input x',
             'No. With a known key, AES can be decrypted, so f is a permutation: distinct inputs give distinct outputs.'],
            ['Example 2: f(x) = AES-128(a, x) ⊕ x',
             'Yes. It may be treated heuristically as a random-like function, so collisions exist.']], [390, 466]),
        P('The same contrast at toy size: the toy S-box S(x) is a permutation, but g(x) = S(x) ⊕ x takes only 14 '
          'distinct values.'),
        C('g(x) = S(x) ⊕ x  ·  4-BIT VALUES IN HEX', G_LINE, 17)],
        section='BIRTHDAY ATTACK', mode='Birthday', take='g(0) = g(E) = E and g(2) = g(7) = F: g has two collisions.',
        minutes=3, notes='Example 1 is injective because it is invertible: decrypt with key a. The XOR with x destroys '
                         'invertibility. g will be our function for the rest of the lecture.'),
    s('The direct birthday attack', [
        P('Suppose that f behaves like a random function whose output space contains M possible values.'),
        B('Evaluate f on about 1.18√M distinct inputs, storing every input–output pair.'),
        B('By the birthday problem, two of the outputs are equal with probability about 0.5: a collision.'),
        T(['Cost of the direct attack', 'General f', 'f(x) = AES-128(a, x) ⊕ x, M = 2¹²⁸'], [
            ['Computation', 'about 1.18√M evaluations of f', 'about 1.18 × 2⁶⁴ evaluations'],
            ['Memory', 'about 1.18√M input–output pairs', 'about 1.18 × 2⁶⁴ pairs']], [260, 300, 296])],
        section='BIRTHDAY ATTACK', mode='Birthday', take='Each new output is compared with all stored outputs, as in a sorted table.',
        minutes=3, notes='Storing 2⁶⁴ pairs of 32 bytes is about 6 × 10²⁰ bytes, far beyond any practical memory.'),
    s('Exercise: attack g directly', [
        P('Pairs · 3 minutes. Evaluate g(0), g(1), g(2), … in order, writing down each output, until an output repeats.'),
        C('g(x) = S(x) ⊕ x', G_LINE, 17),
        P('How many evaluations did you need? Compare your count with 1.18√16.')],
        section='BIRTHDAY ATTACK', mode='Birthday', take='Hint: keep the outputs in a list and check each new one against it.',
        minutes=3, notes='Here M = 16, so the 50% point is at about 4.7 evaluations.'),
    s('Solution: attack g directly', [
        T(['x'] + [str(i) for i in range(X.DIRECT['evaluations'])],
          [['g(x)'] + [h(v, 1) for _, v in X.DIRECT['trace']]], [170] + [85.75] * X.DIRECT['evaluations'],
          mono=tuple(range(1, 9)), hi=((1, X.DIRECT['x1'] + 1), (1, X.DIRECT['x2'] + 1))),
        P(f'The 8th evaluation repeats F: g({X.DIRECT["x1"]}) = g({X.DIRECT["x2"]}) = F, a collision. The estimate '
          f'1.18√16 ≈ 4.7 is where the chance reaches 50%; a single run can stop earlier or later.'),
        P('We stored 8 outputs. For M = 2¹²⁸ the same method stores about 2⁶⁴.')],
        section='BIRTHDAY ATTACK', mode='Birthday', take='The direct attack works, but its memory grows like √M.',
        minutes=2, notes='The other collision, g(0) = g(E), would be found if we evaluated in a different order.'),
    s('The memory problem', [
        P('Used directly, the birthday attack needs too much memory when the output space is large: 2¹²⁸, 2²⁵⁶ or even '
          'more in cryptography. Two methods reduce the memory:'),
        T(['Method', 'Memory', 'Note'], [
            ['Pollard’s rho method', 'almost zero', 'The computation cannot be parallelized'],
            ['Parallel collision search', 'some memory', 'P. C. van Oorschot and M. J. Wiener, Journal of Cryptology, '
             '1999']], [290, 196, 370]),
        P('For the rest of this lecture we study Pollard’s rho method.')],
        section='BIRTHDAY ATTACK', mode='Birthday', take='Next: find a collision while storing only two values.', minutes=2,
        notes='Parallel collision search is named for completeness, as in the reference; it is not developed here.'),
]

wiki_trace = X.WIKI['trace']; wiki_entry = X.WIKI['entry_trace']
rho_trace = X.RHO['trace']; rho_entry = X.RHO['entry_trace']
rxs = X.RHO['xs']; a_r, u_r = X.RHO['a'], X.RHO['u']

rho = [
    divider('07 / Pollard’s rho method', ['Find a collision with almost no memory.',
            'Follow the function until the sequence repeats itself.'], 'The tortoise and the hare find the repeat.',
            'POLLARD’S RHO', 'The method needs only the function and two stored values.'),
    s('Iterate the function: the sequence must cycle', [
        P('Let f : S → S, where S is finite and |S| = M. From a random starting point x₀, compute '
          'x₁ = f(x₀), x₂ = f(x₁), x₃ = f(x₂), …'),
        Two([D('rho', tail=[''] * 4, cycle=[''] * 6, r=9, index=False, notes=False, x0=70, y0=226, step=46,
               radius=62, height=240, side={0: 'start x₀', 3: 'xₐ₋₁', 4: 'entry xₐ', 9: 'xₐ₊ᵤ₋₁'})],
            [P('The sequence takes only finitely many values, so it eventually enters a cycle:'),
             M(r'x_{a+u}=x_a'),
             P('a is the index of the cycle entry and u is the cycle length. For a random-like f, the tail and the '
               'cycle each have length O(√M).')], .5)],
        section='POLLARD’S RHO', mode='Rho', take='The picture looks like the Greek letter ρ, which gives the method its name.',
        minutes=3, notes='Draw the tail and the loop by hand as well. The expected lengths are both O(√M), the birthday '
                         'bound again: the sequence repeats once a value is hit twice.'),
    s('Where is the collision?', [
        M(r'x_{a+u}=x_a\quad\Longrightarrow\quad f(x_{a+u-1})=f(x_{a-1})'),
        B('xₐ₋₁ is the last point of the tail, and xₐ₊ᵤ₋₁ is the last point of the cycle. Both map to the entry xₐ.'),
        B('If f is non-injective and the start x₀ is not already on the cycle (a ≥ 1), these two inputs are different: a '
          'collision.')],
        section='POLLARD’S RHO', mode='Rho', take='Find the cycle entry and you have found a collision.', minutes=2.5,
        notes='If x₀ happens to be on the cycle, a = 0 and there is no tail; choose another starting point.'),
    s('The tortoise and the hare', [
        P('The tortoise-and-hare algorithm finds the cycle, its entry point and its length. It moves two pointers along '
          'the sequence xᵢ₊₁ = f(xᵢ):'),
        T(['Pointer', 'At iteration i', 'Speed'], [
            ['Tortoise', 'at xᵢ', 'advances one position per iteration'],
            ['Hare', 'at x₂ᵢ', 'advances two positions per iteration']], [250, 250, 356]),
        P('Their indices differ by i. <b>Observation:</b> if xᵢ is on the cycle and i is a multiple of the cycle length '
          'u, then x₂ᵢ = xᵢ.')],
        section='POLLARD’S RHO', mode='Rho', take='Only two values are stored at any time.', minutes=2.5,
        notes='This is Floyd’s cycle-finding algorithm. The hare runs i steps further around the loop; when i is a multiple '
              'of u, it lands where the tortoise is.'),
    s('The three steps of the algorithm', [
        T(['Step', 'What to do', 'Result'], [
            ['1  Detect', 'Advance the tortoise xᵢ and the hare x₂ᵢ until x₂ᵢ = xᵢ',
             'Both are on the cycle, and i is a multiple of u'],
            ['2  Find the entry', 'Put one pointer at x₀ and one at xᵢ. Advance both one position at a time until '
             'xⱼ = xⱼ₊ᵢ', 'The first such j is the entry index a'],
            ['3  Find the length', 'From the entry, advance one pointer until it first returns to the entry',
             'The number of steps is u']], [200, 400, 256])],
        section='POLLARD’S RHO', mode='Rho',
        take='Step 2 works because xⱼ = xⱼ₊ᵢ once xⱼ is on the cycle, and i is a multiple of u.', minutes=2.5,
        notes='Before the entry, xⱼ is on the tail and xⱼ₊ᵢ is on the cycle, so they differ. At the entry both pointers '
              'are on the cycle, i apart, which is a whole number of laps.'),
    s('Trace the example 2, 0, 6, 3, 1, 6, 3, 1, …', [
        Two([D('rho', tail=['2', '0'], cycle=['6', '3', '1'], angle=0, x0=40, y0=96, step=70, radius=56, height=200,
               entry_label='entry x₂', start_label='x₀ = 2')],
            [P('Step 1: the tortoise moves 1 position and the hare 2 positions each iteration.'),
             T(['i'] + [str(i) for i, _, _ in wiki_trace],
               [['Tortoise xᵢ'] + [str(t) for _, t, _ in wiki_trace], ['Hare x₂ᵢ'] + [str(r) for _, _, r in wiki_trace]],
               [190] + [70] * len(wiki_trace), mono=(1, 2, 3), hi=((1, 3), (2, 3))),
             P(f'They meet at i = {X.WIKI["meet"]}, where both are at 3.')], .44)],
        section='POLLARD’S RHO', mode='Rho', take='i = 3 is a multiple of the cycle length, as the observation predicts.',
        minutes=3, notes='This is the reference deck’s example, from the Wikipedia illustration: x₀ = 2, then 0, 6, 3, 1, '
                         'and back to 6. Read x₆ = 3 from the sequence for the hare at i = 3.'),
    s('Find the entry, the length and the collision', [
        P('Step 2: one pointer at x₀ and one at x₃, both moving one position at a time.'),
        T(['j'] + [str(j) for j, _, _ in wiki_entry],
          [['xⱼ'] + [str(p) for _, p, _ in wiki_entry], ['xⱼ₊₃'] + [str(q) for _, _, q in wiki_entry]],
          [220] + [80] * len(wiki_entry), mono=(1, 2, 3), hi=((1, 3), (2, 3))),
        B(f'The first match is at j = {X.WIKI["a"]}: the entry is x₂ = 6. Step 3: 6 → 3 → 1 → 6, so u = {X.WIKI["u"]}.'),
        B('Collision: x₁ = 0 and x₄ = 1 both map to the entry 6, so f(0) = f(1) = 6.')],
        section='POLLARD’S RHO', mode='Rho', take='xₐ₋₁ and xₐ₊ᵤ₋₁ are x₁ and x₄: the last points before the entry.',
        minutes=2.5, notes='With a = 2 and u = 3: xₐ₋₁ = x₁ and xₐ₊ᵤ₋₁ = x₄.'),
    s('Exercise: Pollard’s rho on g', [
        P('Pairs · 5 minutes. Start at x₀ = 1 and iterate g(x) = S(x) ⊕ x.'),
        C('g(x) = S(x) ⊕ x', G_LINE, 17),
        P('(1) Run the tortoise and the hare until they meet. (2) Find the entry index a and the cycle length u. '
          '(3) Write down the collision.')],
        section='POLLARD’S RHO', mode='Rho', take='Hint: first write out x₀, x₁, x₂, … until a value repeats.', minutes=4,
        notes='Writing out the sequence first makes the hare easy: x₂ᵢ is read from the list. The direct attack found '
              'g(2) = g(7); students should find the same collision.'),
    s('Solution: the sequence and step 1', [
        D('rho', tail=[h(v, 1) for v in rxs[:a_r]], cycle=[h(v, 1) for v in rxs[a_r:a_r + u_r]], angle=0, x0=40,
          y0=96, step=64, radius=56, mark=True, height=206, entry_label='entry x₇', start_label='x₀ = 1'),
        T(['i'] + [str(i) for i, _, _ in rho_trace],
          [['Tortoise xᵢ'] + [h(t, 1) for _, t, _ in rho_trace], ['Hare x₂ᵢ'] + [h(r, 1) for _, _, r in rho_trace]],
          [200] + [82] * len(rho_trace), mono=tuple(range(1, 9)), hi=((1, 8), (2, 8)))],
        section='POLLARD’S RHO', mode='Rho', take=f'The tortoise and the hare meet at i = {X.RHO["meet"]}, where both are at 8.', minutes=2.5,
        notes='The sequence is 1, 5, A, C, 9, 3, 2, then the cycle F, 8, B, 7. Read the hare from it: x₂ = A, x₄ = 9, '
              'x₆ = 2, x₈ = 8, x₁₀ = 7, x₁₂ = 8, x₁₄ = 7, x₁₆ = 8. The two circled nodes are the collision inputs found on '
              'the next slide.'),
    s('Solution: entry, length and collision', [
        T(['j'] + [str(j) for j, _, _ in rho_entry],
          [['xⱼ'] + [h(p, 1) for _, p, _ in rho_entry], ['xⱼ₊₈'] + [h(q, 1) for _, _, q in rho_entry]],
          [176] + [85] * len(rho_entry), mono=tuple(range(1, 9)), hi=((1, 8), (2, 8))),
        B(f'The first match is at j = {a_r}: the entry is x₇ = F. Step 3: F → 8 → B → 7 → F, so u = {u_r}, and 8 is a '
          f'multiple of 4.'),
        B(f'Collision: x₆ = {h(X.RHO["collision"][0], 1)} and x₁₀ = {h(X.RHO["collision"][1], 1)} both map to F, so '
          f'g(2) = g(7) = F.'),
        P('This is the collision that the direct attack found, but the rho method stored only two values at a time.')],
        section='POLLARD’S RHO', mode='Rho', take='xₐ₋₁ = x₆ and xₐ₊ᵤ₋₁ = x₁₀: the last tail point and the last cycle point.',
        minutes=2.5, notes='Count the evaluations of g: 8 tortoise and 16 hare steps for step 1, then 14 more for step 2, '
                           'compared with 8 for the direct attack. That is the constant-factor cost.'),
    s('Rho versus the direct birthday attack', [
        T(['', 'Direct birthday attack', 'Pollard’s rho method'], [
            ['Evaluations of f', 'about 1.18√M', 'O(√M): more, by a constant factor'],
            ['Memory', 'about 1.18√M input–output pairs', 'almost zero: two pointers'],
            ['Limitation', 'The memory is too large for big M', 'The basic method cannot be parallelized']],
          [210, 323, 323])],
        section='POLLARD’S RHO', mode='Rho', take='Rho trades a constant factor in time for almost all of the memory.',
        minutes=2, notes='Parallel collision search, named earlier, recovers parallelism with some memory.'),
    s('Summary', [
        T(['Topic', 'Key result'], [
            ['Brute force', 'At most 2ᵏ trials; t > k/n known pairs identify the key'],
            ['Meet in the middle', 'Double DES falls in about 2⁵⁷ operations, with 2⁵⁶ memory and two pairs'],
            ['Algebraic attacks', 'A cipher is an overdetermined system; linearization must cost more than brute force'],
            ['Statistical attacks*', 'Differential and linear cryptanalysis; resisted by strong S-boxes and diffusion'],
            ['Birthday problem', 'About 1.18√M samples give a repeated value with probability 0.5'],
            ['Birthday attack', 'A collision in about 1.18√M evaluations; Pollard’s rho removes the memory cost']],
          [260, 596])],
        section='SUMMARY', take='* Statistical attacks will not be tested.', minutes=3,
        notes='The birthday bound returns with hash functions: an n-bit hash has collisions after about 2^(n/2) '
              'evaluations.'),
]


# Part 3 pacing: the exercises are short and the trace slides are read together, so trim the estimates.
PART2_MINUTES = {
    'Brute force finds the solution': 2, 'Solve the linear system modulo 17': 3,
    'Exercise: check the other three equations': 1.5, 'Solution: check the other three equations': 1,
    'A cipher is a system of equations': 2, 'Exercise: add 3 + 2 with the equations': 1.5,
    'Solution: add 3 + 2 with the equations': 1,
    'Linear cryptanalysis: approximate with XOR': 2.5, 'Two powerful statistical attacks': 1,
    'A difference through one toy S-box': 2.5, 'A linear approximation of the toy S-box': 2.5,
    'Attacks on block ciphers: summary': 1.5,
}
for item in algebraic + statistical:
    item['minutes'] = PART2_MINUTES.get(item['title'], item['minutes'])
DES_EXAMPLES = [x for x in statistical if x['title'] in ('Example: a 3-round DES characteristic',
                                                         'Example: linear cryptanalysis of DES')]
assert len(DES_EXAMPLES) == 2
for x in DES_EXAMPLES:
    statistical.remove(x)
    x.update(section='APPENDIX', minutes=0, mode='')
PART3_MINUTES = {
    'Count pairs, not people': 2.5, 'Compute the probability that all birthdays differ': 2,
    'Exercise: four people': 1.5, 'Solution: four people': 1, 'An approximation for large M': 2.5,
    'Solve for Q: the square-root rule': 2, 'Birthday bounds for cryptographic sizes': 1.5,
    'Which functions have collisions?': 2.5, 'The direct birthday attack': 2.5, 'Exercise: attack g directly': 2,
    'Solution: attack g directly': 1.5, 'The memory problem': 1.5,
    'Iterate the function: the sequence must cycle': 2.5, 'Where is the collision?': 2, 'The tortoise and the hare': 2,
    'The three steps of the algorithm': 2, 'Trace the example 2, 0, 6, 3, 1, 6, 3, 1, …': 2.5,
    'Find the entry, the length and the collision': 2, 'Solution: entry, length and collision': 2,
    'Rho versus the direct birthday attack': 1.5, 'Summary': 2.5,
}
for item in birthday + attack + rho:
    item['minutes'] = PART3_MINUTES.get(item['title'], item['minutes'])
APPROX_SLIDE = next(x for x in birthday if x['title'] == 'How close is the approximation?')
birthday.remove(APPROX_SLIDE)
APPROX_SLIDE.update(section='APPENDIX', minutes=0, mode='')


def add_part(items, label, minutes, start):
    first = len(slides) + 1; items = deepcopy(items)
    raw = sum(x['minutes'] for x in items)
    for x in items:
        x['minutes'] = x['minutes'] * minutes / raw
        slides.append(x)
    SESSION_PLAN.append(dict(kind='teaching', start=start, minutes=minutes, label=label, slides=[first, len(slides)],
                             raw_minutes=raw))


def add_break(number, start, nxt):
    n = len(slides) + 1
    slides.append(slide(f'Break {number} / 15 minutes', [P(nxt)], section=f'BREAK 0{number}', kind='divider',
                        take='The lecture continues after the break.', minutes=15, notes='Fifteen-minute break.'))
    SESSION_PLAN.append(dict(kind='break', start=start, minutes=15, label=f'Break {number}', slides=[n, n]))


add_part([cover] + intro + brute + mitm, 'Brute force and the meet-in-the-middle attack', 60, '0:00')
add_break(1, '1:00', 'Next: algebraic attacks and linearization, then the statistical attacks*.')
add_part(algebraic + statistical, 'Algebraic attacks and statistical attacks*', 60, '1:15')
add_break(2, '2:15', 'Next: the birthday problem, the birthday attack and Pollard’s rho method.')
add_part(birthday + attack + rho, 'The birthday problem, the birthday attack and Pollard’s rho method', 60, '2:30')
MAIN_COUNT = len(slides)

missing_notes = [x['title'] for x in slides if not x['notes']]
assert not missing_notes, missing_notes

# ============================================================== APPENDIX
toy_rows = [[f'{k:X}', f'{(k << 4 | k):02X}', f'{X.round_keys(k)[1]:02X}', f'{X.round_keys(k)[2]:02X}'] for k in (0x2, 0x5, 0xA)]
appendix = [
    slide('The 8-bit toy cipher T', [
        P('T has an 8-bit block and a 4-bit key k. It uses the Lecture 02 toy S-box on each 4-bit half of a byte, and '
          'three round keys made from k:'),
        M(r'T_k(x)=S\bigl(R_3(S(x\oplus K_0))\oplus K_1\bigr)\oplus K_2,\qquad '
          r'K_0=k\|k,\quad K_1=K_0\oplus\mathtt{5A},\quad K_2=R_3(K_0)'),
        T(['x'] + HEX16, [['S(x)'] + [f'{v:X}' for v in X.S]], [100] + [47.25] * 16, mono=tuple(range(1, 17))),
        P('R₃ rotates a byte left by 3 bits. Double T encrypts with T under K₁ and then under K₂. T is a teaching example, '
          'not a secure cipher.')],
        section='APPENDIX', minutes=0,
        notes='Over every key and plaintext, T passes 0.065 wrong keys per known pair (random estimate 15/256 = 0.059), '
              'and Double T passes 0.99 wrong key pairs (255/256 = 0.996).'),
    slide('Solving the linear system: every step', [
        C('MODULO 17',
          '(9) − (7):        3z₄ = 15                      z₄ = 5\n'
          '(8) − 2·(6):      z₂ − z₅ ≡ 9 − 32 = −23 ≡ 11\n'
          '(10) − (6):       z₂ + 4z₅ ≡ 11 − 16 = −5 ≡ 12\n'
          'subtract:         5z₅ ≡ 12 − 11 = 1              z₅ = 5⁻¹ = 7\n'
          'from z₂ − z₅ ≡ 11: z₂ ≡ 11 + 7 = 18 ≡ 1\n'
          'from (6):         z₁ ≡ 16 − 1 − 7 = 8\n'
          'from (7):         z₃ ≡ 1 − 8 − 5 − 7 = −19 ≡ 15', 16),
        P('Consistency: z₄² = 25 ≡ 8 = z₁, z₄z₅ = 35 ≡ 1 = z₂ and z₅² = 49 ≡ 15 = z₃, so (x, y) = (5, 7).')],
        section='APPENDIX', minutes=0, notes='The general Gaussian elimination is in attack_examples.py.'),
    slide('Every value used in the rho examples', [
        C('g(x) = S(x) ⊕ x', G_LINE, 17),
        T(['Sequence', 'Values', 'a', 'u', 'Collision'], [
            ['Reference example, x₀ = 2', ', '.join(str(v) for v in X.WIKI['xs']) + ', …', str(X.WIKI['a']),
             str(X.WIKI['u']), 'f(0) = f(1) = 6'],
            ['g, x₀ = 1', ', '.join(h(v, 1) for v in X.RHO['xs']) + ', …', str(a_r), str(u_r), 'g(2) = g(7) = F']],
          [240, 356, 60, 60, 140], mono=(1,))],
        section='APPENDIX', minutes=0, notes='The tortoise-and-hare traces are computed by attack_examples.tortoise_hare.'),
]
appendix[2:2] = DES_EXAMPLES + [APPROX_SLIDE]
for i, x in enumerate(appendix, 1):
    x['title'] = f'A{i} / ' + x['title']
    slides.append(x)
APPENDIX_LABELS = {x['title'].split(' / ', 1)[1]: x['title'].split(' / ', 1)[0] for x in appendix}
assert APPENDIX_LABELS['Example: a 3-round DES characteristic'] == 'A3'
assert APPENDIX_LABELS['Example: linear cryptanalysis of DES'] == 'A4'
assert APPENDIX_LABELS['How close is the approximation?'] == 'A5'

assert abs(sum(x['minutes'] for x in slides[:MAIN_COUNT]) - 210) < 1e-6
