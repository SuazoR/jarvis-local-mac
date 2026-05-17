# Jarvis MVP

Asistente de voz local en macOS: Handy transcribe, Claude Code piensa, `say` habla.

## Requisitos

- macOS (Apple Silicon o Intel)
- Python 3.11+
- Claude Code CLI instalado y autenticado (`claude --version`)
- Handy.app configurado para dictado al cursor
- Voz "Jorge" descargada en Ajustes → Accesibilidad → Contenido hablado → Voz del sistema → Gestionar voces → Español (España) → Jorge

## Instalación

```bash
cd ~/jarvis-mvp
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

Modo seguro (Claude solo responde, no actúa):

```bash
source .venv/bin/activate
python jarvis.py
```

**Modo Jarvis** (Claude puede ejecutar Bash, Edit, Write, WebFetch sin pedir permiso):

```bash
python jarvis.py --jarvis
```

Equivale a lanzar `claude` con `--dangerously-skip-permissions`. Úsalo solo
para tareas tuyas; el banner se pone en rojo como recordatorio.

Para tareas largas que usen muchas herramientas, sube el timeout:

```bash
python jarvis.py --jarvis --timeout 300
```

Activa Handy, pon el cursor en el prompt `»`, dicta, presiona Enter.

Para terminar: escribe `salir` o pulsa `Ctrl+C`.

## Arquitectura

```
Micrófono → Handy → input() en TUI →
  claude -p --session-id <uuid> →
  rich muestra respuesta + say -v Jorge la lee
```

- `jarvis.py` — loop principal
- `claude_client.py` — wrapper de `subprocess.run` para `claude -p`
- `tts.py` — wrapper de `subprocess.Popen` para `say`
- `ui.py` — display con rich
