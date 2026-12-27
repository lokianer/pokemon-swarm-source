class_name NumberUpper
extends SectionUpper
## A page of the statistics: a word, a large number or name, below it what belongs to it, and beside it somebody to whom it
## matters. Whoever that is comes from the player's own past.


## Without a number of a species there is nobody yet: then only a shape stands there.
func _init(profile: Profile, number: int, title: String, headline: String) -> void:
	super(profile, maxi(1, number), number > 0 and profile.is_shiny(number), title)
	poster.headline = headline
	if number <= 0:
		poster.is_secret = true


## The name above belongs to nobody, so it has no sign at its end.
func _draw_sign(_on: CanvasItem) -> void:
	pass


## The first time there is nothing to count.
func draw_nothing(on: CanvasItem, sentence: String) -> void:
	draw_sentences(on, top(), [sentence])
