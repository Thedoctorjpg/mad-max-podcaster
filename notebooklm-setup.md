# NotebookLM Setup — From The Wasteland

Use this with [NotebookLM](https://notebooklm.google.com/) to generate an **Audio Overview** version of the Fury Road AI-prompting podcast.

---

## Step 1 — Create notebook

1. Open [NotebookLM](https://notebooklm.google.com/)
2. **New notebook** → name it `From The Wasteland`

---

## Step 2 — Add sources

Upload or paste these from `C:\Users\david\.grok\bin\from-the-wasteland-podcast\`:

| Source | File / URL | Why |
|--------|------------|-----|
| Primary script | `notebooklm-source-from-the-wasteland.txt` | Full episode + prompts (best single source) |
| Production brief | `from-the-wasteland-ep01-production-brief.md` | Tables, voice map, extra structure |
| Film context | `https://www.imdb.com/title/tt1392190/` | Add as **Website** source |
| Optional audio reference | `from-the-wasteland-ep01.mp3` | Upload if NotebookLM accepts audio in your account |

**Tip:** Start with just the `.txt` file if you hit source limits — it contains everything NotebookLM needs.

---

## Step 3 — Generate Audio Overview

In **Studio** → **Audio Overview** → **Customize**:

| Setting | Value |
|---------|-------|
| Format | **Deep Dive** (two hosts) |
| Length | **Longer** |
| Language | English |

Paste this **custom prompt** (under 500 characters):

```
Wasteland radio show "From The Wasteland." Listener uses AI image/video tools daily. Cover all 7 guests in order: Max, Furiosa, Nux, Immortan Joe, Capable, Dag, Coma-Doof. Read their example prompts aloud. Dead-serious cinematic tone—no filler, no "wow/fascinating." Target 25+ min. Close with each character's signature line. Host is Toast the Knowing.
```

**Character count:** 348 / 500

---

## Alternate prompts (pick one per generation)

**Debate style** (use Format: **The Debate**):

```
Debate: whose prompting style wins in 2026—Furiosa's mission briefs or Nux's max-saturation commits? Bring Max's minimalism and Joe's propaganda as counterarguments. Assume expert AI users. Cite exact prompts from sources. No hype filler.
```

**Brief style** (use Format: **The Brief**):

```
90-second wasteland briefing: seven Fury Road characters, seven AI prompt disciplines. One signature line each. Urgent radio tone.
```

**Critique style** (use Format: **The Critique**):

```
Critique Immortan Joe's prompting philosophy as authoritarian prompt injection. Contrast with Capable's ethics and Furiosa's constraints. Expert audience. Use source prompts as evidence.
```

---

## Step 4 — Interactive mode (optional)

After generation, enable **Interactive mode** → **Join** and ask:

- "Max, shorten Furiosa's War Rig prompt to six words."
- "Capable, what negative prompt would you add to Nux's render?"
- "Toast, pitch Episode 02 with the Vuvalini and Bullet Farmer."

---

## Step 5 — Export

- **Download** the Audio Overview MP3 from the player
- Or **Share** link (notebook must be public / shared with recipient)

---

## Already have a local version?

`from-the-wasteland-ep01.mp3` (~6:30) was generated locally with edge-tts character voices. NotebookLM will produce a *different* two-host deep-dive — useful as an alternate cut or for comparison.