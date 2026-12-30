"""Third teaching hour of Lecture 10. See teaching.py for readings and examples.py for checks."""
from deck_schema import slide, P, B, T, M, D, C

slides = []
QUIZ = [
    ('Why can Carol check Alice’s signature without gaining the ability to sign for Alice?',
     'Carol needs only Alice’s authenticated public key to verify. Signing requires the corresponding private key. In a shared-key MAC, every verifier with the secret can also generate tags.'),
    ('Which RSA scheme signs the approval record? Which one encrypts a file key?',
     'RSA-PSS signs the record with Alice’s signing key. RSA-OAEP can encrypt the file key under Bob’s public encryption key. The two roles use separate key pairs.'),
    ('In classical ElGamal signatures, why do p and p − 1 both appear?',
     'Group elements multiply modulo p. The full multiplicative group has order p − 1, which determines the exponent arithmetic.'),
    ('How many HMAC-SHA-256 output blocks supply 384 bits? What happens next?',
     'Two blocks supply the first 256 bits and another 128 bits. The generator uses the full second block in its state update. The update takes two further HMAC calls in this simplified case.'),
    ('How should a new lab device obtain its AES-256 file key and RSA signing key?',
     'Draw 32 fresh bytes from a cryptographic random source for AES-256. Use a trusted RSA key generator for a dedicated signing pair. Keep the private key protected and authenticate the public key.'),
]


def add(title, blocks, take, notes, minutes=2, *, kind='normal'):
    slides.append(slide(title, blocks, section=section, mode=mode, take=take,
                        notes=notes, minutes=minutes, kind=kind))


section, mode = 'RANDOMNESS', 'Randomness'
add('05 / Where do secret keys come from?', [
    P('What makes a source of randomness useful for cryptography?'),
    P('How can a deterministic generator supply random bytes?'),
    P('What changes inside the generator after a request?')],
    'Begin with the values Alice needs to sign her approval of report 074.',
    'Reopen the report example. Ask the class to separate values chosen once for a key pair from values generated each time a signature is made.', .5, kind='divider')

add('One signing key, many approvals', [
    P('Alice approves report 074 today and another report tomorrow. The lab uses RSA-PSS with SHA-256 and a 32-byte random salt.'),
    T(['Value', 'Who provides it?', 'When does it change?'], [
        ['Signing key pair', 'The lab’s key service', 'When Alice enrols or replaces the key'],
        ['Approval record', 'The lab application', 'When the decision or report changes'],
        ['PSS salt', 'The signature library', 'The library draws a fresh salt for each signature.']],
      [200,259,397]),
    P('Which values can Bob and Carol know? Which one must stay with Alice’s signing service?')],
    'The private signing key stays secret. The verifier can recover the salt from the encoding.',
    'Ask students to distinguish secrecy from freshness. Bob can verify using the record, signature and Alice’s authenticated public key. He has no need for her private key.')

add('From physical noise to random bytes', [
    P('An entropy source samples a process with an unpredictable component, such as timing jitter in electronic circuits.'),
    D('entropy'),
    P('A deterministic random bit generator (DRBG) expands the seed into a stream of bits.')],
    'A cryptographic library can request random bytes without measuring physical noise itself.',
    'Trace the diagram from the physical source to the application. This is a conceptual model. System designs differ in the sources, conditioning and reseeding policies they use.', 2)

add('How much uncertainty is in a byte?', [
    P('Compare two ways to fill eight positions using fair coin flips. Each position is equally likely to hold 0 or 1 in either experiment.'),
    T(['How the byte is formed', 'Possible bytes', 'Largest byte probability'], [
        ['Flip independently eight times.', 'All 256 bytes', '1/256'],
        ['Flip once and copy the result eight times.', '00000000 or 11111111', '1/2']],
      [342,222,292]),
    M(r'H_{\min}(X)=-\log_2\!\left(\max_x\Pr[X=x]\right)'),
    P('The min-entropy is 8 bits in the first experiment and 1 bit in the second.')],
    'Min-entropy measures uncertainty using the probability of the most likely outcome.',
    'Ask students to list the possible outcomes of the second experiment before showing the formula. This example uses known distributions. Physical sources require careful characterisation.', 3)

add('What can conditioning change?', [
    P('A conditioner maps a batch of samples to a fixed-length string. A suitable design can reduce bias and concentrate the uncertainty already present.'),
    T(['Stage', 'Using the single coin flip'], [
        ['Raw input', 'The source supplies either 00000000 or 11111111.'],
        ['Conditioning', 'A fixed function gives one output for each possible input.'],
        ['Output', 'There are at most two possible results, regardless of output length.']],
      [195,661]),
    P('Even a 256-bit hash output in this example has at most one bit of min-entropy.')],
    'Deterministic conditioning cannot create additional entropy.',
    'Draw two input arrows and let the class choose their endpoints. The number of reachable outputs cannot exceed the number of inputs. Ask where an additional independent sample could enter.', 2)

add('Why use a deterministic generator?', [
    P('A pseudorandom number generator (PRNG) starts with a seed. The same initial state and inputs reproduce the same sequence.'),
    T(['Task', 'What matters?', 'Suitable choice'], [
        ['Repeat a simulation', 'Reproducible output from a recorded seed', 'A general-purpose PRNG, such as Python’s random module'],
        ['Generate a secret key', 'Unpredictable output and protected internal state', 'A cryptographically secure PRNG (CSPRNG) provided by the system']],
      [196,296,364]),
    P('A CSPRNG needs both a suitable algorithm and a seed with enough secret entropy.')],
    'A simulation and a cryptographic service make different promises about their output.',
    'Ask which type of generator the class would choose for a repeatable experiment. Keep the seed and algorithm requirements separate. Mention that C rand() is also unsuitable for secret keys.', 2.5)

add('The generator remembers its state', [
    P('A deterministic random bit generator (DRBG) can serve many requests after initialisation. Its internal state evolves between requests.'),
    T(['Operation', 'Input', 'Result'], [
        ['Initialise', 'Entropy input and other required seed material', 'A new secret state'],
        ['Generate', 'Current state and requested bit count', 'Output bits and an updated state'],
        ['Reseed', 'Current state and fresh entropy input', 'A state that incorporates new entropy']],
      [154,353,349]),
    P('The generator can output more bits than the seed contained. Reseeding incorporates fresh entropy.')],
    'Updating the state and reseeding the generator are distinct operations.',
    'Use the record of two consecutive signing requests. Ask which operation is required for each request and which operation follows a separate reseeding policy.', 2.5)

add('What does a randomness test establish?', [
    T(['Check', 'Evidence it provides', 'Limit'], [
        ['Source health test', 'Can flag a source that stops varying or departs from expected behaviour.', 'Only the monitored failure conditions are covered.'],
        ['Statistical test', 'Describes properties of an output sample, such as balance between zeros and ones.', 'A balanced sample can still follow a fixed rule.'],
        ['Implementation test', 'Confirms expected outputs for a specified test state and inputs.', 'The test inputs say little about entropy on a live device.']],
      [172,349,335]),
    P('An alternating sequence 01010101 has four ones and four zeros. What can we conclude from that count?')],
    'Passing statistical tests alone cannot establish cryptographic unpredictability.',
    'Let students finish the alternating sequence. Ask where each test runs in the source diagram.', 2)

section = 'HMAC_DRBG'
add('HMAC returns as a generator', [
    P('Lecture 07 used HMAC to compute an authentication tag. HMAC_DRBG uses repeated HMAC calls to generate bits and update secret state.'),
    M(r'H_K(X)=\operatorname{HMAC\text{-}SHA\text{-}256}(K,X)'),
    T(['Symbol', 'Role in this example', 'Size'], [
        ['K', 'Internal HMAC key', '256 bits'],
        ['V', 'Value carried between HMAC calls', '256 bits']],
      [129,548,179]),
    P('Start after seeding. Assume a valid request, no additional input and no reseeding during the request.')],
    'K and V are internal to the generator. Applications receive only the requested output.',
    'This follows the generation stage of NIST SP 800-90A Rev. 1 §10.1.2. The full mechanism also handles initialisation, a reseed counter and request limits. K here is internal to HMAC_DRBG.', 2.5)

add('How HMAC supplies successive blocks', [
    P('Start with the current value V₀. Each HMAC result feeds the next call.'),
    D('drbg'),
    M(r'V_i=H_K(V_{i-1}), \qquad t=\left\lceil\frac{m}{256}\right\rceil \text{ blocks for }m\text{ bits}')],
    'Concatenate the blocks in order and return the first m bits.',
    'Read the arrows from left to right. A partial last block still costs one whole HMAC evaluation. Here m is an output length. Earlier M denoted the signed message.', 2.5)

add('How the state changes after a request', [
    P('Let V denote the last complete block. With no additional input, update the two state values in this order.'),
    D('state'),
    P('The first call appends a zero byte to V. The second uses the new key and all of V.')],
    'The next request starts with the updated pair (K′, V′).',
    'Point to the key on each HMAC call. The zero byte is 0x00. These calls change only the internal state. Fresh entropy would enter through a separate reseeding operation.', 2.5)

add('Exercise 4 / A request for 384 bits', [
    P('An already seeded HMAC_DRBG uses SHA-256. It receives one request for 384 bits with no additional input or reseeding.'),
    T(['Question', 'Your answer'], [
        ['How many 256-bit output blocks must the generator compute?', '?'],
        ['How many bytes does the caller receive from each block?', '?'],
        ['Which full block enters the state update?', '?'],
        ['How many HMAC calls does the request need, including the update?', '?']],
      [695,161]),
    P('Sketch the output boundary before counting the calls.')],
    'Pairs · 3 minutes. One partner counts bytes and the other counts HMAC calls.',
    'Leave the two steps of the state update on the board. Watch for students who truncate the internal V along with the output. The question asks about one request.', 3)

add('Solution 4 / Two blocks supply 48 bytes', [
    M(r'\lceil384/256\rceil=2,\qquad 384/8=48=32+16\ \text{bytes}'),
    D('blocks'),
    P('The update uses all of V₂. Two HMAC calls generate the output blocks and two more update K and V, for four calls in total.')],
    'Only the first 16 bytes of V₂ reach the caller. The full 32 bytes enter the state update.',
    'Ask the class to mark the returned prefix of V₂. The next request begins with the updated state and generates a new output block.', 2.5)

section, mode = 'KEY GENERATION', 'Key generation'
add('06 / Generating keys for the lab', [
    P('Alice needs a signing key pair.'),
    P('The lab also encrypts confidential files using AES-256.'),
    P('Which service should create each key, and who may use it?')],
    'Use the requirements of the algorithm to choose the key-generation procedure.',
    'Bring the class back to the two different jobs. Alice signs the approval record. The lab can protect the actual file in a separate operation.', .5, kind='divider')

add('What makes a valid key?', [
    P('Both procedures draw on a cryptographic source of randomness. The type of key determines what the library does next.'),
    D('keygen'),
    P('Every 32-byte string is a valid AES-256 key. An RSA key pair must satisfy the mathematical conditions from Lecture 08.')],
    'Generate independent keys for separate purposes, and protect each private or secret key.',
    'A key pair has related public and private components by design. Independence applies between separately generated keys. Ask students why 256 random bytes alone cannot specify a valid RSA pair.', 2.5)

add('Generate a 32-byte AES key', [
    P('An AES-256 key contains exactly 256 bits. Python’s secrets module obtains cryptographic randomness from the operating system.'),
    C('PYTHON  /  RAW KEY BYTES', '''import secrets

file_key = secrets.token_bytes(32)
assert len(file_key) == 32''', 18),
    P('Keep the bytes in their original order, including any leading zero bytes. The check confirms the requested length.'),
    B('Keep the key out of console output, application logs and source files.')],
    'Use the library’s own key-generation function when the application needs a managed key object.',
    'Have students divide 256 by 8 first. A leading zero byte is a valid part of the key. Length is an interface check. The operating-system generator supplies the unpredictability.', 2)

add('Generate a dedicated RSA signing pair', [
    P('Use a key generator that understands RSA. The call below matches the 2048-bit classroom example.'),
    C('PYTHON  /  CRYPTOGRAPHY', '''from cryptography.hazmat.primitives.asymmetric import rsa

signing_key = rsa.generate_private_key(
    public_exponent=65537, key_size=2048
)
verification_key = signing_key.public_key()''', 17),
    P('Alice keeps the private key protected. Bob and Carol need an authenticated copy of the verification key.')],
    'The RSA modulus size and the number of random bytes for an AES key describe different quantities.',
    'Point to the call that derives the matching public key. A production key service may expose a signing operation while keeping the private material inside a protected device. Follow the applicable key profile.', 2.5)

add('Which interface supplies the bytes?', [
    P('A language library can handle platform differences. At a lower level, the operating system defines how a caller requests random bytes and checks for success.'),
    T(['Environment', 'Interface', 'What the caller checks'], [
        ['Python', 'secrets.token_bytes(n)', 'Use the result only after the call succeeds.'],
        ['Linux', 'getrandom(buf, n, 0)', 'Wait for initialisation. Check for errors and confirm the required byte count.'],
        ['Windows', 'BCryptGenRandom', 'Use the system-preferred provider and check for a successful status.']],
      [152,271,433]),
    P('A cryptographic library can perform these checks on the application’s behalf.')],
    'Applications should use a supported cryptographic interface and handle failures explicitly.',
    'On Linux a short read requires correct handling before the buffer can be used. On Windows the system-preferred option uses a null algorithm handle and BCRYPT_USE_SYSTEM_PREFERRED_RNG. Keep platform details brief.', 1.5)

add('Three decisions during key creation', [
    P('A new lab device requests a signing key. Its operating system may still be initialising. The lab needs a reliable record of which device owns each key.'),
    T(['Event', 'Required action'], [
        ['The random source is still starting.', 'Wait for the documented readiness signal or let the supported API wait.'],
        ['Key generation returns an error.', 'Stop enrolment, discard any partial result and report the failure.'],
        ['The key pair is ready.', 'Protect the private key and register the public key through an authenticated enrolment process.']],
      [327,529]),
    P('Which events can the lab safely log?')],
    'Record the public key identifier, status and time. Keep secret key material out of the log.',
    'Ask who can resolve an enrolment failure. A diagnostic should help operators identify the device and failed step without exposing private values. A device can retry when the required service is ready.', 2)

add('A lesson from Android in 2013', [
    P('In 2013 the Android team issued guidance about random-number generator initialisation in certain cryptographic providers. Applications used those providers for tasks including key generation and signing.'),
    T(['Engineering question', 'Action for a release team'], [
        ['Which installations are affected?', 'Identify the provider, platform version and operations covered by the vendor advisory.'],
        ['How should we respond?', 'Apply the supported fix and follow the advisory on replacing affected keys.'],
        ['What about new installations?', 'Use supported platform APIs and check current guidance before carrying forward an old workaround.']],
      [291,565])],
    'The provider and its initialisation are part of the key-generation process.',
    'See the Android Developers Blog, “Some SecureRandom Thoughts”, August 2013. Keep the discussion on maintenance, key replacement and vendor guidance. The old workaround is specific to affected releases.', 2)

add('Key generation across a fleet', [
    P('The lab installs the same system image on 30 devices. Each device needs its own identity and signing key.'),
    T(['When', 'Provisioning step'], [
        ['Before copying the image', 'Include the software and trust settings. Leave the device signing key slot empty.'],
        ['At first enrolment', 'On each device, wait for a ready cryptographic source and generate a dedicated key pair.'],
        ['Before activation', 'Verify the device identity and register its public key. Investigate duplicate registrations.']],
      [253,603]),
    P('The enrolment service should have 30 device identities and 30 distinct public signing keys.')],
    'An installation image can be shared. Each device needs its own enrolment and key custody.',
    'A device fleet makes the earlier readiness question concrete. Ask how a single device can be retired without changing every other device’s key. Distinct public keys alone do not establish source quality.', 2)

add('Which values must stay secret?', [
    T(['Value', 'Secret?', 'Rule for this use'], [
        ['AES file key', 'Yes', 'Generate an independent key for each file in our example.'],
        ['AES-GCM nonce', 'No', 'Ensure uniqueness under the same AES key.'],
        ['RSA private key', 'Yes', 'Use a dedicated key pair for each purpose.'],
        ['RSA-OAEP seed', 'Yes', 'The library keeps each fresh seed inside the OAEP operation.'],
        ['RSA-PSS salt', 'No', 'The signing library draws 32 fresh bytes in our profile.'],
        ['ElGamal signing k', 'Yes', 'Choose a fresh secret value invertible modulo p − 1.'],
        ['DRBG state', 'Yes', 'Protect the internal values and follow the reseeding policy.']],
      [225,103,528], hi=[(2,1),(5,1)])],
    'Secrecy, freshness and uniqueness are different requirements.',
    'Ask students to contrast the public GCM nonce and the secret ElGamal signing value. OAEP’s seed is internal random material for the encryption encoding. The recipient recovers it during decoding.', 2.5)

add('Exercise 5 / Choose a key source', [
    P('The lab wants to encrypt a new file, sign an approval and enrol a replacement device. Choose a procedure for each task.'),
    T(['Task', 'Decision to explain'], [
        ['Encrypt a file with AES-256.', 'Which API could supply the key and how many bytes should it return?'],
        ['Create Alice’s RSA signing key pair.', 'Which operation creates the pair, and which part may Carol receive?'],
        ['The replacement device reports an error during key generation.', 'Should enrolment continue? What should the service record?']],
      [342,514]),
    P('Give a reason for each choice.')],
    'Pairs · 3 minutes. Choose the operation, the output and the owner of each secret.',
    'Require an explicit byte count for AES and a key-pair generator for RSA. In the final row, ask what the application can safely do before a successful retry.', 3)

add('Solution 5 / Match the procedure to the key', [
    T(['Task', 'Decision', 'Reason'], [
        ['AES-256', 'Request 32 bytes with secrets.token_bytes(32).', 'All 256-bit strings are valid keys. The source must produce unpredictable bytes.'],
        ['RSA signing', 'Use the library’s RSA key generator. Give Carol the authenticated public key.', 'The two components must match. Only the owner needs the private signing key.'],
        ['Failed enrolment', 'Stop, discard incomplete output and log the device identifier and failure status.', 'The device needs a successfully generated and registered key before activation.']],
      [156,316,384]),
    P('The file key and Alice’s signing key belong to separate operations.')],
    'The key type determines the generation procedure. The key’s role determines who may use it.',
    'Accept an AES library key generator or a managed key service as an alternative. Ask how Carol can authenticate Alice’s verification key and who should be authorised to operate the signing service.', 2)

section = 'APPLICATION'
add('What did Alice approve?', [
    P('Bob and Carol verify Alice’s signature over the same 20-byte record. It identifies report 074, version 1, and carries the decision APPROVED.'),
    T(['Claim', 'What evidence do they have?'], [
        ['Alice’s signing key signed these bytes.', 'Both verifiers accept the signature using Alice’s authenticated public key.'],
        ['The record says version 1 was approved.', 'The report identifier, version and decision all lie inside the signed record.'],
        ['A particular PDF is the approved file.', 'This requires a trusted link from the record to the file, such as a signed digest of the file bytes.']],
      [351,505])],
    'A verifier can check exactly which bytes the signer committed to.',
    'Point to the missing file digest in the classroom record. Ask how the lab could bind the record to one exact PDF. A new format could include the file hash algorithm and digest under the signature.', 2.5)

section = 'SUMMARY'
add('From a signing key to a decision', [
    T(['Stage', 'What the lab must establish'], [
        ['Generate', 'Use a cryptographic source and a generator suited to the key type.'],
        ['Enrol', 'Bind the verification key to Alice and specify its permitted purpose.'],
        ['Sign', 'Encode the fields unambiguously and use the agreed signature scheme.'],
        ['Verify', 'Check the same bytes, signature and parameters with the authenticated public key.'],
        ['Decide', 'Check the version, signer’s authority and the connection to the intended file.']],
      [160,696]),
    P('Which of these steps can Bob and Carol perform independently?')],
    'Public verification lets different people check the same signed record.',
    'Both recipients can verify independently and apply their own acceptance rules. The lab decides who may approve a report, and the trust process establishes whose key is in use.', 1.5)

add('Five questions before we finish', [
    T(['', 'Question'], [[str(i), q] for i, (q, _) in enumerate(QUIZ, 1)], [55,801])],
    'Answer individually, then compare your reasoning with a partner.',
    'Allow two minutes for individual answers. Invite one explanation per question. The instructor guide includes the answer key. Follow up on the distinction between the private signing key and public verification key.', 4)
