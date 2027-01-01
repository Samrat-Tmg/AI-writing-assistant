import sys

from config import BIBLE_DIR, STORIES_DIR, STYLE_PROFILE, ensure_utf8_console, ollama_chat
from stories import SUPPORTED_SUFFIXES, load_stories, sample_stories, word_count
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich import box
from rich.prompt import Confirm

console = Console()

SAMPLE_WORDS = 3000

ANALYSIS_PROMPT = """You are a literary analyst. Analyze these story excerpts written by the same author and extract:

1. WRITING STYLE - sentence structure, pacing, vocabulary level
2. TONE - the mood and atmosphere of the writing
3. RECURRING THEMES - what themes appear across stories?
4. NARRATIVE VOICE - person and tense, and how the narrator feels
5. SIGNATURE TECHNIQUES - what makes this writer unique?

The excerpts come from {count} different stories, sampled evenly across each one.

Stories:
{sample}

Give a detailed analysis in each category."""


# ═══════════════════════════════
# HEADER
# ═══════════════════════════════
def show_header():
    console.clear()
    console.print(Panel.fit(
        "[bold magenta]STYLE ANALYZER 🔍[/bold magenta]\n"
        "[dim]Reads your stories · Learns your voice[/dim]\n"
        "[dim]Private · Never leaves your computer[/dim]",
        border_style="magenta",
        padding=(1, 4)
    ))


# ═══════════════════════════════
# LOAD STORIES
# ═══════════════════════════════
def load_all_stories():
    formats = ", ".join(SUPPORTED_SUFFIXES)
    if not STORIES_DIR.is_dir():
        STORIES_DIR.mkdir(parents=True, exist_ok=True)
        console.print(Panel(
            f"[red]❌ Stories folder was missing, so I created it:\n{STORIES_DIR}\n"
            f"Copy your stories ({formats}) into it and run this again.\n"
            "(Set WRITING_ASSISTANT_STORIES to use another folder.)[/red]",
            border_style="red"
        ))
        sys.exit(1)

    stories, problems = load_stories(STORIES_DIR)

    for name, message in problems:
        console.print(f"[yellow]⚠️  Skipped {name}: {message}[/yellow]")

    if not stories:
        console.print(Panel(
            f"[red]❌ No readable stories ({formats}) found in {STORIES_DIR}[/red]",
            border_style="red"
        ))
        sys.exit(1)

    table = Table(
        title="📚 Your Stories",
        box=box.ROUNDED,
        border_style="cyan",
        header_style="bold cyan"
    )
    table.add_column("File", style="white")
    table.add_column("Size", style="dim")
    table.add_column("Status", style="green")
    for name, text in stories.items():
        table.add_row(name, f"{word_count(text):,} words", "✅ Loaded")

    console.print()
    console.print(table)
    return stories


# ═══════════════════════════════
# ANALYZE STYLE
# ═══════════════════════════════
def analyze_style(stories):
    sample = sample_stories(stories, total_words=SAMPLE_WORDS)
    prompt = ANALYSIS_PROMPT.format(count=len(stories), sample=sample)

    with Progress(
        SpinnerColumn(style="magenta"),
        TextColumn("[magenta]Analyzing your writing style..."),
        console=console
    ) as progress:
        progress.add_task("analyzing", total=None)
        try:
            return ollama_chat([{"role": "user", "content": prompt}])
        except RuntimeError as exc:
            progress.stop()
            console.print(Panel(f"[red]❌ {exc}[/red]", border_style="red"))
            sys.exit(1)


# ═══════════════════════════════
# SAVE PROFILE
# ═══════════════════════════════
def save_style_profile(analysis):
    BIBLE_DIR.mkdir(parents=True, exist_ok=True)
    STYLE_PROFILE.write_text(analysis, encoding="utf-8")
    console.print(f"\n[green]✅ Style profile saved → {STYLE_PROFILE}[/green]")


# ═══════════════════════════════
# MAIN
# ═══════════════════════════════
def main():
    ensure_utf8_console()
    show_header()

    console.print(f"\n[dim]Loading your stories from {STORIES_DIR}...[/dim]\n")
    stories = load_all_stories()

    console.print(f"\n[bold cyan]Found {len(stories)} stories — analyzing your style...[/bold cyan]\n")

    analysis = analyze_style(stories)

    console.print()
    console.print(Panel(
        analysis,
        title="[bold magenta]✨ Your Writing Style Profile[/bold magenta]",
        border_style="magenta",
        padding=(1, 2)
    ))

    console.print()
    if Confirm.ask("[cyan]Save this style profile?[/cyan]"):
        save_style_profile(analysis)
        console.print()
        console.print(Panel(
            "[bold green]✅ Style profile saved![/bold green]\n"
            "[dim]writer.py will use this automatically.[/dim]\n"
            "[dim]Run this again whenever you add new stories.[/dim]",
            border_style="green",
            padding=(1, 2)
        ))
    else:
        console.print("\n[dim]Profile not saved.[/dim]")


if __name__ == "__main__":
    main()
