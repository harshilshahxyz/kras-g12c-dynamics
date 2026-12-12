# KRAS in motion

[VoGro Labs](https://vogrolabs.com/) · [3D simulator](https://vogrolabs.com/explore.html) · [Research reports](https://vogrolabs.com/research/) · [Contribute](https://vogrolabs.com/research/#contribute)

We study how KRAS G12C changes shape when an inhibitor is bound. This mutation is a [treatment target in a subset of non-small cell lung cancers](https://www.cancer.gov/about-cancer/treatment/drugs/sotorasib). Our analyses use public molecular dynamics simulations and crystal structures.

## How close do three inhibitors come to Lys16?

We compared 12 snapshots from each of 15 simulations. The shortest distance from lysine 16 to the inhibitor was within 4 Å in **60 of 60** sotorasib snapshots, **59 of 60** divarasib snapshots and **1 of 60** olomorasib snapshots.

![Lys16 distances for five runs per inhibitor. The sotorasib and divarasib measurements cluster near 3 Å. Most olomorasib measurements exceed 5 Å.](docs/three-inhibitors/lys16.png)

Each dot is one snapshot. Within a run, time increases from left to right. The dashed line marks 4 Å. [View all 180 distances](docs/three-inhibitors/lys16-distances.csv).

We found this pattern by comparing many residues. A useful next test is to repeat the Lys16 comparison on the 15 unused runs each for divarasib and olomorasib. The two source studies used different simulation protocols. Proximity alone cannot tell us how well a drug works.

[Three-inhibitor study](docs/three-inhibitors/README.md) · [Code and reproducibility](https://github.com/harshilshahxyz/kras-g12c-dynamics/tree/main/studies/three-inhibitors) · [Data sources](data/README.md)

## Do flexible regions keep the same match?

For each snapshot we found the closest structure in its run. We repeated the comparison using only switch I or switch II, two flexible regions of KRAS.

| Analysis | At least one switch chose a different match |
| --- | ---: |
| [Twelve selected sotorasib structures](docs/analysis.md) | 10 of 12 |
| [Five sotorasib simulations over roughly 10 μs](docs/replicas/README.md) | 47 of 60 |
| [Three inhibitors within the first 5 μs](docs/three-inhibitors/README.md) | 131 of 180 |

Other regions of the same lengths also changed matches frequently. The three-inhibitor study used a shorter time window and the 164 residues shared by all three systems. Its sotorasib count was 45 of 60. The two analyses share source trajectories.

We then followed [45 short windows](docs/three-inhibitors/switch-persistence.csv) at roughly 1 ns intervals. Of 35 windows that began with a disagreement, 30 ended with one. Only 14 showed disagreement at every sample. **Just one kept the same three matches throughout.**

[Compare the runs](docs/three-inhibitors/switch-matches.csv) · [Original five-run analysis](scripts/compare_replicas.py) · [SimpleFold2 comparison at VoGro Labs](https://vogrolabs.com/simplefold2/)

## Adolescent smoking and vaping

This separate public health project uses survey summaries. It cannot link smoking or vaping to KRAS mutations or estimate individual cancer risk.

We compare when teens report first trying cigarettes, smoked cannabis and nicotine vapes. We also examine how use changes over time. In [10 Los Angeles area high schools](https://pmc.ncbi.nlm.nih.gov/articles/PMC8851564/), the share of students reporting past-month nicotine vaping fell from 5.7% to 4.4% and then rose to 7.5%. Those percentages cannot tell us whether the same students stopped and restarted.

We modeled three possible paths over 30 months. All three follow the same pattern for 16 months. In one scenario, use dips and briefly spikes above the previous plateau. Even with that spike, the total comes to **25 fewer days of use** than if use had stayed level. We chose the timing and size of these changes to explore the question.

[Full study and six figures](docs/adolescent-use/README.md) · [Reported figures and simulated data](docs/adolescent-use/tables/) · [Simulation code](scripts/adolescent_use.py) · [Plotting code](scripts/plot_adolescent_use.py)

## How to contribute

[Suggest an experiment or share a result](https://vogrolabs.com/research/#contribute). Include your question, the comparison you would make and the outcome that would change your mind. For code or data corrections, [open an issue](https://github.com/harshilshahxyz/kras-g12c-dynamics/issues) with the file, row or command that needs attention.

## Citation and reuse

[![Zenodo DOI for v1.0.0](https://zenodo.org/badge/DOI/10.5281/zenodo.25122331.svg)](https://doi.org/10.5281/zenodo.25122331) · [GitHub release v1.0.0](https://github.com/harshilshahxyz/kras-g12c-dynamics/releases/tag/v1.0.0)

The three-inhibitor analysis was added after v1.0.0. Cite the commit you use for this work. The archived release covers the earlier analyses.

> Shah, H. (2026). *KRAS G12C Dynamics and Adolescent Substance Use* (v1.0.0) [Software]. Zenodo. [10.5281/zenodo.25122331](https://doi.org/10.5281/zenodo.25122331)

The [project DOI](https://doi.org/10.5281/zenodo.25122330) covers all versions. [Citation metadata](CITATION.cff) is available for reference managers. When reusing an analysis, please also cite the studies that provided the data.

- **Code** — Harshil Shah’s original code is available under the [MIT License](LICENSE).
- **Figures and writing** — Harshil Shah’s original figures and writing are licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Credit Harshil Shah, link to the source and license, and indicate any changes.
- **Third-party material** — The original terms and credits apply to external data and other contributions. See the [simulation sources](data/README.md), [figure credits](docs/analysis.md#figure-credits), [sampled coordinate attribution](docs/replicas/README.md#credit) and [adolescent study sources](docs/adolescent-use/README.md#what-the-studies-measured).

Maintained by [Harshil Shah](https://github.com/harshilshahxyz).
