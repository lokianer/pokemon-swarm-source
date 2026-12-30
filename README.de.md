# Pokémon Swarm

[English](README.md)

![Pokémon Swarm mit den Eiern aller 18 Typen](docs/banner.png)

Ein Fanspiel im Stil von Vampire Survivors, mit Pokémon. Du läufst, dein Pokémon greift von selbst an, und bei jedem Level wählst du eine
von drei Karten. Es ist mit Godot 4.8 gemacht und läuft auf Windows und Android, auch auf Geräten mit zwei Bildschirmen wie dem AYN Thor.
Aktuelle Version: 1.1.6. Das Spiel gibt es auf Deutsch und Englisch. Beim Start fragt es auf GitHub nach einer neuen Version, das lässt
sich in den Einstellungen abschalten.

**Grafiken, Musik und Daten der Pokémon-Spiele sind bis auf Bildschirmfotos und Listen der Anleitung nicht in diesem Repository, und ohne sie startet das Spiel nicht.** Ein Skript holt sie
aus der öffentlichen Vorlage, siehe [Einrichten](#einrichten).

## Was im Spiel ist

- 1025 Pokémon und 57 Regionalformen mit ihren Typen, Werten, Attacken und Entwicklungen, einige auch mit Mega-Entwicklung
- 54 Arenen, drei je Typ, mit Nacht, Regen, Sonne, Sandsturm und Hagel
- Bosse am Ende jeder Etappe: Arenaleiter, legendäre Pokémon und die Top Vier jeder Generation
- Eier im Nest, bezahlt mit besiegten Pokémon und Leveln
- sechs Spielarten (Reise, Endlos, Tagesrunde, Boss-Rausch, Safari, Top Vier) und vier Schwierigkeitsstufen
- 60 Items für eine Runde, und das Ergebnis lässt sich als Bild speichern
- ein eigener Trainer mit 39 Figuren, 37 Frisuren und 87 Sachen zum Anziehen, bezahlt mit Münzen aus den Runden, und 34 Titel
- eine Runde lässt sich unterbrechen und später fortsetzen, der Spielstand exportieren und importieren

[Anleitung](https://lokianer.github.io/pokemon-swarm-source/de/): Steuerung, Menüs, alle Items und Attacken, was jedes Pokémon zum Entwickeln braucht und wie du die nächste Generation freischaltest.

## Einrichten

Gebraucht werden [Godot 4.8](https://godotengine.org) als `godot`, [Python](https://www.python.org) ab 3.10,
[ffmpeg](https://ffmpeg.org) und git im `PATH`.

```bash
git clone https://github.com/lokianer/pokemon-swarm-source.git
git clone https://github.com/cawtds/pokefirered-expansion.git
git -C pokefirered-expansion checkout 79c098752b1aad84936f4a3dd00d6f97da46ed5f

cd pokemon-swarm-source
python -m pip install Pillow
python tools/setup_assets.py ../pokefirered-expansion
godot --path .
```

Das Einrichten dauert ein paar Minuten. Wenn etwas fehlt oder du die Dateien deines eigenen Romhacks nehmen willst, lies
[docs/assets.de.md](docs/assets.de.md).

## Steuerung

| | Tastatur | Gamepad | Touch |
|---|---|---|---|
| Laufen | WASD oder Pfeile | linker Stick oder Steuerkreuz | irgendwo ziehen |
| Karte wählen | `1` `2` `3` oder Pfeile und Enter | Steuerkreuz und untere Taste | antippen |
| Menü | `Esc` | Start | Knopf oben rechts |
| Anordnung der Bildschirme | `Tab` | Select | |

`godot --path . -- --view=two` öffnet zwei Fenster wie auf einem Gerät mit zwei Bildschirmen.

## Bauen

```bash
python tools/build_windows.py      # eine EXE
python tools/build_android.py      # eine APK
```

Godot braucht dafür seine Export-Vorlagen. Für Android kommen JDK 17 und das Android-SDK dazu, beide in den Editor-Einstellungen von Godot
eingetragen, und der Debug-Schlüssel, den Godot anlegt. Für einen eigenen Schlüssel siehe `tools/sign_android.py`. Die Dateien landen in `../pokemon-swarm-builds`. Wie man das ändert, steht in
`tools/places.py`.

## Tests

`python tools/test.py` führt alle Tests aus, `python tools/test.py rules swarm` nur diese zwei Teile. Vorher muss das Spiel eingerichtet sein.

## Ordner

```
src/      Code des Spiels
data/     Arenen, Items, Attacken, Bosse, Runden
assets/   eigene Zeichnungen und Texte, nach dem Einrichten auch die Dateien aus den Spielen
tools/    Einrichten, Zeichenskripte, Bauen
tests/    Tests
docs/     Anleitung für die Assets, Spielregeln, Karte des Codes
```

## Quellen und Rechte

Woher alles kommt, steht in [CREDITS.de.md](CREDITS.de.md).

Das ist ein inoffizielles Fanprojekt. Es ist nicht verbunden mit Nintendo, Creatures, Game Freak oder The Pokémon Company, denen Pokémon und
alle Namen gehören. Das Spiel und Dateien aus den Spielen nicht verkaufen und nicht in einen Store laden.
