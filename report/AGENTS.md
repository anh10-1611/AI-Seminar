# Agent instructions: writing the report (IEEE conference style, LaTeX)

Applies to everything in `report/`. Project-wide rules are in [../AGENTS.md](../AGENTS.md).

## Files and build

- `Report.tex` is the main file. It only holds the preamble, title, abstract and `\input`s. Content goes in `sections/*.tex`, one file per owner (see the owner comment at the top of each file). Edit only the section you were asked to.
- `IEEEtran.cls` and `IEEEtran.bst` are the official IEEE files. Never edit them, and never change margins, fonts, column widths or spacing (`\vspace`, `\baselinestretch`, `\small` on body text) to gain room.
- Build with `powershell -ExecutionPolicy Bypass -File report/build.ps1` (pdflatex, bibtex, pdflatex ×2), or the VS Code recipe "pdflatex -> bibtex -> pdflatex x2". It prints log warnings and the number of open placeholders.
- MiKTeX auto-install is off: a missing package opens a dialog and hangs the build. Before adding `\usepackage{x}`, check that `x.sty` exists under `%LOCALAPPDATA%\Programs\MiKTeX\tex`. Prefer the packages already loaded: `cite`, `amsmath`, `amssymb`, `booktabs`, `array`, `xcolor`, `hyperref`.
- A section is done when the build shows no undefined references or citations, no overfull boxes from your section, and no `\todo`/`\tbd` left in it. Render the PDF and look at the pages you changed.

## What goes in the report (spec 3.2)

- **Numbers and insights only. Plots stay in the notebooks.** Refer to them as "the class distributions in the notebook (Section 2.1)". Results are presented as tables plus interpreting text.
- Every number must trace to a notebook output or a `results/` CSV. Never estimate, round differently from the source, or fill a gap with a plausible value. Leave `\tbd` instead and report it.
- Required parts:
  - member information and the work-assignment table with completion % (`sections/team.tex`);
  - a short description of how Â is built and stored (`sections/method.tex`);
  - per-dataset results;
  - the cross-dataset comparison;
  - references;
  - the GenAI appendix with key prompts.
- Each dataset section keeps the same subsections and tables in the same order as the others, so the three can be compared side by side.

## IEEE style

**Structure and headings**
- `\section{Title Case Heading}`. IEEEtran sets the numbering and small caps; never type numbers into headings.
- Abstract: one paragraph, 150–250 words, with no citations, equations or undefined abbreviations. Keywords go in `IEEEkeywords`.
- Define each abbreviation at first use in the abstract and again in the body: "graph convolutional network (GCN)". Use it consistently after that.

**Tables**
- Caption goes **above** the tabular: `\caption` before `\begin{tabular}`. Title Case caption, no final period. IEEEtran numbers tables with Roman numerals automatically.
- `booktabs` rules only (`\toprule`, `\midrule`, `\bottomrule`). No vertical lines and no `\hline` grids.
- Units go in the column header ("Test acc. (%)"), not in every cell. Right- or centre-align numbers; use the same decimals within a column.
- Placement `[!t]`. Use `table*` for full-width tables, which only float to the top of a later page. Define a table right after the paragraph that first cites it.
- Every table is cited in the text before it appears: `Table~\ref{tab:cora-results}`.

**Figures** (only if one is ever essential): caption **below**, `[!t]`, `\includegraphics[width=\columnwidth]`, and cite in text as `Fig.~\ref{fig:x}` ("Figure" only at the start of a sentence).

**Equations**
- Number only the ones you refer to. Refer to them as `\eqref{eq:ahat}`, which renders "(1)". Write "Equation (1)" only at the start of a sentence.
- Punctuate displayed equations as part of the sentence. Define every symbol right after its first use.
- Notation follows the spec: $A$, $\tilde A = A + I$, $\hat A$ (`\Ahat`), $X$, $H^{(\ell)}$, $W^{(\ell)}$, $Z$, $h$ for edge homophily, $L$ for depth, $k$ for labels per class.
- Text subscripts are upright: $V_{\mathrm{train}}$.

**Citations and references**
- Cite with `\cite{key}` and combine as `\cite{a,b}` (renders [1], [2] or [1]–[3]). Treat citations as notes, not nouns: write "Kipf and Welling~\cite{kipf2017gcn} proposed", not "\cite{kipf2017gcn} proposed".
- Always put a non-breaking space before `\cite`, `\ref` and `\eqref`: `GCN~\cite{...}`, `Table~\ref{...}`.
- Every source used goes in `references.bib`: papers, library documentation, tutorials, GitHub repositories. Web sources use `@misc` with `howpublished = {\url{...}}` and `note = {Accessed: Mon. DD, YYYY}`. IEEEtran.bst numbers entries in order of first citation; uncited entries don't print.

**Numbers and units**
- Thousands with `{,}`: `2{,}708`. Write "mean ± std over 10 seeds" with `\pmstd{81.5}{0.5}`, one decimal place for percentages.
- Differences in accuracy are in percentage points ("pp"), not "%".
- Put a space between a number and its unit (1.55~GB); use `$\times$`, not "x".

**Prose**
- Past tense for what we did ("We tuned…"), present tense for what results show ("The GCN outperforms…"). "We" is fine.
- Every claim is backed by a table, a cited source, or a notebook output. Use hedged wording when the evidence is three datasets ("suggests", "is consistent with"). Avoid "obviously", "very", "significantly" (unless a test was run), and promotional language.
- Insights explain *why*: tie results to homophily, degree, receptive field, label count. Don't just restate the numbers in the table.
- Keep each dataset section to about 1–1.5 pages; text that only restates a table should be cut.

## Final check before submitting

1. The build reports 0 open placeholders, no undefined references, and no overfull boxes.
2. No figure or table is split across a page break, and no wide table is stranded alone after the references.
3. All four members are listed with IDs, and completion % is filled in.
4. The GenAI appendix has rows from every member.
5. Every number in the report was spot-checked against its notebook or CSV.
6. The PDF is copied to the archive as `Report.pdf` by `scripts/make_submission.py`.
