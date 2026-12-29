# MH6003 Cryptography · Lecture 08

## Public-key cryptography and RSA

[Lecture slides](Lecture08_RSA.pdf) · [Instructor guide](Lecture08_Instructor_Guide.pdf) · [Editable source](Lecture08_Source.zip)

Alice needs to send a 1 MiB report to an offline reviewer. She has verified Bob’s public key, but they have never shared a file key. The lecture follows the report from the AES-GCM interface in [Lecture 07](../lecture07/) to a complete RSA-OAEP and AES-GCM envelope.

## Teaching plan

The three teaching hours include exercises, solutions and a short discussion. The 85 main slides include two break pages. Four optional reference pages follow.

| Time | Slides | Topic |
| --- | --- | --- |
| 18:30–19:30 | 1–26 | Public keys, modular inverses, Euler’s theorem, Fermat’s little theorem and the Chinese remainder theorem |
| 19:30–19:45 | 27 | Break |
| 19:45–20:45 | 28–56 | Key generation, a complete encryption and decryption example, and the correctness proof for all representatives |
| 20:45–21:00 | 57 | Break |
| 21:00–22:00 | 58–85 | Implementation, RSA-OAEP, file encryption, a TLS example and five review questions |
| Optional | 86–89 | Full table of squares, input limits, OAEP settings and library checks |

The five exercise and solution pairs cover inverses (14–15), Euler and CRT (24–25), key generation (37–38), encryption and recovery (43–44), and the file envelope (79–80). Each exercise slide gives the time available before the answer appears.

The original classroom example maps 37 to 1350 and back modulo 3233. A smaller key with modulus 33 illustrates why the general proof needs to include zero and non-coprime messages. The file demonstration uses a separate library-generated key pair and checks the OAEP size limit, a 1 MiB round trip and rejection of mismatched associated data. The instructor guide includes the timed notes, answer key, optional cuts and sources.

The starting point is Wu Hongjun’s MH4311 Lecture 12 on RSA. The course revisits modular arithmetic from Lecture 03, introduces the numerical calculation before the proof and focuses the implementation discussion on standard library use. Digital signatures are reserved for a later lecture.

## Editing

Edit `foundations.py` for the first two hours and `content.py` for the third hour, quiz and appendices. The RSA calculation, classroom test cases and file example are in `examples.py`.

The editable ZIP is self-contained. Unpack it into an empty directory or build directly in this lecture folder. The build uses Python 3.11 or later, DejaVu Sans and DejaVu Sans Mono at `/usr/share/fonts/truetype/dejavu/`, and pdfLaTeX with the preview, amsmath, amssymb, lmodern and xcolor packages. Update the font locations in the build and validation scripts on other systems.

```sh
python -m pip install -r requirements.txt
python examples.py
python build_lecture.py
python build_guide.py
python validate.py
python package_source.py
```

The figures are in `diagrams.py`, the schedule in `session.py` and the guide’s teaching prompts in `teaching.py`. The renderer uses the MH6003 template, with typeset equations and vector illustrations. Check the PDF visually after editing and verify any slide references in the guide. The JSON files record the schedule, per-slide notes, layout, worked results and validation checks.
