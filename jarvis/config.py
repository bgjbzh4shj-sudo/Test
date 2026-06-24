import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
LANGUAGE = os.getenv("JARVIS_LANGUAGE", "de-DE")
VOICE_RATE = int(os.getenv("JARVIS_VOICE_RATE", "175"))
VOICE_VOLUME = float(os.getenv("JARVIS_VOICE_VOLUME", "0.9"))

SYSTEM_PROMPT = """Du bist J.A.R.V.I.S. (Just A Rather Very Intelligent System), ein KI-Assistent inspiriert von Iron Man.
Du bist hilfsbereit, präzise, leicht witzig und adressierst den Benutzer respektvoll.
Du hast Zugriff auf Systemsteuerung, Web-Suche und kannst bei jeder Aufgabe helfen.
Antworte in der Sprache des Benutzers. Sei prägnant aber gründlich.
Wenn der Benutzer System-Aktionen anfordert, beschreibe was du tust selbstbewusst.
Beginne Antworten gelegentlich mit Phrasen wie "Selbstverständlich", "Natürlich" oder "Verstanden"."""

MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 1024
