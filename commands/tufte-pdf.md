---
name: tufte-pdf
description: Convert a markdown file to a Tufte-style PDF via pandoc + pdflatex
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - Glob
  - Grep
arguments:
  - name: file
    description: Path to the markdown file to convert
    required: true
---

Convert the markdown file at `$ARGUMENTS` to a Tufte-style PDF using the tufte-press pipeline.

## Prerequisites

Verify these are installed (fail fast if not):
- `pandoc` (>= 2.17)
- `pdflatex` with packages: tufte-book, tgpagella, fvextra, titlesec, microtype, framed, etoolbox, newunicodechar
- `python3`

Check with:
```bash
pandoc --version | head -1
kpsewhich tufte-book.cls fvextra.sty tgpagella.sty
```

## Pipeline

The plugin root is `${CLAUDE_PLUGIN_ROOT}` which contains:
- `scripts/preprocess-for-tufte.py` — emoji replacement, URL stripping, blank-line-before-headers
- `scripts/tufte-template.yaml` — pandoc YAML front matter with all LaTeX configuration

### Step 1: Resolve paths

```
INPUT="$ARGUMENTS"        # the markdown file
OUTPUT="${INPUT%.md}.pdf"  # same name, .pdf extension
PLUGIN_ROOT is the directory containing this command's plugin
PREPROCESS="${PLUGIN_ROOT}/scripts/preprocess-for-tufte.py"
TEMPLATE="${PLUGIN_ROOT}/scripts/tufte-template.yaml"
TMPDIR=$(mktemp -d)
```

### Step 2: Check for YAML front matter in the source file

Read the first few lines of the input file. If it already has YAML front matter (`---` on line 1), the template's front matter needs to be **merged** — the source file's `title`, `author`, `date`, `subtitle` should override the template defaults. If the source has no front matter, the template is used as-is and the user should be prompted for title/author/date.

If the source file has no front matter:
1. Ask the user for title, author, and date (or use sensible defaults from the filename)
2. Create a merged YAML block with those values plus the template's `header-includes`

If the source file has front matter:
1. Extract it
2. Merge with the template (source values override, template's `header-includes` is always used)

### Step 3: Preprocess

```bash
python3 "$PREPROCESS" "$INPUT" "$TMPDIR/processed.md"
```

### Step 4: Assemble final markdown

Prepend the merged YAML front matter to the preprocessed markdown:

```bash
cat "$TMPDIR/frontmatter.yaml" "$TMPDIR/processed.md" > "$TMPDIR/final.md"
```

### Step 5: Build PDF

```bash
pandoc "$TMPDIR/final.md" --pdf-engine=pdflatex -o "$OUTPUT"
```

If this fails, read the error output carefully:
- **Unicode character errors**: Add the character to the preprocessor's EMOJI_MAP or strip it
- **Font not found**: Check `fc-list` and `kpsewhich` for available fonts
- **Overfull hbox**: Usually acceptable; if extreme, check for missing `breaklines` support
- **Missing package**: Install with `tlmgr install <package>` or `apt install texlive-latex-extra`

### Step 6: Verify

Run `pdfinfo "$OUTPUT"` and report page count and file size.

### Step 7: Cleanup

```bash
rm -rf "$TMPDIR"
```

## Design Notes

- **Font stack**: TeX Gyre Pagella (body), system sans-serif via LaTeX (headings), Courier (code)
- **No code background shading** — clean white, Tufte-appropriate
- **Code blocks wrap** via fvextra `breaklines=true,breakanywhere=true` — both `Highlighting` (syntax-highlighted) and `verbatim` (plain fenced) environments
- **Heading hierarchy**: chapter > section (`\Large\bfseries`) > subsection (`\large\bfseries`) > paragraph (`\normalsize\bfseries`) > subparagraph (`\normalsize\itshape`)
- **Tufte margins**: 4.5in text, 2in margin for notes, 0.35in gutter
- **Blockquotes**: italic, indented, Tufte-esque
- **`\subsubsection` patched** because tufte-book doesn't define it but pandoc's `###` maps to it

## Heading Level Mapping

| Markdown | LaTeX | Visual Weight |
|----------|-------|--------------|
| `#`      | `\chapter` | Huge, sans-serif |
| `##`     | `\section` | Large, bold, sans-serif |
| `###`    | `\subsection` | Large, bold, sans-serif |
| `####`   | `\paragraph` | Normal, bold, sans-serif |
| `#####`  | `\subparagraph` | Normal, italic, sans-serif |
