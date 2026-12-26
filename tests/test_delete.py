"""Tests for the delete integration. All files live in pytest's tmp_path."""

import os
import time

import pytest
from homeassistant.setup import async_setup_component

MB = 1024 * 1024
DAY = 86400


def make(path, age=0, size=1):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x" * size)
    stamp = time.time() - age
    os.utime(path, (stamp, stamp))
    return path


@pytest.fixture
async def run(hass):
    assert await async_setup_component(hass, "delete", {"delete": {}})

    async def _run(service, **data):
        await hass.services.async_call(
            "delete", service, data, blocking=True
        )

    return _run


async def test_delete_file(run, tmp_path):
    file = make(tmp_path / "a.jpg")
    await run("file", file=str(file))
    assert not file.exists()


async def test_only_old_files_are_deleted(run, tmp_path):
    old = make(tmp_path / "old.jpg", 2 * DAY)
    new = make(tmp_path / "new.jpg")
    await run("files_in_folder", folder=str(tmp_path))
    assert not old.exists()
    assert new.exists()


async def test_subfolders_untouched_by_default(run, tmp_path):
    nested = make(tmp_path / "sub" / "old.jpg", 2 * DAY)
    await run("files_in_folder", folder=str(tmp_path))
    assert nested.exists()


async def test_scan_and_remove_subfolders(run, tmp_path):
    make(tmp_path / "a" / "b" / "old.jpg", 2 * DAY)
    await run(
        "files_in_folder",
        folder=str(tmp_path),
        scan_subfolders=True,
        remove_subfolders=True,
    )
    assert tmp_path.exists()
    assert not (tmp_path / "a").exists()


@pytest.mark.parametrize("as_list", [True, False])
async def test_filters(run, tmp_path, as_list):
    def value(text):
        return [text] if as_list else text

    jpg = make(tmp_path / "a.jpg", 2 * DAY)
    keep = make(tmp_path / "keep.jpg", 2 * DAY)
    txt = make(tmp_path / "a.txt", 2 * DAY)
    await run(
        "files_in_folder",
        folder=str(tmp_path),
        only_extensions=value(".jpg"),
        except_files=value("keep.jpg"),
    )
    assert not jpg.exists()
    assert keep.exists()
    assert txt.exists()


async def test_except_extensions(run, tmp_path):
    jpg = make(tmp_path / "a.jpg", 2 * DAY)
    txt = make(tmp_path / "a.txt", 2 * DAY)
    await run("files_in_folder", folder=str(tmp_path), except_extensions=[".txt"])
    assert not jpg.exists()
    assert txt.exists()


async def test_size_limit_removes_oldest_first(run, tmp_path):
    files = [make(tmp_path / f"{i}.bin", age=100 - i, size=MB) for i in range(4)]
    await run("files_in_folder", folder=str(tmp_path), size=2)
    assert [f.exists() for f in files] == [False, False, True, True]


async def test_size_limit_ignores_unscanned_subfolders(run, tmp_path):
    recent = make(tmp_path / "recent.jpg", size=1000)
    make(tmp_path / "sub" / "big.bin", size=3 * MB)
    await run("files_in_folder", folder=str(tmp_path), size=2)
    assert recent.exists()


async def test_size_limit_continues_when_a_file_cannot_be_deleted(
    run, tmp_path, monkeypatch
):
    files = [make(tmp_path / f"{i}.bin", age=100 - i, size=MB) for i in range(4)]
    real_remove = os.remove

    def remove(path, *args, **kwargs):
        if str(path) == str(files[0]):
            raise PermissionError(13, "Permission denied")
        real_remove(path, *args, **kwargs)

    monkeypatch.setattr(os, "remove", remove)
    await run("files_in_folder", folder=str(tmp_path), size=2)
    assert [f.exists() for f in files] == [True, False, False, True]


async def test_broken_symlink_does_not_abort_cleanup(run, tmp_path):
    (tmp_path / "broken").symlink_to(tmp_path / "missing")
    old = make(tmp_path / "sub" / "old.jpg", 2 * DAY)
    top = make(tmp_path / "top.jpg", 2 * DAY)
    await run("files_in_folder", folder=str(tmp_path), scan_subfolders=True)
    assert not old.exists()
    assert not top.exists()


async def test_remove_empty_subfolders_without_scanning(run, tmp_path):
    empty = tmp_path / "a" / "empty"
    empty.mkdir(parents=True)
    await run("files_in_folder", folder=str(tmp_path), remove_subfolders=True)
    assert not empty.exists()
