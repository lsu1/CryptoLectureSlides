# MH6003 Cryptography · Lecture 03

[Download the AES lecture](Lecture03_AES.pdf) · [Download the instructor guide](Lecture03_Instructor_Guide.pdf)

This instructor-review edition follows one AES-128 block from the plaintext to the ciphertext and back. It includes the mathematical development from the reference lecture alongside the worked encryption. Slides 5 and 6 map the four stages of encryption and the operations within a round. Select a stage or operation to open a worked example. Select the strip above a calculation to return to its overview.

Lecture 3 is taught over two evenings. The first evening covered slides 1–51. The second evening opens with a recap slide (52) and follows a two-hour core path with one break.

| Evening · time | Slides | Material | Estimated time to teach in full |
| --- | --- | --- | --- |
| 1 · 18:30–19:30 | 1–41 | Meet AES, load the state, calculate integer GCDs and modular inverses, and build the byte field with polynomial examples. | 104 min |
| 1 · 19:30–19:45 | 42 | Break | 15 min |
| 1 · 19:45–20:45 | 43–51 | Trace the first round: the initial key XOR, construct an S-box entry, rotate rows. | 27 min |
| 2 · 18:30–19:30 | 52–70 | Recap; build the column ring, derive and compute MixColumns, see how it diffuses a change; finish round 1. | 65 min |
| 2 · 19:30–19:45 | 71 | Break | 15 min |
| 2 · 19:45–20:30 | 72–89 | See the key-expansion algorithm and its three fixed operations, then derive round key 1, reach the ciphertext, show that MixColumns can be undone, decrypt the example and run the known-answer test. | 56 min |

The second evening is a core path. Six slides moved to the appendix for self-study: why MixColumns is MDS (A9), the extended Euclidean derivation and check of the inverse column multiplier (A10–A12), why the key schedule uses a round constant, the AES-192/256 expansion rule (A13–A15) and how a processor performs the round (A16). Invertibility (slide 84) is taught just before InvMixColumns, where decryption needs it. If time runs short, stop after slide 81 (the ciphertext); decryption can open the next class.

Appendix slides 90–108 contain the forward and inverse S-boxes, all eleven round keys and round-end states for the AES-128 example, the optional slides above, additional worked algebra, the decryption loop and an implementation comparison. The PDF bookmarks list each appendix entry. Links beside slide footers open the corresponding reference.

## Sources

The scope follows Wu Hongjun’s supplied *MH4311 Cryptography, Lecture 6, Block Cipher AES*. The standard defines the arithmetic, transformations and key schedule. The ascending-byte key and the plaintext starting with 00 11 22 33 come from the 2001 edition, Appendix C.1. [Current AES standard](https://doi.org/10.6028/NIST.FIPS.197-upd1) · [Original edition with the worked example](https://doi.org/10.6028/NIST.FIPS.197)

## Editing and rebuilding

The opening, schedule and reference tables are in [content.py](content.py). The overview slides and step labels are in [algorithm.py](algorithm.py). The three teaching sections are in [field.py](field.py), [rounds.py](rounds.py) and [keys.py](keys.py). Both PDFs use the same slide records. [aes_trace.py](aes_trace.py) derives the lookup tables and state grids and checks all three key sizes against published known answers.

With the [Lecture 2 Python dependencies](../lecture02/requirements.txt), DejaVu fonts and pdfLaTeX installed, run these commands from the repository root. The slide builder uses the existing Lecture 2 layout and vector maths code.

```sh
python lecture03/build_aes.py
python lecture03/build_guide.py
```
