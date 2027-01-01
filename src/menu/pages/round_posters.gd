class_name RoundPosters
extends RefCounted
## What the upper screen says about the round that stands still behind it.


static func leader(field: Battlefield) -> SpeciesRecord:
	return SpeciesBook.record(field.sheet.species.number)


static func light(field: Battlefield) -> PokeType.Kind:
	return leader(field).types[0]


static func picture(field: Battlefield) -> Texture2D:
	return HeroBook.picture(field.sheet.species.hero, field.sheet.species.shiny)


static func pause(field: Battlefield) -> Poster:
	var show: Poster = Poster.make(light(field), Say.text("PAUSE"), RoundResult.time_text(floori(field.clock)), [], picture(field))
	show.lines = [Say.text("%s, Level %d") % [leader(field).title, field.progress.shown()], Say.text("%s besiegt") % LocalText.count(field.so_far().defeated)]
	show.lines.append(field.progress_text())
	return _over_field(show)


static func values(field: Battlefield) -> Poster:
	var show: Poster = Poster.make(light(field), Say.text("WERTE"), "", [], picture(field))
	var sheet: StatSheet = field.sheet
	show.kicker += "  " + sheet.ability.title.to_upper()
	if sheet.nature:
		show.kicker += "  " + sheet.nature.title.to_upper()
	var most: float = maxf(160.0, maxf(sheet.attack(), sheet.defense()) * 1.15)
	show.values = [
		Poster.Value.new(Say.text("KP"), Say.text("%d von %d") % [field.player.hp, field.player.max_hp], float(field.player.hp) / field.player.max_hp),
		Poster.Value.new(Say.text("Angriff"), str(roundi(sheet.attack())), sheet.attack() / most),
		Poster.Value.new(Say.text("Verteidigung"), str(roundi(sheet.defense())), sheet.defense() / most),
		Poster.Value.new(Say.text("Tempo"), str(roundi(sheet.speed())), sheet.speed() / 160.0),
		Poster.Value.new(Say.text("Angriffstempo"), LocalText.percent(sheet.haste()), sheet.haste() / 2.0),
	]
	if field.sheet.healing() > 0.0:
		show.values.append(Poster.Value.new(Say.text("Heilung"), Say.text("%d KP pro Minute") % roundi(field.sheet.healing()), field.sheet.healing() / field.player.max_hp))
	return _over_field(show)


static func attacks(field: Battlefield) -> Poster:
	var show: Poster = Poster.make(light(field), Say.text("ATTACKEN"), "", [], picture(field))
	show.kicker += "  " + Figures.force(field.sheet.force_with(field.attacks.slots)).to_upper()
	for slot: AttackSlot in field.attacks.slots:
		var place: Poster.Slot = Poster.Slot.new()
		place.title = slot.attack.title
		place.type = slot.attack.type
		place.icon = slot.attack.icon
		place.category = slot.attack.category()
		place.level = slot.level
		place.most = slot.attack.levels.size()
		place.text = Figures.force(field.sheet.force_of(slot.attack, slot.level))
		show.slots.append(place)
	return _over_field(show)


## One attack of the leader or of a helper: what it does and what it has done so far.
static func attack(field: Battlefield, slot: AttackSlot) -> Poster:
	var from: SpeciesData = slot.helper if slot.helper else field.sheet.species
	var show: Poster = Poster.make(slot.attack.type, PokeType.title(slot.attack.type).to_upper(), slot.attack.title.to_upper(),
			Lettering.wrap(Lettering.TEXT, slot.attack.text, 190.0), HeroBook.picture(from.number, from.shiny))
	if slot.helper:
		show.kicker = from.title.to_upper()
	show.icon = slot.attack.icon
	show.category = slot.attack.category()
	show.lines.append(Say.text("Stufe %d von %d") % [slot.level, slot.attack.levels.size()])
	var sheet: StatSheet = slot.sheet if slot.sheet else field.sheet
	show.lines[-1] += ", " + Figures.force(sheet.force_of(slot.attack, slot.level) * slot.share)
	show.lines.append(Figures.hit(sheet, slot))
	var so_far: RoundResult = field.so_far()
	var done: float = so_far.damage_of(slot.attack)
	var sum: float = 0.0
	for amount: float in so_far.damage_by_move.values():
		sum += amount
	if done > 0.0:
		show.share = done / sum
		show.lines.append(Say.text("%s Schaden (%s)") % [LocalText.count(roundi(done)), LocalText.percent(show.share)])
	return _over_field(show)


static func item(field: Battlefield, which: StatUpgrade) -> Poster:
	var show: Poster = Poster.make(light(field), Say.text("ITEM"), which.title.to_upper(), Lettering.wrap(Lettering.TEXT, field.item_text(which), 190.0), picture(field))
	show.icon = which.icon
	if which.is_fused():
		show.lines.append(Say.text("Beide Items wirken voll weiter."))
		return _over_field(show)
	var partners: PackedStringArray = FusedItems.partners(which).map(func(one: StatUpgrade) -> String: return one.title)
	if not partners.is_empty():
		show.lines.append_array(Lettering.wrap(Lettering.TEXT, Say.text("Verschmilzt mit: %s.") % ", ".join(partners), 190.0))
	show.lines.append(Say.text("Stufe %d%s") % [field.carried()[which], Say.text(" von %d") % which.most_levels if which.most_levels > 0 else ""])
	return _over_field(show)


static func put_aside(field: Battlefield) -> Poster:
	var show: Poster = pause(field)
	show.kicker = Say.text("SPEICHERN")
	show.lines.append(Say.text("Fortsetzen im Hauptmenü."))
	return show


static func give_up(field: Battlefield) -> Poster:
	var so_far: RoundResult = field.so_far()
	var show: Poster = Poster.make(PokeType.Kind.DARK, Say.text("SPIELZEIT %s") % RoundResult.time_text(so_far.seconds), Say.text("RUNDE BEENDEN"), [], picture(field))
	show.lines = [Say.text("%s und %s") % [LocalText.many(so_far.level, Say.text("Level"), Say.text("Level")),
			LocalText.many(so_far.defeated, Say.text("besiegter Gegner"), Say.text("besiegte Gegner"))], Say.text("werden gutgeschrieben."),
			Say.text("Kein Bonus für diese Etappe.")]
	show.asleep = true
	return _over_field(show)


static func _over_field(show: Poster) -> Poster:
	show.over_field = true
	show.formation = Herd.Formation.GONE
	return show
