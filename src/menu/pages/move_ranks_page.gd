class_name MoveRanksPage
extends MenuPage
## All attacks that have done damage, the strongest first, with the rank they have reached.

const NONE: StringName = &"none"


func _init() -> void:
	list = MenuList.new()


func read() -> void:
	var all: Array[StringName] = []
	for move: MoveRecord in profile.numbers.strongest_moves(SpeciesBook.move_keys().size()):
		all.append(StringName(move.key))
	if all.is_empty():
		all.append(NONE)
	list.fill(all, 1, 42.0)


## "3 mit Rang"
static func short(profile_: Profile) -> String:
	return Say.text("%d mit Rang") % profile_.moves_with(MoveMastery.Rank.BRONZE)


func title() -> String:
	return Say.text("ATTACKEN")


func rows() -> Array[Array]:
	return [[LIST], [BACK]]


func heights() -> Array[float]:
	return [214.0, 56.0]


func kind(entry: StringName) -> PokeType.Kind:
	return SpeciesBook.move(entry).type if SpeciesBook.has_move(entry) else PokeType.Kind.NORMAL


func look(entry: StringName) -> EntryLook:
	if entry == BACK:
		return super(entry)
	if entry == NONE:
		return EntryLook.make(Say.text("NOCH KEINE"), Lettering.SMALL, [Say.text("Noch kein Schaden.")])
	var rank: MoveMastery.Rank = profile.move_rank(entry)
	var row: EntryLook = EntryLook.make(SpeciesBook.move(entry).title.to_upper(), Lettering.SMALL, [MoveRankPage.progress(profile, entry)], kind(entry))
	row.is_pale = rank == MoveMastery.Rank.NONE
	row.indent = 22.0
	return row


## The star of its rank in front of the words.
func draw_cell(on: CanvasItem, entry: StringName, area: Rect2, view: EntriesLower) -> void:
	super(on, entry, area, view)
	var rank: MoveMastery.Rank = profile.move_rank(entry)
	if rank != MoveMastery.Rank.NONE:
		RankMark.star(on, Slant.to_screen(area.position.x + 20.0, area.get_center().y - 1.0).round(), RankMark.LIGHT[rank])


func poster(entry: StringName) -> Poster:
	if SpeciesBook.has_move(entry):
		return MoveRankPage.portrait(profile, entry)
	var show: Poster = Poster.make(kind(entry), Say.text("MEISTERSCHAFT"), Say.text("ATTACKEN"),
			Lettering.wrap(Lettering.TEXT, Say.text("Schaden aus allen Runden bringt Bronze, Silber und Gold."), 200.0), HeroBook.picture(65))
	show.flock = Flock.of(show.kind, profile)
	return show


func choose(entry: StringName) -> void:
	if SpeciesBook.has_move(entry):
		flow.open(MoveRankPage.new(entry))
