<!-- markdownlint-disable MD033 MD041 -->
<h1 align="center">KOMETA_FILES</h1>

<p align="center">
  <a href="https://github.com/Wikid82/kometa_files/actions/workflows/validate.yml"><img src="https://github.com/Wikid82/kometa_files/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
</p>

<p align="center">
  <em>Built with these tools and technologies:</em>
</p>

<p align="center">
  <a href="https://kometa.wiki/en/latest/" title="Kometa"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons/png/kometa.png" alt="Kometa" width="60" height="60"></a>
  <a href="https://mediux.pro/" title="MediUX"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons@main/webp/mediux.webp" alt="MediUX" width="60" height="60"></a>
  <a href="https://www.themoviedb.org/" title="TMDB"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/tmdb.svg" alt="TMDB" width="60" height="60"></a>
  <a href="https://code.visualstudio.com" title="Visual Studio Code"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons@main/webp/visual-studio-code.webp" alt="Visual Studio Code" width="60" height="60"></a>
  <a href="https://getartcraft.com/" title="ArtCraft"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons@main/webp/artcraft.webp" alt="ArtCraft" width="60" height="60"></a>
  <a href="https://radarr.video" title="Radarr"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/radarr.svg" alt="Radarr" width="60" height="60"></a>
  <a href="https://sonarr.tv" title="Sonarr"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/sonarr.svg" alt="Sonarr" width="60" height="60"></a>
</p>

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Overlay Layout](#overlay-layout)
- [Repository Structure](#repository-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Using These Files](#using-these-files)
  - [Running with Helper Scripts](#running-with-helper-scripts)
- [Validating Changes](#validating-changes)
- [Contributing](#contributing)
- [Acknowledgments](#acknowledgments)

---

## Overview

My files' artwork is arranged around the positioning of the overlays I use. You may prefer different overlays in different positions—feel free to use these files as a template and replace the image URLs with your preferred links. See you in the rabbit hole!

> [!TIP]
> **What does `?foo=bar` do?**
> I can't always find premade posters that I like, so sometimes I make my own. Once they're in Plex, I occasionally make little tweaks—but MediUX keeps the same URL when you replace a file in place. Appending `?foo=bar` (thanks to a mod in the Kometa Reddit for the idea) tricks Kometa's cache into treating it as a new URL and downloading the updated poster.

---

## Features

- Prebuilt [Kometa](https://kometa.wiki/en/latest/) collection, metadata, overlay, and playlist files organized by studio/network.
- Matching custom poster sets (as much as possible) alongside collection artwork.
- Cross-library franchises like MonsterVerse and Lord of the Rings have corresponding TV Shows collections so related media is easy to browse together.
- Cross-library playlists in `playlists/` (timelines and themed shuffles across `Movies` and `TV Shows`).

---

## Overlay Layout

Custom posters and the templates in [`poster_template/`](poster_template/) are designed around the overlay positions configured in [`libraries/movies/overlays/`](libraries/movies/overlays/) and [`libraries/series/overlays/`](libraries/series/overlays/):

| Overlay | Position | File |
| --- | --- | --- |
| Content rating (US) | Bottom-left | `content_rating_us_movies.yml` / `content_rating_us_shows.yml` |
| Resolution / edition | Top-center | `resolution.yml` |
| Ratings (critic, audience, user) | Left-center | `ratings.yml` |
| MediaStinger | Top-right | `mediastinger.yml` |
| Ribbons (awards & top lists) | Bottom-right | `ribbons.yml` |

Templates for building matching posters are in [`poster_template/`](poster_template/) ([ArtCraft `.pcraft`](poster_template/poster_template.pcraft), [Photoshop `.psd`](poster_template/poster_template.psd), and a [layout preview](poster_template/poster_template_preview.png)).

---

## Repository Structure

```sh
kometa_files/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   ├── scripts/
│   │   └── check_config_paths.py   # Verifies config.yml paths exist in git
│   └── workflows/
│       ├── validate.yml            # Schema and config path checks on push/PR
│       └── triage.yml              # Issue and PR assignment
├── .vscode/
│   ├── extensions.json             # Recommends Red Hat YAML extension
│   ├── kometa-metadata.schema.json # Structural schema for metadata files
│   ├── settings.json               # Wires schema validation in VS Code
│   └── validate_metadata.py        # CLI sweep of all metadata YAML files
├── images/                         # Self-hosted .webp artwork (images/assets/ is gitignored)
├── libraries/
│   ├── movies/
│   │   ├── collections/
│   │   ├── metadata/
│   │   └── overlays/
│   └── series/
│       ├── collections/
│       ├── metadata/
│       └── overlays/
├── playlists/                      # Cross-library playlist definitions
├── poster_template/                # .pcraft, .psd, and preview PNG templates
├── scripts/                        # Docker helper scripts (.env is gitignored)
│   ├── .env.example
│   ├── movies_only/
│   └── tvshows_only/
├── config.yml                      # Sample Kometa config (secrets redacted as <private>)
├── renovate.json                   # Dependency and Docker digest pinning
└── README.md
```

---

## Getting Started

### Prerequisites

- [**Plex Media Server**](https://www.plex.tv/personal-media-server/)
- [**Kometa**](https://kometa.wiki/en/latest/)
- **Docker** (optional, if running Kometa via `scripts/`)

### Using These Files

- **Pick individual files:** Reference specific YAML files directly from your own Kometa config using `custom_repo`, `git`, or `url` pointing at this repository.
- **Use the full layout:** Clone this repo into your Kometa config folder at `/config/kometa_files` so the paths in [`config.yml`](config.yml) resolve directly. Remember that Kometa's `folder:` entries are **not recursive**, so each subfolder containing YAML files is listed explicitly.
- **Configure secrets:** Replace every `<private>` placeholder in [`config.yml`](config.yml) with your own Plex, TMDb, and optional service credentials before running. Never commit real tokens or URLs.

> [!WARNING]
> The sample [`config.yml`](config.yml) enables `sync_mode: sync`, `delete_below_minimum: true`, `delete_not_scheduled: true`, and `delete_playlist: true`. Review those settings carefully before running against a live Plex library—items removed from a list or unscheduled collections/playlists will be removed from Plex.

### Running with Helper Scripts

The shell scripts in [`scripts/`](scripts/) wrap `docker run` using a pinned `kometateam/kometa` image:

```sh
cp scripts/.env.example scripts/.env
# Edit scripts/.env to set KOMETA_CONFIG_DIR and TZ
```

Common scripts:
- `scripts/3_tests.sh` — Runs Kometa with `--tests`.
- `scripts/1_run.sh` — Full run across configured libraries.
- `scripts/2_run_file.sh` — Runs a single file specified via the `FILE` environment variable.
- `scripts/{collections,metadata,operations,overlays,playlists}_only.sh` — Runs a single phase.
- `scripts/movies_only/` and `scripts/tvshows_only/` — Scoped variants for a single library.

> [!CAUTION]
> `scripts/delete_collections.sh`, `scripts/movies_only/delete_collections.sh`, and `scripts/tvshows_only/delete_collections.sh` pass `--delete-collections` and will remove managed collections from Plex.

---

## Validating Changes

If you use VS Code, install the recommended **Red Hat YAML** extension from [`.vscode/extensions.json`](.vscode/extensions.json) for live schema validation on metadata files.

Before opening a pull request, run the same checks used by CI (requires Python 3 with `pyyaml` and `jsonschema`):

```sh
python3 .vscode/validate_metadata.py
python3 .github/scripts/check_config_paths.py
```

---

## Contributing

Contributions are welcome! Here are a few ways to contribute:

- [**Report Issues**](https://github.com/Wikid82/kometa_files/issues): Submit bugs or file requests for `kometa_files`.
- [**Join the Discussions**](https://github.com/Wikid82/kometa_files/discussions): Share your insights, provide feedback, or ask questions.
- **Submit Pull Requests**: Please preserve MediUX/creator attribution comments when adding or updating external artwork links, and run the validation commands above.

<details>
<summary>Contributor Graph</summary>
<br>
<p align="left">
  <a href="https://github.com/Wikid82/kometa_files/graphs/contributors">
    <img src="https://contrib.rocks/image?repo=Wikid82/kometa_files" alt="Contributor graph">
  </a>
</p>
</details>

---

## Acknowledgments

- Thanks to the [Kometa](https://kometa.wiki/en/latest/) team and community for the tooling and default overlays.
- Thanks to the poster creators on [MediUX](https://mediux.pro/), [TMDB](https://www.themoviedb.org/), and [ThePosterDB](https://theposterdb.com/) whose artwork powers many of these collections.
