"""Embedded matplotlib plot tabs for the Buckley-Leverett Analyzer."""

import numpy as np
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QSplitter, QSizePolicy
)
from PyQt5.QtCore import Qt
import styles


class BasePlotTab(QWidget):
    """Base class for all plot tabs."""

    def __init__(self, title="", parent=None):
        super().__init__(parent)
        plt.rcParams.update(styles.MPL_STYLE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(2)

        splitter = QSplitter(Qt.Vertical)

        # Plot area
        plot_widget = QWidget()
        plot_layout = QVBoxLayout(plot_widget)
        plot_layout.setContentsMargins(0, 0, 0, 0)

        self.fig, self.ax = plt.subplots(figsize=(9, 5.5))
        self.fig.patch.set_facecolor(styles.MPL_STYLE['figure.facecolor'])
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.toolbar = NavigationToolbar(self.canvas, self)

        plot_layout.addWidget(self.toolbar)
        plot_layout.addWidget(self.canvas)
        splitter.addWidget(plot_widget)

        # Data table
        self.table = QTableWidget()
        self.table.setMaximumHeight(140)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(False)
        splitter.addWidget(self.table)

        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter)

    def update_plot(self, results, params=None, engine=None):
        raise NotImplementedError

    def _set_table(self, headers, rows):
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setRowCount(len(rows))
        for r, row_data in enumerate(rows):
            for c, val in enumerate(row_data):
                item = QTableWidgetItem(str(val))
                item.setTextAlignment(Qt.AlignCenter)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(r, c, item)


class RelPermPlot(BasePlotTab):
    """Tab 1: Relative Permeability Curves (krw, kro vs Sw)."""

    def __init__(self, parent=None):
        super().__init__("Relative Permeability", parent)

    def update_plot(self, results, params=None, engine=None):
        self.ax.clear()

        if not results.valid:
            self.ax.set_title("Invalid Parameters", color=styles.ERROR_RED)
            self.canvas.draw_idle()
            return

        Sw = results.Sw
        self.ax.plot(Sw, results.krw, color=styles.COLOR_KRW, linewidth=2.5,
                     label='k$_{rw}$(S$_w$)')
        self.ax.plot(Sw, results.kro, color=styles.COLOR_KRO, linewidth=2.5,
                     label='k$_{ro}$(S$_w$)')

        # Mark Swc, Sor, crossover
        Swc = params.Swc if params else Sw[0]
        Sor = params.Sor if params else 1.0 - Sw[-1]
        Sw_max = 1.0 - Sor

        self.ax.axvline(x=Swc, color=styles.COLOR_VLINE, linestyle='--',
                        alpha=0.7, linewidth=1)
        self.ax.text(Swc + 0.01, 0.95, f'S$_{{wc}}$={Swc:.2f}',
                     color=styles.COLOR_ANNOTATION, fontsize=9,
                     transform=self.ax.get_xaxis_transform())

        self.ax.axvline(x=Sw_max, color=styles.COLOR_VLINE, linestyle='--',
                        alpha=0.7, linewidth=1)
        self.ax.text(Sw_max - 0.08, 0.95, f'1-S$_{{or}}$={Sw_max:.2f}',
                     color=styles.COLOR_ANNOTATION, fontsize=9,
                     transform=self.ax.get_xaxis_transform())

        # Crossover
        if results.crossover_Sw > Swc and results.crossover_Sw < Sw_max:
            kr_cross = float(np.interp(results.crossover_Sw, Sw, results.krw))
            self.ax.axvline(x=results.crossover_Sw, color='#808080',
                            linestyle=':', alpha=0.6, linewidth=1)
            self.ax.plot(results.crossover_Sw, kr_cross, 'o',
                         color=styles.COLOR_MARKER, markersize=8, zorder=5)
            self.ax.annotate(f'Crossover\nS$_w$={results.crossover_Sw:.3f}',
                             xy=(results.crossover_Sw, kr_cross),
                             xytext=(15, 15), textcoords='offset points',
                             color=styles.COLOR_ANNOTATION, fontsize=9,
                             arrowprops=dict(arrowstyle='->', color=styles.COLOR_ANNOTATION))

        self.ax.set_xlabel('Water Saturation, S$_w$ (fraction)')
        self.ax.set_ylabel('Relative Permeability')
        self.ax.set_title('Relative Permeability Curves (Corey Model)')
        self.ax.legend(loc='center right', framealpha=0.9)
        self.ax.set_xlim(0, 1)
        self.ax.set_ylim(0, 1.05)

        self.fig.tight_layout()
        self.canvas.draw_idle()

        # Table
        self._set_table(
            ["Parameter", "Value"],
            [
                ["S_wc (connate water)", f"{Swc:.3f}"],
                ["S_or (residual oil)", f"{Sor:.3f}"],
                ["1 - S_or", f"{Sw_max:.3f}"],
                ["Crossover S_w", f"{results.crossover_Sw:.4f}"],
                ["krw at crossover", f"{float(np.interp(results.crossover_Sw, Sw, results.krw)):.4f}"],
                ["krw endpoint", f"{params.krw_end:.3f}" if params else "--"],
                ["kro endpoint", f"{params.kro_end:.3f}" if params else "--"],
            ]
        )


class FractionalFlowPlot(BasePlotTab):
    """Tab 2: Fractional Flow Curve with Welge Tangent."""

    def __init__(self, parent=None):
        super().__init__("Fractional Flow", parent)

    def update_plot(self, results, params=None, engine=None):
        self.ax.clear()

        if not results.valid:
            self.ax.set_title("Invalid Parameters", color=styles.ERROR_RED)
            self.canvas.draw_idle()
            return

        Sw = results.Sw
        fw = results.fw
        Swi = max(params.Swi, params.Swc) if params else Sw[0]

        # fw curve
        self.ax.plot(Sw, fw, color=styles.COLOR_FW, linewidth=2.5,
                     label='f$_w$(S$_w$)')

        # Welge tangent line
        if len(results.tangent_Sw_range) > 0:
            self.ax.plot(results.tangent_Sw_range, results.tangent_fw_range,
                         color=styles.COLOR_TANGENT, linewidth=2, linestyle='--',
                         label=f'Welge Tangent (slope={results.dfw_Swf:.3f})')

        # Shock front point
        self.ax.plot(results.Swf, results.fw_Swf, '*',
                     color=styles.COLOR_MARKER, markersize=16, zorder=5,
                     label=f'Shock Front (S$_{{wf}}$={results.Swf:.3f})')

        # Starting point
        fwi = float(np.interp(Swi, Sw, fw))
        self.ax.plot(Swi, fwi, 'o', color=styles.COLOR_KRO, markersize=8, zorder=5)

        # Annotate Swf
        self.ax.axvline(x=results.Swf, color=styles.COLOR_VLINE, linestyle=':',
                        alpha=0.5, linewidth=1)
        self.ax.annotate(f'S$_{{wf}}$ = {results.Swf:.3f}\nf$_w$ = {results.fw_Swf:.3f}',
                         xy=(results.Swf, results.fw_Swf),
                         xytext=(-80, -40), textcoords='offset points',
                         color=styles.COLOR_ANNOTATION, fontsize=9,
                         arrowprops=dict(arrowstyle='->', color=styles.COLOR_ANNOTATION),
                         bbox=dict(boxstyle='round,pad=0.3', facecolor=styles.BG_CARD,
                                   edgecolor=styles.COLOR_ANNOTATION, alpha=0.9))

        # Annotate Sw_avg
        if results.Sw_avg > results.Swf:
            self.ax.axvline(x=results.Sw_avg, color='#4caf50', linestyle=':',
                            alpha=0.5, linewidth=1)
            self.ax.annotate(f'$\\bar{{S}}_w$ = {results.Sw_avg:.3f}',
                             xy=(results.Sw_avg, 1.0),
                             xytext=(10, -20), textcoords='offset points',
                             color='#4caf50', fontsize=9,
                             arrowprops=dict(arrowstyle='->', color='#4caf50'))

        self.ax.set_xlabel('Water Saturation, S$_w$ (fraction)')
        self.ax.set_ylabel('Fractional Flow, f$_w$')
        self.ax.set_title('Fractional Flow Curve with Welge Tangent Construction')
        self.ax.legend(loc='upper left', framealpha=0.9, fontsize=9)
        self.ax.set_xlim(Sw[0] - 0.02, Sw[-1] + 0.02)
        self.ax.set_ylim(-0.02, 1.08)

        self.fig.tight_layout()
        self.canvas.draw_idle()

        # Table
        self._set_table(
            ["Parameter", "Value", "Unit"],
            [
                ["Shock front S_wf", f"{results.Swf:.4f}", "fraction"],
                ["fw at shock front", f"{results.fw_Swf:.4f}", "fraction"],
                ["Tangent slope (dfw/dSw)", f"{results.dfw_Swf:.4f}", "1/fraction"],
                ["Avg. water sat. at BT", f"{results.Sw_avg:.4f}", "fraction"],
                ["Initial fw(Swi)", f"{fwi:.4f}", "fraction"],
            ]
        )


class DerivativePlot(BasePlotTab):
    """Tab 3: dfw/dSw vs Sw."""

    def __init__(self, parent=None):
        super().__init__("Derivative", parent)

    def update_plot(self, results, params=None, engine=None):
        self.ax.clear()

        if not results.valid:
            self.ax.set_title("Invalid Parameters", color=styles.ERROR_RED)
            self.canvas.draw_idle()
            return

        Sw = results.Sw
        dfw = results.dfw

        self.ax.plot(Sw, dfw, color=styles.COLOR_DFW, linewidth=2.5,
                     label='df$_w$/dS$_w$')

        # Peak
        peak_idx = np.argmax(dfw)
        peak_Sw = Sw[peak_idx]
        peak_val = dfw[peak_idx]
        self.ax.plot(peak_Sw, peak_val, '^', color=styles.COLOR_KRO,
                     markersize=10, zorder=5,
                     label=f'Peak = {peak_val:.3f} at S$_w$={peak_Sw:.3f}')

        # Value at Swf
        dfw_at_Swf = results.dfw_Swf
        self.ax.axvline(x=results.Swf, color=styles.COLOR_VLINE, linestyle='--',
                        alpha=0.7, linewidth=1.5)
        self.ax.plot(results.Swf, dfw_at_Swf, '*', color=styles.COLOR_MARKER,
                     markersize=14, zorder=5,
                     label=f'At S$_{{wf}}$: {dfw_at_Swf:.3f}')

        self.ax.annotate(
            f'df$_w$/dS$_w$ at S$_{{wf}}$ = {dfw_at_Swf:.4f}',
            xy=(results.Swf, dfw_at_Swf),
            xytext=(20, 20), textcoords='offset points',
            color=styles.COLOR_ANNOTATION, fontsize=9,
            arrowprops=dict(arrowstyle='->', color=styles.COLOR_ANNOTATION),
            bbox=dict(boxstyle='round,pad=0.3', facecolor=styles.BG_CARD,
                      edgecolor=styles.COLOR_ANNOTATION, alpha=0.9)
        )

        self.ax.set_xlabel('Water Saturation, S$_w$ (fraction)')
        self.ax.set_ylabel('df$_w$/dS$_w$')
        self.ax.set_title('Fractional Flow Derivative')
        self.ax.legend(loc='upper right', framealpha=0.9)
        self.ax.set_xlim(Sw[0] - 0.02, Sw[-1] + 0.02)
        y_max = max(peak_val * 1.15, 1.0)
        self.ax.set_ylim(-0.1, y_max)

        self.fig.tight_layout()
        self.canvas.draw_idle()

        # Table
        self._set_table(
            ["Parameter", "Value"],
            [
                ["Peak dfw/dSw", f"{peak_val:.4f}"],
                ["Peak at Sw", f"{peak_Sw:.4f}"],
                ["dfw/dSw at Swf", f"{dfw_at_Swf:.4f}"],
                ["Swf (shock front)", f"{results.Swf:.4f}"],
            ]
        )


class SaturationProfilePlot(BasePlotTab):
    """Tab 4: Sw(x) saturation profile at specified time."""

    def __init__(self, parent=None):
        super().__init__("Saturation Profile", parent)

    def update_plot(self, results, params=None, engine=None):
        self.ax.clear()

        if not results.valid or params is None:
            self.ax.set_title("Invalid Parameters", color=styles.ERROR_RED)
            self.canvas.draw_idle()
            return

        t = params.time
        L = params.length

        # Ghost profiles at t/4, t/2, 3t/4
        if engine is not None:
            for frac, alpha_val in [(0.25, 0.25), (0.5, 0.35), (0.75, 0.5)]:
                t_ghost = t * frac
                gx, gs = engine.get_profile_at_time(results, params, t_ghost)
                self.ax.plot(gx, gs, color=styles.COLOR_GHOST, linewidth=1.5,
                             alpha=alpha_val, linestyle='-',
                             label=f't = {t_ghost:.0f} d')

        # Main profile
        x = results.profile_x
        sw = results.profile_Sw
        self.ax.plot(x, sw, color=styles.COLOR_PROFILE, linewidth=2.5,
                     label=f't = {t:.0f} days', zorder=4)

        # Front position
        xf = results.xf
        Swi = max(params.Swi, params.Swc)

        self.ax.annotate(
            f'x$_f$ = {xf:.1f} ft',
            xy=(xf, (results.Swf + Swi) / 2),
            xytext=(30, 30), textcoords='offset points',
            color=styles.COLOR_ANNOTATION, fontsize=10, fontweight='bold',
            arrowprops=dict(arrowstyle='->', color=styles.COLOR_ANNOTATION, lw=2),
            bbox=dict(boxstyle='round,pad=0.3', facecolor=styles.BG_CARD,
                      edgecolor=styles.COLOR_ANNOTATION, alpha=0.9)
        )

        # Reservoir boundary
        self.ax.axvline(x=L, color='#808080', linestyle='-.', alpha=0.6, linewidth=1.5)
        self.ax.text(L, 0.02, f'L = {L} ft', color='#808080', fontsize=9,
                     ha='right', va='bottom')

        # BT indicator
        if xf >= L:
            self.ax.text(L * 0.5, 0.98, 'BREAKTHROUGH REACHED',
                         color=styles.ERROR_RED, fontsize=12, fontweight='bold',
                         ha='center', va='top',
                         transform=self.ax.get_xaxis_transform(),
                         bbox=dict(boxstyle='round,pad=0.3',
                                   facecolor=styles.BG_CARD,
                                   edgecolor=styles.ERROR_RED, alpha=0.9))

        self.ax.set_xlabel('Distance, x (ft)')
        self.ax.set_ylabel('Water Saturation, S$_w$ (fraction)')
        self.ax.set_title(f'Saturation Profile at t = {t:.0f} days')
        self.ax.legend(loc='upper right', framealpha=0.9, fontsize=9)

        x_limit = max(L * 1.1, xf * 1.1) if xf > 0 else L * 1.1
        self.ax.set_xlim(0, x_limit)
        self.ax.set_ylim(Swi - 0.05, 1.0 - params.Sor + 0.05)

        self.fig.tight_layout()
        self.canvas.draw_idle()

        # Table
        self._set_table(
            ["Parameter", "Value", "Unit"],
            [
                ["Display time", f"{t:.0f}", "days"],
                ["Front position (xf)", f"{xf:.1f}", "ft"],
                ["Reservoir length (L)", f"{L:.0f}", "ft"],
                ["Swf (at front)", f"{results.Swf:.4f}", "fraction"],
                ["Front velocity (vf)", f"{results.vf:.2f}", "ft/day"],
                ["Breakthrough time", f"{results.tBT:.1f}" if results.tBT < 1e6 else "N/A", "days"],
                ["Status", "Post-BT" if xf >= L else "Pre-BT", ""],
            ]
        )


class RecoveryPlot(BasePlotTab):
    """Tab 5: Recovery Factor vs PVI."""

    def __init__(self, parent=None):
        super().__init__("Recovery Factor", parent)

    def update_plot(self, results, params=None, engine=None):
        self.ax.clear()

        if not results.valid:
            self.ax.set_title("Invalid Parameters", color=styles.ERROR_RED)
            self.canvas.draw_idle()
            return

        PVI = results.recovery_PVI
        RF = results.recovery_RF

        if len(PVI) < 2:
            self.ax.set_title("Insufficient data for recovery plot",
                              color=styles.WARNING_YELLOW)
            self.canvas.draw_idle()
            return

        # Split into pre- and post-BT
        PVI_BT = results.PVI_BT
        pre_mask = PVI <= PVI_BT + 1e-10
        post_mask = PVI >= PVI_BT - 1e-10

        # Pre-breakthrough
        if np.any(pre_mask):
            self.ax.plot(PVI[pre_mask], RF[pre_mask],
                         color=styles.COLOR_RF_PRE, linewidth=2.5,
                         label='Pre-Breakthrough')

        # Post-breakthrough
        if np.any(post_mask):
            self.ax.plot(PVI[post_mask], RF[post_mask],
                         color=styles.COLOR_RF_POST, linewidth=2.5,
                         label='Post-Breakthrough')

        # BT marker
        if np.isfinite(PVI_BT) and PVI_BT > 0:
            RF_at_BT = results.RF_BT
            self.ax.axvline(x=PVI_BT, color=styles.COLOR_VLINE, linestyle='--',
                            alpha=0.7, linewidth=1.5)
            self.ax.plot(PVI_BT, RF_at_BT, '*', color=styles.COLOR_MARKER,
                         markersize=14, zorder=5)
            self.ax.annotate(
                f'BT: PVI={PVI_BT:.3f}\nRF={RF_at_BT:.1f}%',
                xy=(PVI_BT, RF_at_BT),
                xytext=(30, -30), textcoords='offset points',
                color=styles.COLOR_ANNOTATION, fontsize=9,
                arrowprops=dict(arrowstyle='->', color=styles.COLOR_ANNOTATION),
                bbox=dict(boxstyle='round,pad=0.3', facecolor=styles.BG_CARD,
                          edgecolor=styles.COLOR_ANNOTATION, alpha=0.9)
            )

        # Current operating point
        if params is not None and results.PVI_current > 0:
            self.ax.plot(results.PVI_current, results.RF_current, 'D',
                         color='#4caf50', markersize=10, zorder=5,
                         label=f'Current (t={params.time:.0f}d, RF={results.RF_current:.1f}%)')

        # 1 PVI marker
        if len(PVI) > 0 and PVI[-1] >= 1.0:
            self.ax.axvline(x=1.0, color='#808080', linestyle=':', alpha=0.4)
            self.ax.text(1.0, 2, '1 PVI', color='#808080', fontsize=9, ha='center')

        self.ax.set_xlabel('Pore Volumes Injected (PVI)')
        self.ax.set_ylabel('Recovery Factor (%OOIP)')
        self.ax.set_title('Oil Recovery Factor vs. Pore Volumes Injected')
        self.ax.legend(loc='lower right', framealpha=0.9, fontsize=9)

        x_max = max(2.0, PVI[-1] if len(PVI) > 0 else 2.0)
        self.ax.set_xlim(0, min(x_max, 5.0))
        self.ax.set_ylim(0, min(max(RF) * 1.1 if len(RF) > 0 else 100, 105))

        self.fig.tight_layout()
        self.canvas.draw_idle()

        # Table
        self._set_table(
            ["Parameter", "Value", "Unit"],
            [
                ["PVI at Breakthrough", f"{PVI_BT:.4f}" if np.isfinite(PVI_BT) else "N/A", "PV"],
                ["RF at Breakthrough", f"{results.RF_BT:.1f}", "% OOIP"],
                ["RF at 1.0 PVI", f"{results.RF_1PVI:.1f}", "% OOIP"],
                ["Current PVI", f"{results.PVI_current:.4f}", "PV"],
                ["Current RF", f"{results.RF_current:.1f}", "% OOIP"],
            ]
        )
