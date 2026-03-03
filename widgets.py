"""Custom widgets for the Buckley-Leverett Analyzer."""

from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QSlider,
    QPushButton, QScrollArea, QFrame, QGridLayout, QSizePolicy,
    QCheckBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
import styles


class ParameterSlider(QWidget):
    """Custom slider widget with label, live value display, unit, and reset."""

    valueChanged = pyqtSignal(float)

    def __init__(self, name, symbol, unit, min_val, max_val, default, step,
                 tooltip="", parent=None):
        super().__init__(parent)
        self.min_val = min_val
        self.max_val = max_val
        self.default = default
        self.step = step
        self.unit = unit
        self._warning = False

        # Determine decimal places from step
        step_str = f"{step:.10f}".rstrip('0')
        if '.' in step_str:
            self.decimals = len(step_str.split('.')[1])
        else:
            self.decimals = 0

        # Scale factor for integer slider
        self.scale = round(1.0 / step) if step > 0 else 1

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(6)

        # Label
        label_text = f"{name}"
        if symbol:
            label_text += f" ({symbol})"
        self.label = QLabel(label_text)
        self.label.setObjectName("sliderLabel")
        self.label.setToolTip(tooltip)
        self.label.setMinimumWidth(150)
        self.label.setMaximumWidth(160)

        # Slider
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(int(round(min_val / step)))
        self.slider.setMaximum(int(round(max_val / step)))
        self.slider.setValue(int(round(default / step)))
        self.slider.setSingleStep(1)
        self.slider.setPageStep(max(1, int(round((max_val - min_val) / step / 10))))
        self.slider.setMinimumWidth(120)
        self.slider.valueChanged.connect(self._on_change)

        # Value display
        val_text = f"{default:.{self.decimals}f} {unit}"
        self.value_label = QLabel(val_text)
        self.value_label.setObjectName("sliderValue")
        self.value_label.setMinimumWidth(80)
        self.value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        # Reset button
        self.reset_btn = QPushButton("\u21BA")
        self.reset_btn.setObjectName("resetBtn")
        self.reset_btn.setToolTip("Reset to default")
        self.reset_btn.setFixedSize(24, 24)
        self.reset_btn.clicked.connect(self.reset)

        layout.addWidget(self.label)
        layout.addWidget(self.slider, 1)
        layout.addWidget(self.value_label)
        layout.addWidget(self.reset_btn)

        if tooltip:
            self.setToolTip(tooltip)

    def value(self):
        return self.slider.value() * self.step

    def set_value(self, val):
        self.slider.blockSignals(True)
        self.slider.setValue(int(round(val / self.step)))
        self._update_display(self.slider.value())
        self.slider.blockSignals(False)

    def _on_change(self, int_val):
        v = int_val * self.step
        self._update_display(int_val)
        self.valueChanged.emit(v)

    def _update_display(self, int_val):
        v = int_val * self.step
        self.value_label.setText(f"{v:.{self.decimals}f} {self.unit}")

    def reset(self):
        self.slider.setValue(int(round(self.default / self.step)))

    def set_warning(self, warning):
        self._warning = warning
        if warning:
            self.slider.setObjectName("warningSlider")
        else:
            self.slider.setObjectName("")
        self.slider.style().unpolish(self.slider)
        self.slider.style().polish(self.slider)


class InputPanel(QWidget):
    """Left-side panel containing all parameter sliders."""

    parameterChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.sliders = {}
        self._build_ui()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(4)

        # Title
        title = QLabel("Input Parameters")
        title.setObjectName("sectionHeader")
        title.setAlignment(Qt.AlignCenter)
        font = title.font()
        font.setPointSize(14)
        font.setBold(True)
        title.setFont(font)
        main_layout.addWidget(title)

        # Scroll area for sliders
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(2)
        scroll_layout.setContentsMargins(4, 4, 4, 4)

        # --- Rock & Fluid Properties ---
        scroll_layout.addWidget(self._section_label("Rock & Fluid Properties"))

        self._add_slider(scroll_layout, "Swc", "Connate Water Sat.", "S\u2080\u1d62",
                         "fraction", 0.05, 0.40, 0.20, 0.01,
                         "Connate (irreducible) water saturation")
        self._add_slider(scroll_layout, "Sor", "Residual Oil Sat.", "S\u2092\u1d63",
                         "fraction", 0.05, 0.45, 0.25, 0.01,
                         "Residual oil saturation")
        self._add_slider(scroll_layout, "krw_end", "End-pt Water Perm", "k\u1d63\u2080w",
                         "", 0.05, 1.00, 0.40, 0.01,
                         "End-point water relative permeability")
        self._add_slider(scroll_layout, "kro_end", "End-pt Oil Perm", "k\u1d63\u2080o",
                         "", 0.05, 1.00, 0.90, 0.01,
                         "End-point oil relative permeability")
        self._add_slider(scroll_layout, "nw", "Corey Water Exp.", "n\u2098",
                         "", 1.0, 6.0, 2.0, 0.1,
                         "Corey exponent for water")
        self._add_slider(scroll_layout, "no", "Corey Oil Exp.", "n\u2092",
                         "", 1.0, 6.0, 3.0, 0.1,
                         "Corey exponent for oil")

        scroll_layout.addWidget(self._section_label("Fluid Viscosities"))

        self._add_slider(scroll_layout, "mu_w", "Water Viscosity", "\u03bc\u2098",
                         "cp", 0.3, 5.0, 1.0, 0.1,
                         "Water viscosity in centipoise")
        self._add_slider(scroll_layout, "mu_o", "Oil Viscosity", "\u03bc\u2092",
                         "cp", 0.5, 50.0, 5.0, 0.5,
                         "Oil viscosity in centipoise")

        scroll_layout.addWidget(self._section_label("Reservoir Properties"))

        self._add_slider(scroll_layout, "phi", "Porosity", "\u03c6",
                         "fraction", 0.05, 0.40, 0.20, 0.01,
                         "Reservoir porosity")
        self._add_slider(scroll_layout, "area", "Cross-sect. Area", "A",
                         "ft\u00b2", 100, 5000, 1000, 50,
                         "Cross-sectional area")
        self._add_slider(scroll_layout, "length", "Reservoir Length", "L",
                         "ft", 100, 2000, 500, 10,
                         "Reservoir length")
        self._add_slider(scroll_layout, "qt", "Injection Rate", "q\u209c",
                         "RB/d", 10, 1000, 200, 10,
                         "Total injection rate")

        scroll_layout.addWidget(self._section_label("Initial & Display"))

        self._add_slider(scroll_layout, "Swi", "Initial Water Sat.", "S\u2098\u1d62",
                         "fraction", 0.05, 0.40, 0.20, 0.01,
                         "Initial water saturation")
        self._add_slider(scroll_layout, "time", "Display Time", "t",
                         "days", 10, 500, 100, 10,
                         "Time for saturation profile display")

        # Warning label
        self.warning_label = QLabel("")
        self.warning_label.setObjectName("warningLabel")
        self.warning_label.setWordWrap(True)
        self.warning_label.setVisible(False)
        scroll_layout.addWidget(self.warning_label)

        scroll_layout.addStretch()
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll, 1)

        # Buttons
        btn_layout = QHBoxLayout()
        self.reset_all_btn = QPushButton("Reset All Defaults")
        self.reset_all_btn.setObjectName("resetAllBtn")
        self.reset_all_btn.clicked.connect(self._reset_all)
        btn_layout.addWidget(self.reset_all_btn)

        self.export_btn = QPushButton("Export PDF Report")
        self.export_btn.setObjectName("exportBtn")
        btn_layout.addWidget(self.export_btn)

        main_layout.addLayout(btn_layout)

    def _section_label(self, text):
        label = QLabel(text)
        label.setObjectName("sectionHeader")
        return label

    def _add_slider(self, layout, key, name, symbol, unit,
                    min_val, max_val, default, step, tooltip=""):
        slider = ParameterSlider(name, symbol, unit, min_val, max_val,
                                 default, step, tooltip)
        slider.valueChanged.connect(lambda v: self.parameterChanged.emit())
        self.sliders[key] = slider
        layout.addWidget(slider)

    def _reset_all(self):
        for slider in self.sliders.values():
            slider.reset()

    def get_params(self):
        from engine import BLParams
        p = BLParams()
        for key, slider in self.sliders.items():
            if hasattr(p, key):
                setattr(p, key, slider.value())
        return p

    def validate(self):
        """Check constraints and return warnings list."""
        warnings = []
        Swc = self.sliders["Swc"].value()
        Sor = self.sliders["Sor"].value()
        Swi = self.sliders["Swi"].value()

        invalid = Swc + Sor >= 1.0
        self.sliders["Swc"].set_warning(invalid)
        self.sliders["Sor"].set_warning(invalid)

        if invalid:
            warnings.append("Swc + Sor must be < 1.0")

        if Swi < Swc:
            warnings.append(f"Swi ({Swi:.2f}) < Swc ({Swc:.2f}) \u2014 will be clamped to Swc")

        if warnings:
            self.warning_label.setText("\u26a0 " + " | ".join(warnings))
            self.warning_label.setVisible(True)
        else:
            self.warning_label.setVisible(False)

        return not invalid


class ResultsPanel(QWidget):
    """Panel displaying key computed results."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(0)

        header = QLabel("Key Results")
        header.setObjectName("sectionHeader")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        self.grid = QGridLayout()
        self.grid.setSpacing(2)
        self.grid.setContentsMargins(4, 4, 4, 4)

        self.result_labels = {}
        items = [
            ("Swf", "Shock Front Sat.", "fraction"),
            ("Sw_avg", "Avg. Sat. at BT", "fraction"),
            ("tBT", "Breakthrough Time", "days"),
            ("RF_BT", "Recovery at BT", "% OOIP"),
            ("RF_1PVI", "Recovery at 1 PVI", "% OOIP"),
            ("fw_BT", "fw at Breakthrough", "fraction"),
            ("vf", "Front Velocity", "ft/day"),
        ]

        for row, (key, name, unit) in enumerate(items):
            name_lbl = QLabel(name)
            name_lbl.setObjectName("resultLabel")

            val_lbl = QLabel("--")
            val_lbl.setObjectName("resultValue")
            val_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

            unit_lbl = QLabel(unit)
            unit_lbl.setObjectName("resultUnit")

            self.grid.addWidget(name_lbl, row, 0)
            self.grid.addWidget(val_lbl, row, 1)
            self.grid.addWidget(unit_lbl, row, 2)
            self.result_labels[key] = val_lbl

        layout.addLayout(self.grid)

    def update_results(self, results):
        """Update displayed values from BLResults."""
        if not results.valid:
            for lbl in self.result_labels.values():
                lbl.setText("--")
            return

        fmt = {
            "Swf": f"{results.Swf:.4f}",
            "Sw_avg": f"{results.Sw_avg:.4f}",
            "tBT": f"{results.tBT:.1f}" if results.tBT < 1e6 else "N/A",
            "RF_BT": f"{results.RF_BT:.1f}",
            "RF_1PVI": f"{results.RF_1PVI:.1f}",
            "fw_BT": f"{results.fw_BT:.4f}",
            "vf": f"{results.vf:.2f}",
        }

        for key, val_str in fmt.items():
            if key in self.result_labels:
                self.result_labels[key].setText(val_str)
