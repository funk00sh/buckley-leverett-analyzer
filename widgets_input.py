"""Text-input based widgets for the Buckley-Leverett Analyzer (Data Entry version)."""

from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QScrollArea, QGridLayout, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QDoubleValidator, QFont
import styles


class ParameterField(QWidget):
    """Single parameter with label, text input, unit display, and validation."""

    valueChanged = pyqtSignal()

    def __init__(self, name, symbol, unit, min_val, max_val, default, step,
                 tooltip="", parent=None):
        super().__init__(parent)
        self.min_val = min_val
        self.max_val = max_val
        self.default = default
        self.step = step
        self.unit = unit
        self._valid = True

        # Decimal places from step
        step_str = f"{step:.10f}".rstrip('0')
        self.decimals = len(step_str.split('.')[1]) if '.' in step_str else 0

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 3, 0, 3)
        layout.setSpacing(6)

        # Label
        label_text = f"{name}"
        if symbol:
            label_text += f"  ({symbol})"
        self.label = QLabel(label_text)
        self.label.setObjectName("sliderLabel")
        self.label.setToolTip(tooltip)
        self.label.setMinimumWidth(160)
        self.label.setMaximumWidth(175)

        # Text input
        self.input = QLineEdit()
        self.input.setText(f"{default:.{self.decimals}f}")
        self.input.setAlignment(Qt.AlignCenter)
        self.input.setFixedWidth(80)
        self.input.setStyleSheet(self._normal_style())

        validator = QDoubleValidator(min_val, max_val, self.decimals)
        validator.setNotation(QDoubleValidator.StandardNotation)
        self.input.setValidator(validator)
        self.input.editingFinished.connect(self._on_editing_finished)
        self.input.textChanged.connect(self._on_text_changed)

        # Unit label
        self.unit_label = QLabel(unit)
        self.unit_label.setObjectName("resultUnit")
        self.unit_label.setMinimumWidth(50)

        # Range hint
        self.range_label = QLabel(f"[{min_val}–{max_val}]")
        self.range_label.setObjectName("resultUnit")
        self.range_label.setStyleSheet("color: #505070; font-size: 9px;")
        self.range_label.setMinimumWidth(70)

        layout.addWidget(self.label)
        layout.addWidget(self.input)
        layout.addWidget(self.unit_label)
        layout.addWidget(self.range_label)
        layout.addStretch()

        if tooltip:
            self.setToolTip(tooltip)

    def _normal_style(self):
        return (
            "QLineEdit { background-color: #1a1a2e; color: #00bcd4; "
            "border: 1px solid #2a2a4a; border-radius: 4px; padding: 4px 6px; "
            "font-size: 12px; font-weight: bold; font-family: 'Segoe UI'; }"
            "QLineEdit:focus { border: 1px solid #00bcd4; }"
        )

    def _error_style(self):
        return (
            "QLineEdit { background-color: #2e1a1a; color: #f44336; "
            "border: 1px solid #f44336; border-radius: 4px; padding: 4px 6px; "
            "font-size: 12px; font-weight: bold; font-family: 'Segoe UI'; }"
        )

    def _warning_style(self):
        return (
            "QLineEdit { background-color: #2e2a1a; color: #ffd700; "
            "border: 1px solid #ffd700; border-radius: 4px; padding: 4px 6px; "
            "font-size: 12px; font-weight: bold; font-family: 'Segoe UI'; }"
        )

    def value(self):
        try:
            v = float(self.input.text())
            return max(self.min_val, min(self.max_val, v))
        except (ValueError, TypeError):
            return self.default

    def set_value(self, val):
        self.input.blockSignals(True)
        self.input.setText(f"{val:.{self.decimals}f}")
        self.input.blockSignals(False)

    def _on_text_changed(self, text):
        try:
            v = float(text)
            if v < self.min_val or v > self.max_val:
                self.input.setStyleSheet(self._warning_style())
                self._valid = False
            else:
                self.input.setStyleSheet(self._normal_style())
                self._valid = True
        except (ValueError, TypeError):
            if text.strip() == "" or text.strip() == "-" or text.strip() == ".":
                return
            self.input.setStyleSheet(self._error_style())
            self._valid = False

    def _on_editing_finished(self):
        try:
            v = float(self.input.text())
            v = max(self.min_val, min(self.max_val, v))
            self.input.setText(f"{v:.{self.decimals}f}")
            self.input.setStyleSheet(self._normal_style())
            self._valid = True
        except (ValueError, TypeError):
            self.input.setText(f"{self.default:.{self.decimals}f}")
            self.input.setStyleSheet(self._normal_style())
            self._valid = True
        self.valueChanged.emit()

    def reset(self):
        self.input.setText(f"{self.default:.{self.decimals}f}")
        self.input.setStyleSheet(self._normal_style())
        self._valid = True

    def set_warning(self, warning):
        if warning:
            self.input.setStyleSheet(self._error_style())
        elif self._valid:
            self.input.setStyleSheet(self._normal_style())

    def is_valid(self):
        return self._valid


class InputPanelFields(QWidget):
    """Left-side panel with text-entry fields and a Run button."""

    parameterChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.fields = {}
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

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(2)
        scroll_layout.setContentsMargins(4, 4, 4, 4)

        # --- Rock & Fluid Properties ---
        scroll_layout.addWidget(self._section_label("Rock & Fluid Properties"))

        self._add_field(scroll_layout, "Swc", "Connate Water Sat.", "S\u2080\u1d62",
                        "fraction", 0.05, 0.40, 0.20, 0.01,
                        "Connate (irreducible) water saturation")
        self._add_field(scroll_layout, "Sor", "Residual Oil Sat.", "S\u2092\u1d63",
                        "fraction", 0.05, 0.45, 0.25, 0.01,
                        "Residual oil saturation")
        self._add_field(scroll_layout, "krw_end", "End-pt Water Perm", "k\u1d63\u2080w",
                        "", 0.05, 1.00, 0.40, 0.01,
                        "End-point water relative permeability")
        self._add_field(scroll_layout, "kro_end", "End-pt Oil Perm", "k\u1d63\u2080o",
                        "", 0.05, 1.00, 0.90, 0.01,
                        "End-point oil relative permeability")
        self._add_field(scroll_layout, "nw", "Corey Water Exp.", "n\u2098",
                        "", 1.0, 6.0, 2.0, 0.1,
                        "Corey exponent for water")
        self._add_field(scroll_layout, "no", "Corey Oil Exp.", "n\u2092",
                        "", 1.0, 6.0, 3.0, 0.1,
                        "Corey exponent for oil")

        scroll_layout.addWidget(self._section_label("Fluid Viscosities"))

        self._add_field(scroll_layout, "mu_w", "Water Viscosity", "\u03bc\u2098",
                        "cp", 0.3, 5.0, 1.0, 0.1,
                        "Water viscosity in centipoise")
        self._add_field(scroll_layout, "mu_o", "Oil Viscosity", "\u03bc\u2092",
                        "cp", 0.5, 50.0, 5.0, 0.5,
                        "Oil viscosity in centipoise")

        scroll_layout.addWidget(self._section_label("Reservoir Properties"))

        self._add_field(scroll_layout, "phi", "Porosity", "\u03c6",
                        "fraction", 0.05, 0.40, 0.20, 0.01,
                        "Reservoir porosity")
        self._add_field(scroll_layout, "area", "Cross-sect. Area", "A",
                        "ft\u00b2", 100, 5000, 1000, 50,
                        "Cross-sectional area")
        self._add_field(scroll_layout, "length", "Reservoir Length", "L",
                        "ft", 100, 2000, 500, 10,
                        "Reservoir length")
        self._add_field(scroll_layout, "qt", "Injection Rate", "q\u209c",
                        "RB/d", 10, 1000, 200, 10,
                        "Total injection rate")

        scroll_layout.addWidget(self._section_label("Initial & Display"))

        self._add_field(scroll_layout, "Swi", "Initial Water Sat.", "S\u2098\u1d62",
                        "fraction", 0.05, 0.40, 0.20, 0.01,
                        "Initial water saturation")
        self._add_field(scroll_layout, "time", "Display Time", "t",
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

        # Buttons row 1: Run + Reset
        btn_row1 = QHBoxLayout()

        self.run_btn = QPushButton("Run Analysis")
        self.run_btn.setObjectName("runBtn")
        self.run_btn.clicked.connect(lambda: self.parameterChanged.emit())
        btn_row1.addWidget(self.run_btn)

        self.reset_all_btn = QPushButton("Reset Defaults")
        self.reset_all_btn.setObjectName("resetAllBtn")
        self.reset_all_btn.clicked.connect(self._reset_all)
        btn_row1.addWidget(self.reset_all_btn)

        main_layout.addLayout(btn_row1)

        # Button row 2: Export
        btn_row2 = QHBoxLayout()
        self.export_btn = QPushButton("Export PDF Report")
        self.export_btn.setObjectName("exportBtn")
        btn_row2.addWidget(self.export_btn)
        main_layout.addLayout(btn_row2)

    def _section_label(self, text):
        label = QLabel(text)
        label.setObjectName("sectionHeader")
        return label

    def _add_field(self, layout, key, name, symbol, unit,
                   min_val, max_val, default, step, tooltip=""):
        field = ParameterField(name, symbol, unit, min_val, max_val,
                               default, step, tooltip)
        self.fields[key] = field
        layout.addWidget(field)

    def _reset_all(self):
        for field in self.fields.values():
            field.reset()
        self.parameterChanged.emit()

    def get_params(self):
        from engine import BLParams
        p = BLParams()
        for key, field in self.fields.items():
            if hasattr(p, key):
                setattr(p, key, field.value())
        return p

    def validate(self):
        """Check constraints and return whether inputs are valid."""
        warnings = []
        Swc = self.fields["Swc"].value()
        Sor = self.fields["Sor"].value()
        Swi = self.fields["Swi"].value()

        invalid = Swc + Sor >= 1.0
        self.fields["Swc"].set_warning(invalid)
        self.fields["Sor"].set_warning(invalid)

        if invalid:
            warnings.append("Swc + Sor must be < 1.0")

        if Swi < Swc:
            warnings.append(f"Swi ({Swi:.2f}) < Swc ({Swc:.2f}) \u2014 will be clamped to Swc")

        all_valid = all(f.is_valid() for f in self.fields.values())
        if not all_valid:
            warnings.append("Some fields have invalid values")

        if warnings:
            self.warning_label.setText("\u26a0 " + " | ".join(warnings))
            self.warning_label.setVisible(True)
        else:
            self.warning_label.setVisible(False)

        return not invalid and all_valid
