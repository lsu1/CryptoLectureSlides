"""MH6003, Lecture 09. Classroom examples are independently checked in examples.py."""
from deck_schema import slide, P, B, C, M, T, D, Two
from examples import ORBIT, CASES, trace

slides = []
MODES = ['Groups', 'Generators', 'ElGamal', 'Correctness', 'Practice', 'Curves']
QUIZ = [
    ('A group has order 6. Must every element have order 6?',
     'No. The order of an element divides 6. For instance, 2 has order 3 under multiplication modulo 7.'),
    ('In the group of order 11 modulo 23, where do we reduce a product?',
     'Reduce products of group elements modulo 23. Reduce exponents modulo 11.'),
    ('Which value does Alice sample afresh for each encryption?',
     'Alice samples a secret exponent k independently for each message. Bob keeps his private exponent x.'),
    ('Why can Bob remove the factor that Alice used?',
     'Both computations give the same group element. Bob multiplies by its inverse, leaving the message.'),
    ('Does opening an HPKE base-mode message identify Alice?',
     'No. Any sender with Bob’s public key can encrypt. Sender identity needs separate authentication.'),
]


def topic(section, mode):
    global head, tab
    head, tab = section, mode


def add(title, blocks, take, notes, mins=2):
    slides.append(slide(title, blocks, section=head, mode=tab, take=take, notes=notes, minutes=mins))


def divider(title, lines, take, notes):
    slides.append(slide(title, [P(t) for t in lines], section=head, kind='divider',
                        take=take, minutes=.5, notes=notes))


def pause(resume, upcoming):
    slides.append(slide('15-minute break', [P('Resume at ' + resume + ' pm.'), P(upcoming)],
                        section='BREAK', kind='break', take='', minutes=15,
                        notes='Resume at ' + resume + ' pm. ' + upcoming))


# First hour. Introduce exponents as positions on a cycle.
slides.append(slide('ElGamal encryption and cyclic groups', section='LECTURE 09', kind='cover', minutes=1,
                    notes='Ask who knows the decryption key in RSA. Keep Alice as sender and Bob as recipient throughout.'))
topic('PUBLIC-KEY ENCRYPTION', 'Groups')
add('Alice has a file for Bob', [
    P('Alice has verified Bob’s public key. Alice wants to send him her lab report while he is offline.'),
    T(['From Lecture 08', 'What Alice does'], [
        ['Recipient key', 'Checks that the public key belongs to Bob.'],
        ['File encryption', 'Chooses a fresh AES key and protects the report with AES-GCM.'],
        ['Key transport', 'Uses RSA-OAEP to encrypt the AES key for Bob.']], [224,632]),
    P('Could Alice and Bob instead compute matching secret material on their own?')],
    'The file can still use authenticated encryption. The question is how the two parties obtain a key.',
    'Invite a one-sentence description of the RSA envelope. Ask whether Bob needs to be online at send time.', 2.5)

add('Three questions for tonight', [
    T(['Time', 'Question', 'Class activity'], [
        ['6:30–7:30', 'Which elements generate a group?', 'Draw two cycles modulo 7.'],
        ['7:30–7:45', 'Break', ''],
        ['7:45–8:45', 'How does ElGamal recover the message?', 'Work in sender and recipient pairs.'],
        ['8:45–9:00', 'Break', ''],
        ['9:00–10:00', 'How does a file fit into this picture?', 'Compare two file envelopes.']], [165,365,326])],
    'We will use small integers to follow the arithmetic, then return to the lab report.',
    'Explain that the small numbers are chosen for hand calculation. Pair students before the second block.', 1)

add('Two routes to public-key encryption', [
    P('In 1985, Taher Elgamal described an encryption scheme in which the sender creates a new secret value for each message.'),
    T(['Question', 'Textbook RSA', 'Textbook ElGamal'], [
        ['What does Alice start with?', 'A message representative', 'A group element'],
        ['What does she send?', 'One integer', 'Two group elements'],
        ['What does Bob do?', 'Applies his private exponent', 'Recreates and cancels a factor']], [263,290,303]),
    P('To understand that last step, we need a multiplication rule and inverses.')],
    'Both examples describe the mathematics of encryption. Practical use requires a complete scheme.',
    'Briefly distinguish the deterministic RSA operation from the randomised RSA-OAEP scheme used for a real file.')

topic('GROUPS', 'Groups')
divider('01 / Multiplication in a finite group', [
    'What changes when we multiply modulo a prime?',
    'How many steps does an element take to return to 1?',
    'When do the powers of one element cover the whole group?'],
    'A cycle of powers will become our message space.',
    'Recall the group definition from Lecture 03. This time the main object is a sequence of powers.')

add('What makes multiplication reversible?', [
    P('A group consists of a set G and an operation. We use multiplication and write the identity as 1.'),
    T(['Rule', 'Meaning for any a, b, c in G'], [
        ['Closure', 'The product ab is still in G.'],
        ['Associativity', '(ab)c = a(bc)'],
        ['Identity', 'There is an element 1 with 1a = a1 = a.'],
        ['Inverses', 'Each a has an inverse a⁻¹ with aa⁻¹ = a⁻¹a = 1.']], [202,654]),
    M(r'(m\cdot s)\cdot s^{-1}=m\cdot(s\cdot s^{-1})=m')],
    'The last line is the cancellation step we will use in ElGamal.',
    'Ask which rule allows the parentheses to move. Commutativity is unnecessary for this cancellation.')

add('The operation determines the group', [
    P('Work modulo 7. Which elements have inverses depends on the operation we choose.'),
    T(['Operation', 'Elements', 'Identity', 'Inverse of 3'], [
        ['Addition', '0, 1, 2, 3, 4, 5, 6', '0', '4, since 3 + 4 ≡ 0'],
        ['Multiplication', '1, 2, 3, 4, 5, 6', '1', '5, since 3 × 5 ≡ 1']], [172,231,137,316]),
    M(r'\mathbb{Z}_7^{*}=\{1,2,3,4,5,6\},\qquad 3^{-1}\equiv 5\pmod 7'),
    P('Zero cannot have a multiplicative inverse. Multiplying it by anything gives zero.')],
    'In the multiplicative group modulo a prime p, the p − 1 nonzero residues form the group.',
    'Connect to the finite field from Lecture 03. Multiplication is now ordinary integer multiplication modulo a prime.')

add('The order of a group and of an element', [
    P('The <b>order of G</b> counts its elements. The <b>order of a</b> counts the steps until its powers first return to 1.'),
    M(r'\operatorname{ord}(a)=\min\{j>0\mid a^j=1\}'),
    T(['Modulo 7', 'First power', 'Second power', 'Third power', 'Order'], [
        ['a = 1', '1', '—', '—', '1'], ['a = 6', '6', '1', '—', '2'],
        ['a = 2', '2', '4', '1', '3']], [150,196,196,178,136], hi=[(1,1),(2,2),(3,3)])],
    'The group has six elements. An individual cycle can be shorter.',
    'Circle the earliest return to 1 in each row. An exponent of zero does not count toward the order.', 2.5)

add('Two cycles in the same group', [
    P('Start at 1. Multiply by the same value at each step and reduce modulo 7.'),
    D('cycles'),
    P('Which starting multiplier reaches every nonzero residue?')],
    'Multiplication by 2 returns to 1 after three steps. Multiplication by 3 takes six.',
    'Trace each diagram clockwise. Ask the class to name the elements missing from the shorter cycle.', 2.5)

add('Exercise 1 / Where does each cycle end?', [
    P('Work in the multiplicative group modulo 7. Fill each row until the first return to 1.'),
    T(['Base', 'Step 1', 'Step 2', 'Step 3', 'Step 4', 'Step 5', 'Step 6', 'Order'], [
        ['4', '4', '?', '', '', '', '', '?'], ['5', '5', '?', '', '', '', '', '?']]),
    B('How many elements are in the group?'),
    B('Does either row visit them all?')],
    'Individual work · 3 minutes. Write each remainder before multiplying again.',
    'Start the clock before revealing the solution. A row can stop as soon as it returns to 1.', 3)

add('Solution 1 / The first return fixes the order', [
    T(['Base', 'Step 1', 'Step 2', 'Step 3', 'Step 4', 'Step 5', 'Step 6', 'Order'], [
        ['4','4','2','1','—','—','—','3'], ['5','5','4','6','2','3','1','6']], hi=[(1,3),(2,6)]),
    M(r'4^2\equiv 2,\quad 4^3\equiv 2\cdot4\equiv1\pmod 7'),
    P('The group has six elements. The powers of 5 visit all six. The powers of 4 visit only 1, 4 and 2.')],
    'Count the steps from the starting 1 to the first return to 1.',
    'Check the fourth step in the row for 5. Multiplying 6 by 5 gives 30, which has remainder 2.', 1.5)

add('A cycle forms a subgroup', [
    P('A <b>subgroup</b> is a subset that forms a group under the same operation. Consider the powers of 2 modulo 7.'),
    M(r'H=\langle 2\rangle=\{1,2,4\}'),
    Two([T(['×','1','2','4'], [['1','1','2','4'],['2','2','4','1'],['4','4','1','2']], hi=[(1,1),(2,3),(3,2)])],
        [P('Every product stays inside H. The top row shows the identity.'),
         P('The highlighted entries show that 2 and 4 are inverses of each other.')],.42)],
    'Associativity carries over from the surrounding group.',
    'Have students explain the value at row 4, column 4. Then ask why every row contains exactly one highlighted cell.')

add('Why a subgroup fits an exact number of times', [
    P('Multiply every element of H by 3. The three new values form a second set, written 3H.'),
    M(r'H=\{1,2,4\},\qquad 3H=\{3,6,5\}'),
    T(['Set', 'First element', 'Second element', 'Third element'], [
        ['H','1','2','4'], ['3H','3 × 1 ≡ 3','3 × 2 ≡ 6','3 × 4 ≡ 5']]),
    P('These two sets cover the six elements exactly once. Each such set is a <b>coset</b> of H.')],
    'Multiplication by 3 preserves the size of the set because we can undo it.',
    'Draw two circles on the board. A coset is a translated copy of the subgroup and need not contain 1.', 2.5)

add('Lagrange’s theorem', [
    P('For any subgroup H of a finite group G, the size of H divides the size of G.'),
    M(r'|G|=(\text{number of distinct cosets of }H)\cdot |H|'),
    B('Every element a belongs to aH because H contains the identity.'),
    B('Each coset has the same size as H. Two cosets that overlap must coincide.'),
    B('The powers of an element form a subgroup, so its order also divides the group order.')],
    'In a group of size 6, the only possible element orders are 1, 2, 3 and 6.',
    'If ah = bk, then a = bkh⁻¹ with kh⁻¹ in H. Thus aH = bH. This justifies the partition used in the count.', 3)

add('Why Fermat’s little theorem works', [
    P('Lecture 08 used Fermat’s little theorem to prove RSA correctness. We can now see where its exponent comes from.'),
    T(['Fact', 'Consequence for a nonzero residue a modulo a prime p'], [
        ['The group has p − 1 members.', 'The order d of a divides p − 1.'],
        ['Write p − 1 = dt.', 'Raising a to p − 1 completes t whole cycles.']], [335,521]),
    M(r'a^{p-1}=(a^d)^t\equiv1^t\equiv1\pmod p'),
    P('For a = 2 modulo 7, the six multiplications make two complete trips around the shorter cycle.')],
    'Lagrange’s theorem explains the exponent p − 1 for every nonzero residue.',
    'Make the nonzero condition explicit. The residue zero has no multiplicative order in this group.', 2.5)

add('A cycle tells us when exponents repeat', [
    P('The element 3 has order 6 modulo 7. After six extra multiplications, every power returns to its original value.'),
    M(r'3^{17}=(3^6)^2\cdot3^5\equiv 1^2\cdot 3^5\equiv5\pmod7'),
    T(['Quantity', 'Calculation', 'Remainder'], [
        ['Exponent', '17 divided by 6', '5'],
        ['Group element', '3⁵ = 243 divided by 7', '5']], [232,388,236]),
    P('The equal remainders are a coincidence. The two divisions answer different questions.')],
    'Reduce an exponent by the order of the base and a product by the modulus.',
    'Change 17 to 13 on the board. The exponent reduces to 1, but the resulting element is 3 modulo 7.')

topic('CYCLIC GROUPS', 'Generators')
add('Which elements generate the whole group?', [
    P('A group is <b>cyclic</b> if some element g generates all its elements. Such an element is a <b>generator</b>.'),
    M(r'G=\langle g\rangle=\{1,g,g^2,\ldots,g^{q-1}\},\qquad q=|G|'),
    T(['Modulo 7', 'Powers up to the first return', 'Order', 'Generator?'], [
        ['2', '2, 4, 1', '3', 'No'], ['3', '3, 2, 6, 4, 5, 1', '6', 'Yes'],
        ['5', '5, 4, 6, 2, 3, 1', '6', 'Yes']], [170,355,134,197])],
    'A generator has the same order as its group. A cyclic group can have several generators.',
    'Introduce q as the size of the chosen group. It need not equal the modulus p or the full group size p − 1.')

add('Exercise 2 / Generator of which group?', [
    P('Work modulo 7. The full multiplicative group is U = {1, 2, 3, 4, 5, 6}. Its subgroup H is {1, 2, 4}.'),
    T(['Value', 'Powers to first return', 'Generates U?', 'Generates H?'], [
        ['2','2, 4, 1','?','?'], ['4','4, 2, 1','?','?'], ['5','5, 4, 6, 2, 3, 1','?','?']], [130,326,200,200]),
    P('Give a reason for each answer. Would 1 generate either group?')],
    'Pairs · 3 minutes. Compare the full set of powers with the specified group.',
    'Encourage students to test equality of sets. Ask whether the proposed generator itself belongs to H.', 3)

add('Solution 2 / The choice of group matters', [
    T(['Value', 'Order', 'Generates U?', 'Generates H?', 'Reason'], [
        ['2','3','No','Yes','Its powers cover H.'],
        ['4','3','No','Yes','Same cycle in reverse.'],
        ['5','6','Yes','No','5 lies outside H.'],
        ['1','1','No','No','Every power equals 1.']], [90,100,155,155,356], hi=[(1,3),(2,3),(3,2)]),
    P('We can choose a subgroup as our entire working group. We then use its size when reducing exponents.')],
    'Always name the group before calling a value a generator.',
    'Point out that 5 visits each member of H but also reaches values outside H. Hence it generates U.', 1.5)

add('Our working group for ElGamal', [
    P('Take the nonzero residues modulo 23. We will use just the powers of 2 within this larger group.'),
    D('orbit'),
    P('Here p = 23 is the modulus, q = 11 is the subgroup order and g = 2 is its generator.')],
    'The group of 22 nonzero residues contains a subgroup of 11 elements.',
    'Explain why the diagram includes 1. When the generator returns to 1 its cycle starts over.', 2.5)

add('Build the group one multiplication at a time', [
    P('Start at 1 and keep doubling modulo 23. The entries appear in exponent order.'),
    T(['Exponent']+[str(i) for i in range(6)], [['Power of 2']+list(map(str,ORBIT[:6]))], [166]+[115]*6),
    T(['Exponent']+[str(i) for i in range(6,12)], [['Power of 2']+list(map(str,ORBIT[6:]+[1]))], [166]+[115]*6, hi=[(1,6)]),
    M(r'2^{10}\equiv12,\qquad 2^{11}\equiv 12\cdot2\equiv1\pmod{23}')],
    'All eleven entries before the return are distinct. The order of 2 is 11.',
    'Point to the transition from 16 to 9. Doubling 16 gives 32 and subtracting 23 leaves 9.', 2.5)

add('What does prime order tell us?', [
    P('Our chosen subgroup G has prime order 11. By Lagrange’s theorem, an element of G has order 1 or 11.'),
    T(['Case', 'Consequence'], [
        ['The identity', 'Only 1 has order 1.'],
        ['Any other member of G', 'Its order must be 11, so its powers cover G.']], [296,560]),
    M(r'9\in G,\qquad 9\ne1,\qquad \operatorname{ord}(9)=11'),
    P('The value 9 is another possible generator. We will keep using 2 throughout the worked example.')],
    'Prime order simplifies the description of every nonidentity element in this group.',
    'Ask why the same conclusion does not follow for the six-element group modulo 7. Refer back to the cycle of 2.', 2.5)

add('Two moduli in one calculation', [
    P('We want the group element represented by the seventeenth power of 2.'),
    M(r'17\equiv6\pmod{11},\qquad 2^{17}\equiv 2^6\equiv18\pmod{23}'),
    T(['What are we doing?', 'Which number applies?', 'Reason'], [
        ['Moving along the cycle', 'q = 11', 'Eleven steps take us back to 1.'],
        ['Multiplying two elements', 'p = 23', 'Each product is a residue modulo 23.']], [273,250,333]),
    P('For instance, 2⁵ × 2 ≡ 9 × 2 ≡ 18 modulo 23.')],
    'The exponent labels a position. The group element is the value at that position.',
    'Have students annotate an exponent and a group element with q and p respectively. This anticipates the main arithmetic error.')

add('How do we divide by a group element?', [
    P('In ordinary arithmetic we divide by 13. In our group we multiply by an element that cancels 13.'),
    M(r'13\cdot16=208=9\cdot23+1,\qquad 13^{-1}\equiv16\pmod{23}'),
    B('Both 13 and 16 belong to our group. Their product is the identity.'),
    B('The extended Euclidean algorithm from Lecture 03 gives the same inverse.'),
    M(r'13z\equiv 2\pmod{23}\quad\Longrightarrow\quad z\equiv16\cdot2\equiv9\pmod{23}')],
    'This calculation will return in Bob’s decryption.',
    'Ask why taking an ordinary fractional value would leave the group. Keep 13 and 16 visible for the second hour.', 2.5)

add('Before the break, identify the three numbers', [
    T(['Symbol', 'Value', 'Role'], [
        ['p','23','Reduce products of elements modulo p.'],
        ['q','11','Reduce powers of the generator by its cycle length.'],
        ['g','2','Repeated multiplication by g produces the group.']], [135,138,583]),
    P('Could Alice use 0, 5 or 9 as her message? Check the working group below.'),
    M(r'G=\{1,2,3,4,6,8,9,12,13,16,18\}')],
    'The message m will be a member of G. We will start with m = 9.',
    'Ask whether 0 or 5 could be used directly. Neither belongs to this particular subgroup. Explain that files will need a different representation.', 1.5)

pause('7:45', 'Next, Alice and Bob will compute the same group element in two different ways.')

# Second hour. Show the common factor first, then verify both paths.
topic('ELGAMAL ENCRYPTION', 'ElGamal')
divider('02 / ElGamal encryption', [
    'Bob publishes a group element and keeps a private exponent.',
    'Alice samples a fresh exponent for each message.',
    'They compute the same factor and use it in opposite directions.'],
    'Only the two ciphertext elements travel from Alice to Bob.',
    'Assign the left half of the room to Alice and the right half to Bob. Keep each role fixed.')

add('What does each person know?', [
    P('Alice and Bob agree on the group and generator. Bob makes a public key available before Alice sends anything.'),
    T(['Value', 'Who has it?', 'Lifetime'], [
        ['Group G of order q and generator g', 'Everyone', 'Shared parameters'],
        ['Private exponent x', 'Bob', 'Long-term key'],
        ['Public element y', 'Everyone', 'Matches Bob’s private key'],
        ['Random exponent k', 'Alice', 'One encryption'],
        ['Message element m', 'Initially Alice', 'One message']], [300,227,329])],
    'Bob’s key pair can serve many messages. Alice samples k independently each time.',
    'Check the roles orally. Ask which value Alice must authenticate before relying on it. The answer is Bob’s public key.')

add('Bob generates a key pair', [
    P('In the prime-order group G, Bob chooses x uniformly at random from 1 through q − 1. He raises the generator to this power.'),
    M(r'x\in\{1,\ldots,q-1\},\qquad y=g^x'),
    T(['Bob publishes', 'Bob keeps private'], [
        ['The public element y and an identifier for the agreed group parameters', 'The secret exponent x']],[493,363]),
    P('Alice checks the group and verifies that the public key belongs to Bob.')],
    'Group parameters describe the arithmetic. The public key identifies the value Alice will use for Bob.',
    'A public key directory can supply an authenticated binding. Leave certificate validation details to the later PKI lecture.')

add('Alice contributes one fresh value', [
    P('Bob has published y. For each encryption, Alice chooses k uniformly and independently from 1 through q − 1.'),
    M(r'k\in\{1,\ldots,q-1\},\qquad c_1=g^k'),
    T(['Person','Private exponent','Public element','Lifetime'], [
        ['Bob','x','y = gˣ','Until he replaces his key'],
        ['Alice','k','c₁ = gᵏ','One encryption']], [126,209,202,319]),
    P('Alice can now compute a power of Bob’s element. After receiving c₁, Bob can compute a power of hers.')],
    'Each person has a private exponent and the other person’s public element.',
    'Both values are powers of the same generator. Ask students to predict the operation each person might perform next.', 2)

add('Alice and Bob compute a common factor', [
    P('Alice can raise Bob’s public element y to her own fresh exponent k. Bob can raise Alice’s first ciphertext element to x.'),
    D('shared'),
    P('Both paths give the same group element s.')],
    'The parties exchange public elements. Their exponents stay private.',
    'Ask the room to name the base and exponent on each side. Neither person needs the other person’s private input.', 3)

add('Alice creates a pair of ciphertext elements', [
    P('Alice uses her fresh exponent k and Bob’s public element y to protect the message m.'),
    D('cipher', symbolic=True),
    M(r'C=(c_1,c_2)=(g^k,\ m\cdot y^k)')],
    'The first element lets Bob compute s. The second contains the message multiplied by s.',
    'Distinguish the temporary value s from c₁. Alice transmits only c₁ and c₂. The message is a group element.', 3)

add('Bob removes the common factor', [
    P('Bob receives the pair and uses his private exponent x to compute the factor again.'),
    D('recover', symbolic=True),
    M(r's=c_1^x,\qquad m=c_2\cdot s^{-1}')],
    'Multiplication by the inverse undoes the multiplication performed by Alice.',
    'Ask what Bob would need to do if a field in the pair were missing. Keep discussion focused on the two data dependencies.', 2.5)

topic('WORKED EXAMPLE', 'ElGamal')
add('Bob publishes the value 18', [
    P('Return to the subgroup generated by 2 modulo 23. Its order is 11. For this example Bob selects x = 6.'),
    D('public'),
    M(r'y=2^6\bmod23=64\bmod23=18')],
    'Alice knows the group and the public element 18. Bob retains the exponent 6.',
    'These small numbers are for classroom arithmetic. Ask which input to the power calculation Bob keeps private.')

add('Alice computes both powers', [
    P('Alice wants to send m = 9. For this run, suppose her fresh exponent is k = 3.'),
    T(['Quantity', 'Calculation modulo 23', 'Result'], [
        ['First element', '2³ = 8', '8'],
        ['Intermediate square', '18² = 324 = 14 × 23 + 2', '2'],
        ['Common factor', '18³ ≡ 2 × 18 ≡ 36', '13']], [272,428,156], hi=[(1,2),(3,2)]),
    M(r'c_1=g^k=8,\qquad s=y^k=13')],
    'Alice uses k twice, once with the generator and once with Bob’s public element.',
    'Pause before showing the final remainder. Ask where 18 came from and which computation requires Bob’s secret. Neither does.', 2.5)

add('Alice sends the pair (8, 2)', [
    P('The second element is the product of the message and the common factor.'),
    D('cipher'),
    M(r'c_2=9\cdot13\bmod23=117\bmod23=2')],
    'Alice sends (8, 2). She keeps k and the temporary factor s out of the ciphertext.',
    'Invite students to label each value as a public parameter, private input, intermediate value or transmitted field.', 2.5)

add('Exercise 3 / Recover Alice’s message', [
    P('You are Bob. Your private exponent is 6 and the ciphertext is (8, 2). Work modulo 23.'),
    T(['Calculation', 'Your result'], [
        ['Find 8², then square that result to get 8⁴.', ''],
        ['Multiply 8⁴ by 8² to find the common factor s.', ''],
        ['Find an inverse of s, then recover m from the second element.', '']], [615,241]),
    M(r's=c_1^x,\qquad m=c_2\cdot s^{-1}')],
    'Individual work · 4 minutes. Check each remainder before continuing.',
    'Students may use the inverse from the first hour. Have them justify the inverse with a product equal to 1 modulo 23.', 4)

add('Solution 3 / Bob obtains the same factor', [
    T(['Step', 'Calculation modulo 23', 'Remainder'], [
        ['Square', '8² = 64 = 2 × 23 + 18','18'],
        ['Square again', '8⁴ ≡ 18² = 324','2'],
        ['Combine', '8⁶ ≡ 2 × 18 = 36','13'],
        ['Check the inverse', '13 × 16 = 208 = 9 × 23 + 1','1'],
        ['Recover the message', '2 × 16 = 32','9']], [236,435,185], hi=[(3,2),(5,2)]),
    M(r'm=2\cdot13^{-1}\bmod23=2\cdot16\bmod23=9')],
    'Bob recovers 9 using his private exponent and the two received elements.',
    'Ask students to identify the step where the ciphertext’s second component enters the calculation.', 2.5)

add('Follow Bob’s data from input to output', [
    P('Read the two paths separately. Only the first ciphertext element goes through exponentiation.'),
    D('recover'),
    P('Where would you place the intermediate value 16?')],
    'The inverse 16 belongs to Bob’s local calculation. It never crosses the network.',
    'Cover the inverse label briefly and ask students to supply the value. Compare the diagram with the multiplication in Alice’s calculation.', 1.5)

topic('CORRECTNESS', 'Correctness')
add('Why did 18³ and 8⁶ agree?', [
    P('Alice and Bob start from different public elements and use different private exponents.'),
    D('shared', numeric=True),
    M(r'(2^6)^3=2^{18}=(2^3)^6,\qquad 2^{18}\equiv13\pmod{23}')],
    'The exponent products 6 × 3 and 3 × 6 agree.',
    'Ask the class to replace 6 and 3 with x and k. This is a useful transition from a numerical observation to a proof.', 2.5)

add('The two factors agree for every valid input', [
    P('Use the definitions of the public key and the first ciphertext element. All equalities are in G.'),
    M(r'\begin{aligned} \text{Alice}\quad s_A&=y^k=(g^x)^k=g^{xk},\\[5pt] \text{Bob}\quad s_B&=c_1^x=(g^k)^x=g^{kx}. \end{aligned}'),
    P('Since the integer products xk and kx are equal, the powers of g are equal.'),
    M(r's_A=s_B=s')],
    'The equality follows from the rule for raising a power to a power.',
    'Emphasise that exponents are integers. The argument uses ordinary multiplication of exponents and works in any cyclic group.', 3)

add('Correctness follows by cancellation', [
    P('Alice’s second ciphertext element is m multiplied by s. Bob computes the inverse of that same s.'),
    M(r'\begin{aligned} \operatorname{Dec}_x(c_1,c_2)&=c_2\cdot(c_1^x)^{-1}\\[3pt]&=(m\cdot s)\cdot s^{-1}\\[3pt]&=m\cdot(s\cdot s^{-1})\\[3pt]&=m.\end{aligned}'),
    P('Every element of G has an inverse. That includes the factor s for every valid choice of k.')],
    'Correctness establishes that decryption returns the original message for a valid encryption.',
    'Ask what this proof establishes about a valid message and what further property a real communication system needs. Separate correctness from authentication.', 3)

topic('PAIRED EXERCISE', 'Correctness')
add('Exercise 4 / Send a new message in pairs', [
    P('Keep p = 23, q = 11 and g = 2. Bob’s public element is 18. Choose one person for each role.'),
    T(['Alice', 'Bob'], [
        ['Use message 12 and classroom exponent 5.', 'Keep the same private exponent 6.'],
        ['Calculate both ciphertext elements. Pass only the pair to Bob.', 'Using only the pair and your own key, compute the factor and recover the message.'],
        ['Record your temporary factor privately.', 'Record your temporary factor privately.']]),
    P('Compare your factors and the original and recovered messages. Which values did you actually send?')],
    'Pairs · 5 minutes. The classroom assigns the exponent so that every pair can check its work.',
    'One student can hand over a folded paper slip. Bob should work from the pair alone. Ask both partners to record their intermediate remainders.', 5)

add('Solution 4 / Both partners obtain 3', [
    T(['Step', 'Alice', 'Bob'], [
        ['First element','2⁵ ≡ 9','Receives 9'],
        ['Factor','18⁴ ≡ 4, so 18⁵ ≡ 72 ≡ 3','9² ≡ 12 and 9⁴ ≡ 6, so 9⁶ ≡ 72 ≡ 3'],
        ['Second element','12 × 3 ≡ 13','Receives 13'],
        ['Message','Started with 12','3⁻¹ ≡ 8, so 13 × 8 ≡ 12']], [167,330,359], hi=[(2,1),(2,2)]),
    M(r'C=(9,13),\qquad 13\cdot8=104=4\cdot23+12')],
    'The two numbers sent were 9 and 13. Neither partner needed the other person’s exponent.',
    'Check that the factor 3 was computed twice. If answers differ, compare the two squares before recomputing the entire exercise.', 2.5)

topic('COMPUTATIONAL EXAMPLE', 'Correctness')
old = trace(*CASES[-1])
add('A larger example with the full group', [
    P('The original example uses the full multiplicative group modulo 2357. Its order is 2356. The same cancellation argument applies.'),
    T(['Parameter', 'Classroom example', 'Larger example'], [
        ['Modulus p','23','2357'], ['Group order','11','2356'], ['Generator g','2','2'],
        ['Private exponent x','6','1751'], ['Public element y','18',str(old['y'])]], [266,295,295]),
    M(r'y=2^{1751}\bmod2357=1185')],
    'Both examples illustrate arithmetic. Real applications use a vetted suite and its specified group.',
    'This is the numerical example on page 22 of Wu Hongjun’s MH4311 Lecture 13. Explain the change of group before demonstrating the computations.', 2)

add('Check the larger encryption with a calculator', [
    P('Let m = 2035 and k = 1520. A modular power function keeps every intermediate result manageable.'),
    T(['Quantity', 'Calculation modulo 2357', 'Value'], [
        ['First element', '2 raised to 1520',str(old['c1'])],
        ['Alice’s factor', '1185 raised to 1520',str(old['sender_factor'])],
        ['Second element', '2035 × 2084',str(old['c2'])],
        ['Bob’s factor', '1430 raised to 1751',str(old['receiver_factor'])],
        ['Inverse of factor','2084 × 872 ≡ 1',str(old['inverse'])],
        ['Message','697 × 872',str(old['recovered'])]], [258,420,178], hi=[(2,2),(4,2),(6,2)])],
    'The ciphertext is (1430, 697). Both factors equal 2084 and Bob recovers 2035.',
    'Demonstrate pow(1185, 1520, 2357) and pow(1430, 1751, 2357). Appendix 3 includes the complete verification.', 3)

add('What belongs on the wire?', [
    P('Imagine watching Alice send the classroom example to Bob. Which fields belong to this one transmission?'),
    T(['Where', 'Values', 'Purpose'], [
        ['Already agreed', 'p = 23, q = 11, g = 2', 'Define the group.'],
        ['Public directory', 'y = 18', 'Bind a public key to Bob.'],
        ['Alice’s workspace', 'm = 9, k = 3, s = 13', 'Create the ciphertext.'],
        ['Transmission', '(8, 2)', 'Carry the two ciphertext elements.'],
        ['Bob’s workspace', 'x = 6, s = 13, m = 9', 'Recover the message.']], [213,286,357], hi=[(4,1)])],
    'The common factor appears in both workspaces. Alice never sends it as a separate field.',
    'Ask which values are needed before the first message. A production format may carry additional identifiers, version fields and framing.', 2)

pause('9:00', 'Next, we will change Alice’s randomness and return to the encrypted lab report.')

# Third hour. Revisit the message with independent randomness, then use a real file.
topic('FRESH RANDOMNESS', 'Practice')
divider('03 / From group elements to files', [
    'What changes when Alice encrypts 9 again?',
    'What makes a file different from a group element?',
    'How does a modern protocol protect the report?'],
    'The final example returns to Alice’s lab report and Bob’s authenticated public key.',
    'Ask the class to predict how many of the two ciphertext components will change in the next example.')

add('Same message, fresh exponent', [
    P('Keep Bob’s public element 18 and the message 9. Compare two runs with different sample exponents.'),
    D('repeat'),
    P('Which parts of Alice’s computation depend on k?')],
    'Both ciphertext components change in these two runs. The public key and message remain the same.',
    'For k = 4, the first component is 16. The factor is 18⁴ ≡ 4 and the second component is 36 ≡ 13.', 2.5)

add('One private key opens both ciphertexts', [
    P('Bob receives two ciphertexts in separate messages. In each case he raises the first component to his private exponent 6.'),
    T(['Received pair','Factor','Inverse','Product modulo 23'], [
        ['(8, 2)','8⁶ ≡ 13','16','2 × 16 ≡ 9'],
        ['(16, 13)','16⁶ ≡ 4','6','13 × 6 ≡ 9']], [191,196,162,307], hi=[(1,3),(2,3)]),
    M(r'\operatorname{Dec}_6(8,2)=\operatorname{Dec}_6(16,13)=9'),
    P('Bob needs no extra field telling him which exponent Alice chose.')],
    'Randomised encryption can give several valid ciphertexts for one message.',
    'Have students verify 4 × 6 ≡ 1 modulo 23. Then ask why the same inverse cannot be used for both rows.')

add('What does fresh mean?', [
    P('For our classroom scheme, sample k independently and uniformly from the nonzero exponents for each encryption.'),
    M(r'q=11,\qquad k\in\{1,\ldots,10\},\qquad \Pr[k=j]=\frac{1}{10}'),
    B('Every permitted exponent has the same probability on each draw.'),
    B('Independent samples can coincide by chance. A fresh draw does not guarantee a different value.'),
    B('A production implementation delegates secret sampling to a vetted cryptographic library.')],
    'Fixed exponents make a calculation reproducible in class. Real encryption requires fresh randomness.',
    'Distinguish the sample shown on a slide from the sampling process in a library. The ten choices exist only in the toy group.', 2.5)

add('Different values have different lifetimes', [
    T(['Value', 'What the application does', 'When it changes'], [
        ['Bob’s public key', 'Associates it with Bob through an authenticated source.', 'When Bob replaces the key'],
        ['Bob’s private key', 'Keeps it in the designated key store.', 'At key rotation or replacement'],
        ['Ephemeral secret', 'Lets the encryption library generate and discard it.', 'For each new encapsulation'],
        ['AEAD nonce', 'Follows the protocol’s nonce rule for a given key.', 'For each encryption under that key']], [187,399,270]),
    P('A secret exponent and an AEAD nonce have different roles. The nonce can be public.')],
    'An AEAD nonce must obey the chosen scheme’s rules. AES-GCM requires uniqueness under a key.',
    'Connect to Lecture 07. In HPKE the library manages the nonce and the sequence number within a context.')

topic('GROUP PARAMETERS', 'Practice')
add('What must a real implementation agree on?', [
    P('The sender and recipient need a shared specification before either one interprets a public key.'),
    T(['Question', 'What the specification supplies'], [
        ['Which group?', 'A named group, its operation and parameters.'],
        ['How are elements represented?', 'The encoding length, byte order and decoding rules.'],
        ['Which inputs are valid?', 'Checks for public keys and received values.'],
        ['How is the file protected?', 'An agreed combination of key establishment, derivation and authenticated encryption.']], [330,526])],
    'Use a complete standard suite and its validation rules.',
    'The next example illustrates one small multiplicative group. Explain that its membership rule is specific to that setting.')

add('Membership in our classroom group', [
    P('In this example a candidate public value must be a nonidentity member of the order-11 subgroup modulo 23.'),
    T(['Candidate', 'Check modulo 23', 'Public value?'], [
        ['18', '18¹¹ ≡ 1 and 18 differs from 1', 'Accept'],
        ['1', 'Identity of the group', 'Reject'],
        ['5', '5¹¹ ≡ 22', 'Reject'],
        ['0', 'Outside the multiplicative group', 'Reject']], [161,454,241]),
    P('A well-formed public value still needs an authenticated link to the intended recipient.')],
    'These checks belong to this example. Each standard defines its own public-key validation rules.',
    'Distinguish an allowed message such as 1 from a permitted public key. The key-generation rule excludes the identity here.', 2.5)

add('A valid key and a trusted key', [
    P('Alice receives a public key labelled “Bob, laboratory office”. She has two separate questions.'),
    T(['Question', 'What answers it?'], [
        ['Does the value have the right form?', 'Decoding and validation specified by the cryptographic suite.'],
        ['Does this key belong to Bob?', 'An authenticated directory, an appropriate certificate check or an independently verified fingerprint.']], [370,486]),
    P('Alice completes both checks before relying on the key for a confidential report.')],
    'Valid arithmetic and trusted identity require different evidence.',
    'Use the university directory as a concrete example. Leave the mechanics of certificates for the PKI lecture.', 1.5)

topic('MESSAGE REPRESENTATION', 'Practice')
add('Can a byte serve as the message?', [
    P('The classroom scheme accepts one of eleven group elements. A single byte has 256 possible values.'),
    M(r'G=\{1,2,3,4,6,8,9,12,13,16,18\},\qquad |\{0,1\}^8|=256'),
    B('A reversible encoding must give distinct inputs distinct representations.'),
    B('For example, both 9 and 32 reduce to 9 modulo 23. Bob cannot tell them apart after that reduction.')],
    'Reducing a byte modulo 23 loses information. A file needs a reversible byte representation.',
    'Invite a student to supply another pair with the same remainder. Connect the count of representations to the pigeonhole principle.', 2.5)

add('A small alphabet can fit', [
    P('Suppose a sensor has exactly three states. The application can assign a distinct group element to each one.'),
    T(['Sensor state', 'Message element', 'After decryption'], [
        ['Ready','4','Read 4 as Ready.'],
        ['Measuring','9','Read 9 as Measuring.'],
        ['Complete','12','Read 12 as Complete.']], [242,246,368], hi=[(2,1)]),
    P('The pair (8, 2) from our first example decrypts to 9. With this agreed encoding, Bob reads “Measuring”.')],
    'An encoding needs a clear inverse for every allowed message.',
    'This small alphabet gives the integer 9 a meaning. Stress that this is a representation exercise with a classroom scheme.', 1.5)

add('How many bytes travel?', [
    P('Suppose the classroom format uses one unsigned byte per residue. Even a small residue occupies the full field.'),
    T(['Object', 'Decimal values', 'Hexadecimal bytes', 'Length'], [
        ['Message element','9','09','1 byte'],
        ['First ciphertext','8, 2','08 02','2 bytes'],
        ['Second ciphertext','16, 13','10 0D','2 bytes']], [220,217,218,201]),
    P('For fixed-width encodings of b bytes per element, the pair takes 2b bytes before any extra framing.')],
    'A textbook ElGamal ciphertext contains two group elements for one message element.',
    'This count assumes a simple fixed-width element encoding. It describes neither the information capacity nor the size of a real protocol packet.')

topic('HYBRID ENCRYPTION', 'Practice')
divider('04 / Protecting Alice’s report', [
    'The recipient’s public key helps establish secret material.',
    'A key schedule derives the encryption key and nonce.',
    'Authenticated encryption protects the file as bytes.'],
    'The file itself never has to be a member of a mathematical group.',
    'Return to the opening scenario. Introduce HPKE as a separate standard example that reuses the common-secret idea.')

add('From a common factor to a shared secret', [
    P('Textbook ElGamal multiplies a group element by a common factor. A modern hybrid design uses shared secret material to derive symmetric keys.'),
    T(['Task', 'Textbook ElGamal', 'Example hybrid design'], [
        ['Public-key operation', 'Forms two group elements', 'Establishes a shared secret'],
        ['Plaintext', 'One group element', 'A byte string'],
        ['Protection of the message', 'Multiplication in the group', 'Authenticated encryption with an AEAD algorithm']], [205,295,356]),
    P('Hybrid Public Key Encryption (HPKE) specifies one such design in RFC 9180.')],
    'HPKE is a separate construction. We use it to see how the shared-secret idea fits a file format.',
    'Explain that HPKE has a specific key schedule, message format inputs and operation limits. Avoid presenting the toy arithmetic as an HPKE implementation.')

add('The key encapsulation mechanism', [
    P('A key encapsulation mechanism (KEM) gives Alice and Bob a shared secret and supplies one public value for transmission.'),
    M(r'(z,\mathrm{enc})=\operatorname{Encap}(pk_B),\qquad z=\operatorname{Decap}(\mathrm{enc},sk_B)'),
    T(['Value', 'Role', 'Where it goes'], [
        ['enc', 'Encapsulated key material', 'Alice sends it to Bob.'],
        ['z', 'Shared secret', 'Each party passes it to the key schedule.'],
        ['Bob’s sk', 'Private key', 'Remains with Bob.']], [147,280,429])],
    'The encapsulation travels with the message. The shared secret stays local.',
    'Read the sender output tuple in the order used by RFC 9180. The matching secret assumes a valid encapsulation and the corresponding private key.', 2.5)

add('Deriving a key and a nonce', [
    P('A key derivation function (KDF) turns secret material and agreed context into the values an encryption algorithm needs.'),
    T(['Input or output', 'Meaning for the lab report'], [
        ['Shared secret', 'Both parties obtain it through the KEM.'],
        ['Application context', 'Both agree on the same protocol and purpose, such as “MH6003 lab report v1”.'],
        ['AEAD key', 'Protects the file under the chosen algorithm.'],
        ['Base nonce', 'Combines with the message sequence number to give a nonce.']], [250,606])],
    'The HPKE key schedule keeps the roles of its outputs separate.',
    'Connect HKDF to HMAC in Lecture 07. The HPKE specification fixes the labels and input encodings. Applications use the library interface.', 2)

add('One HPKE message in base mode', [
    P('Alice uses Bob’s authenticated public key. Bob uses the matching private key. Both agree on the suite and context.'),
    D('hybrid'),
    P('The ciphertext includes the AEAD authentication tag.')],
    'Across the network travel enc and the ciphertext. Each side derives its key and nonce locally.',
    'Trace Alice’s row left to right, then follow each downward arrow. In base mode the receiver has no proof of Alice’s identity.', 3)

add('What does the report header protect?', [
    P('Alice uses the associated data input from Lecture 07 to bind a visible report identifier to the encrypted bytes.'),
    T(['Field', 'Example', 'Treatment'], [
        ['Protocol context', 'MH6003 lab report v1', 'Both sides agree on this value.'],
        ['Associated data', 'report-id=074', 'Visible and authenticated with the file.'],
        ['Plaintext', 'The lab report bytes', 'Confidential and authenticated.']], [204,264,388]),
    P('Bob supplies the expected associated data when opening the ciphertext. A mismatch causes verification to fail.')],
    'The receiver uses the same associated data bytes that the sender supplied.',
    'Point out that associated data may travel in a public header or be known from the surrounding protocol. It is distinct from the setup context.')

add('A 1,024-byte report in HPKE', [
    P('For one message, use DHKEM with X25519 and HKDF-SHA256, the HKDF-SHA256 key schedule and AES-128-GCM.'),
    T(['Field', 'Size', 'Explanation'], [
        ['enc', '32 bytes', 'Encapsulation for this KEM'],
        ['Encrypted content', '1,024 bytes', 'Same length as the plaintext'],
        ['Authentication tag', '16 bytes', 'Included in the AEAD ciphertext'],
        ['Total', '1,072 bytes', 'Excludes headers and transport framing']], [241,174,441], hi=[(4,1)]),
    M(r'32+(1024+16)=1072\ \text{bytes}')],
    'This one-shot example adds 48 bytes. There is no separately transmitted HPKE nonce.',
    'The example assumes both sides already know the context and associated data. If a header travels too, count its bytes separately.', 2.5)

add('Check the size with a library', [
    P('Use the suite from the previous slide. Bob has an X25519 key pair. This single-message example uses the agreed setup information and empty associated data.'),
    C('PYTHON  /  CRYPTOGRAPHY 50', '''info = b"MH6003 lab report v1"
packet = suite.encrypt(report, public, info)
assert len(packet) == 1072

opened = suite.decrypt(packet, private, info)
assert opened == report''',17),
    P('All 1,024 bytes match. In a second check, Bob uses a different version string for info. His library rejects the packet.')],
    'The library returns the encapsulation and the authenticated ciphertext together.',
    'Run examples.py to check the field sizes. This API has an info parameter for setup and uses empty associated data. The previous header example described the more general RFC interface.',2)

add('What can Bob conclude after opening?', [
    T(['Observation', 'What Bob can conclude'], [
        ['AEAD verification succeeds.', 'The received bytes and associated data are consistent with the derived key.'],
        ['Alice and Bob use report-id=074 as associated data (slide 65).', 'The verified ciphertext binds that identifier to the file.'],
        ['The message was encrypted for Bob.', 'Anyone with that public key could have sent him a new report.'],
        ['Alice claims to be the author.', 'The base-mode operation alone cannot establish her identity.']], [350,506]),
    P('If the application needs a named author, it must also authenticate the sender.')],
    'The recipient’s identity and the sender’s identity are separate questions.',
    'Keep this distinction explicit. The course will treat digital signatures in a later lecture.', 2)

add('What should the application do on failure?', [
    P('Bob’s application can release the file only after the standard library has completed verification.'),
    T(['Library result', 'Application action'], [
        ['Invalid public input or encoding', 'Reject the message and follow the protocol’s error policy.'],
        ['Authentication failure', 'Discard the result. Release no file bytes.'],
        ['Successful open', 'Apply the expected file format, identity and access checks before use.']], [320,536]),
    P('A valid message may still be a duplicate. The application decides how to handle repeated report identifiers.')],
    'Authenticated decryption and application-level acceptance are separate decisions.',
    'Relate duplicate submissions to application state. An encrypted message alone does not define a replay policy.', 1.5)

topic('COMPARISON', 'Practice')
add('RSA and ElGamal at the arithmetic level', [
    T(['Feature', 'Textbook RSA', 'Textbook ElGamal'], [
        ['Setting', 'Residues modulo n', 'Elements of a cyclic group'],
        ['Message', 'An integer representative', 'A group element'],
        ['Encryption randomness', 'Deterministic operation', 'Fresh secret exponent k'],
        ['Ciphertext', 'One integer', 'Two group elements'],
        ['Decryption', 'Apply a private exponent.', 'Recreate and cancel a factor.'],
        ['Authenticated file format', 'Requires additional mechanisms.', 'Requires additional mechanisms.']], [243,303,310])],
    'RSA-OAEP adds randomness to RSA encryption. The table describes the two textbook operations.',
    'Ask the class to pick one row that changes when the comparison shifts to complete encryption schemes.', 2)

add('Exercise 5 / Compare the two file envelopes', [
    P('Alice can use the Lecture 08 RSA-OAEP and AES-GCM envelope or the one-shot HPKE base-mode example. Both use an authenticated public key for Bob.'),
    T(['Question', 'RSA-OAEP envelope', 'HPKE base mode'], [
        ['How does Alice obtain the file key?', '?', '?'],
        ['What does Alice send with the encrypted report?', '?', '?'],
        ['Does successful decryption establish that Alice sent it?', '?', '?']], [384,235,237])],
    'Pairs · 3 minutes. Assume both sides already know the suite, context and associated data.',
    'Encourage students to separate the wrapped key or encapsulation from the payload. Ask explicitly where the nonce comes from.', 3)

add('Solution 5 / How Bob obtains the file key', [
    T(['Question', 'RSA-OAEP envelope', 'HPKE base mode'], [
        ['Where does the key come from?', 'Alice samples a fresh AES key and encrypts it with RSA-OAEP.', 'The KEM and key schedule provide a derived AEAD key.'],
        ['What travels?', 'Wrapped key, AES-GCM nonce, encrypted report and tag.', 'Encapsulation and AEAD ciphertext including its tag.'],
        ['Does Bob know the author?', 'No. Anyone can use Bob’s public key.', 'No. Anyone can use Bob’s public key.']], [226,315,315]),
    P('Both examples let Bob decrypt the report while keeping the file key private.')],
    'Both designs use symmetric authenticated encryption for the file itself.',
    'The RSA example transmits a nonce explicitly. The one-shot HPKE construction derives it. Mention that other protocols specify their own framing.', 2)

topic('ELLIPTIC CURVES', 'Curves')
add('The same pattern with points', [
    P('A cyclic subgroup of an elliptic curve uses point addition. Adding a point G to itself repeatedly plays the role of repeated multiplication.'),
    D('curve'),
    P('The expression 3G means G + G + G under the curve’s group law.')],
    'Here G denotes a generator point. Earlier we used capital G for the group itself.',
    'Present this as a change of notation. The plus sign denotes the group law for points on this curve.', 2.5)

add('The matching calculation in additive notation', [
    P('Write Bob’s public point as Y = xG and Alice’s temporary point as R = kG.'),
    T(['Operation', 'Multiplicative group', 'Point group'], [
        ['Bob’s public value', 'y = gˣ', 'Y = xG'],
        ['Alice’s temporary value', 'c₁ = gᵏ', 'R = kG'],
        ['Alice’s computation', 'yᵏ', 'kY'],
        ['Bob’s computation', 'c₁ˣ', 'xR']], [305,290,261]),
    M(r'kY=k(xG)=(kx)G=x(kG)=xR')],
    'The results agree because the scalars commute, so kx = xk.',
    'Keep the abstraction clear. Use this algebraic correspondence to introduce the notation. X25519 has its own encoding and algorithm.', 2.5)

topic('SUMMARY', '')
add('From a cycle to an encrypted report', [
    T(['Idea', 'What to remember'], [
        ['Order', 'A generator visits every group element before returning to the identity.'],
        ['ElGamal', 'Alice and Bob can compute the same group element from different inputs.'],
        ['Correctness', 'The inverse of the common factor cancels the factor used in encryption.'],
        ['Fresh randomness', 'Each new encryption requires an independent secret sample.'],
        ['Files', 'A standard hybrid scheme establishes keys and uses AEAD for the bytes.']], [221,635])],
    'For every value, ask who creates it, who knows it and whether it travels.',
    'Ask students to retell the lab report example using those three questions. Keep the final quiz at the end of the hour.', 1.5)

add('Five questions before we finish', [T(['','Question'], [[str(i), q] for i,(q,a) in enumerate(QUIZ,1)], [59,797])],
    'Answer individually, then compare explanations with a partner.',
    'Ask for a reason after each answer. The instructor guide includes the full key. Revisit public-key ownership if the final answer is unclear.', 4)

topic('APPENDIX', '')
add('A1 / Cycles modulo 7', [
    P('Each row starts at exponent 1. A highlighted 1 marks the end of the first complete cycle.'),
    T(['Base','1','2','3','4','5','6','Order'],
      [[str(b)]+[str(pow(b,j,7)) for j in range(1,7)]+[str(order)]
       for b,order in enumerate([1,3,6,3,6,2],1)],
      hi=[(1,1),(2,3),(3,6),(4,3),(5,6),(6,2)])],
    'The generators of the full multiplicative group modulo 7 are 3 and 5.',
    'Reference for the first two exercises. Read across a row, stopping at the first 1.', 0)

add('A2 / Inverses in the working subgroup', [
    P('Each row gives an inverse pair. Multiplying the two entries gives 1 modulo 23.'),
    T(['Element', 'Inverse', 'Product as a multiple of 23 plus 1'], [
        ['1','1','1 = 0 × 23 + 1'], ['2','12','24 = 1 × 23 + 1'],
        ['3','8','24 = 1 × 23 + 1'], ['4','6','24 = 1 × 23 + 1'],
        ['9','18','162 = 7 × 23 + 1'], ['13','16','208 = 9 × 23 + 1']], [156,150,550])],
    'Read a row in either direction. For example, the inverse of 16 is 13.',
    'The identity is its own inverse. The remaining ten elements form five inverse pairs.', 0)

add('A3 / Verify the larger example in Python', [
    P('Python 3.8 or later supports modular inverses with pow. The following checks the fixed classroom values.'),
    C('ARITHMETIC CHECK', 'p, g, x, k, m = 2357, 2, 1751, 1520, 2035\ny, c1 = pow(g, x, p), pow(g, k, p)\ns = pow(y, k, p)\nc2 = m * s % p\nassert (y, c1, s, c2) == (1185, 1430, 2084, 697)\nassert pow(c1, x, p) == s\nassert c2 * pow(s, -1, p) % p == m', 17)],
    'This calculation verifies an example. Use a vetted library for application encryption.',
    'Run the assertions after the second block if a calculator demonstration is useful.', 0)

add('A4 / The complete classroom example', [
    T(['Stage', 'Formula', 'Example modulo 23'], [
        ['Key generation', 'y = gˣ', '2⁶ ≡ 18'],
        ['First element', 'c₁ = gᵏ', '2³ ≡ 8'],
        ['Alice’s factor', 's = yᵏ', '18³ ≡ 13'],
        ['Second element', 'c₂ = m × s', '9 × 13 ≡ 2'],
        ['Bob’s factor', 's = c₁ˣ', '8⁶ ≡ 13'],
        ['Inverse', 's⁻¹', '13 × 16 ≡ 1'],
        ['Recovery', 'm = c₂ × s⁻¹', '2 × 16 ≡ 9']], [245,245,366])],
    'The working subgroup has order 11. Its generator is 2. The ciphertext is (8, 2).',
    'Use this page as a single-screen reference for revision.', 0)
