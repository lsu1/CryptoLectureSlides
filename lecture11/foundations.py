"""Lecture 11, hours one and two. Pacing excludes the cover and both breaks."""
from deck_schema import slide, P, T, B, C, M, D

first, second = [], []


def add(title, blocks, take, notes, minutes=2, *, source='', kind='normal'):
    unit.append(slide(title, blocks, section=section, mode=mode, take=take,
                      notes=notes, minutes=minutes, kind=kind, source=source))


# 18:30–18:45, including the 1-minute cover in content.py.
unit, section, mode = first, 'KEY ESTABLISHMENT', 'Keys'

add('How does Alice open the lab portal?', [
    P('Alice signs the LAB2 approval for report 074. It includes the PDF’s SHA-256 digest. She uploads both files to lab.example for Bob.'),
    D('flow', items=[('Alice', 'PDF and approval'), ('lab.example', 'University portal'), ('Bob', 'Report recipient')]),
    P('Alice’s browser has never contacted this portal. Before sending the report, it needs traffic keys and evidence of which server it is talking to.')],
    'Whose key signed the approval? Whose identity must the browser check?',
    'Recall the signed approval from Lecture 10. The report signature can link the approval to Alice’s key. The first network connection is between Alice and the portal. Bob will use another connection.', 2)

add('Three questions for the evening', [
    T(['Time', 'Question', 'Class activity'], [
        ['18:30–19:30','Where does the session key come from?', 'Count keys for a lab, then complete a Diffie–Hellman exchange.'],
        ['19:30–19:45','Break',''],
        ['19:45–20:45','Whose key is it?', 'Check an SSH host key and decide which certificates fit the portal.'],
        ['20:45–21:00','Break',''],
        ['21:00–22:00','What protects this connection?', 'Trace a TLS 1.3 handshake and plan for long-term confidentiality.']], [159,297,400])],
    'Follow the browser’s decisions during Alice’s upload and Bob’s download.',
    'Ask students to keep two columns for the evening. One records the secret established for a session. The other records the evidence connecting a key to a named peer.', 1)

add('Key generation and key establishment', [
    P('In Lecture 10 a device generated a secret locally. A connection gives us a second problem. How do both ends obtain matching keys?'),
    T(['Operation','What happens at the endpoints'],[
        ['Key generation','A device uses its cryptographic library to create key material.'],
        ['Key distribution','A trusted party creates a session key and delivers a protected copy to each endpoint.'],
        ['Key agreement','Both endpoints contribute to a common secret. Each can derive the required keys locally.']], [229,627]),
    P('A session is one run of the protocol. A long-term key can help establish many sessions.')],
    'Key establishment covers both distribution and agreement.',
    'Ask where an AES key from Lecture 10 would exist immediately after generation. Then recall how the RSA-OAEP example in Lecture 08 transported a key chosen by one endpoint.', 2.5)

add('What do the two sides already share?', [
    T(['Starting point', 'What the lab arranges first', 'What happens for a session'], [
        ['Pairwise secret', 'Install the same secret on a particular pair of devices.', 'A pre-shared-key protocol can derive fresh traffic keys.'],
        ['Trusted authority', 'Each device has its own protected relationship with the authority.', 'The authority distributes a fresh session key.'],
        ['Public keys', 'The client has a way to authenticate the server’s public key.', 'The parties can authenticate a fresh key agreement.']], [181,335,340]),
    P('A public key can travel openly. The client still needs a reason to trust the name attached to it.')],
    'Choose a starting point that the lab can provision and maintain.',
    'Ask what the lab would have to install before the first day of use. A protocol can combine approaches, as a connection using a pre-shared key and ephemeral agreement does.', 2)

add('Counting pairwise secrets', [
    P('Four devices A, B, C and D must communicate directly. The lab gives each unordered pair one independent secret.'),
    T(['Starting device','Pairs still to count','New secrets'], [
        ['A','AB, AC, AD','3'],['B','BC, BD','2'],['C','CD','1'],['D','All its pairs already appear above.','0']], [201,451,204]),
    P('The lab manages six distinct secrets. Device A stores three of them.')],
    'AB and BA refer to the same shared secret in this model.',
    'Use the six edges of a four-vertex graph. Point out the difference between the number of distinct secrets and the number of stored copies.', 1.5)

add('Exercise 1 / A new sensor joins the lab', [
    P('Each of 12 sensors needs a separate shared secret with every other sensor. The lab then adds a thirteenth sensor. Existing pairs keep their secrets.'),
    T(['Question','Your result'],[
        ['How many distinct secrets does the lab manage initially?','?'],
        ['How many new secrets must the lab install?','?'],
        ['How many distinct secrets does it manage afterwards?','?']], [660,196]),
    P('Hint. Count the partners of each device. Each pair appears twice in that count.')],
    'Pairs · 3 minutes. One partner counts the original pairs. The other counts the new pairs.',
    'Ask each pair to distinguish new secrets from new copies. If a group starts by drawing twelve devices, encourage them to generalise from the four-device example.', 3)

add('Solution 1 / Each new link needs a key', [
    M(r'\text{Distinct secrets for 12 sensors}=\frac{12\cdot11}{2}=66'),
    T(['Change','How to count','Result'],[
        ['Add sensor 13','One link to each existing sensor','12 new secrets'],
        ['New total','66 existing pairs plus 12 new pairs','78 secrets'],
        ['Independent check','13 devices with 12 partners each, divided by 2','78 secrets']], [210,439,207],hi=[(2,2)]),
    P('After enrolment, every sensor stores 12 shared secrets. The two ends of each link store matching copies.')],
    'The lab could instead give each sensor a single long-term relationship with an authority.',
    'Ask what happens when the next sensor joins. It needs 13 new pairwise secrets. Use that maintenance cost to motivate a central distribution service.', 2)


# 18:45–19:05.
section, mode = 'KEY DISTRIBUTION', 'Authority'

add('01 / A trusted key distributor', [
    P('Suppose the lab already has a service that every device trusts.'),
    P('How can that service give two devices the same session key?'),
    P('How can each device tell which request the reply belongs to?')],
    'The distributor will know the session key it creates.',
    'Switch from counting pairwise secrets to following a single request. In this example Alice and Bob are the two endpoints.', .5, kind='divider')

add('What the authority knows', [
    P('Alice and Bob each share their own long-term secret material with the trusted authority. They have no pairwise secret yet.'),
    D('flow',items=[('Request', 'Alice and Bob'), ('Authority','Chooses K'), ('Distribution','Two copies'), ('Each endpoint','Checks its copy')]),
    P('The authority prepares a separate protected copy of the same fresh session key K for each party. It must be available when they request a key.')],
    'Each endpoint needs one long-term relationship. The authority becomes responsible for every request.',
    'Follow the stages from request to local acceptance. Ask which party needs access to the long-term keys of all users. A relationship may include separate keys for encryption and authentication.', 2)

section = 'KERBEROS'
add('Kerberos on a university network', [
    P('A student signs in once and then opens the university file service. A key distribution centre (KDC) can issue tickets for several services.'),
    T(['Exchange','What the student’s device obtains or presents'],[
        ['1. Initial sign-in','It obtains a ticket-granting ticket and a key for talking to the ticket-granting service.'],
        ['2. Service request','It presents that ticket and obtains a service ticket and a client–service session key.'],
        ['3. Service access','It sends the service ticket and a fresh authenticator to the file service.']], [240,616])],
    'Kerberos is a background example. Its protocol details are outside the exam.',
    'The authentication service and ticket-granting service are logical parts of the KDC. Distinguish the two tickets by their intended recipients. Students can follow this example without memorising message names.', 2,
    source='Kerberos V5, RFC 4120, sections 1.1 and 3')

add('What travels with the service ticket?', [
    P('The student’s device has obtained a ticket for the file service. The ticket carries the session key and the client identity under protection for that service.'),
    D('exchange', left='Student’s device', right='File service', messages=[
        ('right','Service ticket and fresh authenticator'),
        ('left','Protected reply if mutual authentication is requested')]),
    P('The file service opens the ticket, obtains the session key and checks the authenticator made with that key. It also checks the client identity and times.')],
    'The client can present the protected ticket without knowing the service’s long-term key.',
    'Use a ticket valid for one hour and an authenticator created just now. The protocol uses integrity protection and separates the cryptographic uses of requests and replies.', 2.5,
    source='Kerberos V5, RFC 4120, sections 3.2.2–3.2.5')

add('Two different time checks', [
    T(['Evidence','Question for the file service','Illustration'],[
        ['Ticket lifetime','Is the ticket valid at the current time?','Valid from 09:00 to 10:00.'],
        ['Authenticator time','Is the client’s clock close enough to the service clock?','A request arrives at 09:15 with a recent timestamp.'],
        ['Replay cache','Has the service already accepted this authenticator?','A duplicate arrives a second later. The service rejects it.']], [198,352,306]),
    P('The replay cache records recent authenticators during the period when their timestamps could still pass the time check.')],
    'A recent timestamp alone cannot tell the service whether it has seen the same request before.',
    'This optional Kerberos example is conceptual. The cache identifies a previously accepted authenticator, not every request with the same clock time. Move on once students can distinguish lifetime from freshness.', 1.5,
    source='Kerberos V5, RFC 4120, section 3.2.3')

section = 'KEY DISTRIBUTION'
BR = 'Bellare and Rogaway, Provably Secure Session Key Distribution, 1995, section 5. Simplified teaching model.'

add('Bellare–Rogaway key distribution', [
    P('Alice and Bob ask a trusted authority to distribute a new session key. In this teaching model each party has two independent long-term keys with the authority.'),
    T(['Link','Encryption key','Authentication key'],[
        ['Alice and authority','Encrypts Alice’s copy of K.','Computes a MAC for Alice’s reply.'],
        ['Bob and authority','Encrypts Bob’s copy of K.','Computes a MAC for Bob’s reply.']], [219,305,332]),
    P('A message authentication code (MAC) protects the reply fields. Each side checks the tag before using the key.')],
    'Alice and Bob can verify their own replies with the secrets they already hold.',
    'Draw three columns for Alice, Bob and the authority. Keep the long-term keys in place. Write a new K for this particular session in a different colour.', 2, source=BR)

add('A request with two fresh labels', [
    P('Alice chooses a fresh random nonce for this request. Bob adds an independently chosen nonce before forwarding the request to the authority.'),
    C('ILLUSTRATIVE TRACE  /  NONCES SHOWN AS SHORT LABELS',
      'Alice → Bob         Alice, Bob, A17\nBob → Authority     Alice, Bob, A17, B42',18),
    P('Alice remembers A17 and the intended peer Bob. Bob remembers B42 and the intended peer Alice. The authority generates a fresh random session key K.')],
    'The nonces identify outstanding requests. The authority generates K independently.',
    'Treat A17 and B42 as short labels for long, fresh random values. Ask each side of the room which value it remembers. Remind students that real protocol fields have precise encodings.', 2.5, source=BR)

add('One session key, two protected replies', [
    P('The authority encrypts K separately for Alice and Bob. Call the two ciphertexts C(A) and C(B). Each tag uses the MAC key for its own recipient.'),
    T(['Recipient','MAC input, in order','Authority sends'],[
        ['Alice','Alice, Bob, A17, C(A)','C(A) and Alice’s tag'],
        ['Bob','Alice, Bob, B42, C(B)','C(B) and Bob’s tag']], [161,390,305]),
    P('Each MAC covers both identities, the recipient’s nonce and the corresponding ciphertext. An agreed encoding marks the boundaries between fields.')],
    'Both replies carry the same K under different long-term encryption keys.',
    'The notation C(A) here means Alice’s ciphertext. Read the tag inputs aloud in their given order. The endpoints reconstruct the first three fields using their local state.', 3, source=BR)

add('Which reply can Alice accept?', [
    P('Alice is waiting for Bob’s session under A17. The example uses a valid tag for the current request.'),
    D('flow',items=[('Recall','Alice, Bob, A17'), ('Verify tag','Include C(A)'), ('Decrypt C(A)','Recover K'), ('Complete','Close request')]),
    P('Alice checks the tag against her stored identities and nonce together with the received ciphertext. If verification fails, she discards the reply. Bob follows the same steps with B42 and C(B).')],
    'Each endpoint verifies a reply against its own pending request.',
    'Ask whether Alice should accept a reply when there is no pending request. She should stop. Then have students follow Bob’s side using his authentication key, his ciphertext and his nonce.', 2.5, source=BR)

add('Has Bob received his key yet?', [
    P('The authority sends both replies. Alice accepts hers at 09:15. Bob’s device is offline until 09:20.'),
    T(['What Alice knows at 09:15','What she still needs to learn'],[
        ['She has verified the authority’s reply for this request and recovered K.', 'Whether Bob has accepted his reply and can use the matching key.']], [416,440]),
    P('A protocol that requires explicit key confirmation needs evidence from the peer. Later we will see how TLS uses its Finished messages.')],
    'Delivery from the authority and confirmation from the peer are separate events.',
    'Have the group explain why Alice’s local success can precede Bob’s. The simplified distribution exchange ends here. Its replies do not include a peer confirmation message.', 1.5, source=BR)


# 19:05–19:30.
section, mode = 'DIFFIE–HELLMAN', 'DH'

add('02 / Agreement between two endpoints', [
    P('Alice and Bob each choose a private value.'),
    P('What can each send publicly so that both can compute the same secret?')],
    'Recall the matching powers in Lecture 09. This time both sides contribute a fresh value.',
    'Use the equality of powers from ElGamal encryption as a starting point. In this session the two parties are online together.', .5, kind='divider')

add('The public parameters', [
    P('Our hand calculation uses the small group from Lecture 09. The numbers are for practice. Real software uses a standard group and a supported cryptographic library.'),
    T(['Symbol','Value','Meaning in the example'],[
        ['p','23','Reduce every product of group elements modulo 23.'],
        ['g','2','The generator is the base for each public share.'],
        ['q','11','The generator has order 11. Choose each private exponent independently from 1 through 10.']], [128,122,606]),
    P('The group parameters are public. Each private exponent belongs to one endpoint for this exchange.')],
    'The group tells both parties how to compute and validate their public shares.',
    'There is no need to find a generator. Supply all three parameters. Remind the class that the full group modulo 23 has 22 elements and we are using the 11-element subgroup.', 2.5,
    source='NIST SP 800-56A Rev. 3. RFC 7919 describes named finite-field groups for TLS.')

add('What crosses the network?', [
    P('Alice chooses a fresh secret exponent a. Bob chooses a fresh secret exponent b. Each computes one public share.'),
    D('exchange', left='Alice',right='Bob',messages=[('right','Alice’s public share X'),('left','Bob’s public share Y')]),
    M(r'X=g^a\bmod p,\qquad Y=g^b\bmod p')],
    'The private exponents stay on their own devices.',
    'Stage the exchange with two pieces of paper. Write X and Y on the papers. The sender keeps the private exponent. A real protocol checks each received public share according to the chosen group.', 2.5)

add('Why the shared values agree', [
    P('Each party takes the received share and uses its own private exponent. Work modulo p throughout.'),
    M(r'\begin{aligned}\text{Alice}\quad S_A&=Y^a=(g^b)^a=g^{ba}\\[4pt]\text{Bob}\quad S_B&=X^b=(g^a)^b=g^{ab}\end{aligned}'),
    P('Ordinary multiplication gives the same exponent in either order. Both sides reach the same group element S.')],
    'Both parties can compute S locally using their own private input and the other party’s public share.',
    'Point to the swapped a and b. This is the only algebra the class needs here. Ask what has yet to be checked about the sender of each share.', 3)

add('A worked exchange modulo 23', [
    P('Use the generator 2. For this exchange Alice chooses 4 and Bob chooses 5. We show their private inputs side by side so we can check the arithmetic.'),
    T(['Party','Private input','Public share'],[
        ['Alice','a = 4','X = 2⁴ mod 23 = 16'],
        ['Bob','b = 5','Y = 2⁵ mod 23 = 32 mod 23 = 9']], [165,241,450]),
    D('exchange', left='Alice', right='Bob',messages=[('right','X = 16'),('left','Y = 9')])],
    'Alice now has 9 from Bob. Bob now has 16 from Alice.',
    'Do the reduction of 32 explicitly. Ask Alice’s side of the room to circle the number it just received. That is the base for the next operation.', 3)

add('Two short calculations give the same secret', [
    P('Reduce each square modulo 23 before the next multiplication.'),
    T(['Step','Alice starts from Y = 9','Bob starts from X = 16'],[
        ['Square once','9² = 81, remainder 12','16² = 256, remainder 3'],
        ['Square again','12² = 144, remainder 6','3² = 9, remainder 9'],
        ['Use the private exponent','The fourth power is 6.','Multiply once more for the fifth power. 9 × 16 = 144, remainder 6.']], [222,303,331],hi=[(3,1),(3,2)]),
    M(r'S_A=9^4\bmod23=6,\qquad S_B=16^5\bmod23=6')],
    'Only the public shares 16 and 9 travelled in this arithmetic example.',
    'The two squarings give the fourth power. Bob needs one extra multiplication by his original base 16. Keep the shared value 6 off the arrows.', 3)

add('Exercise 2 / Exchange public shares', [
    P('Start a separate classroom run with p = 23 and g = 2. Use the supplied inputs. Pass only your public share to your partner.'),
    T(['Step','Alice','Bob'],[
        ['Use this private input','a = 2','b = 5'],
        ['Compute your public share','X = 2² mod 23','Y = 2⁵ mod 23'],
        ['Use the share you received','S = Y² mod 23','S = X⁵ mod 23']], [335,258,263]),
    P('Compare the two final values. Which numbers went over the network? Which value should go into key derivation?')],
    'Pairs · 4 minutes. Keep the remainders small by reducing after each multiplication.',
    'Let one partner square the received base twice and then multiply once more. The other partner has time to label the public and private values. Fixed inputs are only for this exercise.', 4)

add('Solution 2 / Both sides obtain 12', [
    T(['Quantity','Alice','Bob'],[
        ['Private exponent','2','5'],
        ['Share sent','X = 4','Y = 9'],
        ['Share received','9','4'],
        ['Shared result','9² = 81, remainder 12','4⁵ = 1,024, remainder 12']], [195,321,340],hi=[(4,1),(4,2)]),
    P('For Bob, 4² gives 16. Squaring gives 256, with remainder 3 modulo 23. Multiply 3 by 4 to get 12.')],
    'The shares are 4 and 9. Each endpoint passes the shared value 12 into the agreed derivation procedure.',
    'Ask why Bob’s public value happens to be the same in the two examples. We stipulated the inputs for easy comparison. Production software draws fresh independent values for ephemeral agreement.', 3)

add('How the shared secret becomes traffic keys', [
    P('The protocol specifies how to encode the shared value and combine it with the session context in a key derivation function (KDF).'),
    D('flow',items=[('Shared value','Encoded S'),('KDF','Session context'),('Traffic keys','One per direction')]),
    P('Alice’s sending key must match Bob’s receiving key. The reverse direction uses its own key. The protocol also needs evidence that the public shares belong to the intended exchange.')],
    'After the break, how can Alice tell which server supplied the public share?',
    'Keep this diagram conceptual. TLS uses a staged key schedule with distinct labels and transcript hashes. The number 12 is a teaching result only. Ask which calculation so far checked a server name.', 3.5,
    source='RFC 5869, sections 2 and 3. RFC 8446, section 7.')


# 19:45–20:00.
unit, section, mode = second, 'PEER AUTHENTICATION', 'SSH'

add('03 / Who is on the other end?', [
    P('Alice knows how to agree on a secret. Now she wants to know which server took part.'),
    P('Bob’s first connection to a university computer illustrates the same question.')],
    'What would convince Bob that a particular server participated in this session?',
    'Start with the distinction between a record that can be checked later and a live conversation that needs evidence from this run.', .5, kind='divider')

add('A signed record and a live exchange', [
    P('Carol can verify last week’s approval of report 074 while Alice is offline. Can that signature tell Carol whether Alice is online today?'),
    T(['Evidence','What the verifier can check'],[
        ['Signed approval record','The signing key approved these particular bytes.'],
        ['Authenticated reply to a fresh challenge','The peer could use the required secret after seeing this challenge.'],
        ['Signature on a fresh protocol exchange','The signing key participated in an exchange containing these session values.']], [319,537])],
    'A verifier needs fresh evidence tied to this run of the protocol.',
    'Ask whether the old report signature changes when Carol opens it again. The verifier must already trust the identity associated with the key and know the protocol context.', 2)

add('A challenge for this session', [
    P('Bob’s client generates a fresh, unpredictable challenge. The service has a signing key whose public key Bob already trusts.'),
    D('exchange',left='Bob’s client',right='Service',messages=[
        ('right','Service name, fresh challenge and session details'),
        ('left','Signature over the agreed context and these values')]),
    P('The client verifies the signature against its own pending request. It accepts a matching response once, then closes that request.')],
    'The signed context identifies the protocol, the parties’ roles and the intended session.',
    'This is an illustration of freshness, not a protocol to deploy. Real protocols define a precise encoding of all authenticated fields. Ask which value changes every time Bob starts a session.', 2.5)

section = 'SECURE SHELL'
SSH = 'SSH transport, RFC 4251, section 4.1, and RFC 4253, sections 7–8.'
add('How SSH authenticates a host', [
    P('Bob uses Secure Shell (SSH) to log in to compute.example. His client and the server first negotiate algorithms and run a key exchange.'),
    D('exchange',left='SSH client',right='SSH server',messages=[
        ('right','Client key exchange contribution'),
        ('left','Server contribution, host public key and signature')]),
    P('Both sides compute an exchange hash. It covers the version strings, negotiation messages, host key, key exchange values and shared secret. The host signs this hash.')],
    'The client checks both the host key’s identity and the signature on this exchange.',
    'This is a simplified DH-style SSH exchange after negotiation. The shared secret enters the hash locally on each device. It is never sent as a field of the reply.', 2.5, source=SSH)

add('How Bob recognises a new host key', [
    P('The first time Bob connects, his SSH client displays a fingerprint, a short representation of the server’s public key.'),
    T(['Source of trust','What Bob or his client does'],[
        ['Managed device','Check the host key or host certificate against university trust settings installed in advance.'],
        ['First connection with a verified reference','Compare the full fingerprint with the one from the university’s authenticated support portal.'],
        ['Later connection','Check the presented host key against the saved entry for this host in known_hosts.']], [318,538])],
    'A fingerprint comparison needs a reference Bob trusts independently.',
    'Invite students to name a place from which IT could publish the fingerprint. A first-use prompt by itself provides no independent evidence of identity.', 2.5, source='RFC 4251, section 4.1. OpenSSH ssh(1), host key verification.')

add('A planned host key change', [
    P('The university replaces compute.example. Bob’s client reports that the host key differs from its saved entry. IT has scheduled maintenance for this morning.'),
    D('flow',items=[('Pause','Keep old record'),('Confirm','Ask trusted IT'),('Compare','Full fingerprint'),('Update','If confirmed')]),
    P('Bob checks the replacement key through a trusted channel. If the values disagree, he stops and contacts the administrator.')],
    'The maintenance notice explains the timing. Bob still needs the approved replacement fingerprint.',
    'Ask who is responsible for distributing the new key on a managed machine. The administrator may update the trust settings for all clients. Do not ask students to operate on a live host.', 2.5,
    source='OpenSSH ssh(1) and ssh_config(5), host key verification and StrictHostKeyChecking.')

add('Which party has authenticated?', [
    T(['Stage','Who checks whom?','What is checked?'],[
        ['Host authentication','Bob’s client checks the server.','Trusted host key and a signature over this exchange.'],
        ['User authentication','The server checks Bob’s account.','For public-key login, an authorised user key and a signature bound to the SSH session.'],
        ['Authorisation','The server applies local policy.','The account’s permission to run a job or read a file.']], [194,270,392]),
    P('Bob can log in successfully and still lack permission to read a particular research report.')],
    'The server’s host key and Bob’s user key belong to different owners.',
    'Ask which direction each signature travels. Connect this distinction to the portal, where a browser authenticates the server and a separate login establishes the user account.', 2.5,
    source='RFC 4253, sections 7–8. SSH authentication, RFC 4252, section 7.')


# 20:00–20:30.
section, mode = 'PUBLIC KEY INFRASTRUCTURE', 'PKI'
X509 = 'Internet X.509 Public Key Infrastructure, RFC 5280, sections 4 and 6.'
SAN = 'Service Identity in TLS, RFC 9525, sections 4–6.'
add('04 / Trust across many services', [
    P('Alice visits dozens of university services. Checking every fingerprint with IT would soon become impractical.'),
    P('How can Alice’s browser start with a small set of trusted keys and check new services as they appear?')],
    'Public key infrastructure (PKI) provides a way to manage these identity and key relationships.',
    'Ask students how many host keys they have personally checked for their web browser. Shift from Bob’s SSH client back to Alice’s browser.', .5, kind='divider')

add('A certificate links a name to a key', [
    P('A certificate authority (CA) checks information about an applicant and signs a certificate containing the approved names and public key.'),
    D('flow',items=[('Service','Supplies key'),('CA','Validates names'),('CA','Signs record'),('Browser','Checks record')]),
    P('For the university portal, Alice’s browser starts with the name lab.example. Its trust settings determine which authorities it can rely on.')],
    'The certificate is a signed statement. The browser decides whether to rely on it for this connection.',
    'Here CA denotes a certificate authority. Recall the certificate in Lecture 10 and identify the issuer, the subject and the relying party. The server keeps the private key.', 2.5, source=X509)

add('How a portal obtains a certificate', [
    T(['Step','Who acts?','What changes?'],[
        ['1','Portal operator','Generates a key pair in a protected environment and prepares a certificate request.'],
        ['2','Issuing CA','Checks control of the requested names and verifies the required evidence under its policy.'],
        ['3','Issuing CA','Signs the certificate containing the approved names, key, validity period and restrictions.'],
        ['4','Portal operator','Configures the server with its certificate and the needed intermediate certificates.']], [96,199,561]),
    P('The operator must also plan for renewal and replacement before expiry.')],
    'The issuer signs the certificate using its own CA key. The portal keeps its own private key.',
    'Name validation and proof of possession of a private key are different checks. For a typical signing request, a signature on the request demonstrates possession of the corresponding private key.', 2.5,
    source='RFC 2986, section 4. RFC 5280, section 4. RFC 8555, section 7.')

add('Reading an X.509 certificate', [
    P('These selected fields describe a fictional university certificate. The browser checks its signed contents using the issuer’s public key.'),
    T(['Field','Example','What it describes'],[
        ['Issuer','Issuing CA','Who signed the certificate.'],
        ['Serial number','0742','Which certificate this CA issued.'],
        ['Subject public key','RSA public key','The key for checking RSA-PSS signatures.'],
        ['Subject alternative name','DNS entry lab.example','A service name covered by the certificate.'],
        ['Extended key usage','Server authentication','A permitted purpose for this key.']], [235,224,397])],
    'For a website, find the DNS name in the subject alternative name (SAN) extension.',
    'The displayed values are a selection rather than a literal certificate dump. Ask which field helps identify a particular certificate if the portal renews under the same issuer.', 3, source=X509)

add('Which name should the browser check?', [
    C('ADDRESS ENTERED BY ALICE', 'https://lab.example/reports/074',20),
    T(['DNS names in the SAN extension','Match for lab.example?'],[
        ['lab.example','Yes. The DNS name matches.'],
        ['files.lab.example','No. This is a different host.'],
        ['lab.example and files.lab.example','Yes. One of the listed names matches.']], [422,434]),
    P('The client obtains its expected host name from the requested address. The path /reports/074 selects a resource after connection.')],
    'A subject common name by itself is insufficient for modern TLS service identity checks.',
    'Use exact DNS names here. Underline the host and leave the URL path unmarked. Ask why the certificate does not get to choose the name that Alice intended to visit.', 3, source=SAN)

add('A chain to a trusted root', [
    D('chain'),
    P('The server usually sends its own certificate and the needed intermediate certificates. Alice’s browser already has a local trust anchor for the University root.'),
    P('The root authorises the Issuing CA. The Issuing CA signs the certificate for lab.example.')],
    'A server can supply certificates. Local trust settings determine which anchors the client accepts.',
    'Read the signing arrows left to right. Then start at the server certificate and trace the issuers back to the local trust anchor. Some paths use no intermediates and others use several.', 3,
    source='RFC 5280, section 6. RFC 8446, section 4.4.2.')

add('What each verification key checks', [
    T(['Verifier uses','To verify','Question answered'],[
        ['University root public key','Signature on the Issuing CA certificate','Did the trusted root sign this intermediate certificate?'],
        ['Issuing CA public key','Signature on the portal certificate','Did that intermediate certify the portal key and names?'],
        ['Portal public key','Server signature in this TLS handshake','Has the holder of the corresponding private key signed this exchange?']], [236,265,355]),
    P('The first two checks concern issued certificates. The third uses fresh handshake data.')],
    'A valid certificate chain alone cannot establish that this server is participating now.',
    'Have students connect the last row to the challenge example. In TLS 1.3 the server signs a context-bound transcript hash in CertificateVerify. The next hour shows its exact place.', 3,
    source='RFC 5280, section 6. RFC 8446, section 4.4.3.')

add('Which keys may issue certificates?', [
    T(['Field or rule','What the browser checks'],[
        ['Basic Constraints','An intermediate CA must be allowed to act as a CA. Any path-length limit must be respected.'],
        ['Key Usage','If present, the CA’s key usage must allow certificate signing. A server signing key must permit its intended operation.'],
        ['Extended Key Usage','If present, the server’s allowed purposes must permit the requested server authentication.'],
        ['Critical extensions','The client rejects a certificate if it cannot process a critical extension.']], [226,630])],
    'A valid issuer signature still leaves the client responsible for enforcing the certificate’s constraints.',
    'Give a portal certificate with server authentication as its only permitted use. Ask if the portal can issue certificates to other services. The answer is no. A real validator also applies name constraints and algorithm policies.', 3, source=X509)

add('Does the certificate cover today?', [
    P('A certificate specifies a start time and an end time. The verifier needs a reliable clock. All times in this example use UTC.'),
    C('PORTAL CERTIFICATE  /  ILLUSTRATIVE VALIDITY INTERVAL',
      'notBefore    01 Oct 2026  00:00:00\nnotAfter     30 Nov 2026  23:59:59',18),
    T(['When the browser checks','Time check'],[
        ['30 Sep 2026 at noon','Too early.'],
        ['15 Oct 2026 at noon','Inside the validity interval.'],
        ['01 Dec 2026 at noon','Expired.']], [412,444])],
    'The validity interval includes both endpoints. Other checks can still rule out a certificate.',
    'Have the class find the relevant field for each failure. Intermediate certificates also have validity periods. The locally configured trust anchor follows local trust policy.', 3,
    source='RFC 5280, sections 4.1.2.5 and 6.')

add('Why status can change before expiry', [
    P('A portal operator replaces a signing key before the current certificate expires. The issuer may need to revoke the old certificate.'),
    T(['Status mechanism','Evidence available to the client'],[
        ['Certificate revocation list (CRL)','A signed list of revoked certificates. The issuer and serial number identify the certificate of interest.'],
        ['Online Certificate Status Protocol (OCSP)','A signed response concerning the status of a particular certificate. The client checks the responder and freshness.']], [305,551]),
    P('The application’s policy determines what status information it requires and how to handle an unavailable response.')],
    'A certificate can be inside its validity period and already revoked.',
    'Do not assume every browser uses the same status mechanism. Ask why an old cached response might be insufficient for a current decision.', 3,
    source='RFC 5280, section 5. Online Certificate Status Protocol, RFC 6960, sections 2–4.')

add('An archived NTULearn certificate', [
    P('The original lecture preserved these details from a historical certificate. This is an archive example, separate from our fictional portal.'),
    T(['Recorded field','Historical value'],[
        ['Issuer','Amazon'],
        ['Subject common name','ntulearn.ntu.edu.sg'],
        ['Validity','30 October 2019 to 30 November 2020'],
        ['Subject key','2048-bit RSA'],
        ['Certificate signature','SHA-256 with RSA']], [296,560]),
    P('The extract omits the SAN extension. Which conclusions can we draw from the visible fields?')],
    'The recorded certificate has expired. This extract tells us nothing about the current service key.',
    'Ask whether the RSA key proves that the site used RSA key transport. It does not. The connection might have used the key to authenticate an ephemeral exchange. The historical extract also cannot establish a SAN match.', 3.5,
    source='Historical teaching example from MH4311, Lecture 16, slides 37–38. Name checks follow RFC 9525.')


# 20:30–20:45.
section = 'CERTIFICATE CASE STUDY'
add('The portal’s acceptance policy', [
    P('Alice enters https://lab.example/reports/074 at noon UTC on 15 October 2026. Her browser must decide whether it can use the server’s certificate for this connection.'),
    T(['Check','Required evidence'],[
        ['Path and usage','A permitted path to a trusted anchor, valid signatures, allowed uses and constraints.'],
        ['Service name','A DNS entry matching lab.example in the SAN extension.'],
        ['Time and status','Certificates valid at the stated time and status checks that meet the lab’s policy.']], [215,641])],
    'For this exercise, passing all three checks lets the browser continue the handshake.',
    'State the decision precisely. The certificate checks permit the remaining handshake checks to proceed. They do not authorise releasing a file or prove possession of the server key.', 2, source=SAN)

add('Exercise 3 / Which certificates fit?', [
    P('Expected name lab.example. Check at 12:00 UTC on 15 October 2026. The trusted issuer path, signatures, server use and status checks all pass.'),
    T(['Candidate','Only DNS name in SAN','Validity in 2026','Decision'],[
        ['A','lab.example','1 Oct to 30 Nov','?'],
        ['B','files.lab.example','1 Oct to 30 Nov','?'],
        ['C','lab.example','1 Aug to 30 Sep','?']], [145,285,255,171]),
    P('For each candidate, decide whether to continue the handshake. Identify the decisive field for any rejection.')],
    'Pairs · 4 minutes. One partner checks the requested name. The other checks the date.',
    'Each interval covers complete UTC days. All three candidates are separate classroom cases. Collect a one-word verdict and the supporting field for each row before revealing the answer.', 4)

add('Solution 3 / Only A fits the request', [
    T(['Candidate','Name','Time','Certificate decision'],[
        ['A','Matches','Valid','Continue. Both checks pass.'],
        ['B','Different host','Valid','Reject. The SAN lists files.lab.example only.'],
        ['C','Matches','Expired','Reject. The certificate expired on 30 September.']], [135,174,132,415],hi=[(1,3)]),
    P('The passing issuer and status checks do not change the name mismatch in B or the expiry in C.'),
    P('For A, Alice’s browser still needs the server’s proof for this particular handshake.')],
    'The same certificate can be appropriate for one host and inappropriate for another.',
    'Ask which verdict would change if the requested name were files.lab.example on the same date. B would match, and A would no longer match. Do not change the expected name after seeing a certificate.', 2.5)

add('What if the intermediate is missing?', [
    P('The portal sends the same valid leaf certificate as A. This time the browser receives no intermediate certificate and has no other way to obtain it.'),
    T(['Available to the browser','Missing evidence'],[
        ['A certificate for lab.example signed by the Issuing CA.','An authenticated public key for that Issuing CA.'],
        ['A locally trusted University root.','A valid path connecting the Issuing CA to that root.']], [425,431]),
    P('The browser stops. The operator should configure the portal to send the necessary intermediate certificate with its leaf certificate.')],
    'The browser needs a valid path to one of its own trust anchors.',
    'Make the absence of a cache and other retrieval routes explicit. A client that already has the intermediate may succeed. This explains why two clients can display different behaviour.', 2.5,
    source='RFC 5280, section 6. RFC 8446, section 4.4.2.')

add('The certificate is valid. Can Alice upload?', [
    D('flow',items=[('Certificate','Trusted key'),('Handshake','Proof and keys'),('Portal login','Alice’s account'),('Upload','Permission')]),
    P('The certificate gives Alice’s browser a trusted portal key. The handshake must authenticate the current exchange and establish traffic keys.'),
    P('The portal then needs its own evidence of Alice’s account and permission to submit report 074.')],
    'The portal’s identity, Alice’s login and permission to upload are separate decisions.',
    'Ask students to assign each decision to a verifier. Alice’s browser checks the server. The portal checks the user account and authorisation. Bob or Carol later checks the signed approval record.', 2)

add('What remains for the handshake?', [
    P('Alice has uploaded report 074. Bob will open a separate connection to lab.example to collect it. His browser must check the portal and establish its own traffic keys.'),
    T(['Question','What to locate in the TLS 1.3 trace'],[
        ['Where does the shared secret come from?','The client and server key shares.'],
        ['Who authenticated the exchange?','A signature connected to the portal certificate.'],
        ['Do both sides have the right secrets?','A check tied to the handshake messages and the derived keys.']], [395,461])],
    'After the break, follow Bob’s first TLS 1.3 connection to the portal.',
    'Switch from Alice’s upload to Bob’s download. The portal is the same, but the browser and connection are new. Leave headings for key shares, signature and confirmation on the board.', 2)
