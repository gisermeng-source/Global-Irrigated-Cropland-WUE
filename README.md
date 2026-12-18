# Global irrigated cropland WUE

Code and accompanying data for *Rapid rise in carbon uptake and water-use efficiency in global irrigated croplands*.

This repository contains separate scripts and data for rendering figures and tables, and scientific analysis modules that recompute selected results from the included analysis inputs. The archived plotting tables and original output files are preserved separately from the recomputation workflow.

## 1. System requirements

- Python 3.11 was specified for the original package. The complete workflow was independently tested on Python 3.12.16 (64-bit) on Debian GNU/Linux 13.7 (x86-64).
- The exact direct package versions tested are listed in `requirements.txt`: NumPy 2.4.2, pandas 2.3.3, Matplotlib 3.10.8, SciPy 1.17.0, statsmodels 0.14.6, scikit-learn 1.8.0 and XGBoost 3.2.0. Pip resolves transitive dependencies; the clean installation passed `pip check`.
- A standard CPU desktop or laptop is sufficient; no dedicated GPU, specialized hardware, commercial software, or external data download is required after installation. The scripts use CPU-based routines and Matplotlib's non-interactive Agg backend. The test environment had 9 available logical CPUs and approximately 9.7 GiB of RAM. This describes the test system, not a measured minimum requirement.
- Allow at least 2 GB of free disk space for the environment, the included data (about 40 MB uncompressed) and generated outputs. Installation needs internet access unless wheels are available locally.

Windows and macOS are expected to work with compatible Python wheels, but have not been independently verified here.

## 2. Installation

Download the repository as a ZIP archive or clone it using Git, then open a terminal in the extracted repository directory:

```bash
python -m venv .venv
```

Activate the environment on Linux/macOS:

```bash
source .venv/bin/activate
```

Or on Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependencies and check that the environment is consistent:

```bash
python -m pip install -r requirements.txt
python -m pip check
```

A clean installation of the exact versions took 67.1 seconds in the test environment (including downloads); allow approximately 1–5 minutes on a typical desktop with a broadband connection, or longer with a slower connection. No internet access is needed to run the bundled analysis or plotting examples after installation.

## 3. Demo and expected output

Run these commands from the repository root:

```bash
python code/run_all.py
python code/run_analysis.py
```

The first command renders all seven figure/table PDFs in `result/`: `Fig1.pdf`, `Fig2.pdf`, `Fig3.pdf`, `FigS6.pdf`, `FigS15.pdf`, `TableS2.pdf`, and `TableS3.pdf`. The second command runs the six scientific analysis modules and produces their CSV/CSV.GZ outputs in `result/analysis/`.

Both entry points were executed successfully in the clean environment described above: figure/table rendering took 15.7 seconds and analysis took 62.3 seconds. Approximate expected runtime on a typical desktop is tens of seconds for the figures and one to several minutes for the analyses, depending on CPU and disk performance. Both commands use the included data, with no additional downloads.

The original output files are supplied as references. Running the scripts overwrites matching output filenames, so use a copy of the repository if you want to retain the archived files unchanged. The plotting CSVs and fixed map layers are independent of the analysis outputs; the plotting scripts do not consume the recomputed CSVs automatically. A successful execution does not imply numerical identity with every manuscript result.

## 4. Plotting scripts and inputs

Each figure and table has its own runnable script:

```bash
python code/Fig1.py
python code/Fig2.py
python code/Fig3.py
python code/FigS6.py
python code/FigS15.py
python code/TableS2.py
python code/TableS3.py
```

The scripts share plotting utilities in `code/common.py`. Each reads the corresponding inputs in `data/` and writes a PDF to `result/`.

- Fig. 1 uses a fixed panel for the map and density curves (a), annual WUE with displayed trend lines and bands (b), and area percentages (c).
- Fig. 2 uses density curves, annual ET and T/ET, relative importance, marginal effects, SEM coefficients and interaction curves. The `density_y` column is the vertical display position of the marginal distribution.
- Fig. 3 uses a fixed map layer and 30 country overlays. `gain_pct` is the reported label. Coordinates, segment heights and error lengths are in figure units.
- Fig. S6 shows the three ensemble means. Fig. S15 shows the lower triangle of the correlation differences. Tables S2 and S3 list site metadata and scaling parameters.

`data/Fig1a.png` and `data/Fig3_map.png` are the fixed raster layers recovered from the embedded images in the supplied original `result/Fig1.pdf` and `result/Fig3.pdf`, respectively. They are included to make the rendering scripts self-contained; they are not new spatial analyses or regenerated geospatial data.

Values traced from figure artwork (Figs. 1b, 2, 3 overlays and S6) are approximate. Printed labels and SI tables retain their reported precision. These files support figure rendering only. They do not reproduce the underlying statistical analyses or spatial estimates.

## 5. Scientific analyses

Run the available analysis modules with `python code/run_analysis.py`, or run each script individually (e.g. `python code/analysis_wue.py`). Analysis inputs and outputs are in `data/analysis/` and `result/analysis/`.

| Script | Input | Output |
| --- | --- | --- |
| analysis_wue.py | PML V2.2b annual GPP and ET, 2001–2020; annual consensus cropland classes; Table S3 scaling; archived annual WUE | PML WUE trends, Mann–Kendall significance, area fractions and archived annual trend statistics |
| analysis_et.py | GLEAM 4.2a annual actual evaporation and transpiration; archived annual ET and fraction tables | ET and T/ET trends |
| analysis_vpd.py | Archived GPP anomaly and VPD in 0.5-degree cells with consistent cropland class | Grid sensitivity and group statistics |
| analysis_drivers.py | Country-year predictor and WUE table | RF permutation importance, XGBoost TreeSHAP, country-held-out validation, fixed effects, interaction coefficients, Spearman differences |
| analysis_storage.py | CSR GRACE/GRACE-FO annual TWS, 2002–2020 | Sen slopes, fifth-percentile threshold and water-demand constraint |
| analysis_validation.py | Matched flux-tower GPP and ET records | Matched flux percentiles and PML WUE validation |

For the compressed NumPy arrays, rows are annual time steps, columns are grid cells, and lat/lon give cell centres. Management codes 1 and 2 denote rainfed and irrigated cropland. The annual masks and PML/GLEAM fluxes are sampled at 0.25-degree cell centres. Annual mean statistics are weighted by grid-cell area, and pixel trends use stable cropland cells with complete time series. The GRACE analysis uses the 2020 crop footprint. The GLEAM product is version 4.2a.

The analysis tables are independently computed from local scientific inputs. They include single-product and country-level checks, with estimates that may differ from the manuscript figure tables. The exact submitted five-by-five ensemble, piecewise SEM and country optimization/yield estimates are not independently reproduced by these modules. The plotting tables remain separate.

## 6. Using your own data

Work in a copy of the repository. The scripts read data from fixed paths relative to the repository root. To supply different, scientifically comparable inputs, replace the appropriate input file(s) while preserving filenames, column names, units, coordinate convention, and indexing. The files provided are examples of the required schemas; these scripts are not a general-purpose pipeline for ingesting arbitrary raw remote-sensing products.

| Input under data/analysis/ | Required format and fields |
| --- | --- |
| pml_global_cropland.npz | Keys `year` (T,), `lat`, `lon` (N,), `management`, `gpp`, `et` (T,N). Match the units and PML scaling in `data/TableS3.csv`. |
| gleam42a_global_cropland.npz | Keys `year` (T,), `lat`, `lon` (N,), `management`, `et`, `transpiration` (T,N). |
| grace_cropland_annual.npz | Keys `year` (T,), `lat`, `lon`, `management` (N,), `tws` (T,N, cm). |
| annual_wue_archive.csv | `Year, Category, Mean, Std`. |
| annual_et_archive.csv, annual_fraction_archive.csv | `Year, Irr_Mean, Irr_Std, Rain_Mean, Rain_Std`. |
| gpp_vpd_cropland.csv.gz | `Year, lat, lon, GPP_Anomaly, VPD, SM, management`; one observation per cell/year, with consistent cropland class. |
| country_year.csv | `Year, Country, CO2, Nitrogen, NSR, Precip, SM, T, VPD, WindSpeed, WUE, E, Et, GPP, Machinery, Pesticides, Group`; unique country-year within each group, whose values are `Rainfed` and `Irrigation`. Five-fold held-out-country validation requires at least five distinct countries per group. |
| validation_gpp.csv, validation_et.csv | `SITE_ID, Year, LAT, LON, Observed_GPP` or `Observed_ET`, followed by product columns including `PML_GPP` or `PML_ET`; unique site-year records. |

For NPZ inputs, use strictly increasing numerical years, aligned coordinates and matrices, consistent missing values (NaN for missing continuous quantities), and compatible management codes (0 = non-cropland, 1 = rainfed, 2 = irrigated). For plotting, replace the corresponding `data/Fig*.csv` or `data/TableS*.csv` while retaining the exact headers and expected categories; fixed PNG layers and plotted geometry require the corresponding prepared input images and coordinates. The panel scripts contain manuscript-specific labels and axis settings, which must be adapted for a different scientific dataset. Use the relevant individual script after replacing its inputs.

## 7. License and citation

The original Python source code in `code/` is released under the MIT License (see `LICENSE`). The license does not automatically extend to input datasets, third-party products, manuscript figures, or generated results; their respective rights and source terms apply. Please cite the associated manuscript and relevant original data sources when using these materials.
