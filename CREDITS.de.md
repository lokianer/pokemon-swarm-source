# Quellen

[English](CREDITS.md) · **Deutsch** · [zurück zur README](README.de.md)

Pokémon, alle Namen, Figuren, Musik und Rufe gehören **Nintendo, Creatures, Game Freak und The Pokémon Company**. Dies ist ein
inoffizielles Fanprojekt, nicht mit ihnen verbunden.

## Für dieses Spiel gezeichnet

Das liegt in diesem Repository.

| Was | Gemacht von |
|---|---|
| Logo und Eier der Menüs | `tools/draw_menu_art.py` |
| Schriften der Menüs | `tools/draw_menu_font.py` |
| Lager: Eier der 18 Typen, Nest, Feuer, Zelt, Pflanzen, Hügel, Mond | `tools/draw_camp.py` |
| Regen, Schnee, Nebel, Wolken, Blätter, Glühwürmchen | `tools/arena_tiles.py` |
| EP-Kristalle und Beere am Boden | `tools/draw_ground_items.py` |
| Häuser, Gewächshäuser, Boot, Bank, Brunnen, Pflanzen der Arenen | `tools/own_tilesets/`, `tools/arena_art.py` |
| Banner der README und der Anleitung | `tools/draw_banner.py` |
| Schrift der Webseite, `docs/guide/menu.woff2` | `tools/guide_site.py`, aus der Schrift der Menüs |

Code, Regeln und Texte des Spiels sind ebenfalls aus diesem Projekt.

Die Bilder in `docs/guide/en` und `docs/guide/de` sind Bildschirmfotos dieses Spiels. Sie zeigen Pokémon, Menschen, Kacheln und Schriften aus den
unten genannten Quellen, die ihren Besitzern gehören.

## Software

| Was | Von | Lizenz |
|---|---|---|
| [Godot Engine](https://godotengine.org) | Juan Linietsky, Ariel Manzur und Mitwirkende | MIT |
| [godot-dual-screen](https://github.com/P1tayaa/godot-dual-screen), zweiter Bildschirm auf Android, in `addons/android_second_screen` | P1tayaa | MIT, siehe `LICENSE` dort |

## Kommt beim Einrichten dazu

**Nichts davon liegt in diesem Repository.** `tools/setup_assets.py` nimmt es aus
[pokefirered-expansion](https://github.com/cawtds/pokefirered-expansion), siehe [Assets einfügen](docs/assets.de.md). Die Vorlage beruht auf
der Arbeit von [pret](https://github.com/pret/pokefirered) und [pokeemerald-expansion](https://github.com/rh-hideout/pokeemerald-expansion).

Viele Laufbilder haben Fans gezeichnet. Ihre Namen stehen in den
**[Credits von pokeemerald-expansion](https://github.com/rh-hideout/pokeemerald-expansion/wiki/Credits)**.

| Was | Woher |
|---|---|
| Laufbilder von 1025 Pokémon und 57 Regionalformen | `graphics/pokemon/*/overworld.png` |
| Große Bilder | `graphics/pokemon/*/anim_front.png`, `front.png` |
| 85 andere Formen, darunter die Mega-Entwicklungen | `graphics/pokemon/*/*/` |
| Attacken-Effekte | `graphics/battle_anims/sprites/` |
| Items und Mega-Steine | `graphics/items/icons/`, `graphics/items/icon_palettes/` |
| Rivale, Team Rocket, Item-Ball, Fossil | `graphics/object_events/pics/` |
| Schrift und Rahmen der Runde | `graphics/fonts/`, `graphics/text_window/` |
| Kacheln | `data/tilesets/`: `primary/building`, `primary/general`, `primary/general_autumn`, `primary/general_summer`, `primary/general_winter`, `secondary/battle_arena`, `secondary/battle_factory`, `secondary/cave`, `secondary/digletts_cave`, `secondary/fuchsia_city`, `secondary/mt_ember`, `secondary/pewter_gym`, `secondary/pokemon_league`, `secondary/pokemon_mansion`, `secondary/pokemon_tower`, `secondary/power_plant`, `secondary/rock_tunnel`, `secondary/seafoam_islands`, `secondary/sevii_islands_67`, `secondary/tanoby_ruins`, `secondary/vermilion_gym`, `secondary/viridian_forest` |
| Werte, Entwicklungen, Attacken | `src/data/pokemon/`, `src/data/moves_info.h`, `src/data/types_info.h` |
| Musik, Fanfaren, Effekte | `sound/songs/midi/`, `sound/voicegroups/`, `sound/direct_sound_samples/`, `sound/programmable_wave_samples/`. Welches Stück hinter welchem Titel steckt: `data/sounds.json` |
| Rufe aller Pokémon | `sound/direct_sound_samples/cries/` |

Dabei geändert: Das schillernde Ei ist umgefärbt, weil die Vorlage keins hat. Einige Effekte sind umgefärbt und in 16 Richtungen gedreht. Die
Laufbilder von Krabby und Kingler sind umsortiert. Kacheln sind umgefärbt und neu zusammengesetzt. Musik ist geschnitten, angeglichen und gepackt, neu komponiert ist nichts.

## Namen

| Was | Woher |
|---|---|
| Deutsche Namen der Pokémon und Attacken, geholt von `tools/fetch_names.py` | [PokéAPI](https://github.com/PokeAPI/pokeapi) (Code BSD-3-Clause) |
| Pokédex-Texte auf Deutsch und Englisch, Art, Größe und Gewicht, geholt von `tools/fetch_entries.py` | [PokéAPI](https://github.com/PokeAPI/pokeapi) (Code BSD-3-Clause), Texte aus den Spielen |
| Bilder der Pokémon aus den älteren Spielen, geholt von `tools/fetch_retro.py` | [PokeAPI/sprites](https://github.com/PokeAPI/sprites), Bilder aus den Spielen |
| Welche Attacken ein Pokémon per TM lernt, geholt von `tools/fetch_machines.py` | [PokéAPI](https://github.com/PokeAPI/pokeapi) (Code BSD-3-Clause) |
| Welche Attacken ein Pokémon sonst lernt, geholt von `tools/fetch_lessons.py` | [PokéAPI](https://github.com/PokeAPI/pokeapi) (Code BSD-3-Clause) |
| Fähigkeiten und Wesen | mit PokéAPI abgeglichen |
| Top Vier und Champs | mit [PokéWiki](https://www.pokewiki.de) abgeglichen |
