# MH6003 Cryptography · Lecture 07: Message Authentication Codes

[Download the lecture](Lecture07_Message_Authentication.pdf) · [Download the instructor guide](Lecture07_Instructor_Guide.pdf) · [Editable source bundle](Lecture07_Source.zip)

A 2-hour session: two 60-minute teaching blocks with one 10-minute break, 2 hours 10 minutes in all. The deck has **61 main slides (including 1 break page) and 2 optional appendix pages**. It follows the design of Lectures 02 to 06: the same palette, fonts, tables, LaTeX equations, dark section dividers and cover. A strip at the top right marks the current topic: MAC, CBC-MAC, CMAC, Hash MACs, AEAD or AES-GCM.

## Session plan

| Time | Slides | Material |
| --- | --- | --- |
| 0:00–1:00 | 1–26 | Message authentication and data integrity · what a MAC is · key size and tag size, and why a forgery succeeds with probability 2⁻ⁿ · the two security requirements · CBC-MAC, run on the toy cipher, and the reference's two forgeries (splicing; appending the length) · CMAC: the two final-block cases, deriving K₁ and K₂ by doubling, a real AES-CMAC tag, and the birthday forgery after about 2ⁿᐟ² tags |
| 1:00–1:10 | 27 | Break |
| 1:10–2:10 | 28–61 | Key prefix (a working SHA-256 length extension), key suffix and envelope · HMAC, with an HMAC-SHA-256 test case · why encryption alone is not enough · associated data, Encrypt-then-MAC and the AEAD interface · AES-GCM step by step on a standard test case · verification, security limits, why GHASH is masked · IV reuse breaks confidentiality and authentication, with a toy recovery of H · CAESAR and Ascon · summary |
| Optional | 62–63 | Every toy-cipher value used in Part 1; test values for AES-CMAC, HMAC-SHA-256 and AES-GCM |

**Pacing.** The per-slide estimates total 57.5 and 62.5 minutes for the two parts. Part 2 is the denser half. If a part runs long, five slides can be skipped without breaking the thread, saving about 10 minutes; the instructor guide lists them. Per-slide estimates are in `slide_manifest.json`.

There are three exercises, each with its solution:
- why a guessed tag succeeds with probability 2⁻ⁿ (7–8);
- when a CMAC key must be replaced, by the birthday bound (25–26);
- preparing an HMAC key: K′, ipad and opad (37–38).

## Scope and sources

The content follows Wu Hongjun's supplied deck, *MH4311 Lecture 11, Message Authentication Code* (53 pages), in its order, and adds no topics beyond it. The original is cited but not redistributed. Its reading list is in the instructor guide rather than on a slide, as in Lectures 01 and 04 to 06.

What the new deck adds is worked numbers, not new material:
- **CBC-MAC on the toy cipher.** The 16-bit toy cipher of Lectures 02 and 04 tags "OKGO" as E117. Attack 1 splices "OKGO" and "NONOGO" into a five-block message with the valid tag 2822; attack 2 forges the tag DBFC despite length padding.
- **A toy CMAC birthday forgery.** A tag collision after 161 queries turns into a forged message with the valid tag F5F5, as the reference's argument predicts.
- **Real CMAC numbers.** NIST's AES-CMAC example key gives W, K₁ and K₂ by doubling, and the tag 070A16B4 … of a one-block message.
- **Hash MACs that run.** A SHA-256 length extension turns the tag of "amount=100" into a valid tag for "amount=100 ∥ p ∥ &amount=999" without the key; HMAC-SHA-256 is worked on a standard test case.
- **AES-GCM by hand.** One standard test case is followed through H, J₀, M, CTR₁, the ciphertext, GHASH and the tag AB6E47D4 …. A repeated IV recovers "SEND MORE MONEY!" from real ciphertexts, and a toy GHASH in GF(2⁸) shows how T ⊕ T′ reveals H.
- **Original diagrams** replace the reference's figures: the CBC-MAC chains and both forgeries, the CMAC final-block cases, length extension, HMAC, the AEAD interface, counter mode, GHASH and the complete GCM data flow.

## Files

- `mac_content.py`: slide text, tables, exercises, teaching notes and pacing weights.
- `mac_examples.py`: the toy CBC-MAC and its forgeries, the toy CMAC birthday forgery, AES-CMAC, the length extension, HMAC, plain implementations of GHASH and GCM, the IV-reuse example and the toy GHASH. Running it checks every example, including against the `cryptography` package and Python's `hmac`.
- `mac_diagrams.py`: vector diagrams. `build_lecture.py`: layout and PDF assembly. `math_typesetting.py`: LaTeX equations.
- `build_guide.py`: the instructor guide: session plan, coverage of the reference, worked checkpoints, accuracy notes, slide-by-slide notes and sources.
- `validate.py`: worked examples, glyph coverage, embedded fonts, margins, a 12 pt minimum for body text, and the session plan.
- Generated outputs: `slide_manifest.json`, `worked_examples.json`, `session_plan.json`, `layout_checks.json`, `validation.json`.

## Rebuilding

The build imports `lecture02/crypto_examples.py` (the toy cipher), `lecture03/aes_trace.py` (AES) and `lecture06/hash_examples.py` (SHA-256), so run it inside this repository. It needs Python 3, ReportLab, pypdf, pdfplumber, Pillow, the `cryptography` package, the DejaVu fonts and pdfLaTeX with the `preview` package. Like Lectures 04 to 06, it does **not** need PyMuPDF.

```sh
cd lecture07
python mac_examples.py     # check every worked example
python build_lecture.py    # build the PDF
python build_guide.py      # build the instructor guide
python validate.py
python package_source.py   # refresh the source bundle
```

After editing, look at the rendered pages as well as running the checks.
