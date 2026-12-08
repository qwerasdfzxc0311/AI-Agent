from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from agent.core import UniversalAgent
import config

console = Console()

def main():
    console.print(Panel.fit(
        "[bold cyan]Universal AI Agent v3[/bold cyan]\n"
        f"Model: [green]{config.OLLAMA_MODEL}[/green] (local)\n"
        "Mustaqil ishlaydi • Kod yozadi • Loyiha yasaydi\n"
        "Chiqish: [bold]exit[/bold] / [bold]quit[/bold] / [bold]chiq[/bold]",
        title="AI Agent",
        border_style="cyan"
    ))

    agent = UniversalAgent()

    while True:
        try:
            user_input = console.input("\n[bold yellow]Siz:[/bold yellow] ").strip()
            if user_input.lower() in ["exit", "quit", "chiq", "q"]:
                console.print("[bold red]Xayr! Yana keling.[/bold red]")
                break
            if not user_input:
                continue

            with console.status("[bold green]O‘ylayapman va ishlayapman...[/bold green]", spinner="dots"):
                answer = agent.run(user_input)

            console.print(Panel(
                Markdown(answer),
                title="[bold green]Agent[/bold green]",
                border_style="green",
                padding=(1, 2)
            ))
        except KeyboardInterrupt:
            console.print("\n[bold red]To‘xtatildi.[/bold red]")
            break
        except Exception as e:
            console.print(f"[bold red]Xato:[/bold red] {e}")

if __name__ == "__main__":
    main()
