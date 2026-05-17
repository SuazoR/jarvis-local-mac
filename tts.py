"""Wrapper para `say` de macOS con voz Jorge en español."""

import re
import subprocess
from typing import Optional

VOICE = "Jorge"
RATE_WPM = 165


def _clean_for_tts(text: str) -> str:
    """Quita markdown y caracteres que suenan raros al leerse."""
    text = re.sub(r"```[^`]*```", "", text, flags=re.DOTALL)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"#+\s*", "", text)
    return text.strip()


def speak(text: str) -> Optional[subprocess.Popen]:
    """Lee `text` en voz alta de forma no bloqueante. Devuelve el Popen
    por si se quiere interrumpir con .terminate()."""
    cleaned = _clean_for_tts(text)
    if not cleaned:
        return None
    try:
        return subprocess.Popen(
            ["say", "-v", VOICE, "-r", str(RATE_WPM), cleaned]
        )
    except FileNotFoundError:
        return None


def stop(process: Optional[subprocess.Popen]) -> None:
    """Detiene la lectura si está en curso."""
    if process and process.poll() is None:
        process.terminate()
