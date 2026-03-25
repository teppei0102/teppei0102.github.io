# Publications markdown generator for AcademicPages
# 
# Takes a TSV / CSV of publications with metadata and converts them for use with [academicpages.github.io](academicpages.github.io). 
# Can be called via the command prompt by using `python3 publications.py [filename]`.

# Data format
# 
# The file needs to have the following columns as a header at the top:
# pub_date, title, venue, excerpt, citation, url_slug, paper_url, slides_url
# - `excerpt`, `paper_url`, and slides_url can be blank, but the others must have values. 
# - `pub_date` must be formatted as YYYY-MM-DD.
# - `url_slug` will be the descriptive part of the .md file and the permalink URL for the page about the paper. 
#    The .md file will be `YYYY-MM-DD-[url_slug].md` and the permalink will be `https://[yourdomain]/publications/YYYY-MM-DD-[url_slug]`
import csv
import os
import re
import sys

# Flag to indicate an error occurred
EXIT_ERROR = 1

# The expected layout of the CSV / TSV file
HEADER_LEGACY  = ['pub_date', 'title', 'venue', 'excerpt', 'citation', 'url_slug', 'paper_url', 'slides_url']
HEADER_UPDATED = ['pub_date', 'title', 'venue', 'excerpt', 'citation', 'url_slug', 'paper_url', 'slides_url', 'category']
# Same as HEADER_UPDATED + abstract (full text on each paper's page only)
HEADER_PUBLICATION = HEADER_UPDATED + ['abstract']
# Google Scholar CSV export (Authors, Title, Publication, ...)
HEADER_SCHOLAR = ['Authors', 'Title', 'Publication', 'Volume', 'Number', 'Pages', 'Year', 'Publisher']
# Same as Scholar + optional Excerpt column (short blurb for publication list)
HEADER_SCHOLAR_EXCERPT = HEADER_SCHOLAR + ['Excerpt']
# + Abstract column (full abstract on individual publication page)
HEADER_SCHOLAR_FULL = HEADER_SCHOLAR_EXCERPT + ['Abstract']
# Optional explicit category: manuscripts (refereed) or non_refereed — overrides auto-detect
HEADER_SCHOLAR_FULL_CAT = HEADER_SCHOLAR_EXCERPT + ['Abstract', 'Category']

# YAML is very picky about how it takes a valid string, so we are replacing single and double quotes (and ampersands)
# with their HTML encoded equivalents. This makes them look not so readable in raw format, but they are parsed and
# rendered nicely.
HTML_ESCAPE_TABLE = {
    "&": "&amp;",
    '"': "&quot;",
    "'": "&apos;"
    }

# This is where the heavy lifting is done. This loops through all the rows in the TSV dataframe, then starts to
# concatenate a big string (```md```) that contains the markdown for each type. It does the YAML metadata first, then
# does the description for the individual page.
def create_md(lines: list, layout: list):
    for item in lines:
        # Parse the filename information
        md_filename = f"{item[layout.index('pub_date')]}-{item[layout.index('url_slug')]}.md"
        html_filename = str(item[layout.index('pub_date')]) + "-" + item[layout.index('url_slug')]
        
        # Parse the YAML variables
        md = f"---\ntitle: \"{item[layout.index('title')]}\"\n"
        md += "collection: publications"
        if "category" in layout:
            md += f"\ncategory: {item[layout.index('category')]}"
        else:
            md += "\ncategory: manuscripts"
        md += f"\npermalink: /publication/{html_filename}"
        if len(str(item[layout.index('excerpt')])) > 5:
            md += f"\nexcerpt: '{html_escape(item[layout.index('excerpt')])}'"
        if 'abstract' in layout:
            abs_raw = str(item[layout.index('abstract')]).strip()
            if abs_raw:
                # Academic Pages テンプレはインライン数式に `\(...\)` を推奨しており、
                # `abstract` 内の `$...$` が MathJax で解釈されないことがあるため変換する。
                abs_raw = convert_inline_dollar_math_to_mathjax_parens(abs_raw)
                md += "\nabstract: |\n"
                for line in abs_raw.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
                    md += f"  {line}\n"
        md += f"\ndate: {item[layout.index('pub_date')]}"
        md += f"\nvenue: '{html_escape(item[layout.index('venue')])}'"
        if len(str(item[layout.index('paper_url')])) > 5:
            md += f"\npaperurl: '{item[layout.index('paper_url')]}'"
        md += f"\ncitation: '{html_escape(item[layout.index('citation')])}'"
        md += "\n---"
        
        # Markdown body (optional). Do NOT repeat "Recommended citation" here — it is
        # already in YAML `citation` and rendered by _includes/archive-single.html and
        # _layouts/single.html; duplicating it becomes the post excerpt and shows twice.
        if len(str(item[layout.index('paper_url')])) > 5:
            md += f"\n<a href='{item[layout.index('paper_url')]}'>Download paper here</a>\n"
        if len(str(item[layout.index('excerpt')])) > 5:
            md += f"\n{html_escape(item[layout.index('excerpt')])}\n"
        
        # Write the file
        md_filename = os.path.join("../_publications/", os.path.basename(md_filename))
        with open(md_filename, 'w', encoding='utf-8', newline='\n') as f:
            f.write(md)

def html_escape(text):
    """Produce entities within text."""
    return "".join(HTML_ESCAPE_TABLE.get(c,c) for c in text)


def convert_inline_dollar_math_to_mathjax_parens(text: str) -> str:
    """
    Convert MathJax-friendly delimiters for inline math.

    Academic Pages (MathJax 3) in this repo prefers:
      inline: \\(...\\)
      display: $$...$$ or \\[...\\]

    So convert occurrences of `$...$` (single-dollar inline math) into `\\(...\\)`.
    This function deliberately does not touch `$$...$$` display math.
    """
    if "$" not in text:
        return text

    # Protect display math first.
    display_chunks: list[str] = []

    def _save_display(m: re.Match) -> str:
        display_chunks.append(m.group(0))
        return f"@@MATHJAX_DISPLAY_{len(display_chunks)-1}@@"

    protected = re.sub(r"\$\$(.+?)\$\$", _save_display, text, flags=re.DOTALL)

    # Convert inline: $...$
    # - Avoid matching display $$
    # - Keep content as-is (may include underscores, braces, backslashes, etc.)
    def _convert_inline(m: re.Match) -> str:
        inner = m.group(1)
        # 出力は「バックスラッシュ1個 + 括弧」で MathJax の inline delimiters になる。
        return f"\\({inner}\\)"

    protected = re.sub(r"(?<!\$)\$(?!\$)([^$\n]+?)(?<!\$)\$(?!\$)", _convert_inline, protected)

    # Restore display math.
    for i, chunk in enumerate(display_chunks):
        protected = protected.replace(f"@@MATHJAX_DISPLAY_{i}@@", chunk)

    return protected


def slugify(title: str) -> str:
    """URL-safe slug from paper title."""
    s = title.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return (s[:100] if s else "paper")


def authors_scholar_to_first_last(authors_str: str) -> str:
    """Scholar export: 'Last, First; Last2, First2;' -> 'First Last, First2 Last2, ...'."""
    if not authors_str or not authors_str.strip():
        return authors_str
    # Already converted (comma-separated without semicolons between authors)
    if ";" not in authors_str:
        return authors_str.strip()
    parts = [p.strip() for p in authors_str.split(";") if p.strip()]
    out = []
    for p in parts:
        if "," in p:
            last, first = p.split(",", 1)
            out.append(f"{first.strip()} {last.strip()}".strip())
        else:
            out.append(p)
    return ", ".join(out)


def infer_publication_category(pub: str) -> str:
    """
    manuscripts = refereed journal articles (PRD, MNRAS, JCAP, PRL, PASJ, Galaxies, ...).
    non_refereed = arXiv-only listings, PoS / conference proceedings without journal.
    """
    p = (pub or "").lower()
    if "arxiv preprint" in p or "arxiv e-print" in p or "arxiv e-prints" in p:
        return "non_refereed"
    if "pos" in p or ("proceedings" in p and "symposium" in p):
        return "non_refereed"
    return "manuscripts"


def normalize_category_key(s: str) -> str:
    s = (s or "").strip().lower().replace("-", "_")
    if s in ("non_refereed", "nonrefereed", "unrefereed"):
        return "non_refereed"
    return "manuscripts"


def abbreviate_authors_et_al(authors_str: str, min_count: int = 4) -> str:
    """If there are min_count+ authors, show 'First Author, et al.' only."""
    s = (authors_str or "").strip()
    if not s:
        return s
    # Names joined with ", " as in "First Last, First Last, ..."
    parts = [p.strip() for p in re.split(r",\s*", s) if p.strip()]
    if len(parts) < min_count:
        return s
    # No period after "et al" — citation uses ". " between segments (avoids "et al..")
    return f"{parts[0]}, et al"


def scholar_row_to_updated(row: list) -> list:
    """Convert one Google Scholar-style row to HEADER_PUBLICATION row."""
    excerpt_extra = ""
    abstract_extra = ""
    category_from_csv = ""
    if len(row) >= 9:
        excerpt_extra = row[8].strip()
    if len(row) >= 10:
        abstract_extra = row[9].strip()
    if len(row) >= 11:
        category_from_csv = row[10].strip()
    row = row[:8]
    idx = {name: i for i, name in enumerate(HEADER_SCHOLAR)}
    authors = authors_scholar_to_first_last(row[idx["Authors"]].strip())
    authors = abbreviate_authors_et_al(authors)
    title = row[idx["Title"]].strip()
    pub = row[idx["Publication"]].strip()
    vol = row[idx["Volume"]].strip()
    num = row[idx["Number"]].strip()
    pages = row[idx["Pages"]].strip()
    year = row[idx["Year"]].strip()
    publisher = row[idx["Publisher"]].strip()

    pub_date = f"{year}-01-01" if year else "1900-01-01"
    venue = pub

    cite_bits = [authors, f'"{title}"']
    if pub:
        cite_bits.append(pub)
    if vol and num:
        cite_bits.append(f"{vol}({num})")
    elif vol:
        cite_bits.append(vol)
    if pages:
        cite_bits.append(pages)
    if year:
        cite_bits.append(year)
    if publisher:
        cite_bits.append(publisher)
    citation = ". ".join(cite_bits)

    if category_from_csv:
        pub_category = normalize_category_key(category_from_csv)
    else:
        pub_category = infer_publication_category(pub)

    url_slug = slugify(title)
    return [
        pub_date,
        title,
        venue,
        excerpt_extra,
        citation,
        url_slug,
        "",
        "",
        pub_category,
        abstract_extra,
    ]

def read(filename: str) -> tuple[list, list]:
    '''Read the contents of the file, check the header and return the parsed line along with the file type.'''

    # Read the contents of the file
    lines = []
    with open(filename, 'r', encoding='utf-8-sig', newline='') as file:
        delimiter = ',' if filename.endswith('.csv') else '\t'
        reader = csv.reader(file, delimiter=delimiter)
        for row in reader:
            lines.append(row)

    # Verify the file format makes sense
    if len(lines) <= 1:
        print(f'Not enough lines in the file to process, found {len(lines)}', file=sys.stderr)
        sys.exit(EXIT_ERROR)

    # Verify the header, remove it once checked
    layout = HEADER_UPDATED
    header = lines[0]
    if HEADER_LEGACY == header:
        layout = HEADER_LEGACY
    elif HEADER_UPDATED == header:
        layout = HEADER_PUBLICATION
        lines = [row + [""] for row in lines[1:]]
        return lines, layout
    elif (
        HEADER_SCHOLAR == header
        or HEADER_SCHOLAR_EXCERPT == header
        or HEADER_SCHOLAR_FULL == header
        or HEADER_SCHOLAR_FULL_CAT == header
    ):
        layout = HEADER_PUBLICATION
        data = lines[1:]
        seen_slugs: dict[str, int] = {}
        converted = []
        for row in data:
            if len(row) < len(HEADER_SCHOLAR):
                continue
            item = scholar_row_to_updated(row)
            slug = item[layout.index("url_slug")]
            if slug in seen_slugs:
                seen_slugs[slug] += 1
                item[layout.index("url_slug")] = f"{slug}-{seen_slugs[slug]}"
            else:
                seen_slugs[slug] = 1
            converted.append(item)
        return converted, layout
    else:
        print(header, file=sys.stderr)
        print(
            "The header of the file does not match the expected format "
            f"(expected {HEADER_LEGACY}, {HEADER_UPDATED}, {HEADER_SCHOLAR}, "
            f"{HEADER_SCHOLAR_EXCERPT}, {HEADER_SCHOLAR_FULL}, or {HEADER_SCHOLAR_FULL_CAT})",
            file=sys.stderr,
        )
        sys.exit(EXIT_ERROR)
    lines = lines[1:]

    # Return the lines and format
    return lines, layout

if __name__ == '__main__':
    # Make sure a filename was given
    if len(sys.argv) != 2:
        print('Usage: python3 publications.py [filename]', file=sys.stderr)
        sys.exit(EXIT_ERROR)

    # Make sure the filename is TSV or CSV
    filename = sys.argv[1]
    if not (filename.endswith('.csv') or filename.endswith('.tsv')):
        print(f'Expected a TSV or CSV file, got {filename}', file=sys.stderr)
        sys.exit(EXIT_ERROR)    

    # Read and process the lines
    lines, layout = read(filename)
    create_md(lines, layout)
