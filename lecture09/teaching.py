"""Course information, teaching prompts and readings for the ElGamal class."""
NUM = '09'
NAME = 'ElGamal'
TITLE = 'ElGamal encryption and cyclic groups'
COVER = ('ElGamal encryption','and cyclic groups','Generators  ·  Shared group elements  ·  Randomised encryption')
SUBJECT = 'Cyclic groups, ElGamal encryption, fresh randomness and authenticated file delivery'
BLOCKS = ['Group orders, subgroups and generators', 'ElGamal encryption and correctness', 'Fresh randomness, hybrid encryption and curves']
RESTART = ['Next, Alice and Bob compute the same group element in two different ways.', 'Next, Alice encrypts the same message again. What changes?']

OPENING = 'Alice again needs to send Bob a lab report. Last time she encrypted a fresh file key with RSA-OAEP. Ask whether Alice and Bob could each compute matching secret material, using different private inputs and a public value from the other person.'
OUTCOMES = [
    'Describe the order of a group, the order of an element and what it means to generate a specified group.',
    'Follow both sides of an ElGamal encryption, identify the two transmitted values and prove recovery by cancellation.',
    'Explain how a modern hybrid scheme protects arbitrary bytes and distinguish its key schedule from the classroom group calculation.']
PREP = 'Draw two columns for Alice and Bob. Write p = 23, q = 11 and g = 2 above both. Keep a separate line for transmitted values. Students can do the first example by hand. For the larger example, use a calculator with modular powers or appendix A3.'
CUTS = [(16,'Use the first cycle figure to review periodicity orally.'),(45,'Assign the larger example with the next slide.'),(46,'Use appendix A3 for independent checking.'),(67,'Give the tested packet size verbally and skip the code.')]
CHECKS = [
    ('Orders modulo 7','4 visits 4, 2, 1 in three steps. The powers of 5 visit 5, 4, 6, 2, 3, 1. Hence the orders are 3 and 6.'),
    ('Which group?','2 and 4 each generate H = {1, 2, 4}. The element 5 generates the full multiplicative group. The identity generates only its own one-element subgroup.'),
    ('Recovery','From (8, 2), Bob obtains 8⁶ ≡ 13 modulo 23. The inverse is 16, so 2 × 16 ≡ 9.'),
    ('Pair activity','Alice uses m = 12 and k = 5. Her pair is (9, 13). Both sides find 3, whose inverse is 8. Bob obtains 13 × 8 ≡ 12.'),
    ('File envelopes','Alice transports a file key in the RSA example. In HPKE the KEM and key schedule provide the AEAD key. Neither example alone identifies Alice.')]
BOARD = [('Values to keep visible','The powers of 2 modulo 23 run 1, 2, 4, 8, 16, 9, 18, 13, 3, 6, 12, then return to 1. Reduce element products modulo 23 and exponents modulo 11.'),
         ('The two workspaces','Bob keeps x = 6 and publishes y = 18. Alice uses k = 3 and obtains 18³ ≡ 13. Bob obtains 8⁶ ≡ 13. The values actually sent are 8 and 2.'),
         ('Calculator example','For p = 2357, g = 2, x = 1751, k = 1520 and m = 2035, the public value is 1185. The pair is (1430, 697). Both parties obtain 2084 and its inverse is 872.')]
MISTAKES = [
    ('Students use the wrong modulus','Label the board columns “position in a cycle” and “value in the group”. Use 17 ≡ 6 modulo 11 and 2¹⁷ ≡ 18 modulo 23 side by side.'),
    ('Students send the common factor','Ask both partners to point to their local computation. Only the two ciphertext components travel in the classroom scheme.'),
    ('Students treat HPKE as textbook ElGamal','Compare the plaintexts. The toy scheme multiplies one group element. HPKE uses a KEM, a key schedule and authenticated encryption of bytes.')]
TRANSFER = 'Suppose the same group element is encrypted twice. Must the results differ? A fresh random draw can coincide with a previous draw, especially in the small group. Independence describes the sampling process.'
BRIDGE = 'Ask which participant can establish the author of a particular report using only the public-key encryption examples. This gives a reason to study signatures later. The curve slides only translate the matching computation into additive notation.'
REFERENCE = 'Wu Hongjun, MH4311 Cryptography, Lecture 13, ElGamal (55 slides). The cycles modulo 7 and the numeric example modulo 2357 come from slides 16 and 22. The smaller subgroup and file examples are new.'
MAPPING = [('4–17','Cyclic groups and generators','The diagrams compare two cycles before students calculate orders and use Lagrange’s theorem.'),
           ('18–22','ElGamal encryption','A hand calculation, a paired exchange and a general correctness proof precede the original calculator example.'),
           ('23–51','Parameters and implementation','The classroom focus is on specified groups, fresh randomness, public input validation and key ownership.'),
           ('52–55','Applications and other groups','A standard hybrid scheme illustrates file delivery. A short change of notation introduces elliptic-curve groups.')]
REFERENCES = [
    ('Menezes, van Oorschot and Vanstone, Handbook of Applied Cryptography, §8.4','https://cacr.uwaterloo.ca/hac/about/chap8.pdf'),
    ('RFC 9180, §§4–7. HPKE operations, base mode and ciphersuites','https://www.rfc-editor.org/rfc/rfc9180#section-5'),
    ('RFC 5869, §2. HMAC-based key derivation','https://www.rfc-editor.org/rfc/rfc5869#section-2'),
    ('NIST SP 800-56A Rev. 3, §5. Domain parameters and key validation','https://doi.org/10.6028/NIST.SP.800-56Ar3'),
    ('Standards for Efficient Cryptography, SEC 1 v2.0, §2.2. Elliptic-curve groups','https://www.secg.org/sec1-v2.pdf')]
VERIFIED='The checks enumerate 1,100 classroom combinations across the 11 messages and ten choices each for x and k. A separate single-message HPKE library run uses X25519, HKDF-SHA256 and AES-128-GCM. The packet is 1,072 bytes for 1,024 bytes of content with external setup information, empty associated data and no transport headers.'
