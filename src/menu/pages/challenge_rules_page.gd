class_name ChallengeRulesPage
extends MenuPage
## Switches for the rules of a challenge. Each one brings some more levels and coins.

const _RULE: String = "rule_"

var challenge: Challenge


func _init(of: Challenge = null) -> void:
	challenge = of if of else Challenge.new()


func title() -> String:
	return Say.text("REGELN")


func rows() -> Array[Array]:
	return [[&"rule_0", &"rule_1"], [&"rule_2", &"rule_3"], [&"rule_5", &"rule_6"], [&"rule_4"], [BACK]]


func _rule(entry: StringName) -> Challenge.Rule:
	return int(String(entry).trim_prefix(_RULE)) as Challenge.Rule


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.FIGHTING if entry != BACK and challenge.has(_rule(entry)) else PokeType.Kind.NORMAL


func look(entry: StringName) -> EntryLook:
	if entry == BACK:
		return super(entry)
	var rule: EntryLook = EntryLook.make(Say.text(Challenge.RULES[_rule(entry)]), Lettering.SMALL, [Say.text("An") if challenge.has(_rule(entry)) else Say.text("Aus")], kind(entry))
	rule.glows = challenge.has(_rule(entry))
	return rule


func upper_key(_entry: StringName) -> String:
	return "rules %s" % [challenge.rules]


func poster(entry: StringName) -> Poster:
	var show: Poster = Poster.make(PokeType.Kind.FIGHTING, title(), Say.text("%d AKTIV") % challenge.rules.size(), [], HeroBook.picture(68))
	show.lines.append(Say.text("+%s Level und Münzen") % LocalText.percent(GrowthRules.values().rule_levels * challenge.rules.size()))
	show.flock = Flock.of(kind(entry), profile)
	return show


func choose(entry: StringName) -> void:
	challenge.turn(_rule(entry))
	flow.refresh()
	flow.change_picture()
