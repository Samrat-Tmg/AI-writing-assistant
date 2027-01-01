"""Folder statistics and guarded deletion for the Clean storage menu. No UI."""
import shutil
from pathlib import Path


class StorageError(Exception):
    """Refused to delete a folder."""


def folder_stats(path):
    """Return (file_count, total_bytes) for a folder; (0, 0) if it does not exist."""
    path = Path(path)
    if not path.is_dir():
        return 0, 0
    count = size = 0
    for item in path.rglob("*"):
        if item.is_file():
            count += 1
            size += item.stat().st_size
    return count, size


def clean_folder(path, typed_name, data_dir, protected=()):
    """Delete everything inside `path`, keeping the folder itself.

    Requires the user to have typed the folder's exact name, and refuses anything
    that is not strictly inside data_dir or that overlaps a protected folder
    (for example the stories folder).
    """
    path = Path(path).resolve()
    data_dir = Path(data_dir).resolve()

    if path == data_dir or data_dir not in path.parents:
        raise StorageError(f"Refusing to clean {path}: it is not a subfolder of {data_dir}.")
    for keep in protected:
        keep = Path(keep).resolve()
        if keep == path or keep in path.parents or path in keep.parents:
            raise StorageError(f"Refusing to clean {path}: it contains or is protected folder {keep}.")
    if typed_name != path.name:
        raise StorageError(f"Confirmation did not match. Type exactly: {path.name}")

    if path.is_dir():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)
