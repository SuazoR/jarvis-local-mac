"""Display con rich: panels oscuros para conversación."""

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def banner(jarvis_mode: bool = False) -> None:
    if jarvis_mode:
        title = Text("JARVIS MODE — permisos del sistema BYPASSED", style="bold red")
        border = "red"
        subtitle = "Claude puede ejecutar Bash/Edit/Write sin pedir confirmación"
    else:
        title = Text("JARVIS MVP — local voice assistant", style="bold cyan")
        border = "cyan"
        subtitle = "escribe 'salir' o Ctrl+C para terminar"
    console.print(
        Panel.fit(
            title,
            border_style=border,
            subtitle=subtitle,
            subtitle_align="right",
        )
    )


def print_user(text: str) -> None:
    console.print(Panel(text, title="[bold green]Tú[/]", border_style="green"))


def print_assistant(text: str) -> None:
    console.print(Panel(text, title="[bold cyan]Jarvis[/]", border_style="cyan"))


def print_error(text: str) -> None:
    console.print(Panel(text, title="[bold red]Error[/]", border_style="red"))


def print_system(text: str) -> None:
    console.print(f"[dim]{text}[/dim]")


def prompt_user() -> str:
    """Lee una línea del usuario. Handy escribirá aquí al dictar."""
    return console.input("\n[bold green]» [/]").strip()


def thinking_status():
    """Context manager: spinner mientras Claude procesa."""
    return console.status("[cyan]pensando...[/]", spinner="dots")
