# Manuscript folder

LaTeX source for the T-MTT submission. Open this folder directly in VS Code (File → Open Folder) — the `.vscode/settings.json` here configures LaTeX Workshop for you.

## Dropping in the Overleaf source

1. In Overleaf, open the RFIT submission project.
2. Menu → Download → **Source** — this gives you a `.zip` with all `.tex`, `.bib`, and figure files.
3. Extract the zip into this `manuscript/` folder so the files sit next to `README.md`.
4. If your root tex file isn't called `main.tex`, either:
   - Rename it to `main.tex` (simplest), **or**
   - Edit `.latexmkrc`: change `@default_files = ('main.tex');` to your actual root filename.
5. Hit **Ctrl+Alt+B** in VS Code to build. First build will pull in missing MiKTeX packages; click "Install" when prompted.

## Build commands

- **Ctrl+Alt+B** — full build (latexmk → pdflatex → bibtex → pdflatex → pdflatex)
- **Ctrl+Alt+V** — toggle PDF preview panel
- **Ctrl+Alt+C** — clean auxiliary files (`.aux`, `.log`, `.out`, `.bbl`, etc.)
- **Ctrl+Alt+X** — kill a stuck build
- **Ctrl+click** on anything in the PDF → jumps to the source line
- **Ctrl+Alt+J** with cursor in tex → jumps forward to that position in the PDF

From the command line (PowerShell, from this folder):

```powershell
latexmk -pdf main.tex     # builds
latexmk -c                # cleans aux files
latexmk -C                # cleans aux files AND the PDF
```

## File conventions

If you want to split the paper across section files (recommended for anything >50 lines of body text), use this pattern:

```
manuscript/
├── main.tex                 # \documentclass, preamble, \input{...} calls
├── sections/
│   ├── introduction.tex
│   ├── method.tex
│   ├── results.tex
│   └── conclusion.tex
├── references.bib
└── figures/
    ├── device_cross_section.pdf
    ├── equivalent_circuit.pdf
    └── ...
```

In `main.tex`:

```latex
\input{sections/introduction}
\input{sections/method}
...
```

Each section file has no preamble and no `\begin{document}` — just section content.

## Figures

Keep all paper figures in `figures/` and reference them with relative paths:

```latex
\includegraphics[width=\columnwidth]{figures/device_cross_section.pdf}
```

For T-MTT, prefer `.pdf` (vector) over `.png` where possible — crisp at any zoom and IEEE is happy with it. Matplotlib's `savefig('x.pdf')` gives you vector output for free.

## Bibliography

IEEEtran uses classical BibTeX, not BibLaTeX/biber. So keep:

```latex
\bibliographystyle{IEEEtran}
\bibliography{references}
```

in `main.tex`, and put entries in `references.bib`. Don't add `\usepackage{biblatex}` — it'll conflict with IEEEtran's bib style.

## latexdiff for review comments

When you want to show your advisor what changed between two versions of the paper:

```powershell
latexdiff old_main.tex new_main.tex > diff.tex
latexmk -pdf diff.tex
```

Red strikethrough = removed, blue underline = added. Perfect for T-MTT revision rounds.

## Git workflow

```powershell
git status                # see what changed
git add main.tex sections/*.tex references.bib
git commit -m "expand derivation of eq. (11)"
git push                  # once remote is set
```

Build outputs (`.aux`, `.log`, `.pdf`, etc.) are in `.gitignore` and won't be committed. The `.pdf` is also ignored because it's regenerable — if you want a snapshot to share, email or attach it separately.
