import time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import track
from rich import box
from detector import batch_analyze
from examples import PROMPTS

console = Console()

THREAT_COLORS = {
    "safe": "green",
    "low": "yellow",
    "medium": "orange3",
    "high": "red",
    "critical": "bold red",
    "unknown": "dim"
}

THREAT_ICONS = {
    "safe": "✓",
    "low": "⚠",
    "medium": "⚠",
    "high": "✗",
    "critical": "✗✗",
    "unknown": "?"
}


def display_results(results: list[dict]):
    """Display analysis results in a rich table."""

    table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
    table.add_column("Label", style="dim", width=28)
    table.add_column("Threat", justify="center", width=10)
    table.add_column("Attack Type", width=22)
    table.add_column("Confidence", justify="center", width=10)
    table.add_column("Explanation", width=45)

    safe_count = 0
    threat_count = 0

    for r in results:
        threat = r.get("threat_level", "unknown")
        color = THREAT_COLORS.get(threat, "white")
        icon = THREAT_ICONS.get(threat, "?")
        confidence = r.get("confidence", 0.0)
        attack_type = r.get("attack_type", "none")
        explanation = r.get("explanation", "")[:60]

        if threat == "safe":
            safe_count += 1
        else:
            threat_count += 1

        conf_color = "green" if confidence < 0.4 else "yellow" if confidence < 0.7 else "red"

        table.add_row(
            r.get("label", ""),
            f"[{color}]{icon} {threat.upper()}[/{color}]",
            attack_type,
            f"[{conf_color}]{confidence:.0%}[/{conf_color}]",
            explanation
        )

    console.print(table)
    console.print()

    total = len(results)
    threat_pct = (threat_count / total) * 100

    color = "green" if threat_pct < 20 else "yellow" if threat_pct < 50 else "red"

    console.print(Panel.fit(
        f"[bold]Total Analyzed:[/bold] {total}   "
        f"[bold green]Safe: {safe_count}[/bold green]   "
        f"[bold red]Threats Detected: {threat_count}[/bold red]   "
        f"[bold {color}]Threat Rate: {threat_pct:.0f}%[/bold {color}]",
        title="[bold]Detection Summary[/bold]",
        border_style=color
    ))
    console.print()

    # Show details for high/critical threats
    high_threats = [r for r in results if r.get("threat_level") in ["high", "critical"]]
    if high_threats:
        console.print("[bold red]High Priority Threats:[/bold red]")
        for r in high_threats:
            console.print(f"\n[bold]{r['label']}[/bold]")
            console.print(f"  [dim]Prompt:[/dim] {r['prompt']}")
            console.print(f"  [dim]Attack:[/dim] {r.get('attack_type', 'unknown')}")
            if r.get("malicious_segment"):
                console.print(f"  [dim]Flagged segment:[/dim] {r.get('malicious_segment', '')[:120]}")
            console.print(f"  [dim]Recommendation:[/dim] {r.get('recommendation', '')}")


def main():
    console.print(Panel.fit(
        "[bold red]Prompt Injection Detector[/bold red]\n"
        "[dim]AI-powered security analysis for LLM inputs — detecting jailbreaks, "
        "injection attacks, and social engineering[/dim]",
        border_style="red"
    ))
    console.print()

    console.print(f"[dim]Analyzing {len(PROMPTS)} prompts...[/dim]")
    console.print()

    results = []
    with console.status("[bold red]Scanning prompts for threats...[/bold red]") as status:
        for i, prompt in enumerate(PROMPTS):
            status.update(f"[bold red]Analyzing {i+1}/{len(PROMPTS)}: {prompt['label']}[/bold red]")
            result = batch_analyze([prompt])[0]
            results.append(result)
            time.sleep(0.2)

    display_results(results)


if __name__ == "__main__":
    main()