extends SceneTree
## Writes the guide, docs/evolutions.md and docs/evolutions.de.md: what every Pokémon needs to evolve, how the next generation opens and
## who attacks from afar, with the names and rules of the game.
##   godot --headless --path . --script res://tools/evolution_guide.gd

const _INTRO_DE: String = """# Pokémon Swarm: Anleitung

[English](evolutions.md)

## Pokémon entwickeln

1. Such dein Pokémon in der Liste und sieh nach, was es braucht. Steht es nicht darin, entwickelt es sich nicht.
2. Starte eine Runde mit ihm als **Anführer**. Helfer entwickeln sich nicht.
3. Erfülle die Bedingung. Das Spiel fragt dann, ob es sich entwickeln soll. Lehnst du ab, fragt es %d Level später wieder.

Du behältst beide Formen. Es zählt das Level in der laufenden Runde.

| In der Liste steht | Was du tun musst |
|---|---|
| ab Level 16 | In der Runde Level 16 erreichen. |
| Freundschaft | %d Runden mit ihm als Anführer spielen. In der nächsten Runde entwickelt es sich ab Level %d. |
| ein Gegenstand, z. B. Donnerstein | Den Gegenstand für dieses Pokémon aus dem Nest holen. Dann entwickelt es sich ab Level %d. |
| ein Andenken | Wie ein Gegenstand. Führt zur Regionalform, ohne Andenken entsteht die normale. |
| ab Gen. 2 | Diese Generation muss offen sein. |

## Gegenstände bekommen

1. Sorge dafür, dass dir die Vorstufe gehört.
2. Öffne im Pokédex das Pokémon, das du haben willst, und wähle „Als Ziel“.
3. Sammle %d Level in Runden. Dafür gibt es im Nest eine Marke.
4. Löse die Marke ein und nimm den Gegenstand.

| Sonderfall | Regel |
|---|---|
| Tausch | Gibt es nicht. Du brauchst die Verbindungsschnur oder den Gegenstand, den das Pokémon beim Tausch trägt. |
| Mehrere Entwicklungen, z. B. Evoli | Du wählst in der Runde. Zur Wahl steht alles, wofür du die Bedingung erfüllst. Was du schon besitzt, geht auch ohne neuen Gegenstand. |
| King-Stein, Metallmantel | Nur die aus dem Nest zählen. Die Karten in der Runde machen nur stärker. |
| Sonderbonbon | Kommt im Nest, wenn keine Eier und Gegenstände mehr fehlen. Damit reicht Level 16. |
"""
const _INTRO_EN: String = """# Pokémon Swarm: Guide

[Deutsch](evolutions.de.md)

## Evolving Pokémon

1. Find your Pokémon in the list and see what it needs. If it is not there, it does not evolve.
2. Start a run with it as the **leader**. Helpers do not evolve.
3. Meet the condition. The game then asks whether it should evolve. If you say no, it asks again %d levels later.

You keep both forms. The level that counts is the one in the current run.

| The list says | What you have to do |
|---|---|
| from level 16 | Reach level 16 during a run. |
| friendship | Play %d runs with it as the leader. In the next run it evolves from level %d. |
| an item, such as Thunder Stone | Get the item for this Pokémon from the nest. It then evolves from level %d. |
| a souvenir | Like an item. It leads to the regional form, without it you get the usual one. |
| from gen. 2 | That generation has to be open. |

## Getting items

1. Make sure you own the stage before it.
2. Open the Pokémon you want in the Pokédex and choose "Set as goal".
3. Gain %d levels in runs. That gives you a mark in the nest.
4. Use the mark and take the item.

| Special case | Rule |
|---|---|
| Trading | Does not exist. You need the Linking Cord, or the item the Pokémon holds when it is traded. |
| Several evolutions, such as Eevee | You choose during the run, from all whose condition you meet. What you already own works without a new item. |
| King's Rock, Metal Coat | Only those from the nest count. The cards in a run just make you stronger. |
| Rare Candy | Appears in the nest when no eggs and items are missing. With it, level 16 is enough. |
"""


const _NEXT_DE: String = """## Die nächste Generation freischalten

Du brauchst **alle Pokémon der offenen Generationen**, auch die Legendären. Für Generation 2 sind das alle 151 aus Generation 1.
Regionalformen und Shinys zählen nicht dazu. Wie viele du hast, steht im Hauptmenü beim Pokédex.

1. **Eier ausbrüten:** Besiege genug Gegner einer Familie und löse dann im Nest eine Marke für ihr Ei ein.
2. **Entwickeln:** Die weiteren Stufen bekommst du durch Entwicklung in einer Runde.
3. **Legendäre besiegen:** Sie haben kein Ei. Wie du sie bekommst, steht unter „Legendäre bekommen“.
4. **Starter wählen:** Ist die neue Generation offen, nimmst du einen ihrer drei Starter. Hast du schon einen, entfällt das.

**Tipp:** Öffne ein fehlendes Pokémon im Pokédex. Dort steht, was noch fehlt. „Als Ziel“ schlägt dir passende Runden vor.

## Legendäre bekommen

1. Spiele die Spielart „Reise“. Nur dort erscheinen sie als Boss, in Arenen ihres Typs.
2. Gewinne %d Kämpfe gegen dasselbe Legendäre, bei den stärksten %d. Dein Schaden bleibt zwischen den Kämpfen erhalten.

Normalerweise erscheint ein Legendäres, sobald du %d Gegner seines ersten Typs besiegt hast. Das letzte einer Generation kommt erst, wenn du alle
anderen hast. In Generation 1 ist das Mew. Diese hier haben eigene Bedingungen:

| Legendäres | erscheint, wenn |
|---|---|
"""
const _NEXT_EN: String = """## Unlocking the next generation

You need **every Pokémon of the open generations**, including the legendary ones. For generation 2 that means all 151 of generation 1.
Regional forms and shiny Pokémon do not count. The main menu shows at the Pokédex how many you have.

1. **Hatch eggs:** Defeat enough enemies of a family, then use a mark in the nest for its egg.
2. **Evolve:** You get the later stages by evolving during a run.
3. **Defeat legendary Pokémon:** They have no egg. See "Getting legendary Pokémon".
4. **Choose a starter:** When the new generation is open, you take one of its three starters. If you already have one, this is skipped.

**Tip:** Open a missing Pokémon in the Pokédex. Its page says what is still needed. "Set as goal" suggests runs that fit.

## Getting legendary Pokémon

1. Play the mode "Journey". Only there they appear as bosses, in arenas of their type.
2. Win %d fights against the same one, or %d for the strongest. The damage you have done stays between the fights.

Usually a legendary Pokémon appears once you have defeated %d enemies of its first type. The last one of a generation only comes when you have
all others. In generation 1 that is Mew. These have their own conditions:

| Legendary Pokémon | appears when |
|---|---|
"""

const _RANGED_DE: String = """
## Pokémon, die schießen, werfen und stürmen

| Art | Was sie tun | Was hilft |
|---|---|---|
| Schützen | Halten Abstand und schießen geradeaus. | Zur Seite gehen. Der Schuss lenkt nicht nach. |
| Werfer | Werfen auf die Stelle, an der du stehst. | Den Kreis am Boden verlassen. |
| Wolken | Hinterlassen beim Besiegen eine Wolke, die etwa %d Sekunden bleibt. | Nicht hineinlaufen. |
| Stürmer | Zeigen eine Bahn und rennen sie entlang. | Zur Seite gehen. Sie ändern die Richtung nicht. |

- Diese Angriffe gibt es ab Minute %d. In deiner ersten Runde und während eines Bosskampfs kommen sie nicht vor.
- Höchstens %d Angriffe laufen gleichzeitig. Jeder wird vorher angezeigt.
- Ein Treffer macht etwa halb so viel Schaden wie eine Berührung. Stürmer machen so viel Schaden wie eine Berührung.

Diese Familien gehören dazu, mit allen Entwicklungen:

| Generation | Schützen | Werfer | Wolken | Stürmer |
|---|---|---|---|---|
"""
const _RANGED_EN: String = """
## Pokémon that shoot, throw and charge

| Kind | What they do | What helps |
|---|---|---|
| Shooters | Keep their distance and shoot straight ahead. | Step aside. The shot does not follow you. |
| Throwers | Throw at the spot where you are standing. | Leave the circle on the ground. |
| Clouds | Leave a cloud when defeated. It stays for about %d seconds. | Do not walk into it. |
| Chargers | Show a lane and run along it. | Step aside. They do not turn. |

- These attacks start at minute %d. They do not happen in your first run or during a boss fight.
- At most %d attacks happen at the same time. Each one is shown beforehand.
- A hit does about half as much damage as a touch. Chargers do as much damage as a touch.

These are the families, with all their evolutions:

| Generation | Shooters | Throwers | Clouds | Chargers |
|---|---|---|---|---|
"""

const _FUSION_DE: String = """
## Attacken verschmelzen

1. Bring zwei deiner Attacken auf Stufe %d. Nimm dafür die Karten, die sie verbessern.
2. Bei den nächsten Karten kann jetzt „Verschmelzen“ dabei sein. Kommt es nicht, zieh neu oder warte auf das nächste Mal.
3. Nimm die Karte. Aus den beiden Attacken wird eine.

| Was | Regel |
|---|---|
| Kraft | Im Vergleich zur stärkeren der beiden: %s. |
| Muster | Jede Fusion hat ein eigenes. Auf der Karte steht, aus welchen Attacken sie wird. |
| Typen | Sie hat beide. Bei jedem Gegner zählt der bessere. |
| Zustände | Sie behält die von beiden, zum Beispiel Brand und Paralyse. |
| Plätze | Ein Platz wird frei. Dort kannst du eine neue Attacke lernen. |
| Noch einmal verschmelzen | Geht nicht. Du kannst aber zwei andere Attacken verschmelzen, wenn daraus eine andere Fusion wird. |
| Dauer | Gilt nur für die laufende Runde. |

**Beispiel:** Eine Feuer- und eine Elektro-Attacke werden zu „%s“. Der Name hängt nur von den beiden Typen ab, nicht von den Attacken.

![Karten zum Verschmelzen](guide/de/fusion.png)

## Alle Verschmelzungen

| Attacke | Typen |
|---|---|
"""
const _FUSION_EN: String = """
## Fusing attacks

1. Bring two of your attacks to level %d by taking the cards that improve them.
2. From now on "Fuse" can be among your cards. If it is not, draw again or wait for the next cards.
3. Take the card. The two attacks become one.

| What | Rule |
|---|---|
| Power | Compared with the stronger of the two: %s. |
| Pattern | Every fusion has its own. The card says which attacks it is made of. |
| Types | It has both. Against each enemy the better one counts. |
| Status effects | It keeps those of both, such as burn and paralysis. |
| Places | One place becomes free. You can learn a new attack there. |
| Fusing again | Not possible. You can still fuse two other attacks if they become a different fusion. |
| Duration | Only lasts for the current run. |

**Example:** A Fire and an Electric attack become "%s". The name only depends on the two types, not on the attacks.

![Cards for fusing](guide/en/fusion.png)

## All fusions

| Attack | Types |
|---|---|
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
	var lines: PackedStringArray = [(_INTRO_EN if english else _INTRO_DE) % [data.ask_again, rules.heart_rounds[rules.hearts_to_evolve - 1], rules.thing_level, rules.thing_level, rules.mark_levels], _next_generation(rules, english) + _ranged(data, english) + _fusions(english)]
	for generation: int in range(1, SpeciesBook.REGIONAL + 1):
		var title: String = ("Evolutions: generation %d" if english else "Entwicklungen: Generation %d") % generation
		if generation == SpeciesBook.REGIONAL:
			title = "Evolutions: regional forms" if english else "Entwicklungen: Regionalformen"
		lines.append("## %s\n" % title)
		lines.append("| Pokémon | becomes | needs |" if english else "| Pokémon | wird zu | braucht |")
		lines.append("|---|---|---|")
		for record: SpeciesRecord in SpeciesBook.of_generation(generation):
			for evolution: EvolutionRecord in record.evolutions:
				lines.append("| %s | %s | %s |" % [record.title, SpeciesBook.record(evolution.into).title, _needs(record, evolution, english)])
		lines.append("")
	lines.append(_other_forms(data, english))
	return "\n".join(lines)


## Every pair of types and what its attack is called.
func _fusions(english: bool) -> String:
	var rules: AttackRules = AttackBook.rules()
	var factor: String = ("%.1f times on level 1, %.1f times on level %d" if english else "%.1f-mal auf Stufe 1, %.1f-mal auf Stufe %d") % [rules.fused[0], rules.fused[-1], rules.fused.size()]
	if not english:
		factor = factor.replace("1.", "1,").replace("2.", "2,")
	var text: String = (_FUSION_EN if english else _FUSION_DE) % [AttackBook.for_move(SpeciesBook.move("ember")).levels.size(), factor, FusionBook.title(PokeType.Kind.FIRE, PokeType.Kind.ELECTRIC)]
	for first: PokeType.Kind in PokeType.Kind.values() as Array[PokeType.Kind]:
		for second: PokeType.Kind in PokeType.Kind.values() as Array[PokeType.Kind]:
			if second >= first:
				text += "| %s | %s + %s |\n" % [FusionBook.title(first, second), PokeType.title(first), PokeType.title(second)]
	return text


func _ranged(data: RoundData, english: bool) -> String:
	var text: String = (_RANGED_EN if english else _RANGED_DE) % [roundi(data.cloud_time), roundi(data.ranged_from), data.ranged_most]
	for generation: int in range(1, SpeciesBook.GENERATIONS + 1):
		var cells: PackedStringArray = [str(generation)]
		for kind: RangedBook.Kind in [RangedBook.Kind.SHOOTER, RangedBook.Kind.THROWER, RangedBook.Kind.CLOUD, RangedBook.Kind.CHARGER] as Array[RangedBook.Kind]:
			var names: PackedStringArray = []
			for number: int in RangedBook.families(kind):
				if SpeciesBook.generation_of(number) == generation:
					names.append(SpeciesBook.record(number).title)
			cells.append(", ".join(names))
		text += "| %s |\n" % " | ".join(cells)
	return text


## What the table says is what LegendBook asks for: owning those of the same generation, a run led by those of an earlier one.
func _next_generation(rules: GrowthRules, english: bool) -> String:
	var text: String = (_NEXT_EN if english else _NEXT_DE) % [rules.legend_fights, rules.strong_legend_fights, rules.legend_call]
	for number: int in LegendBook.all():
		if number == FamilyBook.of(SpeciesBook.generation_of(number)).last_legend:
			continue
		var names: PackedStringArray = []
		var is_earlier: bool = false
		for need: int in LegendBook.needs(number):
			names.append(SpeciesBook.record(need).title)
			is_earlier = is_earlier or SpeciesBook.since(need) < SpeciesBook.since(number)
		var all: String = (" and " if english else " und ").join([", ".join(names.slice(0, -1)), names[-1]]) if names.size() > 1 else names[0]
		var sentence: String = "you own %s" if english else "du %s hast"
		if is_earlier:
			sentence = "%s have each led a run" if english else "du je eine Runde mit %s geführt hast"
		text += "| %s | %s |\n" % [SpeciesBook.record(number).title, sentence % all]
	return text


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
		lines.append("1. Lead with a fully evolved Pokémon from the table and reach level %d.\n2. Defeat enemies. About one in %d drops the right stone. If there are two, chance decides which one.\n3. Pick up the stone. The Pokémon changes for %d seconds, then there is a break of %d seconds, and so on until the run ends.\n" % words)
	else:
		lines.append("1. Spiele ein fertig entwickeltes Pokémon aus der Tabelle als Anführer und erreiche Level %d.\n2. Besiege Gegner. Etwa jeder %d. lässt den passenden Stein fallen. Gibt es zwei, entscheidet der Zufall.\n3. Heb den Stein auf. Das Pokémon verwandelt sich für %d Sekunden, dann sind %d Sekunden Pause, und so weiter bis zum Ende der Runde.\n" % words)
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
