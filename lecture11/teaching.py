"""Lecture 11 metadata, answer keys and instructor-guide references."""
NUM = '11'
NAME = 'Key_Establishment_and_PKI'
TITLE = 'Key establishment, PKI and secure communication'
COVER = ('Key establishment, PKI', 'and secure communication',
         'Session keys  ·  Identity  ·  TLS 1.3  ·  Post-quantum migration')
SUBJECT = 'Key distribution, Diffie–Hellman, SSH, certificates, TLS 1.3 and post-quantum key establishment'
BLOCKS = [
    'Session keys, trusted authorities and Diffie–Hellman',
    'SSH host authentication and certificate validation',
    'TLS 1.3, long-term confidentiality and ML-KEM']
RESTART = [
    'Next, we will check who took part in a key exchange and which server key to trust.',
    'Next, Bob will open his own connection to lab.example to collect report 074.']

OPENING = ('Alice signs a LAB2 approval that includes the digest of report 074. She uploads the PDF and approval for Bob. '
           'Ask which signature Bob can check later and what Alice’s browser needs to check right now. '
           'The two transfers use separate connections to the same service.')
OUTCOMES = [
    'Compare pairwise keys, trusted distribution and agreement. Complete a small Diffie–Hellman exchange with the supplied inputs.',
    'Explain why a host key is trusted. Check a website certificate against the expected name, time and trust policy.',
    'Identify the role of each TLS 1.3 message and distinguish key establishment from authentication when planning a migration.']
PREP = ('Draw two endpoint columns and leave space for a trusted authority. Students need only small remainders. '
        'Before class, run python examples.py --demo with cryptography 50.0.0 or use the transcript on page 4. '
        'All portal and certificate cases are offline. Kerberos details are background reading.')
CUTS = [
    (13, 'Leave the ticket time checks for individual reading.'),
    (34, 'Explain a planned host key change briefly on slide 33.'),
    (46, 'Leave the archived NTULearn example for revision.'),
    (50, 'Mention missing intermediates during the path discussion.')]
DIFFICULTY = ['Easy', 'Medium', 'Easy', 'Medium', 'Easy to medium']
CHECKS = [
    ('Pairwise keys', '12 × 11 ÷ 2 = 66 secrets. The new sensor needs 12 more, giving 78 distinct secrets.'),
    ('Agreement', 'Alice sends 4 and Bob sends 9. Each obtains 12 modulo 23. They use the shared value locally for key derivation.'),
    ('Certificates', 'Only A passes. B names files.lab.example. C expired on 30 September. The browser must still check the handshake.'),
    ('TLS 1.3 log', 'X25519 establishes the secret. RSA-PSS authenticates the server. AES-128-GCM protects records. Finished alone cannot identify Bob.'),
    ('Migration', 'Start with the medical lab’s 20-year records. Changes protect new sessions only. Review the signatures and certificate chain separately.')]
BOARD = [
    ('Public and private', 'For slides 23–24, write 16 and 9 on the arrows and 6 at both ends. For the exercise, change the arrows to 4 and 9 and the shared value to 12.'),
    ('Portal identity', 'Write lab.example above the browser before displaying the certificate. Underline 15 October 2026 as the time of the check.'),
    ('TLS decisions', 'Keep separate columns for the key shares, the server signature and the Finished checks. Ask which one covers the transcript with a derived key.')]
MISTAKES = [
    ('Counting stored copies as keys', 'Ask both partners to point to the same AB secret. There are two copies of that secret.'),
    ('Treating a certificate as live proof', 'Ask which message the server signs for this particular connection. Find CertificateVerify in the trace.'),
    ('Equating a KEM with a login', 'Ask which party’s identity the shared secret alone establishes. Return to the authenticated service name and separate user login.')]
TRANSFER = ('Suppose the portal adopts a specified hybrid key exchange but still uses RSA-PSS for CertificateVerify. '
            'Which part of the migration is complete? The secret establishment step has changed. '
            'The server’s signature, its certificate path and the clients that check them still need an authentication plan.')
BRIDGE = ('Return to the X25519 entry in Bob’s log. In Lecture 12, students will express agreement using curve points, '
          'then decide how to update the signatures that applications and devices verify.')
REFERENCE = ('Wu Hongjun, MH4311 Cryptography, Lecture 16, Key Establishment (73 slides), and Lecture 18, '
             'Post-Quantum Cryptography (193 slides). The portal, small calculations, timed exercises and '
             'library demonstration connect the two topics for MH6003.')
MAPPING = [
    ('16 / 5–22', 'Key distribution', 'Compare pairwise keys with a central authority. The simplified Bellare–Rogaway exchange follows slides 19–22.'),
    ('16 / 23–49', 'Agreement and PKI', 'Use small DH inputs, a host key decision and a certificate exercise for lab.example.'),
    ('16 / 50–73', 'TLS', 'Trace a full TLS 1.3 connection. Keep RSA transport as a short historical comparison.'),
    ('18 / 6–25, 50–77', 'KEM interface', 'Use ML-KEM-768 to distinguish public fields from a local shared secret.'),
    ('18 / 177–184', 'Migration', 'Rank services by confidentiality lifetime. Separate changes to key exchange from changes to authentication.')]
REFERENCES = [
    ('RFC 4120, §§1 and 3. Kerberos tickets and authenticators', 'https://www.rfc-editor.org/rfc/rfc4120#section-3'),
    ('NIST SP 800-56A Rev. 3. Pair-wise key establishment', 'https://doi.org/10.6028/NIST.SP.800-56Ar3'),
    ('RFC 4253, §§7–8. SSH transport and signed key exchange', 'https://www.rfc-editor.org/rfc/rfc4253#section-7'),
    ('RFC 5280, §§4 and 6. X.509 fields and certification path validation', 'https://www.rfc-editor.org/rfc/rfc5280#section-6'),
    ('RFC 9525, §§4–6. Service identity in TLS', 'https://www.rfc-editor.org/rfc/rfc9525#section-4'),
    ('RFC 8446, §§2, 4 and 7. TLS 1.3 handshake and key schedule', 'https://www.rfc-editor.org/rfc/rfc8446#section-2'),
    ('RFC 8448, §3. A complete TLS 1.3 handshake trace', 'https://www.rfc-editor.org/rfc/rfc8448#section-3'),
    ('NIST FIPS 203. ML-KEM algorithms and field sizes', 'https://doi.org/10.6028/NIST.FIPS.203'),
    ('NIST SP 800-227. Recommendations for Key-Encapsulation Mechanisms', 'https://doi.org/10.6028/NIST.SP.800-227')]
VERIFIED = ('The arithmetic examples use small classroom values. The library demonstration checks ML-KEM-768 agreement '
            'and prints the lengths of the two public fields and the local secret. No shared secret bytes are displayed.')
