# Mousecape Themes

A collection of cursor themes for [Mousecape](https://github.com/wiggly-sheets/Mousecape-swiftUI):
the themes from the author's collection plus MaCursor themes converted to
the .cape format. The `themes/` directory currently contains themes named
by their cape Identifier (for example `themes/Unity2016Blue.cape`), which is
the file name Mousecape expects.

## Install

Copy the collection into your Mousecape library, then reopen Mousecape:

```sh
./install.sh
```

The script uses `cp -n`, so existing theme files with the same name are kept.

## In-app store

`index.json` powers the Store inside Mousecape. The app reads:

`https://raw.githubusercontent.com/wiggly-sheets/mousecape-themes/main/index.json`

Each entry carries the file's SHA-256; the app verifies the digest before
installing a download. Regenerate the index after adding or changing themes:

```sh
python3 generate-index.py
```

Publish `index.json` and `themes/` on the `main` branch so one-click installs
resolve. Mousecape ships a few sample themes in the app bundle; the rest
live here.

## Regenerate

```sh
python3 import.py ~/dotfiles/mousecape/capes ~/dotfiles/macursor/Themes
python3 generate-index.py
```

`import.py` accepts .cape/.cursor files or directories. MaCursor `.cursor`
files are converted (ThemeName/Creator/ThemeVersion become
CapeName/Author/CapeVersion, Version/MinimumVersion/Cloud are added, and
missing ArrowS/IBeamS cursors are synthesized at double size). Themes are
written as `themes/<Identifier>.cape`; a theme whose Identifier is already
present is skipped unless `--force` is given.

## Credit

Provenance for every theme is recorded in `CREDITS.md` from metadata
embedded in the theme files themselves; redistribution rights for the
individual themes are not verified. Copyright for each individual theme
remains with its author. See `CREDITS.md` and `LICENSE`.
