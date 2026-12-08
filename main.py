from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from agent.core import UniversalAgent
import config

console = Console()

def main():
    console.print(Panel.fit(
        "[bold cyan]Universal AI Agent[/bold cyan]\n"
        f"Provider: [green]{config.DEFAULT_PROVIDER}[/green]\n"
        "Chiqish uchun: exit / quit / chiq",
        title="AI Agent"
    ))

    agent = UniversalAgent()

    while True:
        try:
            user_input = console.input("\n[bold yellow]Siz:[/bold yellow] ").strip()
            if user_input.lower() in ["exit", "quit", "chiq", "q"]:
                console.print("[bold red]Xayr![/bold red]")
                break
            if not user_input:
                continue

            with console.status("[bold green]O‘ylayapman...[/bold green]"):
                answer = agent.run(user_input)

            console.print(Panel(Markdown(answer), title="[bold green]Agent[/bold green]", border_style="green"))
        except KeyboardInterrupt:
            console.print("\n[bold red]To‘xtatildi[/bold red]")
            break
        except Exception as e:
            console.print(f"[bold red]Xato:[/bold red] {e}")

if __name__ == "__main__":
    main()
