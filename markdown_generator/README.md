# Markdown Generator

This directory contains various ways of creating Markdown for your site. In general, filenames that end with `.ipynb` or `.py` are similar, but may contain different documentation or are intended to be run from with GitHub when deploying your site.

## Python Scripts

The .py files are Python scripts that that can be run from the command line (ex., `python3 publications.py publications.csv`) with the objective of also ensuring that they have reduced requirements for packages, which may allow them to run when deploying your site from within GitHub.

### `publications.csv` columns (Scholar-style export + extras)

After the usual Scholar columns (`Authors` … `Publisher`), you can add:

- **`Excerpt`** — short blurb shown on the publications **list** page.
- **`Abstract`** — full abstract shown only on each paper’s **detail** page (`/publication/...`).

**Sections on `/publications/`** (`Journal Articles` vs `Non-refereed papers`) are controlled by `_config.yml` → `publication_category` and each paper’s YAML `category:` (`manuscripts` or `non_refereed`).  
By default, `publications.py` sets `non_refereed` for **arXiv-only** and **PoS / symposium proceedings** rows in the CSV; everything else is `manuscripts`.  
To override, add an optional column **`Category`** after **`Abstract`** with `manuscripts` or `non_refereed` (see `HEADER_SCHOLAR_FULL_CAT` in `publications.py`).

To fill **`Abstract`** from open metadata (same sources [ADS](https://ui.adsabs.harvard.edu/) often uses), run:

```bash
python fetch_abstracts_openalex.py
```
This queries the [OpenAlex](https://openalex.org/) API (title + year), reconstructs abstracts, and overwrites the `Abstract` column. Review results—search can occasionally mismatch a paper; fix those rows by hand or set the DOI in OpenAlex and paste the abstract. The PASJ review (`10.1093/pasj/psac015`) needed a manual correction after an automatic mismatch.

As an alternative source, **`fetch_abstracts_s2.py`** fills the same **`Abstract`** column using the [Semantic Scholar Graph API](https://api.semanticscholar.org/) (open access; no API key required for moderate use). It reads `publications.csv`, requires columns **`Title`**, **`Year`**, and **`Abstract`**, and **only fills rows where `Abstract` is empty** (existing text is never overwritten). For those rows it searches by title + year, picks the best hit using a simple title token-overlap score (year mismatch lowers the score), waits **3 seconds** between requests to stay polite, and writes the fetched text into **`Abstract`**. Run from this directory:

```bash
python fetch_abstracts_s2.py
```

If no search hit or the hit has no abstract, that row is skipped; errors are printed and the script still saves the CSV. Like OpenAlex, automatic matching can be wrong—spot-check rows and fix bad matches manually.

## Jupyter Notebooks

These .ipynb files are Jupyter notebook files that convert a TSV containing structured data about talks (`talks.tsv`) or presentations (`presentations.tsv`) into individual markdown files that will be properly formatted for the academicpages template. The notebooks contain a lot of documentation about the process.
