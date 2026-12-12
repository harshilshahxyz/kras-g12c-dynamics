![KRAS G12C Dynamics — the KRAS protein in blue and teal with sotorasib in orange, rendered from PDB 6OIM](docs/figures/kras-g12c.png)

We're studying how **KRAS G12C changes shape when an inhibitor is bound**. This mutation is a [treatment target in a subset of non-small cell lung cancers](https://www.cancer.gov/types/lung/hp/non-small-cell-lung-treatment-pdq). Our independent, non-commercial project uses published molecular dynamics simulations to study the flexible parts of the protein.

## What a whole-protein comparison can miss

[**Tatu Pantsar's 2020 study**](https://doi.org/10.1038/s41598-020-68950-y) identified four states of sotorasib-bound KRAS and shared three snapshots of each.

**Does each snapshot keep its closest match when we look only at the flexible regions known as switch I and switch II?**

We aligned all 66 pairs of snapshots. For each snapshot, we found its closest match across the protein and then repeated the comparison using each switch region separately.

**10 of the 12 snapshots had a different closest match in at least one switch region.** Five changed for switch I and eight for switch II. Three changed for both.

![Closest matches changed for five snapshots in switch I and eight in switch II. Filled dots mark a different match from the whole-protein comparison.](docs/figures/closest.png)

For example, snapshot `S3_03` most closely resembled `S3_01` overall. Its closest match was `S4_03` in switch I and `S3_02` in switch II.

The exact count depends on how the structures are aligned. When we excluded both switches from the alignment, **11 of 12** changed matches. These are selected snapshots from one study. They show how the choice of region affects structural comparisons and cannot establish how well a drug works in patients.

[Methods and validation](docs/analysis.md) · [Closest matches](docs/closest.csv) · [All 66 pairs](docs/sotorasib-rmsd.csv) · [Analysis code](scripts/compare_snapshots.py)

## Three inhibitors, two simulation studies

![Chemical structures of sotorasib, divarasib and olomorasib drawn from PubChem records](docs/figures/inhibitors.png)

| Inhibitor | Simulation data | Our progress |
| --- | --- | --- |
| **Sotorasib** · AMG 510 | [Pantsar, 2020](https://zenodo.org/records/3711537) | 12 representative structures compared |
| **Divarasib** · GDC-6036 | [Leini & Pantsar, 2023](https://zenodo.org/records/8332412) | Files catalogued |
| **Olomorasib** · LY3537982 | [Leini & Pantsar, 2023](https://zenodo.org/records/8332200) | Files catalogued |

Our next question is whether the same pattern holds across independent sotorasib simulations. We're keeping that question separate from comparisons across inhibitors, where differences in simulation design could affect the results.

[Related research](docs/analysis.md#related-research) · [Dataset inventory](data/manifest.csv) · [Sources and reuse](data/README.md) · [Figure credits](docs/analysis.md#figure-credits)

Maintained by [Harshil Shah](https://github.com/harshilshahxyz).
