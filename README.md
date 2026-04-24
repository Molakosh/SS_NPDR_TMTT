# Small-Signal Model for N-Polar GaN MISHEMTs — T-MTT Submission

Paper on the π-network cold-FET extraction + τ_ds delay term in the output conductance. Rejected from RFIT (conference); now targeting IEEE Transactions on Microwave Theory and Techniques.

## Folder layout

- `manuscript/` — draft PDF and (when we write it) LaTeX source, bibliography, reviewer responses.
- `figures/` — final figures destined for the paper: Fig. 1 (device cross-section + OPEN/SHORT), Fig. 2 (equivalent circuits), Fig. 3 (resistance extraction), Fig. 4a-c (S- and Y-parameter error heatmaps + histograms), plus anything new we add for the T-MTT expansion.
- `data/` — the exact extractions the paper results are built on. Right now this is a snapshot of `2_SmallSignal/results/DR3_R2C3_L6T6/` (DC_Extractions, Extrinsic_Parameters, Intrinsic_Parameters). Keep this frozen once the paper is submitted so results stay reproducible.
- `analysis/` — new analyses we're generating for the T-MTT version (τ_ds identifiability, parameter-surface validation, ft/fmax prediction, etc.). Scripts live here too.
- `supplementary/` — anything that lands in a journal's supplementary material tab (full-bias error maps per element, extended tables, raw dumps).
- `references/` — cited PDFs and notes we're using while writing.

## Source-of-truth pointers

- Raw measurements:    `../../1_Measurements/DR3_R2C3_L6T6/`
- Paper-method extraction scripts: `../../2_SmallSignal/scripts/` (Handler.py + Plotter.py — deterministic π-network path)
- ANN/neural refinement (separate work, not in this paper): `../../3_ANN/`

## T-MTT expansion targets (working list)

1. Derive equations (1)–(6) from the π-network circuit. (IMS length forced dropping the derivation.)
2. Derive or empirically validate equation (11): τ_ds = τ − C_gs·R_gs + C_gd·R_gd.
3. Add bias-dependent intrinsic parameter surfaces (C_gs, g_m, τ, τ_ds, C_ds, R_ds) — show smooth physical trends across VGS–VDS.
4. Add direct comparison: Im{Y_ds} fit with vs. without τ_ds term, highlighting the linear-in-ω signature.
5. Treat the Y_22 ambiguity rigorously — identifiability / condition-number analysis over C_ds / R_ds / τ_ds.
6. Predicted vs. measured f_t / f_max across the bias plane (columns already in the bias CSV).
7. Independent-method cross-check on a few bias points (e.g. vs. Jarndal/Kompa).
8. Comparison table vs. references [8]–[20] — topology, bias coverage, fitting vs. algorithmic, reported accuracy.
9. Second-device reproducibility (candidate: PRSD8a G5 die, already extracted in `../../2_SmallSignal/results/PRSD8a_x3y1_G5/`).
10. Title: drop the "IMS" prefix for the journal version.
