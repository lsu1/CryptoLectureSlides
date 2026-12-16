# MH6003 Cryptography · Lecture 06 — Hash Functions

[Lecture slides](Lecture06_Hash_Functions.pdf) · [Instructor guide](Lecture06_Instructor_Guide.pdf) · [Editable source bundle](Lecture06_Source.zip)

The lecture asks why collisions must exist, how hard they are to find and what a matching digest tells a verifier. It follows one message, `abc`, from padding to the SHA-1 and SHA-256 message schedules and through SHA3-256.

The PDF has **67 main pages** including the break and **four optional appendix pages**. Teaching takes about two hours (60 and 63 minutes), with a ten-minute break between the two halves. The instructor guide includes a timed plan, worked checkpoints, a quiz answer key on page 4, slide notes and linked readings.

## Session plan

| Elapsed time | Slides | Focus |
| --- | --- | --- |
| 0:00–1:00 | 1–29 | Security properties, toy searches, digest length, Merkle–Damgård padding and two compression functions, with the word-by-word feed-forward of SHA-1 and SHA-2 |
| 1:00–1:10 | 30 | Break |
| 1:10–1:19 | 31–36 | MD4, MD5, the SHA family, what happens inside a SHA compression function, and the SHA-1 message schedule |
| 1:19–1:29 | 37–39 | SHA-256 message expansion and one step |
| 1:29–1:38 | 40–45 | The SHA-3 state, rate and capacity, then the sponge and generic security |
| 1:38–1:44 | 46–48 | Domain separation and pad10*1 padding |
| 1:44–1:48 | 49–51 | The Keccak state as a 5 × 5 × 64 box, where the rate, capacity and digest lanes sit, and the meaning of an invertible permutation |
| 1:48–1:58 | 52–60 | The five Keccak transformations and SHA3-256 of `abc` |
| 1:58–2:08 | 61–66 | SHA-256 versus SHA3-256, avalanche effect, trusted checksums and practical choices |
| 2:08–2:13 | 67 | Five conceptual questions leading into Lecture 07 on message authentication |
| Optional | 68–71 | SHA-512 details, digest test values and the SHA-1 step function |

Slide 38 shows one SHA-256 step, with the register diagram and its equations together, and slide 39 explains the four functions Ch, Maj, Σ₀ and Σ₁ with 4-bit examples. In the appendix, advance from slide 70 to 71 to reveal the SHA-1 equations under its register diagram. The five calculation exercises have solutions on the following pages. They cover the 128-bit collision target (12–13), the 447/448-bit padding boundary (20–21), toy Davies–Meyer (27–28), SHA3-256 block counts (47–48) and tracing one lane (56–57). If discussion runs long, assign the toy hash or lane exercise for independent study.

## Worked examples and sources

- **Security properties.** Slide 8 gives only the target digest `D04B` for the first 16 bits of SHA-256. Slide 9 reveals the original message. The search takes 47,458 trials, compared with 156 evaluations for the first collision. For an ideal 16-bit hash, the mean preimage count is 65,536 and the 50% collision point is about 302 evaluations.
- **Compression.** Slide 29 compares Davies–Meyer and Matyas–Meyer–Oseas side by side. With the Lecture 02 S-box and the message B 3 7, they yield E and C respectively.
- **SHA-3.** The diagram separates the message XOR from the permutation of the full state. Highlighted lanes, rows and columns illustrate θ, ρ, π, χ and ι.
- **Applications.** The final digits in `MH6003 Lecture 06` and `MH6003 Lecture 07` differ by one bit. Three 16 × 16 grids show the two SHA-256 digests and the 130 positions that changed. The same files illustrate why a reference digest needs a trusted source. Students then choose among hashing, HMAC, Argon2id, a signature scheme and HKDF.

The core material follows Wu Hongjun’s *MH4311 Lecture 10, Hash Functions*. The comparison of classical length extension, practical choices and closing quiz extend the reference. The original slides are cited in the instructor guide. Page 10 links to the relevant NIST publications, RFCs and collision research.

## Files

- `hash_content.py`: slide text, tables, exercises, teaching notes and pacing weights.
- `hash_examples.py`: the toy hash searches, padding, the toy compression functions, plain implementations of SHA-1, SHA-256 and SHA3-256 (checked against hashlib), the expansion words and the Keccak step examples. Running it checks every example.
- `hash_diagrams.py`: vector diagrams. `build_lecture.py`: layout and PDF assembly. `math_typesetting.py`: LaTeX equations.
- `build_guide.py`: the instructor guide: session plan, coverage of the reference, worked checkpoints, accuracy notes, slide-by-slide notes and sources.
- `validate.py`: worked examples, glyph coverage, embedded fonts, margins, a 12 pt minimum for body text, and the session plan.
- Generated outputs: `slide_manifest.json`, `worked_examples.json`, `session_plan.json`, `layout_checks.json`, `validation.json`.

## Rebuilding

The build imports `lecture02/crypto_examples.py` (the toy S-box), so run it inside this repository. It needs Python 3, ReportLab, pypdf, pdfplumber, Pillow, the DejaVu fonts and pdfLaTeX with the `preview` package. Like Lectures 04 and 05, it does **not** need PyMuPDF.

```sh
cd lecture06
python hash_examples.py    # check every worked example
python build_lecture.py    # build the PDF
python build_guide.py      # build the instructor guide
python validate.py
python package_source.py   # refresh the source bundle
```

After editing, look at the rendered pages as well as running the checks.
