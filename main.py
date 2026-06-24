#!/usr/bin/env python3
"""J.A.R.V.I.S. - Entry Point"""
import sys
import os

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(__file__))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont
from jarvis.ui.main_window import MainWindow
from jarvis.config import ANTHROPIC_API_KEY


def main():
    if not ANTHROPIC_API_KEY:
        print("ERROR: ANTHROPIC_API_KEY nicht gesetzt.")
        print("Erstelle eine .env Datei basierend auf .env.example")
        sys.exit(1)

    app = QApplication(sys.argv)
    app.setApplicationName("J.A.R.V.I.S.")
    app.setFont(QFont("Consolas", 10))

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
