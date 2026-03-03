"""
Buckley-Leverett Fractional Flow & Frontal Advance Analyzer
===========================================================
A professional desktop application for petroleum reservoir engineering
analysis using the Buckley-Leverett method with Welge tangent construction.

Author: BL Software
"""

import sys
import os

# Ensure the application directory is on the path (for PyInstaller)
if getattr(sys, 'frozen', False):
    os.chdir(os.path.dirname(sys.executable))
    sys.path.insert(0, os.path.dirname(sys.executable))
else:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QTabWidget, QStatusBar, QSplitter, QFileDialog, QMessageBox,
    QSizePolicy, QLabel
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QFont

import styles
from engine import BLEngine, BLParams
from widgets import InputPanel, ResultsPanel
from plots import (
    RelPermPlot, FractionalFlowPlot, DerivativePlot,
    SaturationProfilePlot, RecoveryPlot
)


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.engine = BLEngine()
        self.last_results = None
        self.last_params = None

        self.setWindowTitle("Buckley-Leverett Analyzer")
        self.setMinimumSize(1200, 750)
        self.resize(1500, 900)

        # Try to load icon
        icon_path = self._resource_path("icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # Apply dark theme
        self.setStyleSheet(styles.DARK_THEME_QSS)

        # Debounce timer
        self.debounce_timer = QTimer()
        self.debounce_timer.setSingleShot(True)
        self.debounce_timer.setInterval(150)
        self.debounce_timer.timeout.connect(self._run_analysis)

        self._build_ui()
        self._connect_signals()

        # Initial calculation
        QTimer.singleShot(100, self._run_analysis)

    def _resource_path(self, filename):
        """Get absolute path to resource, works for dev and PyInstaller."""
        if getattr(sys, 'frozen', False):
            base = sys._MEIPASS
        else:
            base = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, filename)

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(6, 6, 6, 6)
        main_layout.setSpacing(6)

        # Left panel
        left_panel = QWidget()
        left_panel.setMaximumWidth(360)
        left_panel.setMinimumWidth(310)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(4)

        # Input panel (sliders)
        self.input_panel = InputPanel()
        left_layout.addWidget(self.input_panel, 3)

        # Results panel
        self.results_panel = ResultsPanel()
        left_layout.addWidget(self.results_panel, 1)

        # Splitter between left and right
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_panel)

        # Right panel (tabs with plots)
        self.tab_widget = QTabWidget()
        self.tab_widget.setDocumentMode(True)

        self.plot_relperm = RelPermPlot()
        self.plot_fw = FractionalFlowPlot()
        self.plot_deriv = DerivativePlot()
        self.plot_profile = SaturationProfilePlot()
        self.plot_recovery = RecoveryPlot()

        self.tab_widget.addTab(self.plot_relperm, "Rel. Perm.")
        self.tab_widget.addTab(self.plot_fw, "Frac. Flow")
        self.tab_widget.addTab(self.plot_deriv, "Derivative")
        self.tab_widget.addTab(self.plot_profile, "Sat. Profile")
        self.tab_widget.addTab(self.plot_recovery, "Recovery")

        self.plot_tabs = [
            self.plot_relperm, self.plot_fw, self.plot_deriv,
            self.plot_profile, self.plot_recovery
        ]

        splitter.addWidget(self.tab_widget)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([340, 1100])

        main_layout.addWidget(splitter)

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_label = QLabel("Ready")
        self.status_bar.addWidget(self.status_label, 1)

    def _connect_signals(self):
        self.input_panel.parameterChanged.connect(self._on_param_change)
        self.input_panel.export_btn.clicked.connect(self._export_pdf)

    def _on_param_change(self):
        """Handle slider change — restart debounce timer."""
        self.status_label.setText("Calculating...")
        self.status_label.setStyleSheet(f"color: {styles.ACCENT_TEAL};")
        self.debounce_timer.start()

    def _run_analysis(self):
        """Execute the Buckley-Leverett analysis and update all views."""
        # Validate inputs
        valid = self.input_panel.validate()

        # Get parameters
        params = self.input_panel.get_params()

        if not valid:
            self.status_label.setText("Invalid input: Swc + Sor >= 1.0")
            self.status_label.setStyleSheet(f"color: {styles.ERROR_RED};")
            return

        try:
            results = self.engine.compute(params)
        except Exception as e:
            self.status_label.setText(f"Calculation error: {str(e)}")
            self.status_label.setStyleSheet(f"color: {styles.ERROR_RED};")
            return

        self.last_results = results
        self.last_params = params

        if not results.valid:
            self.status_label.setText(f"Error: {results.error}")
            self.status_label.setStyleSheet(f"color: {styles.ERROR_RED};")
            return

        # Update all plots
        for tab in self.plot_tabs:
            try:
                tab.update_plot(results, params, self.engine)
            except Exception:
                pass

        # Update results panel
        self.results_panel.update_results(results)

        # Update status
        warnings_text = " | ".join(results.warnings) if results.warnings else ""
        if warnings_text:
            self.status_label.setText(f"Ready  |  {warnings_text}")
            self.status_label.setStyleSheet(f"color: {styles.WARNING_YELLOW};")
        else:
            self.status_label.setText("Ready")
            self.status_label.setStyleSheet(f"color: {styles.SUCCESS_GREEN};")

    def _export_pdf(self):
        """Export analysis results to PDF."""
        if self.last_results is None or not self.last_results.valid:
            QMessageBox.warning(self, "Export Error",
                                "No valid results to export. Run analysis first.")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save PDF Report", "BL_Analysis_Report.pdf",
            "PDF Files (*.pdf)"
        )

        if not filepath:
            return

        try:
            self.status_label.setText("Generating PDF report...")
            self.status_label.setStyleSheet(f"color: {styles.ACCENT_TEAL};")
            QApplication.processEvents()

            from export import generate_pdf
            generate_pdf(filepath, self.last_results, self.last_params,
                         self.plot_tabs)

            self.status_label.setText(f"PDF exported: {os.path.basename(filepath)}")
            self.status_label.setStyleSheet(f"color: {styles.SUCCESS_GREEN};")

            QMessageBox.information(self, "Export Complete",
                                   f"Report saved to:\n{filepath}")
        except Exception as e:
            self.status_label.setText(f"Export error: {str(e)}")
            self.status_label.setStyleSheet(f"color: {styles.ERROR_RED};")
            QMessageBox.critical(self, "Export Error",
                                 f"Failed to generate PDF:\n{str(e)}")


def main():
    # High DPI support
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Set default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
