import math
from PyQt5.QtWidgets import (
    QLabel, QWidget, QHBoxLayout, QVBoxLayout, QSizePolicy,
    QDialog, QFormLayout, QLineEdit, QDialogButtonBox, QScrollArea
)
from PyQt5.QtCore import Qt, QTimer, QRect, pyqtSignal
from PyQt5.QtGui import QPainter, QColor, QPen, QFont, QRadialGradient, QBrush

from jarvis.ui.styles import USER_BUBBLE, JARVIS_BUBBLE, SYSTEM_BUBBLE, SENDER_LABEL_USER, SENDER_LABEL_JARVIS
from jarvis import health as health_store


# ── Orbit Visualizer ──────────────────────────────────────────────────────────

class OrbitWidget(QWidget):
    """Animated 3-ring orbital — reacts to JARVIS speech state."""

    IDLE      = "idle"
    LISTENING = "listening"
    THINKING  = "thinking"
    SPEAKING  = "speaking"

    STATE_COLORS = {
        IDLE:      QColor(0, 119, 204),
        LISTENING: QColor(0, 180,  80),
        THINKING:  QColor(220, 140,  0),
        SPEAKING:  QColor(0, 180, 255),
    }

    ORBIT_PARAMS = [
        (82, 28,  0,  1.0),   # (rx, ry, tilt_deg, speed_factor)
        (70, 24, 60,  1.5),
        (60, 18, 120, 0.7),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(220, 220)
        self._state  = self.IDLE
        self._angles = [0.0, 120.0, 240.0]
        self._pulse  = 0.0
        self._pulse_dir = 1

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(16)

    def set_state(self, state: str):
        self._state = state

    def _tick(self):
        base_speeds = {self.IDLE: 0.35, self.LISTENING: 0.8, self.THINKING: 1.2, self.SPEAKING: 2.8}
        base = base_speeds.get(self._state, 0.35)
        for i, (_, _, _, sf) in enumerate(self.ORBIT_PARAMS):
            self._angles[i] = (self._angles[i] + base * sf) % 360
        self._pulse += 0.04 * self._pulse_dir
        if self._pulse >= 1.0: self._pulse_dir = -1
        elif self._pulse <= 0.0: self._pulse_dir = 1
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        cx, cy = 110, 110
        col = self.STATE_COLORS.get(self._state, self.STATE_COLORS[self.IDLE])

        # Outer ambient glow when active
        if self._state != self.IDLE:
            glow_r = 100
            glow_alpha = int(20 + 15 * self._pulse)
            p.setPen(Qt.NoPen)
            grad = QRadialGradient(cx, cy, glow_r)
            grad.setColorAt(0, QColor(col.red(), col.green(), col.blue(), glow_alpha))
            grad.setColorAt(1, QColor(0, 0, 0, 0))
            p.setBrush(QBrush(grad))
            p.drawEllipse(cx - glow_r, cy - glow_r, glow_r * 2, glow_r * 2)

        # Three tilted orbits + particles
        for i, (rx, ry, tilt, _) in enumerate(self.ORBIT_PARAMS):
            angle_rad = math.radians(self._angles[i])

            p.save()
            p.translate(cx, cy)
            p.rotate(tilt)

            # Ring
            ring_alpha = int(50 + 30 * self._pulse) if self._state == self.IDLE else 100
            pen = QPen(QColor(col.red(), col.green(), col.blue(), ring_alpha), 1.2)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(-rx, -ry, rx * 2, ry * 2)

            # Particle
            px = int(rx * math.cos(angle_rad))
            py = int(ry * math.sin(angle_rad))
            pr = 5 if self._state == self.IDLE else 7
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(col.red(), col.green(), col.blue(), int(200 + 55 * self._pulse)))
            p.drawEllipse(px - pr, py - pr, pr * 2, pr * 2)

            # Trail when speaking/listening
            if self._state in (self.SPEAKING, self.LISTENING):
                for trail_offset in (15, 30):
                    ta = math.radians(self._angles[i] - trail_offset)
                    tx, ty = int(rx * math.cos(ta)), int(ry * math.sin(ta))
                    tr = max(1, pr - trail_offset // 10)
                    a = max(0, 120 - trail_offset * 3)
                    p.setBrush(QColor(col.red(), col.green(), col.blue(), a))
                    p.drawEllipse(tx - tr, ty - tr, tr * 2, tr * 2)

            p.restore()

        # Center sphere
        cr = int(22 + 4 * self._pulse) if self._state == self.SPEAKING else 22
        # Sphere glow
        if self._state != self.IDLE:
            sg = int(8 + 6 * self._pulse)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(col.red(), col.green(), col.blue(), 40))
            p.drawEllipse(cx - cr - sg, cy - cr - sg, (cr + sg) * 2, (cr + sg) * 2)

        # Radial gradient sphere
        grad = QRadialGradient(cx - cr // 3, cy - cr // 3, cr * 1.2)
        light = QColor(min(col.red() + 120, 255), min(col.green() + 120, 255), min(col.blue() + 120, 255))
        grad.setColorAt(0.0, light)
        grad.setColorAt(0.5, col)
        grad.setColorAt(1.0, QColor(col.red() // 3, col.green() // 3, col.blue() // 3))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(grad))
        p.drawEllipse(cx - cr, cy - cr, cr * 2, cr * 2)

        p.end()


# ── Health Gauge ──────────────────────────────────────────────────────────────

class HealthGauge(QWidget):
    def __init__(self, key: str, meta: dict, parent=None):
        super().__init__(parent)
        self.setFixedSize(128, 148)
        self._key   = key
        self._label = health_store.LABELS.get(key, key)
        self._unit  = meta.get("unit", "")
        self._color = QColor(meta.get("color", "#0077cc"))
        self._value = float(meta.get("value", 0))
        self._goal  = float(meta.get("goal", 100))
        self._anim  = 0.0
        self._target = self._value / self._goal if self._goal else 0

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._step)
        self._timer.start(16)

    def _step(self):
        if self._anim < self._target:
            self._anim = min(self._anim + 0.025, self._target)
            self.update()
        else:
            self._timer.stop()

    def refresh(self, meta: dict):
        self._value  = float(meta.get("value", 0))
        self._goal   = float(meta.get("goal", 100))
        self._target = min(self._value / self._goal, 1.0) if self._goal else 0
        self._anim   = 0.0
        self._timer.start(16)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        # White card background
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255))
        p.drawRoundedRect(0, 0, 128, 148, 12, 12)

        arc_rect = QRect(14, 10, 100, 100)

        # Background track
        pen = QPen(QColor(230, 238, 248), 9, Qt.SolidLine, Qt.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawArc(arc_rect, 225 * 16, -270 * 16)

        # Color fill arc
        pen2 = QPen(self._color, 9, Qt.SolidLine, Qt.RoundCap)
        p.setPen(pen2)
        span = int(-270 * min(self._anim, 1.0) * 16)
        p.drawArc(arc_rect, 225 * 16, span)

        # Value text
        p.setPen(QColor(15, 40, 80))
        val_str = f"{int(self._value)}" if self._value >= 10 else f"{self._value:.1f}"
        p.setFont(QFont("Segoe UI", 15, QFont.Bold))
        p.drawText(QRect(14, 25, 100, 45), Qt.AlignCenter, val_str)

        # Unit text
        p.setFont(QFont("Segoe UI", 8))
        p.setPen(QColor(100, 140, 180))
        p.drawText(QRect(14, 68, 100, 20), Qt.AlignCenter, self._unit)

        # % of goal
        pct = int(min(self._value / self._goal * 100, 100)) if self._goal else 0
        p.setFont(QFont("Segoe UI", 7))
        p.setPen(QColor(150, 180, 210))
        p.drawText(QRect(14, 84, 100, 14), Qt.AlignCenter, f"{pct}% Ziel")

        # Bottom color bar accent
        p.setPen(Qt.NoPen)
        p.setBrush(self._color)
        p.drawRoundedRect(0, 136, 128, 12, 0, 0)
        p.drawRoundedRect(0, 124, 128, 24, 12, 12)

        # Label on bar
        p.setPen(QColor(255, 255, 255))
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.drawText(QRect(0, 126, 128, 22), Qt.AlignCenter, self._label.upper())

        p.end()


# ── Health Edit Dialog ────────────────────────────────────────────────────────

class HealthEditDialog(QDialog):
    def __init__(self, data: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Gesundheitsdaten bearbeiten")
        self.setFixedSize(320, 420)
        self._data = data
        self._inputs = {}

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Deine Gesundheitsdaten")
        title.setStyleSheet("font-size: 15px; font-weight: bold; color: #1a3050;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(8)

        for key, meta in data.items():
            label_text = health_store.LABELS.get(key, key)
            unit = meta.get("unit", "")
            val  = meta.get("value", 0)
            goal = meta.get("goal", "")

            val_inp = QLineEdit(str(val))
            val_inp.setStyleSheet("border-radius: 8px; padding: 6px 10px;")
            self._inputs[key] = val_inp
            suffix = f" {unit}" if unit else ""
            form.addRow(f"{label_text}{suffix}:", val_inp)

        layout.addLayout(form)
        layout.addStretch()

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.button(QDialogButtonBox.Ok).setText("Speichern")
        btns.button(QDialogButtonBox.Cancel).setText("Abbrechen")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def result_data(self) -> dict:
        updated = {}
        for key, meta in self._data.items():
            new_meta = meta.copy()
            if key in self._inputs:
                try:
                    new_meta["value"] = float(self._inputs[key].text())
                except ValueError:
                    pass
            updated[key] = new_meta
        return updated


# ── Chat Bubble ───────────────────────────────────────────────────────────────

class ChatBubble(QWidget):
    def __init__(self, text: str, sender: str, parent=None):
        super().__init__(parent)
        outer = QHBoxLayout(self)
        outer.setContentsMargins(10, 4, 10, 4)
        outer.setSpacing(0)

        container = QVBoxLayout()
        container.setSpacing(3)

        is_user   = sender == "user"
        is_system = sender == "system"

        if not is_system:
            name = QLabel("SIE" if is_user else "J.A.R.V.I.S.")
            name.setStyleSheet(SENDER_LABEL_USER if is_user else SENDER_LABEL_JARVIS)
            if is_user:
                name.setAlignment(Qt.AlignRight)
            container.addWidget(name)

        bubble = QLabel(text)
        bubble.setWordWrap(True)
        bubble.setTextInteractionFlags(Qt.TextSelectableByMouse)
        bubble.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)

        if is_system:
            bubble.setStyleSheet(SYSTEM_BUBBLE)
            bubble.setAlignment(Qt.AlignCenter)
        elif is_user:
            bubble.setStyleSheet(USER_BUBBLE)
        else:
            bubble.setStyleSheet(JARVIS_BUBBLE)

        container.addWidget(bubble)

        if is_user:
            outer.addStretch()
            outer.addLayout(container)
        else:
            outer.addLayout(container)
            outer.addStretch()


# ── Typing Indicator ──────────────────────────────────────────────────────────

class TypingIndicator(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(36)
        self._dots = 0
        self._lbl  = QLabel("J.A.R.V.I.S. denkt")
        self._lbl.setStyleSheet("color: #88aacc; font-size: 12px; font-style: italic;")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 0, 0, 0)
        layout.addWidget(self._lbl)
        layout.addStretch()
        t = QTimer(self)
        t.timeout.connect(self._tick)
        t.start(500)

    def _tick(self):
        self._dots = (self._dots + 1) % 4
        self._lbl.setText("J.A.R.V.I.S. denkt" + "." * self._dots)
