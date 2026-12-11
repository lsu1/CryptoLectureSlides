# MH6003 Cryptography · Lecture 06: Hash Functions

[Download the lecture](Lecture06_Hash_Functions.pdf) · [Download the instructor guide](Lecture06_Instructor_Guide.pdf) · [Editable source bundle](Lecture06_Source.zip)

A 2-hour session: two 60-minute teaching blocks with one 10-minute break, 2 hours 10 minutes in all. The deck has **61 main slides (including 1 break page) and 2 optional appendix pages**. It follows the design of Lectures 02 to 05: the same palette, fonts, tables, LaTeX equations, dark section dividers and cover. A strip at the top right marks the current topic: Properties, Merkle–Damgård, Compression, SHA-1 / SHA-2, SHA-3 or Uses.

## Session plan

| Time | Slides | Material |
| --- | --- | --- |
| 0:00–1:00 | 1–28 | What a hash function is · preimage, second-preimage and collision resistance, with a toy preimage search and a toy birthday attack · how long a digest must be · the iterative structure, the partial-block problem and Merkle–Damgård padding, with the reference's six padding exercises · padding "abc" for SHA-256 · Davies–Meyer and Matyas–Meyer–Oseas, run by hand on a 4-bit toy |
| 1:00–1:10 | 29 | Break |
| 1:10–2:10 | 30–61 | MD4, MD5 and the SHA family · SHA-1, SHA-256 and SHA-512 side by side · SHA-1 and SHA-256 message expansion and step functions, with worked words for "abc" · SHA-3: the sponge, rate and capacity, parameters and generic security, pad10*1, the 5 × 5 state, θ, ρ, π, χ and ι, SHA3-256("abc") · applications and checksums · summary |
| Optional | 62–63 | SHA-512 in detail; the digests of "abc" as test values |

**Pacing.** The per-slide estimates total 58 and 60.5 minutes for the two parts. If a part runs long, five slides can be skipped without breaking the thread, saving about 7 minutes; the instructor guide lists them. Per-slide estimates are in `slide_manifest.json`.

There are five exercises, each with its solution:
- how long a digest should be (12–13);
- Merkle–Damgård padding with 512-bit blocks (20–21);
- running the toy Davies–Meyer hash (26–27);
- counting SHA3-256 blocks with pad10*1 (45–46);
- following one lane through ρ and π (53–54).

## Scope and sources

The content follows Wu Hongjun's supplied deck, *MH4311 Lecture 10, Hash Functions* (60 pages), in its order, and adds no topics beyond it. The original is cited but not redistributed. Its reading list is in the instructor guide rather than on a slide, as in Lectures 01, 04 and 05.

What the new deck adds is worked numbers, not new material:
- **A toy hash to attack.** h₁₆(m), the first 16 bits of SHA-256, makes the generic costs concrete: a preimage of h₁₆("hash") after 47,458 trials (2¹⁶ = 65,536 expected) and a collision after 156 evaluations (the birthday rule gives about 302).
- **The reference's padding problem, fixed.** The partial blocks 10101 and 10101000 collide under zero padding; with toy Merkle–Damgård padding (16-bit blocks, a 4-bit length) they no longer do. The six padding exercises are solved with z = (447 − L) mod 512.
- **One message, followed throughout.** "abc" is padded for SHA-256 (M₀ = 61626380, M₁₅ = 00000018), expanded by SHA-1 (W₁₆ = C2C4C700) and SHA-256 (W₁₇ = 000F0000), and hashed by SHA3-256 in one block.
- **Compression functions by hand.** The Lecture 02 toy S-box is a 4-bit block cipher Eₖ(x) = S(x ⊕ k): the message B 3 7 hashes to E with Davies–Meyer and to C with Matyas–Meyer–Oseas.
- **Keccak steps with numbers.** The ρ table is re-derived, π moves A[1,2] to B[2,3], χ maps the row 1 0 1 1 0 to 0 0 1 0 0, and a θ example uses toy 8-bit lanes.
- **Original diagrams** replace the reference's figures and photograph: the iterative chain, padding bit strings, Davies–Meyer and Matyas–Meyer–Oseas, the SHA-1 and SHA-256 word shifts, the sponge, rate and capacity, and the 5 × 5 state.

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
