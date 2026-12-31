class_name MoveRankPage
extends MenuPage
## One attack: how far it is, and what its rank lets the player choose.

const _COLOUR: StringName = &"colour"
const _PERK: StringName = &"perk"

var _key: String


func _init(key: String = "tackle") -> void:
	_key = key


## "5,2 Mio. von 10 Mio."
static func progress(profile_: Profile, key: String) -> String:
	var damage: float = profile_.numbers.damage_by_move.get(key, 0.0)
	var goal: float = MoveMastery.goal_after(damage)
	return Say.text("%s von %s") % [LocalText.count(floori(damage)), LocalText.count(roundi(goal))] if goal > 0.0 else Say.text("%s Schaden") % LocalText.count(floori(damage))


static func portrait(profile_: Profile, key: String) -> Poster:
	var attack: AttackData = AttackBook.for_move(SpeciesBook.move(key))
	var rank: MoveMastery.Rank = profile_.move_rank(key)
	var damage: float = profile_.numbers.damage_by_move.get(key, 0.0)
	var goal: float = MoveMastery.goal_after(damage)
	var show: Poster = Poster.make(attack.type, MoveMastery.title(rank).to_upper(), attack.title.to_upper(), [Say.text("%s Schaden") % LocalText.count(floori(damage))], HeroBook.picture(maxi(1, _user_of(profile_, key))))
	if goal > 0.0:
		show.lines.append(Say.text("%s ab %s") % [MoveMastery.title(rank + 1 as MoveMastery.Rank), LocalText.count(roundi(goal))])
		show.share = damage / goal
	if rank == MoveMastery.Rank.GOLD:
		show.lines.append(MoveMastery.perk_title(profile_.mastery.perk_of(key)))
	show.icon = attack.icon if rank < MoveMastery.Rank.SILVER or not profile_.mastery.has_second_colour(key) else EffectBook.second_icon(attack.icon)
	show.category = attack.category()
	show.flock = Flock.of(show.kind, profile_)
	return show


## The newest of the own ones that knows it, else whoever led last.
static func _user_of(profile_: Profile, key: String) -> int:
	var owned: Array[int] = profile_.owned()
	for i: int in range(owned.size() - 1, -1, -1):
		if key in profile_.entry(owned[i]).moves:
			return owned[i]
	return profile_.partner()


func title() -> String:
	return AttackBook.for_move(SpeciesBook.move(_key)).title.to_upper()


func rows() -> Array[Array]:
	return [[_COLOUR], [_PERK], [BACK]]


func heights() -> Array[float]:
	return [92.0, 92.0, 80.0]


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.NORMAL if entry == BACK else SpeciesBook.move(_key).type


func _is_open(entry: StringName) -> bool:
	return profile.move_rank(_key) >= (MoveMastery.Rank.SILVER if entry == _COLOUR else MoveMastery.Rank.GOLD)


func look(entry: StringName) -> EntryLook:
	var made: EntryLook
	match entry:
		_COLOUR:
			made = EntryLook.make(Say.text("ZWEITE FARBE"), Lettering.MEDIUM, [Say.text("Ab Silber") if not _is_open(entry) else Say.text("An") if profile.mastery.has_second_colour(_key) else Say.text("Aus")], kind(entry))
		_PERK:
			made = EntryLook.make(Say.text("BONUS"), Lettering.MEDIUM, [Say.text("Ab Gold") if not _is_open(entry) else MoveMastery.perk_title(profile.mastery.perk_of(_key))], kind(entry))
		_:
			return super(entry)
	made.is_pale = not _is_open(entry)
	return made


func upper_key(entry: StringName) -> String:
	return "" if entry == BACK else "MoveRankPage %s %s %s" % [_key, profile.mastery.has_second_colour(_key), profile.mastery.perk_of(_key)]


func poster(_entry: StringName) -> Poster:
	return portrait(profile, _key)


func choose(entry: StringName) -> void:
	if entry == BACK or not _is_open(entry):
		return
	if entry == _COLOUR:
		profile.switch_move_colour(_key)
	else:
		profile.switch_move_perk(_key)
	flow.refresh()
	flow.change_picture()
