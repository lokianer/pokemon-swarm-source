<div align="center">

<img src="docs/banner.png" alt="Pokémon Swarm: ein Lager bei Nacht mit einem Nest voller Eier" width="960">

**Dein Pokémon. Eine endlose Welt. Ein Schwarm, der immer größer wird.**

![Godot 4.8](https://img.shields.io/badge/Godot-4.8-478CBF?logo=godotengine&logoColor=white)
![Android](https://img.shields.io/badge/Android-3DDC84?logo=android&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-0078D4)
![Sprachen](https://img.shields.io/badge/Sprachen-Deutsch%20%7C%20English-E25820)
![Version](https://img.shields.io/badge/Version-1.0.5-8840AC)

[English](README.md) · **Deutsch**

[Was drin ist](#-was-drin-ist) · [Schnellstart](#-schnellstart) · [Assets einfügen](docs/assets.de.md) · [Steuerung](#-steuerung) · [Bauen](#-bauen) · [Quellen](CREDITS.de.md)

</div>

---

Ein 2D-Schwarmspiel als Fanprojekt für Windows und Android, gemacht mit Godot. Du lenkst, die Attacken feuern von selbst. Es läuft auch
auf Geräten mit zwei Bildschirmen wie dem AYN Thor: oben das Feld, unten Karten und Touch-Stick.

> [!IMPORTANT]
> **In diesem Repository sind keine Grafiken, keine Musik und keine Spieldaten aus den Pokémon-Spielen.** Ohne sie startet das Spiel
> nicht. Ein Befehl fügt sie aus einer Kopie der öffentlichen Vorlage ein: siehe **[Assets einfügen](docs/assets.de.md)**.

## ✨ Was drin ist

| | |
|---|---|
| 🐾 **1025 Pokémon und 57 Regionalformen** | mit eigenen Typen, Werten, Attacken und Entwicklungen. Mega-Entwicklung mit dem passenden Stein |
| 🗺️ **54 Arenen** | drei je Typ. Der Boden entscheidet, wer dort lebt. Mit Nacht, Regen, Sonne, Sandsturm und Hagel |
| ⚔️ **Attacken aus den Spielen** | ein Pokémon lernt nur, was es dort lernen kann. Zwei Attacken können verschmelzen |
| 👑 **Bosse** | je vier Angriffe, alle kündigen sich am Boden an. Arenaleiter, Legendäre, Top Vier und Ruhmeshalle |
| 🥚 **Nest** | besiegte Pokémon bezahlen Eier. Die Level aller Runden zählen zusammen |
| 🎲 **Sechs Spielarten** | Reise, Endlos, Tagesrunde, Boss-Rausch, Safari, Top Vier. Vier Schwierigkeitsstufen |
| 🚀 **Besuch** | Team Rocket klaut EP, ein Rivale kommt stärker zurück |
| 💾 **Spielstand** | Runde mittendrin unterbrechen, Spielstand auf ein anderes Gerät mitnehmen |

<div align="center"><img src="docs/eggs.png" alt="Ein Ei für jeden der 18 Typen" width="828"></div>

## 🚀 Schnellstart

Gebraucht werden [Godot 4.8](https://godotengine.org) als `godot`, [Python](https://www.python.org) ab 3.10, [ffmpeg](https://ffmpeg.org)
und git, alle im `PATH`. Beide Ordner liegen nebeneinander:

```bash
# 1. dieses Repository und die Vorlage für Grafiken und Töne, nebeneinander
git clone https://github.com/lokianer/pokemon-swarm-source.git
git clone https://github.com/cawtds/pokefirered-expansion.git
git -C pokefirered-expansion checkout 79c098752b1aad84936f4a3dd00d6f97da46ed5f

# 2. alles an seinen Platz, ein paar Minuten
cd pokemon-swarm-source
python -m pip install Pillow
python tools/setup_assets.py ../pokefirered-expansion

# 3. spielen
godot --path .
```

Fehlt etwas, oder willst du die Dateien deines eigenen Romhacks nehmen? → **[Assets einfügen](docs/assets.de.md)**

## 🎮 Steuerung

| | Tastatur | Gamepad | Touch |
|---|---|---|---|
| Laufen | WASD oder Pfeile | linker Stick oder Steuerkreuz | irgendwo ziehen |
| Karte wählen | `1` `2` `3` oder Pfeile und Enter | Steuerkreuz und untere Taste | antippen |
| Menü | `Esc` | Start | Knopf oben rechts |
| Anordnung der Bildschirme | `Tab` | Select | |

`godot --path . -- --view=two` öffnet zwei Fenster wie auf einem Gerät mit zwei Bildschirmen.

## 📦 Bauen

```bash
python tools/build_windows.py      # eine EXE
python tools/build_android.py      # eine APK für alle Geräte
```

Godot braucht dafür seine Export-Vorlagen. Für Android kommen ein JDK 17 und das Android-SDK dazu, beide in den Editor-Einstellungen von
Godot eingetragen, und der Debug-Schlüssel, den Godot anlegt. Die Dateien landen in `../pokemon-swarm-builds`. Andere Orte stehen in
`tools/places.json`, siehe `tools/places.py`.

## 🧪 Tests

`python tools/test.py` führt alle 479 Tests aus, `python tools/test.py rules swarm` nur zwei Teile. Sie brauchen die eingefügten Dateien.

## 📁 Was wo steht

```
src/      das Spiel: Kampffeld, Menüs, Bedienfeld, Welt, Ton, Regeln, Spielstand
data/     alle Zahlen: Arenen, Items, Attacken, Bosse, Runden
assets/   Selbstgezeichnetes und Texte, nach dem Einrichten auch die Dateien aus den Spielen
tools/    Einrichten, Zeichenskripte, Bauen, Tests
tests/    Tests, ein Bot, der spielt, Skripte für Bilder
docs/     Anleitung für die Assets, Spielregeln, Karte des Codes
```

| Datei | |
|---|---|
| [docs/assets.de.md](docs/assets.de.md) | wo welche Datei hingehört |
| [docs/design.md](docs/design.md) | alle Spielregeln |
| [docs/architektur.md](docs/architektur.md) | Karte des Codes, Befehle, Stolpersteine |
| [CREDITS.de.md](CREDITS.de.md) | woher alles kommt |

## ⚖️ Rechte

Inoffizielles Fanprojekt, nicht verbunden mit Nintendo, Creatures, Game Freak oder The Pokémon Company. Pokémon und alle Namen gehören
ihnen. Das Spiel und Dateien aus den Spielen nicht verkaufen und nicht in einen Store laden.
