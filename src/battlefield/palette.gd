class_name Palette
extends RefCounted
## Colours that are used in more than one place.

const NIGHT: Color = Color("141a28")
const LINE: Color = Color("46587e")
const LIGHT: Color = Color("eef2ff")
const GOLD: Color = Color("ffd45a")
const EXPERIENCE: Color = Color("4aa8f0")


## Green, yellow, red, as in the games.
static func health(share: float) -> Color:
	if share > 0.5:
		return Color("58d080")
	return Color("f8c838") if share > 0.2 else Color("f05840")
