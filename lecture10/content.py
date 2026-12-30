"""Lecture 10. Public verification, RSA-PSS and the assembly of the three teaching hours."""
from deck_schema import slide, P, T, B, M, C, D, Two
from examples import classroom_rsa, library_demo, record

MODES = ['Signatures','RSA-PSS','ElGamal','Standards','Applications','Randomness','Key generation']
slides = [slide('Digital signatures and cryptographic key generation', kind='cover',
                section='LECTURE 10',minutes=1,
                notes='Recall the last question from Lecture 09. Bob opened an encrypted report. Ask what evidence he could give a colleague who was never part of that exchange.')]
section='DIGITAL SIGNATURES'
mode='Signatures'


def add(title, blocks, take, notes, minutes=2, kind='normal'):
    slides.append(slide(title,blocks,section=section,mode=mode,take=take,
                        notes=notes,minutes=minutes,kind=kind))


add('Who approved report 074?',[
    P('Bob received an encrypted lab report and checked its AES-GCM tag. Carol, the reviewer, asks him to show that Alice approved version 1.'),
    T(['What Bob can show','What Carol still needs'],[
        ['The report opened with the file key.','Evidence that Alice approved this particular version.'],
        ['The tag verified under that key.','A check Carol can perform independently, without learning the file key.']], [401,455]),
    P('In both file examples from Lectures 08 and 09, anyone with Bob’s public key could prepare a new encrypted report for him.')],
    'What could Alice give Bob that Carol could verify for herself?',
    'Let the class offer a screenshot, a hash, a MAC or a signature. Ask who has to be trusted for each suggestion. Keep Carol in the story as an independent reviewer.',2)

add('Three questions for the evening',[
    T(['Time','Question','What you will do'],[
        ['18:30–19:30','What did Alice sign?','Identify the signed bytes and verify an RSA signature.'],
        ['19:30–19:45','Break',''],
        ['19:45–20:45','Why does verification work?','Check an ElGamal signature and interpret signatures on real documents.'],
        ['20:45–21:00','Break',''],
        ['21:00–22:00','Where do keys come from?','Trace a random bit generator and choose a key-generation method.']],[160,278,418])],
    'Keep track of the message, the key and the decision each person can make.',
    'Ask the class to leave space on the board for an approval record, a public key and a signature. We will return to these objects in each block.',1)

add('01 / Evidence that others can check',[
    P('Which bytes describe the decision?'),
    P('Who can produce the evidence, and who can check it?'),
    P('How does Carol know which public key belongs to Alice?')],
    'A digital signature binds specific bytes to a signing key.',
    'Use the three questions to separate data representation, cryptographic verification and trust in a key.',.5,'divider')

add('A visible signature and a digital signature',[
    P('Alice can insert a picture of her handwritten signature into a report. She can also use signing software. What evidence can Carol check in each case?'),
    T(['Evidence','What Carol can examine'],[
        ['A picture on the page','The appearance and location of the handwriting. The image alone supplies no cryptographic check on the rest of the file.'],
        ['A digital signature','The exact signed content, the signature value and a public verification key.'],
        ['A signed approval record','The decision and the report version the record names. A separate attachment needs its own link to that record.']],[249,607])],
    'A document can contain a visible signature, a digital signature or both.',
    'Ask students to think of a PDF reader showing a signature panel. The visible image is optional. Find out which content the software actually checks.')

add('Two reviewers can verify one signature',[
    P('Alice keeps her signing key private. Bob and Carol each obtain a trusted copy of her verification key.'),
    D('evidence'),
    P('Bob can forward the signed approval to Carol. She can verify it herself without asking Bob for a secret.')],
    'Public verification lets the evidence travel beyond the original conversation.',
    'Trace each arrow and ask whether Carol ever needs Bob’s private decryption key. The signed record can be confidential during delivery and still be publicly verifiable by those who receive it.',2.5)

add('Key generation, signing and verification',[
    P('Let M denote the message bytes and σ the signature.'),
    M(r'\begin{aligned}(pk_A,sk_A)&\leftarrow\operatorname{KeyGen}()\\[3pt]\sigma&\leftarrow\operatorname{Sign}(sk_A,M)\\[3pt]b&\leftarrow\operatorname{Verify}(pk_A,M,\sigma)\end{aligned}'),
    T(['Algorithm','Who runs it?','Output'],[
        ['KeyGen','Alice’s device','A public key and a private key'],
        ['Sign','Alice’s signing service','A signature on M'],
        ['Verify','Bob, Carol or another verifier','Accept or reject']],[161,325,370])],
    'Correctness requires a signature produced for M to verify under the corresponding public key.',
    'Point out that the message is an input to Verify. A detached signature travels alongside the message. The verifier needs the same signed bytes.',2.5)

add('Hash, MAC or signature?',[
    P('Which checks can Carol perform, and who else could produce the evidence?'),
    T(['Property','Hash','MAC','Signature'],[
        ['Who can produce it?','Anyone with M','Any shared-key holder','The signing-key holder'],
        ['Who can check it?','Anyone with M and the reference digest','Any shared-key holder','Anyone with M, σ and the public key'],
        ['What anchors trust?','A trusted reference digest','The shared secret and who holds it','An authentic public key and private-key custody'],
        ['Does it hide M?','No','No','No']],[197,204,213,242]),
    P('A MAC verifier can also create tags. A public verification key grants no signing authority.')],
    'Choose a mechanism according to who should be able to produce and check the evidence.',
    'Recall Lecture 06’s published checksum and Lecture 07’s shared-key MAC. Have the class name the additional trust assumption behind each cell.',3)

add('Exercise 1 / Choose the evidence',[
    P('Choose a hash, a MAC or a digital signature for each task. Give one reason based on who can create the evidence.'),
    T(['Case','Requirement'],[
        ['A. Archived file','You already have a trusted SHA-256 digest. Check a newly downloaded copy.'],
        ['B. Lab sensor','The sensor and its gateway share a secret. They need to authenticate readings to each other.'],
        ['C. Approval record','Bob and Carol must each check Alice’s approval. Neither should gain the ability to sign on her behalf.']],[219,637])],
    'Pairs · 3 minutes. Identify the trusted input in each case.',
    'If a pair suggests a signature for the sensor, ask which mechanism meets the stated need with the keys already available. There can be several reasonable designs.',3)

add('Solution 1 / Who holds the key?',[
    T(['Case','Choice','Why it fits'],[
        ['A. Archive','Hash','Compute SHA-256 over the downloaded bytes. The trusted digest gives the comparison value.'],
        ['B. Sensor','MAC','Either endpoint can authenticate a reading with the shared secret. Both are allowed to create tags.'],
        ['C. Approval','Signature','Alice alone holds the signing key. Each reviewer checks the record with her public key.']],[171,162,523],hi=[(3,1)]),
    P('If the gateway later needs to convince an independent auditor that only the sensor could have produced a reading, reconsider the shared MAC key.')],
    'Adding an independent reviewer can change the right answer.',
    'Ask why the gateway could produce the same evidence as the sensor. This is the reason a symmetric authenticator cannot distinguish between the two key holders in a dispute.',2)

add('What can Carol conclude?',[
    T(['Question','Evidence Carol needs'],[
        ['Are these the signed bytes?','A successful verification of this message and signature under the public key.'],
        ['Is this Alice’s key?','An authenticated directory entry, a validated certificate or an independently checked fingerprint.'],
        ['Was Alice authorised?','A policy showing who could approve this report at the relevant time.'],
        ['Did Alice personally approve it?','Evidence about control of the signing key, the approval procedure and any relevant audit records.']],[301,555]),
    P('These records can support <b>non-repudiation</b> when a third party later reviews a disputed decision.')],
    'Verification provides cryptographic evidence. The surrounding process determines how to interpret it.',
    'Ask whether a shared laboratory account could identify a particular staff member. Key ownership, control, timing and authorisation are different questions.',2.5)

section='SIGNED BYTES'
add('What counts as the message?',[
    P('The lab defines a short approval record. It includes a format tag, the report number, the version, the length of the decision and the decision itself.'),
    D('bytes'),
    P('The integers use big-endian order. The number displayed as 074 has decimal value 74. The decision APPROVED occupies eight ASCII bytes.')],
    'Alice signs all 20 bytes, including the report number and version.',
    'Count 4 + 2 + 2 + 4 + 8 with the class. A fixed-width field and an explicit length make the boundary clear. LAB1 identifies this example format.',2.5)

test=library_demo()
def digest_groups(key):
    s=test[key].upper()
    return ' '.join(s[i:i+8] for i in range(0,len(s),8))

add('A single byte changes the digest',[
    P('Both records say APPROVED. Only the version field changes from 00 01 to 00 02. The signing application hashes the complete record.'),
    C('SHA-256 OF VERSION 1',digest_groups('v1_digest'),17),
    C('SHA-256 OF VERSION 2',digest_groups('v2_digest'),17),
    P('The digest depends on the bytes supplied to the hash. Both versions have the same length.')],
    'A hash helps bind the signature to a message. It does not identify the signer by itself.',
    'The two digests are reproducible from the exact record format. Recall collision resistance from Lecture 06. A signature scheme also needs a defined encoding and a signing key.',2)

add('Does the approval cover the attached PDF?',[
    P('Carol has the signed record for report 074, version 1. Two PDF files in the lab archive both carry that name.'),
    T(['Signed content','What Carol can check'],[
        ['The 20-byte record alone','Alice’s key signed a decision for that report number and version. The record contains no file bytes or file digest.'],
        ['Record plus a SHA-256 digest of the PDF','Carol can hash the received file and compare it with the digest inside the signed record.'],
        ['The complete PDF and approval together','Carol can verify the exact file and decision under an agreed encoding that separates the two.']],[298,558])],
    'An external file needs an explicit link to the signed record.',
    'Invite students to propose a new record format that includes the digest algorithm and digest. Use a new format tag for that extension. Our runnable example continues to use LAB1.',2)

section='RSA SIGNATURES'
mode='RSA-PSS'
add('02 / RSA signatures',[
    P('Which key performs each operation?'),
    P('Why does the public calculation recover the encoded value?'),
    P('How does a verifier check a real message using RSA-PSS?')],
    'The arithmetic from Lecture 08 now serves a different purpose.',
    'Write Alice’s signing key and Bob’s decryption key in separate columns. Keep the identity of the key owner visible.',.5,'divider')

add('Two uses of RSA, two key pairs',[
    T(['Step','Confidential delivery','Publicly verifiable approval'],[
        ['Key owner','Bob, the recipient','Alice, the signer'],
        ['First operation','Alice encrypts a short file key with Bob’s public key.','Alice signs the record with her private signing key.'],
        ['Second operation','Bob decrypts with his private key.','Carol verifies with Alice’s public key.'],
        ['Scheme','RSAES-OAEP','RSASSA-PSS'],
        ['Result for the recipient','A recovered file key or failure','An accept or reject decision']],[159,338,359]),
    P('Use separate key pairs for encryption and signing. Each scheme specifies its own encoding and checks.')],
    'When a colleague says “use RSA”, first ask which operation and which key they mean.',
    'Emphasise that a signature is a separate scheme. Decrypting a file key and verifying approval have different input formats, key owners and output types.',2.5)

add('A small signing key for the board',[
    P('Use a classroom RSA key with primes 5 and 11. Alice’s public exponent is 3. Recall the key equation from Lecture 08.'),
    M(r'n=5\cdot11=55,\qquad\varphi(n)=4\cdot10=40'),
    M(r'3\cdot27=81=1+2\cdot40\quad\Longrightarrow\quad d=27'),
    T(['Who','Key material','Operation'],[
        ['Alice','Private exponent d = 27','Sign a given integer representative a.'],
        ['Bob and Carol','Public key (n, e) = (55, 3)','Check the signature against a.']],[192,282,382])],
    'This small key illustrates the RSA arithmetic. The library demonstration uses a separate 2048-bit key.',
    'The small example starts from a supplied representative. It cannot fit an RSA-PSS encoding. Never reduce a real message digest modulo 55 and call it PSS.',2)

add('How the RSA calculation fits inside signing',[
    P('Let a be an integer representative in the range 0 to n − 1. In the classroom example we supply a directly.'),
    M(r'\text{Alice computes}\qquad s=a^d\bmod n'),
    M(r'\text{Carol computes}\qquad a^{\prime}=s^e\bmod n'),
    P('The RSA correctness proof in Lecture 08 gives a′ = a because the combined exponent is ed. Both representatives are in range.'),
    P('In RSA-PSS the verifier checks the recovered encoding against the supplied message and the agreed parameters.')],
    'Recovering a representative is one step inside verification.',
    'Ask the class where the exponents enter the correctness proof. Swapping the order of the exponentiations preserves their product. The surrounding encoding determines the operation.',2)

worked,practice=classroom_rsa()
def squares(case):
    return [str(x) for x in case['squares']]

add('Alice signs the representative 7',[
    P('Alice computes successive squares modulo 55. The exponent 27 is 16 + 8 + 2 + 1.'),
    T(['Exponent','1','2','4','8','16'],[['Residue']+squares(worked)],
      [196,132,132,132,132,132],hi=[(1,i) for i in (1,2,4,5)]),
    M(r's=7^{27}\bmod 55=(26\cdot31\cdot49\cdot7)\bmod 55'),
    M(r'26\cdot31\equiv36,\quad36\cdot49\equiv4,\quad4\cdot7\equiv28\pmod{55}')],
    'The signature representative is 28. Which value should Carol expect to recover?',
    'Ask a student why the fourth power has no highlight. It was needed to compute the eighth power but is absent from the binary expansion of 27.',3)

add('Carol checks the result',[
    D('rsa'),
    M(r'28^2=784\equiv14\pmod{55},\qquad28^3\equiv14\cdot28\equiv7\pmod{55}'),
    P('The public operation returns 7, which matches the supplied representative. Carol used the public exponent 3 throughout.')],
    'The check requires the signature, the expected representative and Alice’s public key.',
    'Have Carol explain the calculation to Bob. Point to the first and last 7. These roles correspond to a value chosen before signing and a value recovered in verification.',2)

add('Exercise 2 / Sign and verify by hand',[
    P('Keep n = 55, e = 3 and d = 27. This time Alice is given a = 3. Work modulo 55.'),
    T(['Exponent','1','2','4','8','16'],[['Residue','3','9','?','?','?']],
       [196,132,132,132,132,132]),
    B('Alice completes the table and computes the signature representative s. Use 27 = 16 + 8 + 2 + 1.'),
    B('Carol receives s. Check that the public operation returns the expected value. Show your intermediate remainder.')],
    'Pairs · 4 minutes. One partner signs and the other verifies.',
    'Ask the signer to pass only the signature to the verifier. The verifier knows a = 3 from the question. Let students reduce after each multiplication.',4)

add('Solution 2 / Both calculations agree',[
    T(['Exponent','1','2','4','8','16'],[['Residue']+squares(practice)],
      [196,132,132,132,132,132],hi=[(1,i) for i in (1,2,4,5)]),
    P('<b>Alice</b> multiplies the four selected entries and reduces the result.'),
    M(r's\equiv36\cdot16\cdot9\cdot3\equiv26\cdot9\cdot3\equiv14\cdot3\equiv42\pmod{55}'),
    P('<b>Carol</b> squares 42 first, then multiplies by 42 once more.'),
    M(r'42^2\equiv4\pmod{55},\qquad 42^3\equiv4\cdot42\equiv3\pmod{55}')],
    'The public check recovers 3, as required.',
    'Ask which intermediate values Carol actually needed. A reviewer never needs the private exponent or Alice’s working table.',2)

section='RSA-PSS'
add('From a message to an RSA representative',[
    P('RSASSA-PSS is the RSA signature scheme with probabilistic signature encoding. We will use a single set of parameters for the signed lab record.'),
    T(['Parameter','Library demonstration'],[
        ['Signing key','A new 2048-bit RSA key pair for Alice'],
        ['Message digest','SHA-256 over the 20 bytes of the LAB1 record'],
        ['Mask generation','MGF1 with SHA-256'],
        ['Salt','32 fresh random bytes for each signature'],
        ['Signature length','256 bytes for this key']],[289,567]),
    P('The library encodes the message, applies the private RSA operation and serialises the resulting signature.')],
    'Both parties need the same message bytes and PSS parameters.',
    'Return to the 20-byte record. The small integer example explained the operation between two conversions. Here the library performs those conversions, encoding and range checks.',2)

add('Where the salt enters the calculation',[
    P('Alice’s library hashes M to obtain mHash. It then hashes eight zero bytes, mHash and a fresh salt together to obtain H.'),
    M(r'\mathrm{mHash}=\operatorname{SHA256}(M)'),
    M(r'H=\operatorname{SHA256}(\underbrace{\mathtt{00}\,\cdots\,\mathtt{00}}_{8\ \mathrm{bytes}}\parallel\mathrm{mHash}\parallel\mathrm{salt})'),
    T(['Input to the second hash','Zero bytes','mHash','Salt','Total'],[
        ['Length in bytes','8','32','32','72']],[274,156,154,139,133]),
    P('The next step uses H to produce a mask for the data block.')],
    'For a fixed message, mHash stays the same. The fresh salt can change H.',
    'Ask which hash covers 20 bytes and which covers 72. Emphasise that the eight initial bytes are binary zero octets. The salt can be recovered by the verifier from the encoding.',2.5)

add('The 256-byte PSS encoding',[
    P('For this 2048-bit modulus, the encoded message uses at most 2047 bits. Its 256-byte representation has one unused high bit.'),
    D('pss'),
    P('XOR DB with the 223-byte mask MGF1(H, 223), clear the unused high bit, then append H and the trailer byte BC in hexadecimal.')],
    'The salt occupies 32 bytes within DB. The 190 zero bytes and the 01 delimiter fill the rest.',
    'Have the class sum the three lengths in each row. The encoded message and the transmitted signature both occupy 256 bytes, but they have different contents. The RSA operation connects them.',2.5)

add('What does Carol verify?',[
    P('Carol supplies Alice’s authenticated public key, the exact message M, the signature σ and the agreed settings.'),
    D('verify'),
    P('The library checks length and range, the trailer and unused bits, the data block structure and the hash recomputed with the recovered salt.')],
    'Accept only when the complete verification procedure succeeds.',
    'Trace both inputs. One path starts with M, the other with σ. Carol uses the salt recovered from the encoding rather than generating a new salt. A failure returns no approval.',2)

add('A real signature on the lab record',[
    P('The Python cryptography library signs the complete message. Both reviewers load the same authenticated public key in their own applications.'),
    C('PYTHON  /  RSA-PSS WITH SHA-256', '''pss = padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                  salt_length=32)
signature = alice.sign(message, pss, hashes.SHA256())
bob.verify(signature, message, pss, hashes.SHA256())
carol.verify(signature, message, pss, hashes.SHA256())''',16),
    P('A successful call to verify returns normally. An invalid signature raises InvalidSignature. The application must handle failure before it records any decision.')],
    'Bob and Carol can run the same check without sharing a secret with each other.',
    'The working demonstration is in examples.py. Each reviewer loads a separate public key object. Supplying the correct public key is a trust assumption that we revisit with certificates.',2)

add('Two valid signatures on the same bytes',[
    P('Alice signs the version 1 record twice with the same key and fresh PSS salts. The two 256-byte signatures differ in this run.'),
    T(['Record supplied','Signature supplied','Bob','Carol'],[
        ['Version 1','First signature on version 1','Accept','Accept'],
        ['Version 1','Second signature on version 1','Accept','Accept'],
        ['Version 2','First signature on version 1','Reject','Reject']],[210,332,157,157],hi=[(3,2),(3,3)]),
    P('Both reviewers agree on the signed decision for version 1. A signature on version 1 supplies no approval for version 2.')],
    'Check each signature with its message and verification key. Comparing signature bytes cannot replace verification.',
    'Read the rows in order and ask what changed in each. Remind students that a signature over an approval record only covers its fields. Ask whether the same verification idea can work with a different group.',2.5)

slides.append(slide('15-minute break',kind='break',minutes=15,section='BREAK 01',
                    notes='Resume with signing in a cyclic group.'))
from group_signatures import slides as middle
from key_generation import slides as end, QUIZ
slides.extend(middle)
slides.extend(end)

section='APPENDIX'
mode=''
add('A1 / The lab record in hexadecimal',[
    P('Each line below shows the complete 20-byte record. Read the fields from left to right. Only the eighth byte changes.'),
    C('VERSION 1  /  FIRST BYTE IS AT OFFSET 0',test['record_hex'].upper(),18),
    C('VERSION 2',record(2).hex(' ').upper(),18),
    T(['Offsets','0–3','4–5','6–7','8–11','12–19'],[
        ['Meaning','LAB1','Report ID','Version','Length','Decision'],
        ['Version 1','Format tag','74','1','8 bytes','APPROVED']],[143,141,138,112,135,187])],
    'The byte sequence ends at the final D. It contains no newline or terminator.',
    'To reproduce the digest, use the binary fields and raw ASCII bytes. The spaces and printed hex characters are a display convention.',0)

add('A2 / How to bind the actual file',[
    P('The lab defines a new record that includes a digest of the PDF.'),
    T(['Field','Encoding for a new LAB2 record'],[
        ['Record prefix','Replace LAB1 by LAB2. Keep the remaining fields of the 20-byte approval record.'],
        ['Digest algorithm','The LAB2 specification fixes SHA-256.'],
        ['File digest','Append exactly 32 raw bytes from SHA-256 of the final PDF.'],
        ['Check','Verify the signature on all 52 bytes, then compare the digest with SHA-256 of the received PDF.']],[241,615]),
    P('If the lab changes the file bytes, Alice needs to review the updated document and sign the corresponding new record.')],
    'The 52-byte example assumes an eight-byte decision and a digest algorithm fixed by the format.',
    'This is an illustrative application record. A real document system should use an appropriate established document-signing format and keep the verification evidence.',0)

add('A3 / Two moduli in an ElGamal signature',[
    P('Use p = 23, g = 5, x = 6 and y = 8 in the full multiplicative group.'),
    T(['Quantity','Worked example','Exercise 3'],[
        ['Digest integer h and signing value k','13 and 7','9 and 3'],
        ['Inverse of k modulo 22','19','15'],
        ['First component r modulo 23','17','10'],
        ['Second component s modulo 22','3','5'],
        ['Public check modulo 23','13 × 14 ≡ 21','3 × 19 ≡ 11']],[401,234,221]),
    M(r'y^r r^s\equiv g^{xr+ks}\equiv g^h\pmod {23}')],
    'The group has 22 elements. The group elements themselves are residues modulo 23.',
    'Ask students to identify the modulus used for each row. Each calculation uses a distinct classroom signing value k.',0)

add('A4 / Counting HMAC calls',[
    P('Start after seeding, with SHA-256, no additional input and no reseed.'),
    T(['Requested bits','Output blocks','Bytes returned','Update calls','Total HMAC calls'],[
        [str(n),str((n+255)//256),str(n//8),'2',str((n+255)//256+2)] for n in (128,256,264,384,512,520)],
      [163,159,180,149,205],hi=[(4,i) for i in range(5)]),
    P('The update always uses the full final block.')],
    'Initialisation and reseeding are outside this count.',
    'The simplified trace matches the no-additional-input path of SP 800-90A Rev. 1. Use a library for a complete implementation.',0)

add('A5 / What a signed transaction establishes',[
    P('A payment authorisation and an agreed ledger history answer different questions. A simple chain illustrates how a trusted final digest can bind an ordered sequence.'),
    M(r'D_1=H(M_1),\qquad D_i=H(D_{i-1}\parallel M_i)\quad(i>1)'),
    T(['Evidence','Question it can address'],[
        ['A valid transaction signature','Did the indicated key authorise the signed transaction fields?'],
        ['A trusted final digest','Does the ordered sequence of unambiguously encoded entries match that commitment?'],
        ['Validation and consensus rules','Which transactions and which history does the network accept?']],[277,579]),
    P('A signed transaction alone cannot settle the order of conflicting payments.')],
    'The recurrence is a teaching example. A deployed ledger specifies its own encoding and validation rules.',
    'Use this extension for questions on cryptocurrency. Keep the three checks separate and avoid treating the toy chain as the Bitcoin block format.',0)
