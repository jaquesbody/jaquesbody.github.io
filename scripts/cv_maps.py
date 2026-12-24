#!/usr/bin/env python3
"""Update the CV graph data from the Obsidian vault.

Reads data/cv_maps.json (curated public labels, summaries and skills), scans the
vault for idea evidence, then updates each idea's corpus score, strength band,
built link and evidence. No model, no network, Python standard library only.

Run from anywhere:
    python3 scripts/cv_maps.py
    python3 scripts/cv_maps.py --check
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "cv_maps.json"
DEFAULT_VAULT = Path(os.environ.get("CV_VAULT", "~/obsidian/jaquesbody-vault")).expanduser()
BANDS = (("high", 0.95), ("medium", 0.60), ("low", 0.30))


def load_markdown(vault: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    for path in vault.rglob("*.md"):
        rel = path.relative_to(vault).as_posix()
        parts = rel.split("/")
        if any(part.startswith(".") for part in parts):
            continue
        if parts[0] in {"archive", "_agent"}:
            continue
        try:
            files[rel] = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
    return files


def parse_parked(text: str) -> dict[str, str]:
    entries: dict[str, str] = {}
    current: str | None = None
    buffer: list[str] = []
    for line in text.splitlines():
        match = re.match(r"^- \*\*(.+?)\*\*\s*(?:—|-)?\s*(.*)$", line)
        if match:
            if current is not None:
                entries[current] = "\n".join(buffer).strip()
            current = match.group(1).strip()
            buffer = [match.group(2)]
            continue
        if current is None:
            continue
        if re.match(r"^#+\s", line):
            entries[current] = "\n".join(buffer).strip()
            current = None
            buffer = []
        else:
            buffer.append(line)
    if current is not None:
        entries[current] = "\n".join(buffer).strip()
    return entries


def word_count(text: str) -> int:
    return len(re.findall(r"[\w'-]+", text))


def stage_for(source: str) -> float:
    path, _, entry = source.partition("#")
    if entry and path == "_parked.md":
        return 0.40
    if path.startswith("projects/_ideas/next-level/"):
        return 1.00
    if path.startswith("projects/_ideas/spitball/"):
        return 0.70
    if re.match(r"projects/[^/]+/[Ii]deas\.md$", path):
        return 0.70
    return 0.65


def source_text(source: str, vault: Path, markdown: dict[str, str], parked: dict[str, str]) -> str | None:
    path, sep, entry = source.partition("#")
    if sep and path == "_parked.md":
        return parked.get(entry)
    if path in markdown:
        return markdown[path]
    target = vault / path
    if target.is_file():
        try:
            return target.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            return None
    return None


def mention_count(name: str, own_sources: list[str], markdown: dict[str, str]) -> int:
    if not name:
        return 0
    own = {source.partition("#")[0] for source in own_sources}
    count = 0
    pattern = re.compile(r"(?<!\w)" + re.escape(name) + r"(?!\w)", re.IGNORECASE)
    for rel, text in markdown.items():
        if rel in own:
            continue
        if pattern.search(text):
            count += 1
    return count


def site_project_urls() -> dict[str, str]:
    projects: dict[str, str] = {}
    folder = ROOT / "content" / "projects"
    if not folder.is_dir():
        return projects
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        match = re.search(r"^title:\s*[\"']?(.+?)[\"']?\s*$", text, re.M)
        if match:
            projects[match.group(1).strip().casefold()] = f"/projects/{path.stem}"
    return projects


def vault_built(vault: Path) -> set[str]:
    folder = vault / "projects" / "_built"
    names: set[str] = set()
    if not folder.is_dir():
        return names
    for path in folder.iterdir():
        if path.is_dir():
            names.add(path.name.casefold())
        elif path.suffix.lower() == ".md":
            names.add(path.stem.casefold())
    return names


def idea_briefs(markdown: dict[str, str], ignored: set[str]) -> list[str]:
    found: list[str] = []
    for rel in sorted(markdown):
        if rel in ignored:
            continue
        if rel.startswith("projects/_ideas/next-level/") and rel.endswith(".md"):
            found.append(rel)
        elif rel.startswith("projects/_ideas/spitball/") and rel.endswith(".md"):
            found.append(rel)
    return found


def update(vault: Path, data: dict, check: bool) -> tuple[int, list[str]]:
    markdown = load_markdown(vault)
    parked = parse_parked(markdown.get("_parked.md", ""))
    projects = site_project_urls()
    built_names = vault_built(vault)
    ignored = set(data.get("ignored_sources", []))
    warnings: list[str] = []
    idea_map = next((m for m in data.get("maps", []) if m.get("key") == "idea"), None)
    if not idea_map:
        raise SystemExit("No idea map in data/cv_maps.json")

    scored: list[tuple[float, float, str, dict]] = []
    used_sources: set[str] = set()
    verified_built = 0

    for item in idea_map["items"]:
        name = item.get("name", "")
        sources = item.get("sources", [])
        texts: list[str] = []
        stages: list[float] = []
        words = 0
        mentions = 0
        for source in sources:
            used_sources.add(source.partition("#")[0])
            text = source_text(source, vault, markdown, parked)
            if text is None:
                warnings.append(f"missing source for {name}: {source}")
                continue
            texts.append(text)
            words += word_count(text)
            stages.append(stage_for(source))
            if "#" in source:
                label = source.partition("#")[2]
            else:
                label = Path(source).stem
                if label.casefold() in {"ideas", "idea", "project", "readme"}:
                    label = Path(source).parent.name
            mentions += mention_count(label, sources, markdown)
        if not texts:
            warnings.append(f"no corpus text for {name}; keeping previous strength")
            scored.append((float(item.get("strength", 0.5)), float(item.get("strength", 0.5)), name, item))
            continue

        stage = max(stages) if stages else 0.40
        length = min(1.0, math.log1p(words) / math.log1p(250.0))
        mention_score = min(1.0, mentions / 6.0)
        score = 0.55 * stage + 0.30 * length + 0.15 * mention_score
        score = round(min(1.0, max(0.0, score)), 3)

        built_project = item.get("built_project")
        if built_project:
            in_vault = built_project.casefold() in built_names
            url = projects.get(built_project.casefold())
            if in_vault and url:
                item["built"] = {"name": built_project, "url": url}
                verified_built += 1
                score = 1.0
            else:
                item.pop("built", None)
                missing = []
                if not in_vault:
                    missing.append("vault projects/_built")
                if not url:
                    missing.append("site content/projects")
                warnings.append(f"built project for {name} not verified ({', '.join(missing)}): {built_project}")
        else:
            item.pop("built", None)

        old_strength = float(item.get("strength", 0.5))
        scored.append((score, old_strength, name, item))

    # Rank the corpus scores into the same three visual rings the map uses.
    scored.sort(key=lambda row: (-row[0], -row[1], row[2]))
    total = len(scored)
    high_count = math.ceil(total / 3)
    medium_count = math.ceil((total - high_count) / 2)
    for index, (score, _old, _name, item) in enumerate(scored):
        if index < high_count:
            band, strength = BANDS[0]
        elif index < high_count + medium_count:
            band, strength = BANDS[1]
        else:
            band, strength = BANDS[2]
        item["strength"] = strength
        item["corpus"] = {
            "score": score,
            "band": band,
            "sources": len(item.get("sources", [])),
        }

    mapped_sources = used_sources | ignored
    unmapped = [rel for rel in idea_briefs(markdown, ignored) if rel not in mapped_sources]
    if unmapped:
        warnings.append(f"{len(unmapped)} unmapped vault idea note(s):")
        warnings.extend(f"  {rel}" for rel in unmapped)

    serialized = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if check:
        current = DATA.read_text(encoding="utf-8") if DATA.exists() else ""
        if current != serialized:
            warnings.append("data/cv_maps.json is out of date; run python3 scripts/cv_maps.py")
        return verified_built, warnings
    DATA.write_text(serialized, encoding="utf-8")
    return verified_built, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", type=Path, default=DEFAULT_VAULT, help="Obsidian vault path")
    parser.add_argument("--check", action="store_true", help="report drift without writing")
    args = parser.parse_args()
    if not args.vault.is_dir():
        print(f"Vault not found: {args.vault}", file=sys.stderr)
        return 2
    data = json.loads(DATA.read_text(encoding="utf-8"))
    verified, warnings = update(args.vault, data, args.check)
    idea_map = next(m for m in data["maps"] if m["key"] == "idea")
    bands = {b: sum(1 for i in idea_map["items"] if i.get("corpus", {}).get("band") == b) for b, _ in BANDS}
    print(f"Ideas: {len(idea_map['items'])} rescored ({bands['high']} high, {bands['medium']} medium, {bands['low']} low); built links verified: {verified}")
    for warning in warnings:
        print(f"warning: {warning}")
    if args.check:
        return 1 if warnings else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
