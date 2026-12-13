#!/usr/bin/env python3
"""Write index.json from themes/*.cape for the in-app theme store.

Also extracts each cape's default (Arrow) cursor first frame into
previews/<stem>.png (max 96px, PNG) so the store can show a preview
before download. Format conversion uses macOS sips, which handles the
PNG/TIFF/HEIF data stored in cape Representations.
"""
import hashlib
import json
import plistlib
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent
ARROW_ID = "com.apple.coregraphics.Arrow"


def suffix_for(data):
    if data[:4] == b"\x89PNG":
        return ".png"
    if data[:4] in (b"II*\x00", b"MM\x00*"):
        return ".tiff"
    if data[4:12].find(b"heic") >= 0 or data[4:12].find(b"mif1") >= 0:
        return ".heic"
    return ".bin"


def make_preview(cape_data, stem):
    cursors = cape_data.get("Cursors")
    if not isinstance(cursors, dict) or not cursors:
        return None
    entry = cursors.get(ARROW_ID)
    if entry is None:
        entry = cursors[sorted(cursors)[0]]
    reps = entry.get("Representations") if isinstance(entry, dict) else None
    if not reps:
        return None
    raw = reps[0]
    if not isinstance(raw, (bytes, bytearray)) or not raw:
        return None
    previews_dir = ROOT / "previews"
    previews_dir.mkdir(exist_ok=True)
    out_path = previews_dir / f"{stem}.png"
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix_for(bytes(raw)), delete=False) as tmp:
            tmp.write(bytes(raw))
            tmp_path = tmp.name
        subprocess.run(
            ["sips", "-s", "format", "png", "-Z", "96", tmp_path, "--out", str(out_path)],
            capture_output=True, timeout=30, check=True,
        )
        Path(tmp_path).unlink(missing_ok=True)
    except Exception:
        return None
    return f"previews/{stem}.png" if out_path.exists() and out_path.stat().st_size else None


def read_entry(path):
    raw = path.read_bytes()
    with path.open("rb") as handle:
        data = plistlib.load(handle)
    name = data.get("CapeName")
    author = data.get("Author")
    entry = {
        "name": name if isinstance(name, str) and name else path.stem,
        "identifier": str(data.get("Identifier") or path.stem),
        "author": author if isinstance(author, str) else "",
        "file": f"themes/{path.name}",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
    }
    preview = make_preview(data, path.stem)
    if preview:
        entry["preview"] = preview
    return entry


themes = [read_entry(path) for path in sorted((ROOT / "themes").glob("*.cape"))]
themes.sort(key=lambda entry: entry["name"].lower())

(ROOT / "index.json").write_text(
    json.dumps({"version": 1, "themes": themes}, separators=(",", ":")),
    encoding="utf-8",
)
with_preview = sum(1 for theme in themes if "preview" in theme)
print(f"wrote {len(themes)} themes, {with_preview} with previews")
