"""
Стили для PyQt6 приложения - современный профессиональный дизайн
Основан на лучших практиках Material Design и Fluent Design
"""

DARK_THEME = """
/* === Основные стили === */
QMainWindow, QWidget {
    background-color: #0f172a;
    color: #e2e8f0;
    font-family: 'Segoe UI', 'Inter', -apple-system, BlinkMacSystemFont, 'Roboto', sans-serif;
    font-size: 14px;
    font-weight: 400;
}

* {
    outline: none;
}

/* === Sidebar === */
#sidebar {
    background-color: #1e293b;
    border-right: none;
}

#logo {
    color: #22d3ee;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.5px;
    padding: 24px 20px;
    border-bottom: 1px solid rgba(30, 41, 59, 0.8);
    background-color: rgba(34, 211, 238, 0.05);
}

/* === Navigation Buttons === */
QPushButton#navButton {
    background-color: transparent;
    color: #94a3b8;
    border: none;
    border-radius: 10px;
    padding: 12px 20px;
    text-align: left;
    font-size: 14px;
    font-weight: 500;
    margin: 4px 12px;
    min-height: 44px;
}

QPushButton#navButton:hover {
    background-color: rgba(34, 211, 238, 0.1);
    color: #e2e8f0;
}

QPushButton#navButton:checked {
    background-color: rgba(34, 211, 238, 0.15);
    color: #22d3ee;
    font-weight: 600;
}

/* === Cards === */
QFrame#card {
    background-color: #1e293b;
    border: none;
    border-radius: 20px;
    padding: 0px;
}

QFrame#card:hover {
    background-color: #243447;
}

/* === Labels === */
QLabel#title {
    font-size: 32px;
    font-weight: 700;
    color: #f1f5f9;
    letter-spacing: -1px;
    margin-bottom: 8px;
}

QLabel#subtitle {
    font-size: 15px;
    color: #94a3b8;
    font-weight: 400;
    margin-top: 4px;
}

QLabel#cardTitle {
    font-size: 20px;
    font-weight: 600;
    color: #f1f5f9;
    margin-bottom: 8px;
    letter-spacing: -0.3px;
}

QLabel#cardDescription {
    font-size: 14px;
    color: #64748b;
    font-weight: 400;
    line-height: 1.5;
    margin-bottom: 20px;
}

QLabel#sectionTitle {
    font-size: 15px;
    font-weight: 600;
    color: #22d3ee;
    margin-bottom: 12px;
    letter-spacing: 0.2px;
}

/* === Text Input === */
QTextEdit {
    background-color: #0f172a;
    border: 2px solid #1e293b;
    border-radius: 12px;
    padding: 16px;
    color: #e2e8f0;
    font-size: 14px;
    font-weight: 400;
    line-height: 1.6;
    selection-background-color: rgba(34, 211, 238, 0.3);
    selection-color: #e2e8f0;
}

QTextEdit:focus {
    border: 2px solid #22d3ee;
    background-color: #0f172a;
}

QTextEdit::placeholder {
    color: #475569;
    font-style: italic;
}

QLineEdit {
    background-color: #0f172a;
    border: 2px solid #1e293b;
    border-radius: 12px;
    padding: 14px 16px;
    color: #e2e8f0;
    font-size: 14px;
    font-weight: 400;
    selection-background-color: rgba(34, 211, 238, 0.3);
    selection-color: #e2e8f0;
}

QLineEdit:focus {
    border: 2px solid #22d3ee;
    background-color: #0f172a;
}

QLineEdit::placeholder {
    color: #475569;
}

/* === Primary Button === */
QPushButton#primaryButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #06b6d4, stop:1 #22d3ee);
    color: #ffffff;
    border: none;
    border-radius: 12px;
    padding: 14px 28px;
    font-size: 15px;
    font-weight: 600;
    min-height: 48px;
    letter-spacing: 0.3px;
}

QPushButton#primaryButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0891b2, stop:1 #06b6d4);
}

QPushButton#primaryButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0e7490, stop:1 #0891b2);
}

QPushButton#primaryButton:disabled {
    background-color: #334155;
    color: #64748b;
}

/* === Secondary Button === */
QPushButton#secondaryButton {
    background-color: #1e293b;
    color: #94a3b8;
    border: 2px solid #334155;
    border-radius: 12px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: 500;
    min-height: 44px;
}

QPushButton#secondaryButton:hover {
    background-color: #243447;
    border-color: #475569;
    color: #e2e8f0;
}

QPushButton#secondaryButton:pressed {
    background-color: #1e293b;
}

/* === Upload Zone === */
QFrame#uploadZone {
    background-color: #0f172a;
    border: 2px dashed #334155;
    border-radius: 16px;
    min-height: 240px;
}

QFrame#uploadZone:hover {
    border-color: #22d3ee;
    background-color: rgba(34, 211, 238, 0.05);
}

/* === Results === */
QFrame#resultsCard {
    background-color: #1e293b;
    border: none;
    border-radius: 20px;
}

QFrame#resultBlock {
    background-color: #1e293b;
    border: none;
    border-left: 3px solid #22d3ee;
    border-radius: 16px;
    padding: 24px;
    margin: 16px 0;
}

QFrame#resultBlock:hover {
    background-color: #243447;
    border-left-color: #06b6d4;
}

/* === Score Cards === */
QFrame#scoreCard {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(6, 182, 212, 0.12), stop:1 rgba(139, 92, 246, 0.12));
    border: 1px solid rgba(34, 211, 238, 0.2);
    border-radius: 18px;
    padding: 28px;
    margin: 8px;
}

QLabel#scoreValue {
    font-size: 56px;
    font-weight: 700;
    color: #22d3ee;
    letter-spacing: -2px;
}

QLabel#scoreLabel {
    font-size: 13px;
    color: #94a3b8;
    font-weight: 500;
    letter-spacing: 0.3px;
    text-transform: uppercase;
}

/* === History === */
QFrame#historyItem {
    background-color: #1e293b;
    border: none;
    border-radius: 14px;
    padding: 16px;
    margin: 8px 0;
}

QFrame#historyItem:hover {
    background-color: #243447;
}

/* === ScrollArea === */
QScrollArea {
    background-color: transparent;
    border: none;
}

QScrollBar:vertical {
    background-color: #1e293b;
    width: 10px;
    border-radius: 5px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background-color: #475569;
    border-radius: 5px;
    min-height: 40px;
    margin: 2px;
}

QScrollBar::handle:vertical:hover {
    background-color: #64748b;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background-color: #1e293b;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #475569;
    border-radius: 5px;
    min-width: 40px;
    margin: 2px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #64748b;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* === Progress/Loading === */
QProgressBar {
    background-color: #1e293b;
    border: none;
    border-radius: 8px;
    height: 6px;
    text-align: center;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #06b6d4, stop:1 #22d3ee);
    border-radius: 8px;
}

/* === Status === */
QLabel#statusActive {
    color: #10b981;
    font-weight: 500;
}

QLabel#statusError {
    color: #ef4444;
    font-weight: 500;
}

/* === Tooltips === */
QToolTip {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 13px;
}

/* === Message Box === */
QMessageBox {
    background-color: #1e293b;
    color: #e2e8f0;
}

QMessageBox QLabel {
    color: #e2e8f0;
    font-size: 14px;
}

QMessageBox QPushButton {
    background-color: #243447;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 10px 20px;
    min-width: 80px;
    font-weight: 500;
}

QMessageBox QPushButton:hover {
    background-color: #334155;
}

QMessageBox QPushButton:pressed {
    background-color: #1e293b;
}
"""
