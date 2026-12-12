"""Multi-format orchestration for AO3 File Converter.

EPUB is created by :mod:`ao3_epub`. AZW3, MOBI and PDF are derived from that
EPUB through Bookport. Keeping that boundary means optional formats cannot
change the AO3/AvesO3-compatible EPUB path.
"""
from __future__ import annotations

import importlib
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from ao3_epub import make_epub, safe_name, validate_epub

SUPPORTED_FORMATS = ("epub", "azw3", "mobi", "pdf")
BOOKPORT_FORMATS = frozenset({"azw3", "mobi", "pdf"})


class ConversionError(RuntimeError):
    """A user-facing conversion failure."""


@dataclass(frozen=True)
class FormatResult:
    format: str
    target: Path
    status: str  # converted, skipped, failed
    message: str = ""


def _load_bookport():
    try:
        return importlib.import_module("bookport")
    except ImportError as exc:
        raise ConversionError(
            "The optional-format engine is not installed. Install the project "
            "requirements, or use the packaged Windows application."
        ) from exc


def optional_engine_available() -> bool:
    try:
        _load_bookport()
        return True
    except ConversionError:
        return False


def normalize_formats(formats: Iterable[str]) -> tuple[str, ...]:
    chosen: list[str] = []
    for value in formats:
        fmt = str(value).strip().lower().lstrip(".")
        if not fmt:
            continue
        if fmt not in SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported output format: {value}. "
                f"Choose from {', '.join(SUPPORTED_FORMATS)}."
            )
        if fmt not in chosen:
            chosen.append(fmt)
    if not chosen:
        raise ValueError("Select at least one output format.")
    return tuple(chosen)


def _bookport_write(epub_path: Path, target: Path) -> None:
    """Convert an EPUB with Bookport and atomically install the result."""
    bookport = _load_bookport()
    target.parent.mkdir(parents=True, exist_ok=True)
    # Keep the real extension last because Bookport chooses the writer from it.
    temporary = target.with_name(f".{target.stem}.part{target.suffix}")
    try:
        if temporary.exists():
            temporary.unlink()
        book = bookport.read(str(epub_path))
        book.write(str(temporary))
        if not temporary.is_file() or temporary.stat().st_size == 0:
            raise ConversionError(f"The {target.suffix[1:].upper()} engine produced no file.")
        os.replace(temporary, target)
    except ConversionError:
        raise
    except Exception as exc:
        raise ConversionError(str(exc) or exc.__class__.__name__) from exc
    finally:
        if temporary.exists():
            temporary.unlink()


def convert_one(
    source: Path,
    output_dir: Path,
    formats: Iterable[str],
    *,
    overwrite: bool = False,
) -> list[FormatResult]:
    """Convert one AO3 HTML download to one or more formats.

    The intermediate EPUB is temporary unless EPUB was selected. Existing
    targets are skipped independently, so adding another format never forces
    the user to overwrite an existing book.
    """
    source = Path(source)
    output_dir = Path(output_dir)
    selected = normalize_formats(formats)
    output_dir.mkdir(parents=True, exist_ok=True)
    base = safe_name(source.stem)
    targets = {fmt: output_dir / f"{base}.{fmt}" for fmt in selected}
    results: list[FormatResult] = []

    pending = [fmt for fmt in selected if overwrite or not targets[fmt].exists()]
    for fmt in selected:
        if fmt not in pending:
            results.append(FormatResult(fmt, targets[fmt], "skipped", "already exists"))
    if not pending:
        return sorted(results, key=lambda item: selected.index(item.format))

    with tempfile.TemporaryDirectory(prefix="ao3-file-converter-") as tmp_dir:
        selected_epub = targets.get("epub")
        epub_needs_write = "epub" in pending
        derivative_pending = [fmt for fmt in pending if fmt in BOOKPORT_FORMATS]

        if epub_needs_write:
            working_epub = selected_epub
        elif selected_epub and selected_epub.is_file():
            try:
                validate_epub(selected_epub)
                working_epub = selected_epub
            except Exception:
                working_epub = Path(tmp_dir) / f"{base}.epub"
        else:
            working_epub = Path(tmp_dir) / f"{base}.epub"

        # Build once. If EPUB itself is pending, its successful generation is
        # recorded separately; derivatives then reuse exactly that file.
        if epub_needs_write or derivative_pending and not working_epub.exists():
            try:
                make_epub(source, working_epub)
                if epub_needs_write:
                    results.append(FormatResult("epub", working_epub, "converted"))
            except Exception as exc:
                message = str(exc) or exc.__class__.__name__
                if epub_needs_write:
                    results.append(FormatResult("epub", selected_epub, "failed", message))
                for fmt in derivative_pending:
                    results.append(
                        FormatResult(fmt, targets[fmt], "failed", f"EPUB preparation failed: {message}")
                    )
                return sorted(results, key=lambda item: selected.index(item.format))

        for fmt in derivative_pending:
            try:
                _bookport_write(working_epub, targets[fmt])
                results.append(FormatResult(fmt, targets[fmt], "converted"))
            except Exception as exc:
                results.append(
                    FormatResult(fmt, targets[fmt], "failed", str(exc) or exc.__class__.__name__)
                )

    return sorted(results, key=lambda item: selected.index(item.format))


def find_html_files(folder: Path, recursive: bool = False) -> list[Path]:
    folder = Path(folder)
    iterator = folder.rglob("*") if recursive else folder.glob("*")
    return sorted(
        (path for path in iterator if path.is_file() and path.suffix.lower() in {".html", ".htm"}),
        key=lambda path: str(path).casefold(),
    )
