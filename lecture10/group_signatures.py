"""Lecture 10, second hour. Classical ElGamal, standards and applications.

The small integer exercises check signature correctness by hand. The application
examples refer to standard signing and verification procedures.
"""
from deck_schema import slide, P, B, M, D, T

slides = []


def _add(title, blocks, take, notes, minutes=2):
    slides.append(slide(title, blocks, section=_section, mode=_mode,
                        notes=notes, minutes=minutes, take=take))


def _divider(title, questions, take, notes):
    slides.append(slide(title, [P(q) for q in questions], section=_section,
                        kind='divider', minutes=.5, take=take, notes=notes))


_section, _mode = 'ELGAMAL SIGNATURES', 'ElGamal'
_divider('03 / ElGamal signatures', [
    'Why do we need two different moduli?',
    'How can Carol check a signature with public information alone?',
    'Why do both sides of the verification equation agree?'],
    'We will use small integers so that every step fits on paper.',
    'Return to Carol, the independent reviewer. For this hour she verifies a classroom signature. '
    'The report example in the first hour uses RSA-PSS.')

_add('Same prime, different group', [
    P('In Lecture 09, repeated multiplication by 2 visited eleven values modulo 23. '
      'For classical ElGamal signatures we use the full multiplicative group.'),
    T(['Quantity', 'Lecture 09 encryption example', 'Signature example'], [
        ['Prime p', '23', '23'],
        ['Generator g', '2', '5'],
        ['Group order', '11', '22'],
        ['Key owner', 'Bob, the recipient', 'Alice, the signer']],
        [221, 337, 298], hi=[(3, 2)]),
    P('Starting at 1, multiplication by 5 visits every nonzero residue before returning to 1.')],
    'The prime determines how we multiply. The chosen group determines when exponents repeat.',
    'The earlier example used a subgroup of order 11. These are different classroom key pairs. '
    'Ask whose public key Carol needs when Alice signs a document.')

_add('Where do we reduce each number?', [
    P('For p = 23 and g = 5, the first return to 1 takes 22 multiplications.'),
    T(['Exponent j', '0', '1', '2', '3', '4', '5', '6', '7', '11', '22'],
      [['5ʲ mod 23', '1', '5', '2', '10', '4', '20', '8', '17', '22', '1']],
      [186, 67, 67, 67, 67, 67, 67, 67, 67, 67, 67], hi=[(1, 1), (1, 10)]),
    M(r'5^{29}=5^{22}\cdot 5^7\equiv 1\cdot 17\equiv 17 \pmod{23}'),
    B('Reduce an exponent such as 29 modulo 22.'),
    B('Reduce the resulting group element, such as 5⁷, modulo 23.')],
    'The two operations use different moduli even though both appear in one calculation.',
    'The table shows selected powers and skips several columns. Ask what the answer 7 means after reducing 29. '
    'It tells us which power to compute. The value of that power is 17.', 2.5)

_add('Alice creates a signing key', [
    P('Let p be prime and let g generate the nonzero residues modulo p. '
      'Alice samples a private exponent x uniformly from 1 through p − 2.'),
    M(r'y=g^x\bmod p'),
    P('For the classroom example, take p = 23, g = 5 and x = 6.'),
    M(r'y=5^6\bmod 23=(5^4\cdot5^2)\bmod23=(4\cdot2)\bmod23=8'),
    T(['Alice keeps private', 'Carol authenticates before verification'],
      [['The exponent x = 6', 'Alice’s public key (p, g, y) = (23, 5, 8)']], [327, 529])],
    'The signing key belongs to Alice. Carol only needs an authentic copy of the public key.',
    'Keep (23, 5, 8) on the board until the pair exercise. The class sees the private value to check the arithmetic. '
    'In an application, the signing component protects it.')

_add('A signature has two components', [
    P('Alice converts the agreed hash of the message into an integer h. '
      'For each signature she samples a fresh secret k uniformly from the allowed values.'),
    M(r'1\le k\le p-2,\qquad \gcd(k,p-1)=1'),
    M(r'r=g^k\bmod p,\qquad s=(h-xr)\,k^{-1}\bmod (p-1)'),
    B('The gcd condition ensures that k has an inverse modulo p − 1.'),
    B('In this version, Alice samples a new k and recomputes both components if s = 0.')],
    'Alice sends the message and the signature (r, s). She keeps x and k secret.',
    'Read r as the integer representative between 1 and p − 1 when substituting it into the formula for s. '
    'The strict range for s matches the convention in the reference deck.', 3)

_section = 'WORKED SIGNATURE'
_add('First component / a power modulo 23', [
    P('Take the classroom hash integer h = 13. For this signature Alice uses k = 7. '
      'The value is allowed because gcd(7, 22) = 1.'),
    T(['Power', 'Calculation modulo 23', 'Remainder'], [
        ['5²', '25 = 23 + 2', '2'],
        ['5⁴', '2² = 4', '4'],
        ['5⁷', '5⁴ × 5² × 5 ≡ 4 × 2 × 5 = 40', '17']],
      [147, 518, 191], hi=[(3, 2)]),
    M(r'r=5^7\bmod23=17')],
    'The first component depends on g, k and p. Alice uses h in the second component.',
    'We supply a small h to isolate the signature calculation. It is a teaching input, unrelated to the actual SHA-256 digest of report 074. '
    'Ask which exponent must have a multiplicative inverse.')

_add('Second component / an inverse modulo 22', [
    P('We need the inverse of 7 modulo the group order 22. Multiplication gives a quick check.'),
    M(r'7\cdot19=133=6\cdot22+1,\qquad 7^{-1}\equiv19\pmod{22}'),
    P('Now substitute h = 13, x = 6 and r = 17.'),
    M(r'\begin{aligned}h-xr&=13-6\cdot17=-89\equiv-1\pmod{22},\\[3pt]'
      r's&=(-1\cdot19)\bmod22=3.\end{aligned}'),
    P('The pair (17, 3) is ready to send.')],
    'The residue −1 makes the final multiplication easy. Its nonnegative representative is 21.',
    'Pause for the negative remainder. Adding 88 to −89 gives −1, then adding 22 to −19 gives 3. '
    'Students who prefer nonnegative values can reduce 21 × 19 modulo 22.', 2.5)

_add('What leaves Alice’s device?', [
    P('Follow the two uses of the fresh secret k. The long-term signing exponent x enters the second calculation.'),
    D('elg_sign'),
    P('Carol receives the message and (17, 3). She computes h from the received message herself.')],
    'A verifier can work entirely from the message, signature and authenticated public key.',
    'Cover the values x and k. Ask the class to name the three public inputs available to Carol before advancing.', 1.5)

_section = 'VERIFICATION'
_add('The public verification rule', [
    P('Carol checks that the signature components are integers in the allowed ranges. '
      'She already has Alice’s authenticated public key (p, g, y).'),
    M(r'1\le r\le p-1,\qquad 1\le s\le p-2'),
    P('If either check fails, she rejects. Otherwise she computes h from the message and compares two residues.'),
    M(r'L=g^h\bmod p,\qquad R=(y^r\cdot r^s)\bmod p'),
    P('Carol accepts the signature exactly when L = R after the range checks.')],
    'The component r appears twice on the right, first as an exponent and then as a base.',
    'Read the two powers aloud. For (17, 3), check the ranges against 1 through 22 and 1 through 21. '
    'Both components pass. The next step uses the same hash-to-integer convention as the signer.', 2.5)

_add('Carol computes three small powers', [
    P('Use g = 5, y = 8, h = 13 and (r, s) = (17, 3). '
      'Reduce every multiplication modulo 23.'),
    T(['Term', 'Split the exponent', 'Multiply residues', 'Result'], [
        ['5¹³', '8 + 4 + 1', '16 × 4 × 5 = 320', '21'],
        ['8¹⁷', '16 + 1', '16 × 8 = 128', '13'],
        ['17³', '2 + 1', '13 × 17 = 221', '14']],
      [142, 236, 310, 168]),
    M(r'L=21,\qquad R=(13\cdot14)\bmod23=182\bmod23=21')],
    'Both sides give 21, so Carol accepts the signature for this message.',
    'For the middle row, the successive squares of 8 give 18, 2, 4 and 16. For the last row, 17² leaves 13. '
    'Have students reduce 182 independently.', 2.5)

_add('How the two computations meet', [
    P('One side uses the message hash. The other combines Alice’s public value with both signature components.'),
    D('elg_check'),
    P('Why should these two computations agree for every correctly generated signature?')],
    'The signing rule relates exponents modulo the group order.',
    'Before showing the proof, ask a student to replace y and r by powers of g on the right. '
    'The resulting exponent is xr + ks.', 1.5)

_add('Why verification works', [
    P('Multiply the signing equation for s by k. All exponent arithmetic uses the group order p − 1.'),
    M(r'ks\equiv h-xr\pmod{p-1}\quad\Longrightarrow\quad xr+ks\equiv h\pmod{p-1}'),
    P('Now use the public value y and the first signature component r.'),
    M(r'\begin{aligned}y^r r^s &\equiv (g^x)^r(g^k)^s\\[3pt]'
      r'&\equiv g^{xr+ks}\equiv g^h\pmod p.\end{aligned}'),
    P('For our numbers, 6 × 17 + 7 × 3 = 123 = 5 × 22 + 13.')],
    'Adding complete cycles to an exponent leaves its group element unchanged.',
    'Ask the class to identify where the modulus changes. The first line is about exponents. '
    'The second line compares group elements. The numerical check has exactly five complete cycles.', 3.5)

_add('Exercise 3 / Sign and verify in pairs', [
    P('Keep Alice’s signing key x = 6 and public key (p, g, y) = (23, 5, 8). '
      'Use a new message with classroom hash integer h = 9.'),
    T(['Partner', 'Your task'], [
        ['Alice', 'Use k = 3 for this exercise. Calculate r and s, then give Carol the pair.'],
        ['Carol', 'Check the ranges, compute both verification residues and decide whether to accept.']],
      [154, 702]),
    M(r'r=g^k\bmod p,\qquad s=(h-xr)k^{-1}\bmod(p-1)'),
    M(r'g^h\bmod p\ \stackrel{?}{=}\ (y^r r^s)\bmod p')],
    'Pairs · 5 minutes. While Alice signs, Carol can calculate the left side independently.',
    'Let both partners start at once. If Alice needs a hint, ask for the first positive multiple of 3 that exceeds a multiple of 22 by 1. '
    'Carol should receive only the signature pair in addition to the known message and public information.', 5)

_add('Solution 3 / Both sides give 11', [
    P('Alice checks 3 × 15 = 45 ≡ 1 modulo 22, then computes the two components.'),
    M(r'r=5^3\bmod23=10,\qquad s=(9-6\cdot10)\cdot15\bmod22=5'),
    P('Carol checks that (10, 5) lies in range and computes the following residues.'),
    T(['Side', 'Calculation modulo 23', 'Result'], [
        ['Left', '5⁹ ≡ 16 × 5 ≡ 11', '11'],
        ['Right', '8¹⁰ × 10⁵ ≡ 3 × 19 ≡ 11', '11']],
      [155, 539, 162], hi=[(1, 2), (2, 2)])],
    'Carol accepts the signature (10, 5) for the message whose hash integer is 9.',
    'For the second component, −51 ≡ 15 modulo 22 and 15² leaves 5. '
    'On the right, 8¹⁰ ≡ 4 × 18 ≡ 3 and 10⁵ ≡ 18 × 10 ≡ 19 modulo 23. Ask both partners to explain their modulus choices.', 2.5)

_section, _mode = 'SIGNATURE STANDARDS', 'Standards'
_divider('04 / Signatures in practice', [
    'Which signature schemes does the Digital Signature Standard specify?',
    'How does a verifier decide whose key to trust?',
    'What evidence does a signature give us in a real application?'],
    'For each application, identify the signed bytes, the trusted key and the decision.',
    'Return from the classroom calculation to the lab approval record. '
    'The same three questions apply to a passport reader and a software installer.')

_add('DSS and DSA have different roles', [
    P('The <b>Digital Signature Standard (DSS)</b> is a NIST publication. '
      'The <b>Digital Signature Algorithm (DSA)</b> is one of the algorithms in earlier editions.'),
    T(['Edition', 'Signature generation', 'Role of DSA'], [
        ['FIPS 186-4 (2013)', 'RSA, DSA and ECDSA', 'Signing and verification under the former standard'],
        ['FIPS 186-5 (2023)', 'RSA, ECDSA and EdDSA', 'Verification of eligible existing DSA signatures only']],
      [192, 286, 378]),
    P('A university may need to verify a historical DSA signature when it reads an archived record.')],
    'For new signatures under FIPS 186-5, choose a permitted scheme and parameters.',
    'Spell out both acronyms. The DSA allowance concerns signatures generated before the implementation date of FIPS 186-5. '
    'Local policy still determines how to handle an archived record.')

_add('How a subgroup changes signature size', [
    P('Classical ElGamal uses the full group of order p − 1. Historical DSA uses a subgroup of prime order q, where q divides p − 1.'),
    T(['Quantity', 'Classical ElGamal', 'Historical DSA'], [
        ['Group order', 'p − 1', 'q'],
        ['Range of r', '1 through p − 1', '1 through q − 1'],
        ['Range of s', '1 through p − 2', '1 through q − 1']],
      [246, 305, 305]),
    P('If q occupies 256 bits, each DSA component fits in 32 bytes. Two fixed-width components together occupy 64 bytes before extra encoding.')],
    'The order of the subgroup determines the width of the DSA components.',
    'Recall the subgroup from Lecture 09. Have students divide the bit length by eight before adding the two fields. '
    'A structured encoding such as DER can have a different length.', 2.5)

_add('Two elliptic-curve signature families', [
    P('Lecture 09 introduced the notation xG for a scalar multiple of a point G. '
      'Several signature schemes also use elliptic-curve groups.'),
    T(['Scheme', 'Example', 'What the implementation specifies'], [
        ['ECDSA', 'P-256 with SHA-256', 'A per-message secret chosen randomly or derived by an approved deterministic procedure.'],
        ['EdDSA', 'Ed25519', 'A deterministic signing procedure with its own hashing and encoding rules.']],
      [152, 226, 478]),
    P('Both families provide public verification. Applications must agree on the precise scheme and message representation.')],
    'Let a standard library implement the selected scheme, including its rules for per-message values.',
    'Explain the names Elliptic Curve Digital Signature Algorithm and Edwards-Curve Digital Signature Algorithm. '
    'Treat them as two distinct families. No curve arithmetic is required here.')

_section, _mode = 'SIGNATURE APPLICATIONS', 'Applications'
_add('How does Carol recognise Alice’s key?', [
    P('Carol wants to check the approval record for report 074. '
      'The university’s certification authority (CA) has certified Alice’s signing public key.'),
    D('authority'),
    P('Carol checks the trusted chain, Alice’s identity, the validity period, the authorised use and the applicable revocation policy.')],
    'The certificate links a key to Alice. The signature links that key to the approval record.',
    'Ask which key checks the certificate and which checks the record. The application starts from an independently configured trust anchor. '
    'Save certificate path construction for the PKI lecture.', 2.5)

_add('The signed hashes in an e-passport', [
    P('An e-passport stores data groups on a chip. A document signer authorised by the issuing state signs a security object containing their hashes.'),
    D('passport'),
    P('The reader verifies the signature with a trusted document-signing key and checks the hashes of the data groups it reads.')],
    'This check of the origin and integrity of passport data is called passive authentication.',
    'Point out the separate roles of the portrait data group, its digest and the signed security object. '
    'The document signer acts for the issuing state. The holder does not sign the passport.', 2.5)

_add('What did the passport reader establish?', [
    P('Suppose the reader trusts the issuing authority, verifies the signature and matches the chip data to the signed hashes.'),
    T(['Question', 'What else is needed?'], [
        ['Do the checked data match the signed record?', 'The verified hashes answer this question.'],
        ['Is the person presenting the passport its holder?', 'Compare the traveller with the verified portrait and perform the required identity checks.'],
        ['Is this the original physical chip?', 'Use a separate mechanism such as chip authentication where supported.']],
      [368, 488])],
    'Verifying the signed data and checking the traveller’s identity are separate decisions.',
    'Ask for a show of hands on each claim before discussing its evidence. The portrait is authentic data, but the reader still needs to compare it with the person present.', 1.5)

_add('A signed software update', [
    P('The publisher signs a manifest that identifies the release, its target platform and the digest of the software package.'),
    D('update'),
    P('The installer has an authorised verification key and a local policy for which releases it may install.')],
    'Check the signed manifest, the package bytes and the release policy before installation.',
    'Connect this to the checksum list in Lecture 06. Ask where the installer obtained the trusted publisher key. '
    'A complete update system can require further checks such as metadata expiry.', 2.5)

_add('Should this device install the update?', [
    P('A lab device runs version 7 on platform A. It accepts only a newer version for platform A. '
      'Each package matches its manifest, and every manifest has a valid publisher signature.'),
    T(['Manifest', 'Target', 'Decision', 'Reason'], [
        ['Version 8', 'Platform A', 'Install', 'The release is newer and targets this device.'],
        ['Version 6', 'Platform A', 'Decline', 'The device already runs a later release.'],
        ['Version 8', 'Platform B', 'Decline', 'The release targets a different platform.']],
      [153, 148, 137, 418], hi=[(1, 2)]),
    P('Which decision needs information that the publisher cannot supply in the signature?')],
    'The device needs its own platform identifier and current version to apply the policy.',
    'Ask students what would change if the same device already ran version 8. The signed manifests stay exactly as they were. '
    'The local decision changes because the installed version changed.')

_add('Contracts and payment authorisation', [
    P('A signature binds a key to specified bytes. The surrounding process determines what approval of those bytes means.'),
    T(['Application', 'Signed material', 'Additional checks'], [
        ['Digital contract', 'Each party signs the agreed document or its specified representation.', 'Check each signer’s authority and preserve the document, signatures and supporting evidence.'],
        ['Bitcoin payment', 'A wallet signs transaction data required by the spending rules.', 'Nodes check the spending conditions and whether the inputs are unspent under the accepted history.']],
      [177, 313, 366]),
    P('For the lab, Alice’s approval identifies report 074 and its version. How could the lab bind a specific file to that approval?')],
    'Include the file bytes or an unambiguously encoded file digest in the signed record.',
    'Make the contract example concrete by asking who can commit a company to an agreement. For the lab example, preserve the digest algorithm and the precise file version. '
    'The current 20-byte record does not contain a file digest.')

_section, _mode = 'SIGNING RANDOMNESS', 'Standards'
_add('A salt, a nonce and a signing key', [
    P('Several values used in this lecture can change between operations. They have different secrecy and lifetime requirements.'),
    T(['Value', 'Secret?', 'How the scheme uses it'], [
        ['Private signing key', 'Yes', 'Used for signatures throughout its authorised lifetime.'],
        ['RSA-PSS salt', 'No', 'Part of the encoding checked by the verifier. Our profile samples a fresh salt.'],
        ['Classical ElGamal k', 'Yes', 'Fresh secret exponent chosen for a single signature.'],
        ['AES-GCM nonce', 'No', 'Must be unique for each encryption under the same key.']],
      [233, 99, 524])],
    'A value can require uniqueness even when everyone can see it.',
    'Ask which quantities a verifier needs. The public key suffices for verification with the message and signature. '
    'In particular, the verifier does not receive the secret exponent k.')

_add('How deterministic signing works', [
    P('A deterministic ECDSA procedure can derive the per-message secret from the private key and the message hash. '
      'RFC 6979 specifies an HMAC-based method.'),
    T(['Question', 'Deterministic ECDSA under RFC 6979'], [
        ['Who derives the value?', 'The signing library uses the private key and the digest.'],
        ['What if the same key signs the same bytes twice?', 'With the same settings, the signatures agree.'],
        ['What changes for Carol?', 'She still uses the ordinary ECDSA verification procedure.']],
      [356, 500]),
    P('The initial signing key still needs secure generation.')],
    'Deriving a value for each message is different from choosing a fixed constant for every message.',
    'Ask which input changes when a new version of the approval record is signed. '
    'Connect HMAC to Lecture 07 and explain that the library follows a complete specified derivation procedure.', 2.5)

_add('Where does the first secret come from?', [
    P('The lab provisions a new signing device for Alice. The device has no signing key yet. '
      'Think about which operation first needs an unpredictable input.'),
    T(['Operation', 'What the device needs'], [
        ['Create Alice’s private key', 'A cryptographic source of randomness and the scheme’s key-generation procedure.'],
        ['Sign with the RSA-PSS profile', 'The signing key and fresh salt from the library.'],
        ['Verify Alice’s approval record', 'The public key, agreed parameters, exact record and signature.']],
      [320, 536]),
    P('How does the device obtain cryptographic randomness before its first signature?')],
    'After the break we will follow entropy from its source to a usable key.',
    'Have one student distinguish signing from key generation. Ask the class to predict what the operating system supplies and what the signing library must still do.')

slides.append(slide('15-minute break', [P('We resume at 21:00.')], section='BREAK 02', kind='break',
                    minutes=15, notes='Resume with entropy sources, cryptographic generators and key generation.'))
