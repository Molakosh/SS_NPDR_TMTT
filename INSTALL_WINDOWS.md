# Offline LaTeX Setup — Windows

One-time install. Total download ~1 GB, hands-on time ~20 min plus background installs.

## 1. MiKTeX (LaTeX distribution)

MiKTeX is lighter than TeX Live and auto-installs packages on-demand, which matches how most people actually work.

1. Go to <https://miktex.org/download>, grab the **"Basic MiKTeX Installer"** for Windows.
2. Run the installer. On the "Settings" page:
   - Install for **just me** (avoids UAC prompts on every package install)
   - Preferred paper: **Letter**
   - **"Install missing packages on-the-fly": Yes**
3. After install, open **MiKTeX Console** → Updates → check for updates, install all. This takes a few minutes.

_Alternative: TeX Live (<https://tug.org/texlive/>). Heavier install (~7 GB) but ships every CTAN package up front. Either works._

## 2. Strawberry Perl (for `latexmk`)

`latexmk` is the build orchestrator — it figures out how many times to run pdflatex + bibtex and stops when the document stabilizes. On Windows it needs Perl.

1. <https://strawberryperl.com> → download the 64-bit MSI.
2. Install with defaults. It adds itself to PATH automatically.

## 3. Git for Windows

If you don't already have it: <https://git-scm.com/download/win>. Install with defaults.

Quick check:

```powershell
git --version
git config --global user.name "Erfan Shabani"
git config --global user.email "erfanshabani@ucsb.edu"
```

## 4. VS Code + extensions

1. Install VS Code: <https://code.visualstudio.com>.
2. Launch VS Code → Extensions panel (Ctrl+Shift+X) → install:
   - **LaTeX Workshop** (James Yu) — the core extension
   - **LaTeX Utilities** (tecosaur) — optional, adds helpers
   - **GitLens** — optional, nicer git UI

## 5. Verify everything works

Open PowerShell and run:

```powershell
pdflatex --version
latexmk --version
perl --version
git --version
code --version
```

Each should print a version. If any say "not recognized", close & reopen PowerShell (PATH changes need a fresh shell), then retry. If still missing, MiKTeX / Strawberry Perl / VS Code may not have added themselves to PATH — re-run their installer and check "Add to PATH".

## 6. First compile smoke test

After you've downloaded your Overleaf source into `manuscript/` (see `manuscript/README.md`):

1. Open the `Papers/SS_NPDR_TMTT/manuscript/` folder in VS Code (File → Open Folder).
2. Open `main.tex` (or whatever your root file is called — rename to `main.tex` if different).
3. Hit **Ctrl+Alt+B** to build. First build triggers MiKTeX to install missing packages on-the-fly — answer "Install" to each prompt (or toggle "Always install missing packages" in MiKTeX Console to stop asking).
4. PDF should open in a side panel. If it doesn't, Ctrl+Alt+V toggles the preview.

## Troubleshooting

**"! LaTeX Error: File `IEEEtran.cls' not found."** — MiKTeX should auto-install. If it doesn't prompt, open MiKTeX Console → Packages → search "ieeetran" → Install.

**"Cannot find latexmk"** — Strawberry Perl not installed or PATH not refreshed. Close VS Code and PowerShell, reopen both.

**Preview doesn't update on save** — VS Code: Ctrl+, → search "latex-workshop.latex.autoBuild.run" → set to `onSave`. (Already set in `.vscode/settings.json`, but a stale session may not have picked it up.)

**Biber vs BibTeX confusion** — If your bibliography uses `\usepackage{biblatex}` you need `biber`. If it uses `\bibliographystyle{IEEEtran}` + `\bibliography{...}` (the classical path), you need `bibtex`. The `.latexmkrc` here defaults to BibTeX which is what IEEEtran expects.

## 7. Initialize the git repo

Open PowerShell, `cd` to the paper folder, then:

```powershell
cd "C:\...\Modeling\Papers\SS_NPDR_TMTT"
git init -b main
git add .
git commit -m "Initial: LaTeX toolchain + install guide"
```

(The `.gitignore` at this folder already excludes `data/` and all LaTeX build outputs, so `git add .` is safe.)

To push to GitHub later:

```powershell
# one-time: create an empty repo on github.com first, then:
git remote add origin https://github.com/<user>/<repo>.git
git push -u origin main
```

## What's next

After verifying the tools work:
- Paste your Overleaf source into `manuscript/` (see `manuscript/README.md`).
- `git add manuscript/` and commit.
- Hit Ctrl+Alt+B and start writing.
