# Simulation data and reuse

Our [inventory](manifest.csv) covers 76 files totaling 106.8 GB across three Zenodo deposits. Each entry records the path relative to `data/raw/`, the DOI, version, file size in bytes and original MD5 checksum.

The [first analysis](../docs/analysis.md) uses 12 representative structures from the sotorasib record. The [five-replica comparison](../docs/replicas/README.md) adds 180 sampled frames from the same study. We include centered alpha-carbon coordinates for offline reproducibility. The full trajectories remain outside the repository.

The [three-inhibitor study](../docs/three-inhibitors/README.md) uses 855 frames across 15 runs. Its 60 sotorasib comparison snapshots overlap the earlier sample. We include computed distances, counts, structural comparisons and SHA-256 fingerprints of the selected inputs. The analysis reads partial ZIP members by HTTP byte range. These checks cannot verify the MD5 checksum of an entire archive.

## Sources

| Deposit | Contents | File count | Total size |
| --- | --- | ---: | ---: |
| [Sotorasib · v1.0.2](https://zenodo.org/records/3711537) | Trajectories, topologies, structures, movies and a PyMOL session | 34 | 29.6 GB |
| [Divarasib · v1.0.1](https://zenodo.org/records/8332412) | Trajectories and WaterMap output | 21 | 39.9 GB |
| [Olomorasib · v1.0.0](https://zenodo.org/records/8332200) | Trajectories and WaterMap output | 21 | 37.3 GB |

Tatu Pantsar released the [sotorasib data](https://doi.org/10.5281/zenodo.3711537) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We describe the transformations for the [12 representative structures](../docs/analysis.md#figure-credits) and the [trajectory samples](../docs/replicas/README.md#data-and-validation) separately.

[Leini et al. (2025)](https://doi.org/10.1038/s41598-025-07532-2) describe the divarasib and olomorasib data as freely available. Neither record lists an explicit reuse license. We provide their file metadata and our derived measurements. We do not distribute their original coordinates, topologies or trajectories. Access to [Desmond software](https://www.deshawresearch.com/resources.html) is licensed separately.

## File verification

The [offline checker](../scripts/check_data.py) compares each matching local file with its recorded size and checksum. Missing files are optional, so a partial dataset can be checked independently. Files with an unexpected size or checksum cause a nonzero exit status.

The command `python3 scripts/check_data.py` runs from the repository root with Python 3.9 or newer and uses the standard library. Git excludes local inputs in `data/raw/`, intermediate files in `data/processed/` and generated results in `results/`.

[Project overview](../README.md) · [Analysis and reproduction commands](../docs/analysis.md#validation-and-reproducibility)
