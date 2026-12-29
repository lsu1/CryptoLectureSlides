"""Lecture 08. The first two hours are in foundations.py. See examples.py for checks."""
from deck_schema import slide, P, M, D, C, T, B, Two
from foundations import slides as first_two
from examples import arithmetic, envelope

slides=list(first_two)
MODES=['Public keys','Arithmetic','RSA','Correctness','Implementation','Hybrid']
answers=arithmetic()
file_test=envelope()


def add(title, blocks, take, notes, minutes=2, *, kind='normal'):
    slides.append(slide(title,blocks,section=section,mode=mode,take=take,notes=notes,
                        minutes=minutes,kind=kind))


section='RSA IMPLEMENTATION'
mode='Implementation'
add('04 / RSA in a cryptographic library',[
    P('How does Bob’s device create a key pair?'),
    P('How can it compute a large power with small intermediate values?'),
    P('How does a library protect the private operation?')],
    'Keep the arithmetic visible in the classroom and the private key inside a trusted implementation.',
    'Return to Bob’s computer. He needs a key pair before he can receive the first report. Separate setup work from work done for each file.',
    .5,kind='divider')

add('Which work happens only once?',[
    P('Bob wants to receive a report from each of 30 research teams. His organisation has issued one RSA encryption key pair for this purpose.'),
    T(['When','Who','Work'],[
        ['At enrolment','Bob','Create a key pair. Register the public key in the authenticated directory.'],
        ['For each report','Each team','Check the directory entry, generate a fresh file key and encrypt the report.'],
        ['On receipt','Bob','Use the private key to recover the file key. Verify the file before releasing it.']],
        [170,160,526])],
    'Bob can receive 30 independently encrypted reports with one registered public key.',
    'Ask for the number of file keys. Each sender draws a separate key even though all 30 teams select the same directory entry. Mention replacement at the end of the key lifetime.')

add('How the library selects two primes',[
    P('The key generator needs two distinct primes of suitable size. It repeats the selection process independently for each prime.'),
    D('prime'),
    P('The library checks the resulting modulus length and verifies that the public exponent has an inverse for the chosen key.')],
    'Use an approved key generator with a cryptographic source of randomness.',
    'Start with the input randomness. A fixed public exponent is common. Candidate selection must also meet the requirements of the library and the applicable key profile.')

add('What does a primality test establish?',[
    P('A key generator samples odd candidates. It can discard many of them quickly before it runs a more expensive test.'),
    T(['Stage','Meaning for the candidate'],[
        ['Small prime checks','A small divisor rules out a larger candidate immediately.'],
        ['Miller–Rabin test','A failed round proves the candidate is composite. Passing a round provides evidence for primality.'],
        ['Acceptance policy','The implementation applies its required tests and rounds before accepting a probable prime.']],
      [235,621]),
    P('For example, 221 = 13 × 17. A check for divisibility by 13 settles this candidate.')],
    'A probable prime has passed the selected tests. A proof of primality is a different result.',
    'Let the class classify 221 first. Keep the distinction between a definitive rejection and statistical assurance. The library chooses the testing policy, including any supplementary checks.',2.5)

add('One key has several representations',[
    P('The arithmetic used a single private exponent. A library may store extra private values so it can compute efficiently and check the key.'),
    T(['View','What it contains','Where it belongs'],[
        ['Public key','Modulus n and exponent e','An authenticated directory or certificate'],
        ['Private operation','Modulus n and exponent d','A private key object or protected device'],
        ['CRT representation','The two primes, reduced exponents and a recombination coefficient','Inside the same protected key object']],
        [182,318,356]),
    P('The familiar choice e = 65,537 leaves only two nonzero bits in the public exponent.')],
    'The private key object contains more sensitive information than the letter d suggests.',
    'Connect the CRT representation to the proof in the preceding block. The sender only receives public information. A key handle can let Bob request decryption without exporting private values.')

add('Computing a large power in small steps',[
    P('Return to the ciphertext 1350. To evaluate the power 2753, write the exponent as a sum of distinct powers of two.'),
    M(r'2753 = 2048 + 512 + 128 + 64 + 1'),
    M(r'a^{2753} = a^{2048} a^{512} a^{128} a^{64} a'),
    P('Start at a = 1350. Each squaring doubles the exponent. Reducing after every operation keeps each stored residue below 3233.'),
    M(r'1350^2\equiv2321,\qquad2321^2\equiv863\pmod{3233}')],
    'Eleven successive squarings take the exponent from 1 to 2048.',
    'Ask which of these first three powers contribute to the final product. Only the first does. The remaining powers are stepping stones to the later rows.',2.5)

add('Five selected powers recover the message',[
    P('Keep the five powers in the expansion of 2753. Start the running product at 1 and reduce it modulo 3233 after each multiplication.'),
    T(['Exponent j','Residue of 1350 raised to j','Running product'],answers['selected_powers'],
      [155,395,306],hi=[(5,2)]),
    P('For example, 1350 × 619 = 835,650 = 258 × 3233 + 1536.')],
    'The last entry gives 37, the original message representative.',
    'Cover the third column and calculate the second row with the class. The full table of squared residues is in the appendix. This table illustrates the arithmetic. Production software delegates private operations to a vetted library.',3)

add('Checking the classroom calculation',[
    P('Python can compute modular powers directly. The third argument tells pow to reduce modulo n.'),
    C('PYTHON 3.8 OR LATER', '''>>> pow(17, -1, 3120)
2753
>>> pow(37, 17, 3233)
1350
>>> pow(1350, 2753, 3233)
37''',17),
    P('The first line asks for an inverse. The next two lines check encryption and decryption in the small example.')],
    'These calls check the arithmetic. A real application uses a cryptographic library.',
    'Ask students to identify why the first modulus is different from the other two. Emphasise that ordinary integer APIs do not promise the protections needed for private operations.',1.5)

add('Where the private key belongs',[
    P('Bob’s application passes an encrypted key to a protected component. That component owns the private key and controls its use.'),
    T(['Safeguard','Role'],[
        ['Access control','Only authorised applications can request a private operation.'],
        ['Constant-time routines','The implementation avoids making execution depend on secret data where practicable.'],
        ['RSA blinding','The library randomises the private calculation internally and removes that randomisation before returning the result.'],
        ['Error handling','The application reports a single decryption failure and withholds partial output.']],
        [215,641])],
    'A correct mathematical formula is only one requirement for a private-key service.',
    'Distinguish OAEP randomness at the sender from blinding inside the recipient’s library. Blinding leaves the decoded file key unchanged. Keep the handling of different errors internal.')

section='RSA ENCRYPTION'
add('What exactly is the input to RSA?',[
    P('Alice has a file of bytes. The RSA operation takes an integer. RSAES-OAEP specifies how a short byte string reaches that operation.'),
    T(['Layer','Input','Output'],[
        ['OAEP encoding','A short message and fresh randomness','An encoded byte string'],
        ['Conversion','Encoded bytes in big-endian order','A representative m in the RSA range'],
        ['RSA operation','m and Bob’s public key','A ciphertext representative c'],
        ['Serialisation','c and the modulus width','A fixed-length ciphertext in bytes']],
        [190,331,335]),
    P('Bob reverses the conversions and accepts the message only if decoding succeeds.')],
    'OAEP is a randomised encoding for encryption. The RSA arithmetic remains the same.',
    'Write “bytes → integer → integer → bytes” on the board. Explain the difference between the short input byte string and the message representative used in the proof.',2)

add('The same key can have two encodings',[
    P('For a controlled comparison, Alice encrypts one 32-byte file key twice under the same 2048-bit RSA public key using OAEP with SHA-256.'),
    T(['Quantity','First encryption','Second encryption'],[
        ['Input key','K','K'],
        ['OAEP seed','Fresh random seed','Another fresh seed'],
        ['RSA ciphertext','W₁, 256 bytes','W₂, 256 bytes'],
        ['Decrypted bytes','K','K']],
        [240,308,308]),
    M(r'W_1 \ne W_2 \quad\text{in this run},\qquad \operatorname{Dec}(W_1)=\operatorname{Dec}(W_2)=K')],
    'Fresh encoding randomness permits many valid ciphertexts for one short message.',
    'Use the result of the library check in examples.py. The controlled experiment holds K fixed to isolate the OAEP seed. In the file workflow Alice generates a fresh K for each report.')

add('How much can RSA-OAEP carry?',[
    P('Let k be the RSA modulus length in bytes and h the digest length in bytes. The maximum input length follows from the fields in the OAEP encoding.'),
    M(r'\text{maximum input length}=k-2h-2\quad\text{bytes}'),
    T(['Parameter','Calculation','Bytes'],[
        ['2048-bit RSA modulus','2048 ÷ 8','256'],
        ['SHA-256 digest','256 ÷ 8','32'],
        ['Maximum message','256 − 2 × 32 − 2','190']],[340,345,171],hi=[(3,2)]),
    P('A 32-byte AES key fits. The report contains 1,048,576 bytes.')],
    'The size limit alone explains why this application needs a separate file cipher.',
    'Ask for the result with a 3072-bit RSA modulus and SHA-256. The answer is 384 − 64 − 2 = 318 bytes. State that the 2048-bit case illustrates the encoding size. Deployment policy determines key lifetimes.',2.5)

add('Where the 256 bytes go',[
    P('Use SHA-256 for OAEP and MGF1, an empty label and a 32-byte file key. Each length below counts bytes.'),
    D('oaep'),
    P('The data block DB contains the label hash, 158 zero bytes, a one-byte delimiter and the 32-byte key.')],
    'The leading zero octet and the delimiter account for the two single bytes in the capacity formula.',
    'First count the 223 bytes in DB, then the 256 bytes in the final encoding. The empty label still has a 32-byte SHA-256 digest. MGF1 is the standard mask generation function in this example.',2.5)

add('How the seed affects both fields',[
    P('MGF1 takes an input and a requested output length. Alice samples a fresh 32-byte seed and forms the two masked fields in order.'),
    M(r'\mathrm{maskedDB}=\mathrm{DB}\oplus\mathrm{MGF1}(\mathrm{seed},223)'),
    M(r'\mathrm{maskedSeed}=\mathrm{seed}\oplus\mathrm{MGF1}(\mathrm{maskedDB},32)'),
    P('Bob receives both masked fields after the private operation. He first recovers the seed, then the data block, and checks the encoding and label hash.')],
    'The OAEP seed stays inside the encoding. It is separate from the nonce used for AES-GCM.',
    'Explain the order by asking which masked quantity is already available to Bob. The equations describe the RFC 8017 fields. A standard library performs all parsing and validation.',2)

add('Both ends need the same settings',[
    P('Alice and Bob agree on one encryption profile. A named profile fixes choices that could otherwise differ between libraries.'),
    T(['Setting','Value in this example'],[
        ['Public-key encryption','RSAES-OAEP with a 2048-bit RSA key'],
        ['OAEP digest','SHA-256'],
        ['Mask generation','MGF1 using SHA-256'],
        ['OAEP label','Empty byte string'],
        ['Content key','32 independent random bytes for AES-256-GCM']],[293,563]),
    P('The version of the file format determines these settings for both participants.')],
    'An OAEP label belongs to the key encoding. Associated data belongs to the file encryption.',
    'A frequent interoperability problem is to name the OAEP hash while leaving the MGF1 hash implicit. Point out that the label is public and must match byte for byte.',1.5)

section='HYBRID ENCRYPTION'
mode='Hybrid'
add('05 / Sending the research report',[
    P('Alice needs to send 1 MiB to Bob while he is offline.'),
    P('What can she encrypt with a 190-byte input limit?'),
    P('What does Bob need to verify before he opens the report?')],
    'We can reuse the AES-GCM interface from Lecture 07.',
    'Have students sketch a sender and a receiver on paper. Keep that sketch available for the envelope exercise.',.5,kind='divider')

add('One new key for each report',[
    P('Alice checks the directory entry for Bob’s encryption key. She generates a fresh 256-bit AES key K and a 96-bit nonce N for this message.'),
    T(['Symbol','Meaning','Size or example'],[
        ['P','The report as bytes','1 MiB'],
        ['K','A fresh content-encryption key','32 bytes'],
        ['N','Nonce for AES-GCM','12 bytes'],
        ['A','Associated data agreed by both applications','MH6003|08|file-v1']],
        [124,447,285]),
    P('Alice and Bob encode A as the same ASCII bytes. The application already knows this context at both ends.')],
    'The sender must ensure that an AES-GCM nonce never repeats under the same key.',
    'Ask the class to identify which items must remain confidential. N and A may be public. The private key is outside this table and remains with Bob.')

add('Alice encrypts the report and its key',[
    P('AES-GCM encrypts the report and authenticates its context. RSA-OAEP encrypts the content key for Bob.'),
    D('send'),
    M(r'(C,T)=\operatorname{GCM.Enc}_{K}(N,A,P),\qquad W=\operatorname{OAEP.Enc}_{pk_B}(K)')],
    'W is the wrapped key, C is the encrypted file and T is the authentication tag.',
    'Trace K along both paths. The two operations can run independently once K exists. Never send K in the clear or include it in logs.',2.5)

add('What travels over the network?',[
    P('The file format fixes the lengths of W, N and T. The remaining bytes belong to C. Both applications already know A.'),
    D('wire'),
    P('A separate transport layer handles delivery. The byte counts here exclude transport headers and any directory or certificate lookups.')],
    'Bob can parse this format before he knows the file key.',
    'Read the envelope from left to right. For this example its outer length is available from the transport. Changing the agreed profile requires explicit versioning and authentication.',1.5)

add('Bob opens the envelope',[
    P('Bob first recovers K using his private key. Next he supplies K, N, A, C and T to the authenticated decryption operation.'),
    D('open'),
    P('The application releases the file only after all checks have succeeded. Otherwise it reports a decryption failure.')],
    'Successful OAEP decoding alone does not establish that the report is intact.',
    'Have the class follow the success branch and both failure cases. If the application streams data, it must withhold unverified plaintext until the authentication decision is final.',2.5)

add('What if the file context changes?',[
    P('One copy of the receiver uses the agreed version string. Another uses a different version string for exactly the same envelope.'),
    C('ASSOCIATED DATA IN THE TWO RECEIVERS','MH6003|08|file-v1\nMH6003|08|file-v2',20),
    T(['Receiver','RSA-OAEP result','AES-GCM result'],[
        ['Version 1','Recovers K','Accepts the 1 MiB report'],
        ['Version 2','Recovers the same K','Rejects the report']], [160,302,394],hi=[(2,2)]),
    P('The receiver supplies A locally, so both sides must agree on its exact encoding.')],
    'Associated data can be public and still affect the authentication decision.',
    'The second receiver changes one byte of external context. The cryptography package raises InvalidTag. The result is an internal diagnostic, while the caller receives a generic failure.',2)

add('Exercise 5 / The size of the envelope',[
    P('A 2048-bit RSA key protects a 32-byte AES key with OAEP and SHA-256. The report is exactly 1 MiB. AES-GCM uses a 12-byte nonce and a 16-byte tag.'),
    T(['Field','W','N','C','T'],[['Bytes','?','12','?','16']],[170,152,152,230,152]),
    B('How many bytes does Alice transmit in total? How many are overhead?'),
    B('Which values does Bob need in addition to these four fields?'),
    P('Assume a fixed profile, externally agreed associated data and no transport headers.')],
    'Pairs · 3 minutes. Use 1 MiB = 1,048,576 bytes.',
    'Encourage pairs to mark which inputs to the two receiver operations travel in the envelope. Ask them to distinguish the size of K from the size of W.',3)

total=file_test['envelope_bytes']
add('Solution 5 / The size of the envelope',[
    T(['Field','Bytes','Reason'],[
        ['W','256','The RSA ciphertext occupies the full modulus width.'],
        ['N','12','The profile uses a 96-bit GCM nonce.'],
        ['C','1,048,576','GCM preserves the plaintext length when the tag is separate.'],
        ['T','16','The profile uses a 128-bit tag.']],[100,160,596]),
    M(r'256+12+1{,}048{,}576+16=1{,}048{,}860\ \text{bytes}'),
    P('Bob also needs his private key, the agreed profile and the associated data A. He recovers K from W.')],
    f'The {total:,}-byte envelope adds {total-2**20} bytes. A larger file has the same fixed overhead in this profile.',
    'The 32-byte key is already inside the wrapped field. Adding 32 bytes separately double-counts it. In other formats a version, certificate or transmitted header can add further bytes.',2)

add('Does a valid tag identify Alice?',[
    P('Bob opens an envelope successfully. Someone in the research group used his public key. Can the application record Alice as the author?'),
    T(['Observation','Conclusion'],[
        ['OAEP decoding succeeds','The envelope contains a key that Bob could recover.'],
        ['GCM verification succeeds','The file and context verify under that recovered key.'],
        ['The directory lists Bob’s key','Alice could check who owned the destination key.'],
        ['Anyone can select a fresh file key','Another sender could also prepare a valid envelope for Bob.']],
        [333,523]),
    P('Bob needs separate evidence of the sender’s identity before he can attribute the report to Alice.')],
    'Recipient confidentiality and evidence of authorship are separate requirements.',
    'Refer to the signed checksum list in Lecture 06. A later lecture will address digital signatures. Avoid presenting encryption with a private key as a description of signing.',2.5)

add('The library check uses the same fields',[
    P('In the Python cryptography library, AESGCM returns the ciphertext followed by the tag. The application separates them only when the file format requires it.'),
    C('PYTHON  ·  MATCHING PARAMETERS AT BOTH ENDS','''W = public.encrypt(K, oaep)
sealed = AESGCM(K).encrypt(N, P, A)
C, T = sealed[:-16], sealed[-16:]

key = private.decrypt(W, oaep)
report = AESGCM(key).decrypt(N, C + T, A)''',16),
    P('The check compares all 1,048,576 recovered bytes with P. It also verifies that the receiver rejects a different A.')],
    'The receiver uses its own private key object and the exact configuration agreed at setup.',
    'The snippet illustrates the API. The runnable example in examples.py also generates keys, sets the two hash choices and checks failure handling. No private values are written to disk.',2)

add('Where RSA appears in TLS',[
    P('A browser reports that the server has an RSA certificate. What does this tell us about the connection?'),
    T(['Context','Role of RSA'],[
        ['Our file envelope','RSA-OAEP encrypts the file key for an offline recipient.'],
        ['Some earlier TLS versions','Certain cipher suites supported RSA key transport.'],
        ['TLS 1.3','RSA key transport is absent. A server can still use an RSA signing key to authenticate the handshake.']],
        [255,601]),
    P('TLS 1.3 establishes traffic keys separately and uses authenticated encryption to protect application records.')],
    'A certificate’s public key type alone does not tell you how the traffic keys were established.',
    'Keep this distinction brief. Refer interested students to RFC 8446 sections 1.2 and 4.4.3. Save the details of the signature operation for its own lecture.',1.5)

section='REVIEW'
add('From an integer to a file',[
    T(['Question','What we used'],[
        ['Who can read a report sent to Bob?','Alice checks Bob’s public key. Bob keeps the corresponding private key.'],
        ['Why does the integer come back?','ed ≡ 1 modulo both p − 1 and q − 1. The two residue checks and CRT cover every representative.'],
        ['What carries the file key?','RSA-OAEP encodes the short key with fresh randomness.'],
        ['What carries the report?','AES-GCM encrypts P with K and authenticates the agreed context A.'],
        ['What must Bob check?','Both decryption operations must succeed before the application releases the file.']],
      [319,537])],
    'Next time, we will build a different encryption scheme using a cyclic group.',
    'Invite one student to trace the application from the directory to the released file. Ask another to locate the integer calculation inside that story.',1.5)

QUIZ=[
    ('What must Alice check before using a directory entry for Bob?',
     'Check the authenticated binding to Bob, intended encryption use and validity of that key.'),
    ('Why does key generation use a different modulus from encryption?',
     'The inverse relation for e and d concerns exponents. Encryption operates on message representatives modulo n.'),
    ('Which messages does the short Euler argument leave out?',
     'It requires gcd(m,n) = 1. The full proof considers each prime separately, including zero residues, and then applies CRT.'),
    ('Why can two OAEP ciphertexts for the same key differ?',
     'Each encoding uses a fresh random seed. Both decodings can recover the identical key.'),
    ('Bob verifies a file under the recovered key. What can he say about its author?',
     'The file and context verify under that key. Any holder of the public key could have prepared an envelope, so attribution requires additional evidence.')]
add('Five questions before you leave',[
    T(['','Question'],[[i,q] for i,(q,a) in enumerate(QUIZ,1)],[55,801]),
    P('Choose one answer to explain with a calculation and another to explain using the file envelope.')],
    'Take 2 minutes individually, then compare your answers with a partner.',
    'Use the answer key in the instructor guide. If time is short, discuss questions 3 and 5 aloud and leave the others for independent review.',4)

section='APPENDIX'
mode=''
all_powers=[(2**i,pow(1350,2**i,3233),'Yes' if 2**i & 2753 else '—') for i in range(12)]
add('A1 / The full sequence of squares',[
    P('Begin with 1350 and square each successive residue modulo 3233. Read down the left table, then down the right table.'),
    Two([T(['Power','Residue','Keep?'],all_powers[:6],[132,153,129])],
        [T(['Power','Residue','Keep?'],all_powers[6:],[132,153,129])])],
    'Multiply the five selected residues and reduce modulo 3233 to recover 37.',
    'Use this table to reconstruct any skipped squares in the implementation example.',0)
add('A2 / Input limits for RSA-OAEP',[
    P('For each row, subtract twice the digest length and two more bytes from the modulus length. The table describes format capacity.'),
    T(['RSA modulus','Modulus bytes','OAEP hash','Maximum input'],[
        [f'{bits} bits',bits//8,f'SHA-{h*8}',f'{bits//8-2*h-2} bytes']
        for bits in (2048,3072,4096) for h in (32,48)],[207,216,198,235],hi=[(1,3)])],
    'Select a key profile according to the applicable standard and system policy.',
    'A longer digest consumes more space in the same encoding. Compare the first two rows.',0)
add('A3 / Checking a library configuration',[
    C('PYTHON  ·  CRYPTOGRAPHY','''from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

oaep = padding.OAEP(
    mgf=padding.MGF1(algorithm=hashes.SHA256()),
    algorithm=hashes.SHA256(),
    label=None,
)''',16),
    P('In this API, None denotes the empty label. Both sender and recipient must agree on the label and both digest settings.')],
    'The label is independent of the associated data supplied to AES-GCM.',
    'Use the same profile in the round-trip code. The runnable check also exercises a 190-byte input and a rejected 191-byte input.',0)
add('A4 / What the library checks returned',[
    P('Each run uses a fresh RSA key pair, file key, OAEP seeds and nonce. The expected sizes and decisions remain the same.'),
    T(['Test','Observed result'],[
        ['OAEP input of 190 bytes','Accepted and recovered exactly'],
        ['OAEP input of 191 bytes','Rejected'],
        ['Two encodings of the same 32-byte key','Different ciphertexts, identical recovered keys'],
        ['Report with the agreed associated data','All 1,048,576 bytes match'],
        ['Report with a different version in A','Authentication failed']],
      [416,440]),
    P('The test records lengths and outcomes so that random keys and plaintexts stay out of the log.')],
    'For the field definitions, see RFC 8017 §7.1 and NIST SP 800-38D §5.',
    'Use this as a checklist for students comparing different implementations of the same profile.',0)
