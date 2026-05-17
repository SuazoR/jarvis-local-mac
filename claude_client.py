"""Wrapper para invocar `claude -p` en modo no-interactivo."""

import subprocess

SYSTEM_PROMPT = """Eres Jarvis, un asistente de voz local en español.
Reglas estrictas porque tu respuesta se lee en voz alta con un TTS:
- Responde en 1-3 frases salvo que se te pida explícitamente más detalle.
- Conversacional, natural, como hablando en voz alta.
- NUNCA uses markdown, emojis, bloques de código ni listas con guiones.
- Si necesitas enumerar, hazlo en prosa ("primero..., luego..., y por último...").
- Habla siempre en español a menos que el usuario use otro idioma."""

JARVIS_MODE_ADDENDUM = """

MODO JARVIS activo: tienes acceso completo al sistema vía Bash, Read, Edit, Write,
WebFetch, etc. Cuando el usuario pida algo accionable (abrir una app, mover/buscar
archivos, consultar la web, ejecutar un comando), HAZLO en vez de solo describir
cómo hacerlo. Al terminar, confirma en una frase breve qué hiciste."""

# Claude CLI exige --session-id solo para crear una sesión nueva; los turnos
# siguientes deben usar --resume <id>. Guardamos qué sesiones ya inicializamos.
_initialized_sessions: set[str] = set()


class ClaudeError(Exception):
    """Errores invocando claude (timeout, binario ausente, exit code != 0)."""


def ask_claude(
    prompt: str,
    session_id: str,
    jarvis_mode: bool = False,
    timeout: int = 120,
) -> str:
    """Envía `prompt` a Claude Code y devuelve la respuesta como texto plano.

    `session_id` debe ser un UUID válido. En la primera llamada se usa
    --session-id para crear la sesión; en las siguientes --resume para
    continuarla.

    Si `jarvis_mode=True`, añade --dangerously-skip-permissions para que Claude
    pueda usar Bash/Edit/Write sin pedir confirmación. Solo con cosas tuyas.
    """
    if session_id in _initialized_sessions:
        session_args = ["--resume", session_id]
    else:
        session_args = ["--session-id", session_id]

    system_prompt = SYSTEM_PROMPT + (JARVIS_MODE_ADDENDUM if jarvis_mode else "")
    danger_args = ["--dangerously-skip-permissions"] if jarvis_mode else []

    cmd = [
        "claude",
        "-p",
        *session_args,
        *danger_args,
        "--output-format", "text",
        "--append-system-prompt", system_prompt,
        prompt,
    ]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as e:
        raise ClaudeError(
            "No se encontró el binario `claude`. Instala Claude Code: "
            "https://docs.claude.com/claude-code"
        ) from e
    except subprocess.TimeoutExpired as e:
        raise ClaudeError(f"Claude tardó más de {timeout}s en responder.") from e

    if result.returncode != 0:
        raise ClaudeError(
            f"Claude salió con código {result.returncode}: {result.stderr.strip()}"
        )

    _initialized_sessions.add(session_id)
    return result.stdout.strip()
