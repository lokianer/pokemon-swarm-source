extends TestCase
## Kinds from other regions: they are Pokémon of their own.


func test_who_they_are() -> void:
	var count: int = 0
	for number: int in range(SpeciesBook.last_of(SpeciesBook.GENERATIONS) + 1, SpeciesBook.count() + 1):
		var record: SpeciesRecord = SpeciesBook.record(number)
		var usual: SpeciesRecord = SpeciesBook.record(record.national)
		count += 1
		check(SpeciesBook.is_regional(number) and record.region in ["alola", "galar", "hisui", "paldea"], "%s comes from somewhere" % record.title)
		equal([record.since, record.generation], [usual.generation, SpeciesBook.REGIONAL], "%s can be met with %s" % [record.title, usual.title])
		check(record.types != usual.types or record.moves != usual.moves, "%s is not %s" % [record.title, usual.title])
		for shiny: bool in [false, true]:
			check(HeroBook.picture(number, shiny) != null and SpeciesData.leader(number, shiny).sheet.get_width() == record.side * 6, "%s can be seen" % record.title)
	equal(count, 57, "all of them")
	equal([SpeciesBook.record(1063).title, SpeciesBook.record(1063).types], ["Hisui-Fukano", [PokeType.Kind.FIRE, PokeType.Kind.ROCK]], "for example")


func test_where_they_come_from() -> void:
	equal(_before(863), 1044, "Mauzinger comes from Galar-Mauzi")
	equal(_before(865), 1050, "Lauchzelot comes from Galar-Porenta")
	equal(_before(904), 1068, "Myriador comes from Hisui-Baldorfish")
	equal(_before(1028), 25, "Alola-Raichu comes from Pikachu")
	equal(_before(1067), 156, "Hisui-Tornupto comes from Igelavar")
	equal(_before(157), 156, "and Tornupto too")
	equal(EvolutionThing.new(25, 1028).label(), "Alola-Andenken für Pikachu", "a souvenir decides")
	equal(EvolutionThing.new(156, 1067).label(), "Hisui-Andenken für Igelavar", "also with a level")


## Without the souvenir a round leads to the usual one.
func test_only_the_souvenir_leads_there() -> void:
	for with_it: bool in [false, true]:
		for luck: int in 5:
			var bag: Array = [[156, 1067]] if with_it else []
			var profile: Profile = Profile.new({ "luck": luck, "collection": { "pokemon": range(1, 200).map(func(number: int) -> Dictionary: return { "number": number }), "bag": bag } })
			equal(profile.setup_for(156, ArenaBook.pick(1).id).evolves_into[156], 1067 if with_it else 157, "with a souvenir: %s" % with_it)


func test_they_do_not_hold_up_the_next_generation() -> void:
	var collection: Collection = Collection.new()
	for number: int in range(1, 152):
		collection.add(number, false, DexEntry.Origin.EGG)
	equal(collection.generation, 2, "all 151 are enough")
	check(1063 in collection.missing() and 1079 in collection.missing() and not 1057 in collection.missing(), "those of the open generations are still missing")


func _before(number: int) -> int:
	return SpeciesBook.record(number).evolves_from
