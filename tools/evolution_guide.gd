extends SceneTree
## Writes docs/evolutions.md and docs/evolutions.de.md: what every Pokémon needs to evolve, with the names and rules of the game.
##   godot --headless --path . --script res://tools/evolution_guide.gd

const _INTRO_DE: String = """# Pokémon entwickeln

[English](evolutions.md)

Hier steht für jedes Pokémon, was es für die Entwicklung braucht. Mit der Suche (Strg+F) findest du deins am schnellsten. Wer nicht in
der Liste steht, entwickelt sich nicht.

## So geht es

1. Das Pokémon muss dir gehören und die Runde **anführen**. Helfer entwickeln sich nicht.
2. Sobald die Bedingung erfüllt ist, fragt das Spiel nach. Wer ablehnt, wird %d Level später wieder gefragt.
3. Die neue Form gehört dir danach dauerhaft, die alte behältst du.

Das Level zählt immer in der laufenden Runde.

| In der Liste steht | Das heißt |
|---|---|
| ab Level 16 | In der Runde Level 16 erreichen. |
| Freundschaft | Das Pokémon muss vorher %d Runden angeführt haben. In der nächsten Runde entwickelt es sich ab Level %d. |
| ein Gegenstand, zum Beispiel Donnerstein | Der Gegenstand kommt als Karte aus dem Nest und gilt nur für dieses eine Pokémon. Damit entwickelt es sich ab Level %d. |
| ein Andenken | Wie ein Gegenstand, führt aber zur Regionalform. Ohne Andenken entsteht immer die normale Form. |

**Gegenstände bekommen:** Alle %d Level, die du in Runden sammelst, gibt es im Nest eine Marke mit bis zu drei Karten. Öffne im Pokédex das
Pokémon, das du haben willst, und wähle „Als Ziel“. Ist der Gegenstand dafür schon möglich, liegt er sicher unter den Karten. Dafür
muss dir die Vorstufe gehören. Verbraucht wird er erst bei der Entwicklung.

**Tausch** gibt es nicht. Pokémon, die in den Spielen getauscht werden, brauchen die Verbindungsschnur oder den Gegenstand, den sie dort tragen.

**Sonderbonbon:** Fehlen dir keine Eier und keine Gegenstände mehr, gibt es im Nest auch Sonderbonbons. Damit entwickelt sich ein Pokémon
spätestens ab Level 16, auch wenn in der Liste ein höheres Level steht.

**King-Stein und Metallmantel** gibt es auch als Karte in der Runde. Die machen nur stärker. Für die Entwicklung zählen die aus dem Nest.

**Mehrere Möglichkeiten**, wie bei Evoli: Ein Gegenstand aus dem Nest entscheidet. Ohne Gegenstand nimmt das Spiel zuerst eine Form, die dir
noch fehlt.

**Spätere Generationen:** Steht „ab Gen. 2“ dabei, muss diese Generation offen sein. Dafür brauchst du alle Pokémon der Generationen davor,
Regionalformen zählen nicht mit.
"""
const _INTRO_EN: String = """# Evolving Pokémon

[Deutsch](evolutions.de.md)

This lists what every Pokémon needs to evolve. Use the search of your browser (Ctrl+F) to find yours. A Pokémon that is not in the list
does not evolve.

## How it works

1. You have to own the Pokémon, and it has to **lead** the run. Helpers do not evolve.
2. Once the condition is met, the game asks. If you say no, it asks again %d levels later.
3. You keep the new form for good, and the old one as well.

The level is always the one in the current run.

| The list says | This means |
|---|---|
| from level 16 | Reach level 16 in the run. |
| friendship | The Pokémon must have led %d runs before. In the next run it evolves from level %d. |
| an item, for example Thunder Stone | The item comes as a card from the nest and works only for this one Pokémon. With it, the Pokémon evolves from level %d. |
| a souvenir | Works like an item, but leads to the regional form. Without the souvenir you always get the usual form. |

**Getting items:** For every %d levels you gain in runs, the nest gives you a mark with up to three cards. Open the Pokémon you want in the
Pokédex and choose "Set as goal". If its item is available, it is sure to be among the cards. You have to own the stage before it.
The item is only used up when the Pokémon evolves.

**Trading** does not exist. Pokémon that are traded in the games need the Linking Cord, or the item they hold there.

**Rare Candy:** Once no eggs and items are missing any more, the nest also offers Rare Candies. With one, a Pokémon evolves at level 16 at the
latest, even if the list says a higher level.

**King's Rock and Metal Coat** also exist as cards in a run. Those only make you stronger. For evolving, only the ones from the nest count.

**More than one way**, as with Eevee: an item from the nest decides. Without an item, the game first picks a form that you do not have yet.

**Later generations:** Where it says "from gen. 2", that generation has to be open. For that you need all Pokémon of the generations before
it. Regional forms do not count.
"""


func _initialize() -> void:
	for english: bool in [false, true]:
		Say.is_english = english
		var file: FileAccess = FileAccess.open("res://docs/evolutions%s.md" % ("" if english else ".de"), FileAccess.WRITE)
		file.store_string(_guide(english))
	quit()


func _guide(english: bool) -> String:
	var rules: GrowthRules = GrowthRules.values()
	var data: RoundData = load("res://data/round.tres")
	var lines: PackedStringArray = [(_INTRO_EN if english else _INTRO_DE) % [data.ask_again, rules.heart_rounds[rules.hearts_to_evolve - 1], rules.thing_level, rules.thing_level, rules.mark_levels]]
	for generation: int in range(1, SpeciesBook.REGIONAL + 1):
		var title: String = "Generation %d" % generation
		if generation == SpeciesBook.REGIONAL:
			title = "Regional forms" if english else "Regionalformen"
		lines.append("## %s\n" % title)
		lines.append("| Pokémon | becomes | needs |" if english else "| Pokémon | wird zu | braucht |")
		lines.append("|---|---|---|")
		for record: SpeciesRecord in SpeciesBook.of_generation(generation):
			for evolution: EvolutionRecord in record.evolutions:
				lines.append("| %s | %s | %s |" % [record.title, SpeciesBook.record(evolution.into).title, _needs(record, evolution, english)])
		lines.append("")
	lines.append(_other_forms(data, english))
	return "\n".join(lines)


func _needs(record: SpeciesRecord, evolution: EvolutionRecord, english: bool) -> String:
	var text: String = EvolutionThing.new(record.number, evolution.into).title()
	if evolution.level > 0 and not evolution.regional:
		text = ("from level %d" if english else "ab Level %d") % evolution.level
	elif evolution.kind == EvolutionRecord.Kind.FRIENDSHIP:
		text = "friendship" if english else "Freundschaft"
	var since: int = SpeciesBook.since(evolution.into)
	if since > SpeciesBook.since(record.number):
		text += (", from gen. %d" if english else ", ab Gen. %d") % since
	return text


## Mega Evolutions and the like, which only last for a while.
func _other_forms(data: RoundData, english: bool) -> String:
	var lines: PackedStringArray = ["## Mega Evolution and Primal Reversion\n" if english else "## Mega-Entwicklung und Protomorphose\n"]
	var words: Array = [data.form_level, roundi(1.0 / data.stone_chance / 100.0) * 100, roundi(data.mega_time), roundi(data.mega_pause)]
	if english:
		lines.append("These only last for a while and only within a run. The Pokémon has to lead, be fully evolved and have reached level %d. From then on\nabout one in %d defeated enemies drops the right stone. Once you have picked it up, the Pokémon changes for %d seconds, then there is\na break of %d seconds, and so on until the run ends. If there are two stones, chance decides which one drops.\n" % words)
	else:
		lines.append("Sie gelten nur für eine Weile und nur in der laufenden Runde. Das Pokémon muss anführen, fertig entwickelt sein und Level %d erreicht\nhaben. Ab dann lässt etwa jeder %d. besiegte Gegner den passenden Stein fallen. Wenn du ihn aufhebst, verwandelt sich das Pokémon für\n%d Sekunden, dann sind %d Sekunden Pause, und so weiter bis zum Ende der Runde. Gibt es zwei Steine, entscheidet der Zufall.\n" % words)
	lines.append("| Pokémon | becomes | stone |" if english else "| Pokémon | wird zu | Stein |")
	lines.append("|---|---|---|")
	for form: SpeciesForm in SpeciesForm.all():
		if not form.lasting:
			lines.append("| %s | %s | %s |" % [SpeciesBook.record(form.number).title, form.title, form.stone.title])
	lines.append("\n## %s\n" % ("Other forms" if english else "Andere Formen"))
	lines.append(("From level %d, these Pokémon can get a card for another form when they lead. It lasts until the end of the run.\n" if english else "Ab Level %d können diese Pokémon als Anführer eine Karte für eine andere Form bekommen. Sie hält bis zum Ende der Runde.\n") % data.form_level)
	lines.append("| Pokémon | form |" if english else "| Pokémon | Form |")
	lines.append("|---|---|")
	for form: SpeciesForm in SpeciesForm.all():
		if form.lasting:
			lines.append("| %s | %s |" % [SpeciesBook.record(form.number).title, form.title])
	return "\n".join(lines) + "\n"
