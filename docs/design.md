# Spielregeln

Zahlen mit * sind mit Bots eingestellt. Sie stehen in Dateien unter `data/`, nie im Code.

## 1. Kern

1. Man spielt abends im Bett: Alle fünf bis sechs Minuten kommt ein guter Schluss, und nichts geht je verloren.
2. In der Runde wächst der Druck bis knapp über das, was man kann, löst sich am Boss, und genau dort darf man aufhören.
3. Zwischen den Runden zieht Neues, nicht Stärke. Dauerhaft stärker machen nur Orden und Freundschaft, und beide wenig. 1025 Arten und 57 Regionalformen machen es breiter.
4. Der Zufall entscheidet, was kommt, nie, ob etwas kommt. Einzige Ausnahme ist das Shiny.
5. Der Boden entscheidet, wer kommt. Wer eine Art will, läuft dorthin, wo sie lebt.

## 2. Die Regeln im Überblick

| Was | Regel |
|---|---|
| alle 100 Level ein Ei oder die Chance auf Entwicklung | Die Level aller Runden zählen zusammen, auch nach Niederlagen. Alle 100 eine **Marke**: freie Wahl aus allen bezahlten Eiern und Entwicklungshilfen (Stein, Tausch), das angepinnte Ziel zuerst. Ist kein Ei bezahlt, gibt es das nächste geschenkt |
| Eier durch besiegte Gegner, je seltener, desto mehr | Preis = Preisfaktor* / Fangrate (mindestens 25), jede Stufe der Familie zählt |
| nur Stufe 1, die anderen durch Entwicklung in einer Runde | Stufe 1 = niedrigste Form der offenen Generationen. Entwickelt wird beim echten Level in der Runde; ohne Level mit der Entwicklungshilfe, wenn das Pokémon anführt, oder durch Freundschaft nach drei Runden als Anführer. Vorher wird gefragt: Wer ablehnt, bleibt so und wird fünf Level später wieder gefragt |
| nach 200 Leveln die Chance auf ein Shiny-Ei | Jede zweite Marke: 2 %, nach jedem Fehlschlag 1 Punkt mehr. Kein Ei hat mehr als 10 %, außer wenn der ganze Pokédex voll ist. Nur Aussehen, keine Stärke |
| immer mehr und immer stärkere Gegner, die sich entwickeln | Menge, KP und Level steigen mit der Rundenuhr, über die Etappen hinweg. Gegner kommen entwickelt, sobald ihr Level reicht |
| erst 151, dann Generation 2 und so weiter | Eine Generation öffnet, wenn jede Art der vorigen im Besitz ist, auch Legendäre. Regionalformen zählen dafür nicht. Danach wählt man einen ihrer drei Starter, die anderen beiden kommen aus Eiern. Wer schon einen der drei hat, wählt nicht |
| Regionalformen als eigene Pokémon | 57 aus Alola, Galar, Hisui und Paldea (Nr. 1026 bis 1082), zu treffen mit der Generation der Normalform. Wo eine lebt, lebt auch die normale Form, höchstens eine Regionalform je Hauptboden, und nur jeder vierte Boss ist eine. Wird ein normales Pokémon dazu (Pikachu → Alola-Raichu), braucht es ein Andenken aus der Region |
| Arenen mit verschiedenen Tiles, die Tiles entscheiden, wer spawnt, mehrere je Typ | 54 Arenen, drei je Typ. Der Boden am Ort des Erscheinens bestimmt den Typ |
| Welten immer etwas anders | Startzahl, Arena, Jahreszeit oder Wetter, Mischung der Böden, Familien, Boss |
| zwei Bildschirme | oben das Feld, unten alles, was man liest oder antippt |
| ein Bildschirm | nur das Feld, oben links das Pokémon mit Level, KP und EP. Was sonst unten steht, kommt mit Start als Menü über das Spiel, die Karten kommen von selbst |
| Titelbild, Hauptmenü, Startmenü, Statistik, besonders statt Standard | eigene Seiten und Schriften |
| schlichte Texte | sagen, was etwas tut oder ist: „Runde beenden“, nicht „Genug für heute?“. Keine Anrede, keine Sprüche |
| Deutsch und Englisch | umschaltbar in den Einstellungen, auch Namen und Attacken. Am Anfang gilt die Sprache des Geräts |
| Hinweis auf neue Versionen | Das Spiel fragt beim Start einmal bei GitHub nach dem neuesten Release. Ist er neuer, steht das im Hauptmenü und öffnet die Download-Seite. Ohne Antwort passiert nichts, abschaltbar in den Einstellungen |
| Runde unterbrechen | Startmenü oder Rast → „Ins Hauptmenü“ speichert. Es gibt einen Platz: Eine neue Runde löscht die alte, nach Rückfrage |
| Tasten umlegen | nur am PC: jede Aktion bekommt eine andere Taste oder einen anderen Gamepad-Knopf, auch LT und RT. Ist er zur selben Zeit vergeben, tauschen beide. Pfeile, Enter, Esc, F1, Ziffernblock, Stick und Steuerkreuz bleiben immer |
| Geräte abgleichen | der ganze Spielstand in einer Datei. Einstellungen bleiben beim Gerät |
| Sicherung | eine Kopie je Spieltag neben dem Spielstand, die letzten 7 (`save_days.gd`). Zurückholen fragt vorher und hebt den jetzigen Stand auf. „Alles löschen“ löscht auch sie |
| Karten zeigen, was sie ändern | „Neu“, „Verbessert“ mit alter und neuer Stufe, bei vier belegten Plätzen „Ersetzt eine Attacke“, „Sofort“ |
| Attacken passen zum Pokémon | nur, was die Art oder ihre Vorstufe in den Spielen lernen kann (PokéAPI, alle Hauptspiele). Ausnahmen: Ditto und Farbeagle können alles, Karpador außerdem Wasser. Icognito, Gufa, Cosmog und Cosmovum bekommen etwas dazu, 20 weitere behalten einzelne Attacken von Hand (`data/attacks/kept.json`) |
| nichts am Boden ist groß | höchstens 11 Pixel |

## 3. Die Runde

**Ablauf:** Etappe 1 → Boss → Rast → Etappe 2 → … ohne feste Grenze. Eine Etappe sind sechs Wellen zu 40 s, danach der Boss.

- **Rast:** nach jedem Boss. +50 % KP, alles ist gesichert, zwei gleich große Knöpfe: „Heim“ und „Weiter“. „Weiter“
  zeigt drei Arenen, man zieht also nach jedem Boss um. Nach 40 Minuten oder drei Runden am Stück ist „Heim“ vorgewählt.
- **Heim** ist ein voller Erfolg. Wer umfällt, behält Level, Besiegte und Marken, nur die Bosszugabe der laufenden Etappe fehlt.
- **Mehrere Entwicklungen:** Wer mehrere Items bekommen kann, steht im Nest einmal da, mit der Zahl der Items („x2“) und ihren Namen im oberen Bild.
  Danach wählt man, in wen er sich entwickeln soll. Hat er ein Item zur Wahl, stehen auch seine Entwicklungen durch Level und Freundschaft da.
  In der Runde fragt das Spiel, welche es sein soll (`RoundSetup.stages()`): jede, deren Level oder Freundschaft erreicht ist, deren Item im Beutel liegt
  oder die man schon besitzt. Die ersten drei stehen auf einer Seite, „Weitere“ blättert. Ein Item wird nur verbraucht, wenn man seine Entwicklung wählt.
- **Zugabe** für das Nest: +10 / +15 / +25 Level für Boss 1 / 2 / 3 und jeden weiteren.
- **Zweite Luft:** Einmal je Runde fängt sich das Pokémon beim Umfallen mit 40 % KP und stößt alle weg.
- **Gewicht:** Treffer stoßen Gegner zurück · (25 kg / Gewicht)^0,3, von 0,4 (ab etwa 530 kg) bis 1,5 (bis etwa 6,5 kg). Alphas und Bosse haben ihr eigenes.
- **Gewicht bei Attacken:** Fußkick und Strauchler zählen das Gewicht des Gegners (Stärke 20 bis 120 in den Stufen der Spiele: 10, 25, 50, 100, 200 kg), Rammboss und Brandstempel das eigene geteilt durch das des Gegners (40 bis 120 bei 2-, 3-, 4-, 5-fach). Gegen die übliche
  Stärke gerechnet sind das ×0,76 bis ×1,41. Gilt auch gegen Alphas und Bosse, nicht für Fusionen.
- **Pause** nur mit Start, oder wenn die App in den Hintergrund geht. Wer nichts tut, spielt weiter.

`x` = Minuten der Wellenuhr (steht beim Boss still), `n` = Level − 5, `K` = Regisseur.

| Größe | Formel* |
|---|---|
| Gegner je Sekunde | (2 + 0,75·x) · Wellenfaktor (0,75 0,9 1,1 1 1,1 1,35) · Flut 1,32 (28 s) oder Ebbe 0,25 (12 s) |
| Ring | zu Beginn der Wellen 3 und 6: 9 + 2,2·x Gegner |
| zugleich im Bild | höchstens 170, Ringe dürfen darüber |
| wildes Level | 3 + 5·x, je weiterer Generation etwas mehr |
| KP eines Gegners | Basiswertsumme / 33 · 1,15 · 2^(x / 5) · K^0,7 |
| Berührung | (5 % + 0,2 %·x) · K^0,5 der eigenen KP nach Verteidigung und Typ, danach 0,7 s Schutz |
| EP je Gegner | EP-Wert / 45, zwischen 1 und 8 |
| Kosten eines Levels | 3 + n² / 12,5; Start Lv. 5, Grenze Lv. 100. Danach geht es mit 101, 102 … weiter: Jedes Level gibt 1 Punkt auf KP, Angriff, Verteidigung oder Tempo (zufällig, Tempo höchstens 20-mal) und Karten, bis alles voll ist. Diese Level zählen auch für das Nest |
| Boss-KP | rund 1200 / 3000 / 4800, danach weiter wie die Gegner; währenddessen kommen 35 % des Schwarms |

- **Regisseur K** passt sich nach jeder Welle an: unter 10 % KP verloren · 1,10, bis 35 % gleich, bis 70 % · 0,90, darüber
  · 0,80. Grenzen 0,5 bis 2, wird über Runden gemerkt, allererste Runde 0,8. Er wirkt auf Zähigkeit und Berührung und
  nicht auf die Menge, denn mehr Gegner machen es wegen der EP leichter.
- **Ziel der Eichung** (Etappe 1 / 2 / 3 geschafft): geschickter Bot 95 / 60 / 45 %, ungeschickter 90 / 55 / 30 % (bis 1.0.12: 98 / 85 / 65 und 85 / 60 / 30). Gemessen mit 1.1 in Generation 3, je 20 Runden: 95 / 60 / 45 und 95 / 60 / 35. Nach dem Umbau der Attacken, Generation 1 und 3 zusammen: 97 / 76 / 55 (29 Runden) und 97 / 56 / 31 (36 Runden). Mit den echten Attacken von 1.1.4 fiel der ungeschickte auf 27 % in Etappe 2; mit mehr Beeren und etwas schwächeren Gegnern sind es in Generation 3 wieder 92 / 58 (38 Runden).
- **Gegner aus Daten:** Werte, Tempo und Größe kommen aus der echten Art. Flug schwebt über Bäume und Wasser, Geist geht
  durch alles, Wasser schwimmt. Entwicklung ohne Level: wildes Lv. 28, dritte Form 36.
- **Schwarm einer Familie:** In 60 % der Etappen kommt ab Welle 2 bis 4 eine Minute lang nur eine Familie, wenn möglich eine, deren Ei noch fehlt. Sie ist 30 % schwächer.
  Die Meldung nennt, wer auf dem wilden Level wirklich kommt, nicht die erste Stufe.
- **Seltene Funde:** EP-Magnet (0,15 % je Besiegtem), Metronom (0,08 %, alle außer dem Boss stehen 5 s still), Zitterorb (0,08 %,
  räumt alles außer dem Boss aus dem Bild), Mega-Stein, TM (0,02 %).
- **TMs:** Es fällt nur eine, deren Attacke der Anführer lernen kann und noch nicht hat, bessere öfter. Wer sie aufhebt, kann ablehnen. Die neue Attacke
  beginnt immer bei Stufe 1, auf einem freien Platz oder statt einer eigenen, die man selbst wählt. Die Listen kommen aus PokéAPI: alle TMs, VMs und TPs aller Spiele, die Schaden
  machen. Ditto lernt alles, Karpador nur Wasser. Im Pokédex stehen gelernte hinter den übrigen Attacken.
- **Bosse:** eine starke Endform aus den Typen der Arena oder ein Legendäres. Was er am besten kann, folgt aus den Werten:
  Stampfer (zäh), Rammer (schnell), Werfer (Spezial-Angriff), Springer (Psycho, Geist, Flug). Dazu kommen je nach Pokémon zwei
  weitere Angriffe und unter halben KP ein vierter: drei Strahlen, Wellen nach außen, Risse im Boden, Ramme, Wurf oder Stampfer. Jeder Angriff kündigt sich am Boden an,
  mindestens 0,7 s vorher. Die Ansagen sind 10 % kürzer als bis 1.0.12, unter halben KP 20 %.
- **Wütender Boss:** Bei halben KP brüllt er, stößt den Anführer zurück und greift danach in 70 % der Fälle zweimal direkt nacheinander an.
- **Aufladen:** Einmal je Hälfte lädt er 3,2 s lang (wütend 2,9 s) einen Angriff im Umkreis von 130 Pixeln auf, der 1,8-mal so stark ist. 4 % seiner KP als
  Schaden brechen ihn ab, dann ist er 5 s statt 3,2 s erschöpft. Der Balken über ihm zeigt, wie viel noch fehlt.
- **Spuren:** Feuer, Gift, Eis und Elektro hinterlassen 5 s lang etwas am Boden, höchstens zwölf Stellen. Feuer und Gift kosten alle 0,8 s 35 % eines
  Treffers, Funken springen alle 1,6 s zwischen den Stellen, Eis ist nur rutschig.
- Nichts davon in der allerersten Runde.
- **Erscheinen:** Niemand erscheint in Wasser, Lava oder Bäumen, auch Bosse, Team Rocket und der Rivale mit seinem Team nicht. Wer doch dort steht, läuft heraus.
  Pokébälle, TMs und andere Funde liegen immer an Land.
- **Team Rocket und die anderen Teams:** In 35 % der Etappen kommen einmal zwei Rüpel für 45 s. Sie haben drei Pokémon dabei, alle zwei Etappen eins mehr,
  höchstens sechs, auf dem Level des Anführers und mit 6-facher KP. Jedes Team hat seine eigenen Pokémon (`Gang`). Oben steht, wie viele noch übrig sind,
  Pfeile am Rand zeigen auf die außer Sicht. Wer alle besiegt, bekommt einen Pokéball. Ab der dritten Etappe kommt in jedem vierten Fall der Boss
  selbst: allein, mit eigenem Team aus lauter letzten Entwicklungsstufen, 10-facher KP und auch mit einem Pokéball als Lohn.
- **Welches Team kommt:** nur die von Generationen, aus denen man einen Starter hat, jedes gleich oft. Gen 1 Team Rocket (Giovanni), Gen 2 Team Rocket (Apollo),
  Gen 3 Team Magma (Marc) und Team Aqua (Adrian), Gen 4 Team Galaktik (Zyrus), Gen 5 Team Plasma (G-Cis), Gen 6 Team Flare (Flordelis), Gen 7 Team Skull (Bromley),
  Gen 8 Team Yell (Nezz), Gen 9 Team Star (Cosima). In der Tagesrunde kommen für alle dieselben: die aller offenen Generationen.
- **Wege:** Wer läuft oder schwimmt, geht auf dem kürzesten Weg um Hindernisse herum, für beide gibt es ein eigenes `FlowField`. Hinter Bäumen oder in
  einer Bucht ist niemand sicher. Wer auf einer Insel festsitzt, geht geradeaus durch. `tests/way_finding.gd` misst in allen Arenen, wer hängen bleibt.
- **Bosse lassen sich nicht hinhalten:** Will ein Boss angreifen und kommt nicht heran, läuft er 2,6-mal so schnell. Nach 2,5 s nimmt er eine Attacke, die
  bis zum Anführer reicht. Beim allerersten Boss bleibt das Tempo normal.
- **Ansturm:** 49 Familien (`RangedBook.Kind.CHARGER`) zeigen 0,7 s eine Bahn und rennen sie entlang, höchstens 135 Pixel und bis zum nächsten Hindernis. Sie
  zählen zu den fünf Angriffen zugleich, für sie gelten dieselben Regeln wie für den Fernkampf. Ein Treffer kostet eine ganze Berührung.
- **Fernkampf:** Ab Minute 2 greifen 88 Familien aus der Ferne an (`RangedBook`): Schützen halten Abstand und schießen geradeaus, Werfer werfen auf
  den Platz des Anführers, Wolken bleiben 2 s, wo einer besiegt wurde. Höchstens fünf Angriffe zugleich, jeder kündigt sich 0,7 s an und
  kostet die Hälfte einer Berührung. Nicht in der allerersten Runde, nicht beim Boss und nicht in Kämpfen nur gegen Bosse.
- **Mega-Bosse:** ab der dritten Etappe (`RoundMode.MEGA_FROM`) nimmt ein Boss bei halben KP seine Mega-Form an, wenn er eine hat: andere Typen, Werte und Bild, gleiche KP.
  Bei jedem zweiten Boss kommen dort nur solche mit Mega-Form infrage. Bei X und Y entscheiden Welt und Etappe. Orden und Top Vier behalten ihren Boss.
- **Zwei Bosse:** ab der dritten Etappe einer Reise in 60 % der Etappen, jeder mit 60 % der KP und einer gemeinsamen Leiste, auf der
  beide Namen stehen, bis einer fällt. Der zweite hält
  aus, wogegen der erste schwach ist. Legendäre und Arenaleiter kommen allein.
- **Finale** (`StageSetup.is_finale`, Werte in `RoundData` unter „Finale“): Ab der zehnten Etappe einer Reise steht es bei jeder Rast unter den drei Arenen,
  freiwillig und mit jeder Etappe stärker. Keine Wellen, Orte, Alphas und Besucher, nur Mewtu. Bei 60 % KP ruft es Bisaflor und Turtok, bei 25 % nimmt es eine Mega-Form an. Die Leiste zeigt nur
  Mewtu: Fällt es, ist das Finale gewonnen, auch wenn die anderen noch stehen. Der Sieg beendet die Runde, zählt als Etappe, kommt mit Kampfzeit und den stärksten Attacken in die Ruhmeshalle und gibt
  dem Anführer in seiner letzten Form eine Krone im Pokédex. Gefangen wird Mewtu dabei nicht, und es verliert keine KP für andere Runden. Mewtu hat halb so viele KP wie ein Boss dieser Etappe, Bisaflor und Turtok je ein
  Viertel davon. `tests/bot_finale.gd`: Vier Bots, die neun Etappen ohne Schaden überstanden haben, gewinnen 14 von 16 Kämpfen in 2:30 bis 5:30.
- **Fossilien:** In Arenen mit Gestein als erstem oder zweitem Boden lässt 0,07 % der Besiegten eines fallen, höchstens eines je Etappe. Es bezahlt
  das Ei seiner Familie.
- **Schillernde Jagd:** 1 von 12000 Gegnern schillert. Je 400 Besiegte derselben Familie in der Runde kommt die Grundchance noch einmal dazu. Er hat
  10-fache KP und lässt sich nicht abhängen. Ein besiegter hebt die Shiny-Chance des nächsten Eis dieser Familie auf 10 %.
- **Pokébälle:** Sechs je Etappe, 450 bis 1700 Pixel, nie in einem See, um ihren Anfang verteilt, die Plätze legen Welt und Etappe fest (`Treasures`). Ein Ball bietet drei Items
  zur Wahl, nie verfluchte, und man darf ablehnen (`CardHand.offer_find()`). Wer schon alles hat, bekommt EP für ein Level. Kisten gibt es seit 1.1.8 nicht mehr.
- **Besondere Orte:** neun Arten (`PlaceBook`), 3 je Etappe (`Places`), nicht bei Bossrausch und Safari. 700 bis 1700 Pixel vom Anfang, jeder in einem anderen Drittel,
  mindestens 800 Pixel voneinander, keine zwei gleichen, in jeder zweiten Etappe sicher ein Center. Jeder nimmt ein ganzes Kartenstück ein (`ChunkLayout.places`).
  Jeder gibt einmal etwas; wer nichts nimmt, kann wiederkommen. Im Pokémarkt erst eine TM gratis, dann ein Item für Münzen. Ausgaben stehen in `RoundResult.spent`
  und gehen am Ende der Runde vom Geldbeutel ab. In der Tagesrunde kostet nichts Münzen.
- **Karte:** aus (Standard), klein oder groß in der Ecke des Spielfelds (`MiniMap`), auch mit M oder Y. Sie zeigt das Gelände, sobald es einmal geladen war,
  alle Bälle der Etappe und andere seltene Funde. Was weiter weg liegt, steht am Rand.
- **Nacht:** Unter freiem Himmel sind 30 % der Etappen Nacht, sieben Arenen sind immer dunkel. Jeder vierte Gegner ist dann ein Geist.
- **Wetter:** In 40 % der Etappen kommt Wetter dazu. Es macht die Attacken eines Typs 1,3-mal so stark, auch die der Gegner: Regen Wasser, Sonne Feuer,
  Sandsturm Gestein, Hagel Eis. Regen und Sonne gibt es fast überall unter freiem Himmel, Sonne nur am Tag, Sandsturm in Canyon, Steinbruch und Savanne
  und immer in der Wüste, Hagel in Tundra, Gefrorenem See und Gebirgspass. In Höhlen und Häusern gibt es weder Nacht noch Wetter.
- **Rivale:** In jeder dritten Etappe von Reise, Endlos und Tagesrunde kommt er für 50 s. Sein Team ist so groß wie das eigene, dazu ein Pokémon mehr für jeden
  Sieg über ihn, höchstens sechs. Es ist auf dem Level des Anführers, jedes hat 10-fache KP. Sein erstes Pokémon ist ein Starter, der gegen den Anführer stark
  ist. Wer alle besiegt, bekommt einen Pokéball. Jeder fünfte Sieg bezahlt das Ei dieses Starters. Ist er schon da, dann das eines anderen, und fehlt keiner mehr,
  hat das nächste Ei von einem 10 % Shiny-Chance. Die anderen Teams kommen in diesen Etappen nicht.
- **Shiny-Jagd:** Wer eine Familie schon hat, aber nicht schillernd, bezahlt mit weiteren Besiegten das nächste Ei zum selben Preis, so oft, bis ein Shiny schlüpft. Es liegt unter „SHINY“
  im Nest und schillert mit 2 %, nach jedem Fehlschlag 2 Punkte mehr. Unten im Lauf glitzern diese Familien.
- **Schillernde im Lauf:** Wilde haben einen ruhigen goldenen Rand, alle 3 s funkeln kurz ein paar Sterne, bei eigenen nur die Sterne.
- **Alpha-Pokémon:** In 20 % der Etappen (`Alphas`), nicht in der ersten Runde, bei Bossrausch, Safari und Verteidigung. Ein Riese aus einer Familie der Etappe ruht 500 bis
  1500 Pixel vom Anfang mit 6 aus seiner Familie, auf der Karte ein roter Punkt. Ruhende greift niemand von selbst an. Wer näher als 74 Pixel kommt oder trifft, weckt alle.
  Er hat 24-fache KP, 6 Level mehr und 1,8-fache Berührung. Läuft man weit genug weg, gibt er auf und behält seine Wunden. Besiegt lässt er einen Pokéball und viel EP da
  und zählt bei den Münzen wie ein besiegtes Team.
- **Ultrapforte:** Ab Etappe 5 in 8 % der Etappen (`Rift`), mit denselben Ausnahmen wie beim Alpha. Sie bleibt 25 s offen. Dahinter liegt für 60 s eine von sieben Welten (`UltraWorld`):
  eine Arena mit gedrehten Farben (`LightData.hue`), nur Ultrabestien und nach 6 s eine riesige. Die Wellen warten so lange. Danach steht der Anführer wieder an der alten Stelle.
  EP und Funde kommen mit, wer die Riesige besiegt hat, findet dort einen Pokéball. Wer darin speichert, macht vor der Pforte weiter.
  Auch als zufällige legendäre Bosse kommen Ultrabestien erst ab Etappe 5. Wer eine jagt (angepinnt, Spur, verwundet), trifft sie früher.
- **Seltene Gegner:** In 5 % der Etappen kommt einmal ein schillerndes Pokémon mit 25-fachen KP. Es lässt immer einen Pokéball fallen und zählt als
  schillernder Fund.
- **Arenaleiter:** acht je Generation (`GymBook`). In einer Arena ihres Typs warten sie als Boss, sobald vier Arten gefangen sind, die früheste Generation
  zuerst, Legendäre gehen vor. Sie haben 40 % mehr KP. Jeder Orden bringt 1 % Schaden.

### Fähigkeiten und Wesen

- **Fähigkeit:** Jede Familie hat eine feste, die eine ihrer Arten auch in den Spielen haben kann. Die Wirkung ist auf dieses Spiel übertragen. Sie gilt nur, solange
  ein Pokémon der Familie anführt, nicht für Helfer und Gegner.
- **Wesen:** Am Anfang ist jedes Pokémon neutral. Jedes Freundschaftsherz bringt ihm vier weitere der 20 Wesen, mit fünf Herzen hat es alle. Alle, die es hat, sind auf seiner
  Seite jederzeit wählbar, auch neutral. Ein Wesen gibt einem Wert 10 % mehr und einem anderen 10 % weniger.
- Gegner, deren Spezial-Angriff höher ist als ihr Angriff, treffen auf die Spezial-Verteidigung.

### Spielarten und Schwierigkeit

| Spielart | Regel |
|---|---|
| Reise | wie oben. Nur hier gibt es Legendäre, Arenaleiter und die allgemeinen Rekorde |
| Endlos | eine Arena, keine Rast. Jeder besiegte Boss heilt 25 %. Rekordliste nach Zeit |
| Tagesrunde | wie Endlos, immer normal schwer. Das Datum legt Arena, Welt, Bewohner, ersten Boss und Startstärke fest. Beliebig viele Versuche, die längste Zeit des Tages zählt. In der Rekordliste steht jeder Tag einmal |
| Top Vier | Die vier und der Champ einer Generation nacheinander, sobald alle acht Orden von ihr da sind. Wie im Boss-Rausch Start mit Level 30 und je Sieg zwölf Level. 10 % mehr KP als dort, Treffer kosten ein Drittel statt der Hälfte. Schwierigkeit wählbar. Jeder Sieg kommt mit Pokémon, Level, Zeit und Tag in die Ruhmeshalle. Galar hat keine Top Vier, dort warten die Stärksten des Champ-Cups. |
| Boss-Rausch | fünf Bosse. Start auf Level 30, je Boss 12 Level dazu und 60 % Heilung, Treffer halb so stark. Bestzeit zählt nur mit allen fünf. Ein geschickter Bot schafft im Schnitt gut drei |
| Verteidigung | wie Endlos, aber alle laufen zu einem Ei neben dem Anfang (`GuardedEgg`) und kommen von allen Seiten um Ei und Bild. Nur wer näher als 58 Pixel am Anführer ist, geht auf ihn los. Eine Berührung kostet das Ei 7 % dessen, was sie den Anführer kosten würde, höchstens zweimal je Sekunde. Es heilt 12 % je Welle und 40 % je Boss. Der Anführer bleibt im Umkreis von 270 Pixeln. Nach jeder zweiten Welle liegt ein Pokéball in der Nähe. Keine Orte, Alphas, Pforten und Trainer. Ist das Ei kaputt, ist die Runde vorbei. Ein Bot hält etwa 9 Minuten durch |
| Herausforderung | selbst gebaut (`Challenge`): Arena, Boss, Ziel (eine Etappe, nur der Boss, endlos), Schwierigkeit, Typ des Anführers und 7 Regeln (ohne Helfer, ohne Items, keine Heilung, eine Attacke, keine Entwicklung, halbe KP, Gegner 30 % schneller). Der Code hat 12 Zeichen mit 60 Bit, davon 8 zur Prüfung, und legt auch Welt und Bewohner fest. Alle starten gleich: ohne Orden, Herzen, Sterne, Wesen und Regisseur. Je Regel 10 % mehr Level und Münzen, „nur der Boss“ gibt ein Viertel. Legendäre lassen sich hier nicht fangen. Die letzten 12 stehen mit Bestzeit im Menü |
| Safari | kein Schaden, kein Boss, die Wellen beginnen immer wieder von vorn. Halbe Level für das Nest |

Schwierigkeit: normal, schwer, Experte, Meister mit KP der Gegner · 1 / 1,35 / 1,8 / 2,4, Berührung · 1 / 1,25 / 1,5 / 1,8 und Level für das Nest
+0 / 25 / 50 / 100 %. Ein Sieg öffnet die nächste Stufe. Der Regisseur lernt nur aus normalen Reisen.

### Arenen

- Böden im Verhältnis 60 / 25 / 15 (Haupt-, Neben-, Gastboden) in Flecken von etwa 25 Kacheln. Darauf leben 3 / 2 / 1
  Familien, je Runde neu ausgesucht, fehlende zuerst.
- Ein Typ ist Hauptboden, sobald drei Familien der offenen Generationen ihn tragen, sonst nur Nebenboden.
- **Drei Angebote** vor der Runde und in jeder Rast: die Heimat des nächsten Ziels, die Heimat der angehefteten Art, eine
  Überraschung. Vor der Runde darf man auch jede andere Arena wählen.

## 4. Attacken und Karten

- Jede Art benutzt ihre **echten Attacken ab ihrem echten Level**. Vier Plätze, bei einer fünften wählt man, welche dafür geht. Fünf Stufen.
- **Zehn Formen**, aus den Daten abgeleitet, erste passende Regel gewinnt; der Typ gibt Farbe und Effekt:

| Form | Was man sieht | Woran man sie erkennt |
|---|---|---|
| Beben | Ring vom Pokémon nach außen | trifft alle, Klang, Explosion |
| Kette | springt von Gegner zu Gegner | Mehrfachtreffer; Elektro auf Ferne |
| Lache | bleibt liegen und schadet | Fallen, Wickel, Gift auf Ferne |
| Kreisel | umkreist das Pokémon | Walzer, Turbodreher, zufälliges Ziel |
| Ramme | Schatten des Pokémon rast durch die Menge | Berührung mit Vorrang, Rückstoß oder Stärke ab 80 |
| Hieb | schlägt neben dem Pokémon zu | übrige Berührung |
| Fächer | mehrere Geschosse nebeneinander | trifft beide Gegner, Wind |
| Einschlag | fällt auf die dichteste Stelle | Ladezeit, ab Stärke 110, physisch ohne Berührung ab 90 |
| Strahl | durchschlägt eine Linie | speziell ab Stärke 75, Puls |
| Geschoss | fliegt auf den nächsten Gegner | alles Übrige |

  Diese Regeln gelten nur noch, wo nichts anderes steht: Für fast jede Attacke sind Form, Bilder und Symbol von Hand gewählt, siehe
  `tools/move_looks.py` und `MOVES` in `tools/type_effects.py`. Bei manchen Einschlägen fällt das Pokémon selbst auf die Gegner (Fliegen, Bodyslam).
  Nicht im Spiel sind Geduld, Mogelhieb, Multi-Angriff, Quetschgriff, Rasender Stier, Risikotackle, Gigastoß, Hyperbohrer, Hyperzahn, Kraxler, Dreschflegel und Guillotine.

  Absorber heilen einen Teil des Schadens, in jeder Form.
- **Gleiches Maß:** Jede Form macht auf Stufe 1 gegen 40 Gegner gleich viel Schaden je Sekunde. Die Stärke der echten Attacke
  zählt nur zur Hälfte, damit Raupy neben Mewtu spielbar bleibt. Nahe Formen wachsen mit der Menge, ferne kaum: Darin
  unterscheiden sich die Arten.
- **Werte des Pokémon:** 50 + Basiswert / 2, dann wie im Spiel mit dem Level.
- **Typfaktor:** 1,5 / 0,7, doppelt 2,25 / 0,49, wirkungslos 0,35.
- **Karten:** bei jedem zweiten Level bis Lv. 20, danach bei jedem vierten, also etwa 13 in Etappe 1 und 27 bis Etappe 3.
  Drei zur Wahl, verschiedene Sorten: neue Attacke, Aufwertung, Item, Helfer. Unter 40 % KP ist eine Beere dabei (20 % KP, vom Boden 8 %). Vier
  Item-Plätze. Angeboten wird nur, was nützt: Holzkohle nur mit einer Feuer-Attacke, Evolith nur, solange sich das Pokémon
  noch entwickeln kann. Eine fünfte Attacke kommt nur, wenn sie klar besser ist als die schwächste. Welche für sie geht, wählt man selbst, und sie
  beginnt auf Stufe 1, wie bei einer TM.
- **Verschmelzen:** Der Name hängt am Typenpaar, 171 feste Namen in `data/attacks/fusions.json`. Zwei voll ausgebaute Attacken werden auf einer Karte zu einer neuen auf Level 1. Sie hat dort die 1,6-fache Kraft der stärkeren und wächst mit weiteren Karten bis Level 5 auf die 2,8-fache. Sie hat beide Typen (es zählt der
  bessere) und die Zustände beider, und ein Platz wird frei. Die Karte nennt beide. Jede verschmolzene Attacke gibt es pro Runde nur einmal. Alle Typenpaare in `data/attacks/fusion_shows.json` haben eine eigene Animation und Trefferart, passend zum Namen (`src/battlefield/fusions`, Bilder aus `tools/fusion_art.py`), dazu einen eigenen Zusatzeffekt, der zu denen der beiden Attacken kommt, und sind gegen eine Menge so stark wie die anderen (`tests/attack_yardstick.gd -- shows`). Rund um das eigene Pokémon werden sie durchscheinend (`clearing.gdshader`), Bodennetze sind blass und fehlen, wo eine große Figur steht, und Items vergrößern diese Figuren nicht. Verschmolzene verschmelzen nicht noch einmal.
- **Neu ziehen und sperren:** je zweimal pro Runde. Neu ziehen (Taste R oder X) bringt drei andere Karten. Sperren (Taste Q oder Y, dann die Karte wählen)
  nimmt eine Karte für den Rest der Runde heraus, eine andere rückt nach. Die Knöpfe liegen über dem Bild des Pokémon.
- **Zurück und keine Karte:** Bei der Frage, welche Attacke gehen soll, führt „Zurück“ (Knopf, Esc oder B) wieder zu denselben Karten. Derselbe Knopf heißt
  über den Karten „Keine Karte“: Nach einer Rückfrage geht es ohne Karte weiter, die Karten können später wiederkommen.
- **Verfluchte Items:** Toxik-Orb (doppelter Schaden, halbe KP), Eisenkugel (doppelte Verteidigung, 35 % langsamer), Wahlschal (Attacken 60 % öfter,
  40 % weniger Verteidigung), Heiß-Orb (50 % mehr Schaden, 15 % der KP pro Minute weg), Wahlband und Wahlbrille (eine Kategorie 60 % stärker, die andere
  40 % schwächer), Giftschleim (nur für Gift-Pokémon). Nur als Karte, etwas seltener als andere.
- **72 Items** (`data/items/`), davon 6 nur im Pokémarkt (`price`: 120 bis 400 Münzen): sieben für die Werte, 18 für je einen Typ (+20 %), sieben verfluchte, 34 mit eigener Wirkung: Überreste heilen
  langsam (6 % der KP pro Minute und Stufe, bis 1.2.0 4,8 %), Scope-Linse bringt Volltreffer, King-Stein stößt zurück, Seegesang heilt durch Schaden (2 % je Stufe, bis 1.2.0 1,5 %, durch Schaden höchstens 2,5 % der KP pro Sekunde, bis 1.2.0 2 %), 1,5 % der Besiegten lassen eine Beere (10 % KP) fallen, Beulenhelm sticht,
  Flinkklaue lässt eine Attacke sofort wiederkommen, Fokusgurt steht noch einmal auf, Glücks-Ei bringt mehr EP und so weiter.
  Was bei einem Treffer oder von selbst wirkt (Luftballon, Rauchball, Rote Karte, Tsitrubeere), steht in `held_items.gd`. Angeboten wird nur, was gerade nützt:
  Schneeball braucht eine Eis-Attacke, die einfriert, Scharfklaue die Scope-Linse, EP-Teiler einen Helfer, Griffklaue eine Fläche am Boden.
- **Zustände** aus den echten Attacken: Brand und Gift schaden drei Sekunden lang, Frost, Schlaf und Verwirrung halten fest,
  Paralyse bremst, gesenkte Verteidigung macht weich. Wer festsitzt, tut nicht weh. Bosse lassen sich nicht festhalten.
- **Item-Fusion** (`data/items/fused/`, `StatUpgrade.first/second`): Haben beide Items ihre höchste Stufe, kommt eine Karte, die sie verschmilzt
  (`card_weights`, so oft wie die Attacken-Fusion). Das neue Item zählt beide voll und bringt dazu etwas Eigenes, ein Platz wird frei. Seine Teile kommen
  nicht noch einmal. Ein neues Item, das zu einem eigenen passt, trägt „Fusion möglich“ und kommt sechsmal so oft (`partner_weight`): Bei 14 bis 30 Karten sieht man so in 9 bis 44 % der Runden eine Fusion, wer darauf hinspielt in 39 bis 87 % (je 300 simulierte Runden), ohne das nur in 2 bis 7 %. Neue Wirkungen: Schild aus überschüssiger Heilung (bis 30 % der KP),
  Zustände bei Treffern, Besiegen unter 10 % KP (nicht bei Bossen), Explosion Besiegter im Umkreis von 44 Pixeln. Die Explosion löst keine weitere aus.
  Tabelle am Ende dieser Datei.
- **Items:** bis zu fünf verschiedene in einer Runde (bis 1.1.3 vier), ein Mega-Stein kommt dazu.
- **Helfer:** ein Pokémon aus der eigenen Sammlung läuft mit und benutzt eine feste Attacke mit halber Kraft (von Hand gewählt, `data/attacks/helpers.json`; je weiter entwickelt, desto stärker), höchstens zwei,
  jeder fünf Stufen. Wer als Karte kommt, ist in jeder Runde reiner Zufall (bis 1.2.0 die zuletzt Geschlüpften zuerst).

- **EP-Fund:** Etwa jeder 670. besiegte Gegner lässt einen blauen Pin fallen. Er holt alle EP auf dem Feld auf einmal.
- **Zahlen:** Karten sagen vorher und nachher („33 Schaden/s statt 22“), die Attackenfelder und das Startmenü zeigen den Schaden pro
  Sekunde gegen eine Gruppe. Langsame Heilung steht als KP pro Minute da und erscheint als grüne Zahl über dem Pokémon.
- **Formwechsel:** ab Lv. 20, einmal je Runde, nur für fertig entwickelte Pokémon mit einer anderen Form.
  **Mega-Stein und Proto-Stein** sind Funde: Ab Level 20 lässt etwa jeder 1700. besiegte Gegner den passenden Stein fallen, bei X und Y
  entscheidet der Zufall. Ohne aufgehobenen Stein passiert nichts. Mit ihm: 30 s verwandelt mit deren Typen und Werten und 25 % mehr Schaden, dann 60 s Pause, und wieder.
  **Andere Formen** (Zenit-Shaymin, Urform von Giratina, Dialga und Palkia, Rotom, Deoxys und so weiter) kommen als Karte und bleiben bis zum Ende.
  Dabei sind nur Formen mit Laufbildern, zusammen 85. Groudon und Kyogre werden als Boss unter halben KP zur Proto-Form.

## 5. Zwischen den Runden

- **Attacken im Pokédex:** Sichtbar ist nur, was die Art in einer Runde benutzt hat, der Rest ist ein Schatten mit Typ und Level.

- **Freundschaft:** ein Herz nach 1, 3, 6, 10 und 15 Runden als Anführer, jedes bringt 2 % KP. Ab zwei Herzen geht die Freundschafts-Entwicklung.
- **Nest, Eier, Pokédex, Ziele, Statistik:** `src/progress/`.
- **Legendäre** haben kein Ei. Sie stehen als Boss auf einer Arenakarte, Wunden bleiben zwischen den Kämpfen. Das letzte
  einer Generation kommt, wenn nur noch es fehlt. Vorher haben sie eine Aufgabe (`LegendBook`): andere Legendäre besitzen, die aus früheren
  Generationen je eine Runde führen lassen, oder 800 Gegner ihres Typs besiegen. Wer schon einmal Boss war, bleibt erreichbar.
- **Lieblinge:** Ein Herz auf der Seite eines eigenen Pokémon stellt es in jeder Auswahl nach vorn.
- **Einträge:** Zu jeder Art, die man schon getroffen hat, steht der kurze Text aus den Spielen auf ihrer Seite, auf Knopfdruck hört man den Ruf (`DexText`).
- **Spitznamen:** bis zu zehn Zeichen, gehen bei der Entwicklung mit.
- **Verlauf:** Das Ergebnis zeigt den Schaden pro Sekunde als Kurve und die Attackenkarte, nach der er am meisten stieg.
- **Hauptmenü:** oben das nächste Ziel als Satz mit Bild, daneben „Los“, das genau diese Runde startet. Dazu Arenen,
  Pokémon, Pokédex, Nest, Statistik, Einstellungen.
- **Statistik:** nächstes Ziel, Sammlung, je Pokémon, Rekorde, Summen. Nicht gezeigt werden Niederlagen, Siegquote,
  Durchschnitte und Tage am Stück.
- **Gespeichert** wird auf dem Gerät, ohne Netz und ohne Konto, alle zehn Sekunden auch in der Runde.

### Professor, Jahr und Jahreszeiten

- **Professor:** jeden Montag drei Aufträge (`research.gd`): verschiedene Pokémon eines Typs, viele eines Typs oder drei Runden mit einem Typ, dazu
  Arenen, Bosse oder ein Level. Jeder bringt 40 Level für das Nest. Nur Typen mit mindestens 8 Pokémon, die es schon gibt.
- **Glückslos:** einmal am Tag (`lottery.gd`). Jedes Pokémon hat drei Nummern und erhöht so jede Chance, die Seite zeigt sie an. Die Nummern kommen aus der Glückszahl des Spielstands, ein Neustart ändert also nichts. Ein neues Los
  gibt es nur an einem späteren Tag. Das Item für die nächste Runde ist nie verflucht, nie nur für einen Typ und keine Beere zum Heilen, die am
  Anfang verpuffen würde. In der Tagesrunde gilt es nicht, weil sie für alle gleich ist.
- **Münzen:** am Ende jeder Runde (`purse.gd`, `GrowthRules.coins_of()`): 1 je Level, 25 je Boss, 50 je neuem Orden, 40 je besiegtem Team. Spielart
  und Schwierigkeit ändern sie wie die Level für das Nest. Bezahlt wird mit `Profile.pay()`. Ausgegeben werden sie beim Trainer. Nie für echtes Geld.
- **Meisterschaft:** drei Aufgaben je Art (`mastery.gd`), aus der Nummer berechnet und für alle gleich: ein Boss ohne Treffer, eine für Geduld, eine für
  Können. Gezählt wird je Stufe (`deeds.gd`). Wer alle hat, bekommt einen goldenen Rahmen im Pokédex.
- **Trainer:** Die erste von 30 einfachen Figuren ist kostenlos, jede weitere kostet 500 Münzen, Team Rocket 1.500. Figuren mit Namen (Brix, Troy …)
  kosten 10.000 bis 25.000, auch als erste. Dazu 37 Frisuren (6 kostenlos), Farben und 87 Sachen für
  Kopf, Gesicht, Hals, Rücken und Hand für 100 bis 3.000. Bezahlt wird jedes nur einmal, danach wechselt man kostenlos (`trainer_book.gd`,
  Auswahl und Käufe in `trainer_look.gd`, Kauf über `Profile.dress()`). `trainer_picture.gd` setzt das Bild aus der Figur und den Sachen zusammen, gezeichnet
  von `tools/draw_trainer.py`. Eine Frisur ist der Kopf einer anderen Figur (`trainer_hair.py`). Zu sehen im Hauptmenü, am Lagerfeuer und am Nest.
- **Rang einer Attacke:** folgt aus ihrem Schaden in allen Runden (`move_mastery.gd`): Bronze 1, Silber 5, Gold 10 Millionen. Silber bringt eine zweite Farbe
  (`types_second.png`, gemacht von `tools/second_colours.py`), Gold wahlweise 5 % Größe oder 5 % kürzere Pause. Eine Fusion zählt je zur Hälfte für beide
  Attacken und hat von jedem Bonus die Hälfte. Beides gilt nur für den Anführer.
- **Prestige:** goldener Rahmen und Level 100 gegen einen Stern (`prestige.gd`), höchstens 100, je 1 % KP und Angriff. Danach zählen Aufgaben, Runden und Level neu,
  und die Ziele wachsen bis zum 4. Stern (`Mastery.goal()`). Der Stern gehört der Art, mit der die Runde beginnt. Ab 10 Sternen funkelt sie golden.
- **Titel:** 74 für Leistungen und einer je Typ für 20 gefangene Pokémon (`title_book.gd`). Sie folgen aus den Zahlen des Spielstands, gespeichert wird nur der gewählte.
- **Beutel:** alles, was noch nicht benutzt ist: Steine, Andenken und andere Entwicklungsitems, dazu Items aus dem Glückslos (`bag_page.gd`). Mega-Steine gelten
  nur für die Runde, in der sie gefunden wurden, und liegen deshalb nicht darin.
- **Seite „Mehr“:** alles, was man für die nächste Runde nicht braucht. Der Eintrag leuchtet, solange ein Los bereit ist.
- **Trainer-ID:** sieben Ziffern aus der Glückszahl, in der Statistik. Sie sagt nichts über die Person.
- **Jahresrückblick:** im Dezember für dieses, im Januar für das letzte Jahr. Alte Spielstände, deren Pokémon alle aus einem Jahr stammen, zählen ganz dafür.
- **Jahreszeiten:** nur in Arenen unter freiem Himmel, nur Farben und Luft. Vom 25. bis 31. Oktober sind überall 20 % mehr Geister dabei.
  Das Datum gehört zur Runde, eine fortgesetzte Runde sieht also gleich aus.

## 6. Unterer Bildschirm in der Runde

Dort steht nur, was mindestens zehn Sekunden wahr bleibt: Pokémon mit KP und EP, Attacken und Items, die Familien auf dem
Boden unter den Füßen mit ihrem Stand bis zum Ei, der Boss mit der Zeit bis zu ihm, das Nest. In der Mitte der Stick.

Wer mit einem echten Stick oder Tasten läuft, sieht statt des Touch-Sticks alle Attacken mit Stufe, Schaden/s und ihrem Anteil am
Schaden der Runde. Sobald ein Finger die Fläche berührt, ist der Stick wieder da. Auf sehr schmalen Bildschirmen bleibt er immer.

## 7. Wer kennt wen

```
Main ─┬─ Menüs (src/menu)      ── liest und bedient ──> Profile (src/progress)
      ├─ Battlefield           <── RoundSetup, StageSetup ── Profile
      │                        ── RoundResult ──> Profile.finish_round / checkpoint
      ├─ ControlPanel          <── Signale ── Battlefield
      └─ Jukebox (src/sound)   <── Signale ── beide
```

`Battlefield` kennt `Profile` nicht, `Profile` keine Szene. `RoundSetup` und `RoundResult` sind die einzigen Übergaben.

## Rezepte der Item-Fusion

| Neu | Aus | Dazu |
|---|---|---|
| Sanftglocke | Überreste + Seegesang | Heilung über volle KP wird zum Schild, bis 30 % der KP. |
| Scharfzahn | King-Stein + Scope-Linse | Treffer verwirren zu 6 %. |
| Heißbrocken | Heiß-Orb + Holzkohle | Treffer verbrennen zu 15 %. Kostet keine KP mehr. |
| Klettdorn | Toxik-Orb + Giftstich | Treffer vergiften zu 15 %. Nur noch -25 % KP. |
| Eisbrocken | Ewiges Eis + Schneeball | Treffer frieren zu 5 % ein. |
| Akku | Kugelblitz + Flinkklaue | Treffer lähmen zu 10 %. |
| Lucky Punch | Wahlband + Muskelband | Besiegt Gegner unter 10 % KP sofort. Spezielles ohne Abzug. |
| Schutzbrille | Wahlbrille + Schlauglas | +15 % Attackengröße. Physisches ohne Abzug. |
| Leichtstein | Wahlschal + Carbon | 8 % ausweichen. Verteidigung ohne Abzug. |
| Machoschiene | Eisenkugel + Plateauschuhe | -20 % Schaden durch Geschosse. Tempo ohne Abzug. |
| Allzweckschirm | Luftballon + Blendpuder | Blockt alle 15 s einen Treffer. |
| Fokusband | Fokusgurt + Tsitrubeere | Noch eine Wiederbelebung bei 0 KP. |
| Ovalpin | Glücks-Ei + Magnet | +20 % EP. |
| Adamant-Orb | Leben-Orb + Expertengurt | +15 % Angriff. KP ohne Abzug. |
| Silph Scope | Zoomlinse + Großlinse | +25 % Schaden gegen Bosse. |
| Neutralschmuck | Seelentau + Schwächenschutz | +20 % Angriff. |
| Fluchtknopf | Rauchball + Rote Karte | Beide wirken doppelt so oft. |
| Düsterumhang | Bannsticker + Lydzibeere | Besiegte explodieren mit 25 % des Schadens. |
| Schutzpolster | Beulenhelm + Offensivweste | Berührende nehmen doppelt Schaden. +15 % Verteidigung. |
| Glattbrocken | Griffklaue + Pudersand | +20 % Attackengröße. |
| Vitalkraut | Großwurzel + Wundersaat | Heilt 3 % des Schadens. |
| Nassbrocken | Zauberwasser + Prunusbeere | Heilt 12 % der KP pro Minute. |
