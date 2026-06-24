#!/usr/bin/env python3
"""Generate From The Wasteland podcast audio from episode manifests."""

from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import sys
from pathlib import Path

try:
    import edge_tts
except ImportError:
    print("edge-tts required: pip install edge-tts", file=sys.stderr)
    sys.exit(1)

ROOT = Path(__file__).resolve().parent
MANIFESTS_DIR = ROOT / "manifests"

# Legacy ep01 segments (fallback if manifest missing)
LEGACY_EP01: list[tuple[str, str, str, str]] = [
    (
        "00-cold-open-toast",
        "en-GB-SoniaNeural",
        "-5%",
        """This is Toast the Knowing, broadcasting from somewhere the Bullet Farmer cannot triangulate.
Tonight: Prompting for Survival — how we speak to the machines that dream in pixels and petrol.
Our guests rode out of Fury Road. They did not read the manual. They improvised.
Listener discretion: Immortan Joe still thinks he owns the training data.""",
    ),
    (
        "01-max-rockatansky",
        "en-US-GuyNeural",
        "-15%",
        """Name's Max. I don't talk much. Neither should your prompt.
Three rules. One: Verb first. No poetry.
Two: One action per generation. You ask for a chase and a sandstorm, you get mud.
Three: Negative prompt is survival. Say what must NOT exist.
My image prompt: post-apocalyptic desert highway at dusk, lone male survivor in leather,
shot from behind, wide frame, dust in air. No text. No logos. No clean vehicles. No water.
My video prompt: handheld tracking shot behind running survivor, heat shimmer,
camera shakes once on footfall, no dialogue, end frame horizon only.
That's it. You want more words, find a War Boy.""",
    ),
    (
        "02-imperator-furiosa",
        "en-US-AriaNeural",
        "+5%",
        """Imperator Furiosa. I don't request. I brief.
Every prompt needs: objective, constraints, exfil route, failure condition.
The AI is a rig. You are not asking for art. You are moving cargo.
System prompt: You are the War Rig planner. Objective: reach the Green Place coordinates.
Constraints: limited fuel, hostile pursuit, five non-combatants aboard.
Output format: numbered legs with ETA, threat per leg, and one contingency.
Image prompt: armored fuel tanker crossing red desert, female driver with shaved head
and oil-stained tactical gear, chase POV, dust plume, harsh noon sun. No fantasy armor.
And when the model hallucinates an oasis, add: terrain is dead flat salt,
vegetation absent. Hope is not a texture. Remember that.""",
    ),
    (
        "03-nux",
        "en-GB-RyanNeural",
        "+15%",
        """Hi! I'm Nux! This is my first time on a podcast and also my last if it goes wrong!
What a lovely day! AI prompting! You have to commit! Half prompts die in the garage!
My prompt: Ultra chrome War Boy on moving pursuit vehicle, arms raised,
white face paint catching sun, flame decals, camera on hood mount,
maximum saturation, shiny and chrome! No half measures!
Negative prompt: boring, safe, corporate, grey, standing still, survived without glory.
If the output isn't shiny enough, you didn't want it bad enough.
Capable says breathe first. I say floor it.""",
    ),
    (
        "04-immortan-joe",
        "en-US-ChristopherNeural",
        "-10%",
        """I am your Benefactor. The Citadel provides. The algorithm owes me glory.
You do not suggest to the machine. You command from elevation.
Image prompt: God-king warlord on mountain throne above masses,
aqueduct pouring water, chrome mask catching light, symmetrical composition,
subjects small below, divine scale. No equality. No cracked mask. No drought.
Voice prompt: elderly male, amplified through mask grille, sermon pace,
ownership of all frequencies. Text: Witness me in 4K.
Mediocre prompts are theft from the unborn. Witness me in 4K.""",
    ),
    (
        "05-capable",
        "en-US-JennyNeural",
        "+0%",
        """Capable. People matter more than pixels, but pixels can carry people.
When you prompt, ask: who gets hurt if this is wrong? Include care in your constraints.
Group of women resting beside armored truck at night, shared blanket,
one playing seeds in palm, soft firelight, faces visible and distinct,
mutual eye contact. No exploitation. No glamorized violence. No male gaze framing.
Documentary intimacy. Hope without sentimentality.
Nux is learning. Furiosa is right about constraints. Joe is loud. Breathe. Then generate.""",
    ),
    (
        "06-the-dag",
        "en-AU-NatashaNeural",
        "-5%",
        """The Dag. The Green Place is gone. We prompt for what comes after.
Macro shot of seed packet in scarred hands, desert background blurred,
individual seeds labeled in faded ink, earth tones, shallow depth of field,
symbol of renewal not utopia, wind moving sand at frame edge.
No lush jungle. No instant paradise. Patience as subject.
System prompt: Plan a seven-generation agriculture recovery for arid plateau.
Each generation: water budget, seed diversity, labor model, failure mode.
No single-crop solution. No magic rainfall. Cite tradeoffs.
Machines forget the land. We put the land back in the prompt.""",
    ),
    (
        "07-coma-doof",
        "en-US-RogerNeural",
        "+20%",
        """Doof. Doof. Doof.
Coma prompt: audio drop at three seconds, flame guitar silhouette,
fire wall behind rig, one twenty BPM, no dialogue, only CHARGE.
Words lie. Tempo tells truth.""",
    ),
    (
        "08-outro-toast",
        "en-GB-SoniaNeural",
        "-5%",
        """You've heard seven wasteland prompt disciplines.
Max: brevity. Furiosa: briefs. Nux: commitment. Joe: delusion.
Capable: care. Dag: seeds. Doof: tempo.
This has been From The Wasteland.
May your outputs be shiny, and your negative prompts strong.
Toast the Knowing, signing off before the signal finds us.""",
    ),
]


def load_manifest(episode_id: str) -> dict:
    path = MANIFESTS_DIR / f"{episode_id}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    if episode_id == "ep01":
        return {
            "id": "ep01",
            "segments": [
                {"id": s[0], "voice": s[1], "rate": s[2], "text": s[3]}
                for s in LEGACY_EP01
            ],
        }
    raise FileNotFoundError(
        f"No manifest for {episode_id}. Run: python autogenerate_scripts.py --episodes {episode_id}"
    )


def segments_from_manifest(manifest: dict) -> list[tuple[str, str, str, str]]:
    return [
        (seg["id"], seg["voice"], seg["rate"], seg["text"])
        for seg in manifest["segments"]
    ]


async def synthesize(audio_dir: Path, name: str, voice: str, rate: str, text: str) -> Path:
    out = audio_dir / f"{name}.mp3"
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(str(out))
    print(f"  wrote {out.name}")
    return out


def merge_audio(concat_list: Path, output: Path) -> bool:
    try:
        result = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_list),
                "-c",
                "copy",
                str(output),
            ],
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        return False
    if result.returncode != 0:
        print(result.stderr.strip())
        return False
    return True


async def generate_episode(episode_id: str) -> None:
    manifest = load_manifest(episode_id)
    segments = segments_from_manifest(manifest)
    title = manifest.get("title", episode_id)

    audio_dir = ROOT / "audio" / episode_id
    audio_dir.mkdir(parents=True, exist_ok=True)

    print(f"Generating From The Wasteland — {title} ({episode_id})...")
    paths: list[Path] = []
    for name, voice, rate, text in segments:
        paths.append(await synthesize(audio_dir, name, voice, rate, text))

    concat_list = audio_dir / "concat-list.txt"
    concat_list.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in paths) + "\n",
        encoding="utf-8",
    )

    slug = episode_id
    if "number" in manifest and "title" in manifest:
        slug_title = manifest["title"].lower().replace(" ", "-")
        slug = f"ep{manifest['number']:02d}-{slug_title}"

    full_out = ROOT / f"from-the-wasteland-{slug}.mp3"
    if merge_audio(concat_list, full_out):
        print(f"Merged episode: {full_out}")
    else:
        print("ffmpeg not available — segments only.")
        print(f'  ffmpeg -f concat -safe 0 -i "{concat_list}" -c copy "{full_out}"')


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate podcast audio from manifests")
    parser.add_argument(
        "--episode",
        default="ep01",
        help="Episode ID from manifests/ (default: ep01)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Generate audio for every manifest in manifests/",
    )
    return parser.parse_args()


async def main() -> None:
    args = parse_args()
    if args.all:
        manifests = sorted(MANIFESTS_DIR.glob("*.json"))
        if not manifests:
            print("No manifests found. Run autogenerate_scripts.py --all first.")
            return
        for path in manifests:
            await generate_episode(path.stem)
    else:
        await generate_episode(args.episode)


if __name__ == "__main__":
    asyncio.run(main())