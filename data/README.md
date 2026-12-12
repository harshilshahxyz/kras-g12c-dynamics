# Working with the simulation data

The [inventory](manifest.csv) lists the 76 files in three Zenodo records. Each row includes the path relative to `data/raw/`, the source DOI, record version, exact byte count and MD5 checksum supplied by Zenodo. Sizes in the [project overview](../README.md) cover every file in each record, including supplementary material.

## Sources and reuse

| Record | Contents | Reuse information |
| --- | --- | --- |
| [Sotorasib · v1.0.2](https://zenodo.org/records/3711537) | Desmond trajectories and topologies, structures, movies and a PyMOL session | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Tatu Pantsar, link the record and license, and identify any changes when sharing adapted material. |
| [Divarasib · v1.0.1](https://zenodo.org/records/8332412) | Desmond trajectories and WaterMap output | No explicit reuse license listed on the record. |
| [Olomorasib · v1.0.0](https://zenodo.org/records/8332200) | Desmond trajectories and WaterMap output | No explicit reuse license listed on the record. |

[Leini et al. (2025)](https://doi.org/10.1038/s41598-025-07532-2) describe both the divarasib and olomorasib datasets as freely available. The article's license does not explicitly cover those separate deposits. Confirm the terms with the authors before redistributing files or publishing adapted material from those records.

Access to the [Desmond software](https://www.deshawresearch.com/resources.html) is licensed separately.

## Verify one file

To try the checker with a small input, use the `6oim_min.pdb` structure (about 228 kB) from the [sotorasib record](https://zenodo.org/records/3711537).

1. From the repository root, run `mkdir -p data/raw/sotorasib`.
2. Save the file as `data/raw/sotorasib/6oim_min.pdb`, keeping the original filename.
3. Run `python3 scripts/check_data.py`. If this is the only download, the expected result is `Verified 1 of 1 local files. Skipped 75 absent files.`

For additional files, follow the paths in the inventory. The checker reads only local files with matching names. It skips missing entries and ignores unlisted files. A size or checksum mismatch returns a nonzero exit code. Check the filename and source version, then download a fresh copy if needed.

## Keep the originals separate

- Keep original archives intact in `data/raw/` so they can be verified again.
- Put extracted or transformed files in `data/processed/`. Record the source DOI, replica, software version and processing steps alongside each analysis.
- Save generated figures and tables under `results/`. Git ignores local data and generated outputs by default. Review notebook outputs before committing them.
