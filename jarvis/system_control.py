import os
import subprocess
import webbrowser
import datetime
import platform
import psutil


def get_system_info() -> str:
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    uname = platform.uname()
    return (
        f"System: {uname.system} {uname.release}\n"
        f"CPU: {cpu}% Auslastung\n"
        f"RAM: {ram.percent}% verwendet ({ram.used // (1024**2)} MB / {ram.total // (1024**2)} MB)\n"
        f"Disk: {disk.percent}% verwendet ({disk.used // (1024**3):.1f} GB / {disk.total // (1024**3):.1f} GB)"
    )


def open_url(url: str) -> str:
    try:
        webbrowser.open(url)
        return f"Browser geöffnet: {url}"
    except Exception as e:
        return f"Fehler: {e}"


def open_app(app_name: str) -> str:
    system = platform.system()
    try:
        if system == "Windows":
            os.startfile(app_name)
        elif system == "Darwin":
            subprocess.Popen(["open", "-a", app_name])
        else:
            subprocess.Popen([app_name])
        return f"Anwendung gestartet: {app_name}"
    except Exception as e:
        return f"Konnte '{app_name}' nicht starten: {e}"


def get_time() -> str:
    now = datetime.datetime.now()
    return now.strftime("Es ist %H:%M Uhr am %A, %d. %B %Y")


def list_processes(top: int = 5) -> str:
    procs = sorted(psutil.process_iter(["name", "cpu_percent"]), key=lambda p: p.info["cpu_percent"] or 0, reverse=True)
    lines = [f"{p.info['name']}: {p.info['cpu_percent']:.1f}% CPU" for p in procs[:top]]
    return "\n".join(lines)


def run_command(cmd: str) -> str:
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        out = result.stdout.strip() or result.stderr.strip()
        return out if out else "Befehl ausgeführt."
    except subprocess.TimeoutExpired:
        return "Befehl hat zu lange gedauert."
    except Exception as e:
        return f"Fehler: {e}"


def parse_and_execute(user_input: str) -> tuple[bool, str]:
    """Detect system commands in user input and execute them. Returns (handled, result)."""
    lower = user_input.lower()

    if any(k in lower for k in ["wie spät", "uhrzeit", "uhr ist", "datum", "welcher tag"]):
        return True, get_time()

    if any(k in lower for k in ["system info", "systeminfo", "cpu", "ram", "arbeitsspeicher", "festplatte"]):
        return True, get_system_info()

    if "öffne" in lower or "starte" in lower or "launch" in lower:
        for site in ["youtube", "google", "github", "spotify"]:
            if site in lower:
                urls = {
                    "youtube": "https://youtube.com",
                    "google": "https://google.com",
                    "github": "https://github.com",
                    "spotify": "https://open.spotify.com",
                }
                return True, open_url(urls[site])
        if "rechner" in lower or "taschenrechner" in lower:
            result = open_app("calc" if platform.system() == "Windows" else "gnome-calculator")
            return True, result
        if "notepad" in lower or "editor" in lower or "texteditor" in lower:
            result = open_app("notepad" if platform.system() == "Windows" else "gedit")
            return True, result

    if "prozesse" in lower or "tasks" in lower or "was läuft" in lower:
        return True, list_processes()

    if lower.startswith("$ "):
        cmd = user_input[2:].strip()
        return True, run_command(cmd)

    return False, ""
