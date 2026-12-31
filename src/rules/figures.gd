class_name Figures
extends RefCounted
## What the player reads about how strong something is: damage, pace, health and healing.


## "36 Schaden/s"
static func force(value: float) -> String:
	return Say.text("%d Schaden/s") % maxi(1, roundi(value))


## One hit and the time between two uses.
static func hit(sheet: StatSheet, slot: AttackSlot) -> String:
	return Say.text("%d pro Treffer, alle %s s") % [maxi(1, roundi(sheet.damage_of(slot.attack, slot.level) * slot.share)), LocalText.decimal(sheet.pause_of(slot.attack, slot.level))]


## "36 Schaden/s statt 24."
static func stronger(after: float, before: float) -> String:
	return Say.text("%d Schaden/s statt %d.") % [maxi(1, roundi(after)), maxi(1, roundi(before))]


## What an item changes for this leader. Empty if its own text says enough.
static func item(sheet: StatSheet, slots: Array[AttackSlot], which: StatUpgrade, times: int = 1) -> String:
	if which.stat == StatUpgrade.Stat.HEAL:
		return Say.text("Heilt %d KP.") % ceili(sheet.max_hp() * which.amount)
	var after: StatSheet = sheet
	for i: int in times:
		after = after.with(which)
	if which.stat == StatUpgrade.Stat.REGENERATION:
		return healing(after) if sheet.healing() <= 0.0 else Say.text("Heilt %d KP pro Minute statt %d.") % [roundi(after.healing()), roundi(sheet.healing())]
	var parts: PackedStringArray = []
	_compare(parts, Say.text("%d Schaden/s statt %d."), after.force_with(slots), sheet.force_with(slots))
	_compare(parts, Say.text("Verteidigung %d statt %d."), after.defense(), sheet.defense())
	_compare(parts, Say.text("KP %d statt %d."), after.max_hp(), sheet.max_hp())
	return " ".join(parts)


static func healing(sheet: StatSheet) -> String:
	return Say.text("Heilt %d KP pro Minute.") % roundi(sheet.healing())


static func _compare(parts: PackedStringArray, words: String, after: float, before: float) -> void:
	if roundi(after) != roundi(before):
		parts.append(words % [roundi(after), roundi(before)])
