# AGENTS.md

Guidance for AI coding agents working in `kometa_files` (`Wikid82/kometa_files`) — a Kometa (`kometateam/kometa`) configuration, metadata, collection, playlist, overlay, and artwork repository for `Movies` and `TV Shows` libraries (collection and metadata YAML files work with any Kometa version; Kometa 3.0+ added Jellyfin, Emby, and Silo support alongside Plex, and the committed `config.yml` currently configures `plex:`).

## Repository Layout

- `config.yml` — Main Kometa configuration. Inside the Kometa container, this repo is mounted at `/config/kometa_files`, so all local paths in `config.yml` use that prefix. Secrets are committed as `<private>` placeholders.
- `libraries/movies/` and `libraries/series/`:
  - `collections/` — Studio/network subfolders containing collection definitions (plus standalone franchise YAML files directly under `libraries/series/collections/`).
  - `metadata/` — Studio/network subfolders (plus a few root YAML files) mapping movies/shows/seasons/episodes to poster/background URLs and metadata overrides.
  - `overlays/` — Vendored Kometa default overlay YAML files (5 per library).
- `playlists/` — Cross-library (`Movies, TV Shows`) playlist YAML definitions.
- `images/` — Tracked `.webp` artwork referenced via `raw.githubusercontent.com/Wikid82/kometa_files/refs/heads/main/images/...`. `images/assets/` is gitignored for local-only working files.
- `poster_template/` — ArtCraft (`.pcraft`), Photoshop (`.psd`), and preview PNG templates aligned to the overlay layout.
- `scripts/` — Docker runner shell scripts (root, `movies_only/`, and `tvshows_only/`). Local `scripts/.env` is gitignored; see `scripts/.env.example`.
- `.vscode/` — `kometa-metadata.schema.json`, `validate_metadata.py`, and Red Hat YAML schema wiring (`libraries/*/metadata/**/*.yml`).
- `.github/` — CI workflow (`workflows/validate.yml`), GitHub Pages deploy workflow (`workflows/pages.yml`), issue/PR triage workflow (`workflows/triage.yml`), `scripts/check_config_paths.py`, `validate-matcher.json`, and issue templates.
- `zensical.toml`, `requirements.txt`, `overrides/`, `docs/`, and `scripts/generate_catalog.py` — Zensical-powered searchable GitHub Pages catalog generated directly from repo YAML files at build time. Generated subdirectories under `docs/` (`data/`, `movies-*`, `series-*`, `playlists/`, `overlays/`) and `site/` are gitignored; do not commit generated catalog pages.
- `renovate.json` — Renovate config pinning GitHub Action and Docker digests, with a regex custom manager updating `kometateam/kometa` references in `*.sh` scripts.
- `.claude/settings.json` — Worktree and attribution settings for Claude tooling.

## Validation Commands

Use system `python3` (which has `pyyaml` and `jsonschema` installed). Do **not** use `.venv/bin/python3`: `.venv` holds `python3.13/site-packages` while its interpreter resolves to Python 3.14, so `import yaml` fails there.

```bash
# 1. Validate all metadata files against .vscode/kometa-metadata.schema.json
python3 .vscode/validate_metadata.py

# 2. Check all /config/kometa_files/... entries in config.yml exist in git
python3 .github/scripts/check_config_paths.py

# 3. Parse-check non-metadata YAML files (validate_metadata.py skips these)
python3 -c '
import pathlib, yaml
for pattern in ("config.yml", "libraries/*/collections/**/*.yml", "libraries/*/overlays/*.yml", "playlists/*.yml"):
    for p in sorted(pathlib.Path(".").glob(pattern)):
        yaml.safe_load(p.read_text(encoding="utf-8"))
print("YAML parse OK")
'

# 4. Regenerate the local Zensical catalog (gitignored output under docs/)
python3 scripts/generate_catalog.py
```

Notes:
- `.github/workflows/validate.yml` runs both `validate_metadata.py` and `check_config_paths.py --warn-only` on every push and PR. Run `check_config_paths.py` without `--warn-only` locally to catch missing paths strictly (it currently passes with 0 missing).
- `check_config_paths.py` checks `git ls-files`, not just the working tree — a new folder counts as present only once at least one file inside it is tracked by git.

## Running Kometa Scripts (Caution)

All scripts in `scripts/` source `scripts/.env` (`KOMETA_CONFIG_DIR`, `TZ`) and invoke `kometateam/kometa` via Docker against `/config:rw`:
- General: `scripts/1_run.sh`, `scripts/2_run_file.sh` (uses `FILE` env var), `scripts/3_tests.sh` (`--tests`), `scripts/collections_only.sh`, `scripts/metadata_only.sh`, `scripts/operations_only.sh`, `scripts/overlays_only.sh`, `scripts/playlists_only.sh`.
- Scoped: `scripts/movies_only/*.sh` and `scripts/tvshows_only/*.sh` pass `--run-libraries "Movies"` or `"TV Shows"`.
- **Do not run live Kometa scripts without explicit user confirmation** — `config.yml` sets `sync_mode: sync`, `delete_below_minimum: true`, `delete_not_scheduled: true`, and `delete_playlist: true`, so runs modify your live media server (`plex:` in the committed `config.yml`). `scripts/**/delete_collections.sh` are explicitly destructive.
- Quirk: `scripts/movies_only/2_run_file.sh` hardcodes `--run-files "Movies.yml|MovieCharts"` instead of `"${FILE}"` (unlike `scripts/2_run_file.sh` and `scripts/tvshows_only/2_run_file.sh`).

## Editing Conventions

### `config.yml` & Secrets
- Never commit credentials, API keys, URLs, or `scripts/.env`. Preserve all `<private>` placeholders in `config.yml`.
- Kometa's `folder:` entries are **non-recursive** — every subfolder containing YAML files must have its own `- folder: /config/kometa_files/...` entry in `config.yml` (see nested `disney/` and `disney+/` entries).
- Several studio/network folders (`libraries/movies/collections/{columbia,disney/searchlight}` and `libraries/series/collections/{abc,appletv+,crave,fox,fx,hbo,hulu,netflix,peacock}`) contain tracked files while commented out in `config.yml`. Leave commented entries alone unless asked to enable or disable them.
- `radarr` and `sonarr` sections keep all `add_*`, `upgrade_*`, `monitor_*`, and `search` flags `false`; do not enable them unprompted.

### Metadata Files (`libraries/{movies,series}/metadata/`)
- Follow the structural rules in `.vscode/kometa-metadata.schema.json`: under `metadata:`, every item key must map to an object (never a bare string or `null`), as must entries under `seasons:` and `episodes:`. Watch indentation carefully so `url_poster` / `url_background` / `seasons` do not flatten into siblings of the item ID.
- Three item-key styles exist in the repo — match the style of the file you are editing (or use the MediUX set/boxset format when adding new MediUX exports):
  - **Standard movie entries**: numeric TMDb ID key (most files), or title key with `mapping_id: <id>`.
  - **Standard series entries**: IMDb ID key (`tt...`).
  - **MediUX set/boxset format**: descriptive key (e.g., `movie-9348-set-88564`, `movie-1300968-boxset-2178`, `show-224377-set-87699`) with `run_definition: "movie"` or `"show"` and `match: { mapping_id: <id> }`, plus a top comment identifying the set/boxset.
- Typical filenames: `<Title> (<Year>).yml` or `<Franchise> (Collection).yml` under the matching studio/network subfolder.

### Collection Files (`libraries/{movies,series}/collections/`)
- Top-level `collections:` map with a single collection per file in most cases.
- Common fields: `collection_mode: hide_items` (or `hide` for collectionless lists), `collection_order: release`, `tmdb_collection_details:` or `tmdb_list_details:` (occasionally `imdb_list:`), `url_poster:`, and optional `url_background:`.
- Preserve MediUX attribution comments (`# Poster by ... on MediUX. https://mediux.io/sets/...`) when updating or adding artwork from MediUX.

### Overlays (`libraries/{movies,series}/overlays/`)
- Treat overlay YAML files as vendored Kometa defaults (`mediastinger.yml`, `ratings.yml`, `resolution.yml`, and `ribbons.yml` are identical between `movies` and `series`; `content_rating_us_movies.yml` and `content_rating_us_shows.yml` are library-specific). Each file warns: `EDITING THIS FILE MAY CAUSE PULLING NEW UPDATES TO FAIL`. Customize via `template_variables:` in `config.yml` rather than editing these files directly.
- Artwork placement assumes these overlay positions:
  - `content_rating`: bottom-left
  - `resolution`: top-center
  - `ratings`: left-center
  - `mediastinger`: top-right
  - `ribbons`: bottom-right

### Playlists (`playlists/`)
- Top-level `playlists:` map using `imdb_list`, `tmdb_list`, or `plex_search`, typically with `sync_mode: sync`, `libraries: Movies, TV Shows`, `sync_to_users: all`, and `url_poster:`.

### Artwork URLs
- External posters/backgrounds mostly come from `img.mediux.io`, `image.tmdb.org`, and `theposterdb.com`.
- Repo-hosted artwork lives in `images/` and is referenced via `https://raw.githubusercontent.com/Wikid82/kometa_files/refs/heads/main/images/...` (URL-encode spaces and braces). Never commit files under `images/assets/`.

### Shell Scripts, Renovate & Commits
- Every `scripts/**/*.sh` file has a `# renovate: datasource=docker` comment immediately above `docker run ... kometateam/kometa:<tag>@sha256:<digest>`. Keep that comment and multi-line formatting intact so the regex in `renovate.json` continues matching.
- Use conventional commit messages (`feat:`, `fix:`, `chore:`, with optional scope like `chore(deps):` or `feat(playlists):`). Renovate uses `fix(deps):`.

## Known Repo Quirks (Do Not "Fix" Unprompted)

- Existing directory/filename typos are preserved intentionally (some are actively referenced in `config.yml`): e.g., `libraries/movies/metadata/megenta_light`, `The Amazing Smider-Man (Collection).yml`, `The Multiveres Saga (Collection).yml`, `One Dhots (Collection).yml`, `Harry Patter (2026).yml`, `theunxplained(collection).yml`.
- `libraries/series/collections/staz` is an empty folder on disk (not tracked by git), while the commented-out line in `config.yml` references `starz`.
- `config.yml` has a stray `S` on the commented-out `shudder` collection line (`#S    - folder: ...`).
- Empty folders on disk (e.g., `libraries/movies/metadata/invincible`, `libraries/movies/metadata/laika`, `libraries/series/collections/staz`) are ignored by git and will fail `check_config_paths.py` if added to `config.yml` without tracked YAML files.
- Most existing `.yml` files carry git executable mode `100755`; do not normalize file modes on unrelated files.
