"""Course information, teaching prompts and readings for the RSA class."""
NUM = '08'
NAME = 'RSA'
TITLE = 'Public-key cryptography and RSA'
COVER = ('Public-key cryptography','and RSA','Key generation  ·  Correctness  ·  RSA-OAEP  ·  Hybrid encryption')
SUBJECT = 'From modular arithmetic to encrypted file delivery with RSA-OAEP and AES-GCM'
BLOCKS = ['Public keys, inverses, Euler’s theorem and CRT', 'RSA keys, encryption and correctness', 'Implementation, RSA-OAEP and file encryption']
RESTART = ['Next, Bob creates a key pair and Alice encrypts her first message.', 'Next, Alice has a 1 MiB file. How much of it can RSA-OAEP encrypt?']

OPENING = 'Alice must send a 1 MiB research report to Bob. She can check his public encryption key in a trusted directory. He is offline, and they have never shared an AES key. Ask the class to sketch a single delivery that Bob can open tomorrow.'
OUTCOMES = [
    'Choose the correct key for each operation and explain how Alice checks that the key belongs to Bob.',
    'Calculate a toy RSA round trip and justify correctness for every representative, including zero and multiples of a prime.',
    'Explain the OAEP byte limit and identify every transmitted field in the AES-GCM file example.']
PREP = 'Keep the AES-GCM symbols K, N, A, P, C and T from Lecture 07 on the board. Reserve space for the report diagram. A basic calculator is enough for the short exercises. Use the supplied table or Python for the 3233 example.'
CUTS = [(5,'Give the pairwise key count orally.'),(54,'After the proof, leave the four-case table for revision.'),(65,'Skip the Python recap if the class has seen pow before.'),(82,'Keep the file demonstration results and omit the code walkthrough.')]
CHECKS = [
    ('Inverse','5 × 11 = 55 ≡ 1 modulo 18. A negative coefficient of −7 gives the same residue.'),
    ('Totient and CRT','φ(21) = 12. Reduce 2¹⁶ to 2⁴ to get 16. Its residues are 1 modulo 3 and 2 modulo 7.'),
    ('Small RSA key','n = 33, φ(n) = 20. With e = 3, the least positive d is 7. Publish (33, 3) in modulus-first order.'),
    ('Round trip','4³ ≡ 31 modulo 33. The powers c² and c⁴ give 4 and 16. Their product with c gives 4 modulo 33.'),
    ('File envelope','256 + 12 + 1,048,576 + 16 = 1,048,860 bytes. Bob supplies his private key, the profile and A locally.')]
BOARD = [('The original example','61 × 53 = 3233, φ = 3120. With e = 17, d = 2753. Alice maps 37 to 1350 and Bob recovers 37.'),
         ('Proof checkpoint','Use m = 3, n = 33 to elicit the two cases. Modulo 3 the power is zero. Modulo 11 the exponent is 21 and Fermat applies. CRT and the range give x = 3.'),
         ('Implementation checkpoint','RSA-OAEP uses SHA-256 for both hashes and an empty label. For k = 256 bytes, its limit is 190 bytes. The 32-byte key leaves 158 bytes of zero padding.')]
MISTAKES = [
    ('Students compute d modulo n','Write two columns. The left contains exponents modulo φ(n) for this construction. The right contains message and ciphertext representatives modulo n.'),
    ('Students assume the first proof covers all messages','Ask them to identify the exact use of coprimality. Return to m = 3 on slide 48, then the two-column proof on slide 51.'),
    ('Students confuse authentication with authorship','Ask who else can select a fresh K and encrypt it to Bob. Return to the distinction between a verified message and a named sender.')]
TRANSFER = 'Suppose the report doubles in size, but all cryptographic parameters stay fixed. How much does the overhead change? It stays at 284 bytes under this framing. Ask how the answer changes if the sender also transmits a header.'
BRIDGE = 'In the next lecture, Alice and Bob will each compute the same group element from different information. Ask which pieces of the file example can stay the same if the way they obtain a key changes.'
REFERENCE = 'Wu Hongjun, MH4311 Cryptography, Lecture 12, RSA (101 slides). The toy example on slide 25 and the file workflow on slide 99 motivate the two main demonstrations.'
MAPPING = [('5–25','Public keys, arithmetic and the RSA primitive','The worked example precedes the general proof. CRT is introduced through a grid.'),
           ('26–53','Implementation','A prime-generation overview and one complete trace of repeated squaring replace the longer implementation survey.'),
           ('54–95','Operational safeguards and encoding','The class focuses on key custody, library protections, RSAES-OAEP and handling failure.'),
           ('96–101','Applications','The file example opens and closes the lecture. The TLS example distinguishes key transport from authentication.')]
REFERENCES = [
    ('Menezes, van Oorschot and Vanstone, Handbook of Applied Cryptography, §§8.1–8.2','https://cacr.uwaterloo.ca/hac/about/chap8.pdf'),
    ('RFC 8017, §§3–5 and 7.1. RSA keys, primitives and RSAES-OAEP','https://www.rfc-editor.org/rfc/rfc8017#section-7.1'),
    ('NIST SP 800-38D, §§5 and 8. GCM interfaces and IV requirements','https://doi.org/10.6028/NIST.SP.800-38D'),
    ('RFC 8446, §§1.2 and 4.4.3. TLS 1.3 and certificate-based authentication','https://www.rfc-editor.org/rfc/rfc8446#section-1.2'),
    ('Python cryptography documentation for RSA encryption','https://cryptography.io/en/latest/hazmat/primitives/asymmetric/rsa/')]
VERIFIED='The checks cover all 33 and 3,233 representatives of the two classroom moduli. The independent library example uses a fresh key pair and verifies the OAEP length boundary, recovery of a 1 MiB file and rejection of mismatched associated data. The illustrative envelope leaves framing, replay policy and sender authentication to the application.'
