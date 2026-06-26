MAIN_STYLE = """
QMainWindow, QWidget {
    background-color: #eef3fa;
    color: #1a3050;
    font-family: 'Segoe UI', 'Helvetica Neue', 'Arial', sans-serif;
    font-size: 13px;
}

QScrollArea { border: none; background: transparent; }

QScrollBar:vertical {
    background: #dce8f5;
    width: 6px;
    border-radius: 3px;
}
QScrollBar::handle:vertical {
    background: #88b8e0;
    border-radius: 3px;
    min-height: 20px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }

QLineEdit {
    background: #ffffff;
    border: 2px solid #ccdff0;
    border-radius: 22px;
    padding: 10px 18px;
    color: #1a3050;
    font-size: 13px;
    selection-background-color: #99c4e8;
}
QLineEdit:focus {
    border: 2px solid #0077cc;
    background: #f5faff;
}

QPushButton {
    background-color: #0077cc;
    border: none;
    border-radius: 18px;
    color: #ffffff;
    font-size: 13px;
    font-weight: bold;
    padding: 9px 22px;
}
QPushButton:hover { background-color: #0066bb; }
QPushButton:pressed { background-color: #005599; }
QPushButton:disabled { background-color: #c8d8e8; color: #8899aa; }

#micButton {
    border-radius: 26px;
    min-width: 52px; max-width: 52px;
    min-height: 52px; max-height: 52px;
    font-size: 20px;
    background-color: #e8f2fc;
    border: 2px solid #99c4e0;
    color: #0077cc;
}
#micButton:hover { background-color: #d0e8f8; border-color: #0077cc; }
#micButton[listening="true"] {
    background-color: #e0faf0;
    border-color: #00aa55;
    color: #00aa55;
}

#clearButton {
    border-radius: 14px;
    min-width: 28px; max-width: 28px;
    min-height: 28px; max-height: 28px;
    font-size: 13px; padding: 0px;
    background-color: #dde8f5;
    color: #8899aa;
}
#clearButton:hover { background-color: #fce8e8; color: #cc3333; }

QLabel#titleLabel {
    font-size: 20px;
    font-weight: bold;
    letter-spacing: 5px;
    color: #ffffff;
}
QLabel#subtitleLabel {
    font-size: 9px;
    color: #7799bb;
    letter-spacing: 2px;
}

QLabel#statusLabel {
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 1px;
    padding: 4px 12px;
    border-radius: 10px;
    background: rgba(255,255,255,0.1);
    color: #aaccee;
}
QLabel#statusLabel[status="ready"]     { color: #66bbff; background: rgba(0,120,220,0.15); }
QLabel#statusLabel[status="listening"] { color: #00dd77; background: rgba(0,180,80,0.15); }
QLabel#statusLabel[status="thinking"]  { color: #ffaa22; background: rgba(220,140,0,0.15); }
QLabel#statusLabel[status="speaking"]  { color: #22aaff; background: rgba(0,150,255,0.15); }
QLabel#statusLabel[status="error"]     { color: #ff5555; background: rgba(200,0,0,0.15); }

QFrame#headerFrame {
    background-color: #0d2240;
    border-bottom: 2px solid #1a4070;
}
QFrame#inputFrame {
    background-color: #ffffff;
    border-top: 1px solid #dce8f5;
}
QFrame#rightPanel {
    background-color: #f0f6fd;
    border-left: 1px solid #dce8f5;
}
QFrame#healthCard {
    background: #ffffff;
    border-radius: 12px;
    border: 1px solid #dce8f5;
}
QLabel#sectionLabel {
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 2px;
    color: #7799bb;
}
QLabel#orbitStateLabel {
    font-size: 10px;
    letter-spacing: 1px;
    color: #99aabb;
}

QPushButton#editHealthBtn {
    background-color: #f0f6fc;
    border: 1px solid #ccdde8;
    border-radius: 10px;
    color: #5588aa;
    font-size: 11px;
    padding: 5px 14px;
}
QPushButton#editHealthBtn:hover { background-color: #e0eef8; border-color: #0077cc; color: #0077cc; }
"""

USER_BUBBLE = """
    background-color: #dceeff;
    border: 1px solid #aacce8;
    border-radius: 16px;
    border-bottom-right-radius: 4px;
    padding: 10px 14px;
    color: #0d2a50;
    font-size: 13px;
    line-height: 1.5;
"""

JARVIS_BUBBLE = """
    background-color: #ffffff;
    border: 1px solid #ccdde8;
    border-radius: 16px;
    border-bottom-left-radius: 4px;
    padding: 10px 14px;
    color: #1a3050;
    font-size: 13px;
    line-height: 1.5;
"""

SYSTEM_BUBBLE = """
    background-color: #f0faf5;
    border: 1px solid #bbe8cc;
    border-radius: 8px;
    padding: 6px 12px;
    color: #226644;
    font-size: 11px;
    font-style: italic;
"""

SENDER_LABEL_USER = "color: #2277cc; font-size: 10px; font-weight: bold; letter-spacing: 1px; margin-bottom: 2px;"
SENDER_LABEL_JARVIS = "color: #0055aa; font-size: 10px; font-weight: bold; letter-spacing: 1px; margin-bottom: 2px;"
