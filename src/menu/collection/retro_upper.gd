class_name RetroUpper
extends SpeciesUpper
## One species as it looked in an older game.

const _USUAL: float = 64.0 # larger pictures than this are magnified one time less

## Which of its pictures this is.
var part: int


func _init(profile: Profile, number: int, which_part: int) -> void:
	part = which_part
	var looks: Array[RetroBook.Look] = RetroBook.of(number)
	super(profile, number, [looks[part].title(), Say.text("Von %d. Bild %d von %d.") % [looks[part].year(), part + 1, looks.size()]], false)
	poster.hero = looks[part].picture()
	poster.shadow_of = HeroBook.picture(number)


func _times() -> int:
	return super() if poster.hero.get_width() <= _USUAL and poster.hero.get_height() <= _USUAL else 2
