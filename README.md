![KRAS G12C Dynamics — the KRAS protein in blue and teal with sotorasib in orange, rendered from PDB 6OIM](docs/figures/kras-g12c.png)

# KRAS G12C dynamics and adolescent substance use

[![Zenodo DOI for v1.0.0](https://zenodo.org/badge/DOI/10.5281/zenodo.25122331.svg)](https://doi.org/10.5281/zenodo.25122331) · [GitHub release v1.0.0](https://github.com/harshilshahxyz/kras-g12c-dynamics/releases/tag/v1.0.0)

We study how KRAS G12C changes shape and how often adolescents report smoking or vaping. Both projects examine what we can learn from snapshots of a process that changes over time. Our research is independent and non-commercial.

| Study | Question | Evidence |
| --- | --- | --- |
| [KRAS G12C](docs/replicas/README.md) | When two protein structures look similar overall, do their flexible regions also match? | Five published simulations of sotorasib-bound KRAS |
| [Adolescent smoking and vaping](docs/adolescent-use/README.md) | How much does a rebound after a dip change the total days of use? | U.S. survey summaries and three hypothetical scenarios |

The survey summaries and protein simulations have no shared participants or measurements. We cannot use these studies to attribute a mutation to a product or predict an individual's cancer risk.

## Five simulations of sotorasib-bound KRAS

KRAS G12C is a [treatment target in a subset of non-small cell lung cancers](https://www.cancer.gov/types/lung/hp/non-small-cell-lung-treatment-pdq). We study how the protein changes shape when an inhibitor is bound.

We sampled 12 frames from each of five [published simulations](https://zenodo.org/records/3711537). Within each run, we found the most similar partner for every frame using 165 backbone positions across the protein. We then repeated the comparison for switch I and switch II separately.

In **47 of 60 frames**, at least one switch picked a different partner. To see whether that pattern was specific to the switches, we repeated the comparison with 5,950 other pairs of segments of the same lengths.

![Switch regions picked a different closest match in 9, 9, 12, 8 and 9 frames out of 12 across five runs. Median counts for length-matched controls were 12, 12, 12, 11 and 12.](docs/figures/replicas.png)

**The switches did not stand out by this measure.** The median control count exceeded the switch count in four runs and tied it in the fifth. Comparing a short segment with the whole protein can change the ranking even outside the switches.

Our [earlier comparison of 12 selected structures](docs/analysis.md) found a change in 10 of 12 examples. The five runs show why that count alone cannot tell us whether the switches behave unusually. We also measured how much closer the new matches were and found that the size of the improvement varied with sampling time.

[Results and controls](docs/replicas/README.md) · [Run summaries](docs/replicas/replicas.csv) · [Frame-level matches](docs/replicas/replica-matches.csv) · [Analysis code](scripts/compare_replicas.py)

## Three inhibitors, two simulation studies

![Chemical structures of sotorasib, divarasib and olomorasib drawn from PubChem records](docs/figures/inhibitors.png)

| Inhibitor | Simulation data | Our progress |
| --- | --- | --- |
| **Sotorasib** · AMG 510 | [Pantsar, 2020](https://zenodo.org/records/3711537) | 5 runs sampled, plus 12 published examples |
| **Divarasib** · GDC-6036 | [Leini & Pantsar, 2023](https://zenodo.org/records/8332412) | Files catalogued |
| **Olomorasib** · LY3537982 | [Leini & Pantsar, 2023](https://zenodo.org/records/8332200) | Files catalogued |

Our next question is whether local differences persist across consecutive frames. Our current samples are too far apart to answer it. These structural comparisons cannot establish how well an inhibitor works in patients.

[Related research](docs/analysis.md#related-research) · [KRAS dataset inventory](data/manifest.csv) · [Sources and reuse](data/README.md) · [Figure credits](docs/analysis.md#figure-credits)

## Adolescent smoking and vaping

We compare when teens report first trying cigarettes, smoked cannabis and nicotine vapes. We also examine how use changes over time. In [10 Los Angeles area high schools](https://pmc.ncbi.nlm.nih.gov/articles/PMC8851564/), the share of students reporting past-month nicotine vaping fell from 5.7% to 4.4% and then rose to 7.5%. Those percentages cannot tell us whether the same students stopped and restarted.

We modeled three possible paths over 30 months. All three follow the same pattern for 16 months. In one scenario, use dips and briefly spikes above the previous plateau. Even with that spike, the total comes to **25 fewer days of use** than if use had stayed level. We chose the timing and size of these changes to explore the question.

![Three hypothetical paths over 900 days. The steady path totals 486 days of use, the rebound totals 461, and the drop to zero totals 242.](docs/adolescent-use/figures/06-three-paths.png)

[Full study and six figures](docs/adolescent-use/README.md) · [Reported figures and simulated data](docs/adolescent-use/tables/) · [Simulation code](scripts/adolescent_use.py) · [Plotting code](scripts/plot_adolescent_use.py)

## Citation and reuse

> Shah, H. (2026). *KRAS G12C Dynamics and Adolescent Substance Use* (v1.0.0) [Software]. Zenodo. [10.5281/zenodo.25122331](https://doi.org/10.5281/zenodo.25122331)

The citation above identifies the exact release. The [project DOI](https://doi.org/10.5281/zenodo.25122330) covers all versions. [Citation metadata](CITATION.cff) is available for reference managers. When reusing an analysis, please also cite the studies that provided the data.

- **Code** — Harshil Shah’s original code is available under the [MIT License](LICENSE).
- **Figures and writing** — Harshil Shah’s original figures and writing are licensed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Credit Harshil Shah, link to the source and license, and indicate any changes.
- **Third-party material** — The original terms and credits apply to external data and other contributions. See the [simulation sources](data/README.md), [figure credits](docs/analysis.md#figure-credits), [sampled coordinate attribution](docs/replicas/README.md#credit) and [adolescent study sources](docs/adolescent-use/README.md#what-the-studies-measured).

Maintained by [Harshil Shah](https://github.com/harshilshahxyz).
