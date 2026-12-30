# MH6003 Cryptography · Lecture 10

## Digital signatures and cryptographic key generation

[Lecture slides](Lecture10_Digital_Signatures_and_Key_Generation.pdf) · [Instructor guide](Lecture10_Instructor_Guide.pdf) · [Editable source](Lecture10_Source.zip)

Bob received an encrypted lab report in Lectures 08 and 09. Can he show Carol that Alice approved version 1 of report 074? The class follows a signed approval record from its exact bytes to two independent verification decisions. The last hour examines how a device obtains the secrets it needs to sign.

## Teaching plan

There are 84 main slides, including two break pages, and five optional reference pages. The three teaching hours include the exercises and closing questions.

| Time | Slides | Material |
| --- | --- | --- |
| 18:30–19:30 | 1–28 | Hashes, MACs and signatures, the signed record, RSA arithmetic and a working RSA-PSS example |
| 19:30–19:45 | 29 | Break |
| 19:45–20:45 | 30–56 | Classical ElGamal signatures, correctness, DSS, certificates, e-passports, software updates and other applications |
| 20:45–21:00 | 57 | Break |
| 21:00–22:00 | 58–84 | Entropy, conditioning, HMAC_DRBG, key generation, device enrolment and five closing questions |
| Optional | 85–89 | Exact record bytes, a file digest extension, ElGamal arithmetic, HMAC call counts and ledger evidence |

Each exercise is followed immediately by its worked solution. The five pairs cover evidence selection (9–10), RSA (21–22), ElGamal (42–43), a 384-bit generation request (69–70) and choosing a key source (80–81). The instructor guide includes a timed plan, exercise answers and difficulty estimates, the closing quiz key, suggested cuts, a demonstration transcript, notes for each slide and further reading.

The session draws on Wu Hongjun’s MH4311 Lecture 14, Digital Signature, and Lecture 15, Key Generation. It expands the mathematical examples and connects the applications to the course’s existing file-delivery case. The small integers and the simplified HMAC trace are for teaching. The practical signing demonstration uses the Python cryptography library.

## Classroom demonstration

After installing the Python requirements, run `python examples.py --demo` in this folder. No LaTeX installation is needed for this command. Slide 27 shows the signing and verification calls. Invite a prediction before displaying the results on slide 28. Page 4 of the guide contains the transcript.

Alice signs a 20-byte LAB1 record twice. Bob and Carol independently check both signatures, then check the original signature against version 2. They load separate copies of Alice’s public key. The demonstration assumes the key’s binding to Alice has already been authenticated. It uses a fresh in-memory key pair and keeps private values out of the output.

## Editing and rebuilding

Unpack the editable ZIP into an empty directory or work directly in this folder. Use Python 3.11 or later, the DejaVu fonts in `/usr/share/fonts/truetype/dejavu/` and pdfLaTeX with the preview, amsmath, amssymb, lmodern and xcolor packages. Update the font paths in the build scripts and validator for other systems.

```sh
python -m pip install -r requirements.txt
python examples.py --demo
python examples.py
python build_lecture.py
python build_guide.py
python validate.py
python package_source.py
```

Edit `content.py` for hour one and the appendices, `group_signatures.py` for hour two and `key_generation.py` for hour three and the closing quiz. The vector figures live in `diagrams.py`. The schedule, teaching prompts and references are in `session.py` and `teaching.py`. After an edit, check slide references, run the validator and review the rendered pages. The generated JSON files capture the schedule, notes, layout, numerical results and validation checks.
