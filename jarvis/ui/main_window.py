import threading
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QScrollArea, QLineEdit, QPushButton, QLabel, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon

from jarvis.ui.styles import MAIN_STYLE
from jarvis.ui.widgets import ArcReactor, ChatBubble, TypingIndicator
from jarvis.brain import Brain
from jarvis.voice import VoiceEngine
from jarvis.search import web_search
from jarvis.system_control import parse_and_execute
from jarvis import config


class WorkerThread(QThread):
    result = pyqtSignal(str, str)  # (text, context)
    error = pyqtSignal(str)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self._fn = fn
        self._args = args
        self._kwargs = kwargs

    def run(self):
        try:
            r = self._fn(*self._args, **self._kwargs)
            if isinstance(r, tuple):
                self.result.emit(r[0], r[1])
            else:
                self.result.emit(r, "")
        except Exception as e:
            self.error.emit(str(e))


class ListenThread(QThread):
    heard = pyqtSignal(str)
    done = pyqtSignal()

    def __init__(self, voice: VoiceEngine):
        super().__init__()
        self._voice = voice

    def run(self):
        text = self._voice.listen(timeout=6)
        self.heard.emit(text)
        self.done.emit()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.brain = Brain()
        try:
            self.voice = VoiceEngine()
            self._voice_available = True
        except Exception:
            self.voice = None
            self._voice_available = False

        self._busy = False
        self._chat_widgets = []
        self._typing_indicator = None
        self._worker = None
        self._listen_thread = None

        self._build_ui()
        self._greet()

    # ── UI construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        self.setWindowTitle("J.A.R.V.I.S.")
        self.setMinimumSize(820, 620)
        self.resize(960, 700)
        self.setStyleSheet(MAIN_STYLE)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._make_header())
        root.addWidget(self._make_chat_area(), stretch=1)
        root.addWidget(self._make_input_bar())

    def _make_header(self) -> QFrame:
        frame = QFrame()
        frame.setObjectName("headerFrame")
        frame.setFixedHeight(64)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(20, 0, 20, 0)

        self._reactor = ArcReactor()
        layout.addWidget(self._reactor)
        layout.addSpacing(12)

        title_block = QVBoxLayout()
        title_block.setSpacing(0)
        title = QLabel("J.A.R.V.I.S.")
        title.setObjectName("titleLabel")
        subtitle = QLabel("Just A Rather Very Intelligent System")
        subtitle.setStyleSheet("color: #223344; font-size: 10px; letter-spacing: 2px;")
        title_block.addWidget(title)
        title_block.addWidget(subtitle)
        layout.addLayout(title_block)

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
        self._scroll.setObjectName("chatFrame")

        self._chat_container = QWidget()
        self._chat_layout = QVBoxLayout(self._chat_container)
        self._chat_layout.setContentsMargins(0, 12, 0, 12)
        self._chat_layout.setSpacing(8)
        self._chat_layout.addStretch()

        self._scroll.setWidget(self._chat_container)
        return self._scroll

    def _make_input_bar(self) -> QFrame:
        frame = QFrame()
        frame.setObjectName("inputFrame")
        frame.setFixedHeight(80)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(10)

        if self._voice_available:
            self._mic_btn = QPushButton("🎙")
            self._mic_btn.setObjectName("micButton")
            self._mic_btn.setToolTip("Spracheingabe")
            self._mic_btn.clicked.connect(self._start_listen)
            layout.addWidget(self._mic_btn)

        self._input = QLineEdit()
        self._input.setPlaceholderText("Befehle eingeben... (z.B. 'Öffne YouTube' oder 'Suche nach Python')")
        self._input.returnPressed.connect(self._on_send)
        layout.addWidget(self._input, stretch=1)

        send_btn = QPushButton("SENDEN")
        send_btn.clicked.connect(self._on_send)
        layout.addWidget(send_btn)

        clear_btn = QPushButton("✕")
        clear_btn.setObjectName("clearButton")
        clear_btn.setToolTip("Chat leeren")
        clear_btn.clicked.connect(self._clear_chat)
        layout.addWidget(clear_btn)

        return frame

    # ── Chat helpers ──────────────────────────────────────────────────────────

    def _add_bubble(self, text: str, sender: str):
        bubble = ChatBubble(text, sender)
        self._chat_layout.insertWidget(self._chat_layout.count() - 1, bubble)
        self._chat_widgets.append(bubble)
        QTimer.singleShot(50, self._scroll_bottom)

    def _show_typing(self):
        self._typing_indicator = TypingIndicator()
        self._chat_layout.insertWidget(self._chat_layout.count() - 1, self._typing_indicator)
        QTimer.singleShot(50, self._scroll_bottom)

    def _hide_typing(self):
        if self._typing_indicator:
            self._chat_layout.removeWidget(self._typing_indicator)
            self._typing_indicator.deleteLater()
            self._typing_indicator = None

    def _scroll_bottom(self):
        bar = self._scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _clear_chat(self):
        for w in self._chat_widgets:
            self._chat_layout.removeWidget(w)
            w.deleteLater()
        self._chat_widgets.clear()
        self.brain.clear()
        self._add_bubble("Gesprächsverlauf gelöscht. Wie kann ich helfen?", "system")

    # ── Status ────────────────────────────────────────────────────────────────

    def _set_status(self, text: str, status: str):
        self._status_label.setText(text)
        self._status_label.setProperty("status", status)
        self._status_label.style().unpolish(self._status_label)
        self._status_label.style().polish(self._status_label)
        self._reactor.set_active(status == "listening")

    # ── Send / process ────────────────────────────────────────────────────────

    def _on_send(self):
        text = self._input.text().strip()
        if not text or self._busy:
            return
        self._input.clear()
        self._dispatch(text)

    def _dispatch(self, text: str):
        self._busy = True
        self._add_bubble(text, "user")

        # 1. Check for system commands first
        handled, sys_result = parse_and_execute(text)
        if handled:
            self._show_typing()
            self._set_status("DENKT...", "thinking")
            self._run_brain(text, context=sys_result)
            return

        # 2. Check for search intent
        lower = text.lower()
        if any(k in lower for k in ["suche", "such nach", "search", "was ist", "wer ist", "wie funktioniert",
                                      "google", "finde information", "recherchiere"]):
            query = text
            for prefix in ["suche nach ", "suche ", "such nach ", "google ", "search for ", "search "]:
                if lower.startswith(prefix):
                    query = text[len(prefix):]
                    break
            self._show_typing()
            self._set_status("SUCHT...", "thinking")
            self._worker = WorkerThread(self._search_and_respond, text, query)
            self._worker.result.connect(self._on_brain_result)
            self._worker.error.connect(self._on_error)
            self._worker.start()
            return

        # 3. Pure chat
        self._show_typing()
        self._set_status("DENKT...", "thinking")
        self._run_brain(text)

    def _search_and_respond(self, user_text: str, query: str):
        results = web_search(query)
        reply = self.brain.chat(user_text, context=results)
        return reply, ""

    def _run_brain(self, text: str, context: str = ""):
        self._worker = WorkerThread(self.brain.chat, text, context)
        self._worker.result.connect(self._on_brain_result)
        self._worker.error.connect(self._on_error)
        self._worker.start()

    def _on_brain_result(self, reply: str, _: str):
        self._hide_typing()
        self._add_bubble(reply, "jarvis")
        self._set_status("BEREIT", "ready")
        self._busy = False
        if self.voice and self._voice_available:
            self._set_status("SPRICHT...", "speaking")
            speak_thread = threading.Thread(target=self._speak_and_reset, args=(reply,), daemon=True)
            speak_thread.start()

    def _speak_and_reset(self, text: str):
        clean = text[:300]  # Limit TTS length
        self.voice.speak(clean)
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
        self._set_status("BEREIT", "ready")
        self._busy = False
        text = self._input.text().strip()
        if text:
            self._input.clear()
            self._dispatch(text)

    # ── Greeting ──────────────────────────────────────────────────────────────

    def _greet(self):
        greeting = (
            "Guten Tag. Ich bin J.A.R.V.I.S. — Ihr persönlicher KI-Assistent.\n\n"
            "Ich kann Ihnen helfen mit:\n"
            "• Web-Suche  →  \"Suche nach Python tutorials\"\n"
            "• System-Info  →  \"Zeige Systeminfo\"\n"
            "• Apps starten  →  \"Öffne YouTube\"\n"
            "• Terminal  →  \"$ ls -la\"\n"
            "• Uhrzeit  →  \"Wie spät ist es?\"\n\n"
            "Wie kann ich Ihnen behilflich sein?"
        )
        self._add_bubble(greeting, "jarvis")
        if self.voice and self._voice_available:
            t = threading.Thread(
                target=self.voice.speak,
                args=("Guten Tag. Ich bin Jarvis, Ihr persönlicher KI-Assistent. Wie kann ich helfen?",),
                daemon=True
            )
            t.start()
