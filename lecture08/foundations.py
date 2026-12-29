"""Lecture 08, hours one and two. Based on Wu Hongjun, MH4311 Lecture 12, pp. 5–25.

Examples use small integers to explain the RSA primitive and its correctness.
The file example uses a separate, standard encryption scheme in the third hour.
"""
from deck_schema import slide, P, B, M, T, D, Two, C

slides = []
section = 'PUBLIC-KEY ENCRYPTION'
mode = 'Public keys'


def page(title, blocks, take, notes, minutes=2, kind='normal'):
    slides.append(slide(title, blocks, section=section, mode=mode, take=take,
                        notes=notes, minutes=minutes, kind=kind))


def pause(number, resume, note):
    slides.append(slide(f'Break {number}', [P(resume)], kind='break',
                        section=f'BREAK {number}', minutes=15, notes=note))


slides.append(slide('Public-key cryptography and RSA', section='LECTURE 08', kind='cover',
                    minutes=1, notes='Ask who had to know the AES key in Lecture 07. '
                    'Keep Alice as sender and Bob as recipient throughout the file example.'))

page('How can Alice send Bob a private file?', [
    P('Alice has a 1 MiB research report. Bob is due to review it tomorrow. He is offline, and the two '
      'have never exchanged a secret key.'),
    T(['What Alice has', 'What Bob has'], [
        ['The report and an authenticated copy of Bob’s public encryption key',
         'His own public key and the corresponding private key'],
        ['Software that can encrypt the report with AES-GCM',
         'The same software, but no shared AES key yet']], [1, 1]),
    P('Can Alice prepare everything Bob needs in a single delivery?')],
    'The first decision is how to get a fresh file key to Bob.',
    'Have students list what must stay confidential. The report size will matter later. '
    'For now assume the directory has correctly identified Bob’s key.')

page('One file, three questions', [
    T(['Time', 'Question', 'What you will do'], [
        ['6:30–7:30 pm', 'Whose key does Alice need?', 'Trace the delivery and practise modular arithmetic.'],
        ['7:45–8:45 pm', 'Why does RSA decryption work?', 'Calculate an example and prove the result for every valid input.'],
        ['9:00–10:00 pm', 'How does Bob open the file?', 'Combine RSA-OAEP with AES-GCM and identify each field Alice sends.']],
      [159, 289, 408]),
    P('Each hour includes a calculation or a design decision. The two breaks last 15 minutes each.')],
    'We will return to the same report after working through the mathematics.',
    'Distinguish the live exercise values from the real file transfer. Keep the report example visible on the board.', 1)

page('AES-GCM still needs a shared key', [
    P('Recall the authenticated encryption interface from Lecture 07. Alice encrypts the report P with '
      'a fresh file key K, a nonce N and associated data A.'),
    M(r'(C,T)=\operatorname{Enc}_{K}(N,A,P)'),
    M(r'\operatorname{Dec}_{K}(N,A,C,T)=P\quad\text{for a valid delivery}'),
    P('Bob needs the same K, N and A to verify the tag T and recover the plaintext. The file name could '
      'be public associated data if the application specifies its exact encoding.')],
    'The file key must stay secret. Bob also needs the nonce and the authenticated metadata.',
    'Use the same letters as in Lecture 07. Decoding a valid encryption returns P. Failed verification releases no plaintext. '
    'If the file name is sensitive, include it inside the encrypted file instead.')

page('A separate secret for every pair', [
    P('Suppose every pair in a class of u people meets privately to arrange a unique shared key. '
      'How many distinct keys will the class need?'),
    M(r'\binom{u}{2}=\frac{u(u-1)}{2}'),
    T(['People', 'Distinct pairwise keys', 'Keys each person holds'], [
        ['10', '45', '9'], ['100', '4,950', '99']], [1, 2, 2]),
    P('Each recipient can publish one public encryption key in a trusted directory.')],
    'The count assumes independent pairwise secrets.',
    'Count Alice and Bob only once. A central key service would change the assumptions. '
    'An authenticated directory replaces many private meetings with a public-key distribution problem.')

page('Bob publishes one encryption key', [
    P('Alice obtains Bob’s public key from a trusted directory. Bob keeps the corresponding private key on his device.'),
    D('delivery')],
    'Alice can prepare the delivery while Bob is offline.',
    'Point to the owner of each key. The public key may travel through the directory. The private key stays with Bob. '
    'Ask what changes when a second sender wants to send Bob a different file.', 3)

page('How does Alice recognise Bob’s key?', [
    P('A directory entry needs a trustworthy link between a person and a public key. '
      'Alice checks this link before encrypting anything for Bob.'),
    T(['Question', 'Evidence Alice can use'], [
        ['Who is the recipient?', 'Bob’s verified institutional identity.'],
        ['Which key belongs to Bob?', 'An authenticated directory entry, or a key fingerprint confirmed through a trusted channel.'],
        ['Is that key usable today?', 'Current validity, status and permission to use it for encryption.']], [290, 566]),
    P('The directory can be public. Alice must still have a reason to trust its answers.')],
    'Check the recipient and the permitted use of the key before encryption.',
    'Connect this to the trusted checksum in Lecture 06. Reading a fingerprint from the same unverified source supplies no independent confirmation. '
    'Leave certificate processing for the later PKI lecture.')

page('Three operations define public-key encryption', [
    P('Bob generates a pair of keys. Alice uses the public one with fresh randomness r. '
      'Bob uses his private key to decrypt.'),
    M(r'\begin{aligned}(pk_B,sk_B)&\leftarrow\operatorname{KeyGen}()\\'
      r'c&\leftarrow\operatorname{Enc}(pk_B,m,r)\\'
      r'm&=\operatorname{Dec}(sk_B,c)\end{aligned}'),
    P('For a correctly generated key pair, decryption must recover every permitted message from its valid encryption. '
      'A scheme can also signal failure on invalid inputs.')],
    'Correctness is the promise that an honestly encrypted message comes back intact.',
    'Read r as randomness internal to encryption. It is separate from the file nonce. '
    'Later the class will see the deterministic RSA calculation inside a randomised encryption scheme.', 3)

page('Who can read the file? Who sent it?', [
    T(['Mechanism', 'Keys', 'Main question'], [
        ['Symmetric encryption', 'Alice and Bob share a secret.', 'Who can read the data?'],
        ['Message authentication code', 'Alice and Bob share a secret.', 'Did someone with that key authenticate these bytes?'],
        ['Public-key encryption', 'Alice uses Bob’s public key. Bob decrypts with his private key.', 'Who can open the delivery?'],
        ['Digital signature', 'A signer holds a private key. Verifiers use a public key.', 'Can others verify the signer’s approval of these bytes?']],
      [220, 318, 318]),
    P('Anyone with Bob’s public key can encrypt for him. Successful decryption alone leaves the sender’s identity open.')],
    'A later lecture will cover digital signatures.',
    'Ask whether another colleague could also send an encrypted file to Bob. Emphasise that a valid tag under a sender-chosen '
    'file key does not establish Alice’s identity. Leave the construction of signatures for later.', 3)

page('Two jobs in one delivery', [
    P('Alice chooses a fresh AES key K. She can now divide the work between two encryption schemes.'),
    T(['Input', 'Alice’s operation', 'Bob’s operation'], [
        ['1 MiB report', 'Use AES-GCM with K to encrypt the report and produce a tag.',
         'Use K to check the tag and recover the report.'],
        ['Short file key K', 'Use RSA-OAEP with Bob’s public key to encrypt K.',
         'Use his private key to recover K first.']], [175, 350, 331]),
    P('Which operation must Bob complete before he can check the report?')],
    'Hybrid encryption uses public-key encryption for a short key and symmetric encryption for the file.',
    'Trace the two rows in reverse order on Bob’s side. Return to this table during the last hour to supply the precise fields '
    'and the OAEP message length limit.')

section, mode = 'MODULAR ARITHMETIC', 'Arithmetic'
page('01 / Arithmetic for RSA', [
    P('How do we undo multiplication modulo an integer?'),
    P('When does raising a number to a power give 1?'),
    P('When do two remainders determine a unique number?')],
    'These three questions lead to the private exponent and the proof of correctness.',
    'Use Lecture 03 as a quick retrieval exercise. The new ideas are the totient, the exponent identities and CRT uniqueness.',
    .5, 'divider')

page('Congruence and the remainder', [
    P('Two integers are congruent modulo n when their difference is a multiple of n.'),
    M(r'a\equiv b\pmod n\quad\Longleftrightarrow\quad n\mid(a-b)'),
    T(['Integer', 'Division by 15', 'Remainder'], [
        ['−7', '−7 = (−1) × 15 + 8', '8'], ['8', '8 = 0 × 15 + 8', '8'], ['23', '23 = 1 × 15 + 8', '8']], [1, 2, 1]),
    P('The chosen representative lies between 0 and n − 1. Here all three integers have representative 8.')],
    'The congruence symbol compares integers. The remainder operation returns a single representative.',
    'Point to the negative example. We will convert a negative coefficient into a positive private exponent in the next hour.')

page('An inverse makes the product equal to 1', [
    P('For n greater than 1, an inverse of a modulo n exists exactly when gcd(a, n) = 1. '
      'Recall the Bézout identity from Lecture 03.'),
    M(r'au+nv=1\quad\Longrightarrow\quad au\equiv1\pmod n'),
    P('Take the pair 19 and 45 from the AES lecture.'),
    M(r'19\cdot19-45\cdot8=1\quad\Longrightarrow\quad 19^{-1}\equiv19\pmod{45}'),
    P('The coefficient of 19 supplies its inverse modulo 45. The coefficient of 45 gives its inverse modulo 19.')],
    'Read the coefficient of the number you want to invert.',
    'Students sometimes read the exponent −1 as an ordinary fraction. Ask them to verify the answer by multiplication. '
    'The second inverse is −8 ≡ 11 modulo 19.')

page('Exercise 1 / Find an inverse', [
    P('Find the inverse of 5 modulo 18. Give your answer in the interval from 0 to 17.'),
    T(['Euclidean division', 'Remainder'], [
        ['18 = 3 × 5 + 3', '3'], ['5 = 1 × 3 + 2', '2'], ['3 = 1 × 2 + 1', '1']], [3, 1]),
    B('Work backwards to express 1 as a combination of 5 and 18.'),
    B('Read off the inverse and check the product.')],
    'Individual work · 3 minutes',
    'Allow three minutes. If the class stalls, start with 1 = 3 − 2 and substitute for 2 first.', 3)

page('Solution 1 / The inverse is 11', [
    P('Substitute from the last division to the first.'),
    M(r'\begin{aligned}1&=3-2=3-(5-3)\\'
      r'&=2\cdot3-5=2(18-3\cdot5)-5\\'
      r'&=2\cdot18-7\cdot5\end{aligned}'),
    P('The coefficient of 5 is −7. Add 18 to choose the representative 11.'),
    M(r'5\cdot11=55=3\cdot18+1')],
    'An inverse can have many integer representatives. They all give the same remainder.',
    'Check that a coefficient of −7 is already mathematically correct. The requested interval selects 11.')

page('Reduce large powers as you go', [
    P('To evaluate a power modulo n, reduce intermediate products after each multiplication. '
      'For example, find the remainder of 7 raised to the fifth power modulo 15.'),
    T(['Power', 'Calculation', 'Remainder'], [
        ['1', '7', '7'], ['2', '7 × 7 = 49', '4'], ['4', '4 × 4 = 16', '1'], ['5', '1 × 7 = 7', '7']], [1, 2, 1]),
    M(r'7^5\equiv(7^2)^2\cdot7\equiv4^2\cdot7\equiv7\pmod{15}')],
    'Squaring doubles the exponent. Multiplying powers with the same base adds their exponents.',
    'Have students identify the saved remainder in each row. We will use the same table for the worked RSA example.')

page('Which residues have inverses?', [
    P('Euler’s totient φ(n) counts the residues from 0 through n − 1 that are coprime to n. '
      'For n greater than 1 these are exactly the invertible residues, also called units.'),
    T(['n', 'Invertible residues', 'φ(n)'], [
        ['6', '1, 5', '2'], ['7', '1, 2, 3, 4, 5, 6', '6'], ['12', '1, 5, 7, 11', '4'],
        ['15', '1, 2, 4, 7, 8, 11, 13, 14', '8']], [1, 5, 1]),
    M(r'\text{For a prime }p,\qquad\varphi(p)=p-1.')],
    'Every nonzero residue modulo a prime has a multiplicative inverse.',
    'Ask why 3 and 5 are missing from the last row. Have students compare the number of remaining entries with φ(15).')

page('The totient of a product of two primes', [
    P('For distinct primes p and q, count from 1 to pq and remove multiples of p or q.'),
    T(['Counting step', 'General count', 'For p = 3 and q = 5'], [
        ['Start with all integers', 'pq', '15'], ['Remove multiples of p', '−q', '−5'],
        ['Remove multiples of q', '−p', '−3'], ['Restore pq, counted twice', '+1', '+1']], [355, 220, 281]),
    M(r'\varphi(pq)=pq-q-p+1=(p-1)(q-1)'),
    P('For 15 we obtain 2 × 4 = 8, as in the previous table.')],
    'The two lists of multiples share exactly one entry in this range.',
    'Write 3, 6, 9, 12, 15 and 5, 10, 15 on the board. Circle the two copies of 15 and ask how to count it once.', 3)

page('Euler’s theorem', [
    P('Take an integer n greater than 1. For any integer a coprime to n, raising a to the totient of n '
      'gives remainder 1.'),
    M(r'\gcd(a,n)=1\quad\Longrightarrow\quad a^{\varphi(n)}\equiv1\pmod n'),
    P('Take a = 2 and n = 15. The condition holds, and φ(15) = 8.'),
    M(r'2^8=256=17\cdot15+1'),
    P('What happens if a = 3? Then every positive power of 3 is divisible by 3, so its remainder modulo 15 cannot be 1.')],
    'Check the gcd before using Euler’s theorem.',
    'The first computation illustrates the theorem. The second shows why its hypothesis matters. '
    'The RSA proof later covers both kinds of input.', 3)

page('Removing complete blocks from an exponent', [
    P('To evaluate 2 raised to the power 27 modulo 15, split the exponent into blocks of length φ(15) = 8.'),
    M(r'27=3\cdot8+3'),
    M(r'2^{27}=(2^8)^3\cdot2^3\equiv1^3\cdot8\equiv8\pmod{15}'),
    P('For a coprime base a, each complete block contributes a factor of 1.'),
    M(r'a^{t\varphi(n)+r}\equiv a^r\pmod n\qquad(t,r\geq0)')],
    'In RSA we want the exponent after decryption to leave a remainder of 1.',
    'Underline 27 in the exponent and 15 as the modulus. Ask what a remainder of 1 in the exponent would give. '
    'Students should say the original base, reduced modulo n.', 2.5)

page('Fermat’s little theorem', [
    P('When the modulus p is prime, every integer a with nonzero remainder modulo p is coprime to p. '
      'Substitute φ(p) = p − 1 into Euler’s theorem.'),
    M(r'p\nmid a\quad\Longrightarrow\quad a^{p-1}\equiv1\pmod p'),
    T(['Base modulo 5', 'Fourth power modulo 5', 'Fifth power modulo 5'], [
        ['2', '16 mod 5 = 1', '32 mod 5 = 2'],
        ['0', '0', '0']], [1, 1, 1]),
    M(r'a^p\equiv a\pmod p\qquad\text{for every integer }a')],
    'The zero case follows directly because every positive power of zero is zero.',
    'For a nonzero remainder multiply the first congruence by a. For a zero remainder, evaluate the two sides directly. '
    'These are exactly the two branches in the RSA proof.', 3)

section = 'CHINESE REMAINDER THEOREM'
page('Two remainders identify one number', [
    P('A number x between 0 and 14 leaves remainder 2 modulo 3 and remainder 3 modulo 5. '
      'Where do its row and column intersect?'),
    D('residues'),
    P('The intersection is 8. Adding 15 preserves both remainders.')],
    'Each number from 0 through 14 occupies exactly one cell.',
    'Read the table first by row, then by column. Have students verify that 23 and −7 both occupy the same cell as 8.', 3)

page('Why the two remainders are enough', [
    P('The Chinese remainder theorem (CRT) says that one pair of remainders modulo coprime p and q '
      'determines exactly one residue modulo pq. Here is the uniqueness argument.'),
    M(r'x\equiv m\pmod p,\quad x\equiv m\pmod q\quad\Longrightarrow\quad p\mid(x-m),\ q\mid(x-m)'),
    P('Since p and q are coprime, their product also divides the difference.'),
    M(r'pq\mid(x-m)\quad\Longrightarrow\quad x\equiv m\pmod{pq}'),
    P('If x and m both lie from 0 through pq − 1, their difference can only be zero.')],
    'To prove that two RSA representatives agree, it suffices to compare them modulo p and modulo q.',
    'The theorem also ensures existence. Here both numbers are already in hand, so we only need uniqueness. '
    'Ask why two different representatives in this interval cannot differ by a whole multiple of pq.', 3)

page('Exercise 2 / Compute and check a remainder', [
    P('Let n = 3 × 7 = 21. Find the representative x in the range 0 through 20.'),
    M(r'x=2^{16}\bmod21'),
    B('Compute φ(21). Check whether Euler’s theorem applies to the base 2.'),
    B('Use the theorem to simplify the power and find x.'),
    B('Check x by computing the original power modulo 3 and modulo 7 separately.')],
    'Pairs · 4 minutes · One partner computes modulo 21. The other checks both prime moduli.',
    'Give pairs time to choose a method. Suggest reducing the exponent separately modulo 2 and 6 when they check the two prime moduli.', 4)

page('Solution 2 / The two checks agree', [
    P('The totient is (3 − 1)(7 − 1) = 12. Since gcd(2, 21) = 1, Euler’s theorem applies.'),
    M(r'2^{16}=2^{12}\cdot2^4\equiv1\cdot16\equiv16\pmod{21}'),
    T(['Prime modulus', 'Check the original power', 'Check x = 16'], [
        ['3', '16 = 8 × 2, so the power gives 1.', '16 mod 3 = 1'],
        ['7', '16 = 2 × 6 + 4, so we get 2⁴ mod 7 = 2.', '16 mod 7 = 2']], [160, 444, 252]),
    P('Both checks agree. CRT gives a unique answer in the requested range.')],
    'The two prime checks independently confirm x = 16.',
    'Make the distinction between exponent and base explicit in each row. In the second row 16 happens to be both the original '
    'exponent and the value of 2 to the fourth power.', 2.5)

page('Which arithmetic rule do we need?', [
    T(['Question', 'Condition', 'Useful rule'], [
        ['Can we undo multiplication by a?', 'gcd(a, n) = 1', 'Bézout gives a modular inverse.'],
        ['Can we shorten an exponent by φ(n)?', 'gcd(a, n) = 1 and the new exponent is nonnegative',
         'Euler’s theorem makes each complete block contribute 1.'],
        ['What if a is zero modulo a prime?', 'The exponent is positive.', 'The power is zero modulo that prime.'],
        ['Do two residues agree modulo pq?', 'p and q are coprime.', 'By CRT, compare modulo each of p and q.']], [284, 255, 317]),
    P('After the break, Bob will use an inverse to choose an exponent. We will use the other three rules to explain his choice.')],
    'The condition on each rule matters as much as its formula.',
    'Cover the last column and ask students to name each rule. If timing is tight, assign this page for review.')

pause(1, 'RSA key generation and encryption', 'Resume at 7:45 pm with the RSA example.')

# Second teaching hour
section, mode = 'RSA KEY GENERATION', 'RSA'
page('02 / The RSA calculation', [
    P('Bob creates a key pair.'),
    P('Alice uses the public key to encrypt the number 37.'),
    P('Bob uses the private key to recover 37.')],
    'The small numbers in this section are for hand calculation only.',
    'The class will trace the calculation in full, then repeat it with smaller values. '
    'Hold the proof until after students have seen the calculation succeed.', .5, 'divider')

page('Where RSA fits in the file example', [
    P('Ron Rivest, Adi Shamir and Leonard Adleman published RSA in 1978. '
      'Their initials give the system its name.'),
    T(['Level', 'Input', 'Operation'], [
        ['File encryption', 'The report', 'AES-GCM encrypts the report with a fresh key K.'],
        ['Key transport', 'The bytes of K', 'RSA-OAEP encodes K with fresh randomness and encrypts the result.'],
        ['RSA primitive', 'An integer m', 'A modular power produces the integer ciphertext c.']], [195, 208, 453], hi=[(3, 0)]),
    P('For the next example we start at the bottom row with m = 37.')],
    'The integer calculation is one part of an encryption scheme.',
    'The 1978 publication is in Communications of the ACM. Emphasise the separation between an encoded value and ordinary file bytes.')

page('The inputs to the RSA calculation', [
    P('Both the message representative m and the ciphertext representative c are integers. '
      'Bob’s key specifies a common modulus n.'),
    M(r'0\le m<n,\qquad 0\le c<n'),
    T(['For a modulus of 33', 'Can this be a representative?', 'Reason'], [
        ['0', 'Yes', 'The range includes zero.'], ['32', 'Yes', 'It is the largest allowed integer.'],
        ['33', 'No', 'It is outside the specified range.']], [245, 305, 306]),
    P('Alice must supply a representative in range. The same rule applies to the ciphertext Bob receives.')],
    'An integer’s range and the validity of an encoded message are separate checks.',
    'This is the domain of the mathematical primitive. The full encryption scheme has further encoding requirements. '
    'Use zero again in the correctness proof.', 1.5)

page('How Bob creates an RSA key pair', [
    T(['Step', 'Calculation', 'Purpose'], [
        ['1', 'Choose distinct odd primes p and q.', 'These values stay private.'],
        ['2', 'Compute n = pq and φ(n) = (p − 1)(q − 1).', 'n sets the range of the representatives.'],
        ['3', 'Select e with 1 < e < φ(n) and gcd(e, φ(n)) = 1.', 'The public exponent has an inverse modulo φ(n).'],
        ['4', 'Compute d as that positive inverse.', 'Bob can now apply the private operation.']], [75, 402, 379]),
    M(r'\text{Public key }(n,e)\qquad\text{Private operation uses }(n,d)')],
    'This classroom construction uses φ(n). A real key generator uses a cryptographic random source and additional checks.',
    'Read the four rows as one sufficient construction. Implementations may fix e first and use the least common multiple '
    'of p − 1 and q − 1 for inversion. Keep the simpler totient construction throughout the proof.', 2.5)

page('Why take an inverse in the exponent?', [
    P('Raising a power to another power multiplies the exponents. Alice will use e and Bob will use d.'),
    M(r'(m^e)^d=m^{ed}'),
    P('To leave one copy of m after taking out complete blocks of length φ(n), choose the exponents so that'),
    M(r'ed\equiv1\pmod{\varphi(n)}\quad\Longleftrightarrow\quad ed=1+t\varphi(n)'),
    P('For bases coprime to n, Euler’s theorem explains the choice immediately. We will prove the remaining cases too.')],
    'Invert e modulo φ(n). Compute the message and ciphertext powers modulo n.',
    'Ask the class to label the two moduli. A common error is to try to invert e modulo the message modulus n.', 2)

page('Bob chooses 61 and 53', [
    P('In our classroom example, Bob starts with the distinct primes p = 61 and q = 53.'),
    M(r'\begin{aligned}n&=61\cdot53=3233\\\varphi(n)&=(61-1)(53-1)=60\cdot52=3120\end{aligned}'),
    T(['Number', 'Where Bob uses it', 'Who needs it?'], [
        ['3233', 'Reduce the message and ciphertext powers.', 'Alice and Bob'],
        ['3120', 'Find the private exponent.', 'Bob during key generation']], [130, 441, 285]),
    P('The message 37 is in range because it lies between 0 and 3232.')],
    'Only the modulus 3233 belongs in the public key alongside the public exponent.',
    'This is the numerical example from slide 25 of the supplied RSA lecture. '
    'Separate the two products on the board and keep both visible.')

page('Bob checks the public exponent 17', [
    P('Can Bob choose e = 17? The Euclidean algorithm checks that 17 and 3120 are coprime.'),
    M(r'\begin{aligned}3120&=183\cdot17+9\\17&=1\cdot9+8\\9&=1\cdot8+1\end{aligned}'),
    P('The last nonzero remainder is 1. Work back through those divisions to find a coefficient of 17.'),
    M(r'1=9-8=2\cdot9-17=2\cdot3120-367\cdot17')],
    'The coefficient −367 supplies the inverse modulo 3120.',
    'Use the same backwards substitution as Exercise 1. Work from the final two lines and substitute for 9 last.', 2.5)

page('Bob obtains the private exponent', [
    P('Add one copy of 3120 to the coefficient −367 to put the inverse in the positive range.'),
    M(r'd=-367+3120=2753'),
    P('A single multiplication checks the result.'),
    M(r'17\cdot2753=46801=15\cdot3120+1'),
    P('The product ed leaves remainder 1 modulo 3120. The example has t = 15 in the expression '
      'ed = 1 + tφ(n).')],
    'Bob publishes (3233, 17) and protects the private exponent 2753.',
    'Ask students to point to the remainder and the quotient. The quotient 15 will be the number of complete totient blocks.')

page('What leaves Bob’s device?', [
    D('keys'),
    P('Bob publishes only n and e through an authenticated channel. He protects d, the two primes '
      'and any other private key material.')],
    'Alice needs (3233, 17) to apply the public operation.',
    'Trace the upper path to the public key and the lower path to d. The numeric private values appear here for teaching only.', 1.5)

page('Exercise 3 / Generate a small RSA key', [
    P('Use p = 3, q = 11 and e = 3. Prepare a pair of keys for a hand calculation.'),
    T(['Task', 'Your result'], [
        ['Compute n and φ(n).', 'n = ?     φ(n) = ?'],
        ['Check whether e has an inverse modulo φ(n).', 'gcd = ?'],
        ['Choose the least positive d and check ed.', 'd = ?      ed = ?']], [540, 316]),
    P('Write down exactly which pair of numbers Alice receives.')],
    'Individual work · 3 minutes · Keep this key for Exercise 4.',
    'If someone is stuck, ask which multiple of the totient becomes divisible by 3 when they add 1. '
    'Remind students that these unusually small primes are for arithmetic practice.', 3)

page('Solution 3 / Bob publishes (33, 3)', [
    M(r'n=3\cdot11=33,\qquad \varphi(n)=2\cdot10=20'),
    P('Since gcd(3, 20) = 1, the inverse exists. Check the first multiple of 20 plus one.'),
    M(r'3\cdot7=21=1+1\cdot20\quad\Longrightarrow\quad d=7'),
    T(['What Alice receives', 'What Bob uses to decrypt'], [
        ['Public key (n, e) = (33, 3)', 'Modulus n = 33 and private exponent d = 7']], [1, 1])],
    'Keep the values n = 33, e = 3 and d = 7 for the next exercise.',
    'Confirm that students inverted e modulo 20 and will take powers modulo 33. Write the small key in a separate column '
    'from the 3233 example.')

section = 'RSA ENCRYPTION AND DECRYPTION'
page('The two RSA operations', [
    P('Alice starts with a message representative m. Bob receives a ciphertext representative c and computes x.'),
    M(r'\begin{aligned}\text{Alice}\qquad c&=m^e\bmod n\\'
      r'\text{Bob}\qquad x&=c^d\bmod n\end{aligned}'),
    T(['Quantity', 'Alice’s input', 'Bob’s input'], [
        ['Base', 'Message m', 'Ciphertext c'], ['Exponent', 'Public e', 'Private d'], ['Modulus', 'n', 'n']], [1, 1, 1])],
    'Our target is x = m for every message representative in range.',
    'Use x until correctness is established. It lets students distinguish the output of the calculation from the input it should recover.')

page('Alice encrypts the number 37', [
    P('Return to Bob’s public key (3233, 17). Alice computes successive squares of 37, reducing each product modulo 3233.'),
    T(['Exponent', 'Calculation', 'Remainder'], [
        ['1', '37', '37'], ['2', '37 × 37', '1369'], ['4', '1369 × 1369', '2254'],
        ['8', '2254 × 2254', '1473'], ['16', '1473 × 1473', '386']], [1, 2, 1], hi=[(1, 2), (5, 2)]),
    M(r'c=37^{17}\bmod3233=(386\cdot37)\bmod3233=1350')],
    'The exponent 17 is 16 + 1. Multiply the highlighted remainders.',
    'Give the class a few seconds to predict which two rows to use. The final product is 14282, which leaves 1350 after '
    'subtracting four copies of 3233.', 3)

page('Bob decrypts the ciphertext 1350', [
    P('Bob computes one modular power with the private exponent d = 2753.'),
    M(r'x=1350^{2753}\bmod3233=37'),
    P('For this small numerical check, Python’s three-argument pow takes the base, exponent and modulus in that order.'),
    C('PYTHON  /  CLASSROOM CHECK', '>>> pow(1350, 2753, 3233)\n37'),
    P('How can a computer evaluate such a large power efficiently? We will trace the steps after the break.')],
    'A classroom arithmetic check is only one step in a complete encryption system.',
    'Read each argument aloud. In practical encryption use the complete scheme through a cryptographic library. '
    'Save the full decryption trace for the implementation section.', 2)

page('The number 37 comes back', [
    D('roundtrip'),
    P('The two operations share the modulus 3233. The exponent changes from 17 to 2753. '
      'Their product is 1 + 15 × 3120.'),
    P('Will this work for every integer from 0 to 3232?')],
    'The calculation verifies one example. The proof must cover the whole range.',
    'Pause with the three numbers visible. Ask which value crosses the channel in this classroom calculation. '
    'The next exercise lets pairs repeat both operations by hand.', 1.5)

page('Exercise 4 / Encrypt and decrypt 4', [
    P('Use the key from Exercise 3. Alice holds (n, e) = (33, 3). Bob uses d = 7.'),
    B('Alice encrypts m = 4. Compute c.'),
    B('Bob receives c. Compute the following powers modulo 33 and recover the message.'),
    T(['Power', 'c', 'c²', 'c⁴', 'c⁷'], [['Remainder', '?', '?', '?', '?']], [2, 1, 1, 1, 1]),
    P('Use 7 = 4 + 2 + 1. Compare your result with the original number.')],
    'Pairs · 4 minutes · One partner encrypts and passes only c to the other.',
    'Let Bob work independently using the value supplied by Alice. A useful shortcut is to replace a large positive '
    'remainder by a small negative representative.', 4)

page('Solution 4 / The ciphertext is 31', [
    M(r'c=4^3\bmod33=64\bmod33=31'),
    P('Since 31 ≡ −2 modulo 33, squaring the base is particularly simple.'),
    T(['Power', 'c', 'c²', 'c⁴', 'c⁷'], [['Remainder', '31', '4', '16', '4']], [2, 1, 1, 1, 1], hi=[(1, 4)]),
    M(r'c^7\equiv16\cdot4\cdot(-2)=-128\equiv4\pmod{33}')],
    'Bob recovers 4 using only the ciphertext and his private operation.',
    'Check that adding 4 × 33 to −128 gives 4. Ask whether 4 is coprime to 33 and remember the answer for the proof.', 2)

section, mode = 'RSA CORRECTNESS', 'Correctness'
page('03 / Why decryption works', [
    P('Which messages does Euler’s theorem cover?'),
    P('What happens when a message is a multiple of one of the primes?'),
    P('How do two prime moduli give a result modulo n?')],
    'We want the calculation to work for every representative, including zero.',
    'Separate observing a successful example from proving the general result. Keep the small key n = 33, e = 3, d = 7 '
    'on the board.', .5, 'divider')

page('Combining the two powers', [
    P('Let m be any integer from 0 through n − 1. Alice sends c and Bob computes x.'),
    M(r'c=m^e\bmod n,\qquad x=c^d\bmod n'),
    P('Congruent bases give congruent powers. We can substitute for c inside Bob’s operation.'),
    M(r'x\equiv c^d\equiv(m^e)^d=m^{ed}\pmod n'),
    P('For the key from Exercise 3, ed = 21. We need to show that the twenty-first power returns m modulo 33.')],
    'The two operations reduce to a single question about the exponent ed.',
    'Point out that dropping the intermediate remainder is legitimate in a congruence. The equality x = m will follow '
    'only after we also use the range of both representatives.')

page('The proof for coprime messages', [
    P('Assume gcd(m, n) = 1. The key equation gives ed = 1 + tφ(n) for a nonnegative integer t.'),
    M(r'\begin{aligned}x&\equiv m^{1+t\varphi(n)}\\'
      r'&=m\left(m^{\varphi(n)}\right)^t\\'
      r'&\equiv m\cdot1^t\equiv m\pmod n\end{aligned}'),
    P('For the message 37 and the modulus 3233, Euler’s theorem removes 15 complete blocks of 3120 from the exponent.'),
    P('Which step used the assumption about the gcd?')],
    'Euler’s theorem justifies replacing the parenthesised power by 1.',
    'Have students identify the exact step. The values 37 and 4 in the two previous examples are both coprime to their moduli.', 2.5)

page('Does the argument cover m = 3?', [
    P('Use n = 33 again. The integer 3 lies in the permitted range and gcd(3, 33) = 3. '
      'Euler’s theorem cannot justify the previous step.'),
    M(r'c=3^3\bmod33=27'),
    T(['Power of c', 'Computation modulo 33', 'Remainder'], [
        ['2', '27² = 729', '3'], ['4', '3² = 9', '9'], ['7', '9 × 3 × 27 = 729', '3']], [210, 434, 212]),
    P('Bob recovers 3. What explains this case?')],
    'The RSA calculation succeeds even though the coprimality assumption fails.',
    'Distinguish the scope of the proof from the scope of the construction. Let students suggest how the two primes '
    '3 and 11 might help.', 2.5)

page('Compare the same power modulo each prime', [
    P('The public modulus is n = pq. Since p and q both divide n, a congruence modulo n also holds separately '
      'modulo p and modulo q.'),
    M(r'x\equiv m^{ed}\pmod p,\qquad x\equiv m^{ed}\pmod q'),
    P('The key equation gives a convenient multiple for each prime.'),
    M(r'ed-1=t(p-1)(q-1)'),
    P('Thus ed − 1 is divisible by p − 1 and by q − 1. These are exactly the exponents in Fermat’s little theorem.')],
    'Each prime gives a separate check that Fermat’s theorem can help us complete.',
    'Underline p − 1 and q − 1 in the same product. Ask students to expand ed − 1 for p = 3 and q = 11.', 2)

page('First check the remainder modulo p', [
    P('There are only two cases because p is prime.'),
    B('<b>If p divides m</b>, the base has remainder zero. Since ed is positive, the power also has remainder zero.'),
    M(r'm^{ed}\equiv0\equiv m\pmod p'),
    B('<b>If p does not divide m</b>, Fermat’s little theorem gives the required factor of 1.'),
    M(r'm^{ed}=m\left(m^{p-1}\right)^{t(q-1)}\equiv m\cdot1^{t(q-1)}\equiv m\pmod p')],
    'Every integer m satisfies one of these two cases. Both yield x ≡ m modulo p.',
    'In the zero case the result follows from positive exponentiation. In the other case ask which exact exponent allows '
    'Fermat’s theorem to apply.', 2.5)

page('The two prime checks side by side', [
    Two([P('<b>Modulo p</b>'), P('If p divides m, both remainders are zero. Otherwise use'),
         M(r'm^{p-1}\equiv1\pmod p'),
         M(r'm^{ed}=m(m^{p-1})^{t(q-1)}'),
         P('In either case, x ≡ m modulo p.')],
        [P('<b>Modulo q</b>'), P('If q divides m, both remainders are zero. Otherwise use'),
         M(r'm^{q-1}\equiv1\pmod q'),
         M(r'm^{ed}=m(m^{q-1})^{t(p-1)}'),
         P('In either case, x ≡ m modulo q.')]),
    P('The cases can differ. For m = 3 and n = 3 × 11, the left column uses zero and the right column uses Fermat.')],
    'Both congruences hold for every message representative.',
    'Invite one half of the room to explain the p column and the other half the q column. '
    'Neither side needs to assume the input is coprime to the product.', 2.5)

page('CRT completes the proof', [
    P('We have proved agreement modulo each distinct prime. By the uniqueness property of the Chinese remainder theorem,'),
    M(r'\left.\begin{aligned}x&\equiv m\pmod p\\x&\equiv m\pmod q\end{aligned}\right\}'
      r'\quad\Longrightarrow\quad x\equiv m\pmod{pq}.'),
    P('Both integers lie between 0 and n − 1. The only multiple of n that can equal their difference is zero.'),
    M(r'x=m,\qquad\text{that is,}\qquad(m^e\bmod n)^d\bmod n=m.')],
    'RSA decryption recovers every representative in range, including multiples of p or q and the value zero.',
    'Require the final range argument. Congruence alone would also allow x = m + n. The range rules out that possibility.', 2)

page('The proof applied to 3 modulo 33', [
    P('For the small key, Bob gets x ≡ 3²¹ modulo 33. We can now justify the answer without evaluating that large power.'),
    T(['Modulus', 'Reasoning', 'Remainder of x'], [
        ['3', 'The base is divisible by 3, so every positive power gives zero.', '0'],
        ['11', 'Fermat gives 3¹⁰ ≡ 1. Thus 3²¹ ≡ 3 × (3¹⁰)² ≡ 3.', '3']], [140, 514, 202]),
    P('Among the numbers from 0 to 32, the ones with remainder 3 modulo 11 are 3, 14 and 25. '
      'Only 3 also has remainder 0 modulo 3.')],
    'The two remainders recover exactly the value Bob obtained by decryption.',
    'Have students point to the appropriate branch in each column of the proof. Identify the connection to the earlier CRT grid.', 2)

page('Which branch covers each message?', [
    P('For n = 3 × 11, the range 0 through 32 contains examples of all four combinations.'),
    T(['m', 'Modulo 3', 'Modulo 11', 'Ciphertext c', 'Recovered x'], [
        ['4', 'Fermat', 'Fermat', '31', '4'],
        ['3', 'Zero', 'Fermat', '27', '3'],
        ['11', 'Fermat', 'Zero', '11', '11'],
        ['0', 'Zero', 'Zero', '0', '0']], [86, 188, 200, 200, 182]),
    P('For each row, explain why the two remainders of x match those of m. Which row did the first proof cover?')],
    'Only the first row met the coprimality condition. The complete proof covers all four rows.',
    'Use the bottom row to make explicit that the all-zero representative is included. '
    'These are inputs to the integer primitive. Encoding rules for an encryption scheme are a separate topic.', 2)

page('What exactly have we proved?', [
    T(['Claim', 'What supports it?'], [
        ['37 comes back after two operations modulo 3233.', 'A worked numerical calculation.'],
        ['Every representative comes back for a key built by our rules.', 'The two prime checks and CRT.'],
        ['Alice has Bob’s genuine key.', 'She must verify the identity and key binding separately.'],
        ['The software can safely encrypt a file.', 'This also needs a suitable encryption scheme and an implementation that follows it.']], [421, 435]),
    P('A correctness proof answers the first requirement for an encryption scheme. Other requirements need separate evidence.')],
    'Correctness establishes that the intended recipient can recover the original input.',
    'Ask the class to identify the first claim justified by algebra alone for arbitrary valid inputs. '
    'If short of time, move to the file example after the first two rows.', 1.5)

page('Back to Alice’s research report', [
    P('Alice can send Bob a short encrypted key. What must the software do between the AES key and the RSA calculation?'),
    T(['Value', 'Representation', 'Role'], [
        ['Report P', '1 MiB of file bytes', 'AES-GCM plaintext'],
        ['Fresh AES-256 key K', '32 secret bytes', 'Input to RSA-OAEP encryption'],
        ['Encoded representative m', 'Integer in the required range', 'Input to the RSA public operation']], [240, 300, 316]),
    P('Our classroom modulus 3233 is far too small for this job. We need a real key pair and a standard way to encode K.')],
    'Next we will follow the file key from its original bytes to an encrypted delivery and back.',
    'Return to Bob’s original requirement. The last hour will explain the practical choices behind each row, '
    'including the message length that a real RSA-OAEP key can accept.', 1.5)

pause(2, 'Implementation and file encryption', 'Resume at 9:00 pm with Alice’s report.')
