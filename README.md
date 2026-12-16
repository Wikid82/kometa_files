<!-- markdownlint-disable MD033 MD041 -->
<h1 align="center">KOMETA_FILES</h1>

<p align="center">
  <em>Built with these tools and technologies:</em>
</p>

<p align="center">
  <a href="https://kometa.wiki/en/latest/" title="Kometa"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons/png/kometa.png" alt="Kometa" width="60" height="60"></a>
</p>
<p align="center">
  <a href="https://mediux.pro/" title="MediUX"><img src="https://mediux.pro/mediux.svg" alt="MediUX" width="40" height="40"></a>
  <a href="https://www.themoviedb.org/" title="TMDB"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/tmdb.svg" alt="TMDB" width="40" height="40"></a>
  <a href="https://code.visualstudio.com" title="Visual Studio Code"><img src="https://upload.wikimedia.org/wikipedia/commons/thumb/9/9a/Visual_Studio_Code_1.35_icon.svg/2048px-Visual_Studio_Code_1.35_icon.svg.png" alt="Visual Studio Code" width="40" height="40"></a>
  <a href="https://gimp.org" title="GIMP"><img src="https://raw.githubusercontent.com/Wikid82/kometa_files/refs/heads/main/images/.readme/gimp.webp" alt="GIMP" width="40" height="40"></a>
</p>
<p align="center">
  <a href="https://radarr.video" title="Radarr"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/radarr.svg" alt="Radarr" width="30" height="30"></a>
  <a href="https://sonarr.tv" title="Sonarr"><img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/sonarr.svg" alt="Sonarr" width="30" height="30"></a>
</p>

Table of Contents

- [📍 Overview](#-overview)
- [👾 Features](#-features)
- [📂 Repository Structure](#-repository-structure)
- [🚀 Getting Started](#-getting-started)
  - [🔖 Prerequisites](#-prerequisites)
  - [📦 Kometa Configuration](#-kometa-configuration)
- [🤝 Contributing](#-contributing)
- [🙌 Acknowledgments](#-acknowledgments)

<hr>

## 📍 Overview

<code>❯ My files' artwork are based on the positioning of the overlays I use. You may prefer different overlays in different positions. Feel free to use these files as a template. Just replace the image urls with your prefered links. See you in the rabbit hole!  </code>

<code>❯ ?foo=bar: What does that mean?
  I can't always find premade posters that I like. When I don't, I make my own. Once they are in Plex, sometimes I don't like them as much as I thought and I do little tweeks. MediUX does not generate a new link when updating a file. I apply the ?foo=bar (thanks to a mod in the Kometa Reddit for the idea). This then fools the Kometa cache that its a new link and will download the updated poster.   </code>

---

## 👾 Features

<code>❯ Prebuilt Kometa files that pull everything together for a well groomed media server. Pulling the respective files will create a collection and add custom matching (as much as possible) posters. With collections like MonsterVerse or Lord of The Rings there is a corisponding TV Shows collection as well and can all be viewed in one easy collection. </code>

---

## 📂 Repository Structure

```sh
└── kometa_files/
    ├── .github
    │   └── ISSUE_TEMPLATE
    ├── images
    ├── libraries
    │   ├── movies
    │   │     ├── collections
    │   │     ├── metadata
    │   │     └── overlays
    │   └── series
    │         ├── collections
    │         ├── metadata
    │         └── overlays    
    ├── playlists
    ├── README.md 
    └── config.yml.template
```

## 🚀 Getting Started

### 🔖 Prerequisites

- [**Plex Media Server**](https://www.plex.tv/personal-media-server/)
- [**Kometa**](https://kometa.wiki/en/latest/)

### 📦 Kometa Configuration

- [**Sample Kometa Config File**](https://github.com/Wikid82/kometa_files/blob/main/config.yml)

## Kometa MediUX Resolver (fast-runner)

This repository now includes the Kometa MediUX Resolver — a small CLI tool that
discovers MediUX artwork (title cards, posters, backdrops) and proposes safe
additions to existing Kometa metadata YAML files.

Quick usage (from repository root):

```sh
# dry-run
python3 scripts/kometa_mediux_resolver/kometa_mediux_resolver.py --root . --output /tmp/changes.json

# or use the convenience wrapper (tries .venv if present)
scripts/kometa-resolver --root . --output /tmp/changes.json

# apply changes (creates timestamped backups)
scripts/kometa-resolver --root . --apply --require-probe-ok --output /tmp/changes.json
```

Notes:

- The resolver updates existing metadata files only; it will not create new files.
- For Docker usage, mount the folder containing your Kometa YAMLs and pass that
  mount path to `--root` so the tool can modify files in-place.

## 🤝 Contributing

Contributions are welcome! Here are several ways you can contribute:

- **[Report Issues](https://github.com/Wikid82/kometa_files/issues)**: Submit bugs found or log feature requests for the `kometa_files` project.
- **[Join the Discussions](https://github.com/Wikid82/kometa_files/discussions)**: Share your insights, provide feedback, or ask questions.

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

## 🙌 Acknowledgments

- Readme built with <a href="https://readme-ai.streamlit.app">ReadMe.AI</a>

---
<p align="center"><a href="https://www.buymeacoffee.com/Wikid82" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 60px !important;width: 217px !important;" ></a></p>

<p style="font-size: 50%;" align="center"> Support is not necessary, but greatly appriciated. It goes to expanding the server to test requests. If you fave a request,  <a href="https://github.com/Wikid82/kometa_files/issues"> submit it here.</a></p>
