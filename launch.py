import os
import subprocess
import sys
from datetime import datetime

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from config import (BIBLE_DIR, DATA_DIR, MODEL, OUTPUT_DIR, PRESET, REPO_DIR, STORIES_DIR,
                    ensure_utf8_console)
from storage import StorageError, clean_folder, folder_stats
from stories import folder_summary

console = Console()


def wait_for_enter():
    input("\n[Press Enter to go back]")


# ═══════════════════════════════
# HEADER
# ═══════════════════════════════
def show_header():
    console.clear()
    now = datetime.now().strftime("%B %d, %Y — %H:%M")
    console.print(Panel.fit(
        "[bold magenta]AI WRITING ASSISTANT[/bold magenta] [white]🖊️[/white]\n"
        f"[dim]Data folder: {DATA_DIR}[/dim]\n"
        f"[dim]Model: {MODEL} · Prompt preset: {PRESET}[/dim]\n"
        f"[dim]{now}[/dim]",
        border_style="magenta",
        padding=(1, 4)
    ))


# ═══════════════════════════════
# STATS
# ═══════════════════════════════
def build_table(title, color, rows):
    table = Table(title=title, box=box.ROUNDED, border_style=color, header_style=f"bold {color}")
    table.add_column("File", style="white")
    table.add_column("Words", style="green")
    table.add_column("Modified", style="dim")
    for name, words, modified in rows:
        table.add_row(name, f"{words:,}", datetime.fromtimestamp(modified).strftime("%Y-%m-%d"))
    if not rows:
        table.add_row("[dim]Nothing here yet[/dim]", "—", "—")
    return table


def show_stats():
    console.clear()
    console.print(Panel.fit(
        "[bold magenta]📊 YOUR WRITING STATS[/bold magenta]",
        border_style="magenta",
        padding=(1, 4)
    ))

    story_rows = folder_summary(STORIES_DIR)
    output_rows = folder_summary(OUTPUT_DIR)

    console.print()
    console.print(build_table(f"📚 Your stories ({STORIES_DIR})", "cyan", story_rows))
    console.print()
    console.print(build_table(f"✍️  Saved assistant output ({OUTPUT_DIR})", "green", output_rows))

    console.print()
    console.print(Panel(
        f"[bold cyan]Words in your stories:[/bold cyan] [bold white]{sum(r[1] for r in story_rows):,}[/bold white]\n"
        f"[bold cyan]Stories:[/bold cyan] [bold white]{len(story_rows)}[/bold white]\n"
        f"[bold cyan]Saved output files:[/bold cyan] [bold white]{len(output_rows)}[/bold white]",
        title="[bold magenta]Summary[/bold magenta]",
        border_style="magenta",
        padding=(1, 2)
    ))
    wait_for_enter()


# ═══════════════════════════════
# RUN TOOL
# ═══════════════════════════════
def run_tool(script):
    path = REPO_DIR / script
    if not path.exists():
        console.print(f"\n[red]❌ Tool not found: {path}[/red]")
        wait_for_enter()
        return
    env = dict(os.environ, PYTHONUTF8="1")
    subprocess.run([sys.executable, str(path)], env=env)


def run_doctor():
    console.clear()
    run_tool("doctor.py")
    wait_for_enter()


# ═══════════════════════════════
# CLEAN STORAGE
# ═══════════════════════════════
def clean_storage():
    console.clear()
    console.print(Panel.fit(
        "[bold red]🗑️  STORAGE MANAGER[/bold red]\n"
        "[dim]Clean up generated files. Your own stories are never touched.[/dim]",
        border_style="red",
        padding=(1, 4)
    ))

    dirs = {
        "1": ("Saved assistant output", OUTPUT_DIR),
        "2": ("Style profile and story bible", BIBLE_DIR),
    }

    table = Table(box=box.ROUNDED, border_style="red", header_style="bold red")
    table.add_column("Option", style="cyan", width=8)
    table.add_column("Folder", style="white")
    table.add_column("Files", style="dim")
    table.add_column("Size", style="dim")
    for key, (name, path) in dirs.items():
        count, size = folder_stats(path)
        table.add_row(key, f"{name}\n[dim]{path}[/dim]", str(count), f"{size // 1024} KB")

    console.print()
    console.print(table)
    console.print("\n  [dim]3[/dim] → Back to main menu")

    choice = Prompt.ask("\n[bold red]Choose[/bold red]", choices=["1", "2", "3"])
    if choice == "3":
        return

    name, path = dirs[choice]
    console.print(f"\n[red]⚠️  This permanently deletes everything in {path}[/red]")
    typed = console.input(f"Type the folder name [bold]{path.name}[/bold] to confirm (anything else cancels): ").strip()
    try:
        clean_folder(path, typed, DATA_DIR, protected=[STORIES_DIR])
    except StorageError as exc:
        console.print(f"\n[yellow]Cancelled: {exc}[/yellow]")
    else:
        console.print(f"\n[green]✅ {name} cleaned![/green]")
    wait_for_enter()


# ═══════════════════════════════
# MAIN MENU
# ═══════════════════════════════
def main():
    ensure_utf8_console()
    while True:
        show_header()

        console.print(Panel(
            "[bold cyan]1[/bold cyan]  ✍️   Write          → draft with your assistant\n"
            "[bold green]2[/bold green]  🔍  Analyze        → update your style profile\n"
            "[bold magenta]3[/bold magenta]  📊  Stats          → your writing progress\n"
            "[bold blue]4[/bold blue]  🧐  Check a story   → repeated words and passive voice\n"
            "[bold yellow]5[/bold yellow]  🩺  Doctor         → check that everything is set up\n"
            "[bold red]6[/bold red]  🗑️   Clean storage  → manage generated files\n"
            "[bold dim]7[/bold dim]  🚪  Exit",
            title="[bold magenta]What do you want to do?[/bold magenta]",
            border_style="magenta",
            padding=(1, 2)
        ))

        choice = Prompt.ask("[bold magenta]Choose[/bold magenta]", choices=["1", "2", "3", "4", "5", "6", "7"])

        if choice == "1":
            run_tool("writer.py")
        elif choice == "2":
            run_tool("story_memory.py")
            wait_for_enter()
        elif choice == "3":
            show_stats()
        elif choice == "4":
            console.clear()
            run_tool("checks.py")
            wait_for_enter()
        elif choice == "5":
            run_doctor()
        elif choice == "6":
            clean_storage()
        elif choice == "7":
            console.print(Panel(
                "[bold magenta]Happy writing! 🖊️[/bold magenta]\n"
                "[dim]Your stories are safe on your computer.[/dim]",
                border_style="magenta",
                padding=(1, 2)
            ))
            break


if __name__ == "__main__":
    main()
