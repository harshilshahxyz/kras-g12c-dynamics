# KRAS G12C Dynamics

**How does the shape of KRAS G12C change over time when it is bound to different inhibitors?**

This independent, non-commercial research project aims to visualize KRAS G12C motion in published Desmond molecular dynamics simulations. The focus is on three inhibitors relevant to non-small cell lung cancer research.

The [dataset inventory](data/manifest.csv) and an offline file checker are ready. Trajectory analysis and visualizations are planned.

## Source datasets

| Inhibitor | Compound ID | Zenodo record | Files | Size |
| --- | --- | --- | ---: | ---: |
| Sotorasib | AMG 510 | [Pantsar, 2020](https://doi.org/10.5281/zenodo.3711537) | 34 | 29.6 GB |
| Divarasib | GDC-6036 | [Leini & Pantsar, 2023](https://doi.org/10.5281/zenodo.8332412) | 21 | 39.9 GB |
| Olomorasib | LY3537982 | [Leini & Pantsar, 2023](https://doi.org/10.5281/zenodo.8332200) | 21 | 37.3 GB |

The repository tracks file metadata only. The [data guide](data/README.md) covers source licenses, local storage and how to verify individual downloads.

## Get started

Run the checker from the repository root with Python 3.9 or newer. It uses the standard library and works offline without Desmond.

```sh
python3 scripts/check_data.py
```

On a fresh checkout, expect this output.

```text
Zenodo inventory: 76 files, 106.8 GB
No matching files in data/raw/. No files were verified.
```

Once you have files in `data/raw/`, run the same command to compare their sizes and checksums with Zenodo's records. You can work with a single file at a time.

## First analysis milestone

Start with the sotorasib trajectories from [Pantsar (2020)](https://doi.org/10.1038/s41598-020-68950-y). The first planned figure will show how far each replica's protein backbone moves from its starting structure over time. The two simulation setups, `Full` and `NAc`, will be plotted separately.

Before comparing inhibitors, document differences in protein constructs, simulation conditions and sampling across the sotorasib study and [Leini et al. (2025)](https://doi.org/10.1038/s41598-025-07532-2). Those differences can also affect the observed motion.

## Repository layout

| Directory | Purpose |
| --- | --- |
| [`data/`](data/) | Source inventory, local downloads and processed data |
| [`notebooks/`](notebooks/) | Exploratory analyses |
| [`src/kras_g12c_dynamics/`](src/kras_g12c_dynamics/) | Reusable analysis and visualization code |
| [`scripts/`](scripts/) | Command-line utilities |
| [`results/`](results/) | Local figures and tables |
| [`tests/`](tests/) | Checks for the inventory and file verifier |

Run the tests with `python3 -m unittest discover -s tests -v`.

Maintained by [Harshil Shah (@harshilshahxyz)](https://github.com/harshilshahxyz).
