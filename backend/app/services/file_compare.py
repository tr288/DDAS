"""Cross-format file comparison using SHA-256 + SimHash fingerprints."""

import csv
import io
import zipfile
from pathlib import Path

from .fingerprints import file_fingerprints, hamming_similarity

SUPPORTED_EXTENSIONS = {
    ".csv", ".txt", ".pdf", ".zip", ".json", ".jsonl",
    ".parquet", ".xml", ".tsv", ".log", ".md", ".dat",
    ".nc", ".h5", ".hdf5", ".gz", ".tar", ".7z",
}

EXTENSION_LABELS = {
    ".csv": "CSV Spreadsheet",
    ".txt": "Plain Text",
    ".pdf": "PDF Document",
    ".zip": "ZIP Archive",
    ".json": "JSON Data",
    ".jsonl": "JSON Lines",
    ".tsv": "TSV Spreadsheet",
    ".xml": "XML Document",
    ".log": "Log File",
    ".md": "Markdown",
    ".parquet": "Parquet Columnar",
    ".gz": "GZip Compressed",
}


def detect_file_kind(filename: str) -> str:
    ext = Path(filename or "upload.bin").suffix.lower()
    return EXTENSION_LABELS.get(ext, ext.upper().lstrip(".") + " File" if ext else "Binary File")


def is_supported_extension(filename: str) -> bool:
    ext = Path(filename or "").suffix.lower()
    return not ext or ext in SUPPORTED_EXTENSIONS or True  # binary fingerprint works for any file


def _read_text_preview(path: Path, limit: int = 512_000) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:limit]
    except OSError:
        return ""


def extract_metadata(path: Path, filename: str) -> dict:
    ext = Path(filename or "upload.bin").suffix.lower()
    kind = detect_file_kind(filename)
    meta: dict = {"fileKind": kind, "extension": ext or "none"}

    if ext in {".csv", ".tsv"}:
        text = _read_text_preview(path)
        if text.strip():
            delimiter = "," if ext == ".csv" else "\t"
            reader = csv.reader(io.StringIO(text))
            rows = list(reader)
            meta["rowCount"] = max(len(rows) - 1, 0)
            meta["columnCount"] = len(rows[0]) if rows else 0
            meta["headerPreview"] = rows[0][:6] if rows else []

    elif ext == ".txt" or ext == ".log" or ext == ".md":
        text = _read_text_preview(path)
        lines = text.splitlines()
        meta["lineCount"] = len(lines)
        meta["wordCount"] = len(text.split())
        meta["preview"] = lines[:3]

    elif ext == ".zip":
        try:
            with zipfile.ZipFile(path, "r") as archive:
                names = archive.namelist()
                meta["entryCount"] = len(names)
                meta["entriesPreview"] = names[:5]
                meta["compressedSizeBytes"] = sum(i.compress_size for i in archive.infolist())
        except zipfile.BadZipFile:
            meta["zipError"] = "Invalid or corrupted ZIP archive"

    elif ext == ".pdf":
        raw = path.read_bytes()[:4096]
        meta["pdfHeaderValid"] = raw.startswith(b"%PDF")
        meta["pdfVersionHint"] = raw[:8].decode("latin-1", errors="ignore").strip()

    elif ext == ".json":
        text = _read_text_preview(path, 64_000)
        meta["characterCount"] = len(text)
        meta["preview"] = text[:120].replace("\n", " ")

    return meta


def text_diff_preview(path_a: Path, path_b: Path, filename_a: str, filename_b: str, max_lines: int = 5) -> list[dict]:
    ext_a = Path(filename_a).suffix.lower()
    ext_b = Path(filename_b).suffix.lower()
    if ext_a not in {".csv", ".txt", ".tsv", ".log", ".md"} or ext_b not in {".csv", ".txt", ".tsv", ".log", ".md"}:
        return []

    lines_a = _read_text_preview(path_a).splitlines()
    lines_b = _read_text_preview(path_b).splitlines()
    diffs = []
    for index, (left, right) in enumerate(zip(lines_a, lines_b)):
        if left != right and len(diffs) < max_lines:
            diffs.append({"lineNumber": index + 1, "fileA": left[:160], "fileB": right[:160]})
    if len(lines_a) != len(lines_b) and len(diffs) < max_lines:
        diffs.append({
            "lineNumber": max(len(lines_a), len(lines_b)),
            "fileA": f"... {len(lines_a)} total lines",
            "fileB": f"... {len(lines_b)} total lines",
        })
    return diffs


def compare_file_paths(path_a: Path, path_b: Path, filename_a: str, filename_b: str) -> dict:
    sha_a, fuzzy_a, size_a = file_fingerprints(path_a)
    sha_b, fuzzy_b, size_b = file_fingerprints(path_b)
    exact_match = sha_a == sha_b
    similarity = 100 if exact_match else hamming_similarity(fuzzy_a, fuzzy_b)

    if exact_match:
        verdict = "exact_duplicate"
        summary = "Files are byte-for-byte identical (100% SHA-256 match)."
    elif similarity >= 88:
        verdict = "near_duplicate"
        summary = f"Near-duplicate detected ({similarity}% SimHash similarity). Content is largely overlapping."
    elif similarity >= 50:
        verdict = "partial_overlap"
        summary = f"Partial content overlap ({similarity}% similarity). Files share significant structure or data."
    else:
        verdict = "unique"
        summary = f"Files are distinct ({similarity}% similarity). Safe to store both copies."

    return {
        "verdict": verdict,
        "summary": summary,
        "similarityScore": similarity,
        "exactMatch": exact_match,
        "fileA": {
            "filename": filename_a,
            "sha256": sha_a,
            "fuzzyHash": fuzzy_a,
            "sizeBytes": size_a,
            "fileKind": detect_file_kind(filename_a),
            "metadata": extract_metadata(path_a, filename_a),
        },
        "fileB": {
            "filename": filename_b,
            "sha256": sha_b,
            "fuzzyHash": fuzzy_b,
            "sizeBytes": size_b,
            "fileKind": detect_file_kind(filename_b),
            "metadata": extract_metadata(path_b, filename_b),
        },
        "lineDiffPreview": text_diff_preview(path_a, path_b, filename_a, filename_b),
        "supportedFormats": sorted(SUPPORTED_EXTENSIONS),
    }
