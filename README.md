# TCGA Pathology Report Downloader

A set of Python scripts to bulk-download, retry, and audit pathology report PDFs from the [NCI GDC (Genomic Data Commons)](https://portal.gdc.cancer.gov/) for all TCGA cancer projects.

---

## Overview

The GDC hosts thousands of pathology report PDFs across dozens of TCGA cancer types. These scripts automate:

- Fetching all available pathology report metadata via the GDC API
- Downloading reports in parallel, organized by cancer project
- Retrying any files that failed during the initial run
- Summarizing what was downloaded (file counts, sizes per project)

---

## Scripts

| Script | Purpose |
|---|---|
| `download_all_reports.py` | Main downloader — fetches metadata and downloads all reports in parallel |
| `retry_failed_downloads.py` | Retries files listed in `failed_files.txt` |
| `show_all_data.py` | Prints a summary of downloaded reports by cancer type |

---

## Requirements

- Python 3.7+
- [`requests`](https://pypi.org/project/requests/)
- [`urllib3`](https://pypi.org/project/urllib3/)

Install dependencies:

```bash
pip install requests urllib3
```

No GDC API token is required — pathology reports are publicly accessible.

---

## Usage

### 1. Download all reports

```bash
python download_all_reports.py
```

- Queries the GDC Files API for all files with `data_type = "Pathology Report"`
- Downloads up to **12,000 reports** across all TCGA projects
- Saves files under `Pathology Data/<PROJECT_ID>/<file_id>.pdf`
- Uses **6 parallel threads** with exponential backoff retry (up to 10 attempts per file)
- Any files that ultimately fail are logged to `failed_files.txt`

### 2. Retry failed downloads

```bash
python retry_failed_downloads.py
```

- Reads `failed_files.txt` and attempts to re-download each listed file
- Saves recovered files to `reports/<file_id>.pdf`
- Prints a recovery summary at the end

### 3. Show download summary

```bash
python show_all_data.py
```

- Lists each TCGA project folder with its report count and total size in MB
- Prints total report count and dataset size in GB

---

## Output Structure

```
Pathology Data/
├── TCGA-BRCA/
│   ├── <file_id>.pdf
│   └── ...
├── TCGA-LUAD/
│   ├── <file_id>.pdf
│   └── ...
└── ...
failed_files.txt       # file IDs that failed after all retries
```

---

## Configuration

Key constants in `download_all_reports.py`:

| Constant | Default | Description |
|---|---|---|
| `MAX_THREADS` | `6` | Number of parallel download threads |
| `RETRIES` | `10` | Max retry attempts per file |
| `size` (API param) | `12000` | Max number of reports fetched from the API |

Adjust these at the top of the script as needed.

---

## Notes

- Downloads are **idempotent** — already-downloaded files are skipped automatically.
- The downloader uses a 0.2 s delay between requests to avoid hammering the GDC API.
- Retry waits use exponential backoff (`2^attempt` seconds).
- The GDC API occasionally returns 429/503 errors under load; the built-in retry strategy handles these automatically.

---

## Data Source

All data is fetched from the [NCI GDC Data Portal](https://portal.gdc.cancer.gov/) via its public REST API:

- **Files endpoint:** `https://api.gdc.cancer.gov/files`
- **Data endpoint:** `https://api.gdc.cancer.gov/data/<file_id>`

---

## License

This project is for research use. Downloaded TCGA data is subject to the [NIH TCGA Data Use Policy](https://gdc.cancer.gov/access-data/data-access-policies).
