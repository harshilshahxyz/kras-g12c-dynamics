# KRAS G12C bound to three inhibitors

[Project overview](../../README.md) · [Analysis and reproduction instructions](https://github.com/harshilshahxyz/kras-g12c-dynamics/tree/main/studies/three-inhibitors) · [Source inventory](../../data/manifest.csv)

We compared five simulations each of KRAS G12C bound to sotorasib, divarasib or olomorasib. Two questions guided the analysis. Which parts of the protein come close to each inhibitor? When a flexible region and the whole protein pick different structural matches, how long does that disagreement last?

## How close is Lys16?

Of the residues we screened, lysine 16 showed the largest difference in contact counts at 4 Å. We measured the shortest distance between a heavy atom of Lys16 and a heavy atom of the inhibitor in each snapshot.

![Lys16 distances in 15 runs. Almost every sotorasib and divarasib snapshot falls below 4 Å. Only one olomorasib snapshot does.](lys16.png)

Each run contains 12 snapshots in time order, left to right. The dashed line marks 4 Å. [Download the 180 distances](lys16-distances.csv) or [rebuild the figure](../../studies/three-inhibitors/figure.py).

| Inhibitor | Within 4 Å | Within 4.5 Å | Within 5 Å |
| --- | ---: | ---: | ---: |
| Sotorasib | 60/60 | 60/60 | 60/60 |
| Divarasib | 59/60 | 60/60 | 60/60 |
| Olomorasib | 1/60 | 3/60 | 7/60 |

We selected Lys16 after examining the data. The remaining 15 runs for each newer inhibitor provide a way to test this observation with the cutoffs fixed in advance. The distances alone cannot establish a specific chemical interaction, binding strength or treatment effect.

## Do the switches agree with the whole protein?

For each snapshot we ranked the other 11 from its run by Cα root mean square deviation (RMSD). A single rigid alignment per pair let us compare the entire shared sequence, switch I (25–40) and switch II (58–72). A disagreement means a switch chose a different nearest neighbor from the whole protein.

| Inhibitor | Switch I | Switch II | Either switch | Either, switches excluded from alignment |
| --- | ---: | ---: | ---: | ---: |
| Sotorasib | 22/60 | 36/60 | 45/60 | 51/60 |
| Divarasib | 22/60 | 31/60 | 42/60 | 49/60 |
| Olomorasib | 30/60 | 27/60 | 44/60 | 47/60 |

A snapshot may count for both switches. In total, 131 of 180 snapshots showed at least one disagreement. Only one of the 15 runs exceeded its median for 5,800 pairs of other segments of the same lengths. Disagreement was common elsewhere in KRAS too. [Inspect each run and its controls](switch-matches.csv).

The [original sotorasib study](../replicas/README.md) found 47/60 using residues 2–166 across roughly 10 μs. Here we used the shared residues 2–165 and sampled within the first 5 μs. Both the time grid and the alignment changed. We reproduced 47/60 on the earlier grid.

## How long did disagreement persist?

We followed snapshots 4, 8 and 12 of each run for another 15 samples about 1 ns apart. We kept the original 11 candidates fixed for each window. This let us distinguish repeated disagreement from repeatedly choosing the same structures.

| Inhibitor | Began in disagreement | Still different at 15 ns | Different at every sample | Same three choices throughout |
| --- | ---: | ---: | ---: | ---: |
| Sotorasib | 10/15 | 8/10 | 2/10 | 0/10 |
| Divarasib | 13/15 | 11/13 | 4/13 | 0/13 |
| Olomorasib | 12/15 | 11/12 | 8/12 | 1/12 |
| All runs | 35/45 | 30/35 | 14/35 | 1/35 |

Among the 35 windows that started with a disagreement, 30 ended with one. Looking only at the endpoints would miss 16 windows in which the whole protein and both switches agreed at least once in between. Only one window kept all three starting choices at every sample.

In the [45-window table](switch-persistence.csv), first agreement and first change are sample offsets from 0 to 15. Blank means the event was absent through the last observation. The data cannot resolve motion between samples or establish lifetimes beyond each window.

## How did the pocket vary?

We estimated how much room a 1.4 Å probe would have near the sotorasib site in [6OIM](https://www.rcsb.org/structure/6OIM) after removing the ligand, nucleotide, ions and water from the calculation. The protein retains its bound shape. Median run estimates were 475 Å³ for sotorasib, 308 Å³ for divarasib and 496 Å³ for olomorasib. A smaller probe and a narrower region shared across the ligands preserved this ordering.

The grid boundary depends on the reference ligand and includes any open space inside that boundary. Grouping snapshots by overlap of the available grid points gave weak separation. The average silhouette was 0.09 for three groups and 0.26 for two. These groupings do not establish a particular number of long-lived states.

## How do the switches compare with crystal structures?

We aligned residues outside both switches and measured switch RMSD in Å. Each entry is the median of five run medians. Lower values indicate a closer backbone match.

| Inhibitor | RAF1, switch I | RAF1, switch II | SOS1, switch I | SOS1, switch II |
| --- | ---: | ---: | ---: | ---: |
| Sotorasib | 5.98 | 5.71 | 7.09 | 6.12 |
| Divarasib | 7.65 | 5.17 | 6.47 | 5.80 |
| Olomorasib | 10.24 | 6.08 | 6.26 | 6.41 |

Switch II was closer to the RAF1 example in all three summaries. [RAF1-bound KRAS](https://www.rcsb.org/structure/6VJJ) is wild type with a GTP analogue. [SOS1-bound KRAS](https://www.rcsb.org/structure/6EPL) is nucleotide-free G12C with additional substitutions. These distances cannot isolate a partner effect or predict binding.

In separate GDP-bound crystals, switch II of [G12C](https://www.rcsb.org/structure/4LDJ) differed by 0.36 Å from [wild type](https://www.rcsb.org/structure/4OBE) and 3.83 Å from [G12D with C118S](https://www.rcsb.org/structure/4EPR). A [second G12D structure](https://www.rcsb.org/structure/5US4) lacks positions 60–64. On the ten remaining sites, the G12C comparisons gave 3.77 and 3.83 Å for the two G12D examples. The contribution of the mutation remains uncertain because crystal packing and constructs also vary.

## Sources and scope

We selected, aligned and measured frames from [Tatu Pantsar’s sotorasib dataset](https://zenodo.org/records/3711537) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), using Full replicas 1–5. [Pantsar (2020)](https://doi.org/10.1038/s41598-020-68950-y) describes those simulations.

For [divarasib](https://zenodo.org/records/8332412) and [olomorasib](https://zenodo.org/records/8332200), we used replicas A–E of 20 from Renne Leini and Tatu Pantsar. [Leini et al. (2025)](https://doi.org/10.1038/s41598-025-07532-2) describe their starting models and original interaction analysis.

The two studies used different protocols. We rounded 390 ns sampling targets to trajectory block starts and retained recorded times. The 180 comparison snapshots and 675 additional samples give 855 distinct frames. Frames in the same simulation are correlated. All comparisons are exploratory.

[Full measurement tables](https://github.com/harshilshahxyz/kras-g12c-dynamics/tree/main/studies/three-inhibitors/results) · [Propose a follow-up](https://vogrolabs.com/research/?topic=motion#contribute)
