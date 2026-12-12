# Crumby coloring

**18 is the smallest number of vertices in a connected simple subcubic
K₄-minor-free graph with no crumby coloring.** József Pintér
[constructed the 18-vertex graph](https://arxiv.org/pdf/2605.04706#page=2)
and proved that it admits no crumby coloring. This repository supplies the lower
bound. Every one of the **4,208,748** eligible graphs through 17 vertices,
up to isomorphism, has a verifiable coloring.

[Try Pintér’s graph](https://dicnunz.github.io/demos/crumby/) · [Inspect a released certificate](https://dicnunz.github.io/demos/crumby/certificate-inspector.html) · [Read the technical note](docs/TECHNICAL_NOTE.md)

[![Pintér’s graph with f₂ connected to two blue neighbors, g₂ and h₂.](docs/pinter.svg)](https://dicnunz.github.io/demos/crumby/)

Each blue vertex may have at most one blue neighbor. Each red vertex needs a
red neighbor, and no four distinct red vertices may form a path. Here f₂ has
two blue neighbors. Recoloring h₂ red creates a red path from d₂ through c₂
and e₂ to h₂. **Remove h₂** and this coloring works.

After cloning, open [docs/examples/index.html](docs/examples/index.html) in a browser.
It checks all 262,144 colorings of Pintér’s graph and all 131,072 after
removing h₂. The smaller graph has 28 valid colorings. To compare every
solution with the Python verifier, run `python3 -m unittest -v test_pinter.py`
with Node.js installed.

## Verify the released certificates

A second implementation checked every graph and witness. Clean regeneration
on another platform reproduced all 51 data hashes. Both nauty and Traces
found no isomorphic duplicates, including among the 2,917,955 graphs of
order 17. This computational proof has not been peer reviewed.

The checks require Python 3.10 or later, `zstd` and nauty’s `shortg`.
On macOS, install the two command-line tools with Homebrew.

```bash
brew install nauty zstd
```

Download the complete 43 MB certificate archive from the
[v1.0.0 release](https://github.com/dicnunz/crumby-coloring/releases/tag/v1.0.0),
then run:

```bash
mkdir certs
tar --use-compress-program=unzstd -xf crumby_certificates.tar.zst -C certs
./verify_release.sh certs
```

The release check verifies every file hash, independently checks every graph
and coloring, and repeats the full nauty/Traces duplicate audit. A successful
run ends with `release-check=PASS`.

## Inspect an individual certificate

Pintér’s graph without h₂ appears in the release as
[order-17 record 2,720,043](docs/examples/pinter-certificate.json). Its witness
matches solution 3 of 28 in the interactive example. The
[correspondence test](test_pinter.py) checks every edge and vertex color after
relabeling.

Generate a standalone inspector for that record or substitute another one-based index.

```bash
python3 inspect_certificate.py certs/data --order 17 --index 2720043 --output certificate.html
python3 -m unittest -v test_inspect_certificate.py
```

The [online inspector](https://dicnunz.github.io/demos/crumby/certificate-inspector.html)
opens another example, record 2,917,955. Try other colorings, inspect rule
violations, restore the witness, or download the record. The generator uses
`verify_independent.py` to check the selected record’s adjacency key, structure,
and coloring. A single record does not certify the complete enumeration.

## Regenerate everything

The deterministic generator starts from the one-vertex graph.

```bash
THREADS=16 CHUNK_SIZE=100000 ./run_all.sh ./reproduction
```

This is substantially more expensive than checking the released certificates.
The generator requires a C++20 compiler with OpenMP.

## Repository map

- `src/`: exhaustive generator, canonicalizer, coloring search, and packaged
  verifier.
- `verify_independent.py`: separately written streaming certificate verifier.
- `audit/`: independent small-order generation, canonicalization, structural,
  graph6, nauty, and Traces checks.
- `reference/`: expected counts and SHA-256 manifests.
- `docs/TECHNICAL_NOTE.md`: result, proof structure, evidence, and limitations.
- `docs/REVIEW_STATUS.md`: completed review and remaining publication steps.

## Credit

**József Pintér** constructed the 18-vertex graph and gave the hand proof.
**Nicholas Dunzelman with GPT-5.6 Pro / ChatGPT** carried out the exhaustive
minimality computation and produced the verification and release package.

## References

- J. Pintér, [*Subcubic K4-minor-free graphs without crumby
  colorings*](https://arxiv.org/abs/2605.04706), arXiv:2605.04706 (2026).
- J. Barát, Z. L. Blázsik, and G. Damásdi, [*Crumby colorings*](https://arxiv.org/abs/2108.08118), Discrete Mathematics 346
  (2023) 113281.
