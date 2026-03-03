"""
Buckley-Leverett Fractional Flow & Frontal Advance Analyzer
============================================================
Streamlit web application for petroleum reservoir engineering
analysis using the Buckley-Leverett method with Welge tangent construction.
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

from engine import BLEngine, BLParams

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Buckley-Leverett Analyzer",
    page_icon="\U0001F6E2\uFE0F",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Dark theme styling
# ---------------------------------------------------------------------------
MPL_STYLE = {
    'figure.facecolor': '#0e1117',
    'axes.facecolor': '#16213e',
    'axes.edgecolor': '#2a2a4a',
    'axes.labelcolor': '#e0e0e0',
    'axes.titlesize': 13,
    'axes.titleweight': 'bold',
    'axes.titlecolor': '#e0e0e0',
    'axes.grid': True,
    'grid.color': '#2a2a4a',
    'grid.alpha': 0.5,
    'grid.linestyle': '--',
    'xtick.color': '#a0a0b0',
    'ytick.color': '#a0a0b0',
    'text.color': '#e0e0e0',
    'legend.facecolor': '#16213e',
    'legend.edgecolor': '#2a2a4a',
    'legend.fontsize': 10,
    'legend.labelcolor': '#e0e0e0',
    'font.family': 'sans-serif',
    'figure.autolayout': True,
    'savefig.facecolor': '#0e1117',
    'savefig.edgecolor': '#0e1117',
}

COLOR_KRW = '#00bcd4'
COLOR_KRO = '#e94560'
COLOR_FW = '#00bcd4'
COLOR_TANGENT = '#ffd700'
COLOR_DFW = '#26c6da'
COLOR_PROFILE = '#00bcd4'
COLOR_GHOST = '#4a4a6a'
COLOR_RF_PRE = '#00bcd4'
COLOR_RF_POST = '#e94560'
COLOR_MARKER = '#ffd700'
COLOR_ANNOTATION = '#ffd700'
COLOR_VLINE = '#ffd700'
BG_CARD = '#0f3460'

plt.rcParams.update(MPL_STYLE)

# ---------------------------------------------------------------------------
# Sidebar — Input Parameters
# ---------------------------------------------------------------------------
st.sidebar.title("Input Parameters")

st.sidebar.subheader("Rock & Fluid Properties")
Swc = st.sidebar.slider("Connate Water Sat. (Swc)", 0.05, 0.40, 0.20, 0.01)
Sor = st.sidebar.slider("Residual Oil Sat. (Sor)", 0.05, 0.45, 0.25, 0.01)
krw_end = st.sidebar.slider("End-pt Water Rel. Perm. (krw\u00b0)", 0.05, 1.00, 0.40, 0.01)
kro_end = st.sidebar.slider("End-pt Oil Rel. Perm. (kro\u00b0)", 0.05, 1.00, 0.90, 0.01)
nw = st.sidebar.slider("Corey Water Exponent (nw)", 1.0, 6.0, 2.0, 0.1)
no = st.sidebar.slider("Corey Oil Exponent (no)", 1.0, 6.0, 3.0, 0.1)

st.sidebar.subheader("Fluid Viscosities")
mu_w = st.sidebar.slider("Water Viscosity \u03bcw (cp)", 0.3, 5.0, 1.0, 0.1)
mu_o = st.sidebar.slider("Oil Viscosity \u03bco (cp)", 0.5, 50.0, 5.0, 0.5)

st.sidebar.subheader("Reservoir Properties")
phi = st.sidebar.slider("Porosity \u03c6 (fraction)", 0.05, 0.40, 0.20, 0.01)
area = st.sidebar.slider("Cross-sect. Area A (ft\u00b2)", 100, 5000, 1000, 50)
length = st.sidebar.slider("Reservoir Length L (ft)", 100, 2000, 500, 10)
qt = st.sidebar.slider("Injection Rate qt (RB/d)", 10, 1000, 200, 10)

st.sidebar.subheader("Initial & Display")
Swi = st.sidebar.slider("Initial Water Sat. (Swi)", 0.05, 0.40, 0.20, 0.01)
time = st.sidebar.slider("Display Time t (days)", 10, 500, 100, 10)

# ---------------------------------------------------------------------------
# Build params & run engine
# ---------------------------------------------------------------------------
params = BLParams(
    Swc=Swc, Sor=Sor, krw_end=krw_end, kro_end=kro_end,
    nw=nw, no=no, mu_w=mu_w, mu_o=mu_o,
    phi=phi, area=float(area), length=float(length), qt=float(qt),
    Swi=Swi, time=float(time),
)

engine = BLEngine()
results = engine.compute(params)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("Buckley-Leverett Analyzer")
st.caption("Fractional Flow & Frontal Advance Analysis for Waterflooding")

if not results.valid:
    st.error(f"Calculation Error: {results.error}")
    st.stop()

if results.warnings:
    for w in results.warnings:
        st.warning(w)

# ---------------------------------------------------------------------------
# Key Results
# ---------------------------------------------------------------------------
st.subheader("Key Results")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Shock Front Swf", f"{results.Swf:.4f}")
c2.metric("Avg Sat. at BT", f"{results.Sw_avg:.4f}")
tBT_str = f"{results.tBT:.1f} d" if results.tBT < 1e6 else "N/A"
c3.metric("Breakthrough Time", tBT_str)
c4.metric("Recovery at BT", f"{results.RF_BT:.1f}%")

c5, c6, c7, c8 = st.columns(4)
c5.metric("Recovery at 1 PVI", f"{results.RF_1PVI:.1f}%")
c6.metric("fw at BT", f"{results.fw_BT:.4f}")
c7.metric("Front Velocity", f"{results.vf:.2f} ft/d")
c8.metric("Current RF", f"{results.RF_current:.1f}%")

# ---------------------------------------------------------------------------
# Plot helper
# ---------------------------------------------------------------------------

def new_fig():
    fig, ax = plt.subplots(figsize=(10, 5.5))
    fig.patch.set_facecolor(MPL_STYLE['figure.facecolor'])
    return fig, ax

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_rp, tab_fw, tab_deriv, tab_prof, tab_rec = st.tabs(
    ["Rel. Perm.", "Frac. Flow", "Derivative", "Sat. Profile", "Recovery"]
)

# --- Tab 1: Relative Permeability ---
with tab_rp:
    fig, ax = new_fig()
    Sw = results.Sw
    Sw_max = 1.0 - Sor

    ax.plot(Sw, results.krw, color=COLOR_KRW, lw=2.5, label='k$_{rw}$(S$_w$)')
    ax.plot(Sw, results.kro, color=COLOR_KRO, lw=2.5, label='k$_{ro}$(S$_w$)')

    ax.axvline(x=Swc, color=COLOR_VLINE, ls='--', alpha=0.7, lw=1)
    ax.text(Swc + 0.01, 0.95, f'S$_{{wc}}$={Swc:.2f}',
            color=COLOR_ANNOTATION, fontsize=9,
            transform=ax.get_xaxis_transform())
    ax.axvline(x=Sw_max, color=COLOR_VLINE, ls='--', alpha=0.7, lw=1)
    ax.text(Sw_max - 0.08, 0.95, f'1-S$_{{or}}$={Sw_max:.2f}',
            color=COLOR_ANNOTATION, fontsize=9,
            transform=ax.get_xaxis_transform())

    if Swc < results.crossover_Sw < Sw_max:
        kr_cross = float(np.interp(results.crossover_Sw, Sw, results.krw))
        ax.axvline(x=results.crossover_Sw, color='#808080', ls=':', alpha=0.6, lw=1)
        ax.plot(results.crossover_Sw, kr_cross, 'o', color=COLOR_MARKER, ms=8, zorder=5)
        ax.annotate(f'Crossover\nS$_w$={results.crossover_Sw:.3f}',
                     xy=(results.crossover_Sw, kr_cross),
                     xytext=(15, 15), textcoords='offset points',
                     color=COLOR_ANNOTATION, fontsize=9,
                     arrowprops=dict(arrowstyle='->', color=COLOR_ANNOTATION))

    ax.set_xlabel('Water Saturation, S$_w$ (fraction)')
    ax.set_ylabel('Relative Permeability')
    ax.set_title('Relative Permeability Curves (Corey Model)')
    ax.legend(loc='center right', framealpha=0.9)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.05)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.markdown("**Curve Data**")
    import pandas as pd
    st.dataframe(pd.DataFrame({
        "Parameter": ["S_wc", "S_or", "1 - S_or", "Crossover Sw",
                       "krw endpoint", "kro endpoint"],
        "Value": [f"{Swc:.3f}", f"{Sor:.3f}", f"{Sw_max:.3f}",
                  f"{results.crossover_Sw:.4f}",
                  f"{krw_end:.3f}", f"{kro_end:.3f}"],
    }), use_container_width=True, hide_index=True)

# --- Tab 2: Fractional Flow ---
with tab_fw:
    fig, ax = new_fig()
    Sw = results.Sw
    fw = results.fw
    Swi_clamped = max(params.Swi, params.Swc)

    ax.plot(Sw, fw, color=COLOR_FW, lw=2.5, label='f$_w$(S$_w$)')

    if len(results.tangent_Sw_range) > 0:
        ax.plot(results.tangent_Sw_range, results.tangent_fw_range,
                color=COLOR_TANGENT, lw=2, ls='--',
                label=f'Welge Tangent (slope={results.dfw_Swf:.3f})')

    ax.plot(results.Swf, results.fw_Swf, '*', color=COLOR_MARKER, ms=16, zorder=5,
            label=f'Shock Front (S$_{{wf}}$={results.Swf:.3f})')

    fwi = float(np.interp(Swi_clamped, Sw, fw))
    ax.plot(Swi_clamped, fwi, 'o', color=COLOR_KRO, ms=8, zorder=5)

    ax.axvline(x=results.Swf, color=COLOR_VLINE, ls=':', alpha=0.5, lw=1)
    ax.annotate(f'S$_{{wf}}$ = {results.Swf:.3f}\nf$_w$ = {results.fw_Swf:.3f}',
                xy=(results.Swf, results.fw_Swf),
                xytext=(-80, -40), textcoords='offset points',
                color=COLOR_ANNOTATION, fontsize=9,
                arrowprops=dict(arrowstyle='->', color=COLOR_ANNOTATION),
                bbox=dict(boxstyle='round,pad=0.3', facecolor=BG_CARD,
                          edgecolor=COLOR_ANNOTATION, alpha=0.9))

    if results.Sw_avg > results.Swf:
        ax.axvline(x=results.Sw_avg, color='#4caf50', ls=':', alpha=0.5, lw=1)
        ax.annotate(f'$\\bar{{S}}_w$ = {results.Sw_avg:.3f}',
                    xy=(results.Sw_avg, 1.0),
                    xytext=(10, -20), textcoords='offset points',
                    color='#4caf50', fontsize=9,
                    arrowprops=dict(arrowstyle='->', color='#4caf50'))

    ax.set_xlabel('Water Saturation, S$_w$ (fraction)')
    ax.set_ylabel('Fractional Flow, f$_w$')
    ax.set_title('Fractional Flow Curve with Welge Tangent Construction')
    ax.legend(loc='upper left', framealpha=0.9, fontsize=9)
    ax.set_xlim(Sw[0] - 0.02, Sw[-1] + 0.02)
    ax.set_ylim(-0.02, 1.08)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.dataframe(pd.DataFrame({
        "Parameter": ["Shock front Swf", "fw at shock front",
                       "Tangent slope", "Avg. water sat. at BT", "Initial fw(Swi)"],
        "Value": [f"{results.Swf:.4f}", f"{results.fw_Swf:.4f}",
                  f"{results.dfw_Swf:.4f}", f"{results.Sw_avg:.4f}", f"{fwi:.4f}"],
        "Unit": ["fraction", "fraction", "1/fraction", "fraction", "fraction"],
    }), use_container_width=True, hide_index=True)

# --- Tab 3: Derivative ---
with tab_deriv:
    fig, ax = new_fig()
    Sw = results.Sw
    dfw = results.dfw

    ax.plot(Sw, dfw, color=COLOR_DFW, lw=2.5, label='df$_w$/dS$_w$')

    peak_idx = np.argmax(dfw)
    peak_Sw = Sw[peak_idx]
    peak_val = dfw[peak_idx]
    ax.plot(peak_Sw, peak_val, '^', color=COLOR_KRO, ms=10, zorder=5,
            label=f'Peak = {peak_val:.3f} at S$_w$={peak_Sw:.3f}')

    dfw_at_Swf = results.dfw_Swf
    ax.axvline(x=results.Swf, color=COLOR_VLINE, ls='--', alpha=0.7, lw=1.5)
    ax.plot(results.Swf, dfw_at_Swf, '*', color=COLOR_MARKER, ms=14, zorder=5,
            label=f'At S$_{{wf}}$: {dfw_at_Swf:.3f}')

    ax.annotate(f'df$_w$/dS$_w$ at S$_{{wf}}$ = {dfw_at_Swf:.4f}',
                xy=(results.Swf, dfw_at_Swf),
                xytext=(20, 20), textcoords='offset points',
                color=COLOR_ANNOTATION, fontsize=9,
                arrowprops=dict(arrowstyle='->', color=COLOR_ANNOTATION),
                bbox=dict(boxstyle='round,pad=0.3', facecolor=BG_CARD,
                          edgecolor=COLOR_ANNOTATION, alpha=0.9))

    ax.set_xlabel('Water Saturation, S$_w$ (fraction)')
    ax.set_ylabel('df$_w$/dS$_w$')
    ax.set_title('Fractional Flow Derivative')
    ax.legend(loc='upper right', framealpha=0.9)
    ax.set_xlim(Sw[0] - 0.02, Sw[-1] + 0.02)
    y_max = max(peak_val * 1.15, 1.0)
    ax.set_ylim(-0.1, y_max)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# --- Tab 4: Saturation Profile ---
with tab_prof:
    fig, ax = new_fig()
    t = params.time
    L = params.length
    Swi_clamped = max(params.Swi, params.Swc)

    for frac, alpha_val in [(0.25, 0.25), (0.5, 0.35), (0.75, 0.5)]:
        t_ghost = t * frac
        gx, gs = engine.get_profile_at_time(results, params, t_ghost)
        ax.plot(gx, gs, color=COLOR_GHOST, lw=1.5, alpha=alpha_val,
                label=f't = {t_ghost:.0f} d')

    x = results.profile_x
    sw = results.profile_Sw
    ax.plot(x, sw, color=COLOR_PROFILE, lw=2.5, label=f't = {t:.0f} days', zorder=4)

    xf = results.xf
    ax.annotate(f'x$_f$ = {xf:.1f} ft',
                xy=(xf, (results.Swf + Swi_clamped) / 2),
                xytext=(30, 30), textcoords='offset points',
                color=COLOR_ANNOTATION, fontsize=10, fontweight='bold',
                arrowprops=dict(arrowstyle='->', color=COLOR_ANNOTATION, lw=2),
                bbox=dict(boxstyle='round,pad=0.3', facecolor=BG_CARD,
                          edgecolor=COLOR_ANNOTATION, alpha=0.9))

    ax.axvline(x=L, color='#808080', ls='-.', alpha=0.6, lw=1.5)
    ax.text(L, 0.02, f'L = {L} ft', color='#808080', fontsize=9, ha='right', va='bottom')

    if xf >= L:
        ax.text(L * 0.5, 0.98, 'BREAKTHROUGH REACHED',
                color='#f44336', fontsize=12, fontweight='bold',
                ha='center', va='top',
                transform=ax.get_xaxis_transform(),
                bbox=dict(boxstyle='round,pad=0.3', facecolor=BG_CARD,
                          edgecolor='#f44336', alpha=0.9))

    ax.set_xlabel('Distance, x (ft)')
    ax.set_ylabel('Water Saturation, S$_w$ (fraction)')
    ax.set_title(f'Saturation Profile at t = {t:.0f} days')
    ax.legend(loc='upper right', framealpha=0.9, fontsize=9)
    x_limit = max(L * 1.1, xf * 1.1) if xf > 0 else L * 1.1
    ax.set_xlim(0, x_limit)
    ax.set_ylim(Swi_clamped - 0.05, 1.0 - params.Sor + 0.05)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.dataframe(pd.DataFrame({
        "Parameter": ["Display time", "Front position (xf)", "Reservoir length (L)",
                       "Swf (at front)", "Front velocity (vf)", "Breakthrough time", "Status"],
        "Value": [f"{t:.0f}", f"{xf:.1f}", f"{L:.0f}", f"{results.Swf:.4f}",
                  f"{results.vf:.2f}",
                  f"{results.tBT:.1f}" if results.tBT < 1e6 else "N/A",
                  "Post-BT" if xf >= L else "Pre-BT"],
        "Unit": ["days", "ft", "ft", "fraction", "ft/day", "days", ""],
    }), use_container_width=True, hide_index=True)

# --- Tab 5: Recovery Factor ---
with tab_rec:
    fig, ax = new_fig()
    PVI = results.recovery_PVI
    RF = results.recovery_RF

    if len(PVI) >= 2:
        PVI_BT = results.PVI_BT
        pre_mask = PVI <= PVI_BT + 1e-10
        post_mask = PVI >= PVI_BT - 1e-10

        if np.any(pre_mask):
            ax.plot(PVI[pre_mask], RF[pre_mask], color=COLOR_RF_PRE, lw=2.5,
                    label='Pre-Breakthrough')
        if np.any(post_mask):
            ax.plot(PVI[post_mask], RF[post_mask], color=COLOR_RF_POST, lw=2.5,
                    label='Post-Breakthrough')

        if np.isfinite(PVI_BT) and PVI_BT > 0:
            RF_at_BT = results.RF_BT
            ax.axvline(x=PVI_BT, color=COLOR_VLINE, ls='--', alpha=0.7, lw=1.5)
            ax.plot(PVI_BT, RF_at_BT, '*', color=COLOR_MARKER, ms=14, zorder=5)
            ax.annotate(f'BT: PVI={PVI_BT:.3f}\nRF={RF_at_BT:.1f}%',
                        xy=(PVI_BT, RF_at_BT),
                        xytext=(30, -30), textcoords='offset points',
                        color=COLOR_ANNOTATION, fontsize=9,
                        arrowprops=dict(arrowstyle='->', color=COLOR_ANNOTATION),
                        bbox=dict(boxstyle='round,pad=0.3', facecolor=BG_CARD,
                                  edgecolor=COLOR_ANNOTATION, alpha=0.9))

        if results.PVI_current > 0:
            ax.plot(results.PVI_current, results.RF_current, 'D',
                    color='#4caf50', ms=10, zorder=5,
                    label=f'Current (t={params.time:.0f}d, RF={results.RF_current:.1f}%)')

        if len(PVI) > 0 and PVI[-1] >= 1.0:
            ax.axvline(x=1.0, color='#808080', ls=':', alpha=0.4)
            ax.text(1.0, 2, '1 PVI', color='#808080', fontsize=9, ha='center')

        ax.set_xlabel('Pore Volumes Injected (PVI)')
        ax.set_ylabel('Recovery Factor (%OOIP)')
        ax.set_title('Oil Recovery Factor vs. Pore Volumes Injected')
        ax.legend(loc='lower right', framealpha=0.9, fontsize=9)
        x_max = max(2.0, PVI[-1] if len(PVI) > 0 else 2.0)
        ax.set_xlim(0, min(x_max, 5.0))
        ax.set_ylim(0, min(max(RF) * 1.1 if len(RF) > 0 else 100, 105))
    else:
        ax.set_title("Insufficient data for recovery plot", color='#ffd700')

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    if len(PVI) >= 2:
        st.dataframe(pd.DataFrame({
            "Parameter": ["PVI at Breakthrough", "RF at Breakthrough",
                           "RF at 1.0 PVI", "Current PVI", "Current RF"],
            "Value": [
                f"{results.PVI_BT:.4f}" if np.isfinite(results.PVI_BT) else "N/A",
                f"{results.RF_BT:.1f}", f"{results.RF_1PVI:.1f}",
                f"{results.PVI_current:.4f}", f"{results.RF_current:.1f}"],
            "Unit": ["PV", "% OOIP", "% OOIP", "PV", "% OOIP"],
        }), use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.caption("Buckley-Leverett Analyzer | Petroleum Reservoir Engineering Analysis Tool")
