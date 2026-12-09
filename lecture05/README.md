# MH6003 Cryptography · Lecture 05: Attacks on Block Ciphers and the Birthday Attack

[Download the lecture](Lecture05_Attacks_and_Birthday.pdf) · [Download the instructor guide](Lecture05_Instructor_Guide.pdf) · [Editable source bundle](Lecture05_Source.zip)

A 3½-hour session: three 60-minute teaching blocks with two 15-minute breaks. The deck has **87 main slides (including 2 break pages) and 6 optional appendix pages**. It follows the design of Lectures 02 to 04: the same palette, fonts, tables, LaTeX equations, dark section dividers and cover. A strip at the top right marks the current attack: Brute force, MITM, Algebraic, Statistical*, Birthday or Rho.

## Session plan

| Time | Slides | Material |
| --- | --- | --- |
| 0:00–1:00 | 1–25 | The four approaches to cryptanalysis · brute force on DES and AES, and how many known pairs identify the key · the meet-in-the-middle attack on Double DES: two tables, sorting, candidate counts, cost · a complete toy example |
| 1:00–1:15 | 26 | Break 1 |
| 1:15–2:15 | 27–56 | Algebraic attacks: the reference's equations modulo 17, brute force, linearization, GF(2) and the adder · a worked attack on a 3-bit toy cipher: nine GF(2) equations from three known pairs, linearized and solved · defences, and how the number of monomials grows with the degree · statistical attacks*: differential cryptanalysis and how a right pair reveals last-round key bits, linear cryptanalysis and a one-round toy example of a key-bit equation, DES and AES, S-boxes and diffusion |
| 2:15–2:30 | 57 | Break 2 |
| 2:30–3:30 | 58–87 | The birthday problem, its exact formula, the approximation and the 1.18√M rule · the birthday attack and its memory cost · the tortoise-and-hare algorithm and Pollard's rho method · summary |
| Optional | 88–93 | The toy cipher T, every elimination step, a 3-round DES characteristic, Matsui's linear approximation of DES, the accuracy of the birthday approximation, every rho value |

**\* Not tested.** As in the reference deck, the statistical attacks (slides 46–56) are covered to explain why S-boxes and diffusion matter. They are marked with an asterisk and will not be tested.

**Pacing.** The per-slide estimates total 58, 60.5 and 58.5 minutes for the three parts. If a part runs long, five slides can be skipped without breaking the thread, saving about 11 minutes; the instructor guide lists them. Per-slide estimates are in `slide_manifest.json`.

There are seven exercises, each with its solution:
- how many known pairs are enough (11–12);
- meet-in-the-middle counts for three double ciphers (24–25);
- checking the solution of the five equations (33–34);
- adding 3 + 2 with GF(2) equations (38–39);
- the birthday problem for four people (62–63);
- the direct birthday attack on a small function (73–74);
- Pollard's rho by hand (83–85).

## Scope and sources

The content follows Wu Hongjun's two supplied decks, *MH4311 Lecture 8, Attacks on Block Ciphers* (38 pages) and *Lecture 9, Birthday Attack* (26 pages), in their order, and adds no topics beyond them. The originals are cited but not redistributed. Their reading lists are in the instructor guide rather than on a slide, as in Lectures 01 and 04.

What the new deck adds is worked numbers, not new material:
- **A toy cipher for brute force and meet in the middle.** T has an 8-bit block and a 4-bit key, built from the Lecture 02 toy S-box. Its counts behave like those of a random cipher. With Double T, the plaintexts "N" and "O" and the keys (A, 6), the 16-entry tables leave three candidates, and the second pair leaves only the correct one.
- **The reference's own equations, solved.** The five equations modulo 17 have the single solution (5, 7). The slide eliminates by hand in five lines.
- **A worked algebraic attack.** The 3-bit cipher c = S(p ⊕ k) ⊕ k has a degree-2 S-box. Three known pairs give nine GF(2) equations; renaming the products k₀k₁, k₀k₂ and k₁k₂ leaves six unknowns, and the system solves by hand to the key 110. A table then counts the monomials for 128 key bits at degrees 1 to 12, to show why the reference's defence, high degree and many monomials, works.
- **S-box statistics computed, not quoted.** These are the toy S-box's difference and linear tables, and the AES S-box's 2⁻⁶ and 0.5 ± 2⁻⁴, recomputed from the Lecture 03 S-box. The slides show how the 4/256 count is made, with the example Δx = 01, Δy = 1F, and a one-round toy cipher shows how an S-box approximation becomes an equation with key bits on one side and plaintext and ciphertext bits on the other.
- **A hand-sized collision.** g(x) = S(x) ⊕ x is the 4-bit analogue of the reference's AES-128(a, x) ⊕ x. Its collision g(2) = g(7) = F is found twice: by the direct attack, and by the tortoise and the hare from x₀ = 1.
- **Original diagrams** replace the reference's figures and photographs: Double DES, the meet-in-the-middle picture, the differential pair, the birthday curve and the rho shape.

## Files

- `attack_content.py`: slide text, tables, exercises, teaching notes and pacing weights.
- `attack_examples.py`: the toy cipher T, the brute-force and meet-in-the-middle lists, the modular elimination, the adder, the 3-bit algebraic attack and the monomial counts, the S-box statistics, the birthday values and the rho traces. Running it checks every example.
- `attack_diagrams.py`: vector diagrams. `build_lecture.py`: layout and PDF assembly. `math_typesetting.py`: LaTeX equations.
- `build_guide.py`: the instructor guide: session plan, coverage of the references, worked checkpoints, accuracy notes, slide-by-slide notes and sources.
- `validate.py`: worked examples, glyph coverage, embedded fonts, margins, a 12 pt minimum for body text, and the session plan.
- Generated outputs: `slide_manifest.json`, `worked_examples.json`, `session_plan.json`, `layout_checks.json`, `validation.json`.

## Rebuilding

The build imports `lecture02/crypto_examples.py` (the toy S-box) and `lecture03/aes_trace.py` (the AES S-box), so run it inside this repository. It needs Python 3, ReportLab, pypdf, pdfplumber, Pillow, the DejaVu fonts and pdfLaTeX with the `preview` package. Like Lecture 04, it does **not** need PyMuPDF.

```sh
cd lecture05
python attack_examples.py   # check every worked example
python build_lecture.py     # build the PDF
python build_guide.py       # build the instructor guide
python validate.py
python package_source.py    # refresh the source bundle
```

After editing, look at the rendered pages as well as running the checks.
