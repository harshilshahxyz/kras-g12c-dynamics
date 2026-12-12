# Reproducing the three-inhibitor comparison

[Study and findings](../../docs/three-inhibitors/README.md) · [Results](results/) · [Input fingerprints](results/inputs.csv)

## Offline check and interactive report

Start at the repository root with Python 3.11. The HTML report embeds the measured values. Open the resulting local file to explore individual windows, contact cutoffs and pocket measurements.

```sh
cd studies/three-inhibitors
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python validate.py
python report.py
python figure.py
```

The report is written to `KRAS-three-inhibitors.html`. The plot in [the study](../../docs/three-inhibitors/README.md) uses all 180 minimum Lys16–ligand heavy-atom distances, including values above 5 Å. The renderer reads [the distance table](../../docs/three-inhibitors/lys16-distances.csv) directly.

## Recompute from public sources

From the same directory, allow about 1 GB for inputs and the cache. Use a clean checkout and normal Python with assertions enabled. This replaces derived measurements. The collector reads selected ranges of large ZIPs and can resume after interruption. The analysis retrieves PDB files from RCSB and checks the input hashes before writing any measurements. If files differ, review the source revision before comparing results.

```sh
python collect.py
python analyze.py
python summarize.py
python validate.py ../../docs/replicas/backbones.npz
python report.py
python figure.py
git diff -- results ../../docs/three-inhibitors
```

The optional backbone check reproduces the original 47/60 comparison with 165 Cα sites and checks each of the 60 resampled sotorasib anchors against the archived data. Numerical libraries and fonts may cause small differences between systems. The original calculation reused available sotorasib input prefixes from the [five-run study](../../docs/replicas/README.md) and extended them from Zenodo. The collector here obtains all required inputs directly.

## Sampling and integrity

- Sotorasib uses all five Full replicas from [Tatu Pantsar, Zenodo 3711537](https://zenodo.org/records/3711537), version 1.0.2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Pantsar 2020](https://doi.org/10.1038/s41598-020-68950-y). We sampled and aligned coordinates and derived geometry and match measurements.
- Divarasib (GDC-6036) and olomorasib (LY3537982) use the first five alphabetical replicas A–E of 20 per compound from [Renne Leini and Tatu Pantsar, dataset I](https://zenodo.org/records/8332412) and [dataset II](https://zenodo.org/records/8332200). See [Leini et al. 2025](https://doi.org/10.1038/s41598-025-07532-2) for their original simulations and published interaction analysis. We do not redistribute raw trajectories. The [MIT license](../../LICENSE) covers analysis code. Original sources retain their own terms.
- The collector reads the [repository inventory](../../data/manifest.csv). The collector indexes ZIP central directories, checks HTTP ranges, and verifies CRC32 of complete topology and index members extracted from downloads. Partial frame members cannot be checked against full-file ZIP CRCs or archive MD5s. results/inputs.csv records SHA-256 of the exact local inputs. The DTR reader requires block zero for initialization. Zero is excluded from analysis.
- Each run has 12 anchor samples covering approximately the first 5 μs. Round nominal 390 ns multiples to the nearest DTR block start, ties up. Block strides are 260, 242 and 259 records respectively. Read actual times in ps and report ns. Anchors 4, 8 and 12 each begin a 16-sample window. Thus 15 × (12 + 3 × 15) = 855 unique frames. Dense additions never enter the 180-anchor comparisons or cluster training. The grids are approximate and uneven. Frames are correlated, so the 5 runs per compound provide the relevant replication.
- Cα traces use shared residues 2–165. Correct periodic jumps by minimum images in orthorhombic boxes. Reconstruct protein heavy atoms from the residue Cα and ligand heavy atoms from Cys12 Cα. Validate residue order, sequence with histidine protonation labels collapsed, protein heavy atom count, indexing, local distances, timestamps, Cys12 sulfur to nearest ligand heavy atom and window coverage. The CMS reader targets these specific topologies, with the protein and ligand in the first 4,000 atoms.

## Measurements and files in results/

- replicas.csv and nearest.csv contain Kabsch comparisons. Each pair has a single proper rigid fit on all 164 Cα sites or the 133 outside Switch I (25–40) and II (58–72). RMSD is the square root of mean squared distance on selected sites, in Å. Choose the lowest RMSD for each region among 11 other anchors from that run. A tie takes the earliest index. Gain is regional RMSD for the global choice minus the best regional RMSD. Gap is runner-up minus best. Control medians use all 5,800 ordered, non-overlapping contiguous 16- and 15-site pairs outside both switches on the all-site fit. These controls overlap one another and are descriptive.
- persistence.csv tracks the same 11 candidates for a full window excluding its anchor. Lag 0 is the starting sample. Blank first loss means no observed loss through 15 ns. A 0 means the condition was absent at the start. The triplet is the ordered whole/I/II neighbor identities. Individual switch loss also counts a return to agreement with the global choice. Drift in nearest.csv compares each frame to its own anchor after an all-site fit. No sub-ns behavior or long-term lifetimes can be inferred.
- contacts.csv stores all anchor residue–inhibitor minimum heavy-atom distances up to 5 Å. An omitted pair is farther away. contact_counts.csv and contact_totals.csv give counts at 4, 4.5 and 5 Å for residues ever within 5 Å. Chemical contact types and water bridges are not assigned.
- geometry.csv records all 855 frames. After a fit to 6OIM on 130 shared non-switch Cα sites, evaluate 2,335 grid points at 0.75 Å spacing within 3 Å of a MOV heavy atom and 6 Å of a Switch II heavy atom in 6OIM chain A. Retain points at least a van der Waals radius plus probe radius away from each protein heavy atom. Radii in Å are C 1.70, N 1.55, O 1.52, S 1.80. Multiply surviving count by 0.75³ for the local accessible-volume proxy. The inhibitor, water, GDP and ions do not block the grid. This measure includes any accessible exterior or disconnected voids in the region and depends on a sotorasib-defined boundary. It is not an absolute pocket volume. Axis lengths are RMS spreads along principal axes of available points. Sensitivity uses a smaller probe (1.2 vs 1.4 Å) or the 1,969-point subset within 3 Å of any ligand heavy atom in at least 90 of 180 aligned anchors.
- clusters.csv and medoids.csv describe k-medoids on Jaccard distance between open grid masks of anchors, using a deterministic greedy build and improving swaps. Anchor groups are ordered by medoid volume within each solution. Dense frames inherit nearest group. Group labels are local to each solution. We tried k of 2, 3 and 4. ARI is the adjusted Rand index against the three-group assignment. The three-group display is an exploratory visualization. Cluster overlap, source protocols and region choice limit interpretation.
- references.csv and reference_medians.csv compare each drug anchor with six crystals after fitting 130 non-switch positions, excluding unresolved 105–107 of 6OIM. variants.csv refits the GDP comparison on all 133 non-switch positions. RMSDs use the same fit throughout a given pair. No local refit. Chain IDs follow PDB codes. RCSB entries are [6OIM](https://www.rcsb.org/structure/6OIM) chain A (G12C plus C51S/C80L/C118S), [6VJJ](https://www.rcsb.org/structure/6VJJ) A, [6EPL](https://www.rcsb.org/structure/6EPL) R (additional C118S/D126E/T127S/K128R), [4OBE](https://www.rcsb.org/structure/4OBE) A/B, [4LDJ](https://www.rcsb.org/structure/4LDJ) A, [4EPR](https://www.rcsb.org/structure/4EPR) A and [5US4](https://www.rcsb.org/structure/5US4) A. The last two carry G12D. The second has no coordinates for 60–64, so the reduced comparison drops them for every structure.
- summary.csv and run_stats.csv combine results. All cross-run volume and reference summaries use medians of run medians. Match counts, contacts and cluster counts sum across equal-size runs. For persistence, start counts windows initially disagreeing, any15 counts continuous sampled disagreement through lag 15, triplet1 and triplet15 require all three identities preserved through the specified lag among initially disagreeing windows, and end counts disagreement at lag 15 among those same windows.
