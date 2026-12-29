# Five missing sites on a 64-site grid

Phanes Neurotechnology · Sentinel engineering exercise · Version 1.0 · 29 December 2026

Can two patterns retain the same number of sites and the same number of links to those sites while leaving different gaps? Yes. A line and a cross both leave 59 sites and 12 links. Only the cross leaves a missing site without a retained neighbour on a shared side.

## Reproduce the result

Extract the files into one directory. With Python 3.8 or later, open a terminal in that directory and run

```sh
python3 coverage.py
```

On Windows, use `py -3 coverage.py`. The script uses the standard library and runs offline. It enumerates all 376,992 patterns, checks the results and compares the three supplied CSV files with a fresh calculation. A difference stops the script with an error. To write a separate copy, choose a directory name that does not already exist.

```sh
python3 coverage.py --write repeat
```

## Protocol

1. Draw an 8 × 8 square grid with equal spacing. Columns run from A to H, left to right. Rows run from 1 to 8, top to bottom. A1 is the upper left corner. These labels identify grid cells only. They have no EEG electrode meaning.
2. Keep the outer 28 sites in every trial. Each removable site then starts with exactly four neighbours sharing a side. Remove five of the remaining 36 sites. Count each set once, with no weighting.
3. For every missing site, count its retained neighbours directly above, below, left and right. Sum these five counts to get the number of links. A retained site can contribute more than one link if it borders several missing sites. The smallest of the five counts is the local minimum.
4. For each example, find the Euclidean distance from each missing site to its nearest retained site. Keep the largest of these distances. One pitch is the spacing between horizontally or vertically adjacent sites.
5. To test the effect of the neighbour rule, repeat the local minimum calculation including the four diagonals.

## Worked examples

| Pattern | Five missing grid cells | Links | Local minimum | Largest nearest distance in pitches | Local minimum with diagonals |
|---|---|---:|---:|---:|---:|
| Dispersed | C3 E3 D4 C5 E5 | 20 | 4 | 1 | 4 |
| Line | B4 C4 D4 E4 F4 | 12 | 2 | 1 | 6 |
| Cross | D3 C4 D4 E4 D5 | 12 | 0 | √2 | 4 |

In the cross, D4 has lost all four neighbours that share a side. The nearest retained cells are C3, E3, C5 and E5, each one diagonal step away. In the line, D4 can still reach D3 and D5 in one pitch.

## Check the result by hand

- There are 36 choose 5 = 376,992 unordered sets. To leave a missing site without a retained neighbour, all five removals must form a cross. The centre must lie in columns C through F and rows 3 through 6. Exactly 4 × 4 = 16 crosses fit.
- Five missing sites start with 20 possible side links. Each missing pair sharing a side removes two links. The line and the cross both have four such pairs. Each leaves 20 − 8 = 12 links.
- The inner grid has 60 internal edges and 24 edges to the fixed rim. Each inner edge contributes a link when either end alone is missing. Each rim edge contributes when its inner end is missing. The script checks that the total across all patterns equals 120 × C(34, 4) + 24 × C(35, 4), where C(n, k) counts unordered selections.
- Of the 1,504 patterns with 12 links, 16 have a local minimum of zero. If the four diagonals also count, every missing site retains at least four of eight neighbours because only four other sites are missing.

## Data dictionary

- `sites.csv` contains 64 rows. Numeric columns and rows start at 1. In each pattern column, 1 means retained and 0 means missing.
- `examples.csv` contains all metrics for each of the three patterns. The distances use nine significant digits or fewer.
- `census.csv` groups the full enumeration by link count and minimum number of retained side neighbours. The last column counts patterns. Summing it recovers the full 376,992.

## Interpretation

For an engineering display, a useful question is whether the reader can locate the gap when global counts match. Try covering the example names and identifying the cross from the local minimum. Then repeat with diagonal neighbours and explain why the answer changes.

These counts describe a hypothetical flat grid with a protected rim. They estimate no failure probabilities. The exercise uses no headset layout, recorded signals, clinical data or measured contact quality. It cannot establish how Sentinel performs, how well an EEG channel could be reconstructed or how many channels a recording needs.

## Background

Dong L et al. (2021). [Reference Electrode Standardization Interpolation Technique (RESIT): A Novel Interpolation Method for Scalp EEG](https://pmc.ncbi.nlm.nih.gov/articles/PMC8195908/). *Brain Topography*, 34, 403–414. DOI 10.1007/s10548-021-00844-2. Their study compared scattered and adjacent bad channels using EEG recordings. The grid exercise here generates its own patterns and measures geometry alone.

The [BIDS EEG specification](https://bids-specification.readthedocs.io/en/stable/modality-specific-files/electroencephalography.html) distinguishes recorded channel status from electrode positions and their coordinate system. The CSV files here describe a teaching grid and contain no BIDS recordings.

## Engineering note citation

Phanes Neurotechnology (2026). [What can a count of 59 out of 64 contacts hide?](https://phanesneuro.tech/research/eeg-missing-contact-coverage) Engineering notes, version 1.0, 29 December 2026. Synthetic geometry exercise. No peer review.

## Dataset citation

Bradshaw-Williams, K. (2026). *Five missing contacts on a 64-site grid: a census of 376,992 spatial patterns* (Version 1.0) [Data set]. Phanes Neurotechnology. https://github.com/DivineCentipede/eeg-contact-coverage

## Reuse and attribution

Copyright © 2026 Kahi Bradshaw-Williams.

* `coverage.py` — [BSD 3-Clause](LICENSE-BSD-3-Clause.txt).
* `census.csv`, `examples.csv`, `sites.csv`, `README.md`, `CITATION.cff`, `citation.bib`, `citation.ris` — [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0.txt), where rights apply.

The checksum manifest verifies the files. Licence texts retain their own terms.
See `CITATION.cff` for the dataset credit. The BibTeX and RIS files refer to the accompanying engineering note.

These permissions apply only to the listed files. The release contains no Phanes production software, proprietary hardware designs or patient recordings. It grants no permission to use Phanes branding to imply endorsement. The exercises do not establish clinical safety, efficacy or product performance.

## Research contributions

Kahi Bradshaw-Williams (Phanes Neurotechnology) designed the exercise, reviewed the materials, checked the results and interpreted their implications. OpenAI ChatGPT (Codex) assisted with drafting, writing Python code, preparing synthetic examples, packaging, and automated reproducibility checks. The procedures and assumptions above describe how the examples were generated. No clinical data were used.
