import pytest

import stories
from stories import StoryReadError


def make_docx(path, paragraphs):
    docx = pytest.importorskip("docx")
    doc = docx.Document()
    for text in paragraphs:
        doc.add_paragraph(text)
    doc.save(str(path))


def test_read_txt_and_md_with_bom(tmp_path):
    (tmp_path / "a.txt").write_bytes("\ufeffHello world".encode("utf-8"))
    (tmp_path / "b.md").write_text("# Title\n\nBody", encoding="utf-8")
    assert stories.read_story(tmp_path / "a.txt") == "Hello world"
    assert "Body" in stories.read_story(tmp_path / "b.md")


def test_read_docx_skips_blank_paragraphs(tmp_path):
    make_docx(tmp_path / "s.docx", ["First.", "", "   ", "Second."])
    assert stories.read_story(tmp_path / "s.docx") == "First.\nSecond."


def test_corrupt_docx_raises_friendly_error(tmp_path):
    pytest.importorskip("docx")
    bad = tmp_path / "broken.docx"
    bad.write_text("this is not a zip file", encoding="utf-8")
    with pytest.raises(StoryReadError, match="broken.docx"):
        stories.read_docx(bad)


def test_unsupported_suffix(tmp_path):
    (tmp_path / "x.pdf").write_text("nope")
    with pytest.raises(StoryReadError):
        stories.read_story(tmp_path / "x.pdf")


def test_list_story_files_filters_and_sorts(tmp_path):
    for name in ["b.txt", "A.md", "c.docx", "~$lock.docx", ".hidden.txt", "notes.pdf"]:
        (tmp_path / name).write_text("x")
    (tmp_path / "sub.txt").mkdir()
    assert [p.name for p in stories.list_story_files(tmp_path)] == ["A.md", "b.txt", "c.docx"]
    assert stories.list_story_files(tmp_path / "missing") == []


def test_load_stories_reports_problems_instead_of_crashing(tmp_path):
    pytest.importorskip("docx")
    (tmp_path / "good.txt").write_text("some words here", encoding="utf-8")
    (tmp_path / "empty.txt").write_text("   ", encoding="utf-8")
    (tmp_path / "bad.docx").write_text("garbage", encoding="utf-8")
    loaded, problems = stories.load_stories(tmp_path)
    assert list(loaded) == ["good.txt"]
    assert sorted(name for name, _ in problems) == ["bad.docx", "empty.txt"]


def test_sample_draws_from_every_story():
    library = {
        "a.txt": " ".join(f"alpha{i}" for i in range(5000)),
        "b.txt": " ".join(f"bravo{i}" for i in range(5000)),
        "c.txt": " ".join(f"charlie{i}" for i in range(5000)),
    }
    sample = stories.sample_stories(library, total_words=900, chunks=3)
    assert "alpha" in sample and "bravo" in sample and "charlie" in sample
    # spread across each story, not just its opening pages
    assert "alpha0 " in sample and "alpha4999" in sample
    assert sample.count("[...]") == 6
    assert len(sample.split()) < 900 + 3 * 20  # budget respected (plus headers/markers)


def test_sample_keeps_short_stories_whole_and_handles_empty():
    assert stories.sample_stories({}) == ""
    sample = stories.sample_stories({"tiny.txt": "just a few words"})
    assert "just a few words" in sample and "[...]" not in sample


def test_sample_budget_has_a_floor_with_many_stories():
    library = {f"s{i}.txt": " ".join(["w"] * 1000) for i in range(100)}
    sample = stories.sample_stories(library, total_words=3000, min_per_story=150)
    assert all(f"### s{i}.txt" in sample for i in range(100))


def test_folder_summary(tmp_path):
    (tmp_path / "one.txt").write_text("a b c", encoding="utf-8")
    (tmp_path / "two.md").write_text("d e", encoding="utf-8")
    rows = stories.folder_summary(tmp_path)
    assert [(name, words) for name, words, _ in rows] == [("one.txt", 3), ("two.md", 2)]
    assert stories.folder_summary(tmp_path / "nope") == []
