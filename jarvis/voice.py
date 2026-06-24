import threading
import pyttsx3
import speech_recognition as sr
from jarvis.config import LANGUAGE, VOICE_RATE, VOICE_VOLUME


class VoiceEngine:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.8
        self.recognizer.energy_threshold = 300
        self._tts_lock = threading.Lock()
        self._tts = None
        self._init_tts()

    def _init_tts(self):
        try:
            self._tts = pyttsx3.init()
            self._tts.setProperty("rate", VOICE_RATE)
            self._tts.setProperty("volume", VOICE_VOLUME)
            voices = self._tts.getProperty("voices")
            # Prefer German voice if available
            for voice in voices:
                if "german" in voice.name.lower() or "de" in voice.id.lower():
                    self._tts.setProperty("voice", voice.id)
                    break
        except Exception:
            self._tts = None

    def speak(self, text: str):
        if not self._tts:
            return
        with self._tts_lock:
            try:
                self._tts.say(text)
                self._tts.runAndWait()
            except Exception:
                pass

    def speak_async(self, text: str):
        t = threading.Thread(target=self.speak, args=(text,), daemon=True)
        t.start()

    def listen(self, timeout: int = 5) -> str:
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=15)
            text = self.recognizer.recognize_google(audio, language=LANGUAGE)
            return text
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            return ""
        except Exception:
            return ""
