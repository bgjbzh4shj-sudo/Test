MAIN_STYLE = """
QMainWindow, QWidget {
    background-color: #050d1a;
    color: #c8e6ff;
    font-family: 'Consolas', 'Courier New', monospace;
}

QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    background: #0a1628;
    width: 6px;
    border-radius: 3px;
}

QScrollBar::handle:vertical {
    background: #00aaff;
    border-radius: 3px;
    min-height: 20px;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QLineEdit {
    background-color: #0a1a2e;
    border: 1px solid #005580;
    border-radius: 20px;
    padding: 10px 18px;
    color: #c8e6ff;
    font-size: 13px;
    selection-background-color: #0066aa;
}

QLineEdit:focus {
    border: 1px solid #00aaff;
    background-color: #0d2040;
}

QPushButton {
    background-color: transparent;
    border: 1px solid #00aaff;
    border-radius: 20px;
    color: #00aaff;
    font-size: 13px;
    font-weight: bold;
    padding: 8px 20px;
}

QPushButton:hover {
    background-color: #003355;
    border-color: #00d4ff;
    color: #00d4ff;
}

QPushButton:pressed {
    background-color: #00aaff;
    color: #050d1a;
}

QPushButton:disabled {
    border-color: #223344;
    color: #223344;
}

#micButton {
    border-radius: 28px;
    min-width: 56px;
    max-width: 56px;
    min-height: 56px;
    max-height: 56px;
    font-size: 22px;
    border: 2px solid #00aaff;
}

#micButton:hover {
    background-color: #001a2e;
    border-color: #00d4ff;
}

#micButton[listening="true"] {
    background-color: #001a0d;
    border-color: #00ff88;
    color: #00ff88;
}

#clearButton {
    border-radius: 16px;
    min-width: 32px;
    max-width: 32px;
    min-height: 32px;
    max-height: 32px;
    font-size: 14px;
    padding: 0px;
    border-color: #334455;
    color: #445566;
}

#clearButton:hover {
    border-color: #ff4444;
    color: #ff4444;
}

QLabel#titleLabel {
    font-size: 18px;
    font-weight: bold;
    letter-spacing: 4px;
    color: #00d4ff;
}

QLabel#statusLabel {
    font-size: 11px;
    color: #336688;
    letter-spacing: 1px;
}

QLabel#statusLabel[status="ready"] { color: #00aaff; }
QLabel#statusLabel[status="listening"] { color: #00ff88; }
QLabel#statusLabel[status="thinking"] { color: #ffaa00; }
QLabel#statusLabel[status="speaking"] { color: #ff6600; }
QLabel#statusLabel[status="error"] { color: #ff3333; }

QFrame#headerFrame {
    background-color: #020810;
    border-bottom: 1px solid #001a33;
}

QFrame#inputFrame {
    background-color: #020810;
    border-top: 1px solid #001a33;
}

QFrame#chatFrame {
    background-color: transparent;
}
"""

USER_BUBBLE = """
    background-color: #0a2040;
    border: 1px solid #004488;
    border-radius: 14px;
    border-bottom-right-radius: 4px;
    padding: 10px 14px;
    color: #a8d8ff;
    font-size: 13px;
    line-height: 1.5;
"""

JARVIS_BUBBLE = """
    background-color: #001228;
    border: 1px solid #003366;
    border-radius: 14px;
    border-bottom-left-radius: 4px;
    padding: 10px 14px;
    color: #c8e6ff;
    font-size: 13px;
    line-height: 1.5;
"""

SYSTEM_BUBBLE = """
    background-color: #0a1a0a;
    border: 1px solid #004422;
    border-radius: 8px;
    padding: 6px 12px;
    color: #00aa55;
    font-size: 11px;
    font-style: italic;
"""

SENDER_LABEL_USER = "color: #4499cc; font-size: 10px; font-weight: bold; letter-spacing: 1px; margin-bottom: 2px;"
SENDER_LABEL_JARVIS = "color: #00aaff; font-size: 10px; font-weight: bold; letter-spacing: 1px; margin-bottom: 2px;"
