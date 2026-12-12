![KRAS G12C Dynamics — the KRAS protein in blue and teal with sotorasib in orange, rendered from PDB 6OIM](docs/figures/kras-g12c.png)

We're studying how **KRAS G12C changes shape when an inhibitor is bound**. This mutation is a [treatment target in a subset of non-small cell lung cancers](https://www.cancer.gov/types/lung/hp/non-small-cell-lung-treatment-pdq). Our independent, non-commercial project uses published molecular dynamics simulations to study the flexible parts of the protein.

## Five simulations of sotorasib-bound KRAS

**Does the closest match for a whole protein also match its two flexible switch regions?**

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

[Related research](docs/analysis.md#related-research) · [Dataset inventory](data/manifest.csv) · [Sources and reuse](data/README.md) · [Figure credits](docs/analysis.md#figure-credits)

Maintained by [Harshil Shah](https://github.com/harshilshahxyz).
