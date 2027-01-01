"""Reading stories from disk and sampling them for style analysis. No LLM, no UI."""
from pathlib import Path

SUPPORTED_SUFFIXES = (".docx", ".txt", ".md")


class StoryReadError(Exception):
    """A story file could not be read (corrupt, unreadable, or unsupported)."""


def read_docx(filepath):
    try:
        from docx import Document
    except ImportError as exc:
        raise StoryReadError("python-docx is missing. Run: pip install -r requirements.txt") from exc
    try:
        doc = Document(str(filepath))
    except Exception as exc:
        raise StoryReadError(f"{Path(filepath).name} is not a readable .docx file ({exc})") from exc
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def read_text(filepath):
    try:
        return Path(filepath).read_text(encoding="utf-8-sig", errors="replace")
    except OSError as exc:
        raise StoryReadError(f"Could not read {Path(filepath).name} ({exc})") from exc


def read_story(filepath):
    suffix = Path(filepath).suffix.lower()
    if suffix == ".docx":
        return read_docx(filepath)
    if suffix in (".txt", ".md"):
        return read_text(filepath)
    raise StoryReadError(f"Unsupported file type: {Path(filepath).name}")


def list_story_files(folder):
    """Supported story files in folder, sorted by name; skips Word lock files and dotfiles."""
    folder = Path(folder)
    if not folder.is_dir():
        return []
    return sorted(
        (p for p in folder.iterdir()
         if p.is_file()
         and p.suffix.lower() in SUPPORTED_SUFFIXES
         and not p.name.startswith(("~$", "."))),
        key=lambda p: p.name.lower(),
    )


def load_stories(folder):
    """Return (stories, problems): {filename: text} and [(filename, message)] for unreadable files."""
    stories, problems = {}, []
    for path in list_story_files(folder):
        try:
            text = read_story(path)
        except StoryReadError as exc:
            problems.append((path.name, str(exc)))
            continue
        if text.strip():
            stories[path.name] = text
        else:
            problems.append((path.name, "file is empty"))
    return stories, problems


def word_count(text):
    return len(text.split())


def sample_stories(stories, total_words=3000, min_per_story=150, chunks=3):
    """Build one analysis sample that draws evenly from every story.

    Each story gets an equal share of the word budget (at least min_per_story),
    taken as several chunks spread across the story (start, middle, end) so the
    sample is not just the opening pages of the first stories alphabetically.
    """
    if not stories:
        return ""
    budget = max(min_per_story, total_words // len(stories))
    parts = []
    for name in sorted(stories):
        words = stories[name].split()
        if len(words) <= budget:
            excerpt = " ".join(words)
        else:
            size = max(1, budget // chunks)
            last_start = len(words) - size
            starts = [round(last_start * i / (chunks - 1)) for i in range(chunks)] if chunks > 1 else [0]
            excerpt = " [...] ".join(" ".join(words[s:s + size]) for s in starts)
        parts.append(f"### {name}\n{excerpt}")
    return "\n\n---\n\n".join(parts)


def folder_summary(folder):
    """[(filename, words, modified_timestamp)] for every readable story file in folder."""
    rows = []
    for path in list_story_files(folder):
        try:
            words = word_count(read_story(path))
        except StoryReadError:
            continue
        rows.append((path.name, words, path.stat().st_mtime))
    return rows
