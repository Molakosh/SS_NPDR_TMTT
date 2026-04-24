# latexmk configuration for T-MTT manuscript
# Reference: https://mg.readthedocs.io/latexmk.html

# Use pdflatex (not lualatex or xelatex) — IEEEtran is happiest with pdflatex.
$pdf_mode = 1;

# pdflatex flags:
#   -synctex=1           → enables forward/reverse search in VS Code
#   -interaction=nonstopmode → don't halt on errors, dump them to log instead
#   -file-line-error     → error messages include filename:line (clickable in VS Code)
$pdflatex = 'pdflatex -synctex=1 -interaction=nonstopmode -file-line-error %O %S';

# Bibliography: use classical BibTeX (IEEEtran's default), not biber.
$bibtex_use = 2;

# Default root file if latexmk is called with no arg. Change this if your
# Overleaf export uses a different root name.
@default_files = ('main.tex');

# Don't pollute the folder with intermediate files — aux, log, etc. go next to main.tex
# but that's fine since .gitignore covers them. Uncomment to redirect them:
#$out_dir = 'build';
#$aux_dir = 'build';

# File extensions to delete with `latexmk -c` (clean) beyond the defaults.
$clean_ext = 'synctex.gz synctex.gz(busy) run.xml bbl';
