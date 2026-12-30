# Pokémon Swarm

[Deutsch](README.de.md)

![Pokémon Swarm, with the eggs of all 18 types](docs/banner.png)

A fan game in the style of Vampire Survivors, with Pokémon. You walk, your Pokémon attacks on its own, and after each level you pick one of
three cards. It is made with Godot 4.8 and runs on Windows and Android, including handhelds with two screens like the AYN Thor.
Current version: 1.1.6. The game is in English and German. At the start it asks GitHub for a newer version, which can be turned off
in the settings.

**The graphics, music and data of the Pokémon games are not in this repository, apart from the screenshots and lists in the guide, and the game does not start without them.** A script
takes them from the public decompilation, see [Setup](#setup).

## What is in the game

- 1025 Pokémon and 57 regional forms with their types, values, attacks and evolutions, some also with a Mega Evolution
- 54 arenas, three for each type, with night, rain, sun, sandstorm and hail
- bosses at the end of each stage: gym leaders, legendary Pokémon, and the Elite Four for each generation
- eggs in the nest, paid for by defeating Pokémon and gaining levels
- six modes (journey, endless, daily round, boss rush, safari, Elite Four) and four grades of difficulty
- 60 items for a round, and the result can be saved as a picture
- an own trainer with 39 figures, 37 hairstyles and 87 things to wear, paid for with coins from the rounds, and 34 titles
- a round can be stopped and continued later, and the save can be exported and imported

[Guide](https://lokianer.github.io/pokemon-swarm-source/): controls, menus, all items and attacks, what every Pokémon needs to evolve, and how to unlock the next generation.

## Setup

You need [Godot 4.8](https://godotengine.org) as `godot`, [Python](https://www.python.org) 3.10 or newer,
[ffmpeg](https://ffmpeg.org) and git in your `PATH`.

```bash
git clone https://github.com/lokianer/pokemon-swarm-source.git
git clone https://github.com/cawtds/pokefirered-expansion.git
git -C pokefirered-expansion checkout 79c098752b1aad84936f4a3dd00d6f97da46ed5f

cd pokemon-swarm-source
python -m pip install Pillow
python tools/setup_assets.py ../pokefirered-expansion
godot --path .
```

The setup script takes a few minutes. If something is missing, or if you want to use the files of your own ROM hack, read
[docs/assets.md](docs/assets.md).

## Controls

| | Keyboard | Gamepad | Touch |
|---|---|---|---|
| Walk | WASD or arrow keys | left stick or d-pad | drag anywhere |
| Choose a card | `1` `2` `3` or arrows and Enter | d-pad and bottom button | tap |
| Menu | `Esc` | Start | button at the top right |
| Arrangement of the screens | `Tab` | Select | |

`godot --path . -- --view=two` opens two windows, as on a handheld with two screens.

## Building

```bash
python tools/build_windows.py      # one EXE
python tools/build_android.py      # one APK
```

Godot needs its export templates. For Android you also need JDK 17 and the Android SDK, both entered in the editor settings of Godot, and
the debug key that Godot creates. To sign with your own key, see `tools/sign_android.py`. The files go to `../pokemon-swarm-builds`. To change that, see `tools/places.py`.

## Tests

`python tools/test.py` runs all tests, `python tools/test.py rules swarm` only those two parts. Run the setup first.

## Folders

```
src/      code of the game
data/     arenas, items, attacks, bosses, rounds
assets/   own drawings and texts, after the setup also the files from the games
tools/    setup, drawing scripts, builds
tests/    tests
docs/     asset guide, rules and map of the code (the last two in German)
```

## Credits and legal

Where everything comes from is listed in [CREDITS.md](CREDITS.md).

This is an unofficial fan project. It is not affiliated with Nintendo, Creatures, Game Freak or The Pokémon Company, who own Pokémon and
all names. Do not sell the game or files from the games, and do not upload them to a store.
