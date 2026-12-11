# Secret Code Society: Episode 01, "The Missing Ledger"

A vertical Short (1080x1920, about 55 seconds) built from placeholder photos, a placeholder narration voice, and an avatar placeholder box.

## Swap in real photos
1. Take your museum photos vertically (9:16).
2. Drop each one into `photos/` using the same name as its placeholder, for example `shot03_mason_hotel.jpg`. JPG, PNG, and WEBP all work, at any size. When two files share a name, the newest one wins.
3. Rebuild: `python build_episode.py episode01.json`

| File | What it should show |
|---|---|
| shot01_museum_exterior | Front of the museum |
| shot02_museum_gallery | Long view down the main gallery |
| shot03_mason_hotel | Archival photo of the Mason Hotel or lobby (ask staff) |
| shot04_guest_ledger | An old open ledger book (a staged prop is fine) |
| shot05_empty_case | A case or shelf with a gap where the ledger was |
| shot06_davis_portrait | The J.M. Davis portrait |
| shot07_decoder_dial | Your decoder medallion on a desk |
| shot08_case_board | A cork board or desk with photos, string, and notes |

## Swap in the avatar
- **Avatar video:** the gold "HANDLER" box sits at x=40, y=1250, 330x330 px. In Camtasia, lay your avatar clip over that box.
- **Avatar's own voice:** export each line as `audio/scene01.wav`, `audio/scene02.wav`, and so on, then rebuild. Each scene stretches or shrinks to fit the new audio. The lines are in `Episode01_The_Missing_Ledger_script.txt`.

## Change words, timing, or the code
Everything is in `episode01.json`:
- `say` is what Handler speaks.
- `show` is the on-screen caption. Words wrapped in `*stars*` show in gold.
- `hold` is the number of extra seconds after a line.
- The overlay text includes the code card, the villain note, and the big number.

Copy that file to `episode02.json` to start the next episode.

## Setup (one time)
1. Unzip this folder wherever you keep projects, for example `C:\Users\<you>\Projects\SecretCodeSociety`.
2. Open the `.env` file in that folder with Notepad. It may be hidden; in File Explorer, go to View > Show > Hidden items. Paste your ElevenLabs key after `ELEVENLABS_API_KEY=` and save.
3. Install Python 3.10+ and ffmpeg (`winget install ffmpeg`), then run `pip install pillow numpy`.
4. In that folder, run: `python build_episode.py episode01.json`

With a key in `.env`, Handler is voiced by ElevenLabs, and captions and the big number sync to his exact words. Each line is cached in `audio/eleven/`, so rebuilding after a photo swap costs no extra credits. Only changed lines are re-voiced.

Without a key, the builder uses a free offline placeholder voice instead (`pip install piper-tts`; it downloads about 120 MB on first run).

## Story note
The guest ledger and The Eraser are fictional story elements. The museum facts (99 guns in the Mason Hotel lobby in 1929; Davis's first gun at age seven) come from museum and published sources.

Fonts: Anton, Archivo Black, Anonymous Pro, and Montserrat, all under the SIL Open Font License (licenses are in `fonts/`).

## codekeepersociety.com
The Code Keeper Society site lives in `site-cks/` and deploys as its own Vercel project (root directory `site-cks`). The pages are generated: edit `tools/build_cks_pages.py`, then run `python3 tools/build_cks_pages.py` from the repo root. The Keeper Vault there reads `site-cks/vault/vault.json`; when the starter-kit branch merges, point `tools/make_vault.py` at that file.
