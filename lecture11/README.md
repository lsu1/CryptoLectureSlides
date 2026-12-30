# MH6003 Cryptography · Lecture 11

## Key establishment, PKI and secure communication

[Lecture slides](Lecture11_Key_Establishment_and_PKI.pdf) · [Instructor guide](Lecture11_Instructor_Guide.pdf) · [Editable source](Lecture11_Source.zip)

Alice uploads report 074 and its signed LAB2 approval. Bob downloads them in a separate session. How does each browser establish traffic keys and recognise the university portal? What can Carol verify about the file after both connections close?

The class follows one example from key distribution through a TLS 1.3 handshake. A short Diffie–Hellman calculation uses small numbers. Students then read a certificate and a connection log before deciding which university service to migrate first.

## Teaching plan

The session lasts 3½ hours. The 80 main slides include two breaks. Four further slides are available for reference.

| Time | Slides | Material |
| --- | --- | --- |
| 18:30–19:30 | 1–27 | Pairwise keys, trusted distribution, tickets, Diffie–Hellman agreement and key derivation |
| 19:30–19:45 | 28 | Break |
| 19:45–20:45 | 29–52 | SSH host keys, certification authorities, certificate paths and checking the portal name |
| 20:45–21:00 | 53 | Break |
| 21:00–21:30 | 54–66 | TLS 1.3 key shares, server authentication, key confirmation and traffic keys |
| 21:30–22:00 | 67–80 | Long-term confidentiality, ML-KEM, hybrid key establishment, migration priorities and five closing questions |
| Optional | 81–84 | Service tickets, certificate checks, cipher suite names and ML-KEM sizes |

Five exercises have immediate worked solutions. They cover adding a sensor (7–8), exchanging public shares (25–26), checking certificates (48–49), interpreting a TLS log (65–66) and choosing the first migration pilot (78–79). The guide includes a timed plan, answers, suggested cuts, a demonstration transcript, teaching notes for every slide and links to standards.

This session draws on Wu Hongjun’s MH4311 Lecture 16, *Key Establishment*, and selected material from Lecture 18, *Post-Quantum Cryptography*. Lecture 12 returns to the portal to compare elliptic-curve and post-quantum operations.

## Classroom demonstration

Run `python examples.py --demo` after installing the Python requirements. On slide 74, ask which fields travel between the endpoints. Slide 75 and page 4 of the guide show the expected output. The ML-KEM-768 example generates a fresh key pair in memory, compares the two local results and displays only lengths and the comparison result. It illustrates the KEM interface. A full connection also needs authentication and a key schedule.

## Editing and rebuilding

Edit `foundations.py` for the first two hours and `content.py` for the final hour and review. The diagrams are in `diagrams.py`. The guide uses the per-slide notes and the material in `teaching.py`.

Unpack the ZIP into an empty directory or work in this folder. Use Python 3.11 or later and a build of `cryptography` 50 with ML-KEM and ML-DSA support. The demonstration runs offline without LaTeX. Building the PDFs also requires DejaVu fonts in `/usr/share/fonts/truetype/dejavu/` and pdfLaTeX with preview, amsmath, amssymb, lmodern and xcolor. Adjust the font paths in the build scripts and validator on other platforms.

```sh
python -m pip install -r requirements.txt
python examples.py --demo
python examples.py
python build_lecture.py
python build_guide.py
python validate.py
python package_source.py
```

The build writes the slide manifest, session plan, example results and layout checks alongside the two PDFs. Validation checks the schedule, rendered pages, exercises, guide answers, demonstration transcript and references. Inspect the rendered pages after editing. The ZIP contains the editable source and checks. The two PDF downloads are separate.
