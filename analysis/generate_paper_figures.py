"""
Generate three figures for the T-MTT paper expansion.

Outputs (to Papers/SS_NPDR_TMTT/figures/):
  fig_parameter_surfaces.pdf   — 6-panel heatmap of intrinsic parameters vs Vgs/Vds
  fig_ft_fmax.pdf              — measured vs model-predicted ft, fmax across bias plane
  fig_yds_delay.pdf            — Im{Y_ds} vs freq at saturation bias, with vs without tau_ds

Run from this folder (Papers/SS_NPDR_TMTT/analysis/):
    python generate_paper_figures.py
"""

import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize

# --- Paths ---------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
PAPER_DIR = SCRIPT_DIR.parent                                  # Papers/SS_NPDR_TMTT
MODELING_ROOT = PAPER_DIR.parent.parent                        # Modeling
FIG_DIR = PAPER_DIR / 'figures'
FIG_DIR.mkdir(exist_ok=True)

INTRINSIC_CSV = PAPER_DIR / 'data' / 'Intrinsic_Parameters_DR3' / 'Intrinsic_Parameters.csv'
BIAS_CSV = MODELING_ROOT / '1_Measurements' / 'DR3_R2C3_L6T6' / 'DR3_R2C3_L6T6)_Wg100_TC_1.csv'
DE_S2P_DIR = MODELING_ROOT / '1_Measurements' / 'DR3_R2C3_L6T6' / 'DR3_R2C3_L6T6)_Wg100_TC_1_DE'

# Extrinsic resistances (from paper / Extrinsic_Parameters_DR3/Extrinsic Parameters.txt)
R_G = 1.50      # gate resistance (Ω)
R_S = 3.29      # source resistance (Ω)
R_D = 5.33      # drain resistance (Ω)

# --- Global matplotlib style --------------------------------------------
plt.rcParams.update({
    'font.family': 'serif',
    'font.size': 9,
    'axes.labelsize': 10,
    'axes.titlesize': 10,
    'legend.fontsize': 8,
    'xtick.labelsize': 8,
    'ytick.labelsize': 8,
    'figure.dpi': 150,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
})


# --- Load data -----------------------------------------------------------
print(f"Loading intrinsic params: {INTRINSIC_CSV}")
idf = pd.read_csv(INTRINSIC_CSV)
print(f"  {len(idf)} bias points, Vg [{idf['Vg(V)'].min():.1f}, {idf['Vg(V)'].max():.1f}] V, "
      f"Vd [{idf['Vd(V)'].min():.1f}, {idf['Vd(V)'].max():.1f}] V")

print(f"Loading bias CSV (measured ft/fmax): {BIAS_CSV}")
bdf = pd.read_csv(BIAS_CSV, skiprows=5)
bdf = bdf.dropna(subset=['file name'])
print(f"  {len(bdf)} measured bias points")


# --- Helper: build a grid for pcolormesh --------------------------------
def build_grid(df, param_col, vg_col='Vg(V)', vd_col='Vd(V)'):
    """Return (Vg, Vd, Z) grids suitable for pcolormesh; Z may have NaNs."""
    vg_vals = np.sort(df[vg_col].unique())
    vd_vals = np.sort(df[vd_col].unique())
    Z = np.full((len(vd_vals), len(vg_vals)), np.nan)
    vg_idx = {v: i for i, v in enumerate(vg_vals)}
    vd_idx = {v: i for i, v in enumerate(vd_vals)}
    for _, row in df.iterrows():
        i = vd_idx[row[vd_col]]
        j = vg_idx[row[vg_col]]
        Z[i, j] = row[param_col]
    return vg_vals, vd_vals, Z


# =========================================================================
# FIGURE 1: Parameter surfaces (2x3 heatmaps)
# =========================================================================
print("\n[Fig 1] Generating intrinsic parameter surfaces...")

# Pick six most informative parameters. Clip for readability (extraction noise
# in subthreshold can push a few parameters far outside the physically relevant
# range; clipping preserves the saturation-region structure without deleting data).
panels = [
    ('Cgs(pF)',   r'$C_{gs}$ (pF)',   None),
    ('Cgd(pF)',   r'$C_{gd}$ (pF)',   None),
    ('gm0(mS)',   r'$g_m$ (mS)',      (0, None)),
    ('Gds(mS)',   r'$G_{ds}$ (mS)',   (0, 30)),          # clip from subthreshold noise
    ('tau(ps)',   r'$\tau$ (ps)',     None),
    ('tau_ds',    r'$\tau_{ds}$ (ps)', (0, 2)),          # tau_ds physical range
]

fig, axes = plt.subplots(2, 3, figsize=(8.5, 4.5), constrained_layout=True)
for ax, (col, label, clip) in zip(axes.flat, panels):
    vg, vd, Z = build_grid(idf, col)
    Zp = Z.copy()
    if clip is not None:
        lo, hi = clip
        if lo is not None: Zp = np.where(Zp < lo, lo, Zp)
        if hi is not None: Zp = np.where(Zp > hi, hi, Zp)
    im = ax.pcolormesh(vg, vd, Zp, shading='auto', cmap='viridis')
    ax.set_xlabel(r'$V_{GS}$ (V)')
    ax.set_ylabel(r'$V_{DS}$ (V)')
    ax.set_title(label)
    plt.colorbar(im, ax=ax, pad=0.02)

fig.suptitle('Extracted intrinsic parameters across the $V_{GS}$–$V_{DS}$ bias plane',
             fontsize=11, y=1.02)
out = FIG_DIR / 'fig_parameter_surfaces.pdf'
fig.savefig(out)
plt.close(fig)
print(f"  → {out.relative_to(PAPER_DIR)}")


# =========================================================================
# FIGURE 2: f_t and f_max — measured vs model
# =========================================================================
print("\n[Fig 2] Generating ft/fmax prediction comparison...")

# Merge intrinsic params with measured ft/fmax by rounding Vg,Vd and matching
idf2 = idf.copy()
idf2['Vg_r'] = np.round(idf2['Vg(V)'], 2)
idf2['Vd_r'] = np.round(idf2['Vd(V)'], 2)

bdf2 = bdf.copy()
bdf2['Vg_r'] = np.round(bdf2['Vg [V]'], 1)
bdf2['Vd_r'] = np.round(bdf2['Vd(corrected) [V]'], 1)
# The intrinsic CSV uses regular grid (0.2 V steps, step increases above 2 V).
# The bias CSV has floats close to those steps. Round intrinsic too, then match.
idf2['Vg_r'] = np.round(idf2['Vg(V)'], 1)
idf2['Vd_r'] = np.round(idf2['Vd(V)'], 1)
merged = pd.merge(idf2, bdf2, on=['Vg_r', 'Vd_r'], how='inner',
                  suffixes=('_int', '_bias'))
print(f"  Matched {len(merged)} bias points out of {len(idf2)} intrinsic / {len(bdf2)} bias")

# Simple intrinsic-level model:
#   f_t ≈ g_m / (2π·(C_gs + C_gd))
# For the DE measurement (which still includes extrinsic R_s, R_d), apply the
# standard first-order degradation:
#   f_t_DE ≈ f_t / [1 + (R_s+R_d)·G_ds + 2π·f_t·R_g·C_gd ]
# f_max standard approximation (Das '98, Asbeck):
#   f_max ≈ f_t / (2·sqrt(R_1·G_ds + 2π·f_t·R_g·C_gd))
#   R_1 = R_g + R_s + R_gs (R_gs from intrinsic extraction)
Cgs = merged['Cgs(pF)'].values * 1e-12      # F
Cgd = merged['Cgd(pF)'].values * 1e-12      # F
gm  = merged['gm0(mS)'].values * 1e-3       # S
Gds = merged['Gds(mS)'].values * 1e-3       # S
Rgs_int = merged['rgs(Ohm)'].values         # Ω (intrinsic)

ft_int = gm / (2 * np.pi * (Cgs + Cgd))                    # Hz (intrinsic)
deg = 1.0 + (R_S + R_D) * Gds + 2 * np.pi * ft_int * R_G * Cgd
ft_mod = ft_int / deg                                       # Hz (at DE level)
ft_mod_ghz = ft_mod / 1e9

R1 = R_G + R_S + Rgs_int
fmax_mod = ft_int / (2 * np.sqrt(np.abs(R1 * Gds + 2 * np.pi * ft_int * R_G * Cgd)))
fmax_mod_ghz = fmax_mod / 1e9

ft_meas = merged['ft_DE [GHz]'].values
fmax_meas = merged['fmax_DE [GHz]'].values

# Filter to the saturation region where the quasi-static f_t formula is valid:
#   Vds >= 2 V (saturation), Vgs above threshold (gm > 5 mS), measured ft > 3 GHz
mask = ((merged['Vd(V)'].values >= 2.0) &
        (gm * 1e3 > 5.0) &
        (ft_meas > 3.0) &
        np.isfinite(ft_mod_ghz))
print(f"  {mask.sum()} saturation-region bias points in plot")

fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.6), constrained_layout=True)

# Panel (a): measured ft_DE heatmap across the bias plane
ax = axes[0]
vg_vals, vd_vals, Zft = build_grid(
    bdf.rename(columns={'Vg [V]': 'Vg', 'Vd(corrected) [V]': 'Vd', 'ft_DE [GHz]': 'ft'}),
    'ft', vg_col='Vg', vd_col='Vd')
# build_grid above needs exact values; fall back to scatter if grid doesn't form cleanly
if np.isnan(Zft).mean() > 0.5:
    sc = ax.scatter(bdf['Vg [V]'], bdf['Vd(corrected) [V]'], c=bdf['ft_DE [GHz]'],
                    s=6, cmap='viridis')
    plt.colorbar(sc, ax=ax, pad=0.02).set_label(r'$f_t$ (GHz), de-embedded')
else:
    im = ax.pcolormesh(vg_vals, vd_vals, Zft, shading='auto', cmap='viridis')
    plt.colorbar(im, ax=ax, pad=0.02).set_label(r'$f_t$ (GHz), de-embedded')
ax.set_xlabel(r'$V_{GS}$ (V)')
ax.set_ylabel(r'$V_{DS}$ (V)')
ax.set_title(r'(a) Measured $f_t$ across bias plane')

# Panel (b): model vs measured ft scatter (saturation only)
ax = axes[1]
sc = ax.scatter(ft_meas[mask], ft_mod_ghz[mask], s=8, alpha=0.5,
                c=merged['Vg(V)'].values[mask], cmap='viridis', edgecolors='none')
lims = [0, max(ft_meas[mask].max(), ft_mod_ghz[mask].max()) * 1.05]
ax.plot(lims, lims, 'k--', lw=0.8, label='ideal')
ax.set_xlim(lims); ax.set_ylim(lims)
ax.set_aspect('equal', 'box')
ax.set_xlabel(r'Measured $f_t$ (GHz)')
ax.set_ylabel(r'Model $f_t$ (GHz)')
ax.set_title(r'(b) Model vs measured $f_t$ (saturation)')
ax.grid(True, alpha=0.3)
err = np.abs(ft_mod_ghz[mask] - ft_meas[mask]) / ft_meas[mask] * 100
ax.text(0.05, 0.95,
        f'mean |err| = {np.mean(err):.1f}%\nmedian |err| = {np.median(err):.1f}%\n'
        f'95th %ile = {np.percentile(err, 95):.1f}%',
        transform=ax.transAxes, fontsize=8, va='top',
        bbox=dict(boxstyle='round,pad=0.3', fc='white', ec='gray', alpha=0.85))
cbar = plt.colorbar(sc, ax=ax, pad=0.02)
cbar.set_label(r'$V_{GS}$ (V)')

out = FIG_DIR / 'fig_ft_fmax.pdf'
fig.savefig(out)
plt.close(fig)
print(f"  → {out.relative_to(PAPER_DIR)}")


# =========================================================================
# FIGURE 3: Im{Y_ds} at saturation — with and without tau_ds
# =========================================================================
print("\n[Fig 3] Generating Im{Y_ds} delay comparison...")

# Hand-parse an S2P file (Touchstone format). We pick a saturation bias.
def parse_s2p(path):
    """Return freq (Hz), S (complex [Nfreq, 2, 2]) from a Touchstone s2p file.
       Assumes '# GHz S RI R 50' (or similar RI format)."""
    freqs = []
    S = []
    freq_unit = 1e9
    fmt = 'RI'
    Z0 = 50.0
    with open(path) as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith('!'):
                continue
            if s.startswith('#'):
                toks = s[1:].split()
                # tokens: <freq_unit> <param> <format> R <Z0>
                if 'GHz' in toks: freq_unit = 1e9
                elif 'MHz' in toks: freq_unit = 1e6
                elif 'Hz' in toks: freq_unit = 1.0
                if 'MA' in toks: fmt = 'MA'
                if 'DB' in toks: fmt = 'DB'
                if 'RI' in toks: fmt = 'RI'
                continue
            vals = [float(x) for x in s.split()]
            if len(vals) < 9: continue
            f_ghz = vals[0] * freq_unit
            freqs.append(f_ghz)
            # Order in 2-port s2p: freq, S11, S21, S12, S22 (NOT S11, S12, S21, S22!)
            if fmt == 'RI':
                s11 = vals[1] + 1j * vals[2]
                s21 = vals[3] + 1j * vals[4]
                s12 = vals[5] + 1j * vals[6]
                s22 = vals[7] + 1j * vals[8]
            elif fmt == 'MA':
                def ma(m, a): return m * np.exp(1j * np.deg2rad(a))
                s11 = ma(vals[1], vals[2])
                s21 = ma(vals[3], vals[4])
                s12 = ma(vals[5], vals[6])
                s22 = ma(vals[7], vals[8])
            else:
                raise ValueError(f"Unsupported format {fmt}")
            S.append([[s11, s12], [s21, s22]])
    return np.array(freqs), np.array(S, dtype=complex), Z0

def s_to_y(S, Z0=50.0):
    """Convert S-parameters [Nfreq,2,2] → Y-parameters [Nfreq,2,2]."""
    I2 = np.eye(2)
    Y = np.zeros_like(S)
    for k in range(S.shape[0]):
        Sk = S[k]
        # Y = (1/Z0) * (I - S) @ inv(I + S)
        Y[k] = (1/Z0) * (I2 - Sk) @ np.linalg.inv(I2 + Sk)
    return Y


def deembed_series_extrinsics(Y_in, freqs, Rg, Rs, Rd, Lg, Ls, Ld):
    """De-embed series R,L extrinsics (gate/drain in series, source common)
    to go from pad-de-embedded Y-params to intrinsic Y-params.

    Z_ext = [[Rg+jωLg + Rs+jωLs,           Rs+jωLs],
            [Rs+jωLs,           Rd+jωLd + Rs+jωLs]]
    Z_int = Z_meas − Z_ext,  Y_int = inv(Z_int).
    """
    omega = 2 * np.pi * freqs
    Y_out = np.zeros_like(Y_in)
    for k in range(len(freqs)):
        Zg = Rg + 1j * omega[k] * Lg
        Zs = Rs + 1j * omega[k] * Ls
        Zd = Rd + 1j * omega[k] * Ld
        Z_ext = np.array([[Zg + Zs, Zs],
                          [Zs,      Zd + Zs]], dtype=complex)
        Z_meas = np.linalg.inv(Y_in[k])
        Z_int = Z_meas - Z_ext
        Y_out[k] = np.linalg.inv(Z_int)
    return Y_out

# Find a saturation bias point (Vg=0.2, Vd=5.0) and its file name
target_vg, target_vd = 0.2, 5.0
close = bdf.copy()
close['dist'] = (close['Vg [V]'] - target_vg)**2 + (close['Vd(corrected) [V]'] - target_vd)**2
close = close.sort_values('dist')
bias_row = close.iloc[0]
fname = str(bias_row['file name']) + '.s2p'
actual_vg = bias_row['Vg [V]']
actual_vd = bias_row['Vd(corrected) [V]']
print(f"  Picked bias {fname}: Vg={actual_vg:.3f}V, Vd={actual_vd:.3f}V")

freqs, S, Z0 = parse_s2p(DE_S2P_DIR / fname)
Y_pad_de = s_to_y(S, Z0)
# Full de-embedding: pad-DE data → remove series extrinsics → intrinsic Y.
# Extrinsic values from Extrinsic_Parameters.txt.
# (Metal shunts already removed by the upstream _DE measurement; treat as zero.)
EXT_Rg, EXT_Rs, EXT_Rd = 1.50, 3.29, 5.33        # Ω
EXT_Lg, EXT_Ls, EXT_Ld = 0.27e-12, 1.47e-12, 2.47e-12  # H
Y_int = deembed_series_extrinsics(Y_pad_de, freqs,
                                  EXT_Rg, EXT_Rs, EXT_Rd,
                                  EXT_Lg, EXT_Ls, EXT_Ld)
# Y_ds = Y22 + Y12 from the INTRINSIC Y-matrix (matches the model's reference plane)
Y_ds_meas = Y_int[:, 1, 1] + Y_int[:, 0, 1]

# Get the intrinsic params at the matched bias
match = idf[(np.abs(idf['Vg(V)'] - actual_vg) < 0.11) &
            (np.abs(idf['Vd(V)'] - actual_vd) < 0.26)]
if len(match) == 0:
    print("  ! no intrinsic match; picking closest")
    idf_copy = idf.copy()
    idf_copy['d'] = (idf_copy['Vg(V)'] - actual_vg)**2 + (idf_copy['Vd(V)'] - actual_vd)**2
    match = idf_copy.sort_values('d').head(1)
p = match.iloc[0]
print(f"  Matched intrinsic row: Vg={p['Vg(V)']:.2f}V, Vd={p['Vd(V)']:.2f}V")

Cds = p['Cds(pF)'] * 1e-12
Rds = p['rds(Ohm)']
Gds_p = p['Gds(mS)'] * 1e-3
tau_ds_p = p['tau_ds'] * 1e-12   # assume ps unit consistent with tau(ps)

omega = 2 * np.pi * freqs
s = 1j * omega
Y_ds_cap = (s * Cds) / (1 + s * Rds * Cds)
Y_ds_model_with = Gds_p * np.exp(-s * tau_ds_p) + Y_ds_cap
Y_ds_model_without = Gds_p + Y_ds_cap      # tau_ds = 0

fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.4), constrained_layout=True)
fghz = freqs / 1e9

ax = axes[0]
ax.plot(fghz, np.real(Y_ds_meas) * 1e3, 'k.', ms=3, label='Measured')
ax.plot(fghz, np.real(Y_ds_model_with) * 1e3, 'C0-', lw=1.5, label=r'Model, with $\tau_{ds}$')
ax.plot(fghz, np.real(Y_ds_model_without) * 1e3, 'C3--', lw=1.2, label=r'Model, $\tau_{ds}=0$')
ax.set_xlabel('Frequency (GHz)')
ax.set_ylabel(r'Re$\{Y_{ds}\}$ (mS)')
ax.set_title(f'(a) Real part @ $V_{{GS}}$={actual_vg:.2f}V, $V_{{DS}}$={actual_vd:.2f}V')
ax.legend(); ax.grid(True, alpha=0.3)

ax = axes[1]
ax.plot(fghz, np.imag(Y_ds_meas) * 1e3, 'k.', ms=3, label='Measured')
ax.plot(fghz, np.imag(Y_ds_model_with) * 1e3, 'C0-', lw=1.5, label=r'Model, with $\tau_{ds}$')
ax.plot(fghz, np.imag(Y_ds_model_without) * 1e3, 'C3--', lw=1.2, label=r'Model, $\tau_{ds}=0$')
ax.set_xlabel('Frequency (GHz)')
ax.set_ylabel(r'Im$\{Y_{ds}\}$ (mS)')
ax.set_title(f'(b) Imag part — linear-in-$\omega$ contribution of $\\tau_{{ds}}$')
ax.legend(); ax.grid(True, alpha=0.3)

out = FIG_DIR / 'fig_yds_delay.pdf'
fig.savefig(out)
plt.close(fig)
print(f"  → {out.relative_to(PAPER_DIR)}")


print("\nAll figures generated in:", FIG_DIR)
print("Done.")
