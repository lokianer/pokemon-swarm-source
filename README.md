<div align="center">

<img src="docs/banner.png" alt="Pokémon Swarm: a camp at night with a nest full of eggs" width="960">

**Your Pokémon. An endless world. A swarm that never stops growing.**

![Godot 4.8](https://img.shields.io/badge/Godot-4.8-478CBF?logo=godotengine&logoColor=white)
![Android](https://img.shields.io/badge/Android-3DDC84?logo=android&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-0078D4)
![Languages](https://img.shields.io/badge/languages-English%20%7C%20Deutsch-E25820)
![Version](https://img.shields.io/badge/version-1.0.5-8840AC)

**English** · [Deutsch](README.de.md)

[Features](#-features) · [Quick start](#-quick-start) · [Asset guide](docs/assets.md) · [Controls](#-controls) · [Building](#-building) · [Credits](CREDITS.md)

</div>

---

A 2D swarm survival fan game for Windows and Android, made with Godot. You steer, the attacks fire on their own. It also runs on
handhelds with two screens, such as the AYN Thor: the field above, cards and touch stick below.

> [!IMPORTANT]
> **This repository contains no graphics, no music and no game data from the Pokémon games.** The game does not start without them.
> One command puts them in place from a copy of the public decompilation: see the **[asset guide](docs/assets.md)**.

## ✨ Features

| | |
|---|---|
| 🐾 **1025 Pokémon and 57 regional forms** | with their own types, values, attacks and evolutions. Mega Evolution with the matching stone |
| 🗺️ **54 arenas** | three for each type. The ground decides who lives there. With night, rain, sun, sandstorm and hail |
| ⚔️ **Attacks from the games** | a Pokémon learns only what it can learn there. Two attacks can merge into one |
| 👑 **Bosses** | four attacks each, all announced on the ground. Gym leaders, legendaries, the Elite Four and a hall of fame |
| 🥚 **Nest** | defeated Pokémon pay for eggs. All levels of all rounds count |
| 🎲 **Six modes** | journey, endless, daily round, boss rush, safari, Elite Four. Four grades of difficulty |
| 🚀 **Visitors** | Team Rocket steals experience, a rival comes back stronger |
| 💾 **Saves** | stop in the middle of a round, take the save to another device |

<div align="center"><img src="docs/eggs.png" alt="One egg for each of the 18 types" width="828"></div>

## 🚀 Quick start

You need [Godot 4.8](https://godotengine.org) as `godot`, [Python](https://www.python.org) 3.10 or newer, [ffmpeg](https://ffmpeg.org)
and git, all of them in your `PATH`. Put both folders next to each other:

```bash
# 1. this repository and the sources of the graphics and sounds, next to each other
git clone https://github.com/lokianer/pokemon-swarm-source.git
git clone https://github.com/cawtds/pokefirered-expansion.git
git -C pokefirered-expansion checkout 79c098752b1aad84936f4a3dd00d6f97da46ed5f

# 2. everything into place, a few minutes
cd pokemon-swarm-source
python -m pip install Pillow
python tools/setup_assets.py ../pokefirered-expansion

# 3. play
godot --path .
```

Something missing, or do you want to use the files of your own ROM hack? → **[Asset guide](docs/assets.md)**

## 🎮 Controls

| | Keyboard | Gamepad | Touch |
|---|---|---|---|
| Walk | WASD or arrow keys | left stick or d-pad | drag anywhere |
| Choose a card | `1` `2` `3` or arrows and Enter | d-pad and bottom button | tap |
| Menu | `Esc` | Start | button at the top right |
| Arrangement of the screens | `Tab` | Select | |

`godot --path . -- --view=two` opens two windows, as on a handheld with two screens.

## 📦 Building

```bash
python tools/build_windows.py      # one EXE
python tools/build_android.py      # one APK for all devices
```

Godot needs its export templates. Android also needs a JDK 17 and the Android SDK, both entered in the editor settings of Godot, and the
debug key that Godot creates. The files go to `../pokemon-swarm-builds`. Other places can be named in `tools/places.json`, see
`tools/places.py`.

## 🧪 Tests

`python tools/test.py` runs all 479 tests, `python tools/test.py rules swarm` only two parts. They need the imported files.

## 📁 What is where

```
src/      the game: battlefield, menus, panel, world, sound, rules, saves
data/     all numbers: arenas, items, attacks, bosses, rounds
assets/   own drawings and texts, and after the setup the files from the games
tools/    setup, drawing scripts, builds, tests
tests/    tests, a bot that plays, scripts that take pictures
docs/     asset guide, rules of the game, map of the code
```

| File | |
|---|---|
| [docs/assets.md](docs/assets.md) | where every file has to go |
| [docs/design.md](docs/design.md) | all rules of the game (German) |
| [docs/architektur.md](docs/architektur.md) | map of the code, commands, pitfalls (German) |
| [CREDITS.md](CREDITS.md) | where everything comes from |

## ⚖️ Legal

An unofficial fan project, not affiliated with Nintendo, Creatures, Game Freak or The Pokémon Company. Pokémon and all names belong to
them. Do not sell the game or files from the games, and do not upload them to a store.
