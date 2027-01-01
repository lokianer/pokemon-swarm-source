# Credits

**English** · [Deutsch](CREDITS.de.md) · [back to the README](README.md)

Pokémon, all names, characters, music and cries belong to **Nintendo, Creatures, Game Freak and The Pokémon Company**. This is an
unofficial fan project, not affiliated with them.

## Drawn for this game

These are part of the repository.

| What | Made by |
|---|---|
| Logo and eggs of the menus | `tools/draw_menu_art.py` |
| Letters of the menus | `tools/draw_menu_font.py` |
| Camp: eggs of the 18 types, nest, fire, tent, plants, hills, moon | `tools/draw_camp.py` |
| Rain, snow, mist, clouds, leaves, fireflies | `tools/arena_tiles.py` |
| Experience crystals and the berry on the ground | `tools/draw_ground_items.py` |
| Houses, glasshouses, boat, bench, well, plants of the arenas | `tools/own_tilesets/`, `tools/arena_art.py` |
| Banner of the README and the guide | `tools/draw_banner.py` |
| Letters of the web guide, `docs/guide/menu.woff2` | `tools/guide_site.py`, from the letters of the menus |

Code, rules and texts of the game are from this project as well.

The pictures in `docs/guide/en` and `docs/guide/de` are screenshots of this game. They show Pokémon, people, tiles and letters from the sources
listed below, which belong to their owners.

## Software

| What | By | License |
|---|---|---|
| [Godot Engine](https://godotengine.org) | Juan Linietsky, Ariel Manzur and contributors | MIT |
| [godot-dual-screen](https://github.com/P1tayaa/godot-dual-screen), second screen on Android, in `addons/android_second_screen` | P1tayaa | MIT, see `LICENSE` there |

## Added by the setup

**None of this is in the repository.** `tools/setup_assets.py` takes it from
[pokefirered-expansion](https://github.com/cawtds/pokefirered-expansion), see the [asset guide](docs/assets.md). It is based on the work of
[pret](https://github.com/pret/pokefirered) and [pokeemerald-expansion](https://github.com/rh-hideout/pokeemerald-expansion).

Many of the walking pictures were drawn by fans. Their names are in the
**[credits of pokeemerald-expansion](https://github.com/rh-hideout/pokeemerald-expansion/wiki/Credits)**.

| What | From |
|---|---|
| Walking pictures of 1025 Pokémon and 57 regional forms | `graphics/pokemon/*/overworld.png` |
| Large pictures | `graphics/pokemon/*/anim_front.png`, `front.png` |
| 85 other forms, Mega Evolutions among them | `graphics/pokemon/*/*/` |
| Attack effects | `graphics/battle_anims/sprites/` |
| Items and Mega Stones | `graphics/items/icons/`, `graphics/items/icon_palettes/` |
| Rival, Team Rocket, item ball, fossil | `graphics/object_events/pics/` |
| Letters and frame of the round | `graphics/fonts/`, `graphics/text_window/` |
| Tiles | `data/tilesets/`: `primary/building`, `primary/general`, `primary/general_autumn`, `primary/general_summer`, `primary/general_winter`, `secondary/battle_arena`, `secondary/battle_factory`, `secondary/cave`, `secondary/digletts_cave`, `secondary/fuchsia_city`, `secondary/mt_ember`, `secondary/pewter_gym`, `secondary/pokemon_league`, `secondary/pokemon_mansion`, `secondary/pokemon_tower`, `secondary/power_plant`, `secondary/rock_tunnel`, `secondary/seafoam_islands`, `secondary/sevii_islands_67`, `secondary/tanoby_ruins`, `secondary/vermilion_gym`, `secondary/viridian_forest` |
| Values, evolutions, attacks | `src/data/pokemon/`, `src/data/moves_info.h`, `src/data/types_info.h` |
| Music, fanfares, sounds | `sound/songs/midi/`, `sound/voicegroups/`, `sound/direct_sound_samples/`, `sound/programmable_wave_samples/`. Which piece is behind which title: `data/sounds.json` |
| Cries of all Pokémon | `sound/direct_sound_samples/cries/` |

Changed on the way: the shiny egg is recoloured, because the sources have none. Some effects are recoloured and turned in 16 directions. The
walking pictures of Krabby and Kingler are sorted anew. Tiles are recoloured and put together anew. Music is cut, levelled and packed, nothing is composed anew.

## Names

| What | From |
|---|---|
| German names of Pokémon and attacks, fetched by `tools/fetch_names.py` | [PokéAPI](https://github.com/PokeAPI/pokeapi) (code BSD-3-Clause) |
| Pokédex texts in German and English, kind, height and weight, fetched by `tools/fetch_entries.py` | [PokéAPI](https://github.com/PokeAPI/pokeapi) (code BSD-3-Clause), texts from the games |
| Pictures of the Pokémon from the older games, fetched by `tools/fetch_retro.py` | [PokeAPI/sprites](https://github.com/PokeAPI/sprites), pictures from the games |
| Which attacks a Pokémon learns from a TM, fetched by `tools/fetch_machines.py` | [PokéAPI](https://github.com/PokeAPI/pokeapi) (code BSD-3-Clause) |
| Which attacks a Pokémon learns in other ways, fetched by `tools/fetch_lessons.py` | [PokéAPI](https://github.com/PokeAPI/pokeapi) (code BSD-3-Clause) |
| Abilities and natures | checked with PokéAPI |
| Elite Four and champions | checked with [PokéWiki](https://www.pokewiki.de) |
