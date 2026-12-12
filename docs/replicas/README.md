# Comparing five sotorasib simulations

[Project overview](../../README.md) · [Run summaries](replicas.csv) · [Frame-level matches](replica-matches.csv) · [Analysis code](../../scripts/compare_replicas.py)

## What we tested

In the [12 published examples](../analysis.md), 10 structures picked a different closest match when we looked at one or both KRAS switches. We asked two follow-up questions.

1. Does the same behavior appear in regularly sampled frames from each simulation?
2. Would pairs of comparably sized segments elsewhere in KRAS change matches just as often?

All five runs come from the same [Tatu Pantsar study](https://doi.org/10.1038/s41598-020-68950-y) that supplied the original examples. This is a check across replicas within that study. The selected examples and these runs share a source, so they cannot establish independent replication by another research group.

## What we found

With the primary sampling times, switch I changed matches for 32 of 60 frames, switch II for 33 and both for 18. We counted 47 distinct frames with a change in at least one switch.

Each run contributed 12 snapshots. The last column gives the median count across 5,950 pairs of other protein segments of the same lengths.

| Run | Switch I | Switch II | Both | Either | Control median |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 6 | 5 | 2 | 9 | 12 |
| 2 | 7 | 5 | 3 | 9 | 12 |
| 3 | 5 | 12 | 5 | 12 | 12 |
| 4 | 7 | 5 | 4 | 8 | 11 |
| 5 | 7 | 6 | 4 | 9 | 12 |

**The switch counts never exceeded the median for comparable pairs of segments elsewhere in the protein.** This held in all five primary comparisons. Across all three sampling sets, switch counts fell below the control median in 10 of 15 comparisons and tied it in five. Many control counts reached the maximum of 12, limiting how well the count can distinguish regions.

| Sampling set | Frames with a changed match, all sites aligned | Frames with a changed match, switches excluded from alignment |
| --- | ---: | ---: |
| Primary | 47 / 60 | 49 / 60 |
| Earlier offset | 55 / 60 | 56 / 60 |
| Middle offset | 50 / 60 | 50 / 60 |

These counts depend on the sampling times. The change in ordering persists across all three sets, but it offers little evidence of a distinctive switch effect. A control window can change its closest match even when two alternatives fit almost equally well.

The [three-inhibitor follow-up](../three-inhibitors/README.md) tests how long disagreements last in 45 windows sampled about 1 ns apart. It uses different sampling times and a shared residue set.

## Sampling and comparison

We used the five 10 µs `Full` replicas in [Zenodo 3711537](https://zenodo.org/records/3711537). The separate `NAc` simulations have a different setup and were excluded. We read 36 frames per replica from the original Desmond trajectories. We used the same frame indices across runs, without selecting frames by state or structural similarity.

| Sample | First frame index | Last frame index | Frames per run |
| --- | ---: | ---: | ---: |
| Primary | 780 | 9,360 | 12 |
| Earlier offset | 260 | 8,840 | 12 |
| Middle offset | 520 | 9,100 | 12 |

Indices start at zero, with 780 saved frames between samples. The primary set spans roughly 0.78–9.35 µs. Exact times vary slightly between runs and appear in the [frame table](replica-matches.csv). The two offsets test timing sensitivity. Together they account for 120 additional frames from the same five runs.

We kept 12 frames per set to preserve the original number of possible matches. We never matched across replicas or sampling sets. Each frame was compared with the other 11 in its own set. This gives 66 unique pairs per set, with each frame participating in multiple comparisons.

### What counts as a change

We aligned each pair once by least squares over 165 alpha carbons, residues 2–166. From that fit we measured root-mean-square deviation (RMSD) for the whole backbone sample, switch I (25–40) and switch II (58–72). Each score selects the other frame with the smallest distance. We count a frame once if either switch picks a different neighbor from the whole-protein comparison.

A different match describes **a change in ranking**. It does not count a transition over time. The alternative fit excludes both switches when aligning, then scores all three regions again from the resulting transformation.

### Controls of the same length

We enumerated every contiguous 16-residue and 15-residue segment outside both switches. This produced 89 and 92 windows, respectively. Pairing one of each length and excluding pairs that share any residue left 5,950 control pairs. Each pair received the same comparison against the whole-protein ranking as the two switches.

The control column reports the median count across those pairs in each run. Windows overlap across pairs, and the controls match length alone. They do not match secondary structure, exposure or flexibility. We use the all-residue fit for controls because excluding only the switches would treat them differently. The control pairs are a descriptive reference and cannot be counted as 5,950 independent observations.

### How much a new match helps

A small distance difference can reverse a ranking. For each switch and each frame we therefore measured the regional RMSD to the whole-protein winner minus the regional RMSD to the local winner. A gain of zero means the same choice worked equally well. Larger gains indicate that the global match was a poorer local fit.

We averaged gains over all 12 frames, including zeros. The comparison value is the median of the same average calculated separately for each length-matched control window. All distances are in ångströms.

| Replica | Switch I gain | Control median, 16 residues | Switch II gain | Control median, 15 residues |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0.155 | 0.137 | 0.134 | 0.136 |
| 2 | 0.188 | 0.149 | 0.136 | 0.159 |
| 3 | 0.181 | 0.240 | 0.582 | 0.251 |
| 4 | 0.244 | 0.171 | 0.231 | 0.183 |
| 5 | 0.227 | 0.180 | 0.123 | 0.179 |

The table uses the primary sample and all-site alignment. Replica 3 had the largest switch II improvement, 0.582 Å. For the two other sampling offsets in that same run it was 0.490 Å and 0.136 Å. That variation makes the single large value a poor estimate of a persistent effect.

### What remains open

We compared structural rankings at widely spaced times. We cannot infer transition rates, state populations or clinical benefit. In particular, each run contributes many dependent comparisons. More closely spaced measurements and validation on data from another study would help distinguish transient effects from repeatable behavior.

## Data and validation

[Run summaries](replicas.csv) contain one row per run, sampling set and alignment. The `i` and `ii` columns refer to switch I and II. Control columns are blank for the alignment that excludes the switches. [Frame-level matches](replica-matches.csv) record the winner for each region, its lead over the runner-up (`gap_A`) and the reduction in local RMSD (`gain_A`). Rankings use unrounded values.

The offline input [backbones.npz](backbones.npz) contains only centered alpha-carbon coordinates in ångströms (`ca_angstrom`, dimensions 5 × 36 × 165 × 3) and simulation times in microseconds (`time_us`, dimensions 5 × 36). The first axis is replica number in order from 1 to 5. The second axis is increasing simulation time.

Our [reader](../../scripts/replica_frames.py) requests byte ranges from each ZIP. It reads the complete CMS topology, metadata and time index, then the first DTR frame in each selected storage block. Block zero is cached for reader initialization and excluded from scoring. We verify ZIP CRCs for complete members. For partial members, we check frame lengths, header fields, timestamps and coordinate payloads against MDTraj's decoding. The [SHA-256 inventory](source-sha256.csv) identifies the exact extracted inputs used here. Whole-archive checksums cannot be verified from partial transfers.

We mapped chain A alpha carbons from each full-system topology, confirmed cysteine at residue 12, reconstructed adjacent coordinates across periodic boundaries and checked consecutive alpha-carbon separations before centering.

As a separate numerical check, we used PyMOL to fit every pair without rejecting outliers and recompute regional RMSDs on the fitted coordinates. All 5,940 distances (66 pairs × 5 runs × 3 sampling sets × 2 fits × 3 regions) agreed within 0.00001 Å and all nearest-match identities agreed. This validates the distance calculations on the same inputs.

<details>
<summary>Reproducing the comparison</summary>

The default analysis runs offline with the included coordinates. These commands run from the repository root in a Python 3.11 environment.

```sh
python3 -m pip install -r requirements-analysis.txt
python3 -m scripts.compare_replicas
python3 -m unittest discover -s tests -v
```

The analysis writes two CSVs under `results/tables/`. A separate optional check verifies the included coordinates against the source files. It uses MDTraj and approximately 100 MB of HTTP range downloads on the first run. The extracted data stay under `data/processed/replica_frames/`.

```sh
python3 -m pip install mdtraj==1.11.1.post2
python3 -m scripts.replica_frames
```

</details>

### Credit

We derived the centered coordinates and measurements from Tatu Pantsar's [KRAS(G12C)–AMG 510 simulation data, v1.0.2](https://doi.org/10.5281/zenodo.3711537), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected frames, retained one atom per residue, removed translation and computed comparisons. We did not run new simulations.
