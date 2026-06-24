import math
from PyQt5.QtWidgets import QLabel, QWidget, QHBoxLayout, QVBoxLayout, QSizePolicy
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt5.QtGui import QPainter, QColor, QPen, QFont
from jarvis.ui.styles import USER_BUBBLE, JARVIS_BUBBLE, SYSTEM_BUBBLE, SENDER_LABEL_USER, SENDER_LABEL_JARVIS


class ArcReactor(QWidget):
    """Animated Arc Reactor / listening indicator."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(48, 48)
        self._angle = 0
        self._active = False
        self._pulse = 0.0
        self._pulse_dir = 1
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(33)

    def _tick(self):
        self._angle = (self._angle + 3) % 360
        self._pulse += 0.05 * self._pulse_dir
        if self._pulse >= 1.0:
            self._pulse_dir = -1
        elif self._pulse <= 0.0:
            self._pulse_dir = 1
        self.update()

    def set_active(self, active: bool):
        self._active = active

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        cx, cy, r = 24, 24, 20

        # Outer ring
        color = QColor(0, 212, 255) if not self._active else QColor(0, 255, 136)
        alpha = int(120 + 80 * self._pulse)
        pen = QPen(QColor(color.red(), color.green(), color.blue(), alpha), 1.5)
        p.setPen(pen)
        p.drawEllipse(cx - r, cy - r, r * 2, r * 2)

        # Spinning arc
        pen2 = QPen(color, 2.5)
        p.setPen(pen2)
        p.drawArc(cx - r + 3, cy - r + 3, (r - 3) * 2, (r - 3) * 2,
                  self._angle * 16, 120 * 16)

        # Center hexagon dots
        inner_r = 6
        for i in range(6):
            angle_rad = math.radians(i * 60)
            x = cx + inner_r * math.cos(angle_rad) - 1
            y = cy + inner_r * math.sin(angle_rad) - 1
            dot_color = QColor(color.red(), color.green(), color.blue(), int(180 + 60 * self._pulse))
            p.setPen(Qt.NoPen)
            p.setBrush(dot_color)
            p.drawEllipse(int(x), int(y), 2, 2)

        # Center dot
        center_alpha = int(200 + 55 * self._pulse)
        p.setBrush(QColor(color.red(), color.green(), color.blue(), center_alpha))
        p.drawEllipse(cx - 3, cy - 3, 6, 6)

        p.end()


class ChatBubble(QWidget):
    def __init__(self, text: str, sender: str, parent=None):
        super().__init__(parent)
        self._build(text, sender)

    def _build(self, text: str, sender: str):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(8, 4, 8, 4)
        outer.setSpacing(0)

        container = QVBoxLayout()
        container.setSpacing(2)

        is_user = sender == "user"
        is_system = sender == "system"

        if not is_system:
            name_label = QLabel("SIE" if is_user else "J.A.R.V.I.S.")
            name_label.setStyleSheet(SENDER_LABEL_USER if is_user else SENDER_LABEL_JARVIS)
            if is_user:
                name_label.setAlignment(Qt.AlignRight)
            container.addWidget(name_label)

        bubble = QLabel(text)
        bubble.setWordWrap(True)
        bubble.setTextInteractionFlags(Qt.TextSelectableByMouse)
        bubble.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)

        if is_system:
            bubble.setStyleSheet(SYSTEM_BUBBLE)
            bubble.setAlignment(Qt.AlignCenter)
        elif is_user:
            bubble.setStyleSheet(USER_BUBBLE)
            bubble.setAlignment(Qt.AlignRight)
        else:
            bubble.setStyleSheet(JARVIS_BUBBLE)

        container.addWidget(bubble)

        if is_user:
            outer.addStretch()
            outer.addLayout(container)
        elif is_system:
            outer.addLayout(container)
        else:
            outer.addLayout(container)
            outer.addStretch()

        self.setLayout(outer)


class TypingIndicator(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(40)
        self._dots = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(500)
        self._label = QLabel("J.A.R.V.I.S. denkt", self)
        self._label.setStyleSheet("color: #336688; font-size: 12px; font-style: italic;")
        layout = QHBoxLayout(self)
        layout.addWidget(self._label)
        layout.addStretch()

    def _tick(self):
        self._dots = (self._dots + 1) % 4
        self._label.setText("J.A.R.V.I.S. denkt" + "." * self._dots)
