from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

import config
from agent.core import UniversalAgent
from agent.tools import ToolRegistry

console = Console()


def main():
    console.print(
        Panel.fit(
            "[bold cyan]Universal AI Agent v4[/bold cyan]\n"
            f"Model: [green]{config.OLLAMA_MODEL}[/green]\n"
            "/help  /tools  /knowledge    chiqish: exit",
            title="AI Agent",
            border_style="cyan",
        )
    )
    agent = UniversalAgent()
    tools = ToolRegistry()

    while True:
        try:
            user_input = console.input("\n[bold yellow]Siz:[/bold yellow] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\nTo'xtatildi")
            break
        if not user_input:
            continue
        low = user_input.lower()
        if low in {"exit", "quit", "chiq", "q"}:
            break
        if low == "/help":
            console.print("Savol yozing. Agent o'zi kod, fayl va qidiruv qiladi.")
            continue
        if low == "/tools":
            console.print(tools.get_tools_description())
            continue
        if low == "/knowledge":
            console.print(tools.get_knowledge()[:2000])
            continue
        try:
            with console.status("[green]Ishlayapman...[/green]", spinner="dots"):
                answer = agent.run(user_input)
            console.print(Panel(Markdown(answer), title="Agent", border_style="green"))
        except Exception as e:
            console.print("[red]Xato:[/red] " + str(e))


if __name__ == "__main__":
    main()
