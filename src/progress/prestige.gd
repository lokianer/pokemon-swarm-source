class_name Prestige
extends RefCounted
## Whoever has a golden frame and has been at level 100 can give the frame away for a star. Then its three tasks begin anew and are
## harder, up to a point. Every star makes it a little stronger for good, and with some of them it glitters in a round.

const MOST: int = 100
## From so many stars on it glitters golden in a round.
const RADIANT: int = 10
const LEVEL: int = 100
## Share of its health and of its attack for each star.
const BONUS: float = 0.01


static func is_ready(entry: DexEntry) -> bool:
	return entry.stars < MOST and Mastery.is_mastered(entry) and entry.level_since_star() >= LEVEL


## What is still missing or what waits, one sentence. Empty when there is nothing more to reach.
static func sentence(entry: DexEntry) -> String:
	if entry.stars >= MOST:
		return Say.text("Alle %d Sterne erreicht.") % MOST
	if not Mastery.is_mastered(entry):
		return Say.text("Alle Aufgaben und Level %d bringen einen Stern.") % LEVEL
	return Say.text("Bereit für den nächsten Stern.") if is_ready(entry) else Say.text("Für den Stern fehlt Level %d.") % LEVEL
