"""Lecture 10 metadata and teaching notes for the instructor guide."""
NUM='10'
NAME='Digital_Signatures_and_Key_Generation'
TITLE='Digital signatures and cryptographic key generation'
COVER=('Digital signatures and','cryptographic key generation','Public verification  ·  RSA-PSS  ·  ElGamal  ·  Secure randomness')
SUBJECT='Public verification, RSA-PSS, ElGamal signatures, applications and secure key generation'
BLOCKS=['Digital signatures, signed bytes and RSA-PSS','ElGamal signatures, standards and applications','Randomness and cryptographic key generation']
RESTART=['Next, we will verify a signature using the cyclic groups from Lecture 09.', 'Next, we will trace a signing key back to its source of randomness.']

OPENING = 'Bob opened a report encrypted for him. His colleague Carol wants evidence that Alice approved version 1 of report 074. Ask what Carol could check independently and which key she would need. Keep the distinction between approving a record and approving a particular PDF visible throughout.'
OUTCOMES = [
    'Choose between a hash, a MAC and a signature, and explain the trust assumptions behind a successful verification.',
    'Check the RSA and classical ElGamal calculations by hand. Explain how a standardised signature encoding connects RSA to a message.',
    'Trace an HMAC_DRBG request and choose an appropriate library procedure for an AES key or an RSA signing pair.']
PREP = 'Draw columns for Alice, Bob and Carol. Keep a fourth space for the signed bytes. A basic calculator suffices for the short modular examples. For the library demonstration, run python examples.py --demo before class. The checks use fresh in-memory keys and print only public classroom values and results.'
CUTS = [(5,'Discuss the visible signature orally while showing slide 6.'),
        (46,'Leave the historical DSA size comparison for revision.'),
        (52,'Discuss the update policy on slide 51.'),
        (77,'Keep the Android advisory as independent reading.')]
DIFFICULTY = ['Easy','Medium','Medium','Easy to medium','Medium']
CHECKS = [
    ('Choose evidence','A trusted digest supports a hash comparison. The sensor and gateway share a MAC key. Independent reviewers need a digital signature.'),
    ('RSA','The powers of 3 give 3, 9, 26, 16 and 36. The signature representative is 42. Its square is 4 modulo 55, so the cube gives 3.'),
    ('ElGamal','The inverse of 3 modulo 22 is 15. Alice sends (10, 5). Carol obtains 11 on both sides of the verification equation.'),
    ('HMAC_DRBG','Return 32 bytes of the first block and 16 of the second. Use all of the second block in the update. Two output calls plus two update calls give four HMAC calls.'),
    ('Choose a key source','AES-256 needs 32 secure random bytes. Use RSA key generation for the signing pair and distribute the authenticated public key. Stop enrolment on failure.')]
BOARD = [
    ('Approval record','LAB1, report 74, version 1, length 8, APPROVED. Write the five lengths 4 + 2 + 2 + 4 + 8. Use slide 85 to show the exact bytes.'),
    ('Two signing examples','RSA uses n = 55, e = 3 and d = 27. The worked trace is 7 → 28 → 7. ElGamal uses p = 23, g = 5, x = 6 and y = 8. With h = 13 and k = 7 the signature is (17, 3) and both checks give 21.'),
    ('One output request','Write V₁ and V₂ in two equal boxes. Shade only the first half of V₂ for the caller. Draw a second arrow from the entire V₂ to the update.')]
MISTAKES = [
    ('“The file is encrypted, so Alice sent it.”','Ask who could have used Bob’s public encryption key. Have Carol name the verification key she must authenticate.'),
    ('Using 23 in every calculation','Label one column “group elements modulo 23” and the other “exponents modulo 22”. The signing inverse belongs in the second column.'),
    ('Treating every random value as a secret','Compare a public GCM nonce, a PSS salt and the secret signing value k on slide 79. Ask which rule belongs to each one.')]
TRANSFER = 'If the PDF changes but the approval record stays the same, what happens? Verification of LAB1 can still succeed. The LAB2 extension in appendix A2 binds the file digest to the decision. An updated file then needs a corresponding new approval.'
BRIDGE = 'Carol can verify a stored decision long after Alice has left. What extra evidence would show that Alice is present in a new session? Ask students to name a freshness requirement before the later discussion of entity authentication.'
REFERENCE = 'Wu Hongjun, MH4311 Cryptography, Lecture 14, Digital Signature (65 slides), and Lecture 15, Key Generation (38 slides). The two decks supply the topics for this combined session. The LAB1 record, diagrams, exercise pairs and checked demonstrations were prepared for MH6003.'
MAPPING = [
    ('14 / 4–15, 39–47','Signature basics and RSA','The approval record links message hashing, the RSA arithmetic and PSS encoding.'),
    ('14 / 16–38','ElGamal and DSS','A worked example and proof lead into a short standards comparison. The DSA material is historical.'),
    ('14 / 48–65','Applications','The passport and update examples separate verification from decisions about a person or device. See A5 for ledgers.'),
    ('15 / 4–28','Randomness','Follow the source, conditioning, seeding, generation and update stages. Compare supported APIs in one table.'),
    ('15 / 29–38','Key generation','Separate symmetric key bytes from structured key pairs. Discuss provider maintenance and independent device enrolment.')]
REFERENCES = [
    ('FIPS 186-5, Digital Signature Standard. See also FIPS 186-4 for historical DSA','https://doi.org/10.6028/NIST.FIPS.186-5'),
    ('RFC 8017, §§8.1 and 9.1. RSASSA-PSS and EMSA-PSS','https://www.rfc-editor.org/rfc/rfc8017#section-8.1'),
    ('RFC 6979, §3.2. Deterministic per-message values for DSA and ECDSA','https://www.rfc-editor.org/rfc/rfc6979#section-3.2'),
    ('RFC 5280, §§4 and 6. Certificate fields and path validation','https://www.rfc-editor.org/rfc/rfc5280#section-6'),
    ('ICAO Doc 9303, Part 11. Security mechanisms for machine-readable travel documents','https://www.icao.int/publications/Documents/9303_p11_cons_en.pdf'),
    ('NIST SP 800-90A Rev. 1, §10.1.2. HMAC_DRBG','https://doi.org/10.6028/NIST.SP.800-90Ar1'),
    ('NIST SP 800-90B. Entropy sources and health testing','https://doi.org/10.6028/NIST.SP.800-90B'),
    ('Python secrets module. Generating secure random bytes','https://docs.python.org/3/library/secrets.html'),
    ('Android Developers, Some SecureRandom Thoughts, August 2013','https://android-developers.googleblog.com/2013/08/some-securerandom-thoughts.html')]
VERIFIED = 'The examples check the teaching arithmetic, a real RSA-PSS round trip with two verifiers, rejection of a different version, and the 384-bit block count. The HMAC calculation starts from fixed classroom state. Production software must delegate key and random-number generation to vetted implementations.'
