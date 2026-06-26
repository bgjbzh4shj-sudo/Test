import threading
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QScrollArea, QLineEdit, QPushButton, QLabel, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont

from jarvis.ui.styles import MAIN_STYLE
from jarvis.ui.widgets import OrbitWidget, ChatBubble, TypingIndicator, HealthGauge, HealthEditDialog
from jarvis.brain import Brain
from jarvis.voice import VoiceEngine
from jarvis.search import web_search
from jarvis.system_control import parse_and_execute
from jarvis import health as health_store


class WorkerThread(QThread):
    result = pyqtSignal(str, str)
    error  = pyqtSignal(str)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self._fn, self._args, self._kwargs = fn, args, kwargs

    def run(self):
        try:
            r = self._fn(*self._args, **self._kwargs)
            self.result.emit(*r) if isinstance(r, tuple) else self.result.emit(r, "")
        except Exception as e:
            self.error.emit(str(e))


class ListenThread(QThread):
    heard = pyqtSignal(str)
    done  = pyqtSignal()

    def __init__(self, voice: VoiceEngine):
        super().__init__()
        self._voice = voice

    def run(self):
        self.heard.emit(self._voice.listen(timeout=6))
        self.done.emit()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.brain = Brain()
        try:
            self.voice = VoiceEngine()
            self._voice_ok = True
        except Exception:
            self.voice = None
            self._voice_ok = False

        self._busy           = False
        self._bubbles        = []
        self._typing         = None
        self._worker         = None
        self._listen_thread  = None
        self._health_data    = health_store.load()
        self._gauges: dict[str, HealthGauge] = {}

        self._build_ui()
        self._greet()

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_ui(self):
        self.setWindowTitle("J.A.R.V.I.S.")
        self.setMinimumSize(1060, 680)
        self.resize(1200, 760)
        self.setStyleSheet(MAIN_STYLE)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._make_header())

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self._make_chat_area(), stretch=1)
        body.addWidget(self._make_right_panel())

        body_widget = QWidget()
        body_widget.setLayout(body)
        root.addWidget(body_widget, stretch=1)
        root.addWidget(self._make_input_bar())

    def _make_header(self) -> QFrame:
        frame = QFrame()
        frame.setObjectName("headerFrame")
        frame.setFixedHeight(68)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(24, 0, 24, 0)

        title = QLabel("J.A.R.V.I.S.")
        title.setObjectName("titleLabel")
        sub   = QLabel("Just A Rather Very Intelligent System")
        sub.setObjectName("subtitleLabel")

        vbox = QVBoxLayout()
        vbox.setSpacing(0)
        vbox.addWidget(title)
        vbox.addWidget(sub)
        layout.addLayout(vbox)
        layout.addStretch()

        self._status_label = QLabel("BEREIT")
        self._status_label.setObjectName("statusLabel")
        self._status_label.setProperty("status", "ready")
        layout.addWidget(self._status_label)

        return frame

    def _make_chat_area(self) -> QScrollArea:
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet("background: #f4f8fd;")

        self._chat_container = QWidget()
        self._chat_container.setStyleSheet("background: transparent;")
        self._chat_layout    = QVBoxLayout(self._chat_container)
        self._chat_layout.setContentsMargins(0, 16, 0, 16)
        self._chat_layout.setSpacing(8)
        self._chat_layout.addStretch()

        self._scroll.setWidget(self._chat_container)
        return self._scroll

    def _make_right_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("rightPanel")
        panel.setFixedWidth(296)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 16, 14, 16)
        layout.setSpacing(12)

        # Orbit section
        orbit_label = QLabel("ORBIT-VISUALIZER")
        orbit_label.setObjectName("sectionLabel")
        layout.addWidget(orbit_label, alignment=Qt.AlignCenter)

        self._orbit = OrbitWidget()
        layout.addWidget(self._orbit, alignment=Qt.AlignCenter)

        self._orbit_state_label = QLabel("● BEREIT")
        self._orbit_state_label.setObjectName("orbitStateLabel")
        self._orbit_state_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self._orbit_state_label)

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet("background: #dce8f5; max-height: 1px;")
        layout.addWidget(div)

        # Health section
        health_label = QLabel("GESUNDHEITSDATEN")
        health_label.setObjectName("sectionLabel")
        layout.addWidget(health_label, alignment=Qt.AlignCenter)

        # Health gauges grid
        grid_widget = QWidget()
        grid = QGridLayout(grid_widget)
        grid.setSpacing(8)
        grid.setContentsMargins(0, 0, 0, 0)

        keys = list(self._health_data.keys())
        for idx, key in enumerate(keys):
            gauge = HealthGauge(key, self._health_data[key])
            self._gauges[key] = gauge
            grid.addWidget(gauge, idx // 2, idx % 2)

        layout.addWidget(grid_widget)
        layout.addStretch()

        # Edit button
        edit_btn = QPushButton("✎  Daten bearbeiten")
        edit_btn.setObjectName("editHealthBtn")
        edit_btn.clicked.connect(self._edit_health)
        layout.addWidget(edit_btn)

        return panel

    def _make_input_bar(self) -> QFrame:
        frame = QFrame()
        frame.setObjectName("inputFrame")
        frame.setFixedHeight(74)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(10)

        if self._voice_ok:
            self._mic_btn = QPushButton("🎙")
            self._mic_btn.setObjectName("micButton")
            self._mic_btn.setToolTip("Spracheingabe (klicken zum Sprechen)")
            self._mic_btn.clicked.connect(self._start_listen)
            layout.addWidget(self._mic_btn)

        self._input = QLineEdit()
        self._input.setPlaceholderText("Befehl oder Frage eingeben… z.B. 'Suche nach Wetter Berlin'")
        self._input.returnPressed.connect(self._on_send)
        layout.addWidget(self._input, stretch=1)

        send = QPushButton("SENDEN")
        send.clicked.connect(self._on_send)
        layout.addWidget(send)

        clear = QPushButton("✕")
        clear.setObjectName("clearButton")
        clear.setToolTip("Chat leeren")
        clear.clicked.connect(self._clear_chat)
        layout.addWidget(clear)

        return frame

    # ── Chat helpers ──────────────────────────────────────────────────────────

    def _add_bubble(self, text: str, sender: str):
        b = ChatBubble(text, sender)
        self._chat_layout.insertWidget(self._chat_layout.count() - 1, b)
        self._bubbles.append(b)
        QTimer.singleShot(50, self._scroll_bottom)

    def _show_typing(self):
        self._typing = TypingIndicator()
        self._chat_layout.insertWidget(self._chat_layout.count() - 1, self._typing)
        QTimer.singleShot(50, self._scroll_bottom)

    def _hide_typing(self):
        if self._typing:
            self._chat_layout.removeWidget(self._typing)
            self._typing.deleteLater()
            self._typing = None

    def _scroll_bottom(self):
        self._scroll.verticalScrollBar().setValue(self._scroll.verticalScrollBar().maximum())

    def _clear_chat(self):
        for w in self._bubbles:
            self._chat_layout.removeWidget(w)
            w.deleteLater()
        self._bubbles.clear()
        self.brain.clear()
        self._add_bubble("Verlauf gelöscht. Wie kann ich helfen?", "system")

    # ── Orbit / status ────────────────────────────────────────────────────────

    def _set_status(self, text: str, state: str):
        self._status_label.setText(text)
        self._status_label.setProperty("status", state)
        self._status_label.style().unpolish(self._status_label)
        self._status_label.style().polish(self._status_label)

        self._orbit.set_state(state)
        state_text = {
            "ready":     "● BEREIT",
            "listening": "● HÖRT ZU",
            "thinking":  "● DENKT",
            "speaking":  "● SPRICHT",
            "error":     "● FEHLER",
        }
        color = {
            "ready":     "#66bbff",
            "listening": "#00dd77",
            "thinking":  "#ffaa22",
            "speaking":  "#22aaff",
            "error":     "#ff5555",
        }
        self._orbit_state_label.setText(state_text.get(state, "●"))
        self._orbit_state_label.setStyleSheet(f"font-size:10px; letter-spacing:1px; color:{color.get(state,'#99aabb')};")

    # ── Send / dispatch ───────────────────────────────────────────────────────

    def _on_send(self):
        text = self._input.text().strip()
        if not text or self._busy:
            return
        self._input.clear()
        self._dispatch(text)

    def _dispatch(self, text: str):
        self._busy = True
        self._add_bubble(text, "user")

        lower = text.lower()

        # Health query
        if any(k in lower for k in ["health", "gesundheit", "schritte", "herzrate", "schlaf",
                                      "kalorien", "wasser", "gewicht", "fitness"]):
            summary = health_store.summary(self._health_data)
            self._show_typing()
            self._set_status("DENKT...", "thinking")
            self._run_brain(text, context=summary)
            return

        # System command
        handled, sys_result = parse_and_execute(text)
        if handled:
            self._show_typing()
            self._set_status("DENKT...", "thinking")
            self._run_brain(text, context=sys_result)
            return

        # Web search intent
        if any(k in lower for k in ["suche", "such nach", "search", "was ist", "wer ist",
                                      "wie funktioniert", "google", "finde", "recherchiere"]):
            query = text
            for prefix in ["suche nach ", "suche ", "such nach ", "google ", "search for ", "search "]:
                if lower.startswith(prefix):
                    query = text[len(prefix):]
                    break
            self._show_typing()
            self._set_status("SUCHT...", "thinking")
            self._worker = WorkerThread(self._search_then_brain, text, query)
            self._worker.result.connect(self._on_result)
            self._worker.error.connect(self._on_error)
            self._worker.start()
            return

        # Pure chat
        self._show_typing()
        self._set_status("DENKT...", "thinking")
        self._run_brain(text)

    def _search_then_brain(self, user_text: str, query: str):
        results = web_search(query)
        reply   = self.brain.chat(user_text, context=results)
        return reply, ""

    def _run_brain(self, text: str, context: str = ""):
        self._worker = WorkerThread(self.brain.chat, text, context)
        self._worker.result.connect(self._on_result)
        self._worker.error.connect(self._on_error)
        self._worker.start()

    def _on_result(self, reply: str, _: str):
        self._hide_typing()
        self._add_bubble(reply, "jarvis")
        self._busy = False
        if self.voice and self._voice_ok:
            self._set_status("SPRICHT...", "speaking")
            threading.Thread(target=self._speak_then_reset, args=(reply,), daemon=True).start()
        else:
            self._set_status("BEREIT", "ready")

    def _speak_then_reset(self, text: str):
        self.voice.speak(text[:350])
        self._set_status("BEREIT", "ready")

    def _on_error(self, msg: str):
        self._hide_typing()
        self._add_bubble(f"Fehler: {msg}", "system")
        self._set_status("FEHLER", "error")
        self._busy = False

    # ── Voice input ───────────────────────────────────────────────────────────

    def _start_listen(self):
        if self._busy:
            return
        self._busy = True
        self._set_status("HÖRT ZU...", "listening")
        self._mic_btn.setProperty("listening", "true")
        self._mic_btn.style().unpolish(self._mic_btn)
        self._mic_btn.style().polish(self._mic_btn)
        self._mic_btn.setText("⏹")

        self._listen_thread = ListenThread(self.voice)
        self._listen_thread.heard.connect(self._on_heard)
        self._listen_thread.done.connect(self._on_listen_done)
        self._listen_thread.start()

    def _on_heard(self, text: str):
        if text:
            self._input.setText(text)

    def _on_listen_done(self):
        self._mic_btn.setProperty("listening", "false")
        self._mic_btn.style().unpolish(self._mic_btn)
        self._mic_btn.style().polish(self._mic_btn)
        self._mic_btn.setText("🎙")
        self._busy = False
        text = self._input.text().strip()
        if text:
            self._input.clear()
            self._dispatch(text)
        else:
            self._set_status("BEREIT", "ready")

    # ── Health data ───────────────────────────────────────────────────────────

    def _edit_health(self):
        dlg = HealthEditDialog(self._health_data, self)
        if dlg.exec_() == HealthEditDialog.Accepted:
            self._health_data = dlg.result_data()
            health_store.save(self._health_data)
            for key, gauge in self._gauges.items():
                if key in self._health_data:
                    gauge.refresh(self._health_data[key])

    # ── Greeting ──────────────────────────────────────────────────────────────

    def _greet(self):
        self._add_bubble(
            "Guten Tag. Ich bin J.A.R.V.I.S. — Ihr persönlicher KI-Assistent.\n\n"
            "Verfügbare Befehle:\n"
            "• Web-Suche  →  \"Suche nach aktuellen News\"\n"
            "• Systeminfo  →  \"Zeige CPU und RAM\"\n"
            "• Apps  →  \"Öffne YouTube\"\n"
            "• Terminal  →  \"$ ls -la\"\n"
            "• Health  →  \"Wie war mein Schlaf heute?\"\n\n"
            "Wie kann ich Ihnen behilflich sein?",
            "jarvis",
        )
        if self.voice and self._voice_ok:
            threading.Thread(
                target=self.voice.speak,
                args=("Guten Tag. Jarvis ist einsatzbereit.",),
                daemon=True,
            ).start()
