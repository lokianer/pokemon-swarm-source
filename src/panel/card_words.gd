class_name CardWords
extends RefCounted
## The words of a card and where they stand in its row. Long ones get smaller letters.

const TAG_EDGE: float = 4.0 # pixels of the tag beside its word
const GAP: float = 6.0 # between the tag and what follows
const ARROW: float = 18.0
const _HIGH: float = 60.0 # from this height of a row on the label has a line of its own

var tag: String
var detail: String
## The new level, behind an arrow. Empty if it is no higher level.
var after: String = ""
var title: String
var lines: Array[String] = []
var title_font: FontFile
var text_font: FontFile
## Base lines, in pixels from the top of the row.
var label_down: float
var title_down: float
var text_down: float
var line: float
## The tag stands at the right end of the title, and there is no room for the rest of its line.
var is_low: bool

## MoveRecord.Category of its attack, -1 for none. It stands at the right end of the first line, or of the title
## if something with a long name has to go.
var category: int
var category_down: float
var is_category_short: bool

var _title_room: float
var _line_room: float
var _most_lines: int = 2


func _init(card: Card, plan: PanelPlan) -> void:
	is_low = plan.rows[0].size.y < _HIGH
	tag = card.tag()
	detail = card.detail()
	category = card.category()
	var text: String = card.text()
	if card.change() == Card.Change.BETTER:
		after = str(card.level)
	if is_low and card.change() == Card.Change.INSTEAD:
		text = Say.text("Ersetzt %s. %s") % [detail, text]
	title = card.title().to_upper()
	label_down = 16.0 if is_low else 12.0
	title_down = 17.0 if is_low else 29.0
	_line_room = plan.room(0, label_down)
	is_category_short = is_low
	_title_room = plan.room(0, title_down) - (tag_width() + category_width() + 6.0 if is_low else 0.0)
	category_down = label_down
	if not is_low and line_width() > _line_room:
		is_category_short = true
	if not is_low and line_width() > _line_room:
		category_down = title_down
		_title_room -= category_width()
	title_font = Lettering.FINE
	for font: FontFile in [Lettering.MEDIUM, Lettering.SMALL]:
		if Lettering.width(font, title) <= _title_room:
			title_font = font
			break
	text_font = Lettering.TEXT
	text_down = title_down + 16.0
	line = 13.0
	lines = _wrap(text, plan.room(0, text_down))
	if lines.size() > _most_lines:
		text_font = Lettering.FINE
		text_down = title_down + 12.0
		line = 10.0
		_most_lines = 3
		lines = _wrap(text, plan.room(0, text_down))
		var sentences: PackedStringArray = text.split(". ")
		while lines.size() > _most_lines and sentences.size() > 1: # the last sentence is the least important one
			sentences.remove_at(sentences.size() - 1)
			lines = _wrap(". ".join(sentences) + ".", plan.room(0, text_down))


func tag_width() -> float:
	return Lettering.width(Lettering.FINE, tag) + 2.0 * TAG_EDGE


## With the gap before it, 0 if there is none.
func category_width() -> float:
	return MoveTag.width(category as MoveRecord.Category, is_category_short) + GAP if category >= 0 else 0.0


## The whole line with both tags.
func line_width() -> float:
	var wide: float = tag_width()
	if detail:
		wide += GAP + Lettering.width(Lettering.FINE, detail)
	if after:
		wide += ARROW + Lettering.width(Lettering.FINE, after)
	return wide + (category_width() if category_down == label_down else 0.0)


func fits() -> bool:
	return lines.size() <= _most_lines and (is_low or line_width() <= _line_room) and Lettering.width(title_font, title) <= _title_room


## Whether there is a letter that its typeface does not have.
func has_gaps() -> bool:
	return Lettering.has_gaps(Lettering.FINE, tag + detail + after) or Lettering.has_gaps(title_font, title) or lines.any(func(part: String) -> bool: return Lettering.has_gaps(text_font, part))


## A number and its sign stay together.
func _wrap(text: String, wide: float) -> Array[String]:
	var found: Array[String] = []
	for part: String in Lettering.wrap(text_font, text.replace(" %", "_%"), wide):
		found.append(part.replace("_%", " %"))
	return found
