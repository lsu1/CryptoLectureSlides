"""Lecture 11. The first two hours lead to the portal handshake and migration case."""
from deck_schema import slide, P, B, T, M, C, D, Note
from foundations import first, second
from teaching import TITLE

MODES=['Keys','Authority','DH','SSH','PKI','TLS 1.3','PQC']
slides=[slide(TITLE,kind='cover',section='LECTURE 11',minutes=1,
              notes='Alice has signed the LAB2 approval for report 074. Bob will collect it from a university portal. Ask who can see a connection key and whether the signature alone can establish that key.'),
        *first,slide('Break',kind='break'),*second,slide('Break',kind='break')]

section='TLS 1.3'
mode='TLS 1.3'
tls='RFC 8446, sections 2, 4, 5 and 7'
kem='NIST FIPS 203  /  SP 800-227'
def a(title,blocks,take,notes,m=2,kind='normal',src=''):
    slides.append(slide(title,blocks,section=section,mode=mode,take=take,notes=notes,
                        minutes=m,kind=kind,source=src))

a('05 / The first connection to the portal',[
    P('Bob opens https://lab.example to collect report 074.'),
    P('How does his browser check the server and obtain keys for this connection?')],
  'Follow one full, server-authenticated TLS 1.3 handshake.',
  'Return to the name on the certificate. This is a classroom domain. No live site or network access is required.',1,'divider')

a('What must happen before the download?',[
    P('Transport Layer Security (TLS) protects the connection between Bob’s browser and the portal. We follow a first visit, with no stored session or client certificate.'),
    T(['Question','Evidence or operation'],[
      ['Which service did Bob request?','The browser knows the expected name, lab.example.'],
      ['Who controls its certified key?','The server must demonstrate control during this handshake.'],
      ['Which keys protect the report?','Both endpoints derive fresh traffic keys for this connection.']],[345,511]),
    P('After the connection is ready, the portal still needs to decide whether Bob may download the report.')],
  'Server authentication and Bob’s permission to read a report are separate decisions.',
  'Ask which task belongs to the portal’s account system. This full handshake omits pre-shared keys, retries, early data and client authentication.',2,src=tls)

a('A certificate has a different job in TLS 1.3',[
    P('An RSA certificate can appear in either of these connections. The operation performed by the server depends on the protocol.'),
    T(['Operation','Historical TLS 1.2 RSA transport','TLS 1.3 example'],[
      ['Key establishment','The client encrypts a premaster secret under the server’s RSA key.','Both sides use fresh ephemeral key shares.'],
      ['Certificate key','The server decrypts the premaster secret.','The server signs a handshake transcript using RSA-PSS.'],
      ['Traffic protection','The endpoints derive symmetric keys.','The endpoints derive symmetric keys.']],[187,330,339])],
  'TLS 1.3 removed static RSA key transport. RSA signatures remain an option.',
  'Keep this comparison to one case. TLS 1.2 also supported ephemeral DH. The historical column does not describe every TLS 1.2 deployment.',2,src='RFC 5246, section 7.4  /  RFC 8446, sections 1.2 and 4.4')

a('The first two messages carry key shares',[
    D('exchange',left='Browser',right='Portal',messages=[
      ('right','ClientHello   •   supported groups, key share and other offers'),
      ('left','ServerHello   •   selected version, suite and key share')]),
    P('In this example both sides agree on X25519, a widely used elliptic-curve key agreement function. Each side keeps its own fresh private value.'),
    P('Each endpoint combines its private value with the other endpoint’s share. The resulting secret feeds the TLS key schedule.')],
  'The public shares cross the network. The shared secret stays at the endpoints.',
  'Use the two columns from the earlier DH exercise. X25519 has a different arithmetic interface. Lecture 12 will explain the shared-point idea using a small teaching curve.',2,src=tls)

a('What does the cipher suite tell Bob?',[
    C('NEGOTIATED EXAMPLE','TLS_AES_128_GCM_SHA256',23),
    T(['Part','Meaning in TLS 1.3'],[
       ['AES_128_GCM','Authenticated encryption with a 128-bit AES key protects records.'],
       ['SHA256','SHA-256 supports the transcript hash and the key schedule.']],[221,635]),
    P('The key exchange group and signature scheme are separate choices. Here they are X25519 and RSA-PSS with SHA-256.')],
  'The suite name alone cannot identify the key exchange group or the server signature.',
  'Point to each word in the name. Ask where the RSA choice appears. The separate signature algorithm negotiation permits different authentication keys with this same suite.',2,src='RFC 8446, sections 4.1, 4.2 and B.4')

a('The server proves control of its key',[
    P('After ServerHello, both peers can derive handshake keys. The server sends these encrypted handshake messages in order.'),
    T(['Message','What the browser learns or checks'],[
      ['EncryptedExtensions','Other negotiated settings for the connection.'],
      ['Certificate','The browser builds a path from the server certificate through any intermediates to a local trust anchor.'],
      ['CertificateVerify','A signature over a context string and the transcript hash proves control of the certified private key.'],
      ['Finished','A keyed check over the transcript confirms possession of the handshake secret.']],[236,620],hi=[(3,0),(4,0)])],
  'The certificate supplies the public key. CertificateVerify connects that key to this handshake.',
  'Refer to the certificate exercise. The transcript includes the earlier key shares. The context string distinguishes the server proof from other uses of a signing key.',3,src='RFC 8446, sections 4.3 and 4.4')

a('Why check both messages?',[
    P('The handshake transcript is the ordered sequence of handshake messages so far. Both sides hash the agreed bytes as the exchange proceeds.'),
    T(['','CertificateVerify','Server Finished'],[
       ['Key used','Server’s long-term signing key','A finished key derived for this handshake'],
       ['Operation','Digital signature','HMAC over the transcript hash'],
       ['Question','Does the server control the certified signing key?','Did this peer derive the expected handshake secret?']],[168,336,352]),
    P('The Finished transcript also covers CertificateVerify. A failure terminates the handshake.')],
  'The browser needs the certificate path, the signature check and the Finished check.',
  'Have students name the two primitives from Lectures 07 and 10. CertificateVerify signs a structured input including the transcript hash. Finished uses a different key in each direction.',2.5,src='RFC 8446, sections 4.4.3–4.4.4')

a('The browser completes the handshake',[
    D('exchange',left='Browser',right='Portal',messages=[
      ('right','ClientHello with key share'),
      ('left','ServerHello with key share'),
      ('left','EncryptedExtensions, Certificate, CertificateVerify, Finished'),
      ('right','Client Finished')]),
    P('Bob’s browser completes its checks and sends Finished. It can now request report 074 over the protected connection.')],
  'Without a client certificate, the browser’s Finished does not identify Bob by name.',
  'Read the flight in the third row as four encrypted messages, not one packet. This is one possible full exchange. The portal may send application data after its own Finished.',2,src='RFC 8446, section 2  /  RFC 8448, section 3')

a('Two directions need separate traffic keys',[
    D('keys'),
    P('TLS uses a key derivation function based on HMAC, called HKDF. It combines secret material with labels and transcript hashes to derive the keys for different stages.'),
    P('Bob’s sending key is the server’s receiving key. A separate key protects the response from the server.')],
  'Handshake keys and application keys serve different stages of the connection.',
  'This is a role diagram. The full TLS 1.3 schedule has multiple secrets. Show the two outputs as the two application directions and explain that the protocol derives an IV as well.',2.5,src='RFC 8446, sections 7.1–7.3')

a('Which object does each check protect?',[
    P('Bob downloads the PDF and the signed LAB2 approval. After the connection closes, he shares both with Carol, an authorised reviewer.'),
    T(['What is checked?','Who checks it?','What does it establish?'],[
       ['TLS record tag','Bob’s browser','The record verifies under the connection’s receiving key.'],
       ['Approval signature','Carol','The approval record verifies under Alice’s authenticated public key.'],
       ['Digest inside the approval','Carol','The received PDF matches the bytes named by the signed digest.']],[222,191,443]),
    P('Carol also checks whether Alice could approve this report under lab policy.')],
  'A stored approval can remain verifiable after the connection closes.',
  'Return to the LAB2 extension in Lecture 10. A signed report identifier alone does not cover a separate file unless the format binds that file.',2)

a('What does forward secrecy cover?',[
    P('The portal uses a new ephemeral key pair for each full handshake. It erases temporary private values and retired traffic secrets.'),
    T(['Time','Event','Consequence'],[
       ['Today','Bob downloads report 074.','The session uses fresh key shares.'],
       ['After the session','The endpoints erase old secrets.','The portal keeps its long-term signing key.'],
       ['Later','The portal’s long-term signing key is disclosed.','That key alone does not reveal the earlier traffic keys.']],[174,293,389])],
  'This guarantee assumes the key agreement remains secure and the endpoints erased the old secrets.',
  'Distinguish a later disclosure of the signing key from disclosure of a live session secret. A copy of the report already stored on a laptop has its own protection requirements.',2,src='RFC 8446, Appendix E.1')

a('Exercise 4 / Read the connection log',[
    C('SIMPLIFIED TEACHING LOG','Host                 lab.example\nTLS version          1.3\nCipher suite         TLS_AES_128_GCM_SHA256\nKey share group      X25519\nCertificateVerify    RSA-PSS / SHA-256\nClient certificate   absent',17),
    P('Which line names the agreement method? Which names the server’s signature? What protects the report in transit?'),
    P('If both Finished checks pass, can the portal record Bob as the authenticated account holder on that evidence alone?')],
  'Pairs · 4 minutes. Assign an operation to each line and justify the account decision.',
  'Ask one student to explain the client side and one the server side. Do not infer a named user from possession of a connection secret.',4)

a('Solution 4 / Read each choice separately',[
    T(['Evidence','Interpretation'],[
       ['Key share group','X25519 establishes a shared secret.'],
       ['CertificateVerify','The portal proves possession of its signing key using RSA-PSS.'],
       ['Cipher suite','AES-128-GCM protects records. SHA-256 supports the transcript hash and HKDF.'],
       ['Client Finished','The peer knows the handshake secrets. The portal still needs a user authentication step for Bob.']],[240,616]),
    P('An authenticated account session and the lab’s access policy determine whether Bob may open the report.')],
  'A browser can finish a valid server-authenticated handshake before the user signs in.',
  'Ask the class where a passkey or user login could enter the story. These are application choices beyond the example handshake.',3)

# Second half of the last teaching hour.
section='POST-QUANTUM TRANSITION'
mode='PQC'
a('06 / A report that must stay private',[
    P('The lab must keep patient information in report 074 confidential for twenty years.'),
    P('What should the university change first if it needs to update the way it establishes session keys?')],
  'The protection period of the data can outlast the service that delivered it.',
  'Treat the retention period as a fictional classroom assumption. No date for a future quantum computer is needed.',1,'divider')

a('Why plan for a change now?',[
    P('Someone could retain encrypted traffic today and try to read it years later. This concern is often called “harvest now, decrypt later”.'),
    T(['What the lab knows','What it can decide now'],[
       ['Patient records need twenty years of confidentiality.','Include systems carrying those records in the first migration review.'],
       ['Replacing embedded devices takes several years.','Check update support before purchasing the next batch.'],
       ['The date of a capable quantum computer is uncertain.','Plan around data lifetimes and upgrade time.']],[420,436])],
  'Upgrading a service protects future connections. Earlier recordings remain a separate concern.',
  'Ask students to distinguish encryption of the transport from encryption of a database backup. Data at rest and in transit have separate lifetimes and controls.',2,src='NIST IR 8547, initial public draft  /  Migration to post-quantum cryptography')

a('What changes in a post-quantum system?',[
    P('Post-quantum cryptography (PQC) runs on ordinary computers. Its aim is to protect data and signatures in a world that includes large quantum computers.'),
    T(['Function','Today’s example','Post-quantum direction'],[
       ['Shared secret','X25519','ML-KEM or a protocol-defined hybrid exchange'],
       ['Authentication','RSA-PSS or ECDSA','ML-DSA or SLH-DSA, with appropriate key credentials'],
       ['Record protection','AES-GCM','Retain suitable symmetric algorithms under an updated profile']],[203,234,419])],
  'A key agreement upgrade and a signature upgrade solve different problems.',
  'Mention the names as context only. Shor motivates transition planning for conventional public-key systems. Grover concerns generic search and has different implications for symmetric choices. No quantum circuit or complexity calculation is needed.',2,src='NIST FIPS 203, 204 and 205')

a('What forward secrecy leaves open',[
    P('In the earlier example, the server’s signing key becomes known later. Now the lab is planning for a change in the security assumptions behind the key exchange itself.'),
    T(['Question','What the lab should consider'],[
       ['Would disclosure of a signing key alone reveal old traffic keys?','Ephemeral agreement with proper erasure is designed to protect against that event.'],
       ['Will the agreement method provide the protection needed for the next twenty years?','Review the method and the retention period. Forward secrecy alone cannot answer that question.']],[390,466])],
  'A long confidentiality requirement can justify changing how new sessions agree on a secret.',
  'Have the class state which assumption changed between the two rows. Keep the discussion on planning and avoid predictions of a specific arrival date.',2)

a('An encryption scheme and a KEM',[
    P('Recall the key encapsulation mechanism (KEM) in Lecture 09. The sender and receiver obtain matching secret bytes.'),
    T(['Operation','Sender supplies','Sender obtains'],[
       ['RSA-OAEP encryption','Recipient’s public key and selected message bytes','A ciphertext for those bytes'],
       ['KEM encapsulation','Recipient’s encapsulation key','A fresh shared secret and a ciphertext to send']],[230,310,316]),
    P('A protocol uses the shared secret and session context to derive keys for application data.')],
  'Encapsulation generates the shared secret. The report itself is a separate input to authenticated encryption.',
  'Ask Bob to identify the output that has to travel. Fresh randomness for encapsulation is handled by the library.',2,src=kem)

a('ML-KEM exchanges one public ciphertext',[
    D('exchange',left='Client',right='Server',messages=[
      ('right','Client’s public encapsulation key'),
      ('left','KEM ciphertext from the server')]),
    P('The client first generates a key pair. The server encapsulates to the public key and retains its copy of the shared secret.'),
    P('The client decapsulates the ciphertext with its private key. For an honest exchange the two secrets agree except with negligible probability.')],
  'The protocol must authenticate the exchange. The two arrows alone give no identity assurance.',
  'Use the client as key owner in this example. Other applications can assign the roles differently. The private key and both local copies of the secret stay off the wire.',2,src=kem)

a('What crosses the network?',[
    P('Consider ML-KEM-768 with a fresh encapsulation key. The sizes below count the raw fields for one exchange.'),
    D('bars',items=[('Encapsulation key',1184),('Ciphertext',1088),('Shared secret',32)],unit='bytes'),
    P('The first two fields travel in opposite directions. The 32-byte shared secret stays local. The total sent is 1,184 + 1,088 = 2,272 bytes.')],
  'This count excludes protocol framing, certificates and signatures.',
  'The suffix 768 identifies a parameter set. It does not describe the length of the shared secret. Have students identify which two bars to add.',2,src='NIST FIPS 203, table 3')

a('An ML-KEM exchange in the library',[
    C('PYTHON   /   CRYPTOGRAPHY 50','from cryptography.hazmat.primitives.asymmetric import mlkem\n\nclient = mlkem.MLKEM768PrivateKey.generate()\npublic_key = client.public_key()\nserver_secret, ciphertext = public_key.encapsulate()\nclient_secret = client.decapsulate(ciphertext)',17),
    P('The two roles run in one process for this demonstration. Only the public key and ciphertext would be exchanged.')],
  'Predict which two byte strings should agree before running the demonstration.',
  'Run python examples.py --demo locally. This is the cryptography Python API return order. Use the next slide as the offline transcript. Do not print the shared secret itself.',2,src='Python cryptography 50  /  ML-KEM-768')

a('The two endpoints compare their results',[
    C('OFFLINE DEMONSTRATION   /   PUBLIC SIZES AND TEST RESULT','Encapsulation key        1,184 bytes\nCiphertext               1,088 bytes\nTotal public fields      2,272 bytes\nLocal secret length         32 bytes\nShared secrets agree       Yes',18),
    P('Each run uses new key material. The field sizes stay fixed for this parameter set. In a real connection, each endpoint uses its own secret as input to a key schedule.')],
  'Checking equality in a test program confirms agreement. The connection still needs peer authentication.',
  'A classroom program can see both results. Network peers use the protocol’s key confirmation mechanism. They never send the two secrets to each other for comparison.',2,src=kem)

a('Two meanings of hybrid',[
    T(['Term','What the protocol combines','Example'],[
       ['Hybrid encryption','A public-key mechanism and a symmetric cipher for the data','A KEM supplies secret material. AES-GCM encrypts the report.'],
       ['Hybrid key establishment','Two key establishment mechanisms','A specified exchange uses X25519 and ML-KEM together.']],[212,310,334]),
    P('A protocol profile specifies the encodings, how to combine the contributions, how to bind them to the session and how to authenticate the exchange.')],
  'A connection can use both ideas at once.',
  'Ask where the file enters each row. Use a reviewed protocol profile for hybrid key establishment. The diagram in the next example is conceptual, not an implementation recipe.',2,src='NIST SP 800-227  /  KEM applications and combinations')

a('What stays in the portal handshake?',[
    D('flow',items=[('Agreed inputs','Key exchange'),('Key schedule','Session context'),('Traffic keys','Each direction'),('Record layer','Protect bytes')]),
    P('A hybrid agreement changes the inputs to the key schedule. The server still presents its credentials and proves control of its signing key.'),
    P('If the server continues to use RSA-PSS, its handshake authentication is still classical. The lab must plan that transition separately.')],
  'Mark key establishment and authentication as separate entries in the migration inventory.',
  'Return to the connection log and have students point to the lines that could change. The cipher suite alone cannot describe the transition.',2)

a('Exercise 5 / Which service moves first?',[
    P('The university can pilot a new key exchange on one service this term. Assume comparable cost and readiness. Prioritise long-term confidentiality of traffic sent from now on.'),
    T(['Service','Data sent','Required confidentiality'],[
      ['Timetable','Public class times','Public immediately'],
      ['Admissions','Interview allocations','Six weeks'],
      ['Medical lab','Patient-linked reports','Twenty years']],[211,350,295]),
    P('Choose a service. Explain how the upgrade affects future sessions and traffic already recorded. Name one authentication task that remains.')],
  'Pairs · 4 minutes. Give the migration decision and one limit of that decision.',
  'Invite a pair to challenge the choice if deployment cost changes. Keep the first vote tied to the stated assumptions. This connects to project C1 without solving its full scenario.',4)

a('Solution 5 / Protect the longest-lived data',[
    T(['Decision','Reason'],[
       ['Pilot the medical lab first.','New patient records require confidentiality for far longer than the other data.'],
       ['Prioritise new connections.','The upgraded exchange can protect sessions established after deployment.'],
       ['Record the remaining exposure.','Previously collected traffic used the old handshake. A new key exchange cannot change that history.'],
       ['Review authentication separately.','Check server signing keys, certificates, trust anchors and client support.']],[300,556])],
  'When cost and readiness are equal, the data lifetime gives a clear ordering here.',
  'The conclusion is conditional. Operational priorities can change if another endpoint is much harder to upgrade. Preview Lecture 12’s signing and device examples.',2)

QUIZ=[
 ('Who chooses the session key in the authority model?','The trusted authority generates it and protects a copy for each peer.'),
 ('What does a DH share contribute?','Each endpoint uses its own private value and the peer share to obtain the same secret. The protocol must authenticate the exchange.'),
 ('What does the browser check about the portal name?','The expected DNS name must match a permitted subject alternative name in a valid certificate path.'),
 ('Why are CertificateVerify and Finished both present?','The first proves control of a certified signing key. The second checks the transcript with a key derived from handshake secrets.'),
 ('Which ML-KEM result may cross the network?','Encapsulation returns a public ciphertext and a secret. Send the ciphertext and keep the secret local. The public encapsulation key also travels in this example.')]
section='REVIEW'
a('Five questions before we finish',[
    T(['','Question'],[[str(j),q] for j,(q,_) in enumerate(QUIZ,1)],[60,796]),
    P('Next time, we will work with curve points and decide how the university can update both key establishment and signatures.')],
  'Answer individually, then compare your reasoning with a partner.',
  'Give the class a minute to write. Ask for one sentence per question. The instructor guide includes the answer key.',3)

section='APPENDIX'
mode=''
a('A1 / A ticket has a limited lifetime',[
    P('In the simplified Kerberos example, a ticket and an authenticator carry different evidence.'),
    T(['Object','Who uses it?','Purpose'],[
       ['Service ticket','The service opens a protected ticket issued by the authority.','Obtain the session key, intended client and validity period.'],
       ['Authenticator','The client creates a fresh protected authenticator using that session key.','Show current possession, subject to freshness and replay checks.'],
       ['Mutual authentication','The service returns protected evidence tied to the request.','Let the client confirm the service also holds the key.']],[193,338,325])],
  'Reference only. Real deployments follow the exact message formats and checks in RFC 4120.',
  'The diagram in class abstracts the distinct ticket-granting and service exchanges. Do not assess individual Kerberos fields.',0,src='RFC 4120, sections 1 and 3')

a('A2 / What a certificate path establishes',[
    T(['Checkpoint','Question for the relying application'],[
      ['Local trust','Does the chain lead to a trust anchor configured for this use?'],
      ['Path constraints','Do the signatures, CA permissions, path lengths and critical extensions satisfy the rules?'],
      ['Time and status','Is the path valid at the relevant time under the applicable revocation policy?'],
      ['Service identity','Does the expected host match a permitted DNS name in the subject alternative name extension?'],
      ['Live evidence','Does the server prove control of the corresponding private key in the handshake?']],[222,634])],
  'The final row belongs to the live handshake. It uses the public key accepted by the earlier checks.',
  'Use these as conceptual checkpoints. A maintained TLS implementation performs the detailed checks.',0,src='RFC 5280, section 6  /  RFC 9525  /  RFC 8446, section 4.4')

a('A3 / Reading an older TLS suite name',[
    C('TLS 1.2 EXAMPLE','TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256',18),
    P('ECDHE indicates ephemeral elliptic-curve key agreement. RSA identifies the server signature family. AES-128-GCM protects records. SHA-256 supplies the hash for the pseudorandom function.'),
    C('TLS 1.3 EXAMPLE','TLS_AES_128_GCM_SHA256',18),
    P('The second name specifies record protection and a hash for the transcript and HKDF. Group and signature choices appear elsewhere.')],
  'Read the protocol version before interpreting a cipher suite.',
  'This TLS 1.2 example uses ephemeral agreement, in contrast with the historical RSA transport example.',0,src='RFC 5289, section 3  /  RFC 8446, Appendix B.4')

a('A4 / ML-KEM sizes in bytes',[
    P('The column labelled total counts one encapsulation key followed by one ciphertext. It excludes all other messages.'),
    T(['Set','Public key','Ciphertext','Total sent','Local secret'],[
        ['ML-KEM-512','800','768','1,568','32'],
        ['ML-KEM-768','1,184','1,088','2,272','32'],
        ['ML-KEM-1024','1,568','1,568','3,136','32']],[211,162,162,155,166],hi=[(2,3)]),
    P('The public key may already be available in other protocols. A network measurement must also account for framing and authentication.')],
  'Name the parameter set and the fields included whenever reporting a size.',
  'Use this as a reading aid for the worked demonstration. The totals are simple sums of the two public fields.',0,src='NIST FIPS 203, table 3')
