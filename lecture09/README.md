# MH6003 Cryptography · Lecture 09

## ElGamal encryption and cyclic groups

[Lecture slides](Lecture09_ElGamal.pdf) · [Instructor guide](Lecture09_Instructor_Guide.pdf) · [Editable source](Lecture09_Source.zip)

How can two people compute the same group element from different private inputs? Students draw cycles modulo 7, calculate an ElGamal exchange in pairs and revisit the file delivery problem from [Lecture 08](../lecture08/).

## Teaching plan

The three teaching hours include exercises, solutions and a closing discussion. The 76 main slides include two break pages. Four optional reference pages follow.

| Time | Slides | Topic |
| --- | --- | --- |
| 18:30–19:30 | 1–25 | Group operations, orders, Lagrange’s theorem, generators and the working subgroup |
| 19:30–19:45 | 26 | Break |
| 19:45–20:45 | 27–47 | Key generation, the two ciphertext components, decryption, correctness and a paired exchange |
| 20:45–21:00 | 48 | Break |
| 21:00–22:00 | 49–76 | Fresh randomness, message representation, HPKE, the RSA comparison, curve notation and five review questions |
| Optional | 77–80 | Cycles, inverses, calculator verification and the complete example |

The five exercise and solution pairs cover element orders (10–11), generators (18–19), message recovery (37–38), the pair activity (43–44), and two file envelopes (71–72).

The main example uses a group of order 11 modulo 23. Every intermediate value fits on the board. A second example retains the original modulus 2357 for calculator verification. A separate example uses HPKE base mode to protect a 1,024-byte report. It shows the difference between encrypting a group element and protecting arbitrary bytes. The instructor guide includes timed notes, worked answers, optional cuts and sources.

The starting point is Wu Hongjun’s MH4311 Lecture 13 on ElGamal. The new lecture develops the two parties’ calculations and the cancellation proof in stages. The final comparison introduces elliptic-curve notation. Digital signatures are reserved for a later lecture.

## Editing

Edit `content.py` for the slide text, questions and notes. The calculation checks and single-message HPKE test are in `examples.py`. The HPKE test requires version 50 of the Python `cryptography` package.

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
