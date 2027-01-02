# Architektur

Die Spielregeln stehen in `design.md`, das Einrichten in [assets.de.md](assets.de.md).
Stand: 2026-12-30, Version 1.1.6.

## Überblick

```
Main ─┬─ Battlefield        Kampffeld, 480 × 270 Spielpixel   ┐ kennen einander nicht,
      ├─ ControlPanel       Bedienfeld, 310 × 270 Spielpixel  ┘ reden nur über Signale in main.gd
      ├─ Menus              alle Seiten, über beiden Bildschirmen
      ├─ Soundtrack         hört Runde und Menüs zu und sagt der Jukebox, was zu hören ist
      └─ ScreenArrangement  legt beide auf einen oder auf zwei Bildschirme
```

| Wo | Was |
|---|---|
| `src/main/main.gd` | setzt alles zusammen, verbindet die Signale, nimmt Tasten und Stick an, hält den Spielstand und wendet die Einstellungen an. `new_round(setup)` startet eine Runde ohne Menü, `steering` ist der Eingang für Bots |
| `src/main/web_page.gd` | öffnet Seiten im Browser, ohne Fenster (Tests) nie |
| `src/battlefield/` | die Runde: `battlefield` (Zustände und Takt) mit seinen Teilen `card_hand` (Karten), `boss_fight`, `finds` (Fundsachen), `visits` (Schwarm, Seltene, Team Rocket, Rivale) und `leader_form` (Mega und andere Formen), `walker` → `player` und `enemy` → `boss`, `swarm` (alle Gegner: erscheinen, laufen, Abstand halten, suchen), `attacks` + `forms/` (zehn Formen von Attacken), `bosses/` (18 Arten anzugreifen), `enemy_fire` (Schüsse, Würfe und Wolken wilder Pokémon; wer es kann, steht in `data/ranged_book`), `helpers`, `effects`, `damage_numbers`, `pickups`, `field_hud` + `field_letters` (Schrift über dem Feld) und `way_arrows` (Pfeile zu Team Rocket), `palette` (Farben), `white.tres` (malt eine Figur weiß) |
| `src/rules/` | Regeln ohne Szenen, gut testbar: `poke_type`, `damage_rules`, `progress` (EP und Level), `stat_sheet` (Werte aus Art, Level und Items), `attack_slot`, `card`, `card_deck`, `wave_director` |
| `src/data/`, `data/` | Klassen für Daten und die Werte der heutigen Runde (`round.tres`, `species/`, `attacks/`, `items/`), dazu die beiden Bücher, siehe unten |
| `src/world/` | `season` (Jahreszeit und Halloween nach dem Datum der Runde), endlose Welt: `world_generator` (rechnet ein Stück nur aus Startzahl und Ort aus), `world` (lädt Stücke um die Kamera, `is_blocked`, `slide`), `flow_field` (Wege um Hindernisse), `landmarks`, `world_tiles` |
| `src/menu/` | alles außerhalb der Runde und das Startmenü, siehe „So laufen die Menüs“ |
| `src/panel/` | Bedienfeld der Runde, siehe „So ist das Bedienfeld gebaut“ |
| `src/sound/`, `data/sounds.json` | `soundtrack` (wann was zu hören ist) und `jukebox` (Musik, Fanfaren, Effekte, Rufe), siehe „Ton“ |
| `src/screens/` | `screen_plan` (Geometrie), `pixel_screen` (vergrößert nur ganzzahlig), `screen_arrangement`, `second_screen` (Grundlage für den zweiten Bildschirm), `window_screen` (zweites Fenster am PC), `android_screen` (zweiter Bildschirm auf Android) |
| `addons/android_second_screen/` | bringt die Erweiterung für den zweiten Bildschirm in den Android-Build |
| `tools/`, `tests/` | Import aus der Vorlage und unsichtbarer Start; Tests, Bot, Bilder |

## So laufen die Menüs

`Menus` (`src/menu/menus.gd`) liegt als eigener Knoten über beiden Bildschirmen. Main verbindet nur seine Signale
(`round_wanted`, `go_on_wanted`, `go_home_wanted`, …) und gibt ihm mit `begin(profile)` den Spielstand.

| Wo | Was |
|---|---|
| `menu_flow.gd` | was offen ist und was markiert ist, ohne Bilder: `open`, `back`, `move`, `choose`, `play(setup)`. So lässt es sich ohne Fenster testen |
| `menu_page.gd` | eine Seite, eine Klasse je Seite, ohne Verzeichnis: `flow.open(ArenasPage.new())` |
| `pages/` | die Seiten; `collection/` Pokédex und Pokémon, `statistics/`, `camp/` Nest, Schlüpfen und Rast |
| `look/` | das Aussehen: `slant` (die schräge Ebene), `ramp` (sechs Töne je Typ), `lettering`, `sheet` (Ebenen eines Bildschirms), `cut_screen` (der Schnitt), `herd` (der Schwarm) |

- **Eine Seite schreiben:** von `MenuPage` erben, `rows()` (Einträge als `StringName`, je Zeile einer oder zwei), `kind(entry)`
  (Typ, dessen Licht der Bildschirm bekommt), `look(entry)` (`EntryLook`: Titel, Tatsachen, Bild, Balken), `poster(entry)`
  (`Poster`: was oben steht) und `choose(entry)`. Mehr braucht es meistens nicht. Einträge, die mit `note` beginnen, sind nur
  zum Lesen. Eine lange Liste kommt mit `MenuList` und dem Eintrag `LIST`.
- **Oben bleibt stehen**, solange `upper_key(entry)` gleich bleibt. `flow.refresh()` zeigt neue Inhalte ohne Schnitt,
  `flow.turn_over()` mit Schnitt, `flow.change_picture()` schneidet nur das Bild oben.
- **Lebende Bilder:** jedes `Control` kann hinter einer Seite laufen (`Poster.living`, festhalten mit `keep()`), zum Beispiel
  `ArenaPicture` (die Welt der nächsten Runde) oder `Camp`. Kommt in der nächsten Ansicht dasselbe, läuft es weiter.
- **Speichern:** Main hält das `Profile`, notiert die Runde alle zehn Sekunden und beim Verlassen der App. Nur die echte App
  lädt den Spielstand. Tests und Bilder setzen `main.profile` vorher selbst (`tests/profiles.gd`).
- **Bilder von jeder Seite:** `tests/menu_pictures.gd`, mit `--view=two|tall|short|wide|narrow` und `--save=evenings|newcomer|…`.
  `tests/test_menu.gd` öffnet jede Seite auf jeder Größe und prüft, dass nichts abgeschnitten und nichts unerreichbar ist.

## So läuft eine Runde

`Main.new_round(setup)` baut ein neues `Battlefield` und ruft `begin(setup)` auf, das `RoundSetup` kommt von
`profile.setup_for(anführer, arena)`. Gleiches Setup und gleiche Eingaben ergeben exakt dieselbe Runde.

- **Zustände:** `READY` → `RUNNING` ⇄ `CHOOSING` (Karten), `EVOLVING`, `PAUSED` → `ENDING` (1,6 s) → `RESTING` (Rast nach einem Boss) →
  `TRAVELLING` → `RUNNING`, oder am Schluss `ENDED`
- **Ein Takt** (`_step`, 60-mal je Sekunde, nur in `RUNNING`): Uhr → Spieler → Welt nachladen → Wellen und neue Gegner →
  Boss → Schwarm → Attacken → Fundsachen → Levelaufstieg
- **Kampffeld → Bedienfeld:** `state_changed`, `stage_started`, `species_changed`, `health_changed`, `experience_changed`,
  `clock_changed`, `score_changed`, `build_changed`, `helpers_changed`, `wave_started`, `families_changed`, `family_counted`,
  `boss_expected`, `boss_appeared`, `boss_health_changed`, `boss_gone`, `cards_offered`, `round_ended` (mit `RoundResult`)
- **Bedienfeld → Kampffeld:** `stick_moved`, `card_chosen` → `hand.choose(i)`, `pause_pressed` → `menus.press_start()`.
  Pause, Rast und Ergebnis sind Seiten der Menüs

**Bosse** (`boss.gd`, `bosses/`): Ein Boss läuft, warnt, handelt und ist nach drei Angriffen müde (`Mood`). Unter halben KP brüllt er
(`ROAR`, `is_angry`) und greift manchmal zweimal direkt nacheinander an, im letzten Drittel fast immer: einmal im Stand und einmal in Bewegung. Der letzte Angriff vor der ersten Pause jeder Hälfte ist `BlastMove`, den genug
Schaden abbricht (`broken()`). Wie viel kürzer eine Ansage ist, steht in `BossMove.haste`. Was am Boden bleibt, macht `BossTraces` aus `places()`.
In der allerersten Runde gilt nichts davon (`is_gentle`).
`BossMove.kind_for(record)` sagt nach seinen Werten, was er am besten kann, `kinds_for` nennt alle sieben Angriffe: den besten, zwei im Stand, den zu seinem
ersten Typ (`_SPECIAL`), zwei in Bewegung (`_MOVING`) und einen weiteren aus `_SPECIAL`, der erst unter halben KP kommt. Nie kommt zweimal derselbe. Zwischen zwei Angriffen umkreist er den Anführer
(`circles_within`). `sway` bewegt ihn während der Ansage, `speed` während des Angriffs, `_orbit` um den Anführer herum. `pull` zieht den Anführer mit, und wer `backfired` setzt, hat den Boss selbst getroffen. Jede Art ist eine Klasse mit `begin`, `strike`, `step`, `threatens(point)`
(das wird gleich getroffen, für Bots) und eigenem Malen. Alle Zeiten und Größen stehen in `data/bosses.tres` (`BossRules`). Eine neue Art: Klasse schreiben, Wert an `Kind` anhängen, in `BossMove.make` eintragen.

**Karten aus Chunks:** Hat eine Arena `ArenaData.chunks` (`data/chunks/*.tres`, `ChunkBook`), wird sie aus gezeichneten Stücken von 16 x 16 Feldern
zusammengesetzt. Das Format steht oben in `chunk_book.gd`. `ChunkLayout` legt je Gegend einen Ort fest, verbindet die Orte mit Wegen, lässt Bäche
von Teich zu Teich laufen und füllt den Rest mit ruhigen Stücken, auch großen von 32 x 32. Jedes Stück kommt auch gespiegelt vor, keines neben sich selbst.
Wie weit die Orte auseinander liegen, wie krumm die Wege sind, wie dicht das Land ist und wie groß Felder und Seen werden, sagt `LandStyle`. Jede Arena
nennt in `styles` einen oder mehrere davon, die Startzahl der Welt wählt einen aus. `fields` sind ihre Böden für große Felder, `lake` der für Seen. Ein See
hat immer ein eigenes Quadrat mit Abstand zum nächsten, damit er niemanden einschließt. Ändert sich, wie Welten entstehen, `_LAND` in `battlefield.gd`
erhöhen: Gespeicherte Runden suchen dann einen freien Platz.
`test_world.gd` prüft Buchstaben, Anschlüsse und dass überall drei Felder Platz sind. Wände sind eigene Buchstaben. Alle 54 Arenen sind so
gebaut: die Dorfwiese von Hand in ihrer Datei, die anderen in `MAPS` von `tools/draw_chunks.py`, das ihre Dateien schreibt. Die alte Bauweise aus
Schichten, Bewuchs und Landmarks gibt es noch zum Vergleichen (`--pieces=0` bei `arena_pictures.gd`, `pieces=0` bei `measure.gd`).

**Spielarten:** `RoundMode.prepare(setup, mode, grade)` macht aus einer Reise eine andere Spielart, die Zahlen stehen in `RoundData` und
`GrowthRules`. **Trainer:** `TeamVisit` lässt jemanden mit einem Team kommen und wieder gehen, `Trainer` ist nur die Figur. Das Team sind `Enemy` mit
`has_trainer`, sie werden nicht gespeichert. `RivalVisit` ist der Rivale, `GangVisit` sind Team Rocket und die anderen Teams. Wer sie sind und wen sie
dabeihaben, steht in `Gang`, ihre Figuren zeichnet `tools/draw_gangs.py`. Welche kommen können, steht in `RoundSetup.starters_from`. **Nacht und Wetter:** `ArenaSky.over()` rechnet sie aus Welt und Etappe aus, `World` zeigt
sie, `Wildlife.ghosts` und `StatSheet.weather()` wirken. Was eine Arena davon haben kann, steht in `ArenaData.climate` und `more_weather`,
welchen Typ ein Wetter stärkt, in `WeatherData.STRONGER`. **Tagesrunde:** `RoundPlanner.daily_for()` rechnet sie aus dem Datum aus, `PlayerNumbers.daily` ist der Rekord.
**Fähigkeiten:** `AbilityBook` kennt Namen und Wirkung, `AbilityBook.of()` wählt aus den echten Fähigkeiten der Familie eine aus, `StatSheet` rechnet damit. Was bei
Berührung passiert, steht in `Battlefield._on_enemy_touched()`. **Wesen:** `NatureBook`, welche ein Pokémon hat, folgt aus Spielstand-Zahl, Art und Herzen; gespeichert
wird nur das gewählte. **Top Vier:** `LeagueBook`, `RoundPlanner.league_for()`, Siege stehen in `PlayerNumbers.hall`.

**Teile des Kampffelds:** `CardHand`, `BossFight`, `Finds`, `Visits` und `LeaderForm` kennen das `Battlefield`, dem sie gehören, und haben je ihren eigenen Zustand. Nach
außen meldet nur das `Battlefield`. Was eine Etappe auslost, kommt aus `Luck.in_stage(welt, etappe, wofür)`.
**Umbauen ohne Folgen:** Gleiche Welt und gleicher Bot ergeben dieselbe Runde. `tests/bot_round.gd` mit `news=1` vor und nach dem Umbau laufen lassen und die
Ausgaben ohne die Millisekunden vergleichen.

**Zahlen für den Spieler** (`rules/figures.gd`): `StatSheet.force_of` ist der Schaden pro Sekunde gegen eine Gruppe. Er beruht auf
dem Maßstab aus `tests/attack_yardstick.gd`: Jede Stufe macht das Anderthalbfache. `damage_of` ist ein einzelner Treffer.

**Etwas hinzufügen**, jeweils als Datei und dann in `data/round.tres` eintragen:

- **Gegner oder Starter:** `data/species/name.tres` (`SpeciesData` mit der Nummer im Nationaldex), Gegner als `WaveData`
- **Attacke:** gibt es schon, `AttackBook.for_move(SpeciesBook.move("ember"))` baut sie aus den Daten der Spiele. Was eine Form
  tut, steht in `src/battlefield/forms/`, ihre fünf Stufen in `data/attacks/forms/`, alle gemeinsamen Zahlen in
  `data/attacks/rules.tres` (`AttackRules`, auch Brand, Frost und so weiter: `Ailments`)
- **Fusion mit eigener Animation:** Eintrag in `data/attacks/fusion_shows.json`, Bilder und Icon in einem Teil von
  `tools/fusion_art.py`. `"motion"` wählt einen gemeinsamen Ablauf: `outbreak` (etwas bricht aus dem Boden, als Fläche, Linie, Fächer,
  Kreis, Spirale oder Ring, der sich schließt), `rain` (etwas fällt vom Himmel), `volley` (vieles fliegt oder rollt los, auch hin und
  zurück oder an einer Kette), `swing` (Schweres kreist um dich), `rays` (Strahlen drehen sich), `seekers` (jedes sucht sich ein Ziel), `arcs`
  (Blitze springen aus dir), `rings` (Ringe laufen nach außen). Sonst bekommt sie eine eigene
  Klasse in `src/battlefield/fusions`. Jeder Teil
  von `tools/fusion_art.py` hat sein eigenes Bild in `assets/effects/fusions`, geladen wird es erst, wenn die Fusion entsteht.
  Wie groß ein Bild im Spiel ist, steht in `tools/fusion_sizes.json`. Keine großen Figuren in der Mitte, und höchstens etwa ein Drittel
  des Bildes verdecken. Danach
  Stärke (`tests/attack_yardstick.gd -- shows`) und Tempo (`tests/paint_speed.gd`) messen
- **Item:** `data/items/name.tres` (`StatUpgrade`), Bild in `ITEMS` von `tools/import_assets.py`
- **Test** (ohne Eintrag): `tests/test_name.gd` mit `extends TestCase`, jede Methode `test_…` läuft auf einem frischen Exemplar

## So ist das Bedienfeld gebaut

Es liegt auf derselben schrägen Ebene wie die Menüs (`Slant`) und im Licht des Typs, der gerade führt (`Ramp`).
`PanelPlan` rechnet aus der Größe des Bildschirms aus, wo alles liegt, ohne Knoten und ohne Bilder. Jede Ebene ist so groß wie
der ganze Bildschirm und malt nur ihren Teil:

| Ebene | Was |
|---|---|
| `leader_row` | oben: Bild, Name, Level, KP und EP |
| `build_row` | darunter elf Plätze: vier Attacken, zwei Helfer, fünf Items |
| `round_facts` | Welle, Zeit, Boss, Familien auf dem Boden und Nest |
| `move_table` | mit echtem Stick statt des Touch-Sticks: Attacken mit Stufe, Schaden/s und Anteil |
| `touch_stick`, `pause_button` | der Daumen darf überall unter den Plätzen ziehen, nur nicht auf der Pause |
| `card_rows`, `card_words` | die Karten als drei Zeilen; lange Texte bekommen kleinere Schrift |

`tests/test_panel.gd` prüft jeden Kartentext, jeden Namen und jeden Finger auf fünf Größen. Bilder aller Zustände nebeneinander:
`python tools/hidden.py 60 godot --path . --script res://tests/panel_pictures.gd -- --to=DATEI.png --scale=2`

## Ton

`Soundtrack.begin()` hört den Menüs zu, `Soundtrack.follow(field)` einer neuen Runde. Nur er spricht mit der `Jukebox`.

- **Musik** folgt dem Ort: `ArenaData.music` in der Arena, eigene Stücke für Boss, Legende, Sieg, Lager und Menü. Ein Stück geht
  dort weiter, wo es verlassen wurde. Im Startmenü tritt es zurück (`is_hushed`).
- **Effekte** haben in `data/sounds.json` einen kürzesten Abstand und eine höchste Zahl gleichzeitig. Im Schwarm bleibt es so
  bei etwa fünf Tönen je Sekunde, `tests/test_soundtrack.gd` misst das mit dem Bot.
- **Rufe:** eine Seite nennt mit `voice()` das Pokémon, das man beim Öffnen hört. Alle 1025 liegen in `assets/sound/cries.pack`, weil jede
  Datei mit denselben 3 KB beginnt; `Jukebox.cry_of()` liest einen heraus, `tools/render_sound.py` schreibt sie.
- **Neues Stück:** `python tools/render_sound.py --add beach=mus_surf --to music --for "a second one for the coast"`, dann `--import`.

## Daten aller 1025 Pokémon und 57 Regionalformen

`SpeciesBook` und `EffectBook` brauchen keinen Knoten und laden beim ersten Zugriff:

```gdscript
var glumanda: SpeciesRecord = SpeciesBook.record(4)              # Nummer im Nationaldex, 1 bis 1025, danach Regionalformen
glumanda.title; glumanda.types; glumanda.speed; glumanda.catch_rate; glumanda.stage; glumanda.is_legendary
glumanda.picture(true)                                          # sechs Laufbilder, hier schillernd
glumanda.attacks_at(12)                                         # Attacken auf Lv. 12, nie leer
glumanda.evolutions_with(1)                                     # Entwicklungen, wenn nur Generation 1 offen ist
glumanda.hatches_with(1)                                        # darf aus einem Ei kommen (Pikachu: mit Generation 1 ja, ab 2 nein)
SpeciesBook.of_type(PokeType.Kind.WATER, 1)                     # alle Wasser-Pokémon der 1. Generation
EffectBook.picture(PokeType.Kind.ICE, MoveRecord.Use.FLY)       # FLY fliegt, HIT trifft, AREA füllt eine Fläche
PokeType.effectiveness(PokeType.Kind.FIRE, glumanda.types)      # 0 bis 4; dazu PokeType.title() und PokeType.COLORS
```

- **`SpeciesRecord` und `SpeciesData`:** Der Record hat die Werte der echten Spiele. `SpeciesData` (`data/species/*.tres`)
  hat die für eine Runde abgestimmten Werte und verweist mit `number` auf den Record.
- **Laufbilder:** Reihenfolge unten, oben, links, je zwei Bilder; rechts ist links gespiegelt. `side` ist 32, bei 25 großen
  Arten 64. Der Fußpunkt stimmt mit `offset.y = 2 - side / 2`. `body` ist der gefüllte Teil von vorn.
- **Attacken:** `use` kommt aus den Spielen: Berührung = `HIT`, trifft alle = `AREA`, sonst `FLY`. `power` 0 heißt
  „eigene Regel“ (Konter, Nachtnebel und so weiter); `attacks_at` lässt diese weg.
- **Neu erzeugen:** `python tools/import_assets.py`, einzeln mit `--only pokemon` und so weiter. Die Vorlage wird nur gelesen.
  Ein neuer Effekt ist eine Zeile in `tools/type_effects.py`, ein neues
  Item-Bild eine in `ITEMS`, ein deutscher Name steht in `tools/german_*.txt` (`tools/fetch_names.py`).

**Was die Daten nicht hergeben:** Im `SpeciesBook` stehen normale und regionale Formen. Mega-Formen und andere stehen im
`SpeciesForm` (`tools/form_sheets.py`). Regionalformen sind eigene Arten ab Nr. 1026: `national` ist die Nummer der
Normalform, `since` die Generation, ab der es sie gibt, `SpeciesBook.numbers_up_to(n)` zählt alle auf, die mit Generation n da sind.
`regional` heißt: von einer Normalform zu einer Regionalform, dafür braucht es ein Andenken.
13 Arten haben keine brauchbare eigene Attacke; sie leihen sich eine von der Stufe davor oder danach, sonst ist es
„Verzweifler“ (`has_borrowed_moves`). Xerneas, Meteno und Ogerpon sehen schillernd aus wie normal. Das schillernde Ei ist
selbst umgefärbt.

## Sprache

Deutsch steht direkt im Code und in den Ressourcen und ist zugleich der Schlüssel: `Say.text("Stufe %d") % 3`, erst übersetzen, dann
füllen. Das Englische steht in `assets/text/english.json`. `title` und `text` von Ressourcen und Arten geben von selbst die richtige
Sprache. Zahlen, Prozent und Datum über `LocalText`. `tests/test_language.gd` findet Texte ohne Übersetzung und prüft jede Seite
und Karte auch auf Englisch auf ihren Platz. Bilder auf Englisch: `--language=en`.

## Was gespeichert wird

`Profile` schreibt `profile.json`, die laufende Runde liegt daneben in `profile_round.json` (`Checkpoint`). `Battlefield.remember()`
macht aus der Runde eine Tabelle, `resume()` liest sie, `RoundMemory` prüft dabei jeden Wert. `SaveTransfer` packt beides in eine
Datei zum Mitnehmen. Neue Felder dürfen fehlen; was eine Version nicht kennt, behält sie.

## Befehle

```bash
godot --headless --path . --import                                                   # nach dem Klonen, nach neuen Bildern oder class_name
python tools/test.py                                                                # alle Tests in vier Teilen gleichzeitig, 9 s; nur ein Teil: rules swarm
godot --headless --path . --fixed-fps 60 --script res://tests/run_tests.gd           # dasselbe nacheinander, 32 s; nur ein Teil: -- rules, nur ein Test: -- rules.test_type_table
godot --headless --path . --fixed-fps 60 --script res://tests/bot_round.gd -- 101    # Bot spielt Welt 101; schlechter: -- clumsy 201
godot --headless --path . --script res://tests/crowd_speed.gd -- 140 250               # wie lange dauert ein Takt mit so vielen Gegnern
python tools/build_android.py                                                        # APK für das Gerät; mit "emulator" für das virtuelle
python tools/engine/build.py windows                                                 # schlanke Engine, einmal je Plattform
python tools/sign_android.py DATEI.apk   # eigener Schlüssel ab 1.0.8, läuft beim Bauen von selbst mit; der Schlüssel liegt außerhalb des Projekts, siehe tools/places.py
python tools/draw_chunks.py volcano      # Chunks einer Arena neu schreiben
python tools/arena_tiles.py scrapyard    # Tiles einer Arena neu zeichnen, die dritten Arenen je Typ stehen in arena_third.py
python tools/hidden.py 100 godot --path . --fixed-fps 60 --disable-vsync --script res://tests/pictures.gd -- --view=two --world=101 --scale=2 --to=ORDNER
godot --headless --path . --script res://tests/measure_bosses.gd -- skilled seconds=50  # was der Boss allein kostet, mit gentle wie vor 1.1
python tools/measure_rounds.py --seconds 50 --processes 4                            # wie oft ein Bot welche Etappe schafft
godot --path . -- --view=two --world=101                                             # selbst spielen, zwei Fenster, feste Welt
```

Am PC: WASD oder Pfeile, `1` bis `3` oder Pfeile und Enter für die Karten, `Esc` für Pause, `Tab` wechselt die Anordnung.
Gamepad: linker Stick oder Steuerkreuz, untere Taste zum Bestätigen, Start für Pause, Select für die Anordnung.

`tools/hidden.py SEKUNDEN programm …` startet ein Programm auf einem eigenen, unsichtbaren Windows-Desktop: echte Fenster und
echte Grafik, aber nichts erscheint auf dem Schirm und nichts nimmt einem laufenden Spiel den Fokus weg. Es gibt die Ausgabe
und den Rückgabewert weiter und beendet das Programm nach der angegebenen Zeit (dann ist der Rückgabewert 124). Alles mit
Bildern so starten, nie direkt.

## Stolpersteine

- **Virtuelles Gerät als Handy:** `emulator.exe -avd thor -skin 1080x2400 …` startet es hochkant, `cmd overlay enable
  com.android.internal.display.cutout.emulation.tall` gibt ihm eine Kamera. Mit `wm size` geht das nicht, dann meldet Android keine.
  Den zweiten Bildschirm schaltet `settings put global overlay_display_devices 1240x1080/320` ein. Bei jedem Start bleibt das Bild
  dort 45 bis 60 Sekunden dunkel, auch mit 12 GB und auf der SSD, vermutlich wegen der Shader. Nicht neu starten, sonst beginnt es von vorn.
  Gerät und SDK dafür liegen in `C:\Android`, der Build nimmt weiter das SDK auf D:. Herunterfahren mit `adb shell reboot -p`: Nach `emu kill`
  kurz nach einer Installation fehlt die App.

- **Warnungen sind Fehler,** beim Übersetzen und in den Tests. Häufig: fehlender Typ, Ganzzahl-Division (`floori(a / 4.0)`),
  Namen wie `log`, die etwas verdecken, ungenutzte Parameter (mit `_` beginnen lassen).
- **„Could not find type“** heißt fast immer: `--import` fehlt. Der allererste
  Import meldet Fehler zu `small.fnt` und `normal.fnt`; das ist harmlos, der zweite ist sauber.
- **Fehlt etwas im Export?** Das zeigt sich ohne Handy und ohne Vorlagen: `godot --headless --path . --export-pack PRESET x.pck`,
  dann `godot --headless --main-pack x.pck --fixed-fps 60 --script res://tests/bot_round.gd -- 101`. Das Preset darf `tests/`
  dafür nicht ausschließen.
- **Schlanke Engine:** Die fertigen Builds laufen auf einem eigenen Godot ohne 3D, Physik, Navigation, Vulkan und die meisten
  Module (`tools/engine/slim.py`) und ohne die Klassen aus `tools/engine/classes.json`. Wer eine davon braucht, zum Beispiel `LineEdit`,
  streicht sie dort und baut die Engine neu. Mit `--tests` entsteht eine Engine, auf der alle Tests laufen:
  `python tools/test.py --engine=ORDNER/slim/windows-tests.exe`. `tools/pack_data.py` packt die Dateien in der EXE,
  lesen kann das nur diese Engine. Klassen daraus gibt es im Editor und in den Tests, im Build aber nicht, zum Beispiel
  `QuadMesh` oder `Area2D`. Deshalb jede neue EXE einmal starten. `python tools/engine/build.py windows` baut die Engine (gut
  5 Minuten, `android` ebenso), `tools/slim_engine.py` setzt sie ein. Fehlt sie, nehmen die Builds die offizielle. Auf dem Mac
  bleibt ANGLE drin: Die virtuellen Macs von GitHub zeichnen nur damit, ohne lässt sich der Build dort nicht prüfen.
- **Listen in Ressourcen:** Ein exportiertes `Packed…Array` mit dem Standardwert `[]` ist in der App leer, am PC nicht. Immer
  `PackedInt32Array()` und so weiter schreiben. `python tools/check_export.py` vergleicht alle Ressourcen mit dem Export; vor jeder
  neuen APK laufen lassen.
- **Zufall und Zeit:** In der Spiellogik nur das `_rng` des Kampffelds benutzen, nie `randf()`, die Uhr oder
  `get_instance_id()`, und nur im Takt rechnen, nicht in `_process`. Sonst sind Bot-Läufe nicht mehr vergleichbar.
- **Enums stehen als Zahl in den `.tres`.** Neue Werte hinten anhängen, nie umsortieren. Zahlen aus JSON sind immer `float`.
- **Nach dem Versetzen** einer Figur `reset_physics_interpolation()` aufrufen, sonst gleitet sie quer über das Bild.
- **Geteilte Objekte:** Listen aus dem `SpeciesBook` sind schreibgeschützt (`duplicate()`), Bilder nicht verändern.
- **Laden:** Der erste Zugriff auf das Buch kostet am PC 0,1 s, jeder Bogen einer Generation 10 ms. Beides vor der Runde
  auslösen (`SpeciesBook.sheet(1)`), sonst ruckelt es auf dem Handy mitten im Spiel.
- **Wirkungslos:** Die Typentabelle liefert 0, `DamageRules` macht daraus wegen „mindestens 1“ noch 1 Schaden.
- **Nicht geladene Weltstücke** gelten als frei. `World.is_blocked` ist nur um die Kamera herum verlässlich.
- **Mehrere Finger:** Godots eigene Knöpfe hören nur den ersten, und der hält meist den Stick. Deshalb `TouchButton` benutzen.
- **Versteckte Bildschirme zeichnen nicht:** Ein ausgeblendeter `SubViewportContainer` hält seinen `SubViewport` an. Wer trotzdem
  zeichnen will, setzt danach `render_target_update_mode` auf `UPDATE_ALWAYS` (so macht es `AndroidScreen`).
- **Größe im Test:** Ohne Fenster ist das Bild 64 × 64 groß. Was von `view()` abhängt, gehört im Test in einen eigenen
  `SubViewport` mit `ScreenPlan.FIELD`.
- **`--headless` zeichnet nichts.** Alles Sichtbare mit Bildern prüfen und die Bilder ansehen.
- **Schwierigkeit:** `python tools/measure_rounds.py` lässt Bots spielen, `--try health_doubles=5` probiert einen anderen Wert aus `data/round.tres`.
- **Leistung:** Der Bot meldet die Zeit je Takt, `tests/crowd_speed.gd` die Zeit für eine bestimmte Menge Gegner. `Performance.TIME_PHYSICS_PROCESS` ist kein Wert je Takt.
