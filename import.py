#!/usr/bin/env python3
"""Import .cape and MaCursor .cursor themes into themes/, named by Identifier.

.cursor files (MaCursor) use a near-identical plist shape to .cape:
ThemeName/Creator/ThemeVersion map to CapeName/Author/CapeVersion, and
Version/MinimumVersion/Cloud are added. Missing ArrowS/IBeamS cursors are
synthesized at double size, matching the app's own converter.
"""
import argparse
import plistlib
import re
import sys
from pathlib import Path


def sanitize(identifier):
    return re.sub(r"[^A-Za-z0-9._-]", "-", str(identifier)).strip("-") or "theme"


def cape_version(value, fallback=1.0):
    if isinstance(value, bool):
        return fallback
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return fallback
    return fallback


def convert_cursor(path):
    with path.open("rb") as handle:
        data = plistlib.load(handle)
    cursors = data.get("Cursors")
    if not isinstance(cursors, dict):
        raise ValueError("no Cursors dictionary")
    converted = {}
    skipped = 0
    for identifier, cursor in cursors.items():
        if isinstance(cursor, dict) and isinstance(cursor.get("Representations"), list) and cursor["Representations"]:
            converted[identifier] = dict(cursor)
        else:
            skipped += 1
    for source, target in (
        ("com.apple.coregraphics.Arrow", "com.apple.coregraphics.ArrowS"),
        ("com.apple.coregraphics.IBeam", "com.apple.coregraphics.IBeamS"),
    ):
        if source in converted and target not in converted:
            copy = dict(converted[source])
            usable = True
            for key in ("PointsWide", "PointsHigh"):
                value = copy.get(key)
                if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0:
                    copy[key] = value * 2
                else:
                    usable = False
            if usable:
                converted[target] = copy
    if not converted:
        raise ValueError("no convertible cursors")
    creator = data.get("Creator")
    name = data.get("ThemeName")
    return {
        "Version": "2.0",
        "MinimumVersion": "2.0",
        "Cloud": False,
        "Author": creator if isinstance(creator, str) and creator else "Unknown",
        "Identifier": str(data.get("Identifier") or path.stem),
        "CapeName": name if isinstance(name, str) and name else path.stem,
        "CapeVersion": cape_version(data.get("ThemeVersion")),
        "HiDPI": bool(data.get("HiDPI", False)),
        "Cursors": converted,
    }, skipped


def load_cape(path):
    with path.open("rb") as handle:
        data = plistlib.load(handle)
    if not isinstance(data, dict) or not isinstance(data.get("Cursors"), dict):
        raise ValueError("not a cape file")
    if not data.get("Identifier"):
        data["Identifier"] = path.stem
    return data, 0


def collect(sources):
    paths = []
    for source in sources:
        if source.is_dir():
            paths.extend(sorted(source.glob("*.cape")))
            paths.extend(sorted(source.glob("*.cursor")))
        elif source.is_file():
            paths.append(source)
        else:
            print(f"warning: skipping missing source {source}", file=sys.stderr)
    return paths


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("sources", nargs="+", type=Path,
                        help=".cape/.cursor files or directories containing them")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "themes")
    parser.add_argument("--force", action="store_true",
                        help="overwrite a theme whose Identifier is already present")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    seen = {}
    for existing in sorted(args.output.glob("*.cape")):
        try:
            with existing.open("rb") as handle:
                seen[sanitize(plistlib.load(handle).get("Identifier") or existing.stem).lower()] = existing.name
        except Exception:
            seen[sanitize(existing.stem).lower()] = existing.name

    written = duplicates = failed = skipped_cursors = 0
    failures = []
    for path in collect(args.sources):
        try:
            if path.suffix.lower() == ".cursor":
                cape, skipped = convert_cursor(path)
            else:
                cape, skipped = load_cape(path)
        except Exception as error:
            failed += 1
            failures.append(f"{path.name}: {error}")
            continue
        skipped_cursors += skipped
        identifier = sanitize(cape["Identifier"])
        if identifier.lower() in seen and not args.force:
            duplicates += 1
            failures.append(f"{path.name}: duplicate identifier {identifier} (already have {seen[identifier.lower()]})")
            continue
        with (args.output / f"{identifier}.cape").open("wb") as handle:
            plistlib.dump(cape, handle, fmt=plistlib.FMT_BINARY)
        seen[identifier.lower()] = f"{identifier}.cape"
        written += 1

    print(f"wrote {written} themes to {args.output} ({duplicates} duplicates skipped, {failed} failed)")
    for failure in failures:
        print(f"  skipped {failure}")
    if skipped_cursors:
        print(f"  skipped {skipped_cursors} cursors without usable representations")


if __name__ == "__main__":
    main()
