# Comparing 12 sotorasib-bound KRAS structures

[Project overview](../README.md) · [Measurements](sotorasib-rmsd.csv) · [Python analysis](../scripts/compare_snapshots.py)

The [five-replica follow-up](replicas/README.md) compares these rankings with a control based on other segments of the same lengths. It found that a high rate of changed matches also occurs outside the switches.

### What the snapshots represent

[Tatu Pantsar (2020)](https://doi.org/10.1038/s41598-020-68950-y) identified four metastable states in the study’s `Full` system (residues 1–166), illustrated in Figure 5. The [Zenodo deposit](https://zenodo.org/records/3711537) includes three examples per state. We retained the original state labels and compared all twelve examples.

Each file contains protein backbone coordinates. The inhibitor is visible in a separate [rendering of the 6OIM crystal structure](figures/kras-g12c.png). It is absent from these twelve coordinate files, so the measurements describe the protein alone.

### Our question

We tested how the choice of protein region changes which snapshot appears closest to each of the twelve examples. We kept the published states fixed. The analysis compares structures within this specific set and makes no claim of discovering new states.

![Closest matches for switch I and switch II compared with the whole protein](figures/closest.png)

For each snapshot we ranked the other eleven by their distance from it. The reference ranking uses all 165 Cα positions in the file. We then scored switch I (residues 25–40) and switch II (58–72), using the boundaries shown in [Figure 1 of the source study](https://www.nature.com/articles/s41598-020-68950-y/figures/1). We used the same transformation for all three scores within each pair.

| Atoms used for alignment | Switch I changed | Switch II changed | Both changed | At least one changed |
| --- | ---: | ---: | ---: | ---: |
| All 165 Cα atoms | 5/12 | 8/12 | 3/12 | 10/12 |
| 134 Cα atoms outside both switches | 5/12 | 10/12 | 4/12 | 11/12 |

In the second row we excluded the switches from the alignment and recomputed all three scores, including the reference over 165 sites. The switch regions therefore had no influence on the fitted rotation and translation in that check.

The [closest-match table](closest.csv) includes the gap between the two smallest distances in each ranking. Some are nearly tied. For example, the first two switch II candidates for `S1_02` differ by only 0.008 Å in the primary analysis. Small changes can reorder such pairs. A match change can also occur between two snapshots of the same published state.

### How we measured differences

For each pair, we matched the 165 alpha carbons (Cα) of chain A, residues 2–166. We centered both coordinate sets, then found the rotation that best superimposed them by least squares. Each pair received its own fit. Every residue had equal weight, and no residues were removed as outliers.

The root-mean-square deviation (RMSD) is the square root of the mean squared distance between matching atoms after alignment. Smaller values indicate a closer fit.

![Pairwise Cα RMSD across the four published KRAS states](figures/sotorasib-rmsd.png)

| Published state labels | Unique pairs | Median RMSD | Range |
| --- | ---: | ---: | ---: |
| Same state | 12 | 1.66 Å | 1.01–3.05 Å |
| Different states | 54 | 2.29 Å | 1.06–3.20 Å |

The ranges overlap. For example, `S1_02` and `S2_01` differ by 1.06 Å, while `S1_02` and `S1_03` differ by 1.23 Å. A single distance for the whole protein can obscure local changes. The original study describes local differences between S1 and S2 in switch I.

Each snapshot appears in eleven pairs. These comparisons are descriptive, and the pairs are statistically dependent. The selection of three examples per state gives no estimate of how frequently the states occur. The analysis does not rank inhibitors or establish clinical effects.

### Validation and reproducibility

We checked every PDB against its recorded byte count and Zenodo MD5 checksum. We independently checked every pair with PyMOL using `fit` with zero outlier-rejection cycles, followed by `rms_cur` for each region. All 396 [distances](sotorasib-rmsd.csv) (66 pairs × 2 alignments × 3 regions) agreed within 0.00001 Å. This checks the calculations, while the generality of the pattern remains an open question.

The reference run used Python 3.11, NumPy 2.4.6 and Matplotlib 3.11.2. The analysis reads local files by default. The optional `--fetch` flag retrieves only missing representative PDBs, about 642 kB in total. Desmond and the full trajectory archives are unnecessary for this comparison.

<details>
<summary>Reproduction commands and output paths</summary>

The commands below run from the repository root in a Python 3.11 environment.

```sh
python3 -m pip install -r requirements-analysis.txt
python3 -m scripts.compare_snapshots --fetch
python3 -m unittest discover -s tests -v
```

The script writes `sotorasib-rmsd.csv` and `closest.csv` in `results/tables/` and the two corresponding PNGs in `results/figures/`. The copies in this directory preserve the reported comparison. The CSV column names specify the fit and scoring regions. Rankings use unrounded distances before export.

</details>

### Related research

- [Tatu Pantsar (2020)](https://doi.org/10.1038/s41598-020-68950-y) described the four states and visualized representative structures. We added a comparison of closest matches across the two switches and a check of how those rankings depend on alignment.
- [Renne Leini, Jonas Kapp, Kari Kopra and Tatu Pantsar (2025)](https://doi.org/10.1038/s41598-025-07532-2) studied the proposed binding modes of divarasib and olomorasib. Their simulation deposits are the other two records in our [inventory](../data/manifest.csv).
- [Mitchell Parker and colleagues (2022)](https://doi.org/10.1158/0008-5472.CAN-22-0804) classified RAS switch conformations. Their [Rascore software](https://github.com/mitch-parker/rascore) provides a useful reference for studying local features. Our current analysis preserves Pantsar's state assignments.
- [Matthew Whitley, Dhirendra Simanshu and colleagues (2026)](https://doi.org/10.1038/s41467-026-78133-4) investigated how additional KRAS mutations affect the switch II pocket. Those variants are outside the current comparison.

### Figure credits

- **Crystal structure** — PyMOL rendering of C. Mohr's [PDB 6OIM](https://www.rcsb.org/structure/6OIM). The protein is shown as a ribbon, with bound sotorasib in orange. Other molecules are omitted for clarity.
- **Distance map, closest-match plot and tables** — Calculated from the 12 representative PDB files in [Tatu Pantsar's Zenodo record, version 1.0.2](https://doi.org/10.5281/zenodo.3711537), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected Cα atoms, aligned the structures and summarized the distances.
- [**Inhibitor structures**](figures/inhibitors.png) — RDKit drawings of the free compounds from PubChem records for [sotorasib](https://pubchem.ncbi.nlm.nih.gov/compound/137278711), [divarasib](https://pubchem.ncbi.nlm.nih.gov/compound/146624881) and [olomorasib](https://pubchem.ncbi.nlm.nih.gov/compound/156472638).
