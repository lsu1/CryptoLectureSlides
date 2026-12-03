# MH6003 Cryptography · Lecture 04: Block Cipher Modes of Operation

[Download the lecture](Lecture04_Modes_of_Operation.pdf) · [Download the instructor guide](Lecture04_Instructor_Guide.pdf) · [Editable source bundle](Lecture04_Source.zip)

A two-hour teaching session with one 15-minute break. The deck has **62 teaching slides and 4 optional appendix pages**. It follows the design of Lectures 02 and 03: the same palette, fonts, tables, LaTeX equations, dark section dividers, Lecture 03's cover and footer, and a strip at the top right that marks the current mode.

## Session plan

| Time | Slides | Material |
| --- | --- | --- |
| 0:00–1:00 | 1–29 | Why modes are needed · ECB and its weakness (including the ECB image) · CBC, the IV rules, a chosen-plaintext recap, reused and predictable IVs (any block) · CFB |
| 1:00–1:15 | 30 | Break |
| 1:15–2:15 | 31–62 | OFB · CTR and the counter block · comparison of the five modes · partial blocks, bit padding, PKCS#7, ciphertext stealing · pros and cons of padding vs stealing · summary |
| Optional | 63–66 | Toy cipher recap, every Eₖ lookup, all five modes side by side, how the ECB picture was made |

**Pacing.** The deck averages about 2.3 minutes per content slide, the pace of Lecture 02, so it fits two 60-minute blocks. If every exercise runs its full length, my estimate is about 2 hours 20 minutes. Four slides can be skipped without breaking the thread, saving about 7 minutes: 28 *Compare CBC with CFB*, 34 *OFB vs CFB*, 47 *CTR partial block* and 50 *Removing bit padding*. Their content is repeated in the comparison and summary tables. Per-slide estimates are in `slide_manifest.json`.

There are three exercises with solutions: decrypting a CBC block (16–17), recovering a second message after CTR nonce reuse (42–43), and checking PKCS#7 padding (54–55).

## Scope and sources

The content follows Wu Hongjun's supplied *MH4311 Lecture 7, Block Cipher Modes of Operation* (48 pages) and adds no topics beyond it:
- why modes are needed, and the five modes of NIST SP 800-38A;
- ECB and its weakness;
- CBC, its IV requirements, and the reused-IV and predictable-IV attacks;
- full-block CFB and OFB, CTR and its counter-block format;
- the comparison of modes;
- the partial-block problem, bit padding and its ECB weakness, PKCS#7 padding, and ECB and CBC ciphertext stealing.

The original is cited but not redistributed. Its reading list (CTP §3.7, HAC §7.2.2, NIST SP 800-38A, the Wikipedia pages on modes of operation and ciphertext stealing) is in the instructor guide rather than on a slide, as in Lecture 01.

What the new deck adds is worked numbers, not new material:
- **One running example throughout.** Eₖ is the Lecture 02 toy cipher, which students already traced: Eₖ(1234) = D9F0. The message "NONOGO" (4E4F 4E4F 474F) is encrypted in every mode with IV 5A3C and CTR nonce 7C. The repeated block "NO" makes the ECB leak visible immediately. Each attack in the reference is reproduced with these numbers.
- **A scaled counter block.** CTR uses an 8-bit nonce ‖ 8-bit counter, which mirrors the reference's 64 ‖ 64 layout.
- **An original ECB picture.** It replaces the reference's photographs: a flat-colour padlock, encrypted with the Lecture 03 AES-128 implementation in ECB and CBC.

## Files

- `modes_content.py`: slide text, tables, exercises and pacing weights.
- `teaching_notes.py`: the slide-by-slide notes, attached to the slide records and printed in the guide.
- `build_guide.py`: the instructor guide: session plan, coverage of the reference, worked checkpoints, accuracy notes, slide-by-slide notes and sources.
- `modes_examples.py`: the five modes, the IV-misuse examples, padding and ciphertext stealing on the toy cipher, and the ECB picture. Running it checks every example, with full round-trips.
- `mode_diagrams.py`: vector mode chains, ciphertext-stealing diagrams, the partial-block figure and the counter layout.
- `build_lecture.py`: layout and PDF assembly. `math_typesetting.py`: LaTeX equations.
- `validate.py`: worked examples, glyph coverage, embedded fonts, margins, a 12 pt minimum for body text, and the session plan.
- Generated outputs: `slide_manifest.json`, `worked_examples.json`, `session_plan.json`, `layout_checks.json`, `validation.json`, `assets/`.

## Rebuilding

The build imports `lecture02/crypto_examples.py` (the toy cipher) and `lecture03/aes_trace.py` (AES-128), so run it inside this repository. It needs Python 3, ReportLab, pypdf, pdfplumber, Pillow, the DejaVu fonts and pdfLaTeX with the `preview` package. Unlike Lectures 02 and 03, it does **not** need PyMuPDF: equations are typeset as tight LaTeX pages and merged into the slides with pypdf, and they remain vector content.

```sh
cd lecture04
python modes_examples.py   # check every worked example
python build_lecture.py    # build the PDF and the ECB picture
python build_guide.py      # build the instructor guide
python validate.py
python package_source.py   # refresh the source bundle
```

After editing, look at the rendered pages as well as running the checks.
