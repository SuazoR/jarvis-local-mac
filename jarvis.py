"""Loop principal de Jarvis MVP."""

import argparse
import sys
import uuid

from claude_client import ClaudeError, ask_claude
from tts import speak, stop
from ui import (
    banner,
    print_assistant,
    print_error,
    print_system,
    print_user,
    prompt_user,
    thinking_status,
)

EXIT_WORDS = {"salir", "exit", "quit", "adios", "adiós"}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Jarvis MVP — asistente de voz local.")
    p.add_argument(
        "--jarvis",
        action="store_true",
        help="Modo Jarvis: arranca Claude con --dangerously-skip-permissions "
        "para que pueda usar Bash/Edit/Write sin pedir confirmación.",
    )
    p.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Segundos máximos para esperar a Claude (default: 120, "
        "súbelo en modo Jarvis si usa muchas herramientas).",
    )
    return p.parse_args()


def main() -> int:
    args = parse_args()
    banner(jarvis_mode=args.jarvis)
    session_id = str(uuid.uuid4())
    print_system(f"sesión: {session_id}")

    current_speech = None

    while True:
        try:
            user_text = prompt_user()
        except (KeyboardInterrupt, EOFError):
            print_system("\nhasta luego.")
            stop(current_speech)
            return 0

        if not user_text:
            continue

        stop(current_speech)

        if user_text.lower() in EXIT_WORDS:
            print_system("hasta luego.")
            return 0

        print_user(user_text)

        try:
            with thinking_status():
                response = ask_claude(
                    user_text,
                    session_id=session_id,
                    jarvis_mode=args.jarvis,
                    timeout=args.timeout,
                )
        except ClaudeError as e:
            print_error(str(e))
            continue

        if not response:
            print_error("Claude devolvió respuesta vacía.")
            continue

        print_assistant(response)
        current_speech = speak(response)


if __name__ == "__main__":
    sys.exit(main())
