"""Dark theme styling for the Buckley-Leverett Analyzer."""

# Color palette
BG_DARK = "#1a1a2e"
BG_PANEL = "#16213e"
BG_CARD = "#0f3460"
BG_INPUT = "#1a1a2e"
ACCENT_TEAL = "#00bcd4"
ACCENT_ORANGE = "#e94560"
TEXT_PRIMARY = "#e0e0e0"
TEXT_SECONDARY = "#a0a0b0"
TEXT_MUTED = "#707080"
WARNING_YELLOW = "#ffd700"
ERROR_RED = "#f44336"
SUCCESS_GREEN = "#4caf50"
BORDER_COLOR = "#2a2a4a"
SLIDER_GROOVE = "#2a2a4a"
SLIDER_HANDLE = "#00bcd4"
TAB_ACTIVE = "#0f3460"
TAB_INACTIVE = "#16213e"

DARK_THEME_QSS = """
QMainWindow {
    background-color: #1a1a2e;
}

QWidget {
    background-color: #1a1a2e;
    color: #e0e0e0;
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 12px;
}

QLabel {
    color: #e0e0e0;
    background: transparent;
    padding: 1px;
}

QLabel#sectionHeader {
    color: #00bcd4;
    font-size: 14px;
    font-weight: bold;
    padding: 6px 0px 2px 0px;
    border-bottom: 1px solid #2a2a4a;
}

QLabel#sliderLabel {
    color: #c0c0d0;
    font-size: 11px;
    min-width: 160px;
    max-width: 160px;
}

QLabel#sliderValue {
    color: #00bcd4;
    font-size: 11px;
    font-weight: bold;
    min-width: 80px;
    max-width: 80px;
    qproperty-alignment: AlignRight;
}

QLabel#warningLabel {
    color: #ffd700;
    font-size: 11px;
    background: transparent;
}

QLabel#errorLabel {
    color: #f44336;
    font-size: 11px;
    font-weight: bold;
    background: transparent;
}

QLabel#resultLabel {
    color: #e0e0e0;
    font-size: 12px;
    padding: 2px 8px;
}

QLabel#resultValue {
    color: #00bcd4;
    font-size: 12px;
    font-weight: bold;
    padding: 2px 8px;
    qproperty-alignment: AlignRight;
}

QLabel#resultUnit {
    color: #707080;
    font-size: 11px;
    padding: 2px 4px;
}

QSlider::groove:horizontal {
    border: none;
    height: 6px;
    background: #2a2a4a;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #00bcd4;
    border: 2px solid #008ba3;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 9px;
}

QSlider::handle:horizontal:hover {
    background: #26c6da;
    border: 2px solid #00bcd4;
}

QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #00bcd4, stop:1 #008ba3);
    border-radius: 3px;
}

QSlider::add-page:horizontal {
    background: #2a2a4a;
    border-radius: 3px;
}

QSlider#warningSlider::handle:horizontal {
    background: #f44336;
    border: 2px solid #d32f2f;
}

QSlider#warningSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #f44336, stop:1 #d32f2f);
}

QPushButton {
    background-color: #0f3460;
    color: #e0e0e0;
    border: 1px solid #2a2a4a;
    border-radius: 4px;
    padding: 6px 16px;
    font-size: 12px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #1a4a7a;
    border-color: #00bcd4;
}

QPushButton:pressed {
    background-color: #00bcd4;
    color: #1a1a2e;
}

QPushButton#resetBtn {
    background-color: transparent;
    border: none;
    color: #707080;
    font-size: 14px;
    padding: 2px 6px;
    min-width: 24px;
    max-width: 24px;
    border-radius: 12px;
}

QPushButton#resetBtn:hover {
    color: #00bcd4;
    background-color: #2a2a4a;
}

QPushButton#runBtn {
    background-color: #00bcd4;
    color: #1a1a2e;
    font-size: 13px;
    padding: 8px 24px;
    border-radius: 6px;
    border: none;
}

QPushButton#runBtn:hover {
    background-color: #26c6da;
}

QPushButton#resetAllBtn {
    background-color: #2a2a4a;
    color: #e94560;
    border: 1px solid #e94560;
    padding: 6px 16px;
    border-radius: 6px;
}

QPushButton#resetAllBtn:hover {
    background-color: #e94560;
    color: #1a1a2e;
}

QPushButton#exportBtn {
    background-color: #0f3460;
    color: #ffd700;
    border: 1px solid #ffd700;
    padding: 6px 16px;
    border-radius: 6px;
}

QPushButton#exportBtn:hover {
    background-color: #ffd700;
    color: #1a1a2e;
}

QTabWidget::pane {
    border: 1px solid #2a2a4a;
    background-color: #1a1a2e;
    border-radius: 4px;
}

QTabBar::tab {
    background-color: #16213e;
    color: #a0a0b0;
    border: 1px solid #2a2a4a;
    padding: 8px 18px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-size: 11px;
}

QTabBar::tab:selected {
    background-color: #0f3460;
    color: #00bcd4;
    border-bottom: 2px solid #00bcd4;
    font-weight: bold;
}

QTabBar::tab:hover:!selected {
    background-color: #1a3a5e;
    color: #e0e0e0;
}

QScrollArea {
    border: none;
    background-color: #16213e;
}

QScrollBar:vertical {
    background: #1a1a2e;
    width: 10px;
    border: none;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background: #2a2a4a;
    min-height: 30px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background: #00bcd4;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QStatusBar {
    background-color: #16213e;
    color: #a0a0b0;
    border-top: 1px solid #2a2a4a;
    font-size: 11px;
    padding: 2px 8px;
}

QTableWidget {
    background-color: #16213e;
    color: #e0e0e0;
    gridline-color: #2a2a4a;
    border: 1px solid #2a2a4a;
    border-radius: 4px;
    font-size: 11px;
    selection-background-color: #0f3460;
}

QTableWidget::item {
    padding: 4px 8px;
}

QHeaderView::section {
    background-color: #0f3460;
    color: #00bcd4;
    border: 1px solid #2a2a4a;
    padding: 4px 8px;
    font-weight: bold;
    font-size: 11px;
}

QGroupBox {
    border: 1px solid #2a2a4a;
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 16px;
    background-color: #16213e;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 10px;
    color: #00bcd4;
    font-weight: bold;
    font-size: 12px;
}

QCheckBox {
    color: #e0e0e0;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 2px solid #2a2a4a;
    border-radius: 3px;
    background: #1a1a2e;
}

QCheckBox::indicator:checked {
    background: #00bcd4;
    border-color: #00bcd4;
}

QSplitter::handle {
    background-color: #2a2a4a;
    width: 2px;
}
"""

# Matplotlib style for dark theme
MPL_STYLE = {
    'figure.facecolor': '#1a1a2e',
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
    'font.sans-serif': ['Segoe UI', 'Helvetica Neue', 'Arial'],
    'figure.autolayout': True,
    'savefig.facecolor': '#1a1a2e',
    'savefig.edgecolor': '#1a1a2e',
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
