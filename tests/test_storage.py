import pytest

from storage import StorageError, clean_folder, folder_stats


def fill(folder, names):
    folder.mkdir(parents=True, exist_ok=True)
    for name in names:
        (folder / name).write_text("12345", encoding="utf-8")


def test_folder_stats(tmp_path):
    fill(tmp_path / "out", ["a.txt", "b.txt"])
    fill(tmp_path / "out" / "deep", ["c.txt"])
    assert folder_stats(tmp_path / "out") == (3, 15)
    assert folder_stats(tmp_path / "missing") == (0, 0)


def test_clean_requires_exact_folder_name(tmp_path):
    out = tmp_path / "output"
    fill(out, ["a.txt"])
    for typed in ["", "y", "yes", "Output", "out"]:
        with pytest.raises(StorageError):
            clean_folder(out, typed, tmp_path)
    assert (out / "a.txt").exists()


def test_clean_with_correct_name_empties_but_keeps_folder(tmp_path):
    out = tmp_path / "output"
    fill(out / "sub", ["a.txt"])
    clean_folder(out, "output", tmp_path)
    assert out.is_dir() and list(out.iterdir()) == []


def test_clean_creates_missing_folder(tmp_path):
    clean_folder(tmp_path / "output", "output", tmp_path)
    assert (tmp_path / "output").is_dir()


def test_clean_refuses_paths_outside_data_dir(tmp_path):
    data = tmp_path / "data"
    elsewhere = tmp_path / "elsewhere"
    fill(elsewhere, ["precious.txt"])
    data.mkdir()
    with pytest.raises(StorageError):
        clean_folder(elsewhere, "elsewhere", data)
    with pytest.raises(StorageError):
        clean_folder(data, "data", data)
    assert (elsewhere / "precious.txt").exists()


def test_clean_refuses_protected_folders(tmp_path):
    stories = tmp_path / "output" / "stories"
    fill(stories, ["mine.txt"])
    with pytest.raises(StorageError):
        clean_folder(tmp_path / "output", "output", tmp_path, protected=[stories])
    with pytest.raises(StorageError):
        clean_folder(stories, "stories", tmp_path, protected=[stories])
    assert (stories / "mine.txt").exists()
