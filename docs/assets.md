# Asset guide

**English** · [Deutsch](assets.de.md) · [back to the README](../README.md)

This repository has the code and everything that was drawn for this game. Pokémon, attack effects, items, arenas, letters, music and
cries come from the public sources of **[pokefirered-expansion](https://github.com/cawtds/pokefirered-expansion)**. You put these
sources next to this folder, and a script writes the finished files into `assets/`.

> [!NOTE]
> A finished ROM (`.gba`) does not work. The scripts need the **source folder** with its PNG, PAL, MIDI and WAV files.

## The short way

```
your folder/
├── pokemon-swarm-source/       this repository
└── pokefirered-expansion/      the sources, only read, never changed
```

```bash
git clone https://github.com/lokianer/pokemon-swarm-source.git
git clone https://github.com/cawtds/pokefirered-expansion.git
git -C pokefirered-expansion checkout 79c098752b1aad84936f4a3dd00d6f97da46ed5f
cd pokemon-swarm-source
python -m pip install Pillow
python tools/setup_assets.py ../pokefirered-expansion
godot --path .
```

The third line takes the version this game is tested with. A newer one can work, too, but files may have moved there.
The script needs the internet once, for the German names from [PokéAPI](https://github.com/PokeAPI/pokeapi).

## With your own ROM hack

If your hack is built on pokefirered-expansion, give the script its folder instead. Your graphics and sounds then appear in the game:

```bash
python tools/setup_assets.py D:/my-rom-hack
```

These files have to be at their usual places in your hack:

| Put this | here in the sources | Format |
|---|---|---|
| Walking pictures | `graphics/pokemon/NAME/overworld.png` | 192 × 32: down, down, up, up, left, left. Large ones 384 × 64 |
| their colours | `graphics/pokemon/NAME/overworld_normal.pal`, `overworld_shiny.pal` | JASC palette, 16 colours |
| Large pictures for the menus | `graphics/pokemon/NAME/anim_front.png` or `front.png` | 64 × 128 or 64 × 64 |
| their colours | `graphics/pokemon/NAME/normal.pal`, `shiny.pal` | JASC palette |
| Eggs | `graphics/pokemon/egg/hatch.png`, `shard.png` | |
| Attack effects | `graphics/battle_anims/sprites/*.png` | as in the original |
| Items | `graphics/items/icons/*.png`, `graphics/items/icon_palettes/*.pal` | 24 × 24 |
| Rival, Team Rocket | `graphics/object_events/pics/people/blue.png`, `rocket_m.png`, `rocket_f.png`, `giovanni.png` | 144 × 32, nine pictures of 16 × 32 |
| Item ball, fossil | `graphics/object_events/pics/misc/item_ball.png`, `fossil.png` | |
| Letters, frame | `graphics/fonts/latin_normal.png`, `latin_small.png`, `graphics/text_window/std.png`, `charmap.txt`, `src/fonts.c` | |
| Tiles of the arenas | `data/tilesets/primary/`, `data/tilesets/secondary/` | with `src/data/tilesets/*.h` |
| Music and sounds | `sound/songs/midi/*.mid` and `midi.cfg`, `sound/voicegroups/`, `sound/direct_sound_samples/` | |
| Cries | `sound/direct_sound_samples/cries/*.wav` | |
| Values, evolutions, attacks | `src/data/pokemon/`, `src/data/moves_info.h`, `src/data/types_info.h`, `include/constants/` | |

After a change, run only the part it belongs to, then let Godot read it:

```bash
python tools/import_assets.py --only pokemon
godot --headless --path . --import
```

## What ends up where

All of it is listed in `.gitignore`, so it does not get into a commit by accident.

| Command | writes to | What |
|---|---|---|
| `python tools/fetch_names.py` | `tools/german_*.txt` | German names of Pokémon and attacks |
| `python tools/fetch_machines.py` | `assets/pokemon/machines.json` | attacks from TMs |
| `python tools/fetch_lessons.py` | `assets/pokemon/lessons.json` | attacks learned by level, breeding or tutors |
| `python tools/fetch_entries.py` | `assets/text/entries.json` | Pokédex texts |
| `python tools/import_assets.py` | `assets/pokemon`, `effects`, `items`, `people`, `ui`, `fonts` | walking pictures, values, effects, items, letters. Parts: `--only pokemon`, `moves`, `effects`, `items`, `people`, `ui`, `font`, `own` |
| `python tools/import_menu.py` | `assets/menu/heroes` | large pictures of all Pokémon |
| `python tools/fetch_retro.py` | `assets/menu/heroes/retro.pack` | pictures from the older games |
| `python tools/form_sheets.py` | `assets/pokemon/forms*`, `assets/items/mega_stones.png` | Mega Evolutions and other forms |
| `python tools/arena_tiles.py` | `assets/arenas`, `assets/world` | all 54 arenas. Only one: `python tools/arena_tiles.py volcano` |
| `python tools/draw_places.py` | `assets/world/places` | the nine special places |
| `python tools/draw_camp.py --only land` | `assets/menu/camp/land*.png` | ground of the camp |
| `python tools/render_sound.py` | `assets/sound` | 35 pieces of music, 5 fanfares, 40 sounds, 1025 cries |

Many arenas also use houses, glasshouses, boats and plants that were drawn for this project. They are in `tools/own_tilesets/`
as text, one character for each pixel or as a small drawing function, and are put into the tiles by `arena_tiles.py`. You do not have to do anything for them.

## Without the sources: your own files

You can also put finished files into `assets/` yourself. Same name, same size, then `godot --headless --path . --import`.

| File | Size | Order |
|---|---|---|
| `assets/items/NAME.png` | 24 × 24 | the names are in `tools/import_assets.py` under `ITEMS` |
| `assets/pokemon/gen1.png` to `gen10.png`, each also as `_shiny` | 1920 wide | six pictures for each kind next to each other. `species.json` says where each kind is |
| `assets/people/rival.png`, `rocket_m.png`, `rocket_f.png` | 192 × 32 | down, down, up, up, left, left; the same for the other teams, drawn by `tools/draw_gangs.py` |
| `assets/effects/NAME.png` | see `EFFECTS` in `tools/import_assets.py` | frames next to each other |
| `assets/arenas/NAME.png` with `NAME.tres` | 512 wide | written by `tools/arena_tiles.py`, one function for each arena |
| `assets/sound/music/NAME.ogg` | | the titles are in `data/sounds.json`. Set the start of the loop in Godot under “Import” |
| `assets/sound/effects/NAME.wav` | | |
| `assets/sound/cries/0001.ogg` to `1025.ogg` | | number in the National Dex |

To use another piece of music from the sources, change its `song` in `data/sounds.json` and run `python tools/render_sound.py TITLE`.
`python tools/render_sound.py --songs route` lists what there is.

## If something goes wrong

| Message | What helps |
|---|---|
| `There is no graphics/pokemon in …` | the path has to lead to the folder that has `graphics`, `sound` and `src` in it |
| `Not in the PATH: ffmpeg` or `godot` | install the program and make sure that it starts under this name in a terminal |
| `Pillow is missing` | `python -m pip install Pillow` |
| `FileNotFoundError` in the sources | another version of the sources: take the one from the third line above |
| Errors about `normal.fnt` and `small.fnt` in the first Godot import | harmless, the second import is clean |
| Colours or pictures are missing in the game | `godot --headless --path . --import` |
