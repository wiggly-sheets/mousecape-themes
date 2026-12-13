#!/usr/bin/env python3
"""Write index.json from themes/*.cape for the in-app theme store."""
import hashlib
import json
import plistlib
from pathlib import Path

ROOT = Path(__file__).parent


def read_entry(path):
    raw = path.read_bytes()
    with path.open("rb") as handle:
        data = plistlib.load(handle)
    name = data.get("CapeName")
    author = data.get("Author")
    return {
        "name": name if isinstance(name, str) and name else path.stem,
        "identifier": str(data.get("Identifier") or path.stem),
        "author": author if isinstance(author, str) else "",
        "file": f"themes/{path.name}",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
    }


themes = [read_entry(path) for path in sorted((ROOT / "themes").glob("*.cape"))]
themes.sort(key=lambda entry: entry["name"].lower())

(ROOT / "index.json").write_text(
    json.dumps({"version": 1, "themes": themes}, separators=(",", ":")),
    encoding="utf-8",
)
print(f"wrote {len(themes)} themes")
