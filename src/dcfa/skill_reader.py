"""Inspect a caller-isolated, immutable local snapshot. Never import its contents."""

import os
import stat
from pathlib import Path

MAX_ENTRIES = 256
MAX_DEPTH = 12
MAX_FILE = 32 * 1024
MAX_TOTAL = 256 * 1024
SCRIPT_SUFFIXES = {".py", ".js", ".ts", ".sh", ".ps1", ".rb", ".bat", ".cmd"}


def role(path):
    if len(path.parts) == 1 and path.name.casefold() == "skill.md":
        return "skill_document"
    if "scripts" in path.parts[:-1] or path.suffix.lower() in SCRIPT_SUFFIXES:
        return "script"
    if {"resources", "assets", "templates"} & set(path.parts[:-1]):
        return "resource"
    if path.suffix.lower() in {".yaml", ".yml", ".json", ".toml"}:
        return "metadata"
    return "resource"


def redirected(info):
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def scan(root, issue, *, on_bytes=None, on_prefix=None, on_stage=None):
    """Yield (relative path, role, optional text); report all skipped inputs."""
    root = Path(root)
    if (
        ".." in root.parts
        or root.drive.startswith("\\\\")
        or (os.name == "nt" and any(":" in part for part in root.parts if part != root.anchor))
    ):
        issue("read_failure", "unsafe_root", ".")
        return
    root = root.absolute()
    try:
        for parent in (*reversed(root.parents), root):
            info = parent.lstat()
            if redirected(info) or not stat.S_ISDIR(info.st_mode):
                issue("read_failure", "unsafe_root", ".")
                return
    except OSError:
        issue("read_failure", "unavailable_root", ".")
        return
    try:
        with os.scandir(root) as entries:
            documents = []
            for count, entry in enumerate(entries, 1):
                if count > MAX_ENTRIES:
                    issue("read_failure", "entry_limit", ".")
                    return
                if entry.name.casefold() == "skill.md":
                    documents.append(entry.name)
        if len(documents) != 1:
            issue("read_failure", "document_unavailable", "SKILL.md")
            return
        document = (root / documents[0]).lstat()
    except OSError:
        issue("read_failure", "document_unavailable", "SKILL.md")
        return
    if redirected(document) or not stat.S_ISREG(document.st_mode) or document.st_nlink != 1:
        issue("read_failure", "unsafe_entry", documents[0])
        return
    pending = [Path(".")]

    def check_streams(path, rel):
        if os.name == "nt":
            from .windows_streams import has_named_stream

            try:
                if has_named_stream(path):
                    issue("unknown", "named_stream_unexamined", rel)
            except OSError:
                issue("read_failure", "stream_inventory_failed", rel)

    check_streams(root, ".")
    count = total = inventory_total = 0
    while pending:
        directory = pending.pop()
        try:
            with os.scandir(root / directory) as entries:
                names = []
                for entry in entries:
                    count += 1
                    if count > MAX_ENTRIES:
                        issue("read_failure", "entry_limit", directory.as_posix())
                        return
                    names.append(entry.name)
        except OSError:
            issue("read_failure", "directory_io", directory.as_posix())
            continue
        for name in sorted(names, key=lambda n: (n.casefold() != "skill.md", n)):
            path = directory / name
            rel = path.as_posix()
            filename = root / path
            try:
                info = filename.lstat()
                if redirected(info):
                    issue("read_failure", "redirected_entry", rel)
                    continue
                if stat.S_ISDIR(info.st_mode):
                    check_streams(filename, rel)
                    if len(path.parts) < MAX_DEPTH:
                        pending.append(path)
                    else:
                        issue("read_failure", "depth_limit", rel)
                    continue
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    issue("read_failure", "unsafe_entry", rel)
                    continue
                kind = role(path)
                check_streams(filename, rel)
                # Only read the document, Python scripts and explicit YAML metadata.
                supported = (
                    kind == "skill_document"
                    or (kind == "script" and path.suffix.lower() == ".py")
                    or (kind == "metadata" and path.suffix.lower() in {".yaml", ".yml"})
                )
                if on_stage:
                    on_stage(rel, "inventory", info.st_size)
                yield rel, kind, None
                if not supported:
                    issue("unknown", "inventory_only", rel)
                    if on_bytes is not None:
                        limit = min(MAX_FILE, MAX_TOTAL - inventory_total)
                        if info.st_size > limit:
                            issue("read_failure", "inventory_hash_limit", rel)
                            continue
                        with filename.open("rb") as stream:
                            data = stream.read(limit + 1)
                        inventory_total += len(data)
                        if len(data) == info.st_size:
                            on_bytes(rel, data)
                        else:
                            issue("read_failure", "snapshot_changed", rel)
                    continue
                if info.st_size > MAX_FILE or total + info.st_size > MAX_TOTAL:
                    if kind == "skill_document":
                        length = min(MAX_FILE, MAX_TOTAL - total)
                        if length:
                            with filename.open("rb") as stream:
                                prefix = stream.read(length)
                            total += len(prefix)
                            if on_prefix:
                                on_prefix(rel, prefix, info.st_size)
                    issue("read_failure", "byte_limit", rel)
                    continue
                with filename.open("rb") as stream:
                    data = stream.read(min(MAX_FILE, MAX_TOTAL - total) + 1)
                total += len(data)
                if len(data) != info.st_size:
                    issue("read_failure", "snapshot_changed", rel)
                    continue
                if on_bytes is not None:
                    on_bytes(rel, data)
                yield rel, kind, data.decode("utf-8-sig")
            except UnicodeDecodeError:
                issue("parse_failure", "invalid_utf8", rel)
            except OSError:
                issue("read_failure", "file_io", rel)
