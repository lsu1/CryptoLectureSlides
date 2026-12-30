"""Lecture 12 publication metadata and instructor guidance."""

NUM = '12'
NAME = 'Elliptic_Curves_and_Post_Quantum_Cryptography'
TITLE = 'Elliptic curves and post-quantum cryptography'
COVER = ('Elliptic curves and', 'post-quantum cryptography',
         'Point arithmetic  ·  ECDH  ·  Signatures  ·  Migration')
SUBJECT = 'Elliptic-curve arithmetic, ECDH, ECDSA, ML-KEM, post-quantum signatures and migration'
BLOCKS = [
    'Point addition and doubling over a prime field',
    'Scalar multiplication, ECDH and ECDSA',
    'Post-quantum cryptography and university migration']
RESTART = [
    'Keep 2P = (7, 12) on the board. One more doubling gives the base point for our exchange.',
    'The university needs a plan for session keys, portal certificates and signed records.']

OPENING = (
    'Alice uploads report 074 to lab.example. Bob checks her approval a week later. '
    'Which key helped open the connection, and which public key does Bob need now? '
    'Keep the session and the signed document in separate columns.')
OUTCOMES = [
    'Choose the right point operation and use a supplied inverse to add or double points modulo 23.',
    'Trace a shared point from both sides and verify an ECDSA example with supplied intermediate values.',
    'Choose a post-quantum mechanism for each task and check that a signature fits a device budget.']
PREP = (
    'Use slides 20 and 32 for the inverses and the point cycle. Offer A1 as a reference. On slides 46–49, ask who uses each value and supply the arithmetic. '
    'Run python examples.py --demo before class. The offline checks generate fresh keys in memory '
    'and display only verification results and lengths.')
CUTS = [
    (6, 'Check one coordinate pair orally on the drawing on slide 5.'),
    (23, 'Use the substitution on slide 22 as the check on the sum.'),
    (34, 'Mention the P-256 name when introducing the library demonstration.'),
    (43, 'Refer to the TLS handshake in Lecture 11 and proceed to the approval.')]
DIFFICULTY = ['Easy', 'Medium', 'Medium', 'Medium', 'Medium']
CHECKS = [
    ('Point rules', 'P + O = P. The inverse pair Q + U gives O. Use the two-point slope for P + Q and the tangent for U + U.'),
    ('Doubling', 'The inverse of 20 is 15 modulo 23. The slope is 6, so 2P = (7, 12). Both sides of the curve equation give 6.'),
    ('ECDH', 'Alice sends (5, 4) and Bob sends (5, 19). Both compute 12G = 5G = (13, 7). They encode x = 13.'),
    ('ECDSA', 'The public products give 6G + 3G = 2G = (13, 16). Since 13 mod 7 = 6 matches r, Bob accepts after the prior checks.'),
    ('Migration', 'The hybrid covers key establishment. Review authentication and the certificate chain. ML-DSA-65 leaves 787 bytes spare. The signatures total 3,309,000 bytes for 1,000 downloads.')]
BOARD = [
    ('Two moduli', 'Coordinates use p = 23. Multiples of G repeat after n = 7 additions. The whole group has 28 points.'),
    ('Two purposes', 'Alice and Bob agree on a secret via ECDH. Alice signs a record with a separate key. Bob verifies with her public key.'),
    ('One size limit', 'Allow 4,096 bytes per signature. Compare 3,309 for ML-DSA-65 with 16,224 for SLH-DSA-SHA2-192s.')]
MISTAKES = [
    ('Adding coordinate pairs', 'Return to the secant on slide 9. The sum is the reflection of the third intersection.'),
    ('Reducing everything modulo 23', 'Ask whether the current value is a coordinate or a count of copies of G. Refer to slide 33.'),
    ('“Hybrid TLS completes migration.”', 'Ask which key signs the transcript and which keys certify the server. Include the firmware verifier.')]
TRANSFER = (
    'Suppose the 4,096-byte limit now includes a 900-byte manifest. Does ML-DSA-65 still fit? '
    'The package needs 3,309 + 900 = 4,209 bytes before any framing. It exceeds the limit by 113 bytes. '
    'Ask which devices or delivery rules the university must update.')
BRIDGE = (
    'For revision, draw the path from key generation to the protected connection and the saved approval. '
    'For each step, name the input, who holds the secret, what travels and what the recipient can conclude.')
REFERENCE = (
    'Wu Hongjun, MH4311 Cryptography, Lecture 17, Elliptic Curves (67 slides), and Lecture 18, '
    'Post-Quantum Cryptography (193 slides). The MH6003 treatment uses the original curve modulo 23 '
    'with an order-seven subgroup for short classroom calculations.')
MAPPING = [
    ('17 / 6–24', 'Real curves', 'Draw the secant and tangent. Supply the slopes in place of calculus derivations.'),
    ('17 / 26–46', 'Prime fields', 'Keep the worked points and provide inverse values and a cycle of multiples.'),
    ('17 / 47–62', 'ECDH and ECDSA', 'Use the same teaching group and independent keys to illustrate the two operations.'),
    ('18 / 50–77', 'ML-KEM', 'Use a simple picture to explain decoding. Review the KEM interface from Lecture 11.'),
    ('18 / 78–120, 158–168, 176–184', 'Signatures and migration', 'Compare signature sizes and verification roles in a university deployment.')]
REFERENCES = [
    ('NIST SP 800-186, §3. Recommended elliptic curves', 'https://doi.org/10.6028/NIST.SP.800-186'),
    ('NIST SP 800-56A Rev. 3, §§5–6. Key agreement and public-key validation', 'https://doi.org/10.6028/NIST.SP.800-56Ar3'),
    ('FIPS 186-5, §6. ECDSA signing and verification', 'https://doi.org/10.6028/NIST.FIPS.186-5'),
    ('RFC 7748, §§5–6. X25519 and Diffie–Hellman', 'https://www.rfc-editor.org/rfc/rfc7748#section-5'),
    ('RFC 8446, §§4 and 7. TLS 1.3 handshake and key schedule', 'https://www.rfc-editor.org/rfc/rfc8446#section-4'),
    ('FIPS 203. ML-KEM', 'https://doi.org/10.6028/NIST.FIPS.203'),
    ('FIPS 204, Table 2. ML-DSA parameter sets and sizes', 'https://doi.org/10.6028/NIST.FIPS.204'),
    ('FIPS 205, Table 2. SLH-DSA parameter sets and sizes', 'https://doi.org/10.6028/NIST.FIPS.205'),
    ('NIST SP 800-227. Recommendations for key-encapsulation mechanisms', 'https://doi.org/10.6028/NIST.SP.800-227')]
VERIFIED = (
    'The source checks the small curve, both exchanges and the teaching signature. '
    'The library demo checks P-256 key agreement and verifies separate ECDSA and ML-DSA-65 signatures '
    'on the 20-byte LAB1 approval record. Use the small parameters only for teaching.')
