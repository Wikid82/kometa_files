#!/usr/bin/env python3
"""Generate Zensical catalog pages and search index JSON from repo YAML files.

Outputs are written into gitignored paths under docs/ (so no duplicate Markdown
needs to be committed). Run before `zensical build` or `zensical serve`.

Usage:
    python3 scripts/generate_catalog.py
"""
from __future__ import annotations

import html
import json
import pathlib
import re
import shutil
import subprocess
import urllib.parse
from collections import Counter
from dataclasses import dataclass

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CONFIG_PATH = ROOT / "config.yml"
CONTAINER_PREFIX = "/config/kometa_files/"
REPO_BLOB_BASE = "https://github.com/Wikid82/kometa_files/blob/main/"
REPO_RAW_BASE = "https://raw.githubusercontent.com/Wikid82/kometa_files/refs/heads/main/"

SECTIONS = [
    (
        "movies-collections",
        "libraries/movies/collections",
        "Movie Collections",
        "Movie Collection",
        "TMDb collections, TMDb lists, and franchise collections for Movies.",
    ),
    (
        "movies-metadata",
        "libraries/movies/metadata",
        "Movie Metadata",
        "Movie Metadata",
        "Poster, background, and metadata overrides for Movies.",
    ),
    (
        "series-collections",
        "libraries/series/collections",
        "TV Collections",
        "TV Collection",
        "Show and franchise collections for TV Shows.",
    ),
    (
        "series-metadata",
        "libraries/series/metadata",
        "TV Metadata",
        "TV Metadata",
        "Series, season, and episode artwork and metadata overrides for TV Shows.",
    ),
    (
        "playlists",
        "playlists",
        "Playlists",
        "Playlist",
        "Cross-library timelines and themed playlists.",
    ),
]

OVERLAY_INFO = [
    (
        "Content Rating (US)",
        "Bottom-left",
        "libraries/movies/overlays/content_rating_us_movies.yml",
        "libraries/series/overlays/content_rating_us_shows.yml",
    ),
    (
        "Resolution / Edition",
        "Top-center",
        "libraries/movies/overlays/resolution.yml",
        "libraries/series/overlays/resolution.yml",
    ),
    (
        "Ratings (critic, audience, user)",
        "Left-center",
        "libraries/movies/overlays/ratings.yml",
        "libraries/series/overlays/ratings.yml",
    ),
    (
        "MediaStinger",
        "Top-right",
        "libraries/movies/overlays/mediastinger.yml",
        "libraries/series/overlays/mediastinger.yml",
    ),
    (
        "Ribbons (awards & top lists)",
        "Bottom-right",
        "libraries/movies/overlays/ribbons.yml",
        "libraries/series/overlays/ribbons.yml",
    ),
]

URL_RE = re.compile(r"https?://[^\s\"'<>)\]]+")
MEDIUX_SET_RE = re.compile(r"https?://(?:www\.)?mediux\.(?:io|pro)/(?:sets|boxsets)/\d+")
ID_TOKEN_RE = re.compile(r"\b(?:tt\d+|set-\d+|boxset-\d+)\b", re.IGNORECASE)


@dataclass
class ArtworkItem:
    label: str
    url: str
    is_background: bool = False


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "item"


def github_blob_url(rel_path: str) -> str:
    return REPO_BLOB_BASE + urllib.parse.quote(rel_path, safe="/")


def github_raw_url(rel_path: str) -> str:
    return REPO_RAW_BASE + urllib.parse.quote(rel_path, safe="/")


def tracked_files() -> list[str]:
    try:
        out = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        return sorted(out.splitlines())
    except (OSError, subprocess.CalledProcessError):
        return sorted(
            p.relative_to(ROOT).as_posix()
            for p in ROOT.rglob("*.yml")
            if ".git" not in p.parts and "site" not in p.parts
        )


def load_config_refs() -> tuple[set[str], set[str], dict]:
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8")) or {}
    active_folders: set[str] = set()
    active_files: set[str] = set()
    for lib in (cfg.get("libraries") or {}).values():
        for key in ("collection_files", "metadata_files", "overlay_files"):
            for item in (lib or {}).get(key) or []:
                if not isinstance(item, dict):
                    continue
                if isinstance(item.get("folder"), str) and item["folder"].startswith(CONTAINER_PREFIX):
                    active_folders.add(item["folder"][len(CONTAINER_PREFIX):].strip("/"))
                if isinstance(item.get("file"), str) and item["file"].startswith(CONTAINER_PREFIX):
                    active_files.add(item["file"][len(CONTAINER_PREFIX):].strip("/"))
    for item in cfg.get("playlist_files") or []:
        if isinstance(item, dict) and isinstance(item.get("folder"), str) and item["folder"].startswith(CONTAINER_PREFIX):
            active_folders.add(item["folder"][len(CONTAINER_PREFIX):].strip("/"))
    return active_folders, active_files, cfg


def code_fence(text: str, lang: str = "yaml") -> str:
    max_run = max((len(m.group(0)) for m in re.finditer(r"`+", text)), default=2)
    fence = "`" * max(3, max_run + 1)
    return f"{fence}{lang}\n{text.rstrip()}\n{fence}"


def md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def detect_hosts_and_tags(raw_text: str, data: dict) -> tuple[list[str], list[str], list[str]]:
    tags: list[str] = []
    seen_tags: set[str] = set()

    def add_tag(tag: str) -> None:
        if tag not in seen_tags:
            seen_tags.add(tag)
            tags.append(tag)

    lower = raw_text.lower()
    if "img.mediux." in lower or "mediux.io" in lower or "mediux.pro" in lower:
        add_tag("mediux")
    if "image.tmdb.org" in lower or "themoviedb.org" in lower:
        add_tag("tmdb")
    if "theposterdb.com" in lower:
        add_tag("theposterdb")
    if "imdb.com" in lower or "imdb_list" in lower or re.search(r"\btt\d{5,}\b", raw_text):
        add_tag("imdb")
    if "raw.githubusercontent.com/wikid82/kometa_files/" in lower:
        add_tag("repo-art")
    if "mapping_id:" in raw_text:
        add_tag("mapping_id")
    if "plex_search:" in raw_text:
        add_tag("plex_search")

    ids: set[str] = set(m.group(0).lower() for m in ID_TOKEN_RE.finditer(raw_text))
    for kind, num in re.findall(r"\b(set|boxset)\s*#(\d+)\b", raw_text, re.IGNORECASE):
        ids.add(f"{kind.lower()}-{num}")
        ids.add(num)
    for num in re.findall(r"(?:collection|list|movie|tv)/(\d+)", raw_text):
        ids.add(num)
    for num in re.findall(r"mapping_id:\s*[\"']?(\d+|tt\d+)", raw_text):
        ids.add(num)
    md = data.get("metadata")
    if isinstance(md, dict):
        for k in md:
            ks = str(k)
            if re.fullmatch(r"\d+|tt\d+", ks):
                ids.add(ks.lower())

    mediux_sets = sorted(set(MEDIUX_SET_RE.findall(raw_text)))
    return tags, sorted(ids), mediux_sets


def collect_metadata_details(md: dict) -> tuple[str, list[ArtworkItem], list[str]]:
    extra_tags: list[str] = []
    art: list[ArtworkItem] = []
    seen_urls: set[str] = set()
    season_count = 0
    episode_count = 0

    def add_art(label: str, url: object, is_bg: bool = False) -> None:
        if (
            isinstance(url, str)
            and url.startswith(("http://", "https://"))
            and url not in seen_urls
            and len(art) < 8
        ):
            seen_urls.add(url)
            art.append(ArtworkItem(label=label, url=url, is_background=is_bg))

    for item_key, item_val in md.items():
        if not isinstance(item_val, dict):
            continue
        label = str(item_key)
        if "match" in item_val and "boxset" in label.lower():
            if "boxset" not in extra_tags:
                extra_tags.append("boxset")
        add_art(f"{label} poster", item_val.get("url_poster"), False)
        add_art(f"{label} background", item_val.get("url_background"), True)
        seasons = item_val.get("seasons")
        if isinstance(seasons, dict):
            season_count += len(seasons)
            for s_key, s_val in seasons.items():
                if not isinstance(s_val, dict):
                    continue
                add_art(f"Season {s_key} poster", s_val.get("url_poster"), False)
                eps = s_val.get("episodes")
                if isinstance(eps, dict):
                    episode_count += len(eps)

    count = len(md)
    parts = [f"{count} {'item' if count == 1 else 'items'}"]
    if season_count:
        extra_tags.append("seasons")
        parts.append(f"{season_count} {'season' if season_count == 1 else 'seasons'}")
    if episode_count:
        extra_tags.append("episodes")
        parts.append(f"{episode_count} {'episode' if episode_count == 1 else 'episodes'}")
    return ", ".join(parts), art, extra_tags


def collect_group_details(group: dict, default_kind: str) -> tuple[str, str, list[ArtworkItem], str | None, str | None]:
    builder_labels: list[str] = []
    art: list[ArtworkItem] = []
    seen_urls: set[str] = set()
    source_url: str | None = None
    source_label: str | None = None

    def add_art(label: str, url: object, is_bg: bool = False) -> None:
        if (
            isinstance(url, str)
            and url.startswith(("http://", "https://"))
            and url not in seen_urls
            and len(art) < 8
        ):
            seen_urls.add(url)
            art.append(ArtworkItem(label=label, url=url, is_background=is_bg))

    for name, body in group.items():
        if not isinstance(body, dict):
            continue
        if "tmdb_collection_details" in body:
            builder_labels.append("TMDb Collection")
            val = body["tmdb_collection_details"]
            if isinstance(val, str) and val.startswith(("http://", "https://")) and not source_url:
                source_url, source_label = val, "TMDb"
        elif "tmdb_list_details" in body:
            builder_labels.append("TMDb List")
            val = body["tmdb_list_details"]
            if isinstance(val, str) and val.startswith(("http://", "https://")) and not source_url:
                source_url, source_label = val, "TMDb"
        elif "tmdb_list" in body:
            builder_labels.append("TMDb List")
            val = body["tmdb_list"]
            if isinstance(val, str) and val.startswith(("http://", "https://")) and not source_url:
                source_url, source_label = val, "TMDb"
        elif "imdb_list" in body:
            builder_labels.append("IMDb List")
            val = body["imdb_list"]
            if isinstance(val, dict) and isinstance(val.get("list_id"), str) and not source_url:
                source_url = f"https://www.imdb.com/list/{val['list_id']}/"
                source_label = "IMDb"
            elif isinstance(val, str) and val.startswith(("http://", "https://")) and not source_url:
                source_url, source_label = val, "IMDb"
        elif "plex_search" in body:
            builder_labels.append("Plex Search")
        elif "tmdb_show" in body:
            builder_labels.append("TMDb Show")
        elif "tmdb_movie" in body:
            builder_labels.append("TMDb Movie")

        add_art(f"{name} poster", body.get("url_poster"), False)
        add_art(f"{name} background", body.get("url_background"), True)

    summary = ", ".join(dict.fromkeys(builder_labels)) or f"{len(group)} {default_kind}"
    if "collection" in default_kind and len(group) == 1:
        only_body = next(iter(group.values()))
        if isinstance(only_body, dict) and isinstance(only_body.get("collection_mode"), str):
            summary += f" ({only_body['collection_mode']})"
    return summary, default_kind, art, source_url, source_label


def write_entry_page(
    out_path: pathlib.Path,
    entry_meta: dict,
    raw_text: str,
    artwork: list[ArtworkItem],
    mediux_sets: list[str],
    note: str | None,
) -> None:
    fm = yaml.safe_dump(entry_meta, allow_unicode=True, sort_keys=False).strip()
    lines = ["---", fm, "---", "", f"# {entry_meta['title']}", ""]
    if note:
        lines.extend([note, ""])

    lines.extend(
        [
            "## Quick Reference",
            "",
            f"- **Repository path:** `{entry_meta['yaml_path']}`",
            f"- **Container path:** `{CONTAINER_PREFIX}{entry_meta['yaml_path']}`",
            "",
            "Use this file directly in Kometa:",
            "",
            code_fence(f"- url: {entry_meta['raw_url']}", "yaml"),
            "",
        ]
    )

    if mediux_sets:
        lines.extend(["## Referenced MediUX Sets", ""])
        for url in mediux_sets:
            lines.append(f"- [{url}]({url})")
        lines.append("")

    if artwork:
        lines.extend(["## Artwork Preview", "", '<div class="kf-art-grid">'])
        for item in artwork:
            cls = "kf-art-card kf-art-card--bg" if item.is_background else "kf-art-card"
            esc_url = html.escape(item.url, quote=True)
            esc_label = html.escape(item.label)
            lines.append(
                f'  <a class="{cls}" href="{esc_url}" target="_blank" rel="noopener noreferrer">'
                f'<img src="{esc_url}" alt="{esc_label}" loading="lazy" referrerpolicy="no-referrer">'
                f"<span>{esc_label}</span></a>"
            )
        lines.extend(["</div>", ""])

    lines.extend(["## YAML", "", code_fence(raw_text, "yaml"), ""])
    out_path.write_text("\n".join(lines), encoding="utf-8")


def write_section_index(
    out_dir: pathlib.Path,
    title: str,
    description: str,
    items: list[tuple[dict, str]],
) -> None:
    lines = [
        "---",
        yaml.safe_dump({"title": title, "description": description}, allow_unicode=True, sort_keys=False).strip(),
        "---",
        "",
        f"# {title}",
        "",
        description,
        "",
        f"**{len(items)} files** total.",
        "",
        "| Name | Studio / Network | Details | Status |",
        "| --- | --- | --- | --- |",
    ]
    for entry, filename in items:
        status_label = "Active" if entry["status"] == "active" else "Commented"
        lines.append(
            f"| [{md_cell(entry['title'])}]({filename}) | "
            f"`{md_cell(entry['studio'])}` | "
            f"{md_cell(entry['summary'])} | {status_label} |"
        )
    lines.append("")
    (out_dir / "index.md").write_text("\n".join(lines), encoding="utf-8")


def write_overlays_page(active_files: set[str], cfg: dict) -> int:
    out_dir = DOCS / "overlays"
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        "---",
        yaml.safe_dump(
            {
                "title": "Overlays",
                "description": "Vendored Kometa default overlay files and layout positions.",
            },
            allow_unicode=True,
            sort_keys=False,
        ).strip(),
        "---",
        "",
        "# Overlays",
        "",
        "These overlay YAML files are vendored Kometa defaults. Custom poster artwork is positioned around them—customize behavior via `template_variables:` in `config.yml` rather than editing the overlay files directly.",
        "",
        "| Overlay | Position | Movies | TV Shows |",
        "| --- | --- | --- | --- |",
    ]
    for name, pos, m_path, s_path in OVERLAY_INFO:
        m_status = "active" if m_path in active_files else "commented"
        s_status = "active" if s_path in active_files else "commented"
        lines.append(
            f"| {name} | {pos} | "
            f"[Movies YAML]({github_blob_url(m_path)}) ({m_status}) | "
            f"[TV Shows YAML]({github_blob_url(s_path)}) ({s_status}) |"
        )

    lines.extend(["", "## Configured `ratings.yml` Template Variables", ""])
    for lib_name in ("Movies", "TV Shows"):
        lib = (cfg.get("libraries") or {}).get(lib_name) or {}
        for item in lib.get("overlay_files") or []:
            if isinstance(item, dict) and str(item.get("file", "")).endswith("/ratings.yml"):
                tv = item.get("template_variables")
                if tv:
                    lines.extend([f"### {lib_name}", "", code_fence(yaml.safe_dump(tv, sort_keys=False), "yaml"), ""])

    (out_dir / "index.md").write_text("\n".join(lines), encoding="utf-8")
    return len(OVERLAY_INFO) * 2


def clean_generated_dirs() -> None:
    targets = [DOCS / "data", DOCS / "overlays"] + [DOCS / s[0] for s in SECTIONS]
    for target in targets:
        if target.exists():
            shutil.rmtree(target)


def main() -> int:
    clean_generated_dirs()
    files = tracked_files()
    active_folders, active_files, cfg = load_config_refs()

    all_entries: list[dict] = []
    categories_out: list[dict] = []
    studio_counts: Counter[str] = Counter()

    for section_id, base_dir, section_title, section_label, section_desc in SECTIONS:
        out_dir = DOCS / section_id
        out_dir.mkdir(parents=True, exist_ok=True)
        matched_files = [f for f in files if f.startswith(base_dir + "/") and f.endswith(".yml")]
        section_items: list[tuple[dict, str]] = []
        used_slugs: set[str] = set()

        for rel_path in matched_files:
            path = ROOT / rel_path
            raw_text = path.read_text(encoding="utf-8")
            data = yaml.safe_load(raw_text) or {}
            if not isinstance(data, dict):
                data = {}

            sub_rel = rel_path[len(base_dir) + 1 :]
            folder = pathlib.PurePosixPath(rel_path).parent.as_posix()
            studio_raw = pathlib.PurePosixPath(sub_rel).parent.as_posix()
            studio = "root" if studio_raw in ("", ".") else studio_raw
            status = "active" if (folder in active_folders or rel_path in active_files) else "commented"

            base_slug = slugify(sub_rel.removesuffix(".yml"))
            slug = base_slug
            suffix = 2
            while slug in used_slugs:
                slug = f"{base_slug}-{suffix}"
                suffix += 1
            used_slugs.add(slug)

            tags, ids, mediux_sets = detect_hosts_and_tags(raw_text, data)
            note: str | None = None
            source_url: str | None = None
            source_label: str | None = None
            artwork: list[ArtworkItem] = []

            if isinstance(data.get("collections"), dict) and data["collections"]:
                colls = data["collections"]
                title = next(iter(colls.keys())) if len(colls) == 1 else pathlib.PurePosixPath(rel_path).stem
                summary, _, artwork, source_url, source_label = collect_group_details(colls, "collection")
            elif isinstance(data.get("playlists"), dict) and data["playlists"]:
                pls = data["playlists"]
                title = next(iter(pls.keys())) if len(pls) == 1 else pathlib.PurePosixPath(rel_path).stem
                summary, _, artwork, source_url, source_label = collect_group_details(pls, "playlist")
            elif isinstance(data.get("metadata"), dict) and data["metadata"]:
                title = pathlib.PurePosixPath(rel_path).stem
                summary, artwork, extra_tags = collect_metadata_details(data["metadata"])
                for t in extra_tags:
                    if t not in tags:
                        tags.append(t)
                if "collections" in section_id:
                    tags.append("metadata-in-collections")
                    note = (
                        "> **Note:** This file defines a top-level `metadata:` block while stored under "
                        f"`{base_dir}/`."
                    )
            else:
                title = pathlib.PurePosixPath(rel_path).stem
                summary = "YAML file"

            if not source_url and mediux_sets:
                source_url = mediux_sets[0]
                source_label = "MediUX"

            entry_meta = {
                "title": str(title),
                "kind": "entry",
                "section": section_id,
                "section_label": section_label,
                "studio": studio,
                "status": status,
                "summary": summary,
                "yaml_path": rel_path,
                "github_url": github_blob_url(rel_path),
                "raw_url": github_raw_url(rel_path),
                "tags": tags,
            }
            if source_url and source_label:
                entry_meta["source_url"] = source_url
                entry_meta["source_label"] = source_label

            write_entry_page(out_dir / f"{slug}.md", entry_meta, raw_text, artwork, mediux_sets, note)

            search_blob = " ".join(
                [
                    entry_meta["title"],
                    pathlib.PurePosixPath(rel_path).stem,
                    section_title,
                    section_label,
                    studio,
                    status,
                    summary,
                    rel_path,
                    " ".join(tags),
                    " ".join(ids),
                ]
            ).lower()

            catalog_entry = {
                "title": entry_meta["title"],
                "url": f"{section_id}/{slug}/",
                "section": section_id,
                "section_label": section_label,
                "studio": studio,
                "status": status,
                "summary": summary,
                "path": rel_path,
                "tags": tags,
                "search": search_blob,
            }
            section_items.append((catalog_entry, f"{slug}.md"))
            all_entries.append(catalog_entry)
            studio_counts[studio] += 1

        section_items.sort(key=lambda pair: (pair[0]["title"].lower(), pair[0]["path"].lower()))
        write_section_index(out_dir, section_title, section_desc, section_items)
        categories_out.append(
            {
                "id": section_id,
                "title": section_title,
                "url": f"{section_id}/",
                "count": len(section_items),
                "description": section_desc,
            }
        )

    overlay_file_count = write_overlays_page(active_files, cfg)
    categories_out.append(
        {
            "id": "overlays",
            "title": "Overlays",
            "url": "overlays/",
            "count": overlay_file_count,
            "description": "Vendored Kometa default overlays and layout positions.",
        }
    )

    all_entries.sort(key=lambda e: (e["title"].lower(), e["path"].lower()))
    active_count = sum(1 for e in all_entries if e["status"] == "active")
    catalog = {
        "stats": {
            "total_entries": len(all_entries),
            "active_entries": active_count,
            "commented_entries": len(all_entries) - active_count,
            "total_studios": len(studio_counts),
            "overlay_files": overlay_file_count,
        },
        "categories": categories_out,
        "studios": [
            {"name": name, "count": count}
            for name, count in sorted(studio_counts.items(), key=lambda kv: kv[0].lower())
        ],
        "entries": all_entries,
    }

    data_dir = DOCS / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")

    print(
        f"Generated {len(all_entries)} catalog pages ({active_count} active, "
        f"{len(all_entries) - active_count} commented), 1 overlays page, and docs/data/catalog.json."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
