"""System prompts for the writing assistant, built from a preset.

A preset is just a block of rules. Two ship with the app:

  general  genre-neutral: follow whatever voice the style profile describes
  horror   first-person present tense, psychological-horror atmosphere

Add your own by putting a plain text file in <data>/prompts/<name>.txt with one
rule per line. A file with the same name as a built-in preset replaces it.
Choose a preset with WRITING_ASSISTANT_PRESET.
"""
from config import PROMPTS_DIR

BUILTIN_PRESETS = {
    "general": """\
- Match the voice, tense and point of view described in the style profile
- Expand the author's skeleton into full prose; do not summarise it
- Never add plot points, characters or twists the author did not give you
- Avoid generic, cliched or obviously AI-sounding phrasing
- If something is unclear, keep it open rather than inventing an answer
- Their vision, your execution""",
    "horror": """\
- Always match the author's first person present tense style
- Keep their psychological horror atmosphere
- Expand their skeleton into rich full prose
- Never add ideas they didn't give you
- Never sound generic or AI-like
- Their vision, your execution""",
}


def available_presets(prompts_dir=None):
    """Map of preset name -> rules text (built-ins plus any custom files)."""
    prompts_dir = PROMPTS_DIR if prompts_dir is None else prompts_dir
    presets = dict(BUILTIN_PRESETS)
    if prompts_dir.is_dir():
        for path in sorted(prompts_dir.glob("*.txt")):
            text = path.read_text(encoding="utf-8", errors="replace").strip()
            if text:
                presets[path.stem] = text
    return presets


def build_system_prompt(style=None, preset="general", prompts_dir=None):
    """Return the system prompt. Raises ValueError for an unknown preset."""
    presets = available_presets(prompts_dir)
    if preset not in presets:
        raise ValueError(f"Unknown preset '{preset}'. Available: {', '.join(sorted(presets))}")

    parts = ["You are a writing assistant for one specific author."]
    if style:
        parts.append(f"AUTHOR'S STYLE PROFILE:\n{style}")
    parts.append(
        "Your job is to take the author's raw ideas (plot skeletons, rough paragraphs, "
        "twist ideas, character notes) and turn them into prose in this author's voice."
    )
    parts.append(f"Rules:\n{presets[preset]}")
    return "\n\n".join(parts)
