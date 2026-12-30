# MH6003 Cryptography · Lecture 12

## Elliptic curves and post-quantum cryptography

[Lecture slides](Lecture12_Elliptic_Curves_and_Post_Quantum_Cryptography.pdf) · [Instructor guide](Lecture12_Instructor_Guide.pdf) · [Editable source](Lecture12_Source.zip)

Which key protects the upload, and what can a reviewer verify twenty years later? The class follows the university portal, Alice’s approval record and a signed firmware release. Students compare the changes needed for session keys, authentication and long-term evidence.

Begin with a drawing. Move to one small curve modulo 23, then use a table of seven multiples throughout the key agreement and signature examples. Supply the inverses, point products and signature inputs. Appendix A1 is a reference sheet for point operations. The post-quantum examples use a number line, a four-leaf hash tree and a device with a fixed signature budget.

## Teaching plan

The session lasts 3½ hours. The 78 main slides include two breaks. Four further slides are available for reference.

| Time | Slides | Material |
| --- | --- | --- |
| 18:30–19:30 | 1–26 | Read a curve drawing, recognise inverse points, add and double using supplied values |
| 19:30–19:45 | 27 | Break |
| 19:45–20:45 | 28–52 | Read the point table, follow an ECDH exchange and verify a short ECDSA example |
| 20:45–21:00 | 53 | Break |
| 21:00–21:20 | 54–62 | Lattice pictures, decoding intuition and the ML-KEM interface |
| 21:20–21:35 | 63–69 | ML-DSA, SLH-DSA, hash trees and signatures on the same record |
| 21:35–21:50 | 70–75 | Hybrid key establishment, deployment requirements and a firmware update for 1,000 sensors |
| 21:50–22:00 | 76–78 | Archive case and five closing questions |
| Optional | 79–82 | Point rules, curve names, signature sizes and two uses of the word hybrid |

Five exercises have immediate worked solutions. They cover choosing a point rule (14–15), doubling (24–25), ECDH (40–41), checking a signature (50–51) and the migration decision (73–74). The instructor guide includes timing, answers, suggested cuts, a demonstration transcript, teaching notes for every slide and links to standards.

This session draws on Wu Hongjun’s MH4311 Lecture 17, *Elliptic Curves*, and selected material from Lecture 18, *Post-Quantum Cryptography*. The small numbers are for hand calculations only. The library demonstration uses standard parameters.

## Classroom demonstration

Run `python examples.py --demo` after installing the Python requirements. The program checks that two P-256 ECDH results agree. It also generates separate ECDSA and ML-DSA-65 signing keys and verifies both signatures over the same 20-byte LAB1 record from Lecture 10. Slide 68 and page 4 of the guide show the expected output. The archive case returns to LAB2, which also binds the PDF digest.

## Editing and rebuilding

Edit `curves.py` for the first two hours and `content.py` for the final hour and review. The plots and protocol diagrams are in `curve_figures.py` and `diagrams.py`. The guide uses the per-slide notes and the material in `teaching.py`.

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
