"""Lecture 12. From elliptic-curve operations to migration choices for the lab."""
from deck_schema import slide, P, T, D, C, M, B
from curves import first, second
from teaching import TITLE
from examples import demonstration

MODES=['Geometry','Field','Points','ECDH','ECDSA','PQC','Migration']
slides=[slide(TITLE,kind='cover',section='LECTURE 12',minutes=1,
              notes='Start with two questions from Lecture 11. Who holds the traffic keys, and whose signature can Bob check when the connection ends? Trace both answers through the university case.'),
        *first,slide('Break',kind='break'),*second,slide('Break',kind='break')]

section='POST-QUANTUM CRYPTOGRAPHY'
mode='PQC'
kem='NIST FIPS 203  /  SP 800-227'
sig='NIST FIPS 204 and 205'
def a(title,blocks,take,notes,m=2,kind='normal',src=''):
    slides.append(slide(title,blocks,section=section,mode=mode,take=take,notes=notes,
                        minutes=m,kind=kind,source=src))

# 21:00–21:20. A visual introduction to lattices, decoding and the complete KEM.
a('05 / What replaces a curve operation?',[
   P('The university wants to upgrade its connections and signed records.'),
   P('Which jobs can a post-quantum key encapsulation mechanism perform? Which still need a signature?')],
  'First follow the shared secret. Then follow the approval signature.',
  'Ask the class to name the public inputs to the two examples before the break. Keep separate columns for agreement and verification.',1,'divider')

a('Two operations on the same portal',[
    T(['Job','Earlier today','A post-quantum option'],[
      ['Start a private session','Ephemeral ECDH gives the endpoints shared secret material.','ML-KEM encapsulation gives one endpoint a secret and a ciphertext for its peer.'],
      ['Prove who signed','ECDSA verifies a signature under a public key.','ML-DSA or SLH-DSA verifies a signature under the matching public key.']],[193,307,356]),
    P('The browser still checks the server identity. The application still needs a key schedule, authenticated encryption and an access policy.')],
  'The replacement depends on the job the public key performs.',
  'Post-quantum algorithms run on classical hardware. Neither the portal nor the client needs a quantum link. Suitable symmetric protection remains part of the protocol.',2.5,src='NIST FIPS 203, 204 and 205')

a('A lattice from two steps',[
    P('Choose any whole number of steps along each of two independent directions, including zero or negative steps. The points you can reach form a lattice.'),
    D('lattice')],
  'Two steps along u and one along v take us to (7, 2).',
  'Trace the two horizontal arrows and the slanted arrow. The dots show a small window of a much larger set. Use this picture for vocabulary only. ML-KEM uses structured algebra in many dimensions.',2.5,src='MH4311 Lecture 18, slides 125–128')

a('What the letters ML mean',[
    P('ML stands for module-lattice. ML-KEM and ML-DSA organise numbers into structured collections of polynomials. We can follow the purpose of each operation without expanding those polynomials.'),
    T(['Idea','Role in the classroom picture'],[
      ['A vector','An ordered list of quantities, like the two coordinates of a step.'],
      ['A small error','A controlled offset introduced during the computation.'],
      ['Decoding','A rule that interprets a nearby value as the intended symbol.']],[210,646]),
    P('We will use a number line to illustrate just the last two ideas for ML-KEM.')],
  'The picture helps explain how a receiver can read an encoded bit.',
  'Explain the boundary of the analogy. The number line is not a lattice key or a model for evaluating security. Students need only compare distances.',2,src='NIST FIPS 203, sections 4–5')

a('How can a noisy value still carry a bit?',[
    P('In this teaching example, encode a zero at 2 and a one at 8. Decode a received number by choosing the nearer marker.'),
    D('number_line'),
    P('Which bit would you read from 3? What about 7?')],
  'The numbers here illustrate rounding. The standard uses its own modular encoding.',
  'Ask for two votes, then point to the centre at 5. Avoid a tie in the worked examples. Real encodings define rounding at every input.',2.5)

a('The nearest marker decides the bit',[
    T(['Received','Distance to 2','Distance to 8','Decoded bit'],[
       ['3','1','5','0'],
       ['7','5','1','1'],
       ['4','2','4','0'],
       ['6','4','2','1']],[202,223,223,208],hi=[(1,1),(2,2),(3,1),(4,2)]),
    P('A shift of one or two units from either marker keeps the value on its original side of the midpoint. Exactly at 5 this illustration would need a tie rule.')],
  'The decoder can tolerate a small offset because the two markers are separated.',
  'Read the first two answers aloud. Then ask students to explain the other two without arithmetic. The production decoder works modulo an integer, unlike this drawing.',2.5)

a('Where decoding fits inside ML-KEM',[
    D('flow',items=[('Secret input','Random bytes'),('Encode','Separated values'),('Recover','Remove a term'),('Decode','Read the bits')]),
    P('The internal encryption step carries a fresh random message. The receiver uses its private key to cancel a large shared term. The remaining values are close to the encoded bits.'),
    P('The library decodes those bits and runs further checks before it returns a shared secret.')],
  'The internal message comes from the encapsulation procedure. The report will be encrypted later.',
  'This is a correctness intuition for the internal encryption component. The diagram omits compression and seed expansion. Keep the public interface on the next slide distinct from the internal message.',2,src=kem)

a('What the KEM library does',[
    T(['Stage','What happens'],[
       ['Key generation','The recipient creates an encapsulation key and a private decapsulation key.'],
       ['Encapsulation','The sender uses the public key and fresh randomness to obtain a shared secret and a ciphertext.'],
       ['Decapsulation','The recipient processes the ciphertext, decodes the internal message and checks consistency by re-encryption.'],
       ['Key use','The protocol derives traffic keys and checks the authenticated exchange.']],[216,640]),
    P('In an honest exchange the endpoints obtain the same secret except with negligible probability.')],
  'Decapsulation by itself provides no proof of the sender’s identity.',
  'For a valid-length inconsistent ciphertext the standard specifies implicit rejection inside decapsulation. Do not teach the API as a general validity test. Protocol authentication and confirmation remain essential.',2.5,src=kem)

a('Connecting the two lectures',[
    P('Recall the ML-KEM-768 exchange in Lecture 11. Which fields cross the network? What do both sides keep locally?'),
    T(['Value','Bytes','Where it belongs'],[
       ['Encapsulation key','1,184','Public input to encapsulation'],
       ['Ciphertext','1,088','Public input to decapsulation'],
       ['Shared secret','32','Local input to each endpoint’s key schedule'],
       ['Report 074','Variable','Application data protected under derived keys']],[228,111,517]),
    P('Bob still needs a way to verify Alice’s approval after the session has ended.')],
  'The shared secret protects a connection. A separate signature can travel with a record.',
  'Ask which row is the downloaded report. The ciphertext in row two belongs to the KEM. Transition to publicly verifiable evidence for decisions and software.',2.5,src='NIST FIPS 203, table 3  /  MH6003 Lecture 11')

# 21:20–21:35. Two signature families and a reproducible verification demonstration.
section='POST-QUANTUM SIGNATURES'
a('06 / Signatures after the transition',[
    P('Bob must verify an approval. A lab sensor must verify a software release.'),
    P('Both need a trusted public key and the exact bytes that the signer approved.')],
  'The verification decision stays familiar even when the key and signature formats change.',
  'Ask what changes for the signer and what the verifier must retain.',.5,'divider')

a('Three standards and their outputs',[
    T(['Standard','Name','What the operation produces'],[
       ['FIPS 203','ML-KEM','Encapsulation produces a shared secret and a public ciphertext.'],
       ['FIPS 204','ML-DSA','Signing produces a module-lattice-based digital signature.'],
       ['FIPS 205','SLH-DSA','Signing produces a stateless hash-based digital signature.']],[158,166,532]),
    P('Both signature verifiers take a public key, a message and a signature. The application must also agree on the algorithm, parameter set, encoding and context.')],
  'A release manifest needs a signature even when the download uses a protected channel.',
  'Ask the class which standard belongs in the installer and which belongs in a connection. ML-DSA is distinct from the older DSA in Lecture 10.',2.5,src='NIST FIPS 203, 204 and 205')

a('How ML-DSA checks a message',[
    P('The signer uses private key material and a temporary mask to form a commitment. A hash connects that commitment to the message and the public key.'),
    T(['In the signature','Purpose during verification'],[
       ['Challenge digest','Gives the value the verifier must reproduce.'],
       ['Response','Combines the temporary mask with a contribution from the signing key.'],
       ['Hints','Help the verifier reconstruct the required part of the commitment.']],[229,627]),
    P('The verifier checks the encoding and bounds, recomputes the challenge and checks for agreement.')],
  'Applications call the standard signing and verification routines with the exact message bytes.',
  'This is an overview of roles, not a signing recipe. The library implements the internal sampling, checks and retries. The verifier needs no private signing key.',2,src='NIST FIPS 204, sections 5–7')

a('How a hash tree connects many keys',[
    D('merkle'),
    P('Each leaf represents a hash of a public key. Each parent hashes its two children in order. The verifier starts with a trusted root.')],
  'For the highlighted leaf L1, which two sibling hashes does the verifier need?',
  'Trace the path upward from L1. The orange entries are the two siblings. This is a teaching tree for authentication paths, not a complete SLH-DSA construction.',2,src='NIST FIPS 205  /  MH4311 Lecture 18, slides 162–166')

a('The path from L1 to the root',[
    T(['Step','Already known','What the verifier does'],[
       ['1','Leaf L1 and sibling L0','Hash L0 followed by L1 to obtain the left parent.'],
       ['2','Left parent and right parent','Hash the left parent followed by the supplied right parent.'],
       ['3','Computed root and trusted root','Compare the results as part of checking the signature.']],[90,292,474]),
    P('SLH-DSA uses a hierarchy of hash trees and hash-based signatures. Its stateless design removes the need for a persistent signing index.')],
  'The proof supplies L0 and the right parent. It need not supply L2 and L3 individually.',
  'Ask why swapping the first two hashes changes the parent input. Real SLH-DSA includes address-dependent hashing, a message signature and several tree layers.',2.5,src='NIST FIPS 205, sections 5–10')

a('One record, two signature checks',[
    P('The demonstration uses the 20-byte LAB1 approval from Lecture 10. It generates separate signing keys for ECDSA and ML-DSA-65.'),
    C('LIBRARY RESULTS   /   FRESH IN-MEMORY KEYS',demonstration(),16),
    P('Each verifier uses its own algorithm and public key. Both check the same bytes. The P-256 agreement test uses separate ephemeral keys.')],
  'The approved record stays the same. The signature and the verification key have different encodings.',
  'Run python examples.py --demo. The first line is a separate agreement check. Ask what the signature says about a separate PDF if LAB1 has no embedded file digest.',3,src='Python cryptography 50  /  FIPS 186-5 and FIPS 204')

a('A small public key can have a large signature',[
    P('These examples target NIST security category 3. Compare the signature sizes for one release, before adding any certificate or file bytes.'),
    D('bars',items=[('ML-DSA-65',3309),('SLH-DSA-SHA2-192s',16224)],unit='bytes'),
    T(['Algorithm','Public key','Signature'],[
       ['ML-DSA-65','1,952 bytes','3,309 bytes'],
       ['SLH-DSA-SHA2-192s','48 bytes','16,224 bytes']],[386,230,240])],
  'Measure the object that occupies the constrained storage or transmission channel.',
  'Ask whether a persistent key slot and a per-download signature field should have the same budget. Both examples are category 3. This comparison alone does not rank overall performance.',2.5,src='NIST FIPS 204, table 2  /  NIST FIPS 205, table 2')

# 21:35–21:50. An inventory, a hybrid connection and a device budget.
section='MIGRATION'
mode='Migration'
a('07 / What does the university need to change?',[
    P('The university stores research records for 20 years. Its sensors receive a signed firmware update every term. The portal serves both students and researchers.'),
    T(['System','Whose software must change?','What should the team check?'],[
       ['Portal','Browsers, servers and gateways','Can both ends negotiate the new exchange?'],
       ['Record archive','Signers and future verifiers','What evidence will a reviewer need in 20 years?'],
       ['Lab sensors','Release service and device firmware','Can every device store the key and verify an update?']],[174,324,358])],
  'List the systems, their owners and the time each protection must last.',
  'Invite three students to take one system each. Ask which one will have the longest replacement cycle. A device may need a verifier upgrade before its first new-format update.',2)

a('A hybrid connection still needs authentication',[
    P('The portal pilot uses a protocol that combines an X25519 exchange and ML-KEM. Each endpoint uses the protocol’s key schedule to derive its traffic keys.'),
    D('flow',items=[('Two inputs','X25519 and ML-KEM'),('Protocol key schedule','Combines the secrets'),('Traffic keys','Protect the records')]),
    P('The portal still signs the handshake with ECDSA. The browser must verify that signature and validate the certificate path and service name.')],
  'The hybrid exchange changes how the parties establish keys. The server still has to prove its identity.',
  'Use a supported protocol profile for both the combination and its negotiation. Keep the two secret inputs local. This example makes no claim that a particular browser already supports the pilot.',2,src='NIST SP 800-227, section 4  /  RFC 8446, sections 4 and 7')

a('Which size matters to each team?',[
    T(['Team','Measure','Include in a realistic test'],[
       ['Network','Bytes sent over the connection','Key shares, certificate chain, signatures and protocol headers.'],
       ['Devices','Peak memory and verification time','Temporary buffers, stored public keys and the slowest supported processor.'],
       ['Archive','Evidence kept with a signed record','Original bytes, signatures, trusted time evidence and relevant certificate information.']],[155,283,418]),
    P('A sensor may have room for a public key but reject a release because its signature field is too short.')],
  'Check the actual format and the oldest supported device before choosing a signature scheme.',
  'Ask which limits apply once at provisioning and which apply on every download. Distinguish a signature field from the complete update package.',2)

a('Exercise 5 / Can the sensors accept the update?',[
    P('The portal now uses X25519 with ML-KEM for key establishment and ECDSA for authentication. Which part has migrated? What still needs review?'),
    P('Each of 1,000 sensors downloads the same signed firmware once. Its signature field holds 4,096 bytes. The firmware and metadata have separate space.'),
    T(['Candidate','Bytes per signature'],[
       ['ML-DSA-65','3,309'],['SLH-DSA-SHA2-192s','16,224']],[473,383]),
    P('Which signature fits? Find the spare bytes in the field and the total signature bytes sent across all downloads. Ignore padding and framing.')],
  'Groups · 4 minutes. Give one migration decision and show the two byte calculations.',
  'Write 4,096 on the board. Ask students to separate a website connection from a firmware signature before doing the arithmetic. Each download carries the actual signature once.',4,src='NIST FIPS 204 and 205, table 2 in each')

a('Solution 5 / One signature fits',[
    P('The portal has upgraded key establishment. Review the ECDSA handshake signature and the certificate chain separately. The sensors need their own trusted firmware verification key.'),
    T(['Decision','Calculation or reason'],[
       ['Choose ML-DSA-65 for a trial.','3,309 bytes fit. The 16,224-byte alternative exceeds the field.'],
       ['Find the space left.','4,096 − 3,309 = 787 bytes per field.'],
       ['Count the signature traffic.','1,000 × 3,309 = 3,309,000 bytes across all downloads.']],[325,531],hi=[(2,1)]),
    P('The release team can sign the file once. Each sensor still verifies the signature locally.')],
  'A signature that fits the field must also pass the device’s memory and timing tests.',
  'If someone multiplies by 4,096, ask when a protocol transmits a padded field. The question counts actual signature bytes only. One signed release serves all 1,000 devices.',3)

a('How to run the first deployment trial',[
    D('flow',items=[('Prepare','Install the verifier'),('Pilot','Update a small group'),('Expand','Check every model')]),
    P('First deliver the new verification software and trusted key through the existing authenticated update process. Confirm that every pilot device can recover after an interrupted update.'),
    P('Record verification time and peak memory. Verify that each device accepts the authorised release, rejects an invalid signature and enforces its version policy.')],
  'Expand the trial only after the team can verify, recover and explain each result.',
  'Ask the students who authorises a recovery release. Recovery must follow the approved signing and version rules. This is a deployment decision independent of key exchange.',2)

# 21:50–22:00. Bring both lectures back to the signed record.
section='UNIVERSITY CASE'
a('What will Bob need in twenty years?',[
    P('Alice uploads the PDF and its signed LAB2 approval through the upgraded portal. The archive promises Bob that a later reviewer can check exactly what she approved.'),
    D('flow',items=[('Today','Alice signs the record'),('At deposit','The archive checks it'),('In twenty years','Bob reviews evidence')]),
    P('Suppose the archive saves the PDF and a log of the hybrid connection. What else should it preserve? How will Bob know which PDF the signature covers?')],
  'Discuss the connection, the signed bytes and the evidence of trust separately.',
  'Contrast the 20-byte LAB1 record in the demo with LAB2. Only LAB2 includes the PDF digest. Ask the class what is lost if the archive keeps the connection log but discards the approval.',3)

a('An archive plan for report 074',[
    T(['When','What the university should do'],[
       ['Before approval','Use LAB2. Include the report identifier, version and SHA-256 digest of the exact PDF in the record Alice signs.'],
       ['At deposit','Verify the signature and Alice’s authority. Preserve the PDF, signed bytes, signature, validation evidence and trusted time information.'],
       ['During storage','Review the algorithms and retention policy. Renew the archival evidence while the existing evidence can still be checked.'],
       ['At review','Recheck the file digest, the signed decision and the preserved evidence under the archive policy.']],[180,676]),
    P('The hybrid exchange protects the upload. Bob can review the archive long after that session ends.')],
  'A future reviewer needs a verifiable link between Alice’s decision and the exact document.',
  'Return to the LAB2 format from Lectures 10 and 11. Keep the original LAB1 bytes unchanged for historical records. A new digest alone cannot establish what Alice approved in the past.',3)

QUIZ=[
 ('When do we use the tangent to add points?', 'Use it to double a point. If its y-coordinate is zero on our curve, the tangent is vertical and the result is the identity.'),
 ('Why do we use 23 for coordinates and 7 for multiples of G?', 'The field has 23 elements. The chosen point G returns to the identity after seven additions.'),
 ('What do ECDH and a signature each let a recipient do?', 'ECDH establishes shared secret material. A signature lets a recipient verify the signed bytes with an authenticated public key.'),
 ('Which role does ML-KEM play in the hybrid portal?', 'It contributes a shared secret to the key schedule alongside X25519. Server authentication still needs a signature and the certificate checks.'),
 ('Why might a device accept a public key but reject a release?', 'Key storage and signature space can have different limits. Check signature length, verifier support, trust policy, memory and time on the device.')]
section='REVIEW'
a('Five questions to close the course',[
    T(['','Question'],[[str(j),q] for j,(q,_) in enumerate(QUIZ,1)],[60,796]),
    P('Return to report 074. Identify the keys that protect the upload and the evidence that will let Bob check Alice’s approval later.')],
  'Write one sentence per question, then compare your reasoning with a partner.',
  'Allow a minute for individual answers. Invite different students to connect the portal, device and archive cases. Finish with the distinction between a session and a durable signed record.',4)

section='APPENDIX'
mode=''
a('A1 / Point operations at a glance',[
    P('For our curve y² ≡ x³ + x + 1 modulo 23, first check for the identity or an inverse pair. Otherwise use the slope for the appropriate row.'),
    T(['Inputs','Action'],[
       ['One input is O','Return the other point.'],
       ['P and its inverse','Return O. This includes doubling when y = 0.'],
       ['Different x-coordinates','Use the change in y divided by the change in x.'],
       ['Doubling with y nonzero','Use (3x² + 1) divided by 2y.']],[274,582]),
    M(r'x_3\equiv \lambda^2-x_1-x_2,\qquad y_3\equiv \lambda(x_1-x_3)-y_1\pmod{23}')],
  'Use the supplied inverse for division. The symbol λ denotes the slope.',
  'This sheet collects the steps used in class. Start with the exceptional cases so that every denominator in the remaining rows has an inverse.',0,src='MH4311 Lecture 17, slides 26–36')

a('A2 / Recognising curve names',[
    T(['Name','What it identifies','Example use'],[
       ['P-256','The standard prime curve also called secp256r1.','ECDH or ECDSA with separate keys.'],
       ['secp256k1','A different curve with different parameters.','A protocol that specifies this particular curve.'],
       ['X25519','A key agreement function based on Curve25519.','Ephemeral key agreement in a TLS 1.3 handshake.']],[170,369,317]),
    P('A protocol fixes the curve, encodings and validation rules. Choose a library interface that implements those rules.')],
  'A similar name or key length does not make parameters interchangeable.',
  'Use this page when students encounter several names in a library. The small teaching curve is separate from all three entries.',0,src='NIST SP 800-186  /  SEC 2, version 2  /  RFC 7748')

a('A3 / Signature sizes in bytes',[
    T(['Parameter set','NIST category','Public key','Signature'],[
       ['ML-DSA-44','2','1,312','2,420'],
       ['ML-DSA-65','3','1,952','3,309'],
       ['ML-DSA-87','5','2,592','4,627'],
       ['SLH-DSA-SHA2-128s','1','32','7,856'],
       ['SLH-DSA-SHA2-192s','3','48','16,224']],[310,196,174,176],hi=[(2,3),(5,3)]),
    P('The highlighted signatures are the two category 3 choices in the sensor exercise. Certificate and message formats add their own overhead.')],
  'The public key stays with the verifier. A signed update carries a signature.',
  'The table compares encoded sizes. It does not predict the run time or temporary memory consumption of a particular implementation.',0,src='NIST FIPS 204, table 2  /  NIST FIPS 205, table 2')

a('A4 / Two meanings of hybrid',[
    P('When you encounter the word hybrid, identify the two things the system combines.'),
    T(['Term','What the system combines','Example'],[
       ['Hybrid encryption','Public-key establishment of secret material and symmetric authenticated encryption of the payload.','A KEM, a key derivation function and an authenticated cipher protect a file.'],
       ['Hybrid key establishment','Two contributions to the secret used in the protocol’s key schedule.','The pilot combines X25519 and ML-KEM to establish secret material.']],[205,351,300]),
    P('In either case, identify how the parties authenticate the keys and the messages.')],
  'Specify both components and the purpose of the combination.',
  'Use the terms as a reading aid. For a real system, follow the complete supported protocol for the chosen combination.',0,src='RFC 9180, sections 1–5  /  NIST SP 800-227')
