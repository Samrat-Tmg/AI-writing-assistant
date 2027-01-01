from pathlib import Path

from config import OUTPUT_DIR, PRESET, STYLE_PROFILE, ensure_utf8_console, ollama_chat
from prompts import build_system_prompt

TASKS = {
    "1": "Expand plot into chapter",
    "2": "Expand scene skeleton",
    "3": "Polish rough paragraph",
    "4": "Build out a twist",
    "5": "Flesh out a character",
    "6": "Continue from last scene",
}


def load_style_profile():
    if not STYLE_PROFILE.exists():
        return None
    return STYLE_PROFILE.read_text(encoding="utf-8")


def unique_path(folder, filename):
    """Path for filename inside folder that does not clobber an existing file."""
    name = Path(filename).name
    if not Path(name).suffix:
        name += ".txt"
    candidate = Path(folder) / name
    counter = 2
    while candidate.exists():
        candidate = Path(folder) / f"{Path(name).stem}-{counter}{Path(name).suffix}"
        counter += 1
    return candidate


def save_output(content, filename, folder=None):
    folder = OUTPUT_DIR if folder is None else Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = unique_path(folder, filename)
    path.write_text(content, encoding="utf-8")
    print(f"\n✅ Saved to: {path}")
    return path


def generate(system_prompt, user_prompt):
    """Return the model's text. Raises RuntimeError if the local model can't be reached."""
    print("\n✍️  Writing...\n")
    return ollama_chat([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ])


def get_system_prompt(preset=None):
    """System prompt for the chosen preset, using the style profile if one exists."""
    return build_system_prompt(load_style_profile(), PRESET if preset is None else preset)


def build_user_prompt(choice, idea, extra=""):
    """Turn a menu choice and the author's input into the prompt sent to the model."""
    if choice == "1":
        genre = f"Genre: {extra}\n" if extra else ""
        return f"Expand this plot outline into a full opening chapter.\n{genre}\nPlot:\n{idea}"
    if choice == "2":
        return f"Expand this scene skeleton into full vivid prose:\n\n{idea}"
    if choice == "3":
        return f"Polish this rough paragraph in my writing style:\n\n{idea}"
    if choice == "4":
        return f"Build out this twist with full tension and atmosphere:\n\n{idea}"
    if choice == "5":
        return f"Flesh out this character with depth and complexity:\n\n{idea}"
    if choice == "6":
        return f"Continue this story naturally.\n\nLast scene:\n{idea}\n\nDirection:\n{extra}"
    raise ValueError(f"Unknown task: {choice}")


def menu():
    print("\n╔═══════════════════════════════════╗")
    print("║     AI WRITING ASSISTANT  🖊️       ║")
    print("╠═══════════════════════════════════╣")
    print("║  1. Expand plot into chapter      ║")
    print("║  2. Expand scene skeleton         ║")
    print("║  3. Polish rough paragraph        ║")
    print("║  4. Build out a twist             ║")
    print("║  5. Flesh out a character         ║")
    print("║  6. Continue from last scene      ║")
    print("║  7. Exit                          ║")
    print("╚═══════════════════════════════════╝")
    return input("\nChoose (1-7): ").strip()


def get_multiline_input(prompt):
    print(f"\n{prompt}")
    print("(Type your idea, press Enter twice when done)\n")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line == "" and lines and lines[-1] == "":
            break
        lines.append(line)
    return "\n".join(lines).strip()


def collect_input(choice):
    """Ask the author for whatever the chosen task needs; returns (idea, extra)."""
    if choice == "1":
        idea = get_multiline_input("Give me your plot outline or skeleton:")
        extra = input("Genre (optional, press Enter to skip): ").strip()
    elif choice == "2":
        idea, extra = get_multiline_input("Give me your scene skeleton:"), ""
    elif choice == "3":
        idea, extra = get_multiline_input("Paste your rough paragraph:"), ""
    elif choice == "4":
        idea, extra = get_multiline_input("Describe your twist idea:"), ""
    elif choice == "5":
        idea, extra = get_multiline_input("Give me your character notes:"), ""
    else:
        idea = get_multiline_input("Paste your last scene or where you left off:")
        extra = get_multiline_input("Where do you want it to go next?")
    return idea, extra


def main():
    ensure_utf8_console()
    print("\n📚 Loading your style profile...")
    try:
        system_prompt = get_system_prompt()
    except ValueError as exc:
        print(f"\n❌ {exc}")
        return
    if load_style_profile() is None:
        print(f"\n⚠️  No style profile found at {STYLE_PROFILE}.")
        print("Continuing without one. For output in your own voice, add your stories")
        print("to the stories folder and run: python story_memory.py")
    else:
        print("✅ Your writing style loaded!")
    print(f"Prompt preset: {PRESET}\n")

    while True:
        choice = menu()

        if choice == "7":
            print("\n👋 Happy writing!\n")
            break
        if choice not in TASKS:
            print("Invalid choice, try again.")
            continue

        idea, extra = collect_input(choice)
        if not idea:
            print("Nothing to work with, try again.")
            continue

        try:
            result = generate(system_prompt, build_user_prompt(choice, idea, extra))
        except RuntimeError as exc:
            print(f"\n❌ {exc}")
            continue

        print("\n═══════════════════════════════")
        print(result)
        print("═══════════════════════════════")

        save = input("\n💾 Save this output? (y/n): ").strip().lower()
        if save == "y":
            filename = input("Name this file (e.g. chapter1.txt): ").strip()
            if filename:
                save_output(result, filename)


if __name__ == "__main__":
    main()
