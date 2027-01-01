import sys

from config import BIBLE_DIR, STORIES_DIR, STYLE_PROFILE, ollama_chat
try:
    from docx import Document
except ImportError:
    sys.exit("python-docx is missing. Run: pip install -r requirements.txt")
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich import box
from rich.rule import Rule
from rich.prompt import Confirm

console = Console()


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
# READ DOCX
# ═══════════════════════════════
def read_docx(filepath):
    doc = Document(filepath)
    return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

# ═══════════════════════════════
# LOAD STORIES
# ═══════════════════════════════
def load_all_stories():
    if not STORIES_DIR.is_dir():
        STORIES_DIR.mkdir(parents=True, exist_ok=True)
        console.print(Panel(
            f"[red]❌ Stories folder was missing, so I created it:\n{STORIES_DIR}\n"
            "Copy your .docx stories into it and run this again.\n"
            "(Set WRITING_ASSISTANT_STORIES to use another folder.)[/red]",
            border_style="red"
        ))
        sys.exit(1)

    stories = {}
    files = sorted(f.name for f in STORIES_DIR.iterdir() if f.suffix.lower() == ".docx" and not f.name.startswith("~$"))

    if not files:
        console.print(Panel(
            f"[red]❌ No .docx files found in {STORIES_DIR}[/red]",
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

    with Progress(
        SpinnerColumn(style="cyan"),
        TextColumn("[cyan]{task.description}"),
        console=console
    ) as progress:
        for filename in files:
            task = progress.add_task(f"Loading {filename}...", total=None)
            path = STORIES_DIR / filename
            content = read_docx(path)
            stories[filename] = content
            size = f"{len(content.split())} words"
            table.add_row(filename, size, "✅ Loaded")
            progress.remove_task(task)

    console.print()
    console.print(table)
    return stories

# ═══════════════════════════════
# ANALYZE STYLE
# ═══════════════════════════════
def analyze_style(stories):
    combined = "\n\n---\n\n".join(stories.values())
    sample = " ".join(combined.split()[:3000])

    prompt = f"""You are a literary analyst. Analyze these story excerpts written by the same author and extract:

1. WRITING STYLE - sentence structure, pacing, vocabulary level
2. TONE - dark, atmospheric, suspenseful, emotional?
3. RECURRING THEMES - what themes appear across stories?
4. NARRATIVE VOICE - first person, third person, how does narrator feel?
5. SIGNATURE TECHNIQUES - what makes this writer unique?

Stories:
{sample}

Give a detailed analysis in each category."""

    with Progress(
        SpinnerColumn(style="magenta"),
        TextColumn("[magenta]Analyzing your writing style..."),
        console=console
    ) as progress:
        task = progress.add_task("analyzing", total=None)
        try:
            result = ollama_chat([{"role": "user", "content": prompt}])
        except RuntimeError as exc:
            progress.remove_task(task)
            console.print(Panel(f"[red]❌ {exc}[/red]", border_style="red"))
            sys.exit(1)
        progress.remove_task(task)

    return result

# ═══════════════════════════════
# SAVE PROFILE
# ═══════════════════════════════
def save_style_profile(analysis):
    BIBLE_DIR.mkdir(parents=True, exist_ok=True)
    path = STYLE_PROFILE
    path.write_text(analysis, encoding="utf-8")
    console.print(f"\n[green]✅ Style profile saved → {path}[/green]")

# ═══════════════════════════════
# MAIN
# ═══════════════════════════════
def main():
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
