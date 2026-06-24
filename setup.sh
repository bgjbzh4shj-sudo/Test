#!/bin/bash
set -e

echo "=== J.A.R.V.I.S. Setup ==="
echo ""

# Check Python
python3 --version || { echo "Python 3 benötigt!"; exit 1; }

# Virtual environment
if [ ! -d "venv" ]; then
    echo "→ Erstelle virtuelles Environment..."
    python3 -m venv venv
fi

source venv/bin/activate

echo "→ Installiere Abhängigkeiten..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

# PyAudio needs portaudio
if ! python3 -c "import pyaudio" 2>/dev/null; then
    echo "→ Installiere portaudio (für Mikrofon)..."
    if command -v apt-get &>/dev/null; then
        sudo apt-get install -y portaudio19-dev python3-pyaudio -q
    elif command -v brew &>/dev/null; then
        brew install portaudio
    fi
    pip install pyaudio -q
fi

# Create .env if missing
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo ""
    echo "⚠  Bitte ANTHROPIC_API_KEY in .env eintragen!"
    echo "   Dann erneut ausführen: source venv/bin/activate && python main.py"
else
    echo ""
    echo "✓ Setup abgeschlossen!"
    echo "  Starten: source venv/bin/activate && python main.py"
fi
