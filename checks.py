"""Revision reports on your own text: overused words and likely passive voice. No LLM.

These are heuristics meant to point at places worth a look, not to rewrite anything.
"""
import re
import sys
from collections import Counter

from config import STORIES_DIR, ensure_utf8_console
from stories import StoryReadError, list_story_files, read_story

STOPWORDS = frozenset("""
a about after all also an and any are as at be because been before but by can could did do does
for from had has have he her him his how i if in into is it its just like me more my no not of on
one or our out she so some than that the their them then there they this to too up us was we were
what when which who will with would you your
""".split())

BE_FORMS = r"(?:am|is|are|was|were|be|been|being)"
# Past participle: regular -ed, plus a short list of common irregulars.
IRREGULAR_PARTICIPLES = (
    "born|bound|broken|brought|built|caught|chosen|done|driven|eaten|fallen|felt|found|forgotten|"
    "given|gone|grown|held|hidden|kept|known|laid|led|left|lost|made|met|paid|put|read|run|said|seen|"
    "sent|set|shown|shot|slain|spoken|stolen|taken|taught|thought|thrown|told|torn|won|woken|worn|written"
)
PASSIVE_RE = re.compile(
    rf"\b{BE_FORMS}\s+(?:\w+ly\s+)?((?:\w+ed)|(?:{IRREGULAR_PARTICIPLES}))\b",
    re.IGNORECASE,
)
# Words ending in -ed that are usually adjectives after "be", not passive voice.
NOT_PASSIVE = frozenset({"tired", "scared", "excited", "bored", "pleased", "worried", "relaxed",
                         "surprised", "confused", "afraid", "naked", "wicked", "sacred", "red", "need"})
SENTENCE_RE = re.compile(r"[^.!?\n]+[.!?]?")


def words_of(text):
    return re.findall(r"[a-z']+", text.lower().replace("\u2019", "'"))


def repeated_words(text, min_count=5, top=15):
    """Most frequent content words, as (word, count), most frequent first."""
    counts = Counter(w for w in words_of(text) if len(w) > 3 and w not in STOPWORDS)
    return [(w, c) for w, c in counts.most_common() if c >= min_count][:top]


def close_repeats(text, window=30):
    """Content words repeated within `window` words of themselves, as (word, position) pairs."""
    hits = []
    last_seen = {}
    for pos, word in enumerate(words_of(text)):
        if len(word) <= 3 or word in STOPWORDS:
            continue
        if word in last_seen and pos - last_seen[word] <= window:
            hits.append((word, pos))
        last_seen[word] = pos
    return hits


def passive_sentences(text):
    """Sentences that look passive, as (sentence, matched phrase). A heuristic: expect false hits."""
    found = []
    for match in SENTENCE_RE.finditer(text):
        sentence = match.group().strip()
        hit = PASSIVE_RE.search(sentence)
        if hit and hit.group(1).lower() not in NOT_PASSIVE:
            found.append((sentence, hit.group()))
    return found


def build_report(text):
    total = len(words_of(text))
    passives = passive_sentences(text)
    sentences = [m.group().strip() for m in SENTENCE_RE.finditer(text) if m.group().strip()]
    return {
        "words": total,
        "sentences": len(sentences),
        "repeated": repeated_words(text),
        "close_repeats": len(close_repeats(text)),
        "passive": passives,
        "passive_share": (len(passives) / len(sentences)) if sentences else 0.0,
    }


def format_report(report, max_passive=10):
    lines = [f"Words: {report['words']:,}   Sentences: {report['sentences']:,}", ""]
    lines.append("Most repeated words:")
    if report["repeated"]:
        lines += [f"  {word:<16} {count}" for word, count in report["repeated"]]
    else:
        lines.append("  (nothing stands out)")
    lines += ["", f"Same word twice within 30 words: {report['close_repeats']} times", ""]
    lines.append(f"Possible passive voice: {len(report['passive'])} sentences "
                 f"({report['passive_share']:.0%}) - a guide only, passive is sometimes right")
    for sentence, phrase in report["passive"][:max_passive]:
        lines.append(f"  - [{phrase}] {sentence[:140]}")
    extra = len(report["passive"]) - max_passive
    if extra > 0:
        lines.append(f"  ... and {extra} more")
    return "\n".join(lines)


def main():
    ensure_utf8_console()
    files = list_story_files(STORIES_DIR)
    if not files:
        print(f"No stories found in {STORIES_DIR}. Put .docx, .txt or .md files there first.")
        return 1
    print("Which story do you want to check?\n")
    for i, path in enumerate(files, 1):
        print(f"  {i}. {path.name}")
    choice = input("\nNumber: ").strip()
    if not choice.isdigit() or not 1 <= int(choice) <= len(files):
        print("Not a valid choice.")
        return 1
    try:
        text = read_story(files[int(choice) - 1])
    except StoryReadError as exc:
        print(f"Could not read that file: {exc}")
        return 1
    print("\n" + format_report(build_report(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
