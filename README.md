# Acromegaly treatment in the Brazilian public health system (SUS): SIASUS data analysis

This repository contains the data, code and results behind the article:

> **Real-World Use of High-Cost Medicines for Acromegaly in Brazil's Public Health System: A Nationwide Study Based on Administrative Data.** *Pharmacoepidemiology and Drug Safety*.

The article was accepted for publication on 16 December 2026. By the time you read this, it may already be published; search the journal's website for the title to find the final version.

The article describes patients with acromegaly who received medication through the Brazilian Unified Health System (SUS) in 2024.

The analysis uses two outpatient datasets from SIASUS, published by DATASUS (Brazilian Ministry of Health):

- **APAC Medications (AM)**: authorizations for high-cost medications, with one record per monthly dispensing.
- **Outpatient Production (PA)**: outpatient procedure records, used to complement AM.

The repository was split out of a larger multi-condition project (LEFAR/FS-UnB, funded by CNPq), so that the acromegaly pipeline is self-contained.

## Contents

- [Repository structure](#repository-structure)
- [Data sources](#data-sources)
- [How to reproduce the analysis](#how-to-reproduce-the-analysis)
- [Analysis pipeline](#analysis-pipeline)
- [Outputs](#outputs)
- [Changes made during peer review](#changes-made-during-peer-review)
- [License](#license)

## Repository structure

```
.
├── data/
│   ├── raw/                     # Unmodified source files
│   │   ├── acromegalia_raw_medicamentos_<UF>_<YYYYMM>.csv          # AM extracts, by state and month
│   │   ├── acromegalia_raw_producao_ambulatorial_<UF>_<YYYYMM>.csv # PA extracts, by state and month
│   │   └── ibge_cnv_popsvs2024br200339201_87_254_27.csv            # TabNet extraction: 2024 population by state
│   ├── processed/               # Cleaned files read by the notebooks
│   │   ├── medicamentos/                            # AM, standardized
│   │   ├── producao_ambulatorial/                   # PA, standardized
│   │   ├── tabnet_resident_population_uf_2024.csv   # 2024 population by state (rate denominators)
│   │   └── <YYYYMMDD>_acromegalia_diagrama_sankey*  # Sankey diagram and its source table
│   └── auxiliar/                # Municipal reference data for the equity analysis
│       ├── atlasivs_dadosbrutos_pt_v2.xlsx   # IPEA Atlas: HDI and SVI, 2010 (stored with Git LFS)
│       └── ipeadata[29-08-2025-04-00].csv    # FIRJAN IFDM, 2023 values
├── scripts/                     # Python: data download and preparation
│   ├── acromegalia_download_medicamentos.py
│   ├── acromegalia_download_producao_ambulatorial.py
│   └── acromegalia_process_tabnet_population.py
├── notebooks/                   # R (Jupyter): analysis
│   ├── acromegalia_uniao_medicamentos.ipynb
│   ├── acromegalia_analise_medicamentos.ipynb
│   ├── acromegalia_analise_equidade.ipynb
│   └── func/translation_en.R    # English labels and file names for exported outputs
├── resultados/third_review/     # Tables (.xlsx) and figures (.png) used in the article
├── requirements.txt             # Python dependencies
└── LICENSE
```

Folder and file names are in Portuguese, as in the original project. All exported tables and figures are in English.

## Data sources

### SIASUS (AM and PA)

The raw extracts were downloaded from DATASUS with the [PySUS](https://github.com/AlertaDengue/PySUS) library. The download scripts cover 2023 to 2025 for all 27 states; the analysis uses 2024.

Records are selected by ICD-10 code `E22` or `E220` (acromegaly) in the primary or secondary diagnosis field. Medications are identified by their SIGTAP procedure codes (octreotide, lanreotide and cabergoline).

DATASUS releases patient identifiers (CNS) already encrypted. The repository holds no directly identifying information.

Key fields used in the analysis:

| Field | Dataset | Meaning |
|---|---|---|
| `AP_AUTORIZ` / `PA_AUTORIZ` | AM / PA | Authorization (APAC) number |
| `AP_CMP` / `PA_CMP` | AM / PA | Competence month: the month the care refers to |
| `AP_MVM` / `PA_MVM` | AM / PA | Processing month |
| `AP_CNSPCN` | AM | Encrypted patient identifier, used to count unique patients |
| `AP_MUNPCN` | AM | Patient's municipality of residence |
| `AP_UFMUN` | AM | Municipality of the dispensing health facility |
| `AP_CIDPRI` / `AP_CIDSEC` | AM | Primary / secondary diagnosis (ICD-10) |

### Population (rate denominators)

Rates per million use the **2024 resident population by state**, from [TabNet/DATASUS](https://tabnet.datasus.gov.br/cgi/tabcgi.exe?ibge/cnv/popsvs2024br.def). The Brazil total is 212,583,750.

The extraction was downloaded on 15 December 2026 with these settings:

- Row: Unidade da Federação
- Column: Não ativa
- Content: População residente
- Period: 2024
- No additional filters

The original file is kept unchanged in `data/raw/`. `scripts/acromegalia_process_tabnet_population.py` converts it into `data/processed/tabnet_resident_population_uf_2024.csv`, which the notebooks read. The script stops with an error if the file does not have 27 states, or if the states do not add up to the Brazil total.

### Municipal indicators (equity analysis)

| Indicator | Year | Source | File |
|---|---|---|---|
| HDI (Human Development Index) | 2010 | IPEA Atlas of Social Vulnerability | `atlasivs_dadosbrutos_pt_v2.xlsx` |
| SVI (Social Vulnerability Index) | 2010 | IPEA Atlas of Social Vulnerability | `atlasivs_dadosbrutos_pt_v2.xlsx` |
| IFDM (FIRJAN Municipal Development Index) | 2023 | [FIRJAN](https://www.firjan.com.br/ifdm/), 2025 edition | `ipeadata[29-08-2025-04-00].csv` |

## How to reproduce the analysis

These instructions are for **macOS** (Apple Silicon or Intel), which is the system the analysis was run on. All tools are installed with [Homebrew](https://brew.sh/).

> **Windows and Linux users:** the steps below have not been tested on Windows or Linux. The same tools are needed (Git LFS, Python, R, Jupyter with the R kernel, and the GDAL/GEOS/PROJ/UDUNITS libraries used by the R package `sf`). Please follow each tool's own installation guide for your system: [Git LFS](https://git-lfs.com/), [Python](https://www.python.org/downloads/), [R (CRAN)](https://cran.r-project.org/), [IRkernel](https://github.com/IRkernel/IRkernel) and [`sf`](https://r-spatial.github.io/sf/#installing).

### 1. Install the system tools

Install Homebrew first if you do not have it (see [brew.sh](https://brew.sh/)). Then, in the Terminal:

```bash
brew install git git-lfs python r
brew install gdal geos proj udunits   # system libraries needed by the R package sf (maps)
```

### 2. Clone the repository and download the large file (Git LFS)

The IPEA Atlas file (~99 MB) is stored with [Git LFS](https://git-lfs.com/). Every other file is tracked normally. Without Git LFS, the clone contains only a small pointer in place of the Atlas file, and the equity notebook fails with `zip file ... cannot be opened`.

```bash
git lfs install
git clone https://github.com/daniellybx/public-acromegaly.git
cd public-acromegaly
git lfs pull
```

### 3. Create the Python environment and install Jupyter

Python is used to run Jupyter and, optionally, to download or prepare the data. The raw and processed data are already in the repository, so the three scripts are not needed to reproduce the results.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install jupyterlab

# Optional: download and prepare the data again
python scripts/acromegalia_download_medicamentos.py           # AM -> data/raw/
python scripts/acromegalia_download_producao_ambulatorial.py  # PA -> data/raw/
python scripts/acromegalia_process_tabnet_population.py       # population -> data/processed/
```

### 4. Install the R packages and the R kernel for Jupyter

The notebooks were run with R 4.6.0. Open R in the Terminal (type `R`) and run:

```r
install.packages(c(
  "tidyverse", "lubridate", "openxlsx", "writexl", "readxl",
  "ggalluvial", "ggplot2", "scales", "sf", "geobr",
  "remotes", "IRkernel"
))
remotes::install_github("davidsjoberg/ggsankey")
IRkernel::installspec()   # registers the "R" kernel (name: ir) in Jupyter
quit()
```

If `sf` fails to install, check that step 1 (`brew install gdal geos proj udunits`) finished without errors.

### 5. Run the notebooks

With the Python environment active (`source .venv/bin/activate`), start Jupyter from the repository folder:

```bash
jupyter lab
```

The notebooks can also be opened in Visual Studio Code with the Jupyter extension. In either case, select the **R** kernel.

Open each notebook from the `notebooks/` folder and use **Restart & Run All**, in this order:

| Order | Notebook | What it produces |
|---|---|---|
| 1 | `acromegalia_uniao_medicamentos.ipynb` | Main pipeline: AM + PA linkage, cohort, demographics, medications, Figure 1 (flowchart), Figure 2 (monthly dispensing), Sankey diagram |
| 2 | `acromegalia_analise_medicamentos.ipynb` | Demographics, rates by state and region of residence, maps, medication tables |
| 3 | `acromegalia_analise_equidade.ipynb` | Table 3 (equity by municipal indicators) |

Notebooks 1 and 2 build the same cohort and export many of the same tables under the same file names. When both run on the same day, the files written by the notebook that runs last are the ones kept.

## Analysis pipeline

1. **Import** the AM and PA files.
2. **Standardize** authorization numbers, facility and municipality codes, and dates.
3. **Link AM and PA.** PA is first collapsed to one row per authorization + competence month + processing month. It is then joined to AM one-to-one, so linkage never duplicates AM records.
4. **Keep 2024** (competence month from January to December 2024).
5. **Exclude records without a patient identifier**, then keep one row per patient (their most recent 2024 record). Final cohort: **4,231 patients**.
6. **Demographics**: sex and age, taken from AM fields, which are complete. Race/colour is exported as a supplementary table and is not reported in the article.
7. **Geography**: patients and rates per million by state and region of **residence**, with exact Poisson 95% confidence intervals. These are compared with the location of the dispensing facility.
8. **Medications**: mutually exclusive categories (Table 4), combinations, most recent medication, spending, monthly dispensing (Figure 2) and discontinuation.
9. **Flowchart** of data construction (Figure 1).
10. **Equity**: patients by HDI, IFDM and SVI category of the facility municipality and the residence municipality, by region (Table 3). Administrative-region codes of the Federal District are grouped into Brasília (IBGE 530010).

## Outputs

All tables and figures used in the article are in `resultados/third_review/`. Notebooks 1 and 2 name each file with the run date (`YYYYMMDD_data2024_<name>.xlsx` or `.png`), so re-running a notebook adds a new dated set of files. The equity notebook writes a single file without a date, `tabela_equidade.xlsx`, and overwrites it on each run.

Older outputs were removed from the folder. They remain available in the git history.

## Changes made during peer review

The notebooks were revised in response to the third round of peer review at *Pharmacoepidemiology and Drug Safety* (received 7 September 2026). The main changes:

- **Cohort.** 434 records (282 authorizations) had no patient identifier (`AP_CNSPCN`). They are now excluded from all patient-level analyses. The cohort is 4,231 patients, not 4,232.
- **AM + PA linkage.** PA is collapsed to one row per key before the join, and the join is enforced as one-to-one. The linkage no longer multiplies records.
- **Geography.** Rates are now calculated by the patient's municipality of residence (`AP_MUNPCN`, complete in AM). The facility municipality (`AP_UFMUN`) is used only to count dispensing locations. 99.55% of patients received their medication in their own region of residence.
- **Case definition.** The exact match on `E22`/`E220` in the primary or secondary diagnosis was kept and documented. No patient was included through code `E22` alone, and one patient was included only through the secondary diagnosis.
- **Missing data.** The 468 patients without age and race/colour in PA are the patients not linked to PA; 98.7% of them live in the Southeast region. Age and race/colour now come from AM, which is complete.
- **Tables and figures.** Figure 2 shows recorded monthly dispensing, including combinations and a "No dispensing record" category. The flowchart (Figure 1) was rebuilt. Table 4 uses mutually exclusive categories. New tables were added: SIGTAP codes, extraction window, and age percentages with both denominators.
- **Error fix.** Race/colour codes 03 and 04 (Brown and Asian) had been swapped.
- **Equity table (10 November 2026).** Table 3 is now produced by its own notebook, `acromegalia_analise_equidade.ipynb`.
- **Population denominators (15 December 2026).** The earlier denominators had been typed into the code by hand and matched the IBGE 2021 estimates (Brazil = 213,317,639). They did not match the 2024 estimates cited in the article. They were replaced with the 2024 TabNet/DATASUS extraction (Brazil = 212,583,750), which the notebooks now read from file. The caption of the residence map was corrected from "Tabnet 2025" to "TabNet/DATASUS 2024".

## License

GNU General Public License v3.0. See [LICENSE](LICENSE).

## Use of AI tools

Claude Opus 5.5 (Anthropic), used through Claude Code, assisted in reviewing and adjusting the code in this repository and in writing this README. The authors reviewed all changes and remain responsible for the code, the analyses and the results.
