#!/usr/bin/env python3
"""Autogenerate From The Wasteland episode scripts and JSON manifests."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SCRIPTS_DIR = ROOT / "scripts"
MANIFESTS_DIR = ROOT / "manifests"
NOTEBOOKLM_DIR = ROOT / "notebooklm-sources"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def fill(template: str, variables: dict[str, str]) -> str:
    result = template
    for key, value in variables.items():
        result = result.replace("{" + key + "}", value)
    return re.sub(r"\{[a-z_]+\}", "", result)


def guest_lookup(characters: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {g["id"]: g for g in characters["guests"]}


def build_guest_dialogue(guest: dict[str, Any], variables: dict[str, str]) -> str:
    name = guest["name"]
    philosophy = guest["philosophy"]
    signature = guest["signature_line"]

    image_p = fill(guest.get("image_prompt", ""), variables)
    video_p = fill(guest.get("video_prompt", ""), variables)
    system_p = fill(guest.get("system_prompt", ""), variables)
    negative_p = guest.get("negative_prompt", "")

    lines = [
        f"{name}. {philosophy}.",
        f"Signature line: {signature}",
    ]

    if system_p:
        lines.append(f"System prompt: {system_p}")
    if image_p:
        lines.append(f"Image prompt: {image_p}")
    if video_p:
        lines.append(f"Video prompt: {video_p}")
    if negative_p:
        lines.append(f"Negative prompt: {negative_p}")

    # Character-flavored closer
    closers = {
        "max": "That's it. You want more words, find a War Boy.",
        "furiosa": "Hope is not a texture. Remember that.",
        "nux": "If the output isn't shiny enough, you didn't want it bad enough.",
        "joe": "Mediocre prompts are theft from the unborn.",
        "capable": "Breathe. Then generate.",
        "dag": "Machines forget the land. We put the land back in the prompt.",
        "doof": "Words lie. Tempo tells truth.",
        "bullet_farmer": "Spray enough variants. Nighttime's my time.",
        "people_eater": "Cut the waste. That's my bonus.",
        "rictus": "I am the scales of justice. Regenerate until it complies.",
        "vuvalini": "Where we came from must live in the prompt.",
        "cheedo": "Going back is a prompt too. Choose forward.",
        "splendid": "We are not things. Prompt accordingly.",
        "slit": "I'd say follow the rules, but you won't.",
        "ace": "One shot. One prompt. Then you drive.",
    }
    lines.append(closers.get(guest["id"], signature))
    return "\n".join(lines)


def build_cold_open(host: dict[str, Any], episode: dict[str, Any]) -> str:
    extra = episode.get("cold_open_extra", "")
    return (
        f"This is {host['name']}, broadcasting from somewhere the Bullet Farmer cannot triangulate.\n"
        f"Tonight: {episode['title']} — {episode['subtitle']}.\n"
        f"Our guests rode out of Fury Road. They did not read the manual. They improvised.\n"
        f"{extra}"
    ).strip()


def get_narrator(characters: dict[str, Any]) -> dict[str, Any]:
    return characters.get("narrator", {})


def build_narrator_opening(narrator: dict[str, Any], episode: dict[str, Any]) -> str:
    return (
        f"{narrator['name']}. Narrator.\n"
        f"Episode {episode['number']}. {episode['title']}.\n"
        f"I'll keep the bridges short. Toast runs the archive. I run the road."
    )


def build_narrator_guest_intro(
    narrator: dict[str, Any],
    guest: dict[str, Any],
    guest_index: int,
    guest_total: int,
) -> str:
    if narrator.get("id") == guest["id"]:
        if guest_index == 1:
            return "First voice is mine."
        return "My turn again."

    hook = guest["philosophy"].split("—")[0].split(",")[0].strip()
    position = f"{guest_index} of {guest_total}"
    return f"Next voice. {guest['name']}. {position}. {hook}."


def build_narrator_outro_handoff(narrator: dict[str, Any], episode: dict[str, Any]) -> str:
    return (
        f"Road's end on {episode['title']}.\n"
        f"Toast closes the broadcast. I disappear into the crowd."
    )


def append_segment(
    segments: list[dict[str, Any]],
    seg_num: int,
    suffix: str,
    text: str,
    *,
    character_id: str,
    character: str,
    voice: str,
    rate: str,
    role: str,
) -> int:
    seg_num += 1
    segments.append({
        "id": f"{seg_num:02d}-{suffix}",
        "character_id": character_id,
        "character": character,
        "role": role,
        "voice": voice,
        "rate": rate,
        "text": text,
    })
    return seg_num


def append_narrator_segment(
    segments: list[dict[str, Any]],
    seg_num: int,
    suffix: str,
    narrator: dict[str, Any],
    text: str,
) -> int:
    return append_segment(
        segments,
        seg_num,
        suffix,
        text,
        character_id=narrator["id"],
        character=f"{narrator['name']} (Narrator)",
        voice=narrator["voice"],
        rate=narrator["rate"],
        role="narrator",
    )


def build_outro(host: dict[str, Any], guests: list[dict[str, Any]], episode: dict[str, Any]) -> str:
    recap = ". ".join(f"{g['name'].split()[-1] if ' ' in g['name'] else g['name']}: {g['philosophy'].split('—')[0].split(',')[0].strip()}" for g in guests)
    # Simpler recap using signature themes
    short = "; ".join(f"{g['name']}: {g['signature_line']}" for g in guests)
    return (
        f"You've heard {len(guests)} wasteland prompt disciplines.\n"
        f"{short}.\n"
        f"This has been From The Wasteland — {episode['title']}.\n"
        f"{host['signature_line']}\n"
        f"{host['name']}, signing off before the signal finds us."
    )


def build_segments(episode: dict[str, Any], characters: dict[str, Any]) -> list[dict[str, Any]]:
    host = characters["host"]
    narrator = get_narrator(characters)
    guests_by_id = guest_lookup(characters)
    variables = episode.get("variables", {})
    segments: list[dict[str, Any]] = []
    seg_num = 0
    guest_ids = episode["guest_ids"]
    guest_total = len(guest_ids)

    seg_num = append_segment(
        segments,
        seg_num,
        "cold-open-toast",
        build_cold_open(host, episode),
        character_id="toast",
        character=host["name"],
        voice=host["voice"],
        rate=host["rate"],
        role="host",
    )

    if narrator:
        seg_num = append_narrator_segment(
            segments,
            seg_num,
            "narrator-max-open",
            narrator,
            build_narrator_opening(narrator, episode),
        )

    for idx, guest_id in enumerate(guest_ids, start=1):
        guest = guests_by_id[guest_id]
        if narrator:
            seg_num = append_narrator_segment(
                segments,
                seg_num,
                f"narrator-max-intro-{guest['slug']}",
                narrator,
                build_narrator_guest_intro(narrator, guest, idx, guest_total),
            )
        seg_num = append_segment(
            segments,
            seg_num,
            guest["slug"],
            build_guest_dialogue(guest, variables),
            character_id=guest_id,
            character=guest["name"],
            voice=guest["voice"],
            rate=guest["rate"],
            role="guest",
        )

    guest_objs = [guests_by_id[g] for g in guest_ids]
    if narrator:
        seg_num = append_narrator_segment(
            segments,
            seg_num,
            "narrator-max-outro",
            narrator,
            build_narrator_outro_handoff(narrator, episode),
        )
    append_segment(
        segments,
        seg_num,
        "outro-toast",
        build_outro(host, guest_objs, episode),
        character_id="toast",
        character=host["name"],
        voice=host["voice"],
        rate=host["rate"],
        role="host",
    )

    return segments


def render_markdown_script(episode: dict[str, Any], segments: list[dict[str, Any]]) -> str:
    lines = [
        f"# From The Wasteland — Episode {episode['number']:02d}: \"{episode['title']}\"",
        "",
        f"**Subtitle:** {episode['subtitle']}",
        f"**Episode ID:** `{episode['id']}`",
        f"**Host:** Toast the Knowing",
        f"**Narrator:** Max Rockatansky",
        "",
        "---",
        "",
    ]
    for seg in segments:
        lines.append(f"### {seg['id'].upper()} — {seg['character']}")
        lines.append("")
        for paragraph in seg["text"].split("\n"):
            lines.append(f"> {paragraph}")
        lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)


def render_notebooklm_source(episode: dict[str, Any], segments: list[dict[str, Any]]) -> str:
    lines = [
        f"FROM THE WASTELAND — EPISODE {episode['number']:02d}",
        f"Title: {episode['title']}",
        f"Subtitle: {episode['subtitle']}",
        "Host: Toast the Knowing | Narrator: Max Rockatansky",
        "Source: Mad Max Fury Road (IMDb tt1392190) parody podcast",
        "",
        "=" * 72,
        "",
    ]
    for seg in segments:
        lines.append(f"--- {seg['character'].upper()} ---")
        lines.append(seg["text"])
        lines.append("")
    return "\n".join(lines)


def write_episode(episode: dict[str, Any], characters: dict[str, Any], force: bool) -> Path:
    manifest_path = MANIFESTS_DIR / f"{episode['id']}.json"
    if manifest_path.exists() and not force:
        print(f"  skip {episode['id']} (exists, use --force)")
        return manifest_path

    segments = build_segments(episode, characters)
    manifest = {
        "id": episode["id"],
        "number": episode["number"],
        "title": episode["title"],
        "subtitle": episode["subtitle"],
        "guest_ids": episode["guest_ids"],
        "variables": episode.get("variables", {}),
        "segments": segments,
    }

    SCRIPTS_DIR.mkdir(exist_ok=True)
    MANIFESTS_DIR.mkdir(exist_ok=True)
    NOTEBOOKLM_DIR.mkdir(exist_ok=True)

    script_path = SCRIPTS_DIR / f"{episode['id']}-{slugify(episode['title'])}.md"
    script_path.write_text(render_markdown_script(episode, segments), encoding="utf-8")

    notebooklm_path = NOTEBOOKLM_DIR / f"{episode['id']}-source.txt"
    notebooklm_path.write_text(render_notebooklm_source(episode, segments), encoding="utf-8")

    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"  {episode['id']}: script, manifest, notebooklm source ({len(segments)} segments)")
    return manifest_path


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def render_season_master(episodes: list[dict[str, Any]], characters: dict[str, Any]) -> str:
    lines = [
        "# From The Wasteland — Season 01 (Complete 10-Episode Script)",
        "",
        "**Source:** [Mad Max: Fury Road](https://www.imdb.com/title/tt1392190/) (2015)",
        "**Host:** Toast the Knowing",
        "**Narrator:** Max Rockatansky",
        "**Episodes:** 10",
        "",
        "## Season Arc",
        "",
        "Toast the Knowing frames each episode. Max Rockatansky narrates the bridges — laconic,",
        "gravel-voiced handoffs between guests. Survivors broadcast AI prompting tactics across",
        "ten episodes — from bare survival prompts through ethics, propaganda, multimodal refs,",
        "sabotage, silence, and a redemption finale.",
        "",
        "---",
        "",
    ]
    for episode in sorted(episodes, key=lambda e: e["number"]):
        segments = build_segments(episode, characters)
        lines.append(f"## Episode {episode['number']:02d}: {episode['title']}")
        lines.append("")
        lines.append(f"*{episode['subtitle']}*")
        lines.append("")
        lines.append(f"**Guests:** {', '.join(episode['guest_ids'])}")
        lines.append("")
        for seg in segments:
            lines.append(f"### {seg['character']}")
            lines.append("")
            lines.append(seg["text"])
            lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines)


def write_season_master(episodes: list[dict[str, Any]], characters: dict[str, Any]) -> None:
    SCRIPTS_DIR.mkdir(exist_ok=True)
    NOTEBOOKLM_DIR.mkdir(exist_ok=True)
    master = render_season_master(episodes, characters)
    script_path = SCRIPTS_DIR / "season-01-complete-10-episodes.md"
    notebooklm_path = NOTEBOOKLM_DIR / "season-01-full-10-episodes.txt"
    script_path.write_text(master, encoding="utf-8")
    notebooklm_path.write_text(master, encoding="utf-8")
    print(f"  season: {script_path.name} + notebooklm full season source")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Autogenerate Wasteland podcast scripts")
    parser.add_argument(
        "--episodes",
        nargs="*",
        help="Episode IDs to generate (default: all in episode_themes.json)",
    )
    parser.add_argument("--all", action="store_true", help="Generate all episodes")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files")
    parser.add_argument("--list", action="store_true", help="List available episodes")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    characters = load_json(DATA / "characters.json")
    themes = load_json(DATA / "episode_themes.json")
    episodes = themes["episodes"]

    if args.list:
        for ep in episodes:
            guests = ", ".join(ep["guest_ids"])
            print(f"{ep['id']}: {ep['title']} — guests: {guests}")
        return

    if args.all or not args.episodes:
        targets = episodes
    else:
        by_id = {ep["id"]: ep for ep in episodes}
        missing = [e for e in args.episodes if e not in by_id]
        if missing:
            raise SystemExit(f"Unknown episodes: {', '.join(missing)}")
        targets = [by_id[e] for e in args.episodes]

    print(f"Autogenerating {len(targets)} episode(s)...")
    for episode in targets:
        write_episode(episode, characters, args.force)

    if args.all or len(targets) == len(episodes):
        write_season_master(episodes, characters)

    print("Done.")


if __name__ == "__main__":
    main()