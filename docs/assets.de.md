# Assets einfügen

[English](assets.md) · **Deutsch** · [zurück zur README](../README.de.md)

In diesem Repository sind der Code und alles, was für dieses Spiel gezeichnet wurde. Pokémon, Attacken-Effekte, Items, Arenen, Schrift,
Musik und Rufe kommen aus dem öffentlichen Quellcode von
**[pokefirered-expansion](https://github.com/cawtds/pokefirered-expansion)**. Diese Vorlage legst du neben diesen Ordner, ein Skript
schreibt daraus die fertigen Dateien nach `assets/`.

> [!NOTE]
> Eine fertige ROM (`.gba`) geht nicht. Die Skripte brauchen den **Quellordner** mit seinen PNG-, PAL-, MIDI- und WAV-Dateien.

## Der kurze Weg

```
dein Ordner/
├── pokemon-swarm-source/       dieses Repository
└── pokefirered-expansion/      die Vorlage, wird nur gelesen, nie geändert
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

Die dritte Zeile nimmt den Stand, mit dem das Spiel geprüft ist. Ein neuerer kann auch gehen, dort können Dateien aber verschoben sein.
Das Skript braucht einmal Internet, für die deutschen Namen von [PokéAPI](https://github.com/PokeAPI/pokeapi).

## Mit deinem eigenen Romhack

Baut dein Romhack auf pokefirered-expansion auf, gib dem Skript stattdessen seinen Ordner. Dann erscheinen deine Grafiken und Töne im
Spiel:

```bash
python tools/setup_assets.py D:/mein-romhack
```

Diese Dateien müssen in deinem Romhack an ihrem üblichen Platz liegen:

| Das | kommt in der Vorlage hierhin | Format |
|---|---|---|
| Laufbilder | `graphics/pokemon/NAME/overworld.png` | 192 × 32: unten, unten, oben, oben, links, links. Große 384 × 64 |
| ihre Farben | `graphics/pokemon/NAME/overworld_normal.pal`, `overworld_shiny.pal` | JASC-Palette, 16 Farben |
| Große Bilder für die Menüs | `graphics/pokemon/NAME/anim_front.png` oder `front.png` | 64 × 128 oder 64 × 64 |
| ihre Farben | `graphics/pokemon/NAME/normal.pal`, `shiny.pal` | JASC-Palette |
| Eier | `graphics/pokemon/egg/hatch.png`, `shard.png` | |
| Attacken-Effekte | `graphics/battle_anims/sprites/*.png` | wie im Original |
| Items | `graphics/items/icons/*.png`, `graphics/items/icon_palettes/*.pal` | 24 × 24 |
| Rivale, Team Rocket | `graphics/object_events/pics/people/blue.png`, `rocket_m.png`, `rocket_f.png`, `giovanni.png` | 144 × 32, neun Bilder zu 16 × 32 |
| Item-Ball, Fossil | `graphics/object_events/pics/misc/item_ball.png`, `fossil.png` | |
| Schrift, Rahmen | `graphics/fonts/latin_normal.png`, `latin_small.png`, `graphics/text_window/std.png`, `charmap.txt`, `src/fonts.c` | |
| Kacheln der Arenen | `data/tilesets/primary/`, `data/tilesets/secondary/` | mit `src/data/tilesets/*.h` |
| Musik und Effekte | `sound/songs/midi/*.mid` und `midi.cfg`, `sound/voicegroups/`, `sound/direct_sound_samples/` | |
| Rufe | `sound/direct_sound_samples/cries/*.wav` | |
| Werte, Entwicklungen, Attacken | `src/data/pokemon/`, `src/data/moves_info.h`, `src/data/types_info.h`, `include/constants/` | |

Nach einer Änderung reicht der Teil, zu dem sie gehört. Danach liest Godot ihn ein:

```bash
python tools/import_assets.py --only pokemon
godot --headless --path . --import
```

## Was wo landet

Alles davon steht in `.gitignore` und kommt nicht versehentlich in einen Commit.

| Befehl | schreibt nach | Was |
|---|---|---|
| `python tools/fetch_names.py` | `tools/german_*.txt` | deutsche Namen der Pokémon und Attacken |
| `python tools/fetch_machines.py` | `assets/pokemon/machines.json` | Attacken aus TMs |
| `python tools/fetch_lessons.py` | `assets/pokemon/lessons.json` | Attacken per Level, Zucht und Lehrer |
| `python tools/fetch_entries.py` | `assets/text/entries.json` | Pokédex-Texte |
| `python tools/import_assets.py` | `assets/pokemon`, `effects`, `items`, `people`, `ui`, `fonts` | Laufbilder, Werte, Effekte, Items, Schrift. Teile: `--only pokemon`, `moves`, `effects`, `items`, `people`, `ui`, `font`, `own` |
| `python tools/import_menu.py` | `assets/menu/heroes` | große Bilder aller Pokémon |
| `python tools/fetch_retro.py` | `assets/menu/heroes/retro.pack` | Bilder aus den älteren Spielen |
| `python tools/form_sheets.py` | `assets/pokemon/forms*`, `assets/items/mega_stones.png` | Mega-Entwicklungen und andere Formen |
| `python tools/arena_tiles.py` | `assets/arenas`, `assets/world` | alle 54 Arenen. Nur eine: `python tools/arena_tiles.py volcano` |
| `python tools/draw_places.py` | `assets/world/places` | die neun besonderen Orte |
| `python tools/draw_camp.py --only land` | `assets/menu/camp/land*.png` | Boden des Lagers |
| `python tools/render_sound.py` | `assets/sound` | 35 Musikstücke, 5 Fanfaren, 40 Effekte, 1025 Rufe |

Viele Arenen benutzen außerdem Häuser, Gewächshäuser, Boote und Pflanzen, die für dieses Projekt gezeichnet wurden. Sie stehen in
`tools/own_tilesets/` als Text, ein Zeichen je Pixel oder als kleine Zeichenfunktion, und `arena_tiles.py` setzt sie in die Kacheln ein. Dafür musst du nichts tun.

## Ohne Vorlage: eigene Dateien

Fertige Dateien kannst du auch selbst nach `assets/` legen. Gleicher Name, gleiche Größe, dann `godot --headless --path . --import`.

| Datei | Größe | Aufbau |
|---|---|---|
| `assets/items/NAME.png` | 24 × 24 | die Namen stehen in `tools/import_assets.py` unter `ITEMS` |
| `assets/pokemon/gen1.png` bis `gen10.png`, je auch mit `_shiny` | 1920 breit | je Art sechs Bilder nebeneinander. Wo welche Art steht, sagt `species.json` |
| `assets/people/rival.png`, `rocket_m.png`, `rocket_f.png` | 192 × 32 | unten, unten, oben, oben, links, links; ebenso die anderen Teams, gezeichnet von `tools/draw_gangs.py` |
| `assets/effects/NAME.png` | siehe `EFFECTS` in `tools/import_assets.py` | Bilder nebeneinander |
| `assets/arenas/NAME.png` mit `NAME.tres` | 512 breit | schreibt `tools/arena_tiles.py`, je Arena eine Funktion |
| `assets/sound/music/NAME.ogg` | | die Titel stehen in `data/sounds.json`. Den Anfang der Schleife stellt man in Godot unter „Import“ ein |
| `assets/sound/effects/NAME.wav` | | |
| `assets/sound/cries/0001.ogg` bis `1025.ogg` | | Nummer im Nationaldex |

Für ein anderes Stück aus der Vorlage änderst du `song` in `data/sounds.json` und startest `python tools/render_sound.py TITEL`.
`python tools/render_sound.py --songs route` zeigt, was es gibt.

## Wenn etwas nicht klappt

| Meldung | Was hilft |
|---|---|
| `There is no graphics/pokemon in …` | der Pfad muss zu dem Ordner führen, in dem `graphics`, `sound` und `src` liegen |
| `Not in the PATH: ffmpeg` oder `godot` | Programm installieren und prüfen, dass es im Terminal unter diesem Namen startet |
| `Pillow is missing` | `python -m pip install Pillow` |
| `FileNotFoundError` in der Vorlage | ein anderer Stand der Vorlage: den aus der dritten Zeile oben nehmen |
| Fehler zu `normal.fnt` und `small.fnt` beim ersten Godot-Import | harmlos, der zweite Import ist sauber |
| Im Spiel fehlen Farben oder Bilder | `godot --headless --path . --import` |
