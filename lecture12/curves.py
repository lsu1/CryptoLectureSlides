"""Teaching hours one and two. The coordinates are small teaching examples.

The first hour moves from the real curve to a separate finite-field curve.
The second uses the latter's order-seven subgroup for both classroom traces.
"""
from deck_schema import slide, P, M, T, D

first, second = [], []
hour = first
section, mode = 'ELLIPTIC CURVES', 'Geometry'

OLD = 'MH4311 / Lecture 17, Elliptic Curves'
DH = 'NIST SP 800-56A Rev. 3, §§5–6'
DSA = 'NIST FIPS 186-5, §6.4'
PARAMS = 'NIST SP 800-186, §3'


def add(title, blocks, take, notes, minutes, *, kind='normal', source=''):
    hour.append(slide(title, blocks, take=take, notes=notes, minutes=minutes,
                      kind=kind, source=source, section=section, mode=mode))


# Opening and the geometry of points. The cover takes one further minute.
add('Two uses of a curve at lab.example', [
    P('Alice uploads report 074 to the lab portal. Bob downloads it later and checks the approval record that Alice signed.'),
    T(['Question', 'What the system uses', 'Who checks the result?'], [
        ['Can Alice open a private connection to the portal?', 'In this TLS example, ephemeral elliptic-curve keys contribute to the traffic keys.', 'Alice’s browser and the portal each check the handshake.'],
        ['Can Bob verify Alice’s signed approval later?', 'The lab uses a separate elliptic-curve signing key for Alice.', 'Bob checks the record and signature with Alice’s public verification key.']],
      [269, 320, 267]),
    P('In Lecture 09 an exponent counted repeated multiplication. Here a scalar counts repeated addition of a point.')],
    'The connection ends when Alice leaves. Bob can still verify her signed record.',
    'Ask what Bob should keep for later review. He needs the signed record, the signature and a trusted means of identifying Alice’s key. The browser’s session keys belong to a different task.', 2.5)

add('Three questions for the evening', [
    T(['Time', 'Question', 'Activity'], [
        ['18:30–19:30', 'How do points add?', 'Read a curve drawing, then add and double points modulo 23.'],
        ['19:30–19:45', 'Break', ''],
        ['19:45–20:45', 'How do we use the points?', 'Work through a key agreement and verify a short signature.'],
        ['20:45–21:00', 'Break', ''],
        ['21:00–22:00', 'What changes with post-quantum cryptography?', 'Compare key establishment and signatures, then plan the university’s migration.']],
      [158, 292, 406])],
    'Use the supplied inverses and point tables. Appendix A1 collects the rules for the small curve.',
    'Give the class time to draw two columns for the connection and the approval. Return to them in the final hour when choosing what to migrate.', 1)

add('01 / A picture of point addition', [
    P('What makes a pair of coordinates a point on the curve?'),
    P('Which point cancels a given point?'),
    P('Where does the sum of two points appear in the drawing?')],
    'We start with real numbers so we can see how the rule works.',
    'Use this picture only for intuition. Later the coordinates will be remainders and the drawing will consist of separate points.', .5, kind='divider')

add('A curve with two possible heights', [
    P('On this real curve, fixing x fixes the square of y. At x = 1, both y = 1 and y = −1 work.'),
    D('real_curve', view='plain')],
    'Reflection across the horizontal axis changes the sign of y and preserves the equation.',
    'Trace upward and downward from x = 1. The curve is smooth. A standard curve must meet a nonsingularity condition, but the class does not need its derivation. In a real system the library uses an approved set of parameters.', 3.5,
    source=OLD + ', slides 6–9')

add('Which coordinates lie on the curve?', [
    M(r'y^2=x^3-x+1'),
    P('Substitute the proposed coordinates. The left and right sides must agree.'),
    T(['Candidate', 'Square of y', 'Value of x³ − x + 1', 'On the curve?'], [
        ['(0, 1)', '1', '0 − 0 + 1 = 1', 'Yes'],
        ['(1, −1)', '1', '1 − 1 + 1 = 1', 'Yes'],
        ['(1, 2)', '4', '1 − 1 + 1 = 1', 'No'],
        ['(3, 5)', '25', '27 − 3 + 1 = 25', 'Yes']], [175, 175, 298, 208])],
    'A point must satisfy the equation of the particular curve we have chosen.',
    'Cover the last column. Ask someone to check the negative y-coordinate out loud. Keep (0, 1), (1, −1) and (3, 5) on the board for the line construction.', 3.5)

add('Which point cancels (1, 1)?', [
    P('The inverse of a point has the same x-coordinate and the opposite y-coordinate.'),
    D('real_curve', view='inverse')],
    'Adding a point to its inverse gives the identity, written O.',
    'Point out the vertical line through the two points. Compare 5 + (−5) = 0 with a point plus its inverse. The identity has the role that zero plays in ordinary addition.', 3,
    source=OLD + ', slides 9–11')

# 20 minutes on the group operation, including a classification exercise.
section = 'POINT ADDITION'
add('The point at infinity', [
    P('We include one extra point O, called the point at infinity. It has no ordinary pair of coordinates.'),
    M(r'P+\mathcal O=P,\qquad P+(-P)=\mathcal O'),
    T(['Input', 'Reasoning', 'Sum'], [
        ['(1, 1) and O', 'Adding the identity leaves the point unchanged.', '(1, 1)'],
        ['(1, 1) and (1, −1)', 'The two points are inverses.', 'O'],
        ['O and O', 'The identity rule also applies to O itself.', 'O']], [225, 485, 146])],
    'O and the coordinate pair (0, 0) are different objects.',
    'Have students substitute (0, 0) into this curve. The two sides are zero and one, so the origin is not even on this particular curve.', 2)

add('The line through two points', [
    P('A line meets the curve again at −R. Reflect that point across the horizontal axis to get R.'),
    D('real_curve', view='addition')],
    'For P = (0, 1) and Q = (1, −1), the third intersection is (3, −5) and the sum is (3, 5).',
    'Follow the line from P through Q to the third intersection, then move vertically. Ask which sign the result should have. Adding the coordinates separately would give (1, 0), which fails the curve equation.', 2.5,
    source=OLD + ', slides 12–13')

add('Calculating the same sum', [
    P('For two different x-coordinates, the slope is the change in y divided by the change in x.'),
    M(r'P=(0,1),\quad Q=(1,-1),\quad \lambda=\frac{-1-1}{1-0}=-2'),
    T(['Coordinate of the sum', 'Rule', 'Substitution'], [
        ['x₃', 'λ² − x₁ − x₂', '(−2)² − 0 − 1 = 3'],
        ['y₃', 'λ(x₁ − x₃) − y₁', '(−2)(0 − 3) − 1 = 5']], [264, 236, 356]),
    P('The calculation gives (3, 5), just as the drawing did. The y-coordinate rule already includes the reflection.')],
    'Use the new x-coordinate when calculating the new y-coordinate.',
    'Write the coordinates of P above the first column of the calculation. Ask why subtracting y₁ gives the reflected point. There is no need to derive a cubic equation.', 3,
    source=OLD + ', slide 17')

add('A tangent gives the double', [
    P('When both inputs are P, the tangent takes the place of the line through two distinct points.'),
    D('real_curve', view='doubling')],
    'Here the tangent at (1, 1) meets the curve again at (−1, −1), so the double is (−1, 1).',
    'This is a new choice of P. Ask how the reflection step compares with addition. At a vertical tangent the double is O, which we handle before computing any slope.', 2,
    source=OLD + ', slides 18–19')

add('The slope for doubling', [
    P('For a curve of the form y² = x³ + ax + b, the tangent slope at P uses the coefficient a. Here a = −1.'),
    M(r'P=(1,1),\qquad \lambda=\frac{3x_1^2+a}{2y_1}=\frac{3\cdot1^2-1}{2\cdot1}=1'),
    T(['Coordinate', 'Same rule with both inputs equal', 'Result'], [
        ['x₃', 'λ² − 2x₁', '1² − 2 = −1'],
        ['y₃', 'λ(x₁ − x₃) − y₁', '1 × (1 − (−1)) − 1 = 1']], [154, 390, 312]),
    P('The formula applies here because the denominator is nonzero.')],
    'Doubling changes the slope calculation. The two coordinate steps stay the same.',
    'Supply the tangent formula. Students only need to select the correct slope and substitute. Check that x = −1 gives y² = 1 on this curve.', 2.5,
    source=OLD + ', slide 24')

add('Which rule applies first?', [
    P('Check the identity and inverse cases before calculating a slope.'),
    T(['Inputs', 'Action', 'Why'], [
        ['One input is O', 'Return the other input.', 'O is the identity.'],
        ['A point and its inverse', 'Return O.', 'The line is vertical.'],
        ['Same point with nonzero y', 'Use the tangent slope.', 'The sum is a double.'],
        ['Different x-coordinates', 'Use the two-point slope.', 'The denominator is nonzero.']],
      [276, 273, 307]),
    P('A point with y = 0 is its own inverse. Doubling it gives O.')],
    'The special cases also explain why we never divide by zero.',
    'Circle the first two rows. If the class asks about a point with y = 0, show that its reflection has exactly the same coordinates. A finite-field example follows later.', 2)

add('Exercise 1 / Which rule would you use?', [
    P('Take P = (0, 1), Q = (1, −1) and U = (1, 1) on the real curve y² = x³ − x + 1.'),
    T(['Sum', 'Choice of rule', 'Result if immediate'], [
        ['P + O', '?', '?'],
        ['Q + U', '?', '?'],
        ['P + Q', '?', 'No calculation needed'],
        ['U + U', '?', 'No calculation needed']], [165, 340, 351]),
    P('Choose the identity, inverse, two-point or tangent rule. Give a reason for each choice.')],
    'Pairs · 3 minutes. Take two rows each and explain your choices to your partner.',
    'Ask students to work without formulas. If they start calculating slopes, bring them back to the coordinates that decide the case.', 3)

add('Solution 1 / The four choices', [
    T(['Sum', 'Choice', 'Reason'], [
        ['P + O', 'Identity', 'The result is P = (0, 1).'],
        ['Q + U', 'Inverse', 'The x-coordinates agree and the y-coordinates are opposites. The sum is O.'],
        ['P + Q', 'Two-point slope', 'The x-coordinates differ. The earlier drawing gives (3, 5).'],
        ['U + U', 'Tangent slope', 'Both inputs are (1, 1). The earlier tangent gives (−1, 1).']],
      [121, 202, 533], hi=[(2, 1)]),
    P('Q + U and U + U both start with the same x-coordinate in each input. The y-coordinates decide which rule applies.')],
    'When x-coordinates agree, compare the y-coordinates before choosing a rule.',
    'Ask why U + U is not the inverse case. U has y = 1, so its inverse is Q. The same choices will work when each coordinate is a remainder modulo a prime greater than three.', 3)

# Field arithmetic. Preserve the example and coordinate choices from Lecture 17.
section, mode = 'PRIME FIELDS', 'Field'
add('02 / A curve modulo 23', [
    P('What replaces a smooth curve when coordinates are remainders?'),
    P('How can we divide using modular multiplication?'),
    P('Can we still check a sum by substituting its coordinates?')],
    'The new curve uses the coefficient a = 1. We will reduce every coordinate modulo 23.',
    'Erase the old equation before putting the new one on the board. We are changing both the arithmetic and the coefficient of x.', 1, kind='divider')

add('Two points on a new curve', [
    P('In the prime field with 23 elements, each coordinate is one of the integers from 0 to 22. Equality means that the remainders agree.'),
    M(r'E:\quad y^2\equiv x^3+x+1\pmod{23}'),
    T(['Point', 'Left side', 'Right side', 'Remainder'], [
        ['P = (3, 10)', '10² = 100', '3³ + 3 + 1 = 31', 'Both give 8'],
        ['Q = (18, 3)', '3² = 9', '18³ + 18 + 1 = 5,851', 'Both give 9']], [194, 166, 295, 201]),
    P('Both points satisfy the new equation. The coefficient of x has changed from −1 to +1.')],
    'The field prime p = 23 sets the rule for coordinate arithmetic.',
    'For a short check, use 18 ≡ −5. Then (−5)³ − 5 + 1 = −129, with remainder 9. For instructors, the nonsingularity expression is 4 + 27 ≡ 8 modulo 23.', 2,
    source=OLD + ', slides 26 and 29')

add('The finite set of points', [
    P('Each dot represents one coordinate pair that satisfies the equation modulo 23.'),
    D('field_points', view='all')],
    'The plot contains 27 coordinate pairs. Including O brings the group order to 28.',
    'Ask the class to locate P and Q. Explain why no line connects the dots. We now use the coordinate rules and modular arithmetic to compute a sum.', 2,
    source=OLD + ', slides 30–31')

add('The inverse of (3, 10)', [
    P('Keep x = 3 and replace 10 by its additive inverse. Since 10 + 13 = 23, the new y-coordinate is 13.'),
    D('field_points', view='inverse')],
    'On this curve (3, 10) + (3, 13) = O. The point (4, 0) is its own inverse.',
    'For (4, 0), show that 4³ + 4 + 1 = 69 is divisible by 23. There is only one point in this column, and doubling it gives the identity.', 1.5,
    source=OLD + ', slide 32')

add('Division modulo 23', [
    P('To divide by a nonzero field element, multiply by its multiplicative inverse. Here are the inverses for our two slopes.'),
    T(['Denominator', 'Multiply by', 'Check modulo 23'], [
        ['15', '20', '15 × 20 = 300 = 13 × 23 + 1'],
        ['20', '15', '20 × 15 = 300 = 13 × 23 + 1']], [230, 190, 436]),
    M(r'\frac{-7}{15}\equiv(-7)\cdot20\equiv-140\equiv21\pmod{23}'),
    P('A quick check gives 15 × 21 = 315, which has remainder 16, the same as −7.')],
    'The inverse of a denominator is a number. The inverse of a curve point is a point.',
    'Supply both inverses so students can concentrate on the geometry. Demonstrate that −140 + 7 × 23 = 21. Keep this result visible for the next calculation.', 2,
    source=OLD + ', slides 32–35')

add('The slope from P to Q', [
    P('Take P = (3, 10) and Q = (18, 3). The x-coordinates differ, so use the two-point rule.'),
    T(['Quantity', 'Calculation', 'Value'], [
        ['Change in y', '3 − 10', '−7'],
        ['Change in x', '18 − 3', '15'],
        ['Inverse of the denominator', '15 × 20 ≡ 1 modulo 23', '20']], [311, 350, 195]),
    M(r'\lambda\equiv(y_2-y_1)(x_2-x_1)^{-1}\equiv(-7)\cdot20\equiv21\pmod{23}')],
    'The slope is 21. You can also use −2, since the two numbers differ by 23.',
    'Ask which quantities come directly from the coordinates. Keep the subtraction order the same for both differences. A negative intermediate value is fine.', 2.5,
    source=OLD + ', slide 33')

add('The coordinates of P + Q', [
    P('Use λ = 21, then the new x-coordinate, in the same two steps as in the drawing.'),
    M(r'\begin{aligned}x_3&\equiv21^2-3-18=420\equiv6\pmod{23},\\[4pt]y_3&\equiv21(3-6)-10=-73\equiv19\pmod{23}.\end{aligned}'),
    T(['Check (6, 19)', 'Ordinary integer', 'Remainder modulo 23'], [
        ['Left side', '19² = 361', '16'],
        ['Right side', '6³ + 6 + 1 = 223', '16']], [238, 300, 318])],
    'The sum is (6, 19). Both sides of the curve equation give the same remainder.',
    'An efficient alternative uses λ = −2. The first step gives −17 ≡ 6. The second gives 6 − 10 ≡ 19. Substitution checks membership and helps catch arithmetic slips.', 3,
    source=OLD + ', slide 34')

add('Where does the sum land?', [
    P('Locate the input points and their sum on the same plot. The coordinate rules give the result.'),
    D('field_points', view='addition')],
    'Adding coordinates separately would give (21, 13). The curve addition rule gives (6, 19).',
    'Ask students which point to mark for the inverse of the answer. It is (6, 4) because 19 + 4 = 23. This also rehearses the inverse operation while the grid is on screen.', 1.5)

add('Exercise 2 / Double the point P', [
    P('Use P = (3, 10) on y² ≡ x³ + x + 1 modulo 23. The curve coefficient is a = 1. The inverse of 20 modulo 23 is 15.'),
    M(r'\lambda\equiv (3x_1^2+a)(2y_1)^{-1}\pmod{23}'),
    T(['Step', 'Substitution', 'Remainder'], [
        ['Tangent slope', '(3 × 3² + 1) × 15', '?'],
        ['New x-coordinate', 'λ² − 2 × 3', '?'],
        ['New y-coordinate', 'λ × (3 − new x) − 10', '?']], [245, 366, 245]),
    P('Check that your final coordinate pair satisfies the curve equation.')],
    'Pairs · 4 minutes. One partner computes the coordinates and the other checks the result.',
    'Give the class four minutes. If needed, ask which denominator came from 2y. The two inputs are the same point, so the tangent rule applies.', 4)

add('Solution 2 / The double is (7, 12)', [
    T(['Step', 'Integer calculation', 'Remainder modulo 23'], [
        ['Tangent slope', '(3 × 9 + 1) × 15 = 420', '6'],
        ['New x-coordinate', '6² − 2 × 3 = 30', '7'],
        ['New y-coordinate', '6 × (3 − 7) − 10 = −34', '12']], [228, 357, 271]),
    P('Substitute (7, 12) into both sides of the equation.'),
    M(r'12^2=144\equiv6,\qquad 7^3+7+1=351\equiv6\pmod{23}')],
    'One doubling step takes us from P = (3, 10) to 2P = (7, 12).',
    'Ask for the first row before revealing the rest. Adding twice the modulus to −34 gives 12. Distinguish the slope 6 from the coordinates of the answer.', 3,
    source=OLD + ', slides 35–36')

add('Doubling on the field plot', [
    P('A second doubling would take us from 2P to 4P. Keep the coordinates (7, 12) for after the break.'),
    D('field_points', view='doubling')],
    'P + Q and P + P use different slopes. Both calculations finish on the same curve.',
    'Have the class predict the next operation for computing 4P. It is a tangent calculation at (7, 12). Recap which quantities were supplied and which were calculated.', 2.5)

# A new hour. The field remains the same, but G will generate a smaller group.
hour = second
section, mode = 'SCALAR MULTIPLICATION', 'Points'
add('03 / From points to public keys', [
    P('How can two doublings give us a useful base point?'),
    P('Which number counts the multiples of that point?'),
    P('How can Alice and Bob reach the same point independently?')],
    'Keep the field prime 23 and the point 2P = (7, 12) on the board.',
    'Ask a student what 4P means. They can add P four times starting from O, or double P and double the result.', .5, kind='divider')

add('What does multiplying a point mean?', [
    P('Scalar multiplication adds copies of one point. The scalar is a whole number in these examples.'),
    M(r'3P=P+P+P,\qquad 4P=2P+2P,\qquad 5P=4P+P'),
    T(['Quantity', 'How to read it', 'Value on our curve'], [
        ['0P', 'Start at the identity.', 'O'],
        ['P', 'Use the original point.', '(3, 10)'],
        ['2P', 'Add P to itself.', '(7, 12)']], [175, 405, 276]),
    P('Multiplying each coordinate by 2 would give (6, 20), a different result.')],
    'Repeated point addition uses the curve’s addition rule at every step.',
    'Build 5P with two doublings and one addition. Only the meaning of this notation is needed. Leave scalar multiplication in deployed software to a vetted library.', 2,
    source=OLD + ', slides 37–40')

add('A second doubling gives our base point', [
    P('Set G = 4P. We already know 2P = (7, 12), so double (7, 12) once more. Work modulo 23.'),
    T(['Quantity', 'Substitution', 'Remainder'], [
        ['Denominator', '2 × 12 = 24', '1'],
        ['Tangent slope', '(3 × 7² + 1) × 1 = 148', '10'],
        ['New x-coordinate', '10² − 2 × 7 = 86', '17'],
        ['New y-coordinate', '10 × (7 − 17) − 12 = −112', '3']], [248, 412, 196], hi=[(1, 2)]),
    M(r'G=4P=(17,3)')],
    'Here the denominator reduces to 1, so its inverse is also 1.',
    'Use the supplied arithmetic as a recap. The choice of G gives a short cycle that everyone can follow on paper. Real protocols specify a base point as part of a standard set of parameters.', 2.5)

add('The subgroup generated by G', [
    P('Starting at O and adding G repeatedly visits the six highlighted points before returning to O.'),
    D('field_points', view='subgroup')],
    'The whole curve has 28 points. The subgroup generated by G has 7, including O.',
    'Count only the orange dots and add the identity. The other curve points still exist. They are outside this particular cycle of multiples of G.', 2.5,
    source=OLD + ', slides 40 and 46')

add('Seven additions bring us back to O', [
    P('The order of G is the smallest positive number of additions that brings us back to O.'),
    D('multiple_cycle'),
    M(r'9G=7G+2G=\mathcal O+2G=2G=(13,16)')],
    'The same point reappears whenever the scalar increases by 7.',
    'Keep this number line visible during the next examples. Point out the matching x-coordinates of G and 6G, then 2G and 5G. Each pair adds to O.', 3)

add('Which number goes in the calculation?', [
    T(['Symbol', 'Value here', 'How we use it'], [
        ['Field prime p', '23', 'Reduce coordinates and slopes modulo 23.'],
        ['Full group order', '28', 'Count all the points on the curve, including O.'],
        ['Base point order n', '7', 'Reduce a multiple of G by removing groups of seven copies of G.'],
        ['Cofactor', '28 ÷ 7 = 4', 'Compare the size of the whole group with the size of the subgroup.']],
      [228, 157, 471]),
    P('For instance, 10G = 3G = (5, 4). The scalar 10 reduces modulo 7. The two coordinates are still residues modulo 23.')],
    'In this example, use 23 for coordinates and 7 for scalars attached to G.',
    'This is the same distinction as in the group from Lecture 09. Write p and n above two columns and keep both visible when the signature example begins.', 2.5,
    source=OLD + ', slides 39–40 and 45–46')

add('From a teaching curve to a named curve', [
    P('Both sides need an agreed curve, base point, subgroup order and encoding. Real systems use named parameter sets with precisely defined operations.'),
    T(['Example', 'What to recognise'], [
        ['The curve modulo 23', 'We chose it for arithmetic by hand. It has only 28 points.'],
        ['P-256', 'Also called secp256r1. Some protocols use this curve for key agreement or signatures with separate key pairs.'],
        ['X25519', 'A key agreement function using Curve25519. It has its own coordinate representation and rules.']],
      [252, 604]),
    P('The protocol and library handle the detailed parameters, encodings and checks.')],
    'A named group lets the two parties agree on a complete set of rules.',
    'Avoid equating P-256 with secp256k1. The textbook short Weierstrass formulas from the board do not describe the X25519 interface. A student should be able to recognise each use without memorising constants.', 2,
    source=PARAMS + '  /  RFC 7748, §§5–6')

# A complete exchange followed by an independent exercise and its application.
section, mode = 'KEY AGREEMENT', 'ECDH'
add('Two routes to the same shared point', [
    P('Alice and Bob practise elliptic-curve Diffie–Hellman (ECDH). The two partners know the same base point G.'),
    T(['Operation', 'Diffie–Hellman', 'Elliptic-curve version'], [
        ['Alice publishes', 'A power of the generator', 'A = aG'],
        ['Bob publishes', 'Another power of the generator', 'B = bG'],
        ['Alice computes', 'Bob’s public value raised to a', 'aB'],
        ['Bob computes', 'Alice’s public value raised to b', 'bA']], [193, 350, 313]),
    M(r'aB=a(bG)=(ab)G=b(aG)=bA')],
    'Each person combines their own private scalar with the other person’s public point.',
    'Link this equality to kY = xR from Lecture 09. The letters a and b now denote private scalars. The curve and its coefficients have already been fixed.', 2,
    source=DH)

add('Alice and Bob prepare their public points', [
    P('For this classroom run, Alice has the private scalar a = 2 and Bob has b = 3. The public base point is G = (17, 3).'),
    D('multiple_cycle'),
    P('Alice reads A = 2G = (13, 16). Bob reads B = 3G = (5, 4).')],
    'Both can prepare their points before they receive a message from the other person.',
    'Give the scalars to the two sides of the room. A real ephemeral exchange samples fresh private scalars using the library’s key-generation procedure. Here both values are supplied for reproducibility.', 2,
    source=DH)

add('What crosses the connection?', [
    P('This drawing isolates the key shares. The complete protocol also authenticates the handshake.'),
    D('exchange', left='Alice', right='Bob', messages=[
        ('right', 'A = (13, 16)'), ('left', 'B = (5, 4)')]),
    T(['Alice keeps', 'Bob keeps', 'Both know'], [
        ['Her private scalar 2', 'His private scalar 3', 'G and the two exchanged points']],
      [245, 230, 381])],
    'Neither party sends a private scalar or the resulting shared point.',
    'Ask the class to trace the two messages and circle the public information. The small integers are visible here only because we are checking an honest execution together.', 2.5,
    source=DH)

add('Both partners obtain (17, 20)', [
    T(['Partner', 'Received point', 'Local operation', 'Result'], [
        ['Alice', 'B = (5, 4)', '2B = 2(3G) = 6G', '(17, 20)'],
        ['Bob', 'A = (13, 16)', '3A = 3(2G) = 6G', '(17, 20)']], [144, 216, 301, 195], hi=[(1, 3), (2, 3)]),
    P('Alice doubles B. Bob doubles A and adds one more A. Their two calculations end at the same point.'),
    M(r'6G=-G=(17,-3\bmod23)=(17,20)')],
    'The equality 6G + G = 7G = O gives a quick check on the result.',
    'The scalar labels summarise how the example was generated. Each partner can work directly with the received coordinates. Alice computes 2(5, 4) and Bob computes 3(13, 16).', 2.5,
    source=DH)

add('A point becomes key material', [
    P('For the prime-field ECDH example, each party takes the shared point’s x-coordinate and encodes it as the protocol specifies.'),
    D('flow', items=[('Point', '(17, 20)'), ('Coordinate', 'x = 17'),
                     ('Key derivation', 'Shared context'), ('Traffic keys', 'One per direction')]),
    P('The key derivation function (KDF) also receives the agreed protocol inputs. Distinct labels can separate the keys used in each direction.')],
    'The number 17 is a classroom result. The protocol determines the actual keys used for traffic.',
    'Ask students where the two sides must agree on encodings and context. A real specification fixes the field-element width, byte order and key schedule. The small group is purely illustrative.', 2,
    source=DH + '  /  RFC 8446, §7.1')

add('Exercise 3 / A second ECDH exchange', [
    P('In a new classroom run Alice has a = 3 and Bob has b = 4. Use the same base point of order 7.'),
    T(['Multiple', 'G', '2G', '3G', '4G', '5G', '6G'], [
        ['Point', '(17, 3)', '(13, 16)', '(5, 4)', '(5, 19)', '(13, 7)', '(17, 20)']],
      [135, 112, 130, 106, 122, 120, 131]),
    T(['Partner', 'Public point sent', 'Shared point computed'], [
        ['Alice', 'A = 3G = ?', '3B = ?'],
        ['Bob', 'B = 4G = ?', '4A = ?']], [158, 317, 381]),
    P('Use the supplied scalars to check the common multiple. Which coordinate will enter the key derivation step?')],
    'Pairs · 4 minutes. Work from opposite ends of the exchange, then compare results.',
    'Remind the pairs that 7G = O. Let them choose between repeated addition and reducing the known scalar product by 7. The message sent is the public point.', 4)

add('Solution 3 / Twelve copies reduce to five', [
    T(['Partner', 'Public point sent', 'Calculation with the received point'], [
        ['Alice', 'A = 3G = (5, 4)', '3B = 3(4G) = 12G'],
        ['Bob', 'B = 4G = (5, 19)', '4A = 4(3G) = 12G']], [158, 317, 381]),
    M(r'12G=(7+5)G=\mathcal O+5G=(13,7)'),
    P('The parties obtain the same x-coordinate, 13. They encode it and use the agreed key schedule.'),
    P('As a second check, 5G is the inverse of 2G = (13, 16). The opposite y-coordinate modulo 23 is 7.')],
    'The public points differ. The shared point and its encoded x-coordinate agree.',
    'Ask which modulus reduced 12 and which modulus turned −16 into 7. Each partner multiplies the received point by a private scalar. Simply adding the two public points would produce O in this example.', 3)

add('Which checks belong to the protocol?', [
    P('Suppose Alice’s browser receives a public point during a handshake. It needs to check the input and establish who participated.'),
    T(['Question', 'How it is answered'], [
        ['Is the encoding valid?', 'The library decodes the input according to the negotiated group.'],
        ['Is the public point acceptable?', 'For full validation on our curve, check the coordinates, curve equation, nonidentity and subgroup condition.'],
        ['Who supplied this key share?', 'The authenticated handshake binds the exchanged values to the peer’s identity.']],
      [308, 548]),
    P('The required validation procedure depends on the chosen group and protocol.')],
    'A correctly formed point alone tells Alice nothing about the peer’s name.',
    'For a full short Weierstrass validation, the subgroup test is n times the candidate point equals O, with a separate nonidentity check. X25519 has different input and output rules. Students should call the appropriate library interface.', 2.5,
    source='NIST SP 800-56A Rev. 3, §5.6.2.3  /  RFC 8446, §4.2.8.2')

add('Back to the portal handshake', [
    P('Alice’s browser now connects to lab.example. Consider a TLS 1.3 handshake with an ephemeral curve exchange and server certificate authentication.'),
    T(['Handshake evidence', 'What the browser learns'], [
        ['Ephemeral ECDH key shares', 'Both sides can compute a shared secret.'],
        ['Validated certificate and service name', 'The browser identifies an authorised public key for lab.example.'],
        ['CertificateVerify', 'The server signs the handshake transcript with its certified key.'],
        ['Finished', 'The server confirms the handshake secrets and transcript.']],
      [354, 502])],
    'The server can authenticate with a signing key that is separate from its temporary ECDH key.',
    'Return to the sequence from Lecture 11. Use a server certificate with an ECDSA verification key as one possible choice. The negotiated group and signature scheme are separate decisions.', 2,
    source='RFC 8446, §§4.2.8 and 4.4  /  RFC 9525')

add('Who signed the approval?', [
    P('The TLS connection authenticates lab.example to Alice. Later, Bob needs evidence that Alice’s signing key approved version 1 of report 074.'),
    T(['Evidence', 'Key owner', 'What Bob can verify later'], [
        ['Portal handshake signature', 'The portal', 'It concerns a particular TLS handshake.'],
        ['Signed approval record', 'Alice', 'The signature covers the exact approval bytes.'],
        ['Signed record with a PDF digest', 'Alice', 'Bob can also compare the file with the signed digest.']],
      [294, 175, 387]),
    P('Bob obtains Alice’s authenticated public verification key and the saved approval record.')],
    'A portal signature and a document signature answer different questions.',
    'Recall the LAB1 and LAB2 records from Lecture 10. Ask which one identifies an exact PDF. With LAB2 Bob also needs to compute the digest and check the file version.', 2.5,
    source='MH6003 / Lecture 10, slides 12–14 and 86  /  RFC 8446, §4.4.3')

# A single, fully supplied ECDSA trace. Highlight roles instead of derivations.
section, mode = 'DIGITAL SIGNATURES', 'ECDSA'
add('04 / Signing the approval record', [
    P('Alice uses a dedicated key to sign the approval with ECDSA.'),
    P('Bob receives the record and two signature integers.'),
    P('Which inputs can Bob use to verify the signature? Follow the supplied values from Alice to Bob.')],
    'ECDSA is the Elliptic Curve Digital Signature Algorithm.',
    'Reuse the seven-point table to keep the arithmetic short. The signing key is independent of the key agreement examples. The class will be given all inverses and intermediate point products.', .5, kind='divider')

add('What Alice and Bob need', [
    P('We use the same teaching group of order 7. Alice has a separate private signing scalar d = 5. The table gives her public point Y = 5G = (13, 7).'),
    T(['Input', 'Alice signs', 'Bob verifies'], [
        ['Record', 'Hashes the approval bytes.', 'Hashes the same approval bytes.'],
        ['Message integer e', 'Uses the supplied value 4.', 'Uses the same value 4.'],
        ['Key', 'Uses her private scalar d.', 'Uses her authenticated public point Y.']],
      [218, 285, 353]),
    P('For this example assume the first three digest bits are 100. They give the integer 4. The actual hash depends on the exact bytes.')],
    'The order 7 has three bits, so this small example keeps three bits from a longer digest.',
    'This is a hypothetical digest prefix for an arithmetic example, not a measured digest of report 074. ECDSA uses the leftmost bits up to the order’s bit length when the digest is longer. Give the class e = 4 directly.', 3,
    source=DSA + '  /  ' + OLD + ', slides 54–56')

add('Alice forms the first signature integer', [
    P('For this hand calculation, Alice’s signing procedure uses the private per-message value k = 2. Read the point 2G from the table.'),
    D('flow', items=[('Private value', 'k = 2'), ('Point', '2G = (13, 16)'),
                     ('x-coordinate', '13'), ('First integer', '13 mod 7 = 6')]),
    M(r'R=kG,\qquad r=x(R)\bmod n=13\bmod 7=6')],
    'The x-coordinate lives in the field. ECDSA reduces it modulo the subgroup order to get r.',
    'Use a finger to follow the change from a point to a number. In practice the signing library securely samples k or derives it with the specified deterministic procedure. The fixed value here belongs only to the hand calculation.', 2,
    source=DSA)

add('Alice completes the signature', [
    P('Use the supplied inverse of 2 modulo 7. It is 4 because 2 × 4 = 8 leaves remainder 1.'),
    M(r's=(e+d\,r)\,k^{-1}\bmod n'),
    T(['Step', 'Values', 'Result'], [
        ['Combine the message and signing values', '4 + 5 × 6', '34'],
        ['Multiply by the inverse', '34 × 4', '136'],
        ['Reduce modulo 7', '136 = 19 × 7 + 3', 's = 3']], [390, 279, 187]),
    P('Both r and s are nonzero. Alice sends the record and the pair (6, 3). She keeps d and k secret.')],
    'The signature is a pair of integers. Bob verifies it against the original record.',
    'Read each row without deriving the equation. With a randomly sampled k the signing procedure retries if either component is zero. Actual signatures use a standard curve and an agreed encoding.', 2.5,
    source=DSA)

add('Bob starts with the public inputs', [
    P('Bob validates Alice’s public key and its link to her identity. He checks that r = 6 and s = 3 are both between 1 and 6, and obtains e = 4 from the record.'),
    T(['Public calculation', 'Substitution modulo 7', 'Value'], [
        ['Inverse of s', '3 × 5 = 15 ≡ 1', 'w = 5'],
        ['Weight for G', 'e × w = 4 × 5 = 20', '6'],
        ['Weight for Y', 'r × w = 6 × 5 = 30', '2']], [263, 406, 187]),
    M(r'R^{\prime}=6G+2Y')],
    'The verifier uses the public points G and Y with weights derived from the message and signature.',
    'Let students identify every input on Bob’s side. The two public weights are already computed for them. In a production application the library handles the signature and public-key checks, and the application enforces trust and policy.', 2.5,
    source=DSA)

add('Exercise 4 / Should Bob accept?', [
    P('Bob needs the point 6G + 2Y. Use the values in the table to find the sum.'),
    T(['Known quantity', 'Point on the curve'], [
        ['6G', '(17, 20)'],
        ['2Y, the double of (13, 7)', '(5, 4), which is 3G'],
        ['2G', '(13, 16)']], [446, 410]),
    P('1. Replace 2Y by 3G. What is 6G + 3G when 7G = O?'),
    P('2. If the sum is O, reject. Otherwise reduce its x-coordinate modulo 7 and compare with r = 6. What is Bob’s decision?')],
    'Pairs · 4 minutes. Use the supplied point products. All earlier checks have passed.',
    'Ask one partner to find the point and the other to make the final comparison. If a pair starts using the private signing scalar, direct them to the public doubling result printed in the table.', 4,
    source=DSA)

add('Solution 4 / The public check agrees', [
    P('Substitute the supplied public point product 2Y = 3G. Remove one complete cycle of seven copies of G.'),
    M(r'R^{\prime}=6G+3G=9G=2G=(13,16)'),
    T(['Check', 'Observation', 'Decision'], [
        ['Is the result the identity?', 'It has coordinates (13, 16).', 'Continue.'],
        ['What is its reduced x-coordinate?', '13 mod 7 = 6', 'Compare with r.'],
        ['Does it agree?', '6 equals the received r = 6.', 'Accept.']], [321, 299, 236], hi=[(3, 2)]),
    P('Bob used the message, signature, agreed parameters and Alice’s authenticated public key.')],
    'The signature verifies for these bytes. The lab still checks Alice’s authority to approve the report.',
    'If a student asks where 2Y came from, doubling (13, 7) gives slope 10 modulo 23 and the point (5, 4). The class can accept this supplied intermediate value. Keep the final comparison separate from policy.', 3,
    source=DSA)

add('Which keys will the university replace?', [
    P('The university is testing ECDSA for the portal in place of the RSA-PSS signature in Lecture 11. Where else does it use elliptic curves?'),
    T(['Use', 'Current example', 'Question for the migration team'], [
        ['Session secrets', 'Ephemeral ECDH', 'How can the endpoints establish a new shared secret?'],
        ['Portal authentication', 'Certificate and ECDSA handshake signature', 'Which verification keys and certificate chains will browsers trust?'],
        ['Approval records', 'Alice’s ECDSA signature', 'How will Bob verify records and keep the evidence over time?']],
      [221, 276, 359]),
    P('An update to session key establishment leaves both signature decisions open.')],
    'After the break, compare the post-quantum options for each job in the table.',
    'Invite a student to name the key establishment mechanism introduced in Lecture 11. Then point to the separate rows for authentication and approval before pausing for the break.', 2.5)
