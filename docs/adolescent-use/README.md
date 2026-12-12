# When teens first try cigarettes, smoked cannabis and nicotine vapes

[Project overview](../../README.md) · [Published tables and model output](tables/) · [Model](../../scripts/adolescent_use.py) · [Figures](../../scripts/plot_adolescent_use.py)

**When do teens first report using each product, and what might happen after several months of frequent use?**

In one Los Angeles cohort, the share of students who reported nicotine vaping dipped and rose again. In a separate Bay Area study, teens who already used e-cigarettes reported more days of use one year later. Neither study establishes a fixed sequence for individual teens. We use three hypothetical paths to explore why a brief dip can lead to very different totals.

This study uses published group summaries. The [KRAS analysis](../replicas/README.md) uses separate protein simulations. Neither dataset connects an individual’s product use with their KRAS status or health outcomes.

## What the studies measured

### 1 · First use by product

![First-use ages reported by selected teens who had used cannabis](figures/01-first-use.png)

[Knapp et al., Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6408312/) reported mean ages of **13.1 years for cigarettes**, **13.8 for smoking cannabis** and **14.5 for vaping nicotine**. Researchers recruited 2,630 U.S. adolescents ages 14–18 online. All had already tried cannabis. Each average covers only respondents who reported trying that product. The lines show one standard deviation on each side of each mean, which describes variation across respondents.

These retrospective ages do not establish national starting ages, the onset of regular use or a sequence that any given teen followed. Teens who start later than the interview cannot report that future event. Smoking cannabis was a separate question from vaping or eating it. The study does not establish exclusive use of cannabis flower.

### 2 · U.S. estimates by age group

![US 2025 percentages for first use in the past year and any use in the past month](figures/02-us-age-groups.png)

Across U.S. ages 12–17, an estimated **1.4%** first tried cigarettes, **2.4%** first tried cannabis in any form, and **3.8%** first vaped nicotine in the preceding year. The denominator for each percentage includes everyone in that age group. The age categories refer to age at interview. They cannot pinpoint the exact age of first use. These are survey estimates with sampling uncertainty. No significance tests between products or age groups were performed here.

Sources from the 2025 National Survey on Drug Use and Health (NSDUH) include [Tables 4.1B–4.3B for initiation](https://www.samhsa.gov/data/sites/default/files/reports/rpt57152/2025-nsduh-detailed-tabs/2025-nsduh-detailed-tables-sect4pe.htm), [Table 1.7B for cannabis](https://www.samhsa.gov/data/sites/default/files/reports/rpt57152/2025-nsduh-detailed-tabs/2025-nsduh-detailed-tables-sect1pe.htm) and [Tables 2.4B and 2.7B for cigarettes and nicotine vaping](https://www.samhsa.gov/data/sites/default/files/reports/rpt57152/2025-nsduh-detailed-tabs/2025-nsduh-detailed-tables-sect2pe.htm). Respondents can use more than one product.

Among 12–17-year-olds who used cannabis in the past year, 79.5% reported smoking it at least once. [SAMHSA, Table A.14B](https://www.samhsa.gov/data/sites/default/files/reports/rpt57150/2025-nsduh-annual-national-html/2025-nsduh-annual-national.htm). Some used multiple methods. This proportion cannot tell us which method teens used first.

**Frequent use has different definitions.** Among past-month users aged 12–17 of each respective product, 40.7% of nicotine vapers and 36.8% of cannabis users reported use on at least 20 days. For cigarettes, 1.9% smoked on all 30 days. That stricter threshold prevents a direct three-product comparison. See [NSDUH Table 9.39B](https://www.samhsa.gov/data/sites/default/files/reports/rpt57152/2025-nsduh-detailed-tabs/2025-nsduh-detailed-tables-sect9pe.htm) and [Appendix A](https://www.samhsa.gov/data/sites/default/files/reports/rpt57152/2025-nsduh-detailed-tabs/2025-nsduh-detailed-tables-appa.htm). A single month cannot establish sustained use.

### 3 · A dip and rebound in one school cohort

![Los Angeles school cohort from grade 11 to grade 12](figures/03-high-school-trends.png)

[Lanza et al., Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8851564/) followed students at 10 Los Angeles area high schools. The share reporting any past-month nicotine vaping fell from 5.7% to 4.4%, then rose to 7.5%. The final increase was **3.1 percentage points**. The share reporting combustible cannabis rose across the four surveys. The researchers counted blunts separately.

Who responded varied by term. A change in group prevalence can reflect new starters, stopping, restarting or changes in participation. The percentages alone cannot identify which students changed their behavior. The CSV preserves the published counts and percentages. The article reports 130 cigarette smokers among 3,188 respondents at the first wave and prints 4.0%, while simple division rounds to 4.1%. We retained the published percentage.

### 4 · Follow-up after teens were already vaping

![Bay Area teens' days of e-cigarette use and share reporting daily use at three visits](figures/04-vaping-follow-up.png)

[Vogel et al., Table 1 and results](https://pmc.ncbi.nlm.nih.gov/articles/PMC6538303/) enrolled 173 San Francisco Bay Area teens aged 13–18 who had used e-cigarettes at least 10 times and in the past month. At enrollment, six months and twelve months, mean reported use in a typical month was **15.4, 15.0 and 19.6 days**. The authors found evidence of an increase from enrollment to one year. The small six-month difference was inconclusive.

The [published table](https://escholarship.org/content/qt7j19f24m/qt7j19f24m_noSplash_f09b91498cd864b3f43ac2e79d78bc0f.pdf#page=3) measures e-cigarette use. We cannot assume every device contained nicotine. Follow-up participation varied, and visit counts may exceed the number who answered an individual question. The chart uses the published percentages. The study began after first use and does not show what happened month by month.

## What we simulated

### 5 · Age alignment

![Illustrative monthly frequency over 30 months for each product](figures/05-age-simulation.png)

We aligned three separate examples to the first-use averages in Figure 1. Every product uses the same hypothetical shape so any shift along the age axis comes solely from the starting age. The examples do not represent one teenager using all three products, and they do not rank products by speed of progression.

### 6 · Three paths after frequent use

![Across 30 simulated months the steady path totals 486 days of use, the rebound 461 and the drop to zero 242](figures/06-three-paths.png)

Our unit is a day with any use of one product. Month 1 includes first use. Each model month spans 30 days. For the illustrative ages we count 12 model months per year. A teen could also try a product once and stop. These three examples specifically explore the subset of scenarios that reach frequent use.

- **Shared rise.** For month m, set u to (m − 1) / 11, bounded between 0 and 1. Round 1 + 19 × (3u² − 2u³) to the nearest whole day. This produces an accelerating rise that slows near the plateau. Rounding produces 20 days in months 11–16.
- **No dip.** Frequency stays at 20 days per month. Across 900 days, the total is 486 days of use.
- **Rebound.** Months 17–22 have 15, 7, 7, 24, 22 and 20 days of use. The remaining months stay at 20. The total is 461 days, 25 fewer than the steady path even with a temporary spike.
- **Drop to zero.** Months 17–23 have 15, 7, 7, 4, 2, 1 and 0 days, followed by zeros. The total is 242 days.

We chose the curve, plateau, timing and size of each change. The model has no fitted transition probabilities. It cannot estimate how common these paths are. A day of use conveys no dose, number of sessions, potency or inhaled volume. These totals cannot estimate dependence, lung damage or cancer risk.

## How we could test the rebound hypothesis

A longitudinal analysis could follow the same respondents with product-specific monthly records, distinguishing smoking cannabis flower from vaping cannabis, edibles and blunts. As one proposed definition, flag three consecutive months with use on at least 20 days per month, then two months with use on at most 10 days. Estimate the proportion returning to at least 20 days within the following three months and separately count those reporting zero use. The denominator would be respondents who experienced the defined dip and completed all three follow-up months. Report missing visits separately and check whether the results change under other thresholds. These definitions are research choices. The published summaries here cannot answer that question.

## Data and reproducibility

| Data | Unit | Basis |
| --- | --- | --- |
| [Reported ages](tables/reported-onset.csv) | Years at first use | Knapp et al., Table 2 |
| [National estimates](tables/us-2025.csv) | Percentage of everyone in each age group | 2025 NSDUH, sections 1, 2 and 4 |
| [Frequent use](tables/frequency-2025.csv) | Percentage of past-month users at each product’s stated threshold | 2025 NSDUH, Table 9.39B |
| [Los Angeles high schools](tables/los-angeles-high-schools.csv) | Past-month use by school term | Lanza et al., Table 1 |
| [Bay Area follow-up](tables/bay-area-ecigarettes.csv) | Mean days and daily use at three visits | Vogel et al., Table 1 |
| [Hypothetical paths](tables/scenarios.csv) | Days per 30-day period and cumulative days | Our simulation |

Only the last table contains simulated data. Its 270 rows describe three products × three paths × 30 months. They represent repeated model values, so they cannot be counted as 270 participants.

<details>
<summary>Reproducing the tables and figures</summary>

The model uses the Python standard library and the reported mean ages. The plotting script uses the same NumPy and Matplotlib dependencies as the KRAS analysis. Both run offline after installation. We ran these commands from the repository root with Python 3.11.

```sh
python3 -m pip install -r requirements-analysis.txt
python3 -m scripts.adolescent_use
python3 -m scripts.plot_adolescent_use
python3 -m unittest discover -s tests -v
```

The scripts write the modeled CSV to `results/tables/adolescent-use/` and the six graphs to `results/figures/adolescent-use/`. The observed tables are transcribed from the cited publications and stay unchanged. The [tests](../../tests/test_adolescent_use.py) compare the regenerated paths with the published CSV and check the monthly values and cumulative totals.

</details>
